# -*- coding: utf-8 -*-
"""用 Google Cloud Text-to-Speech 把課文句子和單字預先產生成 mp3。

    python3 tools/tts/build_audio.py --list            # 列出要產生的句子和字，不呼叫 API
    python3 tools/tts/build_audio.py --voices          # 列出 Google 的 en-US Chirp 3 HD 聲音
    python3 tools/tts/build_audio.py --sample OUTDIR   # 同一段話用幾個候選聲音各唸一次，給爸媽挑
    python3 tools/tts/build_audio.py                   # 產生缺少的音檔，更新 audio/clips.json
    python3 tools/tts/build_audio.py --prune           # 順便刪掉已經沒有用到的音檔

產生出來的東西：
    audio/clips/<12 碼>.mp3   檔名是「正規化後的句子」的 SHA-1，句子沒變就不會重做
    audio/clips.json          { voice, rate, clips: { 正規化句子: 檔名 } }

網站這邊由 speech.js 讀 clips.json：頁面要唸的英文查得到就播 mp3，查不到才用裝置內建語音。
所以這支不用改任何頁面 —— 句子對得上就會自己生效。正規化規則（norm）兩邊要一模一樣。

金鑰：
  · 雲端環境：在環境的 Network secrets 設 texttospeech.googleapis.com / x-goog-api-key，
    proxy 會自動把金鑰加到 request 上，這支什麼都不用帶。
  · 自己的電腦：export GOOGLE_TTS_API_KEY=…，會用 ?key= 帶上去。
金鑰不要寫進任何檔案或 commit。

要唸的內容從哪裡來：
  · tools/lessons/*.py 產生的課文頁：句子、單字卡的原形、挑戰題的句子
  · 媽媽做的兩課（打包好的 React）：從檔案裡撈 en:"…"（句子）和 base:"…"（單字原形）
"""
import argparse, glob, hashlib, importlib, json, os, re, ssl, sys, time, urllib.request, urllib.error, base64

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
AUDIO = os.path.join(ROOT, 'audio')
CLIPS = os.path.join(AUDIO, 'clips')
MANIFEST = os.path.join(AUDIO, 'clips.json')

# ── 聲音設定（試聽後在這裡定案）───────────────────────────────────────────
VOICE = 'en-US-Chirp3-HD-Leda'
RATE = 0.9          # 1.0 是正常速度；唸給七歲小孩聽稍微慢一點
# 單字卡（整段只有一個字）唸錯時，在這裡指定 IPA（Google 的 customPronunciations）。
# 只套用在「整段就是這個字」的音檔；句子裡 Google 會看上下文選讀音，不要硬改。
# 怎麼發現唸錯：tools/tts/audit_audio.py（見 README）。
# 寫法：開頭不要放重音符號 ˈ、不要用 l̩（會被拒或唸怪）；改了這裡，對應的音檔會自動重做。
PRONOUNCE = {
    'nestle': 'nɛsəl',      # 單獨唸會變成雀巢 Nestlé（nes-lay）
    'record': 'rɪˈkɔrd',    # 單獨唸會唸成名詞 REcord；課本是動詞（ready to record）
    'live':   'lɪv',        # 單獨唸會唸成 [laɪv]（現場直播）；課本是「活著」
    'tear':   'tɪr',        # 眼淚；不要唸成「撕破」[tɛr]
}
CANDIDATES = ['Leda', 'Zephyr', 'Aoede', 'Laomedeia', 'Autonoe', 'Sulafat', 'Despina', 'Callirrhoe']
SAMPLE_TEXT = ("Hi Daisy! Let's read the story together. "
               "Olivia paced nervously up and down the tiny beach. "
               "Arnold watches the small buds grow on his apple tree.")

LESSON_PAGES = ['lesson_dancing_around.html', 'lesson_home_prairie.html']   # 媽媽做的打包檔
PHONICS_PAGES = ['daisy_phonics_ie.html', 'daisy_irregular_past.html']                                  # 發音練習頁：單字和例句在 <script id="phonics-data"> 的 JSON
MYON_PAGES = []   # 媽媽做的 myON 單檔頁（Stars, Planets 已轉成 tools/lessons/stars.py，不再從頁面撈）
EXTRA_TEXTS = ["Hi Daisy! Let's read the story together.",                  # 選單的「試聽」
               "Welcome to the prairie! Let's explore together."]           # Prairie 頁的「試聽」


