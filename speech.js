// speech.js — 全站的英文朗讀：先放預先產生的音檔，沒有才用裝置內建的語音
//
// 為什麼要這支：全站二十幾頁都在用 speechSynthesis，各頁各自挑聲音（大多沒挑），
// iPad 上就會落到最陽春的 Samantha（精簡版），聽起來像機器人；課文頁還預設挑男聲。
// 這支不去改那二十幾頁，而是包住 SpeechSynthesis.prototype.speak：
//
//   1. 有預先產生的音檔（audio/clips.json 查得到這句話）→ 直接播 mp3。
//      音檔是 tools/tts/build_audio.py 用 Google Cloud TTS 產生的，每台裝置聽到的都一樣。
//   2. 查不到 → 照樣用 speechSynthesis，但把聲音換成這台裝置上最好的美式女聲。
//
// 只動英文：utterance.lang 是 en 開頭、或沒設 lang 而且句子裡沒有中文字。中文照舊。
//
// 頁面的 onstart / onend 照樣會被觸發（播音檔時是我們自己 dispatch 'start' / 'end'），
// speechSynthesis.cancel() 也會一起停掉音檔，所以頁面那邊什麼都不用改。
//
// ⚠️ iPad 的 Safari 規定發聲一定要在「點下去的那一刻」同步呼叫。這裡的 speak 是同步的：
//    音檔對照表在頁面載入時就先抓好，點擊時只是查表、new Audio().play()。
//    對照表還沒抓到的那一瞬間點下去，就先用內建語音唸，不等它。
(function () {
  'use strict';
  if (typeof window === 'undefined' || window.daisySpeech) return;
  var synth = window.speechSynthesis;
  var proto = window.SpeechSynthesis && window.SpeechSynthesis.prototype;
  if (!synth || !proto || !proto.speak) { window.daisySpeech = { available: false }; return; }

  var origSpeak = proto.speak, origCancel = proto.cancel;
  var PREF_KEY = 'daisy_en_voice';

  // ── 1. 挑聲音 ─────────────────────────────────────────────────────────────
  // 分數越高越好。名字比對用小寫、只看開頭那個名字（"Ava (Premium)"、"Microsoft Ava Online (Natural) - …"）。
  var FEMALE = ['ava', 'zoe', 'allison', 'samantha', 'susan', 'nicky', 'joelle', 'noelle',
                'jenny', 'aria', 'emma', 'michelle', 'ana', 'sara', 'nancy', 'jane', 'amber', 'ashley',
                'cora', 'elizabeth', 'monica', 'zira', 'karen', 'moira', 'tessa', 'serena', 'kate', 'fiona'];
  var MALE = ['david', 'mark', 'alex', 'fred', 'daniel', 'aaron', 'guy', 'christopher', 'eric',
              'andrew', 'brian', 'roger', 'steffan', 'tom', 'evan', 'nathan', 'davis', 'jason',
              'tony', 'ryan', 'gordon', 'arthur', 'oliver', 'reed', 'rocko', 'eddy', 'grandpa'];
  // macOS / iOS 的搞笑聲音，唸課文會嚇到人
  var NOVELTY = ['albert', 'bad news', 'bahh', 'bells', 'boing', 'bubbles', 'cellos', 'good news',
                 'jester', 'organ', 'superstar', 'trinoids', 'whisper', 'wobble', 'zarvox', 'junior',
                 'ralph', 'kathy', 'princess', 'deranged', 'hysterical', 'pipe organ', 'grandma', 'flo', 'sandy', 'shelley'];

  function nameKey(v) {
    return String(v.name || '').toLowerCase().replace(/^microsoft\s+|^google\s+/, '');
  }
  function has(list, key) {
    for (var i = 0; i < list.length; i++) {
      var w = list[i];
      if (key === w || key.indexOf(w + ' ') === 0 || key.indexOf(w + '(') === 0) return true;
    }
    return false;
  }
  function score(v) {
    var lang = String(v.lang || '').replace('_', '-').toLowerCase();
    if (lang.indexOf('en') !== 0) return -1;
    var n = String(v.name || '').toLowerCase(), key = nameKey(v);
    if (has(NOVELTY, key)) return -1;
    var s = 0;
    if (lang === 'en-us') s += 40; else if (lang === 'en-gb' || lang === 'en-au' || lang === 'en-ca') s += 5;
    if (/premium/.test(n)) s += 120;
    else if (/natural|neural/.test(n)) s += 110;          // Edge 的線上自然語音
    else if (/enhanced/.test(n)) s += 80;
    else if (/^google us english/.test(n)) s += 70;      // Chrome 桌機的女聲
    if (has(FEMALE, key)) s += 60;
    if (has(MALE, key)) s -= 200;
    if (/^ava\b/.test(key)) s += 15;                     // 同等級裡 Ava 最像年輕老師
    if (/^(jenny|ava|aria|emma)\b/.test(key) && /natural/.test(n)) s += 10;
    if (v.localService === false && !/natural|google/.test(n)) s -= 5;
    return s;
  }

  var voices = [], best = null;
  function refresh() {
    try { voices = synth.getVoices() || []; } catch (e) { voices = []; }
    best = null;
    var pref = null;
    try { pref = localStorage.getItem(PREF_KEY); } catch (e) { }
    if (pref) best = voices.filter(function (v) { return v.name === pref; })[0] || null;
    if (!best) {
      var top = -1;
      voices.forEach(function (v) { var s = score(v); if (s > top) { top = s; best = v; } });
      if (top < 0) best = null;
    }
  }
  refresh();
  if (synth.addEventListener) synth.addEventListener('voiceschanged', refresh);
  else synth.onvoiceschanged = refresh;

  // ── 2. 預先產生的音檔 ─────────────────────────────────────────────────────
  // 對照表的 key 和 build_audio.py 用同一套正規化：小寫、統一引號、省略號、空白。
  function norm(t) {
    return String(t || '').toLowerCase()
      .replace(/[“”]/g, '"').replace(/[‘’]/g, "'")
      .replace(/…|(\.\s*){3}/g, '...').replace(/—/g, ' - ')
      .replace(/\s+/g, ' ').trim();
  }
  var base = (function () {
    var s = document.currentScript && document.currentScript.src;
    return s ? s.replace(/[^\/]*$/, '') : './';
  })();
  var clips = null;
  try {
    fetch(base + 'audio/clips.json', { cache: 'no-cache' })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (j) { if (j && j.clips) clips = j.clips; })
      .catch(function () { });
  } catch (e) { }

  var current = null;      // 正在播的 { audio, utter }
  function stopClip() {
    if (!current) return;
    var c = current; current = null;
    try { c.audio.pause(); } catch (e) { }
  }
  function fire(u, type) { try { u.dispatchEvent(new Event(type)); } catch (e) { } }

  function isEnglish(u) {
    var lang = String(u.lang || '').toLowerCase();
    if (lang) return lang.indexOf('en') === 0;
    return !/[㐀-鿿㄀-ㄯ]/.test(u.text || '');
  }

  proto.speak = function (u) {
    if (!u || !isEnglish(u)) return origSpeak.call(this, u);
    var file = clips && clips[norm(u.text)];
    if (file && window.Audio) {
      try { origCancel.call(synth); } catch (e) { }
      stopClip();
      var a = new Audio(base + 'audio/clips/' + file);
      // 頁面設 rate 0.7 以下是「慢速再聽一次」，音檔也放慢一點
      if (u.rate && u.rate < 0.75) { a.playbackRate = 0.8; a.preservesPitch = true; }
      var me = { audio: a, utter: u };
      current = me;
      a.onplay = function () { fire(u, 'start'); };
      a.onended = function () { if (current === me) current = null; fire(u, 'end'); };
      a.onerror = function () {                    // 檔案壞了或離線抓不到 → 改用內建語音
        if (current !== me) return;
        current = null; useVoice(u); origSpeak.call(synth, u);
      };
      var p = a.play();
      if (p && p.catch) p.catch(function () { a.onerror(); });
      return;
    }
    useVoice(u);
    return origSpeak.call(this, u);
  };
  proto.cancel = function () { stopClip(); return origCancel.call(this); };
  try {
    var d = Object.getOwnPropertyDescriptor(proto, 'speaking');
    if (d && d.get) Object.defineProperty(synth, 'speaking', {
      configurable: true, get: function () { return !!current || d.get.call(synth); } });
  } catch (e) { }

  function useVoice(u) {
    if (!best) refresh();
    if (best) { u.voice = best; u.lang = best.lang; }
    else if (!u.lang) u.lang = 'en-US';
  }

  // ── 3. 給選單用的小介面 ───────────────────────────────────────────────────
  window.daisySpeech = {
    available: true,
    norm: norm,
    hasClip: function (t) { return !!(clips && clips[norm(t)]); },
    clipCount: function () { return clips ? Object.keys(clips).length : 0; },
    current: function () { if (!best) refresh(); return best ? best.name : ''; },
    /** 這台裝置可以選的英文聲音，好的在前面 */
    choices: function () {
      refresh();
      return voices.filter(function (v) { return score(v) >= 0; })
        .sort(function (a, b) { return score(b) - score(a); })
        .map(function (v) { return v.name; });
    },
    /** 指定聲音；傳空字串回到自動挑 */
    setVoice: function (name) {
      try { name ? localStorage.setItem(PREF_KEY, name) : localStorage.removeItem(PREF_KEY); } catch (e) { }
      refresh();
    },
    /** 內建語音夠不夠好（高品質、增強版、自然語音、Google US English）*/
    isGood: function () { if (!best) refresh(); return !!best && score(best) >= 110; },
  };
})();
