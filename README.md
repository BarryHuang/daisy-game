# daisy-game

給 Daisy 的英文學習 PWA。多個獨立 HTML 頁面，共用資料與樣式，用 Firebase
Realtime Database 跨裝置同步，倉鼠寵物當獎勵層。

---

## 使用者是誰（所有設計決策的前提）

- 七歲，就讀雙語國際學校
- **英文閱讀** ≈ 台灣國中一年級程度
- **中文是母語，口語流利**；但**識字**只有小一升小二程度
- 學校用 **myON** 出線上閱讀作業。**myON 的閱讀器選不起字**，所以瀏覽器
  擴充功能、bookmarklet 這類注入式方案全部無效
- 目前和家長一起讀，未來會自己讀

**核心洞察**：她聽得懂「驚訝」，只是不認得那兩個字。所以**每個中文字都標注音
就是完整解答**——注音不是輔助功能，它是產品本身。

---

## 檔案結構

### 資料層
| 檔案 | 內容 |
|---|---|
| `words.js` | 她的課堂單字（FET Spelling / CET Vocabulary 按週，Santa Sleigh 這種讀本單元按組）。`wordEntries` 是主資料，每個字可有多個義項、注音逐字對齊。`wordTranslations` 由它自動產生，供舊遊戲使用 |
| `cedict.js` | 4.8 MB（gzip 1.75 MB），71,753 個中文詞、68,664 個英文查詢鍵。整部 CC-CEDICT，無門檻（CC BY-SA 4.0） |
| `firebase-config.js` | 全站唯一一份 Firebase 設定 + 延遲載入 SDK |
| `exams.js` | 測驗題庫的學期登錄表。題庫綁學期，舊的留著當參考但不再是預設 |

### 共用模組
| 檔案 | 用途 |
|---|---|
| `zhuyin.js` | 直排注音渲染器（台灣課本排法），樣式自動注入 |
| `inflect.js` | 詞形還原：產生候選字形再去索引裡試。含英式→美式拼法 |
| `lookups.js` | 記錄查過的單字。先寫 localStorage，有登入才同步雲端 |
| `wordlists.js` | 她自己建的單字卡清單。在字典加字，會出現在 `flashcards.html` 和遊戲選單 |
| `mastery.js` | 每個字的答對／答錯／連對次數，加上 v2 的**間隔複習**：每個題型（see / hear / spell / use）一個 Leitner 盒，同一題型一天最多升一盒。v1 的 `isMastered` / `getWeakWords` 語意不變。第一次載入會把舊資料備份到 `daisy_mastery_v1_backup` 再遷移 |
| `calendar.js` | 學期日曆：今天是第幾週、這週學哪一組、哪天考試、複習週要複習哪幾週。換學期改 `TERM`；放假週填進 `skipWeeks` |
| `rewards.js` | `awardCoins()`：遊戲把金幣加進倉鼠存檔。用 transaction，因為倉鼠頁可能同時開著並整包寫回 `petData` |
| `wordset.js` | 進遊戲時隨機挑一組單字集。`pickRandomCategory()` / `applyPendingWeek()` 各加一行，見下面第 13 條 |
| `audio.js` | 音效（`sfx/*.wav`）與背景音樂（Web Audio 即時演奏）。`menu.js` 會自動載入，每一頁都有 |
| `cloze_quiz.js` | 選擇填空／聽寫測驗引擎。測驗頁只放題目，版面和計分都在這裡 |
| `passage_cloze.js` | 整段克漏字引擎（文章挖空 + 單字庫） |

### 練習中心（`daisy_practice.html`）

選單原本把 19 張測驗卷平舖在「練習與測驗」底下，其中 12 張是長得一模一樣的
「Wk N 填空」—— 而課表的 CET 排到 Wk 20。**線性列下去不可能收斂**，所以全部
收進這一頁，選單只留「練習中心」和「錯題本」兩個入口（41 項 → 24 項）。

順便解決選單給不了的東西：每張卡顯示**那一週的熟練進度**（10 個字學會幾個，
`isMastered()` 數的），她才看得出哪張還沒寫、哪張已經全會了。三種狀態：

- `還沒練過` —— 這一週的字一個都還沒碰過
- `學會 5 / 10` —— 碰過，綠條顯示比例
- `全部學會` + 🎓 —— 整週畢業，卡片轉綠

新增卷子只要在這一頁的 `PAPERS` 表加一行（檔名 + 對應 `words.js` 的哪一組），
**選單完全不用改**。

⚠️ 踩過：`.rowlink` 裡的 `.tt` / `.dd` 是 `<span>`，不給 `display:block`
的話標題和說明會疊在同一行。

### 導覽
主頁是 `daisy_hamster.html`（PWA 的 `start_url` 也指這裡）。
`menu.js` 在每一頁左上角注入浮動下拉選單，那就是全站導覽——
沒有獨立的首頁，`index.html` 只是把網站根目錄轉址到倉鼠頁
（Pages 根目錄需要有 index.html，否則會退回渲染 README）。

### 頁面
`daisy_dictionary.html`（查單字）· `wordbook.html`（單字總表）·
`story_hub.html`（課文）· `daisy_hamster.html`（主遊戲）·
`parent_dashboard.html` · `words_review.html`（注音校對工具）

`wordbook.html` 是給她自己翻的總表：課表 523 個字（外加她的單字卡和查過的字），
可搜尋英文或中文、依課表或字母排序、只看要加強的；每個字顯示 emoji、中文加注音、
熟練度（✅ 學會／🔥 要加強／○ 沒練過），點一下會唸出來並展開例句。
家長後台的「還沒學會的字」是給爸媽看雲端紀錄的，兩者不重疊。

遊戲頁（都吃同一組題庫來源：本學期字表 → 她自建的清單 → 查過的字 → 弱字）：

| 頁面 | 練什麼 |
|---|---|
| `daisy_hangman.html` 猜單字 | 拼字 |
| `daisy_scramble.html` 字母重組 | 拼字 |
| `daisy_snake.html` 彩虹小蟲 | 拼字 |
| `daisy_hex.html` 圍貓貓 | 純益智，不練單字 |
| `daisy_memory.html` 翻翻樂 | 英文↔中文配對 |
| `daisy_whack.html` 打地鼠 | 聽發音／看中文，選對的字 |
| `daisy_boss.html` 弱字怪獸戰 | 弱字，一個字問三種題型 |
| `daisy_runner.html` 倉鼠跑酷 | 反射速度下的字義判斷 |
| `daisy_restaurant.html` 倉鼠餐廳 | 整句聽力＋食物與數量（菜單寫在頁面內，不吃課本字表） |
| `daisy_pusher.html` 單字推幣機 | 答對拿硬幣，再抓時機投；台面跨局累積不重鋪 |
| `daisy_claw.html` 單字夾娃娃 | 同上，外加瞄準；夾到的字留在收藏櫃 |

`daisy_multiply.html`（九九乘法）是唯一不吃單字表的頁面：左邊看整段乘法表、
點一格用中文唸出來，右邊做選擇題。它自己記熟練度（`localStorage["daisy_multiply"]`
＋ `users/<CODE>/multiply`），格式跟 `mastery.js` 一樣但**故意不共用** ——
`getWeakWords()` 不帶 pool 時會把整份資料倒給弱字怪獸戰當題庫，
`"7x8"` 混進去，遊戲會叫她拼一個不存在的單字。

### 倉鼠的家（`daisy_hamster.html` 的場景）

不是一張靜態背景圖，是一個橫向捲軸的小世界，做法接近 2D 平台遊戲：

| 東西 | 在哪 | 說明 |
|---|---|---|
| 天空 · 太陽 · 雲 | `.hamster-cage` 直屬 | 不捲動 |
| `.layer.far` / `.mid` | 籠子裡、世界外 | 視差 0.25 / 0.55，用 `translateX(-camX * k)` |
| `.world` | 寬 300%（三個螢幕） | 近景、平台、道具、倉鼠都在裡面，1:1 捲動 |
| `.layer.front` | 世界之後 | 視差 **1.35**，草叢會從倉鼠**前面**掠過，景深主要靠這層 |
| `.hamster-cage::after` | 最上層 | 時段色罩，`mix-blend-mode: multiply` |

四張背景 SVG（`habitat-far/mid/near/front.svg`）都是 **360 寬的磚**，用
`background-repeat: repeat-x` 平鋪。所以左右邊緣的高度必須一致，而且橫跨接縫的
東西（柵欄橫桿）要伸出 viewBox 之外讓它被切掉 —— 不然每隔一個螢幕就會看到一條縫。

平台與跳躍寫在 `PLATFORMS` 和 `physTick()`：

- `PLATFORMS` 的 `x1/x2` 是世界寬的比例，`y` 是**可用高度**（籠子高 − 倉鼠身高）
  的比例。用籠子高度算的話，矮螢幕上第二層的倉鼠會有半個身體被切在畫面外。
- 上層一定要和下層在 x 上重疊，倉鼠才爬得上去（`nextStepUp()` 只找「腳下這個 x
  跳得到的下一層」，沒有重疊就會在原地一直跳）。
- `physTick()` 是唯一會寫 `#hamster-wrapper` transform 的地方，所以 wrapper 的
  CSS transition 必須關掉。跑輪那段分鏡要自己控制 transform，開演前呼叫
  `physSuspend()`、結束後 `physResume()` 把倉鼠交還給重力。
- 迴圈沒事做會自己停（`physWake()` 才會再啟動），不會每秒 60 次空轉吃電。
- 倉鼠要畫在平台前面，層級得設在 `#hamster-wrapper` 上：wrapper 有 transform，
  自成一個堆疊脈絡，裡面 `.hamster-svg{z-index:2}` 對外不算數。

#### 地圖（`MAPS`）

倉鼠可以走到別的地方去。七張地圖：`home` 倉鼠的家（**室內**）· `garden` 後院草地 ·
`park` 大公園 · `street` 熱鬧街道 · `arcade` 遊戲中心（**室內**）· `fair` 遊樂園 ·
`beach` 陽光沙灘（500 金幣解鎖，沿用舊商店的 `unlocks.scenes`）。每張地圖 =（四層視差貼圖 + 一組平台 + 一組出入口 +
一組互動點 + 會探頭的小動物）。現在人在哪存在 `petData.map`。

`home` 是室內房間：壁紙直接畫在籠子的 `background`（`.indoor`），`room-far.svg`
只畫牆上掛的東西並保持透明，牆面往上就一路延伸出去，不會出現一條「牆的上緣」。
室內會隱藏雲和太陽、不下雨下雪，夜間色罩也比戶外輕（只是關燈）。