def norm(t):
    """和 speech.js 的 norm() 一模一樣"""
    t = str(t or '').lower()
    t = re.sub('[\u201c\u201d]', '"', t)
    t = re.sub('[\u2018\u2019]', "'", t)
    t = re.sub(r'\u2026|(\.\s*){3}', '...', t)
    t = t.replace('\u2014', ' - ')
    return re.sub(r'\s+', ' ', t).strip()


def js_unescape(s):
    return json.loads('"' + s.replace('\\\'', "'") + '"')


def collect():
    """回傳 [(原文, 來源)]，原文是送去 TTS 的字串"""
    out = []
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'lessons'))
    for f in sorted(glob.glob(os.path.join(ROOT, 'tools', 'lessons', '*.py'))):
        name = os.path.basename(f)[:-3]
        if name == 'build': continue
        L = importlib.import_module(name)
        if not hasattr(L, 'S'): continue           # 不是課文資料（例如 draw_big_dipper.py）
        for en, _zh, _w in L.S: out.append((en, name))
        for w in L.W.values(): out.append((w[1], name))
        for w in getattr(L, 'EXTRA', {}).values(): out.append((w[1], name))
        for ev in getattr(L, 'EVENTS', []): out.append((ev[1], name))
    for page in LESSON_PAGES:
        s = open(os.path.join(ROOT, page), encoding='utf-8').read()
        # 句子是 {n:1,en:"…"}（Dancing Around）或 {id:1,en:"…"}（Prairie）；單字卡唸 base，也可能唸課本寫法
        for m in re.finditer(r'\{(?:n|id):\d+,en:"((?:[^"\\]|\\.)*)"', s): out.append((js_unescape(m.group(1)), page))
        for m in re.finditer(r'(?:base|storyForm):"((?:[^"\\]|\\.)*)"', s): out.append((js_unescape(m.group(1)), page))
    # 媽媽做的 myON 單檔頁：sentsData = [[0, "英文", "中文", …]]、vocabData = [["原形", "課本形", "[KK]", …]]
    for page in MYON_PAGES:
        s = open(os.path.join(ROOT, page), encoding='utf-8').read()
        for m in re.finditer(r'\[\d+, "((?:[^"\\]|\\.)*)", "', s): out.append((js_unescape(m.group(1)), page))
        for m in re.finditer(r'\["((?:[^"\\]|\\.)*)", "((?:[^"\\]|\\.)*)", "\[', s):
            out.append((js_unescape(m.group(1)), page)); out.append((js_unescape(m.group(2)), page))
    for page in PHONICS_PAGES:
        s = open(os.path.join(ROOT, page), encoding='utf-8').read()
        m = re.search(r'<script id="phonics-data" type="application/json">(.*?)</script>', s, re.S)
        for w in json.loads(m.group(1)):
            out.append((w['w'], page)); out.append((w['s'], page))
            if w.get('base'): out.append((w['base'], page))
    for t in EXTRA_TEXTS: out.append((t, 'menu'))
    seen, uniq = set(), []
    for t, src in out:
        k = norm(t)
        if k and k not in seen:
            seen.add(k); uniq.append((t, src))
    return uniq


def _prons(text):
    """整段只有一個字、而且在 PRONOUNCE 裡 → [(原文, IPA)]；否則 []。"""
    w = text.strip()
    ipa = PRONOUNCE.get(w.lower())
    return [(w, ipa)] if ipa else []


def _say(text):
    """實際送給 Google 的文字。單獨一個字後面加句點：光一個字時 Chirp 常常唸歪
    （pace→peace、safe→sief、spin→ten、字尾被吃掉），加了句點就正常（audit_audio.py 驗過）。"""
    t = text.strip()
    return t + '.' if ' ' not in t and t[-1:].isalpha() else text


def file_for(text):
    key = norm(text) + ('|say=' + _say(text) if _say(text) != text else '') + ''.join('|%s=%s' % (w.lower(), i) for w, i in _prons(text))
    return hashlib.sha1(key.encode('utf-8')).hexdigest()[:12] + '.mp3'


