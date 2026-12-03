# -*- coding: utf-8 -*-
# Our Night Sky: Stars, Comets, and Meteors（myON，Kelly Ly）學習單資料。
# 句子、中文、單字、KK、英文解釋、文法、小遊戲都來自媽媽做的那份（2026-12-03 上傳的單檔 HTML），
# 轉成和其他課一樣的格式：python3 tools/lessons/build.py nightsky --zy
# 插圖是那份檔案裡內嵌的三張示意插圖，縮成 960px 放在 lesson_img/。
# 原檔還引用了一張外部網站（600camp.com）的星空照片，有版權又是盜連，沒有放進來。

META = dict(
  out='lesson_night_sky.html',
  key='nightsky',
  tag='myON',
  emoji='🌠',
  title='Our Night Sky: Stars, Comets, and Meteors',
  zh_title='我們的夜空',
  source='myON，Kelly Ly，媽媽整理的 22 句、34 字',
  weeks='myON',
  style='夜空流星風',
  hero='lesson_img/nightsky_cover.webp',
  tip_example='<b>pictures</b> 是 <b>picture</b> 的複數、<b>brighter</b> 是 <b>bright</b> 的比較級',
  tip_list='一共 5 個：<b>atmosphere、constellation、meteor、telescope、universe</b>，這 5 個一定要會。',
  cycle='🔭 望遠鏡看夜空 → ⭐ 星星是發光氣體球 → ☀️ 太陽最近 → ✨ 星座 → 🐻 北斗七星找北極星 → ☄️ 流星衝進大氣層 → 🌠 shooting star',
  # 星星不讀輕聲、「光和熱」的和是 ㄏㄜˊ、「數十億／大多數」的數是 ㄕㄨˋ
  fix={'星': 'ㄒㄧㄥ', '和': 'ㄏㄜˊ', '都': 'ㄉㄡ', '著': 'ㄓㄜ˙', '得': 'ㄉㄜ˙', '數': 'ㄕㄨˋ'},
  challenge=dict(
    title='是星星、星座，還是流星？ Star, Constellation, or Meteor?',
    intro='讀一句描述，選它是哪一種。',
    ask='這句話在說哪一種？',
    win='妳是夜空小專家！',
    cats=[['star', '⭐', 'Star', '#f9a825'], ['constellation', '✨', 'Constellation', '#7e57c2'], ['meteor', '☄️', 'Meteor', '#ef6c00']],
  ),
  # 媽媽原版的「怎麼用北斗七星找北極星？」一整段。原本的圖是外部網站的星空照片，
  # 換成自己畫的 lesson_img/big_dipper.svg（tools/lessons/draw_big_dipper.py 產生）
  feature=dict(
    zhuyin=True,                      # 中文說明裡康軒一年級還沒學過的字加注音（tools/lessons/known_chars.txt）
    fix={'數': 'ㄕㄨˇ', '量': 'ㄌㄧㄤˊ'},   # 「往上數」是動詞 ㄕㄨˇ（課文的「數十億」才是 ㄕㄨˋ）、「量一量／量尺」是 ㄌㄧㄤˊ
    title='🐻 怎麼用北斗七星找北極星？',
    lead='口訣：先找勺子 → 找勺口兩顆指極星 Dubhe、Merak → 往上延伸約 5 倍距離 → 就是北極星 Polaris！',
    text='勺口兩顆星的距離算 1 倍，往同一個方向再拉 5 倍，才會到北極星，不是直接跳到旁邊的小熊座。'
         '北極星在小熊座（Ursa Minor，也叫 Little Dipper）勺柄的尖端，差不多一直指著正北方，迷路時就是靠它找方向。',
    img='lesson_img/big_dipper.svg',
    alt='星圖：北斗七星勺口的兩顆指極星往上延伸 5 倍，就到小熊座勺柄尖端的北極星',
    chips=['⭐ 北斗七星 • Ursa Major', '✨ 小熊座 • Ursa Minor', '🧭 北極星 • Polaris'],
    after='<div><b>怎麼看：</b>左下那組勺子是北斗七星，右上那組小一點的勺子是小熊座，小熊座勺柄尖端那顆最亮的就是北極星。'
          '先量一量勺口 Merak → Dubhe 有多長（紅色那一段，算 1 倍），再沿著黃色虛線往上數 1、2、3、4、5，第 5 倍就到北極星。</div>',
  ),
  extra=[
    ('🗣️ 唸給媽媽聽', '挑一個小標題（Shining Stars / Constellations / Meteors / Shooting Stars），把那一段唸給媽媽聽，再用中文說說答案是什麼。'),
    ('🔭 今晚看星星', '晚上和爸媽一起看天空：最亮的是星星還是行星？能不能連連看，想像出一個星座？有沒有看到一閃而過的流星？記得許願！'),
    ('✍️ 拼拼看 ⭐', '媽媽唸 constellation、atmosphere、telescope、meteor、universe，妳拼出來，再點卡片對答案。'),
  ],
)

