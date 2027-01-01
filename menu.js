// menu.js — 左上角的浮動下拉選單，全站共用
//
// 為什麼不是獨立的首頁：主頁就是倉鼠頁，選單只是疊在上面的一層，
// 不該為了看選單而離開遊戲。
// 任何頁面 <script src="./menu.js"></script> 就會自動長出來。

const MENU_GROUPS = [
  { title: "", items: [
    { href: "daisy_hamster.html", emoji: "🐹", name: "倉鼠拼字冒險", home: true }
  ]},
  { title: "查東西", items: [
    { href: "daisy_dictionary.html", emoji: "📖", name: "查單字", note: "英翻中・有注音" },
    { href: "daisy_speak.html", emoji: "🎙️", name: "說給我看", note: "按住說話・變成字＋注音" },
    { href: "flashcards.html", emoji: "🃏", name: "單字卡", note: "複習自己收的字" },
    { href: "wordbook.html", emoji: "📒", name: "單字總表", note: "所有單字・看熟練度" }
  ]},
  { title: "讀故事", items: [
    { href: "lesson_hub.html",  emoji: "🏫", name: "課文教學", note: "逐句帶讀・唸給妳聽" },
    { href: "story_hub.html",   emoji: "📚", name: "課文複習" }
  ]},
  { title: "玩遊戲", items: [
    { href: "daisy_memory.html",   emoji: "🎴", name: "翻翻樂", note: "配對英文和中文" },
    { href: "daisy_whack.html",    emoji: "🔨", name: "打地鼠", note: "聽發音敲對的字" },
    { href: "daisy_boss.html",     emoji: "⚔️", name: "弱字怪獸戰", note: "打倒不熟的字" },
    { href: "daisy_runner.html",   emoji: "🏃", name: "倉鼠跑酷", note: "衝進對的那道門" },
    { href: "daisy_restaurant.html", emoji: "🍳", name: "倉鼠餐廳", note: "聽客人用英文點餐" },
    { href: "daisy_pusher.html",   emoji: "💰", name: "單字推幣機", note: "投對格子推金幣" },
    { href: "daisy_claw.html",     emoji: "🕹️", name: "單字夾娃娃", note: "夾出對的那隻" },
    { href: "daisy_hangman.html",  emoji: "🎯", name: "猜單字" },
    { href: "daisy_scramble.html", emoji: "🫧", name: "字母重組" },
    { href: "daisy_snake.html",    emoji: "🐛", name: "彩虹小蟲" },
    { href: "daisy_hex.html",      emoji: "🐱", name: "圍貓貓" }
  ]},
  { title: "算數學", items: [
    { href: "daisy_multiply.html", emoji: "✖️", name: "九九乘法", note: "看表・練習・唸給妳聽" }
  ]},
  // 這一組原本平舖 19 項，其中 12 項是長得一樣的「Wk N 填空」，而課表的 CET
  // 排到 Wk 20 —— 線性列下去不可能收斂。全部收進練習中心，以後加卷子
  // 只動那一頁的 PAPERS 表，選單不用改。
  { title: "練習與測驗", items: [
    { href: "daisy_final_review.html", emoji: "🎓", name: "期末複習考", note: "5份模擬考・文法專門考・複習卡" },
    { href: "https://drive.google.com/drive/folders/1WLJUOOfStJMxpR8UzKmmBVWuR6zPU67L", emoji: "📖", name: "五課課文", note: "原始PDF・需登入家人帳號" },
    { href: "daisy_practice.html", emoji: "📝", name: "練習中心", note: "所有測驗・看每週進度" },
    { href: "daisy_mistakes.html", emoji: "📕", name: "錯題本", note: "答錯過的字集中重練" }
  ]},
  { title: "給爸媽", items: [
    { href: "parent_dashboard.html", emoji: "👨‍👩‍👧", name: "學習後台" },
    { href: "midterm_checklist.html", emoji: "✅", name: "期中考複習清單", note: "爸媽一起勾・跨裝置同步" },
    { href: "words_review.html",     emoji: "🔍", name: "注音校對" },
    { href: "daisy_about.html",      emoji: "📣", name: "功能總覽", note: "分享給朋友看的那一頁" }
  ]},
  // v2 和 v1 平行試用：v1 完全照舊，想試新版的時候從這裡進去，v2 裡也有一顆
  // 「回 v1」。兩邊共用同一份進度和金幣，來回切換不會掉資料。
  { title: "試用", items: [
    { href: "v2/", emoji: "✨", name: "v2（beta）", note: "新版介面・試用中" }
  ]},
  // 一上的課文。二上已經不考，檔案留著，放到最下面
  { title: "小一課文（舊）", items: [
    { href: "autumn_book.html", emoji: "🍂", name: "My Autumn Book" },
    { href: "every_season.html",emoji: "🌸", name: "Every Season" },
    { href: "georgia_eyes.html",emoji: "🎨", name: "Through Georgia's Eyes" }
  ]}
];