def _ctx():
    ca = os.environ.get('SSL_CERT_FILE') or ('/root/.ccr/ca-bundle.crt' if os.path.exists('/root/.ccr/ca-bundle.crt') else None)
    return ssl.create_default_context(cafile=ca) if ca else ssl.create_default_context()


def _call(path, body=None):
    url = 'https://texttospeech.googleapis.com/v1/' + path
    key = os.environ.get('GOOGLE_TTS_API_KEY')
    if key: url += ('&' if '?' in url else '?') + 'key=' + key
    data = json.dumps(body).encode('utf-8') if body is not None else None
    req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, context=_ctx(), timeout=60) as r:
                return json.loads(r.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            msg = e.read().decode('utf-8', 'replace')[:500]
            if e.code in (429, 500, 503) and attempt < 3:
                time.sleep(2 ** attempt * 2); continue
            raise SystemExit('Google TTS 回應 %d：%s' % (e.code, msg))


def synth(text, voice=VOICE, rate=RATE):
    inp = {'text': _say(text)}
    pr = _prons(text)
    if pr:
        inp['customPronunciations'] = {'pronunciations': [
            {'phrase': w, 'phoneticEncoding': 'PHONETIC_ENCODING_IPA', 'pronunciation': i} for w, i in pr]}
    body = {'input': inp,
            'voice': {'languageCode': 'en-US', 'name': voice},
            'audioConfig': {'audioEncoding': 'MP3', 'speakingRate': rate}}
    return base64.b64decode(_call('text:synthesize', body)['audioContent'])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--list', action='store_true')
    ap.add_argument('--voices', action='store_true')
    ap.add_argument('--sample', metavar='OUTDIR')
    ap.add_argument('--prune', action='store_true')
    a = ap.parse_args()

    if a.voices:
        for v in _call('voices?languageCode=en-US').get('voices', []):
            if 'Chirp3-HD' in v['name']: print(v['name'], v.get('ssmlGender'))
        return
    if a.sample:
        os.makedirs(a.sample, exist_ok=True)
        for c in CANDIDATES:
            p = os.path.join(a.sample, 'sample_%s.mp3' % c)
            open(p, 'wb').write(synth(SAMPLE_TEXT, 'en-US-Chirp3-HD-' + c)); print(p)
        return

    items = collect()
    chars = sum(len(t) for t, _ in items)
    if a.list:
        for t, src in items: print('%-28s %s' % (src, t))
        print('\n共 %d 段、%d 個字元' % (len(items), chars)); return

    os.makedirs(CLIPS, exist_ok=True)
    old = {}
    if os.path.exists(MANIFEST):
        old = json.load(open(MANIFEST, encoding='utf-8'))
    if old and (old.get('voice'), old.get('rate')) != (VOICE, RATE):
        print('聲音或速度換了（%s %s → %s %s），全部重做' % (old.get('voice'), old.get('rate'), VOICE, RATE))
        for f in glob.glob(os.path.join(CLIPS, '*.mp3')): os.remove(f)

    clips, made = {}, 0
    for i, (t, src) in enumerate(items, 1):
        f = file_for(t); p = os.path.join(CLIPS, f)
        if not os.path.exists(p):
            open(p, 'wb').write(synth(t)); made += 1
            print('[%d/%d] %s' % (i, len(items), t[:70]))
        clips[norm(t)] = f
    json.dump({'voice': VOICE, 'rate': RATE, 'clips': clips}, open(MANIFEST, 'w', encoding='utf-8'),
              ensure_ascii=False, indent=0, sort_keys=True)
    if a.prune:
        used = set(clips.values())
        for p in glob.glob(os.path.join(CLIPS, '*.mp3')):
            if os.path.basename(p) not in used: os.remove(p); print('刪掉', os.path.basename(p))
    size = sum(os.path.getsize(p) for p in glob.glob(os.path.join(CLIPS, '*.mp3')))
    print('完成：新產生 %d 個，共 %d 個音檔，%.1f MB' % (made, len(clips), size / 1e6))


if __name__ == '__main__':
    main()