SECTIONS = [
  dict(id='A', emoji='🔭', zh='用望遠鏡看夜空', en='Look with a Telescope', desc='天上那些亮亮的是什麼？', range=(1, 6), color='#3949ab', img='lesson_img/nightsky_stars.webp'),
  dict(id='B', emoji='⭐', zh='閃亮的星星', en='Shining Stars', desc='一大球發光的氣體，宇宙裡有好幾十億顆', range=(7, 10), color='#f9a825'),
  dict(id='C', emoji='☀️', zh='太陽', en='The Sun', desc='離地球最近的星星', range=(11, 12), color='#ef6c00'),
  dict(id='D', emoji='✨', zh='星座', en='Constellations', desc='把星星連起來變成圖畫', range=(13, 15), color='#8e24aa'),
  dict(id='E', emoji='🐻', zh='北斗七星', en='The Big Dipper', desc='跟著它找到北極星', range=(16, 18), color='#00897b'),
  dict(id='F', emoji='☄️', zh='流星', en='Meteors', desc='飛進大氣層的大石塊', range=(19, 20), color='#d84315'),
  dict(id='G', emoji='🌠', zh='流星劃過天空', en='Shooting Stars', desc='燒出一道亮亮的光，記得許願！', range=(21, 23), color='#1e88e5', img='lesson_img/nightsky_meteor.webp'),
]

S = [
  ('Our Night Sky: Stars, Comets, and Meteors', '我們的夜空：星星、彗星和流星（書名）', ['comet']),
  ('Look in the night sky with a telescope.', '用望遠鏡看看夜空。', ['telescope']),
  ('What do you see?', '你看到了什麼？', []),
  ('Why are some objects brighter than others?', '為什麼有些物體會比其他物體更亮？', ['object', 'bright']),
  ("These shiny shapes aren't just funny objects in the sky.", '這些閃亮的形狀不只是天空中好玩的物體。', ['shiny', 'shape', 'object']),
  ('They can be stars, constellations, or meteors!', '它們可能是星星、星座，或是流星！', ['star', 'constellations', 'meteors']),
  ('A star is a big ball of glowing gas.', '星星是一大球發光的氣體。', ['star=star', 'glowing', 'gas']),
  ('Some stars are close and we can see them from Earth.', '有些星星很近，我們可以從地球看到它們。', ['star']),
  ('Some stars are very far away.', '有些星星非常遙遠。', ['star']),
  ('There are billions of stars in the universe.', '宇宙中有數十億顆星星。', ['billions', 'star', 'universe']),
  ('The closest star to Earth is the Sun.', '離地球最近的星星就是太陽。', ['star=star']),
  ('Everything on the planet needs the light and heat from the Sun to live.', '地球上的一切都需要太陽的光和熱才能活著。', ['planet', 'light', 'heat', 'live']),
  ('Long ago, people would look in the night sky and connect the stars to make pictures.', '很久以前，人們會看著夜空，把星星連起來變成圖畫。', ['connect', 'star', 'picture']),
  ('They would name the pictures they saw in the sky.', '他們會幫在天空中看到的圖畫取名字。', ['picture']),
  ('These groups of stars are called constellations.', '這些一群群的星星就叫做星座。', ['group', 'star', 'constellations']),
  ('The Big Dipper is one of the many constellations in the night sky.', '北斗七星是夜空中眾多星座之一。', ['big-dipper', 'constellations']),
  ('It helps us find the North Star.', '它幫助我們找到北極星。', ['north-star']),
  ('When people are lost, they look for the North Star to find their way.', '當人們迷路時，他們會找北極星來找到路。', ['lost', 'north-star']),
  ('Meteors are also found in space and can be seen at night if we are lucky.', '流星也可以在太空中找到，如果我們夠幸運，晚上就能看到。', ['meteors=Meteors', 'space', 'lucky']),
  ("Meteors are chunks of rock that fly into the Earth's atmosphere.", '流星是一大塊一大塊的岩石，飛進地球的大氣層。', ['meteors=Meteors', 'chunk', 'rock', 'atmosphere']),
  ('Most meteors will burn in the atmosphere and make a bright streak of light.', '大多數流星會在大氣層中燃燒，並形成一道明亮的光。', ['meteors', 'burn', 'atmosphere', 'bright=bright', 'streak']),
  ('Sometimes people call this a shooting star!', '有時候人們把這個叫做流星！', ['shooting-star']),
  ('When you are at home on a clear night, look into the sky, and you could imagine some neat pictures with stars, constellations, or even a shooting star!', '當你在家，遇到晴朗的夜晚，抬頭看看天空，你可以想像一些很棒的圖畫，有星星、星座，甚至還有一顆流星！', ['clear', 'imagine', 'neat', 'star', 'constellations', 'shooting-star']),
]