function currentPageName() {
  const f = location.pathname.split("/").pop() || "daisy_hamster.html";
  return f;
}

function buildMenuMarkup() {
  const here = currentPageName();
  const groups = MENU_GROUPS.map((g) => {
    const items = g.items.map((it) => {
      const active = it.href === here;
      return `<a class="dm-item${active ? " dm-active" : ""}" href="${it.href}">
        <span class="dm-emoji">${it.emoji}</span>
        <span class="dm-text"><b>${it.name}</b>${it.note ? `<i>${it.note}</i>` : ""}</span>
        ${active ? '<span class="dm-dot">●</span>' : ""}
      </a>`;
    }).join("");
    return (g.title ? `<div class="dm-title">${g.title}</div>` : "") + items;
  }).join("");

  const ver = typeof APP_VERSION !== "undefined" ? APP_VERSION : "未知版本";
  const foot = `<div class="dm-ver">
      <span>版本 ${ver}</span>
      <button id="dm-refresh" type="button">強制更新</button>
    </div>
    <div class="dm-voice">
      <label for="dm-vsel">🔊 英文朗讀</label>
      <div class="dm-vrow"><select id="dm-vsel"></select><button id="dm-vtest" type="button">試聽</button></div>
      <small id="dm-vhint"></small>
    </div>`;

  return `<button class="dm-btn" id="dm-btn" aria-label="選單" aria-expanded="false">☰</button>
    <div class="dm-backdrop" id="dm-backdrop"></div>
    <nav class="dm-panel" id="dm-panel" aria-label="全站選單">${foot}${groups}</nav>`;
}

