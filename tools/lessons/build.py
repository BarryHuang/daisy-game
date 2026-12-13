# -*- coding: utf-8 -*-
"""課文教學學習單產生器。

    python3 tools/lessons/build.py arnold        # 產生 lesson_arnold_apple_tree.html
    python3 tools/lessons/build.py bigswim --zy  # --zy 會印出所有注音給人工校對

每一課是這個資料夾裡的一個 <name>.py，裡面放 META、SECTIONS、S（句子）、W（單字卡）、
EXTRA（課文沒有、但單字表上有的字）、GRAMMAR、EVENTS。版面在 template.html，
所有課共用 —— 改版面改那一個檔，再把每一課重建一次。

注音用 tools/zhuyin_build.py（需要 pypinyin、opencc-python-reimplemented）。
pypinyin 用大陸讀音、也會抓錯破音字（「長出來」讀成 ㄔㄤˊ），所以每一課的 META['fix']
可以逐字指定讀音。加 --zy 把注音全部印出來，用眼睛掃一遍再提交。
"""
import importlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from zhuyin_build import zhuyin_of

BASE_FIX = {'期': 'ㄑㄧˊ'}  # 台灣讀音


def esc(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


# ── 只幫「還沒學過的字」標注音 ─────────────────────────────────────────
# known_chars.txt 是學校（康軒版國語）已經教過的生字（教育百科的生字詞彙表），每教完一課就加上去。
# 中文說明文字裡，學過的字照常顯示，沒學過的字才在右邊標注音 ——
# 她認得的字不用看注音，可以練習自己讀；不認得的字有注音可以拼。
def load_known():
    p = os.path.join(HERE, 'known_chars.txt')
    known = set()
    for line in open(p, encoding='utf-8'):
        if line.startswith('#') or not line.strip(): continue
        known.update(line.rstrip('\n').split('\t')[-1])
    return known


KNOWN = None
TONES = 'ˊˇˋ˙'


def zy_char(ch, r):
    """和 zhuyin.js 的 renderChar() 一樣的標記，樣式由 zhuyin.js 注入；注音開關也管得到"""
    tone = r[-1] if r and r[-1] in TONES else ''
    sym = r[:-1] if tone else r
    col = ''.join('<i>%s</i>' % c for c in sym)
    if tone == '˙':
        rail = '<b>˙</b><span class="zy-col">%s</span>' % col
        return '<span class="zy zy-neutral"><span class="zy-char">%s</span><span class="zy-rail">%s</span></span>' % (ch, rail)
    rail = '<span class="zy-col">%s</span>%s' % (col, ('<b>%s</b>' % tone) if tone else '')
    return '<span class="zy"><span class="zy-char">%s</span><span class="zy-rail">%s</span></span>' % (ch, rail)


def annotate(html_text, fix, log=None):
    """HTML 字串裡，標籤外面的中文字：沒學過的加注音"""
    global KNOWN
    if KNOWN is None: KNOWN = load_known()
    out = []
    for part in re.split(r'(<[^>]+>)', html_text):
        if part.startswith('<') or not re.search(r'[\u4e00-\u9fff]', part):
            out.append(part); continue
        readings = zhuyin_of(part)
        assert ''.join(c for c, _ in readings) == part, part
        for ch, r in readings:
            if ch in fix: r = fix[ch]
            if re.match(r'[\u4e00-\u9fff]', ch) and ch not in KNOWN and r:
                out.append(zy_char(ch, r))
                if log is not None: log.append((ch, r))
            else:
                out.append(ch)
    return ''.join(out)


def feature_html(f, fix=None, log=None):
    if not f: return ''
    ffix = dict(fix or {}, **f.get('fix', {}))      # 這一段自己的讀音修正（例如「數一數」的數是 ㄕㄨˇ）
    ann = (lambda t: annotate(t, ffix, log)) if f.get('zhuyin') else (lambda t: t)
    chips = ''.join('<span>%s</span>' % ann(esc(c)) for c in f.get('chips', []))
    img = ''
    if f.get('img'):
        img = ('<a href="%s" target="_blank" rel="noopener"><img src="%s" alt="%s" loading="lazy"></a>'
               '<div class="cap">%s</div>' % (esc(f['img']), esc(f['img']), esc(f.get('alt', '')), ann('👆 點圖可以放大看')))
    # 標題包一層 span：h2 是 flex，不包的話每個加注音的字都會被拉開
    return ('  <h2><span>%s</span></h2>\n  <div class="feature"><div class="lead">%s</div>%s%s%s%s</div>'
            % (ann(esc(f['title'])), ann(f['lead']), ann(f.get('text', '')), img,
               ('<div class="chips2">%s</div>' % chips) if chips else '', ann(f.get('after', ''))))


def build(name, show_zy=False):
    L = importlib.import_module(name)
    M = L.META
    fix = dict(BASE_FIX, **M.get('fix', {}))

    def zy(s):
        out = []
        for ch, r in zhuyin_of(s):
            if ch in fix: r = fix[ch]
            if not re.match(r'[一-鿿]', ch): r = ''
            out.append(r or '')
        assert len(out) == len(s), s
        return out

    def sect_of(n):
        for x in L.SECTIONS:
            if x['range'][0] <= n <= x['range'][1]: return x['id']
        raise ValueError('第 %d 句不在任何一段裡' % n)

    def card(wid, w, n, sec):
        t, b, kb, kt, mz, diff, tip, wk = w
        return dict(id=wid, t=t, b=b, kb=kb, kt=kt, zh=mz, z=zy(mz), diff=diff, tip=tip, fet=wk, s=n, sec=sec)

    # 句子掛的單字可以寫成 'move=moving'：卡片是 move，這一句標的是 moving。
    # 沒寫 = 的就標單字卡的課本寫法（W 的第一欄）。
    sentences, words = [], {}
    for i, (en, zh, ids) in enumerate(L.S, 1):
        wids, forms = [], []
        for item in ids:
            wid, _, form = item.partition('=')
            form = form or L.W[wid][0]
            assert form in en, (wid, form, en)
            wids.append(wid); forms.append(form)
            if wid not in words:
                words[wid] = card(wid, L.W[wid], i, sect_of(i))
        sent = dict(n=i, en=en, zh=zh, z=zy(zh), w=wids, f=forms, sec=sect_of(i))
        if i in getattr(L, 'PICS', {}): sent['pic'] = L.PICS[i]   # 插圖：放在這一句旁邊
        sentences.append(sent)
    unused = set(L.W) - set(words)
    assert not unused, '這些單字卡沒有掛在任何句子上：%s' % unused
    for wid, w in getattr(L, 'EXTRA', {}).items():
        words[wid] = card(wid, w, 0, '')

    data = dict(meta=dict(key=M['key'], tag=M['tag']), sections=L.SECTIONS, sentences=sentences,
                words=list(words.values()), grammar=L.GRAMMAR, events=L.EVENTS, challenge=M['challenge'])

    extra = ''.join('    <div><b>%s</b>%s</div>\n' % (esc(a), esc(b)) for a, b in M['extra']).rstrip('\n')
    zylog = []                        # 說明文字裡加了注音的字，--zy 時印出來校對
    fill = {
        'NAME': name, 'EMOJI': M['emoji'], 'TITLE': esc(M['title']), 'ZH_TITLE': esc(M['zh_title']),
        'SOURCE': esc(M['source']), 'WEEKS': esc(M['weeks']), 'STYLE': esc(M['style']),
        'TIP_EXAMPLE': M['tip_example'], 'TIP_LIST': M['tip_list'], 'CYCLE': esc(M['cycle']),
        'CHAL_TITLE': esc(M['challenge']['title']), 'EXTRA': extra,
        'FIRST': esc(sentences[0]['en']), 'N': str(len(sentences)),
        # 封面圖（選填）：META['hero'] = 'lesson_img/xxx.webp'；段落插圖放在 SECTIONS 的 img
        # 句子插圖（選填）：PICS = {句號: 'lesson_img/xxx.webp'}，平板／電腦放在那一句右邊，手機放在下面
        # 特別的教學小單元（選填）：放在逐句精讀之後、文法之前，例如 Night Sky 的「找北極星」
        'FEATURE': feature_html(M.get('feature'), fix, zylog),
        'HERO': ('  <img class="hero-img" src="%s" alt="">' % esc(M['hero'])) if M.get('hero') else '',
    }
    html = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
    for k, v in fill.items():
        html = html.replace('{{%s}}' % k, v)
    left = re.findall(r'\{\{[A-Z_]+\}\}', html)
    assert not left, left
    html = html.replace('/*__DATA__*/null', json.dumps(data, ensure_ascii=False))
    out = os.path.join(ROOT, M['out'])
    open(out, 'w', encoding='utf-8').write(html)
    tagged = sum(1 for w in words.values() if w['fet'])
    print('%s：%d 句、%d 張單字卡（%d 張 %s 單字）→ %s' % (name, len(sentences), len(words), tagged, M['tag'], M['out']))

    if show_zy and zylog:
        print('說明文字加注音的字：', ' '.join('%s%s' % (c, r) for c, r in zylog))
    if show_zy:
        for w in words.values(): print(w['zh'], ' '.join(w['z']))
        for s in sentences: print(s['n'], s['zh'], ' '.join(x or '_' for x in s['z']))


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args:
        sys.exit(__doc__)
    for a in args:
        build(a, '--zy' in sys.argv)
