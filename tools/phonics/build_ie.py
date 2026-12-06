# -*- coding: utf-8 -*-
"""ie 發音練習頁（FET Phonics Week 13：Vowel Digraph ie）→ daisy_phonics_ie.html

    python3 tools/phonics/build_ie.py

老師的提醒（2026-12-06，下週考 phonics）：
  ie usually sounds like long e, but also sounds like long i at the end of short words
  and when y changes to i before adding an ending like -s or -ed (fly → flies).

單字取自課本 Week 13 那兩頁（Listening Practice A/B、Writing Practice）。
改完單字要再跑 tools/tts/build_audio.py，把新的字和例句產生成 Leda 音檔。
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from zhuyin_build import zhuyin_of

# (單字, 唸法 e/i, 規則, y 變 i 之前的原形, 中文, 例句)
#   規則：e = ie 大多唸長音 e；end = 短短的字、ie 在最後面唸長音 i；y = y 變 i 再加 -s / -ed，唸長音 i
WORDS = [
    ('field',  'e', 'e', '', '田野、運動場', 'We play soccer on the field.'),
    ('piece',  'e', 'e', '', '一片、一塊', 'Can I have a piece of cake?'),
    ('niece',  'e', 'e', '', '姪女、外甥女', 'Grandma gave her niece a hug.'),
    ('chief',  'e', 'e', '', '首領', 'The chief of the town is kind.'),
    ('thief',  'e', 'e', '', '小偷', 'The thief ran away with the bag.'),
    ('brief',  'e', 'e', '', '簡短的', 'The movie was very brief.'),
    ('grief',  'e', 'e', '', '傷心', 'He cried with grief when his fish died.'),
    ('belief', 'e', 'e', '', '相信的事', 'It is my belief that dogs are the best.'),
    ('shield', 'e', 'e', '', '盾牌', 'The knight holds a big shield.'),
    ('yield',  'e', 'e', '', '讓路', 'Cars must yield to people on the street.'),
    ('pie',    'i', 'end', '', '派', 'I ate a slice of apple pie.'),
    ('tie',    'i', 'end', '', '領帶、綁', 'Dad wears a blue tie.'),
    ('lie',    'i', 'end', '', '說謊、躺', 'Do not tell a lie.'),
    ('die',    'i', 'end', '', '死掉', 'Plants die without water.'),
    ('cries',  'i', 'y', 'cry', '哭', 'The baby cries at night.'),
    ('tries',  'i', 'y', 'try', '試試看', 'She tries again and again.'),
    ('flies',  'i', 'y', 'fly', '飛', 'The bird flies in the sky.'),
    ('spies',  'i', 'y', 'spy', '間諜', 'The spies hide in the dark.'),
    ('fries',  'i', 'y', 'fry', '薯條、炸', 'I like French fries.'),
    ('tried',  'i', 'y', 'try', '試過了', 'I tried my best.'),
    ('cried',  'i', 'y', 'cry', '哭了', 'He cried when he fell down.'),
    ('dried',  'i', 'y', 'dry', '弄乾了', 'Mom dried the dishes.'),
    ('flied',  'i', 'y', 'fly', '打出高飛球（棒球）', 'The batter flied out to the field.'),
]
FIX = {'了': 'ㄌㄜ˙', '著': 'ㄓㄜ˙'}


def zy(s):
    out = []
    for ch, r in zhuyin_of(s):
        if ch in FIX: r = FIX[ch]
        out.append(r if re.match(r'[一-鿿]', ch) else '')
    return out


def main():
    data = [dict(w=w, snd=snd, rule=rule, base=base, zh=zh, z=zy(zh), s=s) for w, snd, rule, base, zh, s in WORDS]
    tpl = open(os.path.join(HERE, 'ie_template.html'), encoding='utf-8').read()
    out = tpl.replace('/*__DATA__*/[]', json.dumps(data, ensure_ascii=False))
    p = os.path.join(ROOT, 'daisy_phonics_ie.html')
    open(p, 'w', encoding='utf-8').write(out)
    print('daisy_phonics_ie.html：%d 個字（long e %d、long i %d）' % (
        len(data), sum(d['snd'] == 'e' for d in data), sum(d['snd'] == 'i' for d in data)))
    if '--zy' in sys.argv:
        for d in data: print(d['w'], d['zh'], ' '.join(x or '_' for x in d['z']))


if __name__ == '__main__':
    main()