function injectMenuStyles() {
  if (document.getElementById("dm-styles")) return;
  const el = document.createElement("style");
  el.id = "dm-styles";
  el.textContent = `
.dm-btn{position:fixed;left:10px;top:calc(8px + env(safe-area-inset-top));z-index:10000;
  width:40px;height:40px;border:0;border-radius:50%;cursor:pointer;
  background:rgba(123,31,162,.92);color:#fff;font-size:19px;line-height:1;
  box-shadow:0 3px 10px rgba(0,0,0,.32)}
.dm-btn:active{transform:scale(.94)}
/* 從遊戲中心的機台進來的時候，長一顆「回倉鼠的家」。
   她是小孩，不會想到要去翻漢堡選單才找得到出口。

   放右上角而不是 ☰ 旁邊：每一頁的標題都置中靠上，放左邊會把標題壓掉
   （實測「翻翻樂 Memory Match」的中文整個被蓋住）。
   而且出現 4 秒之後會縮成一顆圓的，長時間佔著畫面右上角也很吵。 */
.dm-back{position:fixed;right:10px;top:calc(8px + env(safe-area-inset-top));z-index:10000;
  display:flex;align-items:center;justify-content:flex-start;gap:6px;
  height:40px;max-width:180px;padding:0 13px 0 11px;overflow:hidden;
  border:0;border-radius:999px;cursor:pointer;
  background:rgba(123,31,162,.92);color:#fff;
  font-family:"Noto Sans TC","PingFang TC",-apple-system,sans-serif;
  font-size:.82rem;font-weight:800;line-height:1;white-space:nowrap;
  box-shadow:0 3px 10px rgba(0,0,0,.32);
  transition:max-width .35s ease,padding .35s ease}
.dm-back:active{transform:scale(.95)}
.dm-back .dm-back-emoji{font-size:1.05rem;flex:0 0 auto}
.dm-back .dm-back-text{transition:opacity .25s ease}
.dm-back.dm-mini{max-width:40px;padding:0 0 0 9px}
.dm-back.dm-mini .dm-back-text{opacity:0}
@media (prefers-reduced-motion: reduce){ .dm-back,.dm-back .dm-back-text{transition:none} }
.dm-backdrop{position:fixed;inset:0;z-index:9998;background:rgba(0,0,0,.35);
  opacity:0;pointer-events:none;transition:opacity .18s}
.dm-backdrop.dm-open{opacity:1;pointer-events:auto}
.dm-panel{position:fixed;left:8px;top:calc(54px + env(safe-area-inset-top));z-index:9999;
  width:min(264px,calc(100vw - 24px));max-height:calc(100vh - 76px);overflow-y:auto;
  background:#fff;border-radius:18px;padding:8px;
  box-shadow:0 12px 40px rgba(0,0,0,.3);
  font-family:"Noto Sans TC","PingFang TC",-apple-system,sans-serif;
  opacity:0;transform:translateY(-8px) scale(.97);pointer-events:none;
  transition:opacity .18s,transform .18s;transform-origin:top left}
.dm-panel.dm-open{opacity:1;transform:none;pointer-events:auto}
.dm-title{font-size:.68rem;font-weight:800;color:#a9a6b8;letter-spacing:.09em;
  padding:10px 10px 5px}
.dm-item{display:flex;align-items:center;gap:10px;padding:9px 10px;border-radius:12px;
  text-decoration:none;color:#3c3b47}
.dm-item:active{background:#f3effa}
.dm-active{background:#f6f1fb}
.dm-emoji{font-size:1.15rem;line-height:1;width:22px;text-align:center;flex:none}
.dm-text{display:flex;flex-direction:column;line-height:1.25;min-width:0}
.dm-text b{font-size:.94rem;font-weight:700}
.dm-text i{font-size:.72rem;color:#8b88a0;font-style:normal;margin-top:2px}
.dm-dot{margin-left:auto;color:#ab47bc;font-size:.6rem}
.dm-ver{border-bottom:1px solid #f0eef8;margin-bottom:4px;padding:6px 8px 10px;
  display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.dm-ver span{font-size:.7rem;color:#8b88a0;flex:1;font-variant-numeric:tabular-nums}
.dm-ver button{border:1.5px solid #e3dff0;background:#fff;color:#7b1fa2;border-radius:99px;
  padding:5px 11px;font-size:.7rem;font-weight:700;cursor:pointer;font-family:inherit;white-space:nowrap}
.dm-ver button:active{background:#f6f1fb}
.dm-voice{border-bottom:1px solid #f0eef8;margin-bottom:4px;padding:4px 8px 10px;font-size:.72rem;color:#5c5873}
.dm-voice label{font-weight:700;display:block;margin-bottom:4px}
.dm-vrow{display:flex;gap:6px}
.dm-vrow select{flex:1;min-width:0;font-size:.72rem;padding:4px 6px;border:1.5px solid #e3dff0;border-radius:10px;background:#fff;font-family:inherit}
.dm-vrow button{border:1.5px solid #e3dff0;background:#fff;color:#7b1fa2;border-radius:99px;padding:4px 10px;font-size:.7rem;font-weight:700;cursor:pointer;font-family:inherit}
.dm-voice small{display:block;margin-top:5px;color:#8b88a0;line-height:1.45}
.dm-voice small:empty{display:none}
.dm-stale span{color:#d6336c;font-weight:700}
.dm-stale span::before{content:"有新版本　"}
.dm-stale button{border-color:#f06595;background:#ffe8ef;color:#c2255c}
.dm-hasnew::after{content:"";position:absolute;right:1px;top:1px;
  width:11px;height:11px;border-radius:50%;background:#ff4757;border:2px solid #fff}
@media (prefers-reduced-motion:reduce){.dm-panel,.dm-backdrop{transition:none}}`;
  document.head.appendChild(el);
}

/** 等新的 Service Worker 接手；等不到也不卡住，重載一次通常就換過去了 */
function waitForNewWorker(ms) {
  return new Promise((done) => {
    const timer = setTimeout(done, ms);
    navigator.serviceWorker.addEventListener("controllerchange", () => {
      clearTimeout(timer);
      done();
    }, { once: true });
  });
}

/**
 * 從網路核對版本。
 * 選單上顯示的版本號是從快取裡的 version.js 來的 —— 快取是舊的，那個數字就是舊的，
 * 所以光看它分不出「已經是最新」和「根本沒更新到」。這支直接問網路，
 * 有新版就把按鈕改成看得懂的字，並在 ☰ 上點一顆紅點。
 */
