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


def feature_html(f):
    if not f: return ''
    chips = ''.join('<span>%s</span>' % esc(c) for c in f.get('chips', []))
    img = ''
    if f.get('img'):
        img = ('<a href="%s" target="_blank" rel="noopener"><img src="%s" alt="%s" loading="lazy"></a>'
               '<div class="cap">👆 點圖可以放大看</div>' % (esc(f['img']), esc(f['img']), esc(f.get('alt', ''))))
    return ('  <h2>%s</h2>\n  <div class="feature"><div class="lead">%s</div>%s%s%s%s</div>'
            % (esc(f['title']), f['lead'], f.get('text', ''), img,
               ('<div class="chips2">%s</div>' % chips) if chips else '', f.get('after', '')))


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
        sentences.append(dict(n=i, en=en, zh=zh, z=zy(zh), w=wids, f=forms, sec=sect_of(i)))
    unused = set(L.W) - set(words)
    assert not unused, '這些單字卡沒有掛在任何句子上：%s' % unused
    for wid, w in getattr(L, 'EXTRA', {}).items():
        words[wid] = card(wid, w, 0, '')

    data = dict(meta=dict(key=M['key'], tag=M['tag']), sections=L.SECTIONS, sentences=sentences,
                words=list(words.values()), grammar=L.GRAMMAR, events=L.EVENTS, challenge=M['challenge'])

    extra = ''.join('    <div><b>%s</b>%s</div>\n' % (esc(a), esc(b)) for a, b in M['extra']).rstrip('\n')
    fill = {
        'NAME': name, 'EMOJI': M['emoji'], 'TITLE': esc(M['title']), 'ZH_TITLE': esc(M['zh_title']),
        'SOURCE': esc(M['source']), 'WEEKS': esc(M['weeks']), 'STYLE': esc(M['style']),
        'TIP_EXAMPLE': M['tip_example'], 'TIP_LIST': M['tip_list'], 'CYCLE': esc(M['cycle']),
        'CHAL_TITLE': esc(M['challenge']['title']), 'EXTRA': extra,
        'FIRST': esc(sentences[0]['en']), 'N': str(len(sentences)),
        # 封面圖（選填）：META['hero'] = 'lesson_img/xxx.webp'；段落插圖放在 SECTIONS 的 img
        # 特別的教學小單元（選填）：放在逐句精讀之後、文法之前，例如 Night Sky 的「找北極星」
        'FEATURE': feature_html(M.get('feature')),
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

    if show_zy:
        for w in words.values(): print(w['zh'], ' '.join(w['z']))
        for s in sentences: print(s['n'], s['zh'], ' '.join(x or '_' for x in s['z']))


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args:
        sys.exit(__doc__)
    for a in args:
        build(a, '--zy' in sys.argv)
