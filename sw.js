const CACHE_NAME = 'daisy-20270101-1205';

const LOCAL_ASSETS = [
  './',
  './index.html',
  './daisy_hamster.html',
  './daisy_snake.html',
  './daisy_dictionary.html',
  './story_hub.html',
  './lesson_hub.html',
  './speech.js',
  './lesson_dancing_around.html',
  './lesson_home_prairie.html',
  './lesson_arnold_apple_tree.html',
  './lesson_big_swim.html',
  './lesson_stars_planets.html',
  './lesson_night_sky.html',
  './lesson_little_pip.html',
  './lesson_img/nightsky_cover.webp',
  './lesson_img/nightsky_stars.webp',
  './lesson_img/nightsky_meteor.webp',
  './lesson_img/big_dipper.svg',
  './lesson_img/pip_01.webp',
  './lesson_img/pip_04.webp',
  './lesson_img/pip_05.webp',
  './lesson_img/pip_08.webp',
  './lesson_img/pip_11.webp',
  './lesson_img/pip_13.webp',
  './lesson_img/pip_15.webp',
  './lesson_img/pip_16.webp',
  './lesson_img/pip_25.webp',
  './lesson_img/pip_27.webp',
  './lesson_img/pip_30.webp',
  './lesson_img/pip_32.webp',
  './lesson_img/pip_35.webp',
  './lesson_img/pip_40.webp',
  './lesson_img/pip_41.webp',
  './lesson_img/pip_43.webp',
  './lesson_img/pip_45.webp',
  './lesson_img/pip_48.webp',
  './lesson_img/pip_51.webp',
  './lesson_img/pip_53.webp',
  './lesson_img/pip_56.webp',
  './lesson_img/pip_61.webp',
  './lesson_img/pip_cover.webp',
  './manifest.json',
  './style.css',
  './words.js',
  './zhuyin.js',
  './inflect.js',
  './cedict.js',
  './daisy_speak.html',
  './zhuyin_chars.js',
  './lookups.js',
  './mastery.js',
  './calendar.js',
  './pos.js',
  './daisy_paper.html',
  './menu.js',
  './version.js',
  './wordlists.js',
  './wordset.js',
  './flashcards.html',
  './wordbook.html',
  './exams.js',
  './final_questions.js',
  './firebase-config.js',
  './words_review.html',
  './daisy_hangman.html',
  './daisy_scramble.html',
  './parent_dashboard.html',
  './midterm_checklist.html',
  './daisy_about.html',
  './manifest_dictionary.json',
  './dict-icon-192.png',
  './dict-icon-512.png',
  './dict-icon-maskable.png',
  './final_questions.js',
  './icon-192.png',
  './icon-512.png',
  './daisy_memory.html',
  './daisy_whack.html',
  './daisy_boss.html',
  './daisy_runner.html',
  './daisy_restaurant.html',
  './daisy_pusher.html',
  './daisy_claw.html',
  './rewards.js',
  './daisy_practice.html',
  './daisy_mistakes.html',
  './daisy_cet_read1.html',
  './daisy_cet_read2.html',
  './daisy_fet_read_cactus.html',
  './daisy_fet_read_pip.html',
  './daisy_cet_read_bigswim.html',
  './daisy_cet_cloze.html',
  './daisy_cet_dictation.html',
  './daisy_phonics_ie.html',
  './daisy_irregular_past.html',
  './passage_cloze.js',
  './daisy_cet_wk1.html',
  './daisy_cet_wk3.html',
  './daisy_cet_wk4.html',
  './daisy_cet_wk5.html',
  './daisy_cet_wk6.html',
  './daisy_cet_wk7.html',
  './daisy_fet_wk1.html',
  './daisy_fet_wk2.html',
  './daisy_fet_wk3.html',
  './daisy_fet_wk4.html',
  './daisy_fet_wk5.html',
  './daisy_fet_wk6.html',
  './cloze_quiz.js',
  './daisy_vocab_final.html',
  './daisy_grammar_final.html',
  './daisy_final_review.html',
  './daisy_hex.html',
  './daisy_multiply.html',
  './fx.css',
  './fx.js',
  './audio.js',
  './sfx/coin.wav',
  './sfx/pop.wav',
  './sfx/eat.wav',
  './sfx/jump.wav',
  './sfx/land.wav',
  './sfx/levelup.wav',
  './sfx/error.wav',
  './sfx/success.wav',
  './sfx/sparkle.wav',
  './sfx/whoosh.wav',
  './sfx/splash.wav',
  './sfx/bump.wav',
  './sfx/ride.wav',
  './sfx/door.wav',
  './sfx/sleep.wav',
  './sfx/wheel.wav',
  './sfx/click.wav',
  './fredoka-latin.woff2',
  './scene-meadow.svg',
  './habitat-far.svg',
  './habitat-mid.svg',
  './habitat-near.svg',
  './habitat-front.svg',
  './platform.svg',
  './platform-wood.svg',
  './platform-shelf.svg',
  './room-far.svg',
  './room-near.svg',
  './room-front.svg',
  './arcade-far.svg',
  './arcade-near.svg',
  './arcade-front.svg',
  './platform-neon.svg',
  './fair-far.svg',
  './fair-near.svg',
  './fair-front.svg',
  './world-map.svg',
  './park-far.svg',
  './park-near.svg',
  './street-far.svg',
  './street-near.svg',
  './street-front.svg',
  './beach-far.svg',
  './beach-near.svg',
  './beach-front.svg',
  './final_exam_pronunciation.html',
  './autumn_book.html',
  './every_season.html',
  './georgia_eyes.html',
  './midterm_questions.js',
  './snake_icon.svg',
  // v2（beta）：她從選單進 v2 之前，根目錄這支 Service Worker 已經裝好了，
  // 所以 v2 不另開一支 —— 兩支 SW 的 scope 會疊在一起，更新時機也會各走各的。
  // tests/run.js 會檢查 v2 底下每個要用到的檔案都列在這裡，漏了就離線打不開
  './v2/',
  './v2/index.html',
  './v2/today.html',
  './v2/library.html',
  './v2/core/shelf.js',
  './v2/core/ui.css',
  './v2/core/kit.js',
  './v2/core/planner.js',
  './v2/core/activities.js',
  './v2/core/cloze.js',
  './v2/core/papers.js',
  './v2/fonts/Andika-Regular.woff2',
  './v2/fonts/Andika-Bold.woff2',
  './v2/art/hamster.svg',
  './v2/vendor/three.module.min.js',
  './v2/vendor/RoundedBoxGeometry.js',
  './v2/lab/book3d.js',
  './v2/lab/planet.html',
  './v2/lab/planet.js',
  './v2/lab/garden.html',
  './v2/lab/garden.js',
  './v2/lab/farm.js',
  './v2/lab/petstore.js'
];