function checkForUpdate() {
  if (typeof fetch !== "function") return;
  fetch("./version.js?ts=" + Date.now(), { cache: "no-store" })
    .then((r) => (r.ok ? r.text() : null))
    .then((text) => {
      const m = text && text.match(/APP_VERSION\s*=\s*"([^"]+)"/);
      const here = typeof APP_VERSION !== "undefined" ? APP_VERSION : "";
      if (!m || !here || m[1] === here) return;

      const box = document.querySelector(".dm-ver");
      const btn = document.getElementById("dm-refresh");
      const hamburger = document.getElementById("dm-btn");
      if (box) box.classList.add("dm-stale");
      if (btn) btn.textContent = "更新到 " + m[1];
      if (hamburger) hamburger.classList.add("dm-hasnew");

      // 既然已經知道有新版，就順手叫 Service Worker 去裝，不用等瀏覽器自己想到。
      // 裝好之後她下次打開就是新的，連按鈕都不用按。
      if (navigator.serviceWorker)
        navigator.serviceWorker.getRegistrations()
          .then((regs) => regs.forEach((r) => r.update().catch(() => {})))
          .catch(() => {});
    })
    .catch(() => { /* 離線就算了，本來就沒得更新 */ });
}

/**
 * 「⬅ 回倉鼠的家」：只有從遊戲中心的機台走進來才會出現。
 *
 * daisy_hamster.html 在跳進機台前會寫 sessionStorage["daisy_from_game"]，
 * 回到倉鼠頁時 welcomeBackFromGame() 會把它讀掉。所以只要這個旗標還在，
 * 就代表「她是從機台進來的、還沒回去」，這時候才顯示按鈕。
 * 直接從選單點進遊戲的不顯示，免得在每一頁都多一顆按鈕擋住畫面。
 */
function addBackToHamster() {
  if (document.getElementById("dm-back")) return;
  if (currentPageName() === "daisy_hamster.html") return;
  let from = null;
  try { from = sessionStorage.getItem("daisy_from_game"); } catch (e) { return; }
  if (!from) return;

  const b = document.createElement("button");
  b.id = "dm-back";
  b.className = "dm-back";
  b.type = "button";
  b.title = "回倉鼠的家";
  b.setAttribute("aria-label", "回倉鼠的家");
  b.innerHTML = '<span class="dm-back-emoji">🐹</span>' +
                '<span class="dm-back-text">回倉鼠的家</span>';
  b.addEventListener("click", () => { location.href = "daisy_hamster.html"; });
  // 再點一下會展開，忘記它是什麼的時候可以確認
  b.addEventListener("pointerenter", () => b.classList.remove("dm-mini"));
  document.body.appendChild(b);
  // 先讓她看到完整的字，4 秒後縮成一顆圓的，不要一直擋著右上角
  setTimeout(() => b.classList.add("dm-mini"), 4000);
}

function initMenu() {
  if (document.getElementById("dm-btn")) return;
  injectMenuStyles();
  const host = document.createElement("div");
  host.innerHTML = buildMenuMarkup();
  while (host.firstChild) document.body.appendChild(host.firstChild);

  const btn = document.getElementById("dm-btn");
  const panel = document.getElementById("dm-panel");
  const back = document.getElementById("dm-backdrop");

  addBackToHamster();

  const setOpen = (open) => {
    panel.classList.toggle("dm-open", open);
    back.classList.toggle("dm-open", open);
    btn.setAttribute("aria-expanded", String(open));
    btn.textContent = open ? "✕" : "☰";
  };

  btn.addEventListener("click", () => setOpen(!panel.classList.contains("dm-open")));

  // 「強制更新」：清掉快取，叫 Service Worker 重抓一份新的，等它接手再重載。
  //
  // 這裡踩過三個坑，都會讓按鈕看起來沒作用：
  //   1. 原本會 unregister() Service Worker。註銷之後頁面重新註冊、重新 install，
  //      而 install 預設走 HTTP 快取，等於把剛剛刪掉的舊檔又抓回來一次。
  //      改成 update()：它會繞過 HTTP 快取重抓 sw.js，新的 SW 再用
  //      cache:'reload' 裝一份真正新鮮的檔案（見 sw.js 的 install）。
  //   2. 原本結尾是 location.reload(true)。那個 true 早就從規範拿掉、
  //      所有瀏覽器都忽略，等於普通重整，照樣吃 HTTP 快取。
  //   3. 順序不能顛倒：一定要先刪快取再 update()，反過來會把新裝好的檔案刪掉。
  // 掛到 window，讓其他地方也叫得到 ——
  // 倉鼠世界是全螢幕的，那裡看不到 ☰，得在裡面另外放一顆更新鈕。
  window.daisyForceRefresh = async function (btn) {
    if (btn) { btn.textContent = "更新中…"; btn.disabled = true; }
    try {
      if (window.caches) {
        const names = await caches.keys();
        await Promise.all(names.map((n) => caches.delete(n)));
      }
      if (navigator.serviceWorker) {
        const regs = await navigator.serviceWorker.getRegistrations();
        await Promise.all(regs.map((r) => r.update().catch(() => {})));
        await waitForNewWorker(6000);
      }
    } catch (e) { /* 清不掉就算了，還是重新載入 */ }
    location.reload();
  };

  const refresh = document.getElementById("dm-refresh");
  if (refresh) refresh.addEventListener("click", () => window.daisyForceRefresh(refresh));

  initVoicePicker();
  checkForUpdate();
  back.addEventListener("click", () => setOpen(false));
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") setOpen(false); });
}