# id: (課本寫法, 原形, KK原形, KK課本, 中文, 差異, 技巧, 週次)
W = {
  'atmosphere': ('atmosphere', 'atmosphere', '[ˋætməˌsfɪr]', '[ˋætməˌsfɪr]', '大氣層', '原形就是課本的樣子', '英文解釋：the air around the Earth', '單字'),
  'constellations': ('constellations', 'constellation', '[ˌkɑnstəˋleʃən]', '[ˌkɑnstəˋleʃənz]', '星座', 'constellations 是 constellation 的複數', '英文解釋：a group of stars that makes a picture', '單字'),
  'meteors': ('meteors', 'meteor', '[ˋmitiɚ]', '[ˋmitɪɚz]', '流星', 'meteors 是 meteor 的複數', "英文解釋：a chunk of rock that flies into Earth's atmosphere", '單字'),
  'telescope': ('telescope', 'telescope', '[ˋtɛləˌskop]', '[ˋtɛləˌskop]', '望遠鏡', '原形就是課本的樣子', '英文解釋：a tool to look at far things in the sky', '單字'),
  'universe': ('universe', 'universe', '[ˋjunəˌvɝs]', '[ˋjunəˌvɝs]', '宇宙', '原形就是課本的樣子', '英文解釋：everything in space — all stars and planets', '單字'),
  'star': ('stars', 'star', '[stɑr]', '[stɑrz]', '星星', 'stars 是 star 的複數。課文後面還會看到 star', '英文解釋：a big ball of glowing gas', ''),
  'comet': ('Comets', 'comet', '[ˋkɑmət]', '[ˋkɑmɪts]', '彗星', 'Comets 是 comet 的複數；C 大寫是因為在書名裡', '英文解釋：a ball of ice and rock in space (書名用字)', ''),
  'glowing': ('glowing', 'glow', '[ˋɡloɪŋ]', '[ˋgloɪŋ]', '發光的', 'glowing 是 glow 加 ing：正在發光的', '英文解釋：shining with light; glow = 發光', ''),
  'gas': ('gas', 'gas', '[ɡæs]', '[ɡæs]', '氣體', '原形就是課本的樣子', '英文解釋：air-like stuff; 複數 gases', ''),
  'billions': ('billions', 'billion', '[ˋbɪljən]', '[ˋbɪljənz]', '數十億', 'billions 是 billion 的複數：billions of… 好幾十億的…', '英文解釋：a very, very big number', ''),
  'planet': ('planet', 'planet', '[ˋplænət]', '[ˋplænət]', '行星', '原形就是課本的樣子', '英文解釋：a round world that goes around a star', ''),
  'bright': ('brighter', 'bright', '[braɪt]', '[ˋbraɪtɚ]', '明亮的', 'brighter 是 bright 的比較級：更亮。課文後面還會看到 bright', '英文解釋：shining a lot; 比較級 brighter = 更亮', ''),
  'object': ('objects', 'object', '[ˋɑbdʒɪkt]', '[ˋɑbdʒɪkts]', '物體', 'objects 是 object 的複數', '英文解釋：a thing you can see', ''),
  'shiny': ('shiny', 'shiny', '[ˋʃaɪni]', '[ˋʃaɪni]', '閃亮的', '原形就是課本的樣子', '英文解釋：shining brightly', ''),
  'shape': ('shapes', 'shape', '[ʃep]', '[ʃeps]', '形狀', 'shapes 是 shape 的複數', '英文解釋：what something looks like', ''),
  'connect': ('connect', 'connect', '[kəˋnɛkt]', '[kəˋnɛkt]', '連接', '原形就是課本的樣子', '英文解釋：to join together', ''),
  'picture': ('pictures', 'picture', '[ˋpɪktʃɚ]', '[ˋpɪktʃɚz]', '圖畫', 'pictures 是 picture 的複數', '英文解釋：a drawing or image', ''),
  'group': ('groups', 'group', '[ɡrup]', '[grups]', '一群', 'groups 是 group 的複數', '英文解釋：many things together', ''),
  'north-star': ('North Star', 'North Star', '[nɔrθ stɑr]', '[nɔrθ stɑr]', '北極星', '原形就是課本的樣子', '英文解釋：the star that shows north', ''),
  'big-dipper': ('Big Dipper', 'Big Dipper', '[bɪɡ ˋdɪpɚ]', '[bɪɡ ˋdɪpɚ]', '北斗七星', '原形就是課本的樣子', '英文解釋：a famous constellation like a dipper', ''),
  'chunk': ('chunks', 'chunk', '[tʃʌŋk]', '[tʃʌŋks]', '一大塊', 'chunks 是 chunk 的複數', '英文解釋：a big piece of something', ''),
  'rock': ('rock', 'rock', '[rɑk]', '[rɑk]', '岩石', '原形就是課本的樣子', '英文解釋：a hard stone', ''),
  'burn': ('burn', 'burn', '[bɝn]', '[bɝn]', '燃燒', '原形就是課本的樣子', '英文解釋：to be on fire', ''),
  'streak': ('streak', 'streak', '[strik]', '[strik]', '一道光 / 條紋', '原形就是課本的樣子', '英文解釋：a long line of light', ''),
  'shooting-star': ('shooting star', 'shooting star', '[ˋʃutɪŋ stɑr]', '[ˋʃutɪŋ stɑr]', '流星', '原形就是課本的樣子', '英文解釋：another name for a meteor you see', ''),
  'clear': ('clear', 'clear', '[klɪr]', '[klɪr]', '晴朗的', '原形就是課本的樣子', '英文解釋：no clouds, easy to see', ''),
  'imagine': ('imagine', 'imagine', '[ɪˋmædʒən]', '[ɪˋmædʒən]', '想像', '原形就是課本的樣子', '英文解釋：to picture in your mind', ''),
  'neat': ('neat', 'neat', '[nit]', '[nit]', '很棒的', '原形就是課本的樣子', '英文解釋：cool, wonderful', ''),
  'lucky': ('lucky', 'lucky', '[ˋlʌki]', '[ˋlʌki]', '幸運的', '原形就是課本的樣子', '英文解釋：having good luck', ''),
  'lost': ('lost', 'lost', '[lɔst]', '[lɔst]', '迷路的', 'lost 是 lose（弄丟）的過去分詞，這裡當形容詞「迷路的」', '英文解釋：not knowing where you are', ''),
  'space': ('space', 'space', '[spes]', '[spes]', '太空', '原形就是課本的樣子', '英文解釋：the place beyond Earth', ''),
  'heat': ('heat', 'heat', '[hit]', '[hit]', '熱', '原形就是課本的樣子', '英文解釋：warmth', ''),
  'light': ('light', 'light', '[laɪt]', '[laɪt]', '光', '原形就是課本的樣子', '英文解釋：brightness from the Sun or stars', ''),
  'live': ('live', 'live', '[lɪv]', '[lɪv]', '生活 / 活著', '原形就是課本的樣子', '英文解釋：to be alive', ''),
}