- 🗺️ 選單是**真的畫出來的一張鳥瞰地圖**（`world-map.svg`），風格參考安野光雅
  那類色鉛筆繪本：米白紙、淡淡的黃綠色塊、四百多棵小樹點成一叢一叢的森林、
  橘屋頂的小房子聚成村莊、成排的白楊木、淡土色的小路，沒有粗黑外框。

  **這張圖是程式產生的**，改圖改 `tools/build_world_map.py` 再跑一次：

  ```
  python3 tools/build_world_map.py
  ```

  為什麼不手寫 SVG：這種風格的重點就是「很多很小的東西」，四百多棵樹、
  三十幾間房子、成排的白楊木，手寫排不出來也改不動。
  程式會用固定亂數種子，所以每次產生的圖都一樣。
  跑完會印出 `WORLD_MAP_PINS` 要用的座標，**要貼回 `daisy_hamster.html`**。

  幾個讓它像繪本而不像遊戲 UI 的關鍵：色塊的不透明度都壓在 .3~.5 讓紙白透出來、
  再疊幾塊「留白的草原」、樹用叢生而不是均勻亂撒（均勻撒會變成綠色的雜訊）、
  最後用 `feTurbulence` 疊一層紙的顆粒，大色塊和道路則用 `feDisplacementMap`
  做手繪的抖動。

  順序就是遊戲裡走的順序：

  ```
  🏡 家 → 🌻 後院 → 🌳 公園 → 🏘️ 街道 → 🎮 遊戲中心 → 🎠 遊樂園 → 🏖️ 沙灘
  室內                                      室內                    (500 💰)
  ```

  `daisy_hamster.html` 只負責在圖上疊可以點的按鈕（`.wmap-pin`）：名牌、
  現在站的地方（橘圈 + 🐹）、還沒解鎖的鎖頭。座標寫在 `WORLD_MAP_PINS`，
  是那七個景點的中心換算成百分比（原圖 420×700）——
  **重跑產生器之後要把它印出來的數值貼回去**，不然名牌會跟景點對不起來。
  熱區故意不畫可見的圈：七個虛線圈散在地圖上很吵，也會蓋住插圖，
  真正的提示是底下的名牌。
  釘子的垂直位移是 `translateY(-29px)`（熱區的一半高）而不是 `-50%` ——
  用 `-50%` 會把底下的名牌一起算進去，熱區會整個浮到插圖上面。

- 走到場景最左／最右的門牌（`.gate`，世界的 10% / 90%）點一下，或用 🗺️ 選單直接跳。
  轉場是：走到門口 → 拉黑幕 → 換貼圖和平台 → 從對面那側進場 → 開幕走幾步。
- 拖曳背景可以左右看風景，放開還會滑一段（慣性）。籠子的 `touch-action` 一定要設
  `pan-y`（全螢幕時 `none`）—— 不設的話手機一碰就被瀏覽器接走去捲頁面，
  `pointermove` 直接斷掉，拖曳完全沒用；桌機滑鼠反而正常，所以很容易漏掉。
  手勢會先看哪一軸比較明顯：橫的算拖景並 `setPointerCapture`，直的就放手讓頁面捲。
- 四個道具（木屋／溜滑梯／跑輪／水瓶）只在 `home` 出現。在外面按跑輪或木屋，
  `ensureHome()` 會先把倉鼠送回家再演，不會按了沒反應。
- 平台的 x 要避開 0~16% 和 84~100%，不然門牌會被平台壓住。
- 新地圖的貼圖一樣是 360 寬的磚。前景層會蓋住畫面最下面約 26%，換算到磚上大約是
  `y > 141` —— 重點物件（公園的步道、沙灘的沙堡）都要畫在那條線以上，
  不然會整個被前景的草叢遮掉。

#### 遊戲中心（`cabinets`）

`arcade` 是一張室內地圖，擺了 12 台機台，每一台連到一個遊戲頁。倉鼠會走過去、
螢幕亮起來、跳進去，然後換頁。離開前先把 `petData.map` 存起來，玩完回來就站在同一間。
回來時 `sessionStorage["daisy_from_game"]` 還在，`welcomeBackFromGame()` 會讓倉鼠
彈出來慶祝一下並 +3 快樂。金幣是遊戲自己透過 `rewards.js` 的 `awardCoins()` 給的。

機台是獨立的 DOM（`.cabinet`），不是畫進背景磚 —— 背景磚只有三片，畫進去的話
最多只能擺三台，而且位置會跟著磚寬跑。二樓走道上還有四台，要跳上去才玩得到。

**怎麼回來**：`menu.js` 的 `addBackToHamster()` 會在遊戲頁長一顆「🐹 回倉鼠的家」，
判斷依據就是 `daisy_from_game` 這個旗標還在不在 —— 從 ☰ 選單直接點進遊戲的不會有，
免得在每一頁都多一顆按鈕擋畫面。按鈕放右上角而不是 ☰ 旁邊：每一頁的標題都置中靠上，
放左邊會把標題壓掉（實測「翻翻樂 Memory Match」的中文整個被蓋住）；出現 4 秒後
會縮成一顆圓的，長時間佔著右上角也很吵。

#### 遊樂設施（`rides`）

`fair` 遊樂園裡有四座設施：摩天輪、旋轉木馬、咖啡杯、碰碰車。
和互動點的差別：設施是**一段演出**，倉鼠會真的坐上去。演出期間
`physSuspend()`，`#hamster-wrapper` 的 transform 由設施的 rAF 迴圈逐幀寫。

加新設施要動兩張表：`RIDE_MARKUP[type]`（畫長相）和 `RIDE_PLAY[type]`（演出），
再到地圖的 `rides` 陣列加一筆。`useRide()` 本身不用改。

- **摩天輪**：每幀算圓周上的位置（`hamX` / `hamY`），CSS 只負責把輪框轉到同一個
  角度、吊艙再反向轉回來維持水平。沒人坐的時候也會慢慢轉。
  吊艙要**外層 `translate` + 內層 `rotate`** 兩個 `<g>`：CSS 的 `transform`
  會整個蓋掉 SVG 的 `transform` 屬性，寫在同一個 `<g>` 上 translate 會被洗掉，
  六個吊艙全部縮到輪心，畫面上完全看不到。
- **旋轉木馬**：繞柱子轉，不是平面來回跑。要有深度靠三件事——橢圓軌道
  （`rx` 遠大於 `ry`）、越後面越小（依 `cos` 的深度值縮放）、越後面越暗
  （`brightness`），再加上木馬本身的上下起伏，不然只是水平繞圈，一點都
  不像旋轉木馬。裝飾木馬和會動的木馬**共用同一組路徑**（`carouselHorse()`），
  差別只在前者畫在 SVG 裡、後者是 `.chorse` 元素；有人坐的時候前者淡出。
- **咖啡杯**：好玩的地方是「轉盤在轉，杯子自己又在轉」，兩個圓疊起來會走出
  外擺線，路徑忽近忽遠，比單純繞圈有趣得多。下車還會暈一下（`.dizzy`），
  那是整段的笑點，不要拿掉。
- **碰碰車**：車子是獨立的 `.rcar` 元素，和倉鼠一起逐幀移動；撞到就互相彈開、
  冒火花、震一下（`screenShake()` 一樣吃設定開關）。
- **`deckY` 和 `orbitY` 是兩回事**：前者是畫圖時腳踩的那條線，後者是真的繞行
  的軌道中心，要對準底座橢圓的圓心。混用的話最前面那個會浮在底座前緣上方
  十幾 px，看起來像懸空。
- **遊樂園的世界比別張地圖寬**（`.map-fair .world { width: 400% }`）：四座設施
  加起來佔世界寬的 67%，用 300% 會全部疊在一起。所有位置都是「世界寬的比例」
  算出來的，所以加寬不用改 JS —— 但視差層的寬度要夠：前景 600% ≥ 100% +
  300%×1.35 = 505% ✓。
- **演出期間前景層淡到 .38**（`.hamster-cage.riding`）。氣球和爆米花車就長在
  設施前面，不淡的話倉鼠整隻被擋住 —— 花了錢卻看不到，是最掃興的事。
- 坐上去要把倉鼠縮小（吊艙只有三十幾 px 寬），有兩個坑：
  ① `transform-origin` 要設 `50% 100%`，縮放後「腳的位置」才還是 `hamY`；
  ② 要加 `.acting`，否則待機的呼吸動畫 `hmIdle` 會蓋掉 inline transform，
  縮放根本不生效（實測倉鼠還是原尺寸，整個蓋住摩天輪）。

#### 互動點（`spots` / `SPOT_ACTS`）

每張地圖有 3~4 個可以點的地方。點一下 → 倉鼠走過去 → 演一小段 → 給獎勵 → 進冷卻。
冷卻時間存在 `petData.spots`（跟著雲端同步），不然她會站在冰淇淋攤前面連點到爆表。
獎勵寫在 `SPOT_ACTS`：`happy` / `hunger` / `clean` / `coins` / `cost` / `cd`（秒）。
圖示右上角會標徽章：有 `coins` 的標綠色 `+💰`、有 `cost` 的標橘色價錢，
她一眼就知道哪個賺錢、哪個要付費。

金幣的收支大致是這樣（賺的冷卻長、花的冷卻短，才不會變成靠打工刷錢）：

| 賺 | 收入 | 冷卻 | | 花 | 價錢 |
|---|---|---|---|---|---|
| 📰 送報紙（街道） | 8~14 | 20 分 | | 🍦 冰淇淋（街道） | 5 |
| 🎣 釣魚（公園） | 0~6 | 5 分 | | 🧁 蛋糕店（街道） | 12 |
| 📮 郵筒（街道） | 2~6 | 5 分 | | 🏄 衝浪（沙灘） | 15 |
| 🍀 幸運草（後院） | 0~4 | 5 分 | | 🎰 扭蛋機（遊戲中心） | 100 |
| 🪣 挖土（後院） | 0~3 | 4 分 | | | |
| 🐚 貝殼（沙灘） | 0~2 | 3 分 | | | |
| 🧺 收玩具（家） | 1~2 | 5 分 | | | |

真正的大宗收入是去遊戲中心玩單字遊戲（`awardCoins()`）—— 這是刻意的，
賺錢的主要方式就是背單字。

書櫃會抽一個單字唸出來，一半機率抽 `getWeakWords()` 的弱字 —— 養成和學習要連在一起。
注意 `words` 是 `{ 清單名: { 週: [字…] } }` 的**巢狀物件**，不是陣列。

互動點的位置用 `tile`/`tx`（第幾塊背景磚裡的第幾像素）而不是世界比例：家具是畫在
背景磚裡的，磚寬會跟著 `--scene-h` 縮放變，用固定比例的話一進全螢幕圖示就離開家具了。
`ty` 是家具底邊在磚裡的 y，換算成離地高度；下限是前景層高度 + 10，比它矮的圖示
會整個被前景遮掉（實測貝殼和花圃的圖示直接消失）。

#### 後院菜園（`farm` / `CROPS`）

後院有四塊田。買種子 → 種下去 → **隔天回來收成賣錢**。
這是整個遊戲唯一「今天做、明天才有結果」的設計，目的就是給她一個明天
還想打開 App 的理由。

- **刻意用日曆天，不是經過幾小時**。`farmDay()` 回傳 `20260921` 這種整數，
  `farmDayDiff()` 轉回 `Date` 再相減（跨月跨年才會對）。
  「今天種，明天來收」小二生一聽就懂，「再等 18 小時」不懂。
  代價是可以調手機時間作弊 —— 不管它，她要是想騙倉鼠那也是她的事。
- 作物四種，越貴的越慢也越賺：🥕8/1天/16~24、🌽14/1天/26~38、
  🍓22/2天/58~78、🎃35/2天/92~126。買不起的種子**不藏起來只壓灰**，
  看得到才知道要存錢買什麼。
- 資料存 `petData.farm`，key 是 `"garden:0"` 這種「地圖:第幾塊田」，
  所以之後別張地圖要開菜園不用改結構。
- 每 5 秒 `refreshPlots()` 一次，跨過午夜也靠它把「還要 1 天」變成「可以收了」。
- 進後院會 toast 一聲「菜園有 N 株可以收成了」，不然她不會想到要去看。
- 田的位置要避開 `spots`。小花叢的 x 是用磚寬算的（`tile`/`tx`），會隨場景縮放
  浮動到 .14 附近，所以田從 .215 才開始 —— 第一版放 .16，實測和花叢疊在一起。

#### 小動物朋友（`FRIENDS` / `GIFTS`）

柵欄後探頭的小動物以前只是背景動畫。現在牠們是朋友：可以送禮物、有好感度、
五顆愛心之後會每天回送東西。

