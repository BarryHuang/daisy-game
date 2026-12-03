# -*- coding: utf-8 -*-
"""畫「用北斗七星找北極星」的星圖 → lesson_img/big_dipper.svg

    python3 tools/lessons/draw_big_dipper.py

Our Night Sky 那一課用的。媽媽原版引用的是外部網站的星空照片（有版權、又是盜連），
所以自己畫一張：位置是示意的，但關係是對的 ——
勺口兩顆指極星 Merak → Dubhe 的距離算 1 倍，沿同一個方向拉 5 倍就到北極星，
北極星是小熊座勺柄的尖端。背景星星用固定的亂數種子，每次畫出來都一樣。
"""
import math, os, random

W, H = 960, 720
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'lesson_img', 'big_dipper.svg')
FONT = "'Noto Sans TC','PingFang TC','Microsoft JhengHei',sans-serif"

# ── 星星的位置 ──────────────────────────────────────────────────────────
polaris = (748, 150)
merak = (452, 556)
# Dubhe 在 Merak → Polaris 的 1/6 處：Merak→Dubhe 是 1 倍，Dubhe→Polaris 是 5 倍
dubhe = (merak[0] + (polaris[0] - merak[0]) / 6, merak[1] + (polaris[1] - merak[1]) / 6)
phecda, megrez = (352, 572), (346, 488)
alioth, mizar, alkaid = (274, 448), (200, 426), (116, 450)
big = [alkaid, mizar, alioth, megrez, dubhe, merak, phecda, megrez]          # 連線順序
little_bowl = [(548, 232), (488, 214), (468, 270), (530, 290)]
little_handle = [(548, 232), (608, 214), (676, 188), polaris]


def star(x, y, r, color='#fff', glow=0, cls=''):
    g = ''
    if glow:
        g = '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="url(#glow)" opacity="%.2f"/>' % (x, y, r * glow, 0.9)
    return g + '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"%s/>' % (x, y, r, color, cls)


def sparkle(x, y, s, color='#fff8d6'):
    """四角星芒"""
    return ('<path d="M%.1f %.1fL%.1f %.1fL%.1f %.1fL%.1f %.1fL%.1f %.1fL%.1f %.1fL%.1f %.1fL%.1f %.1fZ" fill="%s"/>'
            % (x, y - s, x + s * .18, y - s * .18, x + s, y, x + s * .18, y + s * .18,
               x, y + s, x - s * .18, y + s * .18, x - s, y, x - s * .18, y - s * .18, color))


def label(x, y, zh, en, anchor='middle', size=26, color='#fff', sub='#cfe0ff'):
    return ('<g font-family="%s" text-anchor="%s" paint-order="stroke" stroke="#0b1530" stroke-width="5" stroke-linejoin="round">'
            '<text x="%.1f" y="%.1f" font-size="%d" font-weight="900" fill="%s">%s</text>'
            '<text x="%.1f" y="%.1f" font-size="%d" font-weight="700" fill="%s">%s</text></g>'
            % (FONT, anchor, x, y, size, color, zh, x, y + size * .95, int(size * .62), sub, en))


