# -*- coding: utf-8 -*-
"""產生 zhuyin_chars.js：每個中文字「單獨出現時」的預設注音。

    python3 tools/build_char_zhuyin.py

給「說給我看」(daisy_speak.html) 這種要把任意中文轉成注音的頁面用：
先用 cedict.js 找最長的詞（破音字照詞讀），沒有組成詞的字才查這張表。

為什麼不直接用 cedict.js 的單字讀音：
  · 很多常用字在 cedict 裡沒有單字條目（右、誰、晚、園、桌、怎、位、第、物、午、們、嗎、呢…），
    沒組成詞的時候就會完全沒有注音
  · 有單字條目的，第一個讀音常常不是口語的讀音（王 ㄨㄤˋ、打 ㄉㄚˊ、麗 ㄌㄧˊ、了 ㄌㄧㄠˇ、著 ㄓㄠ）

所以字集取 cedict.js 裡出現過的所有字，讀音用 tools/zhuyin_build.py（pypinyin＋台灣讀音修正），
再蓋上下面 SPOKEN 這張「單獨出現時的口語讀音」。
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, HERE)
from zhuyin_build import zhuyin_of

# 單獨出現時的讀音（有組成詞的時候照詞讀，不受影響）
SPOKEN = {
    '了': 'ㄌㄜ˙', '得': 'ㄉㄜ˙', '著': 'ㄓㄜ˙', '們': 'ㄇㄣ˙', '嗎': 'ㄇㄚ˙', '呢': 'ㄋㄜ˙', '麼': 'ㄇㄜ˙',
    '吧': 'ㄅㄚ˙', '啊': 'ㄚ˙', '呀': 'ㄧㄚ˙', '囉': 'ㄌㄨㄛ˙', '喔': 'ㄛ', '的': 'ㄉㄜ˙', '地': 'ㄉㄧˋ',
    '和': 'ㄏㄜˊ',      # 課本（康軒）讀 ㄏㄜˊ，pypinyin 給台灣口語的 ㄏㄢˋ
    '為': 'ㄨㄟˋ', '覺': 'ㄐㄩㄝˊ', '行': 'ㄒㄧㄥˊ', '乾': 'ㄍㄢ', '重': 'ㄓㄨㄥˋ', '教': 'ㄐㄧㄠ',
    '切': 'ㄑㄧㄝ', '茄': 'ㄑㄧㄝˊ', '長': 'ㄔㄤˊ', '子': 'ㄗˇ', '一': 'ㄧ', '不': 'ㄅㄨˋ',
    '期': 'ㄑㄧˊ', '跑': 'ㄆㄠˇ', '打': 'ㄉㄚˇ', '王': 'ㄨㄤˊ', '麗': 'ㄌㄧˋ', '片': 'ㄆㄧㄢˋ',
}


def main():
    src = open(os.path.join(ROOT, 'cedict.js'), encoding='utf-8').read()
    data, _ = json.JSONDecoder().raw_decode(src, src.index('{'))     # const CEDICT={…}; 後面還有別的程式
    chars = sorted({c for w in data['w'] for c in w if re.match(r'[㐀-鿿豈-﫿]', c)})
    table = {}
    for c in chars:
        r = SPOKEN.get(c) or zhuyin_of(c)[0][1]
        if r: table[c] = r
    out = ('// zhuyin_chars.js — 每個中文字單獨出現時的預設注音（tools/build_char_zhuyin.py 產生，不要手改）\n'
           '// 先用 cedict.js 找詞，沒組成詞的字才查這張表。\n'
           'const ZHUYIN_CHAR=' + json.dumps(table, ensure_ascii=False, separators=(',', ':')) + ';\n')
    p = os.path.join(ROOT, 'zhuyin_chars.js')
    open(p, 'w', encoding='utf-8').write(out)
    print('zhuyin_chars.js：%d 個字，%.0f KB' % (len(table), os.path.getsize(p) / 1024))


if __name__ == '__main__':
    main()