- **牠們改成一直看得到**。原本是 17 秒才探頭兩秒（`pointer-events: none`），
  很可愛，但要在那兩秒內點中 —— 對小二生只是挫折。現在在柵欄後一直上下晃。
- 每隻有自己「最喜歡的禮物」，送對好感度加倍。四種禮物 🌰5 / 🍪12 / 🎀25 / 💐40。
- 一天一隻只能送一次（`farmDay()`，和菜園同一套）。升一顆愛心給 `愛心數×15` 金幣，
  那是送禮的主要報酬。
- **三顆愛心以上的朋友每天會自己回送金幣**（進地圖時）。這是「常常回來看看」
  的第二個理由（第一個是菜園），而且不用她做什麼，打開來就有好消息。
- 資料存 `petData.friends`，key 直接用 emoji，所以地圖設定裡的 `peekers` 不用改。

#### 公佈欄與每日挑戰（`QUEST_POOL`）

街上立了一座公佈欄，走過去點它就打開今日挑戰。

- 以前每日任務只能從角落那顆 📜 打開，而且永遠是同三件事（拼字 10 個、
  洗澡 1 次、餵食 3 次），獎勵 2~5 金幣 —— 小到不值得做。
- 現在每天從 11 件的池子裡抽三件，涵蓋世界裡每一種玩法（種菜、收成、送禮、
  坐設施、走訪地圖、玩遊戲、跑輪…），獎勵 6~16 金幣，**三件全做完再給 30**。
- **用日期當亂數種子**（`questRand(farmDay())`），同一天抽到的一定一樣。
  不這樣做的話每次重整都換一批，做到一半的進度就沒意義了。
- 改了題庫記得把 `QUEST_VERSION` +1，當天也會立刻換成新的。
- 「走訪 N 張地圖」算的是**不同的地圖**（`quests.seen`），不然在兩張之間
  來回跑十次就破關了。
- 公佈欄上的紅點 = 還有幾件沒做完，做完變綠勾。

#### 場景縮放（`--scene-h` / `--k`）

貼圖是 360×200 被拉成「360 寬 × 場景高」，所以場景一高，店面就被縱向拉長。
`sceneH()` 因此不是籠子高度：籠子矮時兩者相等，籠子變高（全螢幕）之後只跟著長
62%，其餘留給天空，並且封頂在 760px。磚寬也跟著 `--scene-h` 等比放大，比例才不會跑掉。

倉鼠和道具吃另一個倍率 `objK()`（上限 1.15）。籠子變高時「寬度」沒變，
倉鼠照背景倍率放大的話會佔掉三分之二個螢幕寬（實測 k=2.2 時整隻蓋住小木屋）。

#### 時段

`applyTimeOfDay()` 依真實時鐘加上 `.time-day` / `.time-sunset` / `.time-night`，
每 5 分鐘檢查一次。CSS 早就寫好天空、太陽變月亮、夜間色罩，但在這之前
**從來沒有人幫籠子加上這些 class**，整套是死的。
注意 `updatePetUI()` 以前會 `cage.className = 'hamster-cage'` 整個洗掉，
那會連時段、地圖、佈置模式的 class 一起清光——已經拿掉了。

### 主頁與倉鼠世界的關係

主頁（`daisy_hamster.html` 未進入世界時）**只有兩樣東西**：拼字遊戲，和一顆
「🐹 進入倉鼠世界」。整個養成介面（數值條、場景、一整面按鈕牆）都收在
`#pet-world` 裡，平常 `display:none`，按入口才以全螢幕出現
（以前主頁是 2 個螢幕高的按鈕牆，現在 1.1 個）。

- `enterPetWorld()` / `exitPetWorld()` 就是 `toggleImmersive(true/false)`，
  並把「她現在在世界裡」記進 `sessionStorage["daisy_in_world"]`。
  `body.immersive` 只是一個 class，頁面一重新載入就沒了 —— 而重新載入的理由比
  想像中多（按了強制更新、Service Worker 換手、手機回收分頁、她自己下拉重整），
  每一次都會讓她莫名其妙掉回主畫面。載入完 `restoreWorldIfNeeded()` 會把她送回去。
  用 `sessionStorage` 而不是 `localStorage` 是刻意的：重整算同一個 session，
  會回到世界；關掉 app 再打開是新的 session，還是從主畫面（拼字遊戲）開始。
- **場景要看得到才建得起來**：藏著的時候 `clientWidth` 是 0，平台和鏡頭會全算成 0。
  所以 `initHabitat()` 改由 `ensureHabitat()` 在世界顯示之後才觸發。
- `welcomeBackFromGame()`（從機台玩完回來直接進世界）**不能放進 `initHabitat()`**：
  那邊要等世界顯示出來才跑，而「顯示世界」正是它要做的事，兩邊會互相等。
  改成在登入流程裡呼叫。
- 全螢幕時按鈕牆收進 `.pet-drawer`，按快捷列的 🎒 滑出來。
  注意 `body.immersive .hamster-section > *:not(.hamster-cage)` 這條要把
  `.pet-drawer` 排除掉，不然抽屜會被一起藏起來。
- 主頁原本底下那兩顆「去玩彩虹蟲蟲／圍貓貓」拿掉了 —— 它們是遊戲中心裡的機台。

### 全螢幕（沉浸模式）與震動設定

- ⛶ 切換 `body.immersive`：籠子貼著螢幕底部、鋪滿寬度、高度封頂 620px，
  上面空出來的地方用同一個天空色（`--imm-sky`）填滿，接縫看不出來。
  直接拉成 `100dvh` 的話會變成「一大片空天空 + 底下一條小草地」。
  有支援就順便叫瀏覽器真的全螢幕；iOS Safari 不支援 `Element.requestFullscreen`，
  所以純 CSS 的沉浸模式一定要能單獨成立。
- 兩個坑：`.card` 的 `backdrop-filter`、以及進場動畫 `fx-drop` 留下的
  `transform: matrix(1,0,0,1,0,0)`，兩者都會建立「包含區塊」，讓裡面的
  `position:fixed` 以卡片為基準而不是視窗。沉浸模式要把這兩個都關掉。
- 上下各補一條 `.imm-hud`（等級／金幣／心情／地圖）和 `.imm-dock`（摸摸／餵食／
  跑輪／洗澡／睡覺），不然全螢幕只能看不能玩。
- 遊戲裡的提示用 `gameToast()`（畫面上方的小橫幅），**不要用 `alert()`**。
  `alert()` 有兩個問題：它會擋住整個網頁的執行緒（動畫全停），而且
  **Android Chrome 一跳對話框就會退出瀏覽器全螢幕**。
- 也因為這樣，`fullscreenchange` **不能**拿來關掉倉鼠世界。以前那樣寫的時候，
  「倉鼠吃飽了」的提示一跳出來 → 退出全螢幕 → 世界跟著收掉 → 彈回主畫面。
  現在「倉鼠世界」和「瀏覽器全螢幕」是兩件事：世界只有按 ✕ 才會關，
  掉出全螢幕最多就是上面多一條網址列（尺寸變了，所以要重算場景）。
- ⚙️ 設定面板裡也放了**版本和「強制更新」** —— 全螢幕時左上角的 ☰ 是藏起來的
  （`body.immersive .dm-btn { display:none }`），她在倉鼠世界裡就摸不到選單底部
  那顆更新鈕了。兩顆按鈕走同一套流程（`menu.js` 的 `window.daisyForceRefresh`）。
- ⚙️ 設定存在 `localStorage["daisy_feel"]`（裝置偏好，不上雲）：
  四個開關：**音效**、**背景音樂**（都預設開）、**畫面震動**（預設關）、**手機震動**。
  **畫面震動預設關**。以前跑輪高速時整個籠子用 `.09s` 無限迴圈抖 1.5 秒，
  很煩也容易暈；現在改成撞擊那一下抖一次、0.42 秒內衰減收斂。
  手機震動另外一個開關，`fx.js` 的 `fxHaptic()` 也會讀同一個 key，
  才不會「關掉了但按鈕答錯還是會震」。

### 音效與背景音樂（`audio.js` + `sfx/`）

原本全站只有一個 `playTone()`：一個裸的振盪器，沒有包絡也沒有層次，
所以每個聲音聽起來都是同一種「嗶」。現在分成兩塊，**刻意用不同做法**：

**① 音效 = 真的音檔。** `sfx/` 底下 17 個 wav，由 `tools/build_sfx.py`
用純 Python 合成（`wave` + `struct` + `math`，這台機器沒有 ffmpeg 也沒有
numpy，外部音效素材站也被擋）。每個音都是多層波形疊加 + ADSR 包絡 +
濾波，例如金幣是兩顆滑音的方波加一點高頻閃光、落地是低頻噗 + 濾過的白噪。
整包 260KB，比一首 mp3 還小。

| | |
|---|---|
| `coin` `pop` `eat` | 撿錢、冒泡、吃東西 |
| `jump` `land` `whoosh` | 跳、落地、轉場 |
| `levelup` `success` `error` | 升級、答對、答錯 |
| `sparkle` `splash` `bump` | 閃亮、洗澡、碰撞 |
| `ride` `door` `sleep` `wheel` `click` | 設施、進出門、睡覺、跑輪、按鈕 |

**②ʙ 想換成真的音樂？** `music/<地圖>.mp3`（或 `.ogg`）放進去就會自動用音檔，
沒放就照舊即時演奏，兩邊可以混著用。細節和素材來源看 `music/README.md`。
`musicPlay()` 會先讓即時演奏頂著、同時去抓檔案，抓到再無縫換手 ——
一進地圖就等檔案的話會有一兩秒空白。

**② 背景音樂 = Web Audio 即時演奏，不放檔案。** 一首兩分鐘的曲子壓成 mp3
也要好幾百 KB，而這裡要「每張地圖一首」，七首就爆了。所以 `TUNES` 裡每首
只存 `{bpm, 和弦進行, 旋律}` 幾行資料，引擎用 lookahead 排程照著彈。
好處是無縫循環、切地圖直接換曲、整首只有幾百 bytes。
七首各有個性：家裡 76bpm 溫暖、遊戲中心 132bpm 電玩味、遊樂園是三拍的
旋轉木馬、沙灘 72bpm 慵懶。

**怎麼呼叫**：用 `snd(name, freq, type, dur)`，不要直接用 `sfx()`。
`snd()` 先試音檔，音檔還沒載好（第一次進站那幾秒）才退回舊的 `playTone()`，
所以不會有「一開始完全沒聲音」的空窗。它**回傳 true 代表這次是用合成音頂替的**
—— 原本用兩三個 `playTone` 串成一小段旋律的地方靠它判斷要不要補後面幾聲：

```js
if (snd('success', 700, 'sine', 0.12)) setTimeout(() => playTone(1000, 'sine', 0.15), 110);
```

倉鼠頁自己也定義了一份同名的 `snd()`（怕 `menu.js` 載不到就整頁壞掉），
`menu.js` 那份會讓路。

**幾個一定要注意的**：

- 瀏覽器規定要有使用者動作才能出聲，所以 `AudioContext` 是第一次
  `pointerdown`／`keydown` 才建立，音檔也是那時才開始載。
- 分頁切走要 `musicStop()`。不停的話音樂會在背景一直演奏，而且回來時
  `music.next` 已經落後一大截，排程迴圈會把幾十個小節塞進同一瞬間變成巨響
  （`tick()` 裡那行重新對齊就是防這個）。
- `speakWord()` 會 `duck()` 把音樂壓到 0.08，不然蓋掉發音。
- 使用者關掉音效時 `sfx()` 回 **true**（「我處理掉了」），`snd()` 才不會
  好心地補一聲 `playTone` 上去 —— 關掉就是要安靜。