def main():
    rnd = random.Random(20261203)
    o = []
    o.append('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" '
             'aria-label="用北斗七星找北極星：勺口兩顆指極星往上延伸 5 倍，就到小熊座勺柄尖端的北極星">' % (W, H, W, H))
    o.append('''<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#050b24"/><stop offset=".45" stop-color="#0d1d4a"/>
    <stop offset=".72" stop-color="#1f3a78"/><stop offset=".86" stop-color="#4b5a8f"/>
    <stop offset=".93" stop-color="#c98a5b"/><stop offset="1" stop-color="#f2b56b"/>
  </linearGradient>
  <radialGradient id="glow"><stop offset="0" stop-color="#fff6c8" stop-opacity=".95"/>
    <stop offset=".35" stop-color="#ffe08a" stop-opacity=".35"/><stop offset="1" stop-color="#ffe08a" stop-opacity="0"/></radialGradient>
  <radialGradient id="polarisGlow"><stop offset="0" stop-color="#ffffff"/><stop offset=".18" stop-color="#fff3b0" stop-opacity=".9"/>
    <stop offset=".5" stop-color="#ffd54f" stop-opacity=".28"/><stop offset="1" stop-color="#ffd54f" stop-opacity="0"/></radialGradient>
  <linearGradient id="milky" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#8fb3ff" stop-opacity="0"/>
    <stop offset=".5" stop-color="#b9c8ff" stop-opacity=".16"/><stop offset="1" stop-color="#8fb3ff" stop-opacity="0"/></linearGradient>
  <filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="18"/></filter>
  <marker id="arrow" viewBox="0 0 12 12" refX="10" refY="6" markerWidth="9" markerHeight="9" orient="auto">
    <path d="M1 1L11 6L1 11Z" fill="#ffd54f"/></marker>
</defs>''')
    o.append('<rect width="%d" height="%d" rx="28" fill="url(#sky)"/>' % (W, H))
    # 銀河：一條斜斜的淡光帶
    o.append('<path d="M-40 520 C 220 380, 520 300, 1000 40 L 1000 160 C 560 400, 260 480, -40 640 Z" fill="url(#milky)" filter="url(#soft)"/>')

    # 背景小星星（避開標籤的位置，不然字會花）
    keep_out = [(60, 476, 300, 556), (560, 60, 900, 135), (350, 290, 580, 350), (470, 500, 720, 620), (580, 405, 760, 470)]
    def near_guide(x, y, gap=26):                       # 黃色虛線兩旁也空出來，免得星星蓋到刻度
        vx, vy = polaris[0] - merak[0], polaris[1] - merak[1]
        t = max(0, min(1, ((x - merak[0]) * vx + (y - merak[1]) * vy) / (vx * vx + vy * vy)))
        return math.hypot(x - merak[0] - t * vx, y - merak[1] - t * vy) < gap
    for _ in range(260):
        x, y = rnd.uniform(14, W - 14), rnd.uniform(14, H * .78)
        if any(a <= x <= c and b <= y <= d for a, b, c, d in keep_out) or near_guide(x, y): continue
        r = rnd.choice([.6, .7, .8, .9, 1.0, 1.2, 1.4, 1.7])
        op = rnd.uniform(.35, .95) * (1 - y / (H * 1.25))
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#ffffff" opacity="%.2f"/>' % (x, y, r, op))
    for _ in range(10):
        x, y = rnd.uniform(40, W - 40), rnd.uniform(30, H * .55)
        if any(a <= x <= c and b <= y <= d for a, b, c, d in keep_out) or near_guide(x, y, 40): continue
        o.append(sparkle(x, y, rnd.uniform(4, 7), '#dfe8ff'))

    # ── 指極星延伸線：Merak → Dubhe → … → Polaris，標 1～5 倍 ──
    dx, dy = (dubhe[0] - merak[0]), (dubhe[1] - merak[1])
    end = (polaris[0] - dx * .22, polaris[1] - dy * .22)
    o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#ffd54f" stroke-width="3.2" '
             'stroke-dasharray="10 9" stroke-linecap="round" marker-end="url(#arrow)" opacity=".95"/>' % (dubhe[0], dubhe[1], end[0], end[1]))
    o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#ff8a65" stroke-width="5" stroke-linecap="round"/>' % (merak + dubhe))
    nx, ny = -dy, dx                                    # 垂直方向（刻度）
    nl = math.hypot(nx, ny); nx, ny = nx / nl, ny / nl
    for k in range(2, 6):                               # 從 Dubhe 往上數：1～4 倍的刻度，第 5 倍就是北極星
        cx, cy = merak[0] + dx * k, merak[1] + dy * k
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#ffd54f" stroke-width="2.5" stroke-linecap="round"/>'
                 % (cx - nx * 9, cy - ny * 9, cx + nx * 9, cy + ny * 9))
        o.append('<text x="%.1f" y="%.1f" font-family="%s" font-size="22" font-weight="900" fill="#ffe082" '
                 'paint-order="stroke" stroke="#0b1530" stroke-width="4">%d</text>' % (cx + nx * 16, cy + ny * 16 + 6, FONT, k - 1))
    o.append('<text x="%.1f" y="%.1f" font-family="%s" font-size="22" font-weight="900" fill="#fff3b0" '
             'paint-order="stroke" stroke="#0b1530" stroke-width="5">5</text>' % (polaris[0] + 30, polaris[1] + 40, FONT))
    mx, my = (merak[0] + dubhe[0]) / 2, (merak[1] + dubhe[1]) / 2
    o.append('<g font-family="%s" paint-order="stroke" stroke="#0b1530" stroke-width="5" stroke-linejoin="round">'
             '<text x="%.1f" y="%.1f" font-size="23" font-weight="900" fill="#ffab91">量尺：1 倍</text></g>' % (FONT, mx + 22, my + 10))
    # 「往上拉 5 倍」的說明
    o.append('<g font-family="%s" paint-order="stroke" stroke="#0b1530" stroke-width="6" stroke-linejoin="round">'
             '<text x="604" y="420" font-size="24" font-weight="900" fill="#ffd54f">再往上拉 5 倍</text>'
             '<text x="604" y="448" font-size="19" font-weight="700" fill="#ffe9a8">go 5 times as far</text></g>' % FONT)

    # ── 北斗七星 ──
    pts = ' '.join('%.1f,%.1f' % p for p in big)
    o.append('<polyline points="%s" fill="none" stroke="#9ec5ff" stroke-width="2.2" stroke-dasharray="6 7" opacity=".85"/>' % pts)
    for p in [alkaid, mizar, alioth, megrez, phecda]:
        o.append(star(p[0], p[1], 5.2, '#ffffff', glow=4.2))
    for p in [dubhe, merak]:                            # 指極星：暖色、大一點
        o.append(star(p[0], p[1], 6.6, '#ffe7a3', glow=5))
    # 小熊座
    o.append('<polygon points="%s" fill="none" stroke="#c5b3ff" stroke-width="2" stroke-dasharray="6 7" opacity=".85"/>'
             % ' '.join('%.1f,%.1f' % p for p in little_bowl))
    o.append('<polyline points="%s" fill="none" stroke="#c5b3ff" stroke-width="2" stroke-dasharray="6 7" opacity=".85"/>'
             % ' '.join('%.1f,%.1f' % p for p in little_handle))
    for p in little_bowl + little_handle[1:3]:
        o.append(star(p[0], p[1], 3.8, '#eef0ff', glow=3.6))
    # 北極星：最亮、會發光
    o.append('<circle cx="%d" cy="%d" r="62" fill="url(#polarisGlow)"/>' % polaris)
    o.append(sparkle(polaris[0], polaris[1], 30, '#fffbe6'))
    o.append(star(polaris[0], polaris[1], 7.5, '#ffffff'))

    # ── 地平線：山丘、松樹、看星星的小女孩和狗 ──
    o.append('<path d="M0 640 C 120 610, 230 628, 330 618 C 450 606, 560 640, 700 628 C 800 620, 880 600, 960 612 L960 720 L0 720Z" fill="#0b1226"/>')
    o.append('<path d="M0 668 C 160 650, 330 676, 520 662 C 700 650, 820 676, 960 664 L960 720 L0 720Z" fill="#070c1a"/>')
    for x, y, h in [(40, 634, 46), (70, 630, 62), (100, 636, 40), (842, 612, 58), (874, 608, 74), (906, 614, 50), (930, 618, 38)]:
        o.append('<path d="M%d %dL%d %dL%d %dZ" fill="#070c1a"/>' % (x - h * .32, y + 4, x, y - h, x + h * .32, y + 4))
    # 小女孩（往北極星方向指）＋坐著的小狗，站在中間的小山丘上
    gx, gy = 640, 630
    c = '#070c1a'
    o.append('<g fill="%s" stroke="none">' % c)
    o.append('<circle cx="%d" cy="%d" r="10"/>' % (gx, gy - 52))                              # 頭
    o.append('<path d="M%d %d q8 -2 9 6 q-4 2 -9 -6z"/>' % (gx + 6, gy - 60))                  # 馬尾
    o.append('<path d="M%d %d q-15 4 -17 36 h34 q-2 -32 -17 -36z"/>' % (gx, gy - 42))           # 洋裝
    o.append('<rect x="%d" y="%d" width="5" height="12" rx="2"/><rect x="%d" y="%d" width="5" height="12" rx="2"/>' % (gx - 8, gy - 7, gx + 3, gy - 7))
    o.append('</g>')
    o.append('<path d="M%d %d l20 -22" stroke="%s" stroke-width="5" stroke-linecap="round"/>' % (gx + 6, gy - 36, c))   # 舉起來指的手
    o.append('<circle cx="%d" cy="%d" r="3.6" fill="%s"/>' % (gx + 27, gy - 59, c))
    dx0, dy0 = gx - 52, gy                                                                       # 小狗坐著抬頭
    o.append('<g fill="%s">' % c)
    o.append('<ellipse cx="%d" cy="%d" rx="13" ry="11"/>' % (dx0, dy0 - 10))                    # 身體
    o.append('<circle cx="%d" cy="%d" r="8"/>' % (dx0 + 9, dy0 - 26))                           # 頭
    o.append('<path d="M%d %d l11 -4 l-3 7z"/>' % (dx0 + 14, dy0 - 27))                         # 鼻子朝上
    o.append('<path d="M%d %d l-4 -12 l8 6z"/>' % (dx0 + 5, dy0 - 31))                          # 耳朵
    o.append('<path d="M%d %d q-12 -2 -14 -14" stroke="%s" stroke-width="4" fill="none" stroke-linecap="round"/>' % (dx0 - 11, dy0 - 6, c))  # 尾巴
    o.append('</g>')
    # 北方
    o.append('<g font-family="%s" text-anchor="middle"><text x="%d" y="704" font-size="24" font-weight="900" fill="#ffe082">⬆ 北方 North</text></g>' % (FONT, polaris[0]))

    # ── 大字標籤 ──
    o.append(label(polaris[0] + 4, polaris[1] - 52, '北極星', 'Polaris (North Star)', size=30, color='#fff6c8', sub='#ffe082'))
    o.append(label(462, 324, '小熊座', 'Ursa Minor (Little Dipper)', size=28, color='#e3dbff', sub='#c5b3ff'))
    o.append(label(176, 508, '北斗七星', 'Ursa Major (Big Dipper)', size=28, color='#ffffff', sub='#9ec5ff'))
    o.append(label(dubhe[0] + 22, dubhe[1] - 8, 'Dubhe', '指極星', anchor='start', size=24, color='#ffe7a3', sub='#ffd180'))
    o.append(label(merak[0] + 22, merak[1] + 10, 'Merak', '指極星', anchor='start', size=24, color='#ffe7a3', sub='#ffd180'))
    o.append('</svg>')
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, 'w', encoding='utf-8').write('\n'.join(o))
    print(OUT, os.path.getsize(OUT), 'bytes')


if __name__ == '__main__':
    main()
