# -*- coding: utf-8 -*-
"""不規則過去式練習頁（課本 Appendix E: Irregular Verb Forms, U3-3）→ daisy_irregular_past.html

    python3 tools/phonics/build_irregular.py [--zy]

二十個動詞照課本附錄（老師的 Wordwall 配對也是同一組）。有些例句借用學過的課文人物
（Olivia、Pip、Leo 的小獅子）。錯誤選項用小朋友最常犯的兩種錯：
規則加 -ed（eated、goed）和忘了改（eat）。
改完要再跑 tools/tts/build_audio.py（PHONICS_PAGES 有這頁），產生 Leda 音檔。
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from zhuyin_build import zhuyin_of

# (現在式顯示, 原形, 過去式顯示, 錯的 -ed 寫法, 中文, [(例句, 例句裡的過去式, 例句中文)])
VERBS = [
    ('be', 'be', 'was, were', 'beed', '是；在', [
        ('I was very happy yesterday.', 'was', '我昨天很開心。'),
        ('We were at the lake last summer.', 'were', '去年夏天我們在湖邊。')]),
    ('buy', 'buy', 'bought', 'buyed', '買', [('Dad bought a new book for me.', 'bought', '爸爸買了一本新書給我。')]),
    ('drink', 'drink', 'drank', 'drinked', '喝', [('Sam drank a glass of milk.', 'drank', 'Sam 喝了一杯牛奶。')]),
    ('eat', 'eat', 'ate', 'eated', '吃', [('Yesterday I ate a big red apple.', 'ate', '我昨天吃了一顆大紅蘋果。')]),
    ('fall', 'fall', 'fell', 'falled', '掉下來；跌倒', [('The apple fell from the tree.', 'fell', '蘋果從樹上掉下來。')]),
    ('give', 'give', 'gave', 'gived', '給', [('Grandma gave me a big hug.', 'gave', '奶奶給我一個大大的擁抱。')]),
    ('go', 'go', 'went', 'goed', '去', [('We went to the beach last summer.', 'went', '去年夏天我們去了海邊。')]),
    ('grow', 'grow', 'grew', 'growed', '長大；生長', [('The little apples grew bigger and bigger.', 'grew', '小蘋果越長越大。')]),
    ('have / has', 'have', 'had', 'haved', '有；吃', [('We had pizza for dinner.', 'had', '我們晚餐吃了披薩。')]),
    ('hide', 'hide', 'hid', 'hided', '躲；藏', [('The cat hid under the bed.', 'hid', '貓躲在床底下。')]),
    ('run', 'run', 'ran', 'runned', '跑', [('The cubs ran back home.', 'ran', '小獅子們跑回家了。')]),
    ('say', 'say', 'said', 'sayed', '說', [('Mama said, "Just wait."', 'said', '媽媽說：「等等看。」')]),
    ('see', 'see', 'saw', 'seed', '看見', [('Pip saw a flock of penguins.', 'saw', 'Pip 看見一群企鵝。')]),
    ('sing', 'sing', 'sang', 'singed', '唱', [('Pip sang a song to her brother.', 'sang', 'Pip 唱了一首歌給弟弟聽。')]),
    ('sit', 'sit', 'sat', 'sitted', '坐', [('Olivia and Mom sat on the raft.', 'sat', 'Olivia 和媽媽坐在浮台上。')]),
    ('swim', 'swim', 'swam', 'swimmed', '游泳', [('Olivia swam to the raft.', 'swam', 'Olivia 游到浮台。')]),
    ('take', 'take', 'took', 'taked', '拿；帶', [('I took my umbrella to school.', 'took', '我帶雨傘去學校。')]),
    ('teach', 'teach', 'taught', 'teached', '教', [('Mom taught me how to ride a bike.', 'taught', '媽媽教我騎腳踏車。')]),
    ('tell', 'tell', 'told', 'telled', '告訴；講', [('Papa told Pip a story.', 'told', '爸爸講了一個故事給 Pip 聽。')]),
    ('win', 'win', 'won', 'winned', '贏', [('Our class won the game.', 'won', '我們班贏了比賽。')]),
]
FIX = {'了': 'ㄌㄜ˙', '著': 'ㄓㄜ˙', '長': 'ㄓㄤˇ', '得': 'ㄉㄜ˙', '教': 'ㄐㄧㄠ', '給': 'ㄍㄟˇ'}


def zy(s):
    out = []
    for ch, r in zhuyin_of(s):
        if ch in FIX: r = FIX[ch]
        out.append(r if re.match(r'[一-鿿]', ch) else '')
    return out


def main():
    # 一個例句一筆；w／s／base 三個欄位給 build_audio.py 撈去產生音檔
    data = []
    for bd, base, pd, ed, zh, sents in VERBS:
        for s, a, szh in sents:
            assert re.search(r'\b%s\b' % re.escape(a), s), (a, s)
            data.append(dict(w=a, s=s, base=base, bd=bd, pd=pd, ed=ed, zh=zh, z=zy(zh), szh=szh, sz=zy(szh)))
    tpl = open(os.path.join(HERE, 'irregular_template.html'), encoding='utf-8').read()
    out = tpl.replace('/*__DATA__*/[]', json.dumps(data, ensure_ascii=False))
    open(os.path.join(ROOT, 'daisy_irregular_past.html'), 'w', encoding='utf-8').write(out)
    print('daisy_irregular_past.html：%d 個動詞、%d 個例句' % (len(VERBS), len(data)))
    if '--zy' in sys.argv:
        for d in data:
            print(d['bd'], d['zh'], ' '.join(x or '_' for x in d['z']), '|', d['szh'], ' '.join(x or '_' for x in d['sz']))


if __name__ == '__main__':
    main()