- `audio.js` 開頭有 `if (window.daisyAudio) return;`：倉鼠頁自己放了
  `<script>`，`menu.js` 又會補一個，載兩次會有兩套音樂排程。
- 加新音效要三個地方一起改：`tools/build_sfx.py` 加產生器、`audio.js` 的
  `SFX_NAMES`、`sw.js` 的快取清單。

---

## 已知的坑（動手前先讀）

1. **wordfreq 的中文語料偏大陸。** 直接拿它排序會得到 視頻／信息／軟件 而不是
   影片／資訊／軟體。`build_cedict.py` 用三個訊號修正（OpenCC `s2twp`、
   CC-CEDICT 的 `(Tw)` 標記、成對提權）。台灣用詞還要**豁免最低詞頻門檻**，
   否則 `印表機`（zipf 2.24）會被當罕見詞丟掉。

2. **索引展開變化形時不看詞性，會造出不存在的字。** `build_cedict.py` 為了讓
   `hesitated`、`mice` 這種變化形查得到，會把每個英文釋義字展開成 `-ing` /
   `-ed` 形。但它不判斷詞性，所以**名詞也被硬造出進行式和過去式** ——
   `口徑` 的釋義是 `bore; caliber`，於是 `boring` 多出一個「口徑」的意思；
   `heading` 變成「腦袋」、`canned` 變成「可以」、`parroting` 變成「鸚鵡」。
   全字典有 888 筆這種假索引、影響 449 個字。
   `tools/fix_inflections.py` 會把它們清掉（見下面的建置腳本），
   **重跑 `build_cedict.py` 之後要再跑一次**。

3. **詞頻綁「字形」不綁「讀音」。** `強[jiàng]`（頑固）會偷走 `強[qiáng]` 的
   高詞頻。單字詞的次要讀音要重罰，否則 `的[di1]` 會變成 "taxi" 的答案。

4. **pypinyin 的詞組字典是簡體鍵值。** 繁體字要先逐字轉簡再查，否則
   「睡覺」會念成 ㄕㄨㄟˋ ㄐㄩㄝˊ。但繁簡合併會反咬：`隻`→`只` 變 ㄓˇ、
   `擦乾`→`擦干` 變 ㄍㄢˋ。

5. **不要再加詞頻門檻。** 曾經兩邊各設 2.5，害 `pangolin` 查不到
   （穿山甲中文 2.26、英文 2.36，兩道都砍）。後來實測：**把門檻全部拿掉，
   25 個回歸樣本只有 4 個變動，而且第一名全部不變**，檔案只從 4.12 長到
   4.77 MB。門檻對排序品質幾乎沒貢獻（計分本身已經處理了），卻一直在
   製造涵蓋漏洞。

   順帶記一下規模的天花板：**整部 CC-CEDICT 在這個壓縮格式下就是 ~4.8 MB**，
   沒有「再放寬就能查到更多」這回事。剩下查不到的字是 CC-CEDICT 本身沒有。

6. **演算法有天花板。** 詞頻、義項位置、語域、破音字、字數、地區訊號全部用盡
   後，仍有約三分之一是選錯義項（`sentence → 判處`）。這種錯誤只能人工修，
   見 `build_cedict.py` 的 `OVERRIDES`。

7. **注音以家長判斷為準。** 交叉比對顯示原本手工的注音常比自動管線準
   （`長滿草的 ㄓㄤˇ`、`快速地 ˙ㄉㄜ`）。家長已決定 `建築物` 保留 ㄓㄨˊ、
   `記得` 保留 ㄉㄜˊ，**不要改回去**。

8. **`words.js` 有四個頂層宣告，不是兩個。** `words`、`wordTranslations`、
   `wordImages`（每個字的 emoji）、`wordExamples`（每個字的英文例句）。
   後兩個只有倉鼠頁的複習卡在用，很容易在改動時被漏掉——2026-08 就漏過一次，
   結果複習卡按「下一個」直接黑畫面。

9. **`wordlists.js` 的 `words` 是 `{w, zh, z}` 物件，不是字串。**
   改成物件時漏改 `flashcards.html`，`deck[pos]` 變成物件卻還被當字串用，
   丟出 `word.toLowerCase is not a function`。而且它發生在 `async` 函式裡，
   變成 unhandled rejection —— **畫面只是卡在「準備中…」，什麼都不顯示**。
   非同步流程要自己接錯誤，否則失敗是無聲的。

10. **`.zh` 這個 class 撞過兩次。** 它是「中文詞本體」的樣式（字級 1.8rem 以上、
   `flex:1`），發音鈕如果也叫 `.zh` 會被套上去，變成又大又會撐開版面。
   按鈕一律用 `.say-zh`。

11. **遊戲的下拉選單不能重建。** `setupConfig()` 會連帶呼叫 `init()`，
   Firebase 資料若在她玩到一半才回來，會把進行中的遊戲重置掉。只 append
   `<option>`。

12. **推幣機的幣堆是單層的，開局就必須鋪到出口邊緣。** `daisy_pusher.html`
   的物理很簡單：推板是一道會前進的牆，幣互相擠開，越過前緣就掉進獎池。
   兩件事只有實測才看得出來：

   - 投一枚幣，整堆只會前進「一枚的面積 ÷ 台寬」≈ 2px。所以幣堆前緣若離出口
     還有 18px，要投十幾顆才會有第一枚掉下來 —— 實測前三個版本整場零掉幣。
     開局要鋪到 `EDGE - 1`，才是真的推幣機：投一顆大概掉一顆，偶爾雪崩。
   - 推板要從**完全伸出**的位置起跑（`clock = PERIOD / 2`）。從縮回處起跑的話，
     第一趟會把整堆往前平移一個衝程，還沒投幣就先嘩啦啦掉一排。縮回時幣堆
     留在原地，下一趟只推到同一點，所以之後推板空轉並不會再送幣。

   鋪幣的密度要按台面面積算（`AREA_PER_COIN`），不能寫死顆數：同樣 70 顆在
   手機上擠爆、在 iPad 上稀到推力傳不過去。

   **台面不重鋪。** 上一局辛苦推到快掉下去的寶石，開新局如果重鋪就白費了 ——
   那是這個遊戲最有價值的東西。`ensureTable()` 只在台上不到 25 枚時才
   `fillMachine()`，平常一路留著，還存進 `localStorage["daisy_pusher_table"]`
   （連同當時的台寬，換裝置或轉向時等比例縮回來）。讀回來只跑 8 次 `separate()`：
   存下來的排法本來就擠開過了，跑太多次會把她推到前緣的那一疊往回推散。

   連帶兩件事：獎品被推下去就不會再有，所以 `topUpPrizes()` 每題檢查、少於兩個
   補一個，但**只補小獎**（🍭⭐🎁）—— 💎 和 🧸 只能靠開台就埋著的，或連對三次
   換來的。實測補太大方的版本，一局打完台上躺著四顆 💎，那就不用推了。
   另外快掉下去的獎品會畫一圈呼吸的光，開局的訊息也會說「上次推到一半的 💎
   還在最前面」。

   **落點由她抓時機決定。** 投幣頭在最上方的軌道來回跑（越後面的題目跑越快），
   答對只是拿到投幣的權利，按下投幣鈕的那一刻投幣頭在哪就落在哪。
   所以 `dropCoin()` **不能加隨機偏移** —— 加了「抓時機」就沒有意義了。

13. **隨機單字集要從「所有 (類別, 週次) 組合」裡抽，不能先抽類別再抽週次。**
   `words` 的各類別大小差很多：二上 FET Spelling 15 組、二上 CET Vocabulary
   14 組、二上 Santa Sleigh 7 組、一下兩份各 12／13 組，常用單字只有 2 組
   （星期、月份）。先抽類別的話，她有六分之一的機會拿到星期或月份。
   攤平抽之後常用單字佔 2/63 ≈ 3.2%。
   （當初只有一下時的實測：3000 抽，常用單字 7.3%，對上 2/27 = 7.4%，
   27 組每組 92～130 次。）

   接法是 `wordset.js` 的兩個一行呼叫，順序不能顛倒 —— 週次的 `<option>` 在
   `setupWeek()` 跑完之前並不存在，所以抽到的週次要先記在 `pendingWeek`：

   ```js
   function setupConfig() {
       catS.innerHTML = ...;
       pickRandomCategory(catS);      // 記下類別和週次
       setupWeek();
   }
   function setupWeek() {
       wkS.innerHTML = ...;
       applyPendingWeek(wkS);         // 一定要在下面那行開局之前
       resetGame();
   }
   ```

   只在載入時生效一次，之後她自己換類別，週次照舊停在第一組。

   結算畫面的「再玩一次」則走 `shuffleWordSet(catS, wkS, setupWeek)`，換一組再開局。
   它排掉剛玩完的那一組（否則約 1/27 會原地重來），而且**她自己點的類別不會被洗掉**：
   「🔥 加強複習」「⭐ 我的單字卡」「⭐ 我查過的字」是遊戲載入後才塞進 `words` 的，
   不在抽籤池裡 —— 在那些類別裡按再玩一次，只會換類別內的組。選了「加強複習」
   卻被丟去背星期月份是最惱人的。猜單字和字母重組沒有「一輪」，它們的
   「換個單字」是在同一組裡換字，維持原樣。

14. **Service Worker 的 `cache.add(url)` 會走瀏覽器的 HTTP 快取。**
   GitHub Pages 對這些檔案送 `Cache-Control: max-age=600`，所以「清掉快取重裝」
   會從 HTTP 快取抓回同一批舊檔，原封不動存進新名字的快取裡 —— 快取名是新的、
   版本號還是舊的，看起來像更新過了，實際上一個字都沒換。
   `install` 一定要 `cache.add(new Request(url, { cache: 'reload' }))`。

   同一顆 bug 在選單的「強制更新」上還有兩層：

   - 它原本會 `unregister()` Service Worker。註銷之後頁面重新註冊、重新 install，
     正好觸發上面那件事，等於把剛刪掉的舊檔又抓回來。改成 `registration.update()`：
     它會繞過 HTTP 快取重抓 `sw.js`，新的 SW 再用 `cache:'reload'` 裝一份真的新的。
   - 結尾原本是 `location.reload(true)`。**那個 `true` 早就從規範拿掉、所有瀏覽器
     都忽略**，等於普通重整，照樣吃 HTTP 快取。
   - 順序不能顛倒：先刪快取再 `update()`，反過來會把新裝好的檔案刪掉。

   實測（用會送 `max-age=600` 的伺服器模擬 Pages，比對修正前後）：
   修正前部署後重整四次都還是舊版、按強制更新也毫無作用；修正後重整第二次就換新，
   按強制更新立刻換新。這個測試值得留著 —— 光看程式碼三個坑都不明顯。

15. **版本號本身也可能是從快取來的。** 選單顯示的數字讀自快取裡的 `version.js`，
   快取是舊的那個數字就是舊的，於是「已經最新」和「根本沒更新到」長得一模一樣。
   `checkForUpdate()` 改成直接向網路要 `version.js?ts=…`（`cache: "no-store"`）
   來核對，有新版就在 ☰ 上點紅點、把按鈕改成「更新到 …」，並主動叫 SW 去裝。
   `sw.js` 也因此改成不快取帶查詢字串的請求。

---

## 測試技巧：怎麼從外面驅動頁面

頁面之間是 classic script，頂層的 `const`（`words`、`CURRENT_TERM`、
`EXAM_TERMS`、`meaningOf`…）是**詞法綁定，不是 `window` 的屬性**，所以
`iframe.contentWindow.words` 一律是 `undefined`。這一點踩過三次。

