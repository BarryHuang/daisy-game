# -*- coding: utf-8 -*-
"""檢查（和修正）單字卡音檔有沒有唸錯。產生新音檔後跑一次。

    pip install faster-whisper transformers torch   # torch 用 CPU 版；另外要有 ffmpeg、espeak-ng
    python3 tools/tts/audit_audio.py                 # 檢查 audio/clips.json 裡所有「單一個字」的音檔
    python3 tools/tts/audit_audio.py nestle record   # 只檢查這幾個字
    python3 tools/tts/audit_audio.py --fix pace live # 重新產生幾次，留下唸得最好的那個

我們聽不到聲音，所以用兩個「耳朵」替代：
  1. Whisper（small.en）把音檔轉成文字 —— 聽成別的字（pace→Peace、spin→10）就列出來。
     同音字（bare/bear、bee/B、heel/heal）會誤報，看一眼略過即可。
  2. wav2vec2 音素模型把音檔轉成 IPA，跟目標音（PRONOUNCE 或 espeak-ng 字典）算差距。
     很短的字它偶爾會當成中文（輸出帶 5 的聲調），所以兩個耳朵都要看。
一字多音（tear、live、record、close……）一律列出來，和單字卡上的 KK 對照；
要指定讀音就加進 build_audio.py 的 PRONOUNCE。

注意：Google Chirp 每次產生的聲音不完全一樣，同一個字重做一次可能就對了（或反過來）。
所以 --fix 會產生 TRIES 次、兩個耳朵都打分數，留下最好的一個（檔名不變，直接覆蓋）。
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
CLIPS = os.path.join(ROOT, 'audio', 'clips')
sys.path.insert(0, HERE)
import build_audio as B  # noqa: E402

TRIES = 6
HETERONYMS = {'tear', 'tears', 'live', 'lives', 'read', 'wind', 'bow', 'lead', 'close', 'wound', 'dove',
              'minute', 'present', 'record', 'desert', 'object', 'use', 'row', 'sow', 'does', 'bass',
              'content', 'polish', 'produce', 'refuse', 'project', 'permit', 'conduct', 'subject',
              'august', 'job', 'nestle', 'invalid', 'moped', 'number', 'resume', 'separate'}
SUB = [('ˈ', ''), ('ˌ', ''), ('ː', ''), (' ', ''), ('ɚ', 'ər'), ('ɝ', 'ər'), ('ɜ', 'ə'), ('ɐ', 'ə'), ('ᵻ', 'ɪ'),
       ('ɾ', 't'), ('ɹ', 'r'), ('oʊ', 'O'), ('eɪ', 'A'), ('aɪ', 'I'), ('aʊ', 'W'), ('ɔɪ', 'Y'), ('dʒ', 'J'),
       ('tʃ', 'C'), ('əl', 'l'), ('l̩', 'l'), ('ɑ', 'a'), ('ɔ', 'a'), ('ɛ', 'e'), ('ʌ', 'ə'), ('ɪ', 'i'),
       ('ʊ', 'u'), ('n̩', 'n'), ('ɡ', 'g')]


def norm_ipa(s):
    s = re.sub('[0-9]', '', s)
    for a, b in SUB: s = s.replace(a, b)
    return re.sub(r'[^a-zəæθðʃʒŋAIOWYJC]', '', s)


def lev(a, b):
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, y in enumerate(b, 1): p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (x != y))
    return d[-1]


def load(path):
    import numpy as np
    raw = subprocess.run(['ffmpeg', '-v', 'quiet', '-i', path, '-f', 's16le', '-ac', '1', '-ar', '16000', '-'],
                         capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    z = np.zeros(8000, np.float32)          # 前後各墊 0.5 秒靜音，音素模型對短字比較穩
    return np.concatenate([z, a, z])


class Ears:
    def __init__(self):
        import torch
        from faster_whisper import WhisperModel
        from transformers import AutoProcessor, AutoModelForCTC
        self.torch = torch
        self.asr = WhisperModel('small.en', device='cpu', compute_type='int8')
        M = 'facebook/wav2vec2-lv-60-espeak-cv-ft'
        self.proc, self.model = AutoProcessor.from_pretrained(M), AutoModelForCTC.from_pretrained(M).eval()

    def hear(self, path):
        audio = load(path)
        text = ''.join(s.text for s in self.asr.transcribe(audio, language='en', beam_size=5,
                                                          initial_prompt='Vocabulary word:')[0]).strip()
        with self.torch.no_grad():
            x = self.proc(audio, sampling_rate=16000, return_tensors='pt').input_values
            ipa = self.proc.batch_decode(self.model(x).logits.argmax(-1))[0]
        return text, ipa


def target(word):
    if word in B.PRONOUNCE: return B.PRONOUNCE[word]
    try:
        return subprocess.run(['espeak-ng', '-q', '--ipa', '-v', 'en-us', word],
                              capture_output=True, text=True).stdout.strip()
    except FileNotFoundError:
        return ''


def score(word, text, ipa):
    """越小越好：音素差距（0~1+）＋ Whisper 聽成別的字就加 0.5。"""
    t = norm_ipa(target(word))
    d = lev(t, norm_ipa(ipa)) / max(1, len(t)) if t else 0
    same = re.sub(r'[^a-z]', '', text.lower()) == re.sub(r'[^a-z]', '', word)
    return d + (0 if same else 0.5), same


def main():
    args = sys.argv[1:]
    fix = '--fix' in args
    args = [a for a in args if a != '--fix']
    clips = json.load(open(B.MANIFEST, encoding='utf-8'))['clips']
    words = sorted((k, v) for k, v in clips.items() if ' ' not in k.strip())
    if args:
        want = {w.lower() for w in args}
        words = [(k, v) for k, v in words if k in want]
    ears = Ears()

    if fix:
        tmp = os.path.join(CLIPS, '_try.mp3')
        for w, f in words:
            path = os.path.join(CLIPS, f)
            best = (score(w, *ears.hear(path))[0], None)
            print('%-12s 目前 %.2f' % (w, best[0]), end='', flush=True)
            for _ in range(TRIES):
                if best[0] == 0: break
                data = B.synth(w)
                open(tmp, 'wb').write(data)
                s = score(w, *ears.hear(tmp))[0]
                print(' %.2f' % s, end='', flush=True)
                if s < best[0]: best = (s, data)
            if best[1]: open(path, 'wb').write(best[1])
            print('  → %s %.2f' % ('換成新的' if best[1] else '保留原本', best[0]))
        if os.path.exists(tmp): os.remove(tmp)
        return

    flagged = 0
    for w, f in words:
        text, ipa = ears.hear(os.path.join(CLIPS, f))
        s, same = score(w, text, ipa)
        why = [] if same else ['聽成「%s」' % text]
        if w in HETERONYMS: why.append('一字多音，對照 KK')
        if why or args:
            flagged += bool(why)
            print('%-14s %-20s %-20s %-20s %s' % (w, '/' + norm_ipa(target(w)) + '/', '/' + ipa.replace(' ', '') + '/',
                                                  text, '；'.join(why) or 'OK'))
    print('\n檢查 %d 個字，%d 個要人看一眼' % (len(words), flagged))


if __name__ == '__main__':
    main()