// ── 英文朗讀的聲音 ──────────────────────────────────────────
// speech.js 會自動挑這台裝置上最好的美式女聲；這裡讓爸媽想換的時候可以換，
// 並在聲音不夠好的時候，告訴他們去哪裡下載高品質的聲音。
function initVoicePicker() {
  const sel = document.getElementById("dm-vsel");
  const test = document.getElementById("dm-vtest");
  const hint = document.getElementById("dm-vhint");
  if (!sel) return;
  const S = () => window.daisySpeech;
  const fill = () => {
    const sp = S();
    if (!sp || !sp.available) { sel.innerHTML = "<option>這個瀏覽器不能朗讀</option>"; sel.disabled = true; return; }
    let pref = "";
    try { pref = localStorage.getItem("daisy_en_voice") || ""; } catch (e) { }
    const names = sp.choices();
    sel.innerHTML = `<option value="">自動（${sp.current() || "預設"}）</option>`
      + names.map((n) => `<option value="${n.replace(/"/g, "&quot;")}">${n}</option>`).join("");
    sel.value = names.indexOf(pref) >= 0 ? pref : "";
    const ios = /iPad|iPhone|iPod/.test(navigator.userAgent) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
    const clips = sp.clipCount();
    hint.textContent = (clips ? `課文有 ${clips} 句用錄好的老師聲音。` : "")
      + (sp.isGood() ? "" : ios
        ? "想要更自然的聲音：設定 → 輔助使用 → 朗讀內容 → 聲音 → 英文 → 下載 Ava（高品質），再回來選它。"
        : "這台裝置的內建聲音比較普通；用 Edge 或 Chrome 打開會有比較自然的女聲。");
  };
  fill();
  if (window.speechSynthesis && speechSynthesis.addEventListener) speechSynthesis.addEventListener("voiceschanged", fill);
  setTimeout(fill, 1500);                      // 音檔對照表和聲音清單都是非同步來的
  sel.addEventListener("change", () => { S() && S().setVoice(sel.value); fill(); });
  test.addEventListener("click", () => {
    if (!window.speechSynthesis) return;
    speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance("Hi Daisy! Let's read the story together.");
    u.lang = "en-US"; u.rate = 0.9;
    speechSynthesis.speak(u);
  });
}

// 每一頁都要用到朗讀，跟 audio.js 一樣由 menu.js 帶進來
function loadSpeechJs() {
  if (window.daisySpeech) return;
  if (document.querySelector('script[src$="speech.js"]')) return;
  const s = document.createElement("script");
  s.src = "./speech.js";
  document.head.appendChild(s);
}

// ── 音效 ────────────────────────────────────────────────────
// 每個頁面本來都各自有一個 playTone()，就是一個裸振盪器，聽起來是「嗶」。
// audio.js 改用真的音檔（sfx/*.wav）。menu.js 已經是全站都會載的檔案，
// 就順手把它帶進來，不用去改十幾個 HTML。
function loadAudioJs() {
  if (window.daisyAudio) return;                                   // 已經載過
  if (document.querySelector('script[src$="audio.js"]')) return;   // 頁面自己放了
  const s = document.createElement("script");
  s.src = "./audio.js";
  s.defer = true;
  document.head.appendChild(s);
}

/**
 * 播音效：先試音檔，檔案還沒載好才退回該頁原本的 playTone()。
 * 回傳 true 代表這次是用合成音頂替的 —— 原本用兩個 playTone 串成
 * 「叮咚」的地方靠它判斷要不要補第二聲。
 *
 * 倉鼠頁自己有一份同名的（怕 menu.js 載不到就整頁壞掉），所以先讓路。
 */
if (typeof window !== "undefined" && typeof window.snd !== "function") {
  window.snd = function (name, freq, type, duration) {
    try { if (window.sfx && window.sfx(name)) return false; } catch (e) { }
    if (freq && typeof window.playTone === "function") {
      window.playTone(freq, type || "sine", duration || 0.1);
    }
    return true;
  };
}

if (typeof document !== "undefined") {
  loadSpeechJs();
  loadAudioJs();
  document.readyState === "loading"
    ? document.addEventListener("DOMContentLoaded", initMenu)
    : initMenu();
}