要從外面驅動，把測試碼**注入成頁面自己的 `<script>`**，它就跟其他 classic
script 共用同一個詞法環境：

```js
const s = iframe.contentDocument.createElement('script');
s.textContent = `attachWordlistCategory(words, function(){ ... });`;
iframe.contentDocument.body.appendChild(s);
```

## 本機測試

```bash
python3 -m http.server 8123
# http://localhost:8123/story_hub.html
```

Service Worker 需要 `http://` 或 `localhost`，用 `file://` 開測不到離線功能。

**改了 `calendar.js` 或 `mastery.js` 一定要跑單元測試**（零依賴，只用 node 內建的 `assert`）：

```bash
node tests/run.js
```

測的是純邏輯：週次換算（含合併週 `Wk 1&2`、放假週順延）、記憶盒的升降、
「同一天連對三次只升一盒」、v1 資料遷移、跨裝置合併。有失敗就 exit 1。

**部署前一定要跑**（`CACHE_NAME` 不再手動改）：

```bash
python3 tools/stamp_version.py    # 蓋版本到 version.js 和 sw.js
```

版本號是部署時間（**台北時間**，寫死 +08:00，不看跑的機器在哪個時區 ——
在雲端跑會是 UTC，差 8 小時，手機上看到的時間就對不上，而且「比大小知新舊」
會反過來），會顯示在每一頁左上角選單的最上面。手機上重新整理之後
打開選單就能確認載到的是不是最新版；還是舊的就按旁邊的「強制更新」，
它會清掉所有快取、註銷 Service Worker 再重載。

---

## 目前進度

PR #12（分支 `fix/word-data-and-sw`）包含：

- 修好 `sw.js`（原本 `addAll(ASSETS_TO_CACHE)` 變數名打錯，**離線快取從來沒生效過**）
- `words.js` 改成結構化多義項格式，修正 21 筆注音
- 新增字典（`daisy_dictionary.html` + `cedict.js`）
- 查詢紀錄閉環：查過的字 → 家長後台 → 遊戲題庫
- 收斂重複資料：`words` 和 Firebase 設定各自從多份變成一份

**尚未合併，尚未在真實環境測試。**

---

## 接下來要做的

0. **二上題庫** — 單字表已經匯入（`CURRENT_TERM` 已指向 `"2-1"`），還缺測驗題庫：
   新增 `term2_1_questions.js`，在 `exams.js` 的 `EXAM_TERMS` 加一組。
   在那之前 `examCurrentTerm()` 會自己退回一下的題庫，不會壞。倉鼠頁不用改
1. **作業容器** — 每次閱讀作業一組生字，紀錄才有意義、遊戲題庫才有範圍
2. **複習排程** — 熟練度資料已經在收集了，還沒有東西去用它。
   `getWeakWords()` 可以直接餵給遊戲當題庫
3. **人工核心層** — 匯入教育部「國中小基本字彙」，用 `OVERRIDES` 機制

已完成：窄欄版面（iPad 分割畫面）、語音輸入、學期分層、逐字熟練度、
單字表匯入工具、二上（2026-2027 Fall）單字表、音效與背景音樂、
遊樂園四座設施（摩天輪／旋轉木馬／咖啡杯／碰碰車）、後院菜園、
小動物朋友與送禮、街上的公佈欄與每日挑戰、
CET／FET 每週選擇填空卷（12 張・120 題，CET Wk 5/6/7 用課本原句）、
Continents and Oceans 的四種練習（理解兩份＋兩種克漏字）、
讀本補充單字 38 個、錯題本、練習中心。

## 待處理的風險與技術債

- ⚠️ **Realtime Database 安全規則**（家長要確認）。repo 是公開的，資料庫位址
  等於公開，防線全在規則上。若是 `{".read": true, ".write": true}`，任何人都能
  讀寫甚至清空她的學習紀錄
- `parent_dashboard.html` 用 Firebase 8.10.1，其餘頁面用 10.9.0

---

## 選擇填空測驗（`cloze_quiz.js`）

`daisy_cet_wk*.html` / `daisy_fet_wk*.html` 是每週單字的選擇填空卷，
目前 12 張、120 題（CET Wk 1&2・3・4・5・6・7 和 FET Wk 1~6）。
CET 的 Wk 1 和 Wk 2 在課表上本來就是合併的一組（`words.js` 裡是 `"Wk 1&2"`），
所以 CET 1~3 是兩張卷子不是三張。

**頁面只放題目**，版面、計分、詳解、重作都在 `cloze_quiz.js` —— 每張卷子的
差別只有題目，十一份各複製一次等於十一份要一起改，而她的卷子會一直增加。

```js
startClozeQuiz({
  title: 'CET Week 4 — 選擇填空',
  subtitle: '二上 · CET Vocabulary ｜ Week 4 ｜ 10 題',
  accent: '#e65100',                      // 每張卷子一個主色，才分得出來是哪一週
  questions: [
    { sentence: 'Did you ___ the new bird in our garden?',   // ___ 就是空格
      answer: 'notice', wrong: ['explain', 'collect'], source: 'CET Wk 4' },
  ]
});
```

答案是變化形時要補 `lemma`（`answer: 'divided', lemma: 'divide'`）。熟練度用
`lemma` 記，不然 `divided` 和 `divide` 會被當成兩個不同的字，弱字清單就散了。

出題的原則：

- **題目裡不放中文**。第一版每題底下有一行中文翻譯當救生圈，結果那等於把
  答案翻譯好擺在旁邊 —— 她會先讀中文、再回去從選項裡挑對應的字，英文句子
  就白寫了。看不懂的字去「查單字」查，那才是查字典的用途。
- **誘答一定要是她學過的字**（二上 CET Wk 1~6 和 FET Wk 1~6）。用沒學過的字
  當誘答，等於在考運氣不是考單字 —— 她只要認得出哪個字沒看過就會了。
- **誘答盡量同詞性、同類別**。CET Week 5 整組都是地理和太空的字，所以誘答也挑
  `island` / `valley` / `desert`，她得真的讀懂句子才選得出來。
- 每個目標單字**剛好出一題**，不重複也不遺漏。
  （`explore` 在 FET Wk 4 和 Wk 5 都有，兩張卷子各出一題，跟課表一致。）
- **有課本原句就用原句**。CET Wk 5/6/7 這三十個字全部出自同一本讀本
  （*Continents and Oceans*, Nancy Kelly Allen, Rubicon Publishing, Level H），
  所以那三張卷子的句子逐字照抄課文 —— 她在卷子上看到的就是課堂讀過的句子。
  驗證腳本會把填回答案的句子拿去跟課文句庫比對，對不上就是我自己編的。

  ⚠️ 讀本有版權（Rubicon，All rights reserved），而這個 repo 是公開的。
  **單句當填空題**沒問題（短引用、轉成練習），但**整篇課文不要進 repo**。

出完卷子一定要跑一次驗證：答案是否剛好涵蓋該週、誘答是否都在字庫內、
有沒有誘答等於答案、題目裡有沒有混進中文。110 題用眼睛看不完。

幾個實作上要注意的：

- `renderShell()` **不能用 `document.body.innerHTML = ...`** —— 那會把頁尾的
  `<script src="menu.js">` 一起洗掉，選單和音效就沒了。要用 `appendChild`。
- 題目容器的 click 事件**只綁一次**（`dataset.bound`）。`renderQuestions()`
  每次「重新作答」都會跑，每次都綁的話一個點擊會觸發好幾次。
- 🔊 在作答前把空格唸成 "blank"，交卷後才唸出答案 —— 不然按一下就等於
  直接把答案講出來。
- 返回連結左邊要留 58px，`menu.js` 的浮動 ☰ 就長在那裡。
- 副標題會被 escape，**不要塞 HTML entity**（第一版寫 `&nbsp;` 直接顯示成文字）。
- 交卷時會呼叫 `recordAttempt()` 記熟練度、`awardCoins()` 發金幣，
  所以頁面要載 `mastery.js` 和 `rewards.js`。

## 錯題本（`daisy_mistakes.html`）

每張測驗卷交卷時都會呼叫 `recordAttempt()`，熟練度一直在累積，但在這一頁
出現之前**沒有任何地方把它攤開來看**，也沒辦法針對那些字重練。

和「單字總表」(`wordbook.html`) 的差別：那是一本可以翻的字表（全部單字、
可篩範圍），這是一支**練習工具** —— 只收她錯過的字，練完直接更新熟練度，
字會自己畢業。

三個畫面：

1. **清單** — 練過的字／還要加強／已學會三個數字，加上弱字列表（弱的在前，
   由 `getWeakWords()` 排序：錯得多的優先，其次是很久沒練的）。每個字顯示
   ✗✓ 次數、上次練習多久以前、連對進度（●●○），可以 🔊 唸或跳去字典。
2. **練習** — 一次一張卡，看英文選中文，**答完立刻知道對錯**。
3. **結算** — 答對題數、星星，以及「這次有哪些字畢業了」。

幾個設計上的取捨：

- **刻意不做成「全部答完才交卷」。** 錯題本的重點是把錯的字弄懂，當下看到
  正解才記得住；等到最後再一起看，她早就忘了當初為什麼選那個。
- **複習題用「看英文選中文」**，是三種難度裡最低的（認得出來就好，不用拼、
  不用想句子）。這是刻意的 —— 錯題本是用來把陌生的字拉回熟悉，不是再考一次。
  而且任意一個字都造得出這種題目，不需要事先寫好句子。
- 連對 3 次畢業，和 `mastery.js` 的 `isMastered()` 同一個門檻。
- 沒有翻譯的字（例如從字典查過但不在任何單字表裡的）造不出選擇題，會從
  練習池濾掉，但還是列在清單上。

⚠️ **踩過的坑**：`#drill` / `#done` 在 CSS 裡本來就是 `display:none`，要顯示
時必須明確寫 `style.display = 'block'`。設成 `''` 只是清掉行內樣式，又落回
CSS 的 `none` —— 畫面整片空白，而且**測試如果只檢查 `style.display` 會驗不出來**
（行內屬性是 `''`，確實不等於 `'none'`）。要用 `getComputedStyle()`。

## 課文閱讀測驗（`daisy_fet_read_cactus.html`、`daisy_fet_read_pip.html`、`daisy_cet_read_bigswim.html`）

`cloze_quiz.js` 的題庫模式：每課分段出題（Little Pip 是 A–G 照故事、H 考角色／推論／順序／fiction／單元問題，
共 64 題；The Big Swim 是 A–H 照課文學習頁八段、I 考角色／順序／寫實小說／主旨，共 64 題），每次各段輪流抽 10 題，考過的先不出，約六次輪完一圈。答案都在課文裡，誘答用課文別處真的出現過的內容。
`lemma` 只標在答案剛好是該週拼字單字的題目。

## 不規則過去式（`daisy_irregular_past.html`）

課本 Appendix E: Irregular Verb Forms（U3-3）的 20 個動詞（be → was/were … win → won，和老師 Wordwall 配對同一組）。
五種模式：📘 對照表（點一行聽現在式＋過去式）、🔗 配對（一次 5 組，四組配完）、✅ 選選看（一半直接問、一半填句子）、
✍️ 拼拼看（句子裡把括號的動詞改成過去式拼出來）、🎮 火車遊戲（火車載著現在式開過來，開走前裝上正確的過去式木箱，
越來越快，三顆愛心，每 3 節車廂換 1 金幣，最佳紀錄存在 `daisy_irr_best`）。錯誤選項都是小朋友最常犯的「加 -ed」（eated、goed）。

由 `tools/phonics/build_irregular.py`＋`irregular_template.html` 產生；例句和音檔跟 ie 頁一樣由 `build_audio.py` 的 `PHONICS_PAGES` 撈。