// 跨網域資源（CDN / Firebase）不放進 install 階段：任何一個失敗都會讓
// cache.addAll() 整批 reject，導致 Service Worker 安裝失敗、離線完全失效。
// 它們改由下面的 fetch handler 在實際用到時順手快取。
const RUNTIME_ASSETS = [
  'https://cdn.jsdelivr.net/npm/canvas-confetti@1.6.0/dist/confetti.browser.min.js',
  'https://www.gstatic.com/firebasejs/10.9.0/firebase-app-compat.js',
  'https://www.gstatic.com/firebasejs/10.9.0/firebase-database-compat.js'
];

self.addEventListener('install', (event) => {
  self.skipWaiting();
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) =>
      // 逐一 add，單一檔案失敗（例如檔名打錯）不會拖垮整個安裝
      //
      // cache: 'reload' 不能拿掉。cache.add(url) 預設會走瀏覽器的 HTTP 快取，
      // 而 GitHub Pages 對這些檔案送 max-age=600 —— 於是「清掉快取重裝」會
      // 從 HTTP 快取抓回同一批舊檔，原封不動存進新名字的快取裡。
      // 看起來像更新過了（快取名是新的、版本號卻還是舊的），實際上一個字都沒換。
      // 手機上「按了強制更新還是舊版」就是這樣來的。
      Promise.allSettled(
        LOCAL_ASSETS.map((url) => cache.add(new Request(url, { cache: 'reload' })))
      )
    )
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((names) => Promise.all(
        names.filter((n) => n !== CACHE_NAME).map((n) => caches.delete(n))
      ))
      .then(() => self.clients.claim())
  );
});

// Stale-while-revalidate：先回快取讓畫面秒開，背景抓新版蓋掉，下次開就是新的
self.addEventListener('fetch', (event) => {
  if (event.request.method !== 'GET') return;
  // 音檔是 <audio> 用 Range 分段抓的，回來的是 206 部分內容 —— cache.put() 存不了 206，
  // 會讓整個 respondWith 失敗、音檔播不出來。交給瀏覽器自己處理（它有自己的 HTTP 快取）。
  if (event.request.headers.has('range')) return;

  // 帶查詢字串的一律直接走網路，也不進快取。
  // 目前是選單那支 version.js?ts=… 在用它核對有沒有新版：那本來就是要問網路的，
  // 快取它只會多出一堆一次性的鍵。
  const hasQuery = new URL(event.request.url).search !== '';

  event.respondWith(
    caches.open(CACHE_NAME).then((cache) =>
      cache.match(event.request).then((cached) => {
        const network = fetch(event.request).then((response) => {
          // 只快取成功的回應；opaque / 錯誤回應存進去會污染快取
          if (response && response.ok && !hasQuery) cache.put(event.request, response.clone());
          return response;
        }).catch(() => cached);

        return (hasQuery ? null : cached) || network;
      })
    )
  );
});