EXTRA = {}

GRAMMAR = [
 ('1) a / an + 名詞', 'a <b>telescope</b>、a <b>star</b>、a <b>big ball</b>、a <b>shooting star</b>：一個東西，前面放 a。'),
 ('2) Some… Some… 對比', '<b>Some</b> stars are close… <b>Some</b> stars are very far away. —— 「有些…有些…」，把兩種不一樣的放在一起比。'),
 ('3) 比較級 -er：brighter', 'bright → <b>brighter</b>「更亮」。Why are some objects <b>brighter than</b> others? 比較兩個東西用 than。'),
 ('4) be called：叫做…', 'These groups of stars <b>are called</b> constellations. / Sometimes people <b>call</b> this a shooting star!'),
 ('5) When 說「…的時候」', '<b>When</b> people are lost, they look for the North Star. / <b>When</b> you are at home on a clear night, look into the sky…'),
 ('6) 複數 -s', 'picture → <b>pictures</b>、star → <b>stars</b>、object → <b>objects</b>、group → <b>groups</b>。s 要跟著整個字一起看，不要拆開。'),
]

EVENTS = [
  ('🔥', 'A big ball of glowing gas. It gives light.', 'star'),
  ('✨', 'Many stars connected to make a picture, like the Big Dipper.', 'constellation'),
  ('🪨', "A chunk of rock that flies into Earth's atmosphere and burns.", 'meteor'),
  ('🧭', 'It helps lost people find their way. It is in the Little Dipper.', 'star'),
  ('🌠', 'When it burns, it makes a bright streak. People call it a shooting star.', 'meteor'),
  ('🖼️', 'Long ago, people named the pictures they saw in the sky. What are they?', 'constellation'),
  ('☀️', 'The closest one to Earth is the Sun.', 'star'),
  ('🐻', 'The Big Dipper is one of them.', 'constellation'),
  ('🔥', 'Most of them burn in the atmosphere.', 'meteor'),
  ('🌌', 'There are billions of them in the universe.', 'star'),
]