## Phonics 發音練習（`daisy_phonics_ie.html`）

FET Phonics Week 13 Vowel Digraph **ie**（考前練習）：ie 大多唸 long e（field、piece），
短短的字 ie 在最後唸 long i（pie、tie），y 變 i 再加 -s／-ed 也唸 long i（fly → flies）。
四種模式：📘 規則（點字聽音）、👂 聽音分類、🗂️ 看字分類、✍️ 聽寫；每輪 10 題，答錯當下
說明是哪一條規則，最後可以「只練錯的」，答對的題數換金幣。

由 `tools/phonics/build_ie.py` 產生（單字、中文、例句都在裡面，單字取自課本 Week 13 那兩頁），
版面在 `tools/phonics/ie_template.html`。單字和例句的 Leda 音檔由 `tools/tts/build_audio.py`
一起產生（讀頁面裡 `<script id="phonics-data">` 的 JSON）。之後每週的 phonics 可以照這個做一份。

## 說給我看（`daisy_speak.html`）

按住大麥克風說中文（`webkitSpeechRecognition`，`zh-TW`，interim 結果即時灰字顯示），放開後
把說的話用大字＋注音顯示；可以 🔊 唸回來、注音開關、最近 20 句存在 localStorage
（`daisy_speak_history`）。沒有語音辨識 API 的瀏覽器改成打字框（可用鍵盤上的 🎤 聽寫）。
iPad／iPhone 需要開 Siri 與聽寫，辨識要連網。

注音：先懶載入 `cedict.js`，用最長詞比對（詞的讀音較準，例如 音樂、長大）；比對不到詞的單字
查 `zhuyin_chars.js`。`zhuyin_chars.js` 由 `tools/build_char_zhuyin.py` 產生——cedict 很多常用字
沒有單字條目、或第一個讀音是罕用音（王、打、跑、了），所以改用 pypinyin 的預設音，再加一張
口語覆寫表（了ㄌㄜ˙、得ㄉㄜ˙、們ㄇㄣ˙、和ㄏㄜˊ……）。讀錯的字加進那張表後重跑即可。

## 英文朗讀（`speech.js` ＋ `tools/tts/build_audio.py`）

全站二十幾頁都用 `speechSynthesis` 唸英文，各頁各自挑聲音（大多沒挑）—— iPad 上會落到
最陽春的 Samantha 精簡版，課文頁還預設挑男聲。`speech.js` 不改那些頁面，而是包住
`SpeechSynthesis.prototype.speak`，所以**每一頁自動生效**（`menu.js` 會帶進來，v3 自己載）：

1. **有預先產生的音檔就播音檔**：`audio/clips.json` 查得到這句話 → 播 `audio/clips/*.mp3`。
   頁面的 `onstart` / `onend` 照樣觸發，`speechSynthesis.cancel()` 也會停掉音檔。
2. **沒有就用裝置上最好的美式女聲**：Ava / Zoe（高品質）→ Edge 的自然語音（Ava、Jenny、Aria）→
   增強版 → Google US English → Samantha。男聲和 macOS 的搞笑聲音（Zarvox、Bells…）不挑。
   挑法的規則固定在 `tests/run.js`「英文朗讀 speech.js」那幾條。
3. 只動英文；`lang` 是中文的（或沒設 lang 但句子有中文字）照舊。

爸媽可以在 ☰ 選單最上面的「🔊 英文朗讀」換聲音、試聽；聲音不夠好時那裡會告訴他們
iPad 要去哪裡下載 Ava（高品質）。

### 預先產生音檔（Google Cloud Text-to-Speech，Chirp 3 HD）

```bash
python3 tools/tts/build_audio.py --list            # 會唸哪些句子和字（不呼叫 API）
python3 tools/tts/build_audio.py --sample OUTDIR   # 幾個候選女聲各唸同一段，給爸媽挑
python3 tools/tts/build_audio.py                   # 產生缺的音檔、更新 audio/clips.json
```

- 會唸的內容：`tools/lessons/*.py` 的句子、單字、挑戰題，加上媽媽做的兩課裡的句子和單字。
  新增一課之後再跑一次就好，句子沒變的不會重做（檔名是正規化句子的 SHA-1）。
- 聲音和速度在檔案最上面的 `VOICE` / `RATE`；換了會整批重做。
- 金鑰**不要**寫進檔案：雲端環境用 Network secrets（`texttospeech.googleapis.com`、
  header `x-goog-api-key`），自己的電腦用 `GOOGLE_TTS_API_KEY` 環境變數。
- ⚠️ 正規化規則（小寫、統一引號和省略號、空白）`speech.js` 的 `norm()` 和
  `build_audio.py` 的 `norm()` 必須一模一樣，不然查不到音檔，會默默退回內建語音。
- 音檔不預先快取：聽過的才由 Service Worker 存起來。`<audio>` 用 Range 分段抓，
  回來是 206，`cache.put()` 存不了，所以 `sw.js` 對帶 `Range` 的 request 直接放行。

### 音檔有沒有唸對（`tools/tts/audit_audio.py`）

我們聽不到音檔，所以用兩個語音辨識模型當耳朵：Whisper 把音檔轉成文字、wav2vec2 轉成音素（IPA），
跟字典音比對，列出可疑的字。踩過的坑：
- **單獨一個字很容易唸歪**：nestle 唸成雀巢 Nestlé、pace→peace、spin→ten、字尾被吃掉。
  所以單字音檔一律送「字＋句點」（`build_audio.py` 的 `_say`），錯誤少很多。
- **一字多音**：單獨一個字時 Google 不知道是哪個意思（record 名詞/動詞、live [lɪv]/[laɪv]、tear）。
  在 `build_audio.py` 的 `PRONOUNCE` 指定 IPA（只用在單字音檔，句子讓 Google 看上下文）。
- **Chirp 每次產生的聲音不一樣**：同一個字重做可能變對也可能變錯。`audit_audio.py --fix 字…`
  會重做幾次、兩個耳朵打分數，留下最好的（直接覆蓋原檔名）。所以**不要隨便整批重做音檔**。

新增課文產生音檔後：`python3 tools/tts/audit_audio.py` → 看列出來的字（同音字誤報略過）→
一字多音加 `PRONOUNCE`、其他用 `--fix`。需要 `pip install faster-whisper transformers torch`、ffmpeg、espeak-ng。

## 課文教學（`lesson_hub.html` / `lesson_*.html`）

逐句帶讀的課文學習單（不是測驗）：故事快覽 → 逐句精讀（🔊、中文＋注音可開關、
橘色單字點開看單字卡）→ 文法小偵探 → 單字探險（☐ 我會了）→ 小挑戰。
KK 音標給媽媽，中文＋注音給她。

| 頁面 | 課文 | 怎麼來的 |
|---|---|---|
| `lesson_big_swim.html` | The Big Swim（CET Wk 14–17） | `tools/lessons/build.py bigswim` |
| `lesson_arnold_apple_tree.html` | The Seasons of Arnold's Apple Tree（FET Wk 13–14） | `tools/lessons/build.py arnold` |
| `lesson_little_pip.html` | What's in the Egg, Little Pip?（FET Wk 15–16） | `tools/lessons/build.py littlepip` |
| `lesson_night_sky.html` | Our Night Sky: Stars, Comets, and Meteors（myON） | `tools/lessons/build.py nightsky`（內容來自媽媽做的單檔 HTML；插圖在 `lesson_img/`） |
| `lesson_stars_planets.html` | Stars, Planets, and Their Patterns（myON） | `tools/lessons/build.py stars`（內容來自媽媽做的單檔 HTML：句子、翻譯、單字、KK、小技巧） |
| `lesson_dancing_around.html` | Dancing Around（CET Wk 10–13） | 媽媽做的，打包好的 React 原檔照放 |
| `lesson_home_prairie.html` | A Home on the Prairie（FET Wk 10–12） | 同上 |

### 新增一課

1. 照 `tools/lessons/bigswim.py` 寫一個 `<name>.py`：`META`（標題、週次、挑戰的分類…）、
   `SECTIONS`（故事快覽的幾站）、`S`（句子、中文、這句掛哪些單字卡；同一張卡在這句是別的寫法就寫 `'move=moving'`）、`W`（單字卡：
   課本寫法、原形、KK、中文、差異、技巧、是哪一週的單字）、`GRAMMAR`、`EVENTS`（挑戰題）。
2. `python3 tools/lessons/build.py <name> --zy` —— `--zy` 會把所有注音印出來，**一定要掃一遍**。
   pypinyin 會讀錯破音字（「長出來」ㄔㄤˊ、「用力地」ㄉㄧˋ、「都會」ㄉㄨ），
   在 `META['fix']` 逐字指定讀音。
3. `lesson_hub.html` 加一張卡片、`sw.js` 加進離線清單、`python3 tools/stamp_version.py`。

版面在 `tools/lessons/template.html`，所有課共用；改了版面要把每一課都重建一次
（`build.py arnold bigswim`）。`META['key']` 是 localStorage 前綴（我會了、語音設定），
課出去之後不要改，改了她勾過的紀錄會不見。
課文裡沒出現、但單字表上有的字放 `EXTRA`（例如 Arnold 那課的 slowly）。
教學小單元（選填）：`META['feature']`，放在逐句精讀和文法之間（例如 Night Sky 的「找北極星」）。
加 `zhuyin=True` 會幫說明文字裡**學校（康軒版）還沒教過的字**標注音，學過的字不標，
讓她練習自己讀。學過的字在 `tools/lessons/known_chars.txt`（教育百科的生字詞彙表，
康軒一上、一下全部 262 字＋二上第一～十課 180 字，加上一到十）；每教完一課把那一課的生字加在後面。
這一段的讀音可以用 `feature['fix']` 另外指定（「往上數」的數是 ㄕㄨˇ，課文的「數十億」是 ㄕㄨˋ）。
插圖（選填）：`META['hero']` 是封面圖、`SECTIONS` 的 `img` 是段落插圖，檔案放 `lesson_img/`，寬 960px 的 WebP 大約 100 KB。

## CET 課文練習（`daisy_cet_read*` / `daisy_cet_cloze` / `daisy_cet_dictation`）

**CET Wk 5/6/7 的課文**是同一篇讀本（*Continents and Oceans*, Nancy Kelly
Allen, Rubicon Publishing, Level H，442 字），那三十個單字 100% 出自它。

> 檔名一度叫 `daisy_myon_*`，那是誤會 —— `myON` 只是當初那份整理檔的檔名
> （她另外在用的閱讀 App），這篇是 CET 課本的課文。已經全部改成 `daisy_cet_*`。

| 頁面 | 做什麼 |
|---|---|
| `daisy_cet_read1.html` | 課文理解 **第一份** —— 考定義和大方向 |
| `daisy_cet_read2.html` | 課文理解 **第二份** —— 考細節（地名、數字、因果） |
| `daisy_cet_cloze.html` | 整段克漏字，10 個空格配一個單字庫 |
| `daisy_cet_dictation.html` | 聽寫克漏字，聽句子把字拼出來 |

### ⚠️ 課文本身不在這個 repo 裡

課文有版權（Rubicon，All rights reserved），而這個 repo 是公開的，
所以**完整課文頁（54 句全文 + 封面圖）沒有進版控**，單獨做成一個內嵌所有
資料的 HTML 檔放在裝置上。那三個檔案（課文頁、句子／單字資料、封面圖）
在 PR #40 短暫進過 repo，PR #41 已經移除 —— 但**還留在 git 歷史裡**，
刪檔不會從歷史移除。

留下來的四個練習頁**只含挖空後的單句或段落**，那是標準的習題用法
（每本英文習作都這樣做），和重製整篇課文是兩回事。

要重建那個離線課文頁：它只是個從資料跑迴圈的殼，把句子／單字資料和封面
base64 內嵌回去就好。

幾個設計上的取捨：

- **理解測驗的誘答用「課文裡別處真的有的東西」**，不是隨便編的。
  第一份用「別的東西的定義」：問 `island` 是什麼，就拿 `lake` 和 `river`
  的定義當誘答。第二份改用「別處真的出現過的數字」：問大峽谷多深（1 mile），
  誘答是 `15 feet`（北極冰層）和 `650 feet`（陽光穿透深度）。
  這樣她不能靠「哪個看起來合理」猜，非得回去課文找那一句。
  兩份的題目和答案**完全不重複**（有腳本比對）。
- **聽寫是三種裡最難的**（選擇題可以刪去法，聽寫不行），所以給兩個扶手：
  首字母和字數提示（`p _ _ _ _ _`）、無限次重聽。大小寫和前後空白不計較，
  考的是拼字不是排版。
- **整段克漏字刻意做成兩段式點選**（先點空格、再點字），不用拖曳 ——
  拖曳在手機上容易失手，捲動中的長文章更難拖。單字庫多放四個用不到的字，
  不然填到最後一格會變成「剩下哪個就是哪個」。

### ⚠️ 測驗卷一定要跑 `check_mastery_keys.js`

每張卷子交卷時都會 `recordAttempt(key)`，而 `key` 預設就是答案本身。
問題是：

- **閱讀理解的答案是整句話** —— `'almost three-quarters'`、`'over oceans'`
- **整段克漏字的答案是變化形** —— `'divided'`、`'continents'`

這些直接記進去，**錯題本就會跑出一個叫 `seven` 的「單字」要她練**。
（真的發生過，而且是跑這支檢查才抓到的。）

正解是補 `lemma`：

```js
// 選擇／聽寫測驗
{ sentence: 'How many continents …?', answer: 'seven', lemma: 'continent', … }
// 整段克漏字（{填進去的字|記熟練度用的原形}）
'All land on Earth is {divided|divide} into seven large pieces.'
```

```bash
node tools/check_mastery_keys.js     # 有問題 exit 1
```

判斷標準是 key 必須是 `words.js` 裡的單字、或至少 `wordTranslations`
查得到。**新增測驗卷之後一定要跑一次。**

## 建置腳本

`tools/build_sfx.py` 產生 `sfx/*.wav`（純 Python，不需要任何套件）：

```bash
python3 tools/build_sfx.py     # 改完音色重跑，會覆蓋 sfx/ 底下的檔案
```

`tools/fix_inflections.py` 清掉字典索引裡「名詞被硬展開成 -ing / -ed」的
假條目（見「已知的坑」第 2 條）：

```bash
python3 tools/fix_inflections.py --dry-run   # 只報告
python3 tools/fix_inflections.py             # 直接改 cedict.js
```

判斷規則是 CC-CEDICT 的動詞一律寫成 `to bore a hole`，名詞就是裸的
`bore; caliber` —— 所以看義項開頭是不是 `to ` 就能分詞性。
兩個實作上的坑：**`CEDICT.g` 是截斷過的**（結尾帶真的 `…`，最後一個字可能
被切一半，不處理會把 `demented` 讀成 `demente`）；有些動詞義項漏寫 `to`
（`文明化` 的釋義只有 `civilize`），所以 `-ize/-ise/-ify/-ate/-en` 結尾另外
當動詞處理。腳本是冪等的，沒東西可改就不重寫檔案。

整個字被清空也沒關係 —— `inflect.js` 在查詢時會把 `racing` 還原成 `race`，
卡片上還會標出還原成什麼，比直接說「racing = 種族」誠實。實測那 48 個被
清空的字 100% 都還原得到。

字典資料不是手寫的，由腳本產生（腳本未納入本 repo，在開發機上）：
`build_cedict.py`（CC-CEDICT → `cedict.js`）、`build_irregular.py`（不規則
變化表）、`migrate_words.py`（`words.js` 格式遷移）。
需要 `pypinyin`、`opencc-python-reimplemented`、`wordfreq`、`jieba`、`lemminflect`。

---

## v3（進行中，`/v3/`）

v2 的繪本風做完，Barry 覺得還是 v1 好看：**鮮豔、像遊戲**，左邊有選單。所以 v3 是：

- **外觀**：v1 的鮮豔遊戲風
- **倉鼠世界**：v2 的 3D，換成可愛的配色
- **骨架**：一個共用的骨架，取代 v1 48 頁各寫一套
- **學習功能**：沿用 v2 寫好的日曆、記憶盒、規劃器、填填看、自動出卷

**鐵則：不能把 v1 改壞。** v1 是 Daisy 每天在用的版本。v3 可以重新設計 v1 的任何功能，只要目的一樣。

- **入口**：v1 選單的「✨ v2（beta）」→ `v2/index.html` 轉到 `v3/`，所以 v1 的選單不用改。原本的 v2 首頁搬到 `v2/today.html`
- **選單**：左邊 6 區（倉鼠世界、今日任務、遊戲中心、單字本、考卷、故事），合併了 v1 的 27 項
  - iPad 橫放時常駐；手機和 iPad 直放時收成抽屜
  - 家長區要**長按左上角的倉鼠 2 秒**
- **還沒重做的功能**：先在內容區用 iframe 打開 v1 那一頁，並把那一頁自己的 ☰ 藏起來。v1 的檔案不改，只是在 iframe 裡加一段樣式。之後每重做一區，就拿掉那一區的 iframe
- **存檔**：和 v1 同一份（`users/<密碼>/petData`），v3 一律用 transaction 寫
  - ⚠ v1 的倉鼠頁存檔時會整包 `set()`，**v1 和 v3 不要同時開著**
- **離線**：v3 有自己的 Service Worker（`v3/sw.js`，scope `/v3/`），根目錄那支不用改
  - 根目錄那支 activate 時會清掉 v3 的快取，下次連網打開 v3 會自己補回來
- **測試**：`node tests/v3.js`。會檢查：
  - v1 選單上的每一個功能在 v3 都找得到
  - 中文都有注音
  - 路由不能打開清單外的檔案
  - v3 的每個檔案都在離線清單裡
- **倉鼠世界**（`v3/world/`）：3D 小星球，可愛風。用的是 v2 的引擎（`v2/lab/book3d.js`、`planet.js`），換主題、不重寫
  - `book3d.js` 的 `applyTheme('cute')` 切換調色盤、筆觸、描邊，要在建場景**之前**呼叫。可愛風是糖果色，沒有色鉛筆排線和紙紋，描邊細一點、偏紫褐
  - **預設仍是繪本**，數字和原本一樣，所以 v2 的小星球和後院長相不變
  - 其他模組自己的調色盤（例如 `garden.js` 的 `C`）用 `themable()` 登記，換主題時一起換
  - 星球上是 v1 倉鼠世界的 **7 區**，順序同 `daisy_hamster.html` 的 `MAP_ORDER`。地標在 `v3/world/landmarks.js`，每個合成一個幾何，只要兩次 draw call；位置是用程式找過的空地

| 地區 | 走進去之後 |
|---|---|
| 🏠 家 | v1 的倉鼠頁：拼字冒險、商店、照顧倉鼠 |
| 🥕 後院 | 3D 後院，可愛風（`v2/lab/garden.html?theme=cute&from=v3`） |
| 🎮 遊戲中心 | v3 的遊戲中心 |
| 🌳 公園、🏘️ 街道、🎡 遊樂園、🏖️ 沙灘 | 3D 版還在蓋（P6）。目前會說一聲，v1 的這幾區在「拼字冒險」裡走得到 |

  - 走在路上又點了別的地區，倉鼠會改去新的那一區（之前第二下會沒反應）
- **精緻可愛風（試作）**：`applyTheme('polish')`，倉鼠世界右上角的「✨ 精緻／🍬 可愛」可以切換比較，會記住上次選的，後院也跟著換
  - 用 three.js 的標準材質（霧面，像陶土、木頭玩具），不用自己寫的卡通著色
  - 真的柔和陰影（PCF soft，1024²）。太陽跟著鏡頭走、固定在畫面左上方，所以小星球轉到哪一面都是亮的
  - 暖色主光、淡藍補光、天光（天空色／地面色），亮的地方暖、暗的地方冷
  - ACES 電影調色，和跟著鏡頭距離調整的淡霧
  - 圓角方塊：`book3d.js` 的 `box()`，用 `v2/vendor/RoundedBoxGeometry.js`（three.js r170 原檔，只改 import 路徑）
  - 沒有描邊，所以 draw call 從約 182 降到約 84；但陰影要多畫一次，實際順不順要在她的 iPad 上看
  - 雲自己發一點光（不然背光面灰灰的），也不投影子

- **今日任務**（`v3/tasks/`）：每天要練什麼由 v2 的規劃器排，題目沿用 v2 的 `activities.js`（邏輯不重寫）
  - **任務板**：v1 風格的彩色大卡片，一關一張，最後一張是寶箱；下方是「用今天的字玩」的 6 個遊戲
  - **題目畫面**：`tasks.css` 把 activities.js 那一組 class 改成 v1 的樣子。鍵盤是 v1 主頁的彩虹三排（紫、粉紅、藍綠）
  - 每天的進度存在 `daisy2_today_<日期>`，和 v2 同一個地方，所以在 v2 做過的不會不見
  - 金幣：一關 5、寶箱 40，一天只發一次；`?date=YYYYMMDD` 是預覽，另存一份、不發金幣
  - 殼載入 `words.js`、`calendar.js`、`mastery.js`、`rewards.js`、`audio.js`（和 v1 頁面同一份，唯讀）

- **計畫**：P0 骨架 → P1 可愛 3D 世界 → P2 今日任務 → P3/P4 遊戲中心 → P5 單字本、考卷、故事 → P6 家長區

## v2（進行中，`/v2/`）

完整規劃見 PR 描述。一句話：從「25 個選單項目的工具箱」變成「每天 10 分鐘的引導式學習」——
App 知道這是第幾週（`calendar.js`）、哪些字快忘了（`mastery.js` 的記憶盒），自動排好今天要做的事。

和 v1 **平行**：資料層共用（同一份 `daisy_mastery`、同一份 `petData`），UI 在 `/v2/` 全新建立，
兩邊賺的金幣、練的字互相看得到。滿意之後再把根目錄的 `index.html` 轉過去。

| 檔案 | 內容 |
|---|---|
| `v2/design.html` | P2a 設計稿：四個畫面 × 兩種風格（📖 繪本／✨ 明亮），上方工具列切換。**給 Daisy 選風格用**。🔈 語音檢查要在她的平板上開 |
| `v2/art/hamster.svg` | 從 `daisy_hamster.html` 抽出來的同一隻倉鼠。改長相兩邊一起改 |
| `v2/fonts/Andika-*.woff2` | SIL 的 Andika，**未修改的原檔**（OFL 1.1，見同目錄 `OFL.txt`）。`a`、`g` 是單層的，和學校教的手寫印刷體一樣。**不要子集化**：「Andika」是保留字型名稱，改過的版本不能再叫這個名字 |
| `v2/fonts/jf-openhuninn-2.1.ttf` | 中文字型 justfont **jf open 粉圓**（圓體，SIL OFL 1.1，見 `OFL-jf-openhuninn.txt`）。和 Andika 一樣是**未修改的原檔**：「open huninn / huninn」是保留字型名稱，裁字或轉檔就不能再叫這個名字。注音和聲調符號都有，v2 用到的 1,216 個中文字也都有。只有一個字重，粗體由瀏覽器合成。4.9 MB，**不放進 `sw.js` 的預先快取**（不然每次改版連只用 v1 的人都要重新下載），打開 v2 時才下載、由 SW 順手快取。`zhuyin.js` 會把帶注音的字寫死成 PingFang，v2 的 CSS 用 `body .zy` 蓋過去（v1 不受影響） |

設計原則（兩種風格共用）：

- **題型固定一個顏色**：see 天藍、hear 玫瑰、spell 柿橙、use 梅紫；完成葉綠、金幣麥黃
- **介面上的中文全部帶注音**，而且注音要讀得到：字的四成大、和字一樣深（第一版抄 zhuyin.js 的 .36em＋淡灰，19px 的按鈕旁注音只剩 7px）
- 每句說明旁邊都有 🔊 唸給她聽（zh-TW）
- 主要按鈕 ≥ 64px、圖示按鈕 ≥ 48px、鍵盤鍵高 ≥ 56px；**不用下拉選單**
- 答錯不出現紅色叉叉：輕輕搖一下，錯兩次後正確的鍵亮起來
- 拼字用**小寫**（Andika 的單層 a/g 只有小寫才看得出差別）

### 3D 試作：倉鼠的小星球（`v2/lab/planet.html`）

驗證「繪本風的 3D 倉鼠世界」在她的平板上跑不跑得動、好不好看。從 v2 設計稿上方的「🪐 小星球」進去。
**這是試作**：不接資料、不存進度，值得做下去才會進正式版。

- 引擎是 **Three.js r170**（`v2/vendor/three.module.min.js`，MIT，見 `THREE-LICENSE`）。單一檔案、沒有外部相依，所以可以直接放 repo 離線用。不用帳號、不用編輯器
- **所有東西都是程式捏的**，沒用免費 3D 素材：每套素材有自己的畫風，混在一起不像同一本書。風格統一靠著色器：
  ① 柔和的兩階明暗，暗面混冷紫而不是變黑 ② 暗面疊色鉛筆排線（螢幕座標，遠近一樣粗） ③ 手繪墨線（背面沿法線在螢幕上外推，粗細用雜訊起伏）
- 光源**跟著鏡頭**，轉到哪一面都是亮的
- 鏡頭對準「中心往倉鼠走一半」的那一點、從倉鼠略下方往上看 —— 倉鼠站在星球上緣、背後是天空，小王子插畫的構圖。對準中心的話倉鼠會被擠出畫面（踩過）
- 小零件（樹冠、花、雲、倉鼠身體）合併成單一幾何：draw call 372 → 172
- **自動降畫質**：連續 2 秒低於 45 fps 就把解析度從 2 降到 1.5、再到 1.25。fps 一定要用真實時間量 —— 動畫用的 `dt` 夾在 0.05 秒以內，拿它算永遠是「20 fps」，降畫質永遠不會觸發（踩過）
- 右上角的 fps 是給你在她平板上看的。**雲端測試機沒有 GPU（軟體繪圖），數字不代表平板**

### 3D 地區：後院菜園（`v2/lab/garden.html`）

從小星球點小屋旁邊的「🥕 後院」進去：倉鼠走過去、鏡頭俯衝，再換頁。回來時倉鼠站在菜園旁邊。
**和 v1 的後院共用同一份存檔**：在 v1 種的菜在 v2 收得到，反過來也一樣。

| 檔案 | 內容 |
|---|---|
| `v2/lab/book3d.js` | **所有地區共用**的繪本零件：調色盤、繪本著色器、墨線、合併幾何、樹花雲小屋、倉鼠和牠的動作、畫面與自動降畫質。新地區 import 這支，自動就是同一本書 |
| `v2/lab/farm.js` | 菜園**規則**（純函式，沒有畫面）。作物、價錢、天數、賣價、經驗、升級、每日挑戰都和 v1 一模一樣 |
| `v2/lab/petstore.js` | 讀寫 `users/<密碼>/petData`。**一律用 transaction** |
| `v2/lab/garden.js` | 後院的 3D 場景 |

- **★ 寫入一律用 transaction，不要學 v1 整包 `set(petData)`**：v1 和 v2 可能同時開著，整包 set 會把對方剛寫的蓋掉。種菜時扣錢、種下、挑戰進度在同一個 transaction 裡，要嘛一起成功、要嘛都不算
- 菜園的「今天」用**裝置本地時間**（跟 v1 的 `farmDay()` 一樣），不是 `calendar.js` 的台北時間 —— 存檔是 v1 寫的，基準要對齊
- `tests/run.js` 的「作物表和 v1 一模一樣」**直接讀 v1 的原始碼比對**。改了任何一邊的價錢、天數，測試就會失敗
- 沒登入是**試玩模式**（存在 `localStorage["daisy2_demo_pet"]`，不碰任何人的存檔）。試玩模式可以加 `?day=YYYYMMDD` 跳到別天，不用等到明天就看得到菜長大
- 有密碼但連不上網路：只能看不能種。存不進去的動作乾脆不給做，不然她以為種下去了，下次打開卻不見
- 標籤貼的位置：後排的田貼在**後緣**，前排貼在**前緣下面**。貼在田的正上方的話，從斜上方看，前排的「上方」剛好是後排的田（踩過）
- 倉鼠走路會繞走道，不會從田上穿過去

### 「今天」頁（`v2/index.html`，P2b）

v2 的首頁。她打開 v2，**不用選分類、不用選週次**：App 看日曆和記憶盒，排好今天的小徑（約 10 分鐘），
走到最後開寶箱，再去小星球找倉鼠玩。v1 選單的「✨ v2（beta）」進來就是這一頁。

| 檔案 | 內容 |
|---|---|
| `v2/core/planner.js` | **排今天的小徑**（純函式，`tests/run.js` 有 17 個測試） |
| `v2/core/activities.js` | 每一關：看新字、聽一聽、選意思、填填看、拼拼看（含週四的聽寫小考） |
| `v2/core/cloze.js` | 填填看（句子填空）：把單字卡的例句挖空、挑誘答（純函式，有測試） |
| `v2/core/kit.js` | 字的資料、注音、聲音、金幣 |
| `v2/core/ui.css` | **設計系統**（Daisy 選的繪本風）。v2 的頁面只用這裡的 tokens |

| 那天是 | 小徑 |
|---|---|
| 複習週（Wk 8–9 期中、18–19 期末） | 聽一聽 5 → 選意思 5 → 填填看 5 → 拼拼看 6 → 寶箱，從範圍內挑到期的、最弱的字 |
| 新字週 週一～三 | 看新字（本週的字分三天看完）→ 選意思 → 拼拼看（**只出本週要考的 FET 字**）→ 週一聽一聽／週二、三填填看 → 寶箱 |
| 週四 | 暖身 → **聽寫小考**（本週全部 FET 字，只有聲音）→ 寶箱 |
| 週五考試日 | 聽一聽 → 選意思（輕鬆一點）→ 寶箱 |
| 週末 | 選意思 → 填填看 → 拼拼看（到期的、最弱的）→ 寶箱 |

- **一天的小徑第一次打開就定下來**，存在 `localStorage["daisy2_today_<YYYYMMDD>"]`。練到一半記憶盒會變，重排的話會換一批字
- **熟練度只記第一次作答**。答錯的字排到這一關最後再練一次，但不再記 —— 看過答案之後再答對，不能算她會了
- 到期的字永遠優先，不受「前面幾關挑過」的限制（第一版會避開，到期的字整天都沒被複習到；測試抓到的）
- 專有名詞（Africa、Earth…）在 `wordEntries` 裡是**大寫的 key**。查字一律先用原字、查不到再用小寫（`kit.js` 的 `entryOf`）—— 只用小寫查的話，週四的小考會少考三個字
- 金幣：一關 5、寶箱 40，一天只發一次（重玩已經過的關卡不再發），用 `rewards.js` 的 transaction
- 沒登入可以玩，但金幣存不進去：右上角顯示「試玩」，點了會說明
- **填填看**用單字卡的例句（`wordExamples`）挖空，只出 **CET** 的字（CET 要「認得、也會用」，FET 練的是拼）。只用例句裡是**原形**的字（290 個裡 280 個）：peeked、creatures 這種變化形，選項要跟著變化，但我們沒有詞性，猜錯會出現 *swimmed —— 寧可不出。🔊 唸句子時空格唸成停頓，答完再唸整句
- 誘答還沒看詞性，偶爾會出現兩個都說得通的選項（That is not ___! → fair／huge）。P4 補詞性時一起處理
- `?date=YYYYMMDD` 可以預覽別天的小徑（例如 `?date=20261105` 看週四的聽寫小考）。**預覽另存在 `daisy2_preview_<日期>`、不發金幣**：不然先預覽明天、走完一遍，她明天打開就全打勾了
- iPad 的 Safari 規定第一次發聲要在「點下去的那一刻」同步執行，所以每一關第一個字的發音都不能放進 `setTimeout`
- **離線**：v2 不另開 Service Worker，用根目錄那支（`sw.js` 的 `LOCAL_ASSETS` 列了 v2 的檔案；`v2/index.html` 也會註冊它，直接開 v2 的書籤也行）。兩支 SW 的 scope 會疊在一起、更新時機各走各的，不值得。**v2 新增檔案要加進 `LOCAL_ASSETS`**，`tests/run.js` 會檢查
- 還沒做（在後面的階段）：家長頁

### 書架（`v2/library.html`，P4）

v2 **不重寫 v1 的遊戲**。書架是一面大圖示、不用下拉選單的入口，點下去開 v1 原本那一頁。

| 檔案 | 內容 |
|---|---|
| `v2/core/shelf.js` | 書架上有什麼（遊戲、故事、工具、考卷），名稱都帶注音 |
| `wordset.js` 的 `?set=` | `daisy_memory.html?set=sea,valley,…` 直接玩這組字（類別「🌟 今天的字」，不進抽籤池），左下角多一顆「✨ 回書架」。**沒帶 `?set` 時什麼都不做**，v1 不變 |
| `pos.js` | 這學期每個字的詞性，**看單字卡例句裡怎麼用**（notice 在例句裡是動詞）。換學期要補，測試會檢查 |
| `v2/core/papers.js` | 自動出選擇填空卷（純函式，有測試） |
| `daisy_paper.html?c=fet&wk=Wk%2010` | 自動卷的頁面，沿用 `cloze_quiz.js`（和手工卷同一套計分、金幣、熟練度） |

- **用今天的字玩**：書架最上面一格，把今天小徑上的字帶進翻翻樂、打地鼠、夾娃娃、推幣機、猜單字、字母重組。開完寶箱也有一顆按鈕直接過去。今天還沒排小徑時，這一格就是普通的「單字遊戲」（照 v1 抽一組），不鎖
- **考卷**：到這週為止每週一張，新的在前面。有手工卷（課本原句）用手工卷，沒有就自動出：
  - 用單字卡例句挖空（和「填填看」同一套規則，只用原形）
  - 誘答挑**同詞性**的字，`a ___` / `an ___` 的母音也要對得上；先挑同一週的字
  - 同一週每次出的一樣（週次當亂數種子），重新整理不換題
  - 例句偶爾會提到同週另一個字（`A bison is a big ___.` 洩漏 bison 那題），會拿掉洩漏最多的題目，最少留 8 題。全學期還剩 2 處，測試把上限定在 2
  - 限制：只看詞性、不懂意思，偶爾兩個選項都說得通（`Lions live in ___.`：Africa／Asia）
- v1 的遊戲記熟練度時一律寫明題型（猜單字、字母重組 → spell；測驗卷 → use；聽寫 → spell；跑酷的聽力門、餐廳的「只用聽的」→ hear）。以前全部被記成 see，測試會擋
