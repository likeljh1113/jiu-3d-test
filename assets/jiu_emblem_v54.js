/* 《JIU ONLINE》 3D v5.4 — 단색 골드/아이보리 선형 SVG 엠블럼 (인게임 유니코드 이모지 0)
   · 성향 150 · 관계망 100 · 메뉴/스토리/원정 아이콘 전부 이 SVG 로만 그린다.
   · window.JIUEmblem.svg(key, tone) → '<svg class="jemb" viewBox="0 0 24 24">…</svg>'
   · window.JIUEmblem.cleanText(root) → DOM 안의 유니코드 이모지를 같은 SVG 로 치환 (전수 제거) */
(function (global) {
  'use strict';
  var G = {
    sword: '<path d="M6.2 17.8 17.4 6.6M15.6 4.8h3.6v3.6M5.2 18.8l-1.4 1.4M7.6 15.2l1.6 1.6"/><path d="M4.6 15.4l4 4"/>',
    crown: '<path d="M4 17.4 5.6 8l4.4 3.4L12 6.4l2 5 4.4-3.4L20 17.4z"/><path d="M4.6 20.2h14.8"/>',
    flame: '<path d="M12 3.2c3 4.4 6 6.2 4.2 10.8-1 2.6-2.8 4-4.2 4s-3.2-1.4-4.2-4C6 9.4 9 7.6 12 3.2z"/><path d="M12 20.2v-3.4"/>',
    bag: '<path d="M5.2 9.2h13.6v10.4H5.2z"/><path d="M8.6 9.2V7a3.4 3.4 0 0 1 6.8 0v2.2"/><path d="M9.6 13h4.8"/>',
    map: '<path d="M3.4 7.2 9 4.6l6 2.6 5.6-2.6v12.2L15 19.4l-6-2.6-5.6 2.6z"/><path d="M9 4.6v12.2M15 7.2v12.2"/>',
    shield: '<path d="M12 3.2 19 6v6c0 4.8-4 7.8-7 8.8-3-1-7-4-7-8.8V6z"/><path d="M12 7.2v8.4"/>',
    book: '<path d="M5.4 4.4h6.2v15.2H5.4z"/><path d="M11.6 4.4h7v15.2h-7"/><path d="M8 8.6h1.6M14 8.6h2"/>',
    sparkle: '<path d="M12 3.4v6.4M12 14.2v6.4M3.4 12h6.4M14.2 12h6.4"/><path d="M7.2 7.2 9.4 9.4M14.6 14.6l2.2 2.2M16.8 7.2l-2.2 2.2M9.4 14.6 7.2 16.8"/>',
    star: '<path d="M12 3.6 14.6 9.4l6.2.6-4.7 4.2 1.4 6.2L12 17.2l-5.5 3.2 1.4-6.2L3.2 10l6.2-.6z"/>',
    heart: '<path d="M12 20c-6.6-4-8.4-7.2-8.4-10A4.4 4.4 0 0 1 12 7.4 4.4 4.4 0 0 1 20.4 10c0 2.8-1.8 6-8.4 10z"/>',
    skull: '<path d="M12 3.4c4 0 6.6 2.8 6.6 6.4 0 2.2-.8 3.4-2 4.4v2.4H7.4v-2.4c-1.2-1-2-2.2-2-4.4 0-3.6 2.6-6.4 6.6-6.4z"/><path d="M9.4 10.2h1.4M13.2 10.2h1.4M9 20.2h6M11 18.4v1.8M13 18.4v1.8"/>',
    helm: '<path d="M4.6 13.4c0-4.4 3.2-7.6 7.4-7.6s7.4 3.2 7.4 7.6v3.2H4.6z"/><path d="M8 13.4h8M12 5.8V4"/><path d="M9.6 20.2 12 16.6l2.4 3.6"/>',
    boots: '<path d="M7 6.4v7.2l-2.4 4h6.2l1.6-3.4V6.4z"/><path d="M14.4 10.2v4.6L16.6 18h5.2l-2.6-4V10.2z"/>',
    staff: '<path d="M12 4.4v15.4"/><circle cx="12" cy="6.4" r="2.6"/><path d="M8.6 10.2h6.8"/>',
    bow: '<path d="M6 3.6c6.4 2.4 9.6 6.6 9.6 12.8M6 3.6 4.4 5.2M15.6 16.4 17 15"/><path d="M4.6 19.4 18.6 5.4"/>',
    axe: '<path d="M7.4 20.2 16 6.6"/><path d="M12.2 3.4c3.4.4 6 2.2 7.4 5-2.6 1.6-5.4 1.6-8.4.4z"/>',
    spear: '<path d="M6 20 17.4 5"/><path d="M14.6 3.4 20.6 4l-.6 6z"/><path d="M7.6 16.4 10 18.4"/>',
    potion: '<path d="M10 3.4h4v3l3 5.2V20a.8.8 0 0 1-.8.8H7.8A.8.8 0 0 1 7 20v-8.4l3-5.2z"/><path d="M7.4 14.6h9.2"/>',
    coin: '<circle cx="12" cy="12" r="7.4"/><circle cx="12" cy="12" r="3.4"/><path d="M12 4.6v2M12 17.4v2"/>',
    hourglass: '<path d="M7 3.6h10M7 20.4h10"/><path d="M8.4 3.6c0 4.4 3.6 5.6 3.6 8.4s-3.6 4-3.6 8.4M15.6 3.6c0 4.4-3.6 5.6-3.6 8.4s3.6 4 3.6 8.4"/>',
    moon: '<path d="M15.6 3.6a8 8 0 1 0 4.8 12.4A8.6 8.6 0 0 1 15.6 3.6z"/><path d="M17.4 17.6h3.2M18.6 19.6h2"/>',
    sun: '<circle cx="12" cy="12" r="4.2"/><path d="M12 3.4v2.6M12 18v2.6M3.4 12h2.6M18 12h2.6M5.8 5.8 7.6 7.6M16.4 16.4l1.8 1.8M18.2 5.8l-1.8 1.8M7.6 16.4l-1.8 1.8"/>',
    compass: '<circle cx="12" cy="12" r="7.6"/><path d="M14.8 9.2 13 13l-3.8 1.8 1.8-3.8z"/>',
    chain: '<circle cx="8.6" cy="12" r="3.4"/><circle cx="15.4" cy="12" r="3.4"/><path d="M12 9.6v4.8"/>',
    feather: '<path d="M19.4 4.6c-6.4.4-11.4 4-13.6 10.4l-1 4.4 4.4-1c6.4-2.2 10-7.2 10.2-13.8z"/><path d="M6 18 16 8"/>',
    eye: '<path d="M3.4 12S7 6.4 12 6.4 20.6 12 20.6 12 17 17.6 12 17.6 3.4 12 3.4 12z"/><circle cx="12" cy="12" r="2.8"/>',
    mask: '<path d="M5 7.4c4.6-1.6 9.4-1.6 14 0 .6 4.6-1.6 9.6-7 12.2C6.6 17 4.4 12 5 7.4z"/><path d="M8.4 10.6h2M13.6 10.6h2M10 15h4"/>',
    flag: '<path d="M6 3.6v16.8"/><path d="M6 4.6h11l-2.6 4 2.6 4H6z"/>',
    gate: '<path d="M4.6 20.4V9.6L12 3.6l7.4 6v10.8"/><path d="M9 20.4v-8.2h6v8.2"/><path d="M4.6 20.4h14.8"/>',
    mountain: '<path d="M2.6 19.4 9 7.6l4 6.4 2.4-3.6 6 9z"/><path d="M9 7.6 12 12"/>',
    knot: '<path d="M7.6 6.4c4.4 0 4.4 11.2 8.8 11.2M16.4 6.4c-4.4 0-4.4 11.2-8.8 11.2"/>',
    quill: '<path d="M5.4 19.4 19 5.8"/><path d="M11 12.6c3-1 5.8-.2 7.6 1.6-2.8 2-6.4 2.4-9 .6z"/><path d="M5.4 19.4l3.2-.6"/>',
    scroll: '<path d="M6.6 4.6h10.8v14.8H6.6z"/><path d="M9 8.6h6M9 12h6M9 15.4h4"/><path d="M6.6 19.4c-1.4 0-2.4-.8-2.4-2s1-2 2.4-2"/>',
    gear: '<circle cx="12" cy="12" r="3.2"/><circle cx="12" cy="12" r="7.6"/><path d="M12 2.8v2.4M12 18.8v2.4M2.8 12h2.4M18.8 12h2.4M5.4 5.4l1.7 1.7M16.9 16.9l1.7 1.7M18.6 5.4l-1.7 1.7M7.1 16.9l-1.7 1.7"/>',
    sound: '<path d="M4.6 9.4h3.2L12 5.6v12.8L7.8 14.6H4.6z"/><path d="M15.4 9a4.2 4.2 0 0 1 0 6M17.8 6.4a7.6 7.6 0 0 1 0 11.2"/>',
    mute: '<path d="M4.6 9.4h3.2L12 5.6v12.8L7.8 14.6H4.6z"/><path d="M15.6 9.6l4.8 4.8M20.4 9.6l-4.8 4.8"/>',
    crownSmall: '<path d="M5 16.6 6.6 9l3.8 2.8L12 6.4l1.6 5.4L17.4 9 19 16.6z"/><path d="M5.4 19.4h13.2"/>',
    bolt: '<path d="M13.4 3.4 7 13h4.2l-1 7.6L17.6 11h-4.4z"/>',
    scales: '<path d="M12 4.4v15.2M7.4 19.6h9.2"/><path d="M4.6 8.2h14.8"/><path d="M4.6 8.2 2.6 13a3.2 3.2 0 0 0 6.4 0z"/><path d="M19.4 8.2 17.4 13a3.2 3.2 0 0 0 6.4 0z"/>',
    tent: '<path d="M12 3.6 21 19.4H3z"/><path d="M12 3.6v15.8M7.4 19.4 12 11l4.6 8.4"/>',
    campfire: '<path d="M6.4 20.4 17.6 8.6M17.6 20.4 6.4 8.6"/><path d="M12 3.4c2.2 3.4 4.2 4.8 3 8-1.2 2.6-3 2.6-3 2.6s-1.8 0-3-2.6c-1.2-3.2.8-4.6 3-8z"/>',
    grail: '<path d="M7.4 4.6h9.2v4.2c0 3-2 5-4.6 5s-4.6-2-4.6-5z"/><path d="M12 13.8v4.6M8.4 20.2h7.2"/>',
    wing: '<path d="M12 19.4C7 15.4 4.4 11 5.4 5.4c3.4 1 6 3.2 6.6 6.2.6-3 3.2-5.2 6.6-6.2 1 5.6-1.6 10-6.6 14z"/>',
    anchor: '<circle cx="12" cy="5.4" r="2.2"/><path d="M12 7.6v12M7 12h10"/><path d="M5 14c0 4 3 6.4 7 6.4s7-2.4 7-6.4"/>',
    quiver: '<path d="M8.4 20.4 15.6 5.4"/><path d="M13 4.4l4.4 1.6-1.6 4.4z"/><path d="M7.4 15.6l3.2 2.6M6.4 18.4l3.2 1.6"/>'
  };
  var ORDER = ['sword', 'sound', 'gear', 'shield', 'crown', 'flame', 'helm', 'star', 'sparkle', 'heart', 'skull', 'book',
    'scroll', 'quill', 'chain', 'eye', 'mask', 'feather', 'flag', 'gate', 'mountain', 'knot',
    'potion', 'coin', 'hourglass', 'moon', 'sun', 'compass', 'boots', 'staff', 'bow', 'axe',
    'spear', 'tent', 'campfire', 'grail', 'wing', 'anchor', 'quiver', 'scales', 'gear', 'bolt', 'map', 'bag'];
  var EXPLICIT = {
    sword: 'sword', blade: 'sword', nemesis_sword: 'sword', oath_flame: 'flame', flame: 'flame',
    crown: 'crown', king: 'crown', guardian: 'shield', shield: 'shield', friend_bond: 'heart',
    lover_ribbon: 'heart', lifesaver_heart: 'heart', bond_ring: 'chain', ring: 'chain',
    moon_zzz: 'moon', worry_knot: 'knot', skull: 'skull', grave: 'grail', camp: 'tent',
    fire: 'campfire', horn: 'spear', axe: 'axe', helm: 'helm', map: 'map', compass: 'compass',
    book: 'book', tome: 'book', scroll: 'scroll', quill: 'quill', eye: 'eye', mask: 'mask',
    wing: 'wing', anchor: 'anchor', quiver: 'quiver', scales: 'scales', gear: 'gear', bolt: 'bolt'
  };
  function hashStr(s) {
    var h = 2166136261;
    s = String(s || 'x');
    for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = (h * 16777619) >>> 0; }
    return h >>> 0;
  }
  function pick(key) {
    var k = String(key || '');
    if (EXPLICIT[k]) return EXPLICIT[k];
    var low = k.toLowerCase();
    for (var name in EXPLICIT) { if (low.indexOf(name) >= 0) return EXPLICIT[name]; }
    return ORDER[hashStr(k) % ORDER.length];
  }
  var TONE = { gold: '#e8c18a', ivory: '#f3ecd8', teal: '#8ff5d6', violet: '#c9a8ff', danger: '#ff8a7a', muted: '#9fb0a6' };
  function svg(key, tone) {
    var g = pick(key), col = TONE[tone] || tone || TONE.gold;
    return '<svg class="jemb" viewBox="0 0 24 24" aria-hidden="true" focusable="false" ' +
      'style="width:1em;height:1em;vertical-align:-.14em;fill:none;stroke:' + col + ';stroke-width:1.5;' +
      'stroke-linecap:round;stroke-linejoin:round">' + (G[g] || G.star) + '</svg>';
  }
  /* 레거시 유니코드 이모지 → 같은 계열 SVG (전수 제거용) */
  var EMOJI = {
    '⚔': 'sword', '⚔️': 'sword', '🗡': 'sword', '🗡️': 'sword', '🔪': 'sword',
    '🛡': 'shield', '🛡️': 'shield', '👑': 'crown', '🏆': 'crown', '🏅': 'crown',
    '🔥': 'flame', '💥': 'sparkle', '✨': 'sparkle', '🌟': 'star', '⭐': 'star', '★': 'star', '✦': 'sparkle', '✧': 'sparkle',
    '💞': 'heart', '💘': 'heart', '❤': 'heart', '💗': 'heart', '🩸': 'potion', '💀': 'skull', '☠': 'skull',
    '📖': 'book', '📚': 'book', '📜': 'scroll', '📏': 'scroll', '🧾': 'scroll', '✏️': 'quill', '📒': 'book', '📋': 'scroll',
    '🔗': 'chain', '🧲': 'chain', '👁': 'eye', '👀': 'eye', '🎭': 'mask', '🫣': 'mask', '🙃': 'mask',
    '🌪': 'feather', '🌪️': 'feather', '🍃': 'feather', '🍂': 'feather', '🕊': 'wing', '🕊️': 'wing', '🦅': 'wing',
    '🚩': 'flag', '🏰': 'gate', '🏛': 'gate', '⛪': 'gate', '🏠': 'gate', '🛏': 'gate', '🛁': 'grail',
    '⛰': 'mountain', '⛰️': 'mountain', '🪨': 'mountain', '🧵': 'knot', '🪢': 'knot', '🧶': 'knot',
    '🧪': 'potion', '🍶': 'potion', '🍺': 'potion', '🍯': 'potion', '💰': 'coin', '🪙': 'coin', '💸': 'coin', '💵': 'coin',
    '⏱': 'hourglass', '⏱️': 'hourglass', '⌛': 'hourglass', '🌙': 'moon', '🌑': 'moon', '🌌': 'moon',
    '☀': 'sun', '☀️': 'sun', '🌅': 'sun', '🧭': 'compass', '🗺': 'map', '🗺️': 'map', '📍': 'map',
    '👣': 'boots', '🥾': 'boots', '🪄': 'staff', '🔮': 'staff', '🏹': 'bow', '🪓': 'axe', '🔨': 'axe', '⚒': 'axe', '⚒️': 'axe',
    '🔰': 'shield', '♟': 'star', '♟️': 'star', '🎲': 'star', '🃏': 'star', '🎯': 'compass', '⚖': 'scales', '⚖️': 'scales',
    '⚙': 'gear', '⚙️': 'gear', '⚡': 'bolt', '🌩': 'bolt', '🌩️': 'bolt', '💢': 'bolt', '💨': 'bolt',
    '🎒': 'bag', '👜': 'bag', '🧰': 'bag', '🎁': 'bag', '🎽': 'bag', '🏷': 'flag', '🌱': 'feather',
    '😴': 'moon', '😤': 'flame', '😎': 'mask', '😈': 'mask', '👹': 'mask', '🦸': 'shield', '🦁': 'flame',
    '🦊': 'mask', '🐺': 'flame', '🐰': 'feather', '🦉': 'moon', '🦴': 'skull', '💪': 'shield', '🙏': 'grail',
    '🤝': 'chain', '🫂': 'heart', '✊': 'shield', '🤜': 'shield', '🤺': 'sword', '👤': 'mask', '👥': 'mask',
    '🔍': 'eye', '🧠': 'mask', '🧊': 'shield', '🧸': 'heart', '🌹': 'heart', '💬': 'scroll', '💭': 'scroll',
    '🤐': 'mask', '🫠': 'mask', '🫥': 'mask', '🫧': 'sparkle', '🍖': 'potion', '🥁': 'campfire',
    '🚨': 'flag', '🩹': 'potion', '✅': 'star', '⬆️': 'bolt', '⬆': 'bolt', '⛗': 'gate', '♾': 'chain', '♾️': 'chain',
    '🔊': 'sound', '🔇': 'mute', '🎵': 'sound', '🎶': 'sound', '🌍': 'map', '🛒': 'bag', '🛰': 'compass', '🗡️': 'sword'
  };
  var EMOJI_RE = /[\u{1F000}-\u{1FAFF}\u{2600}-\u{27BF}\u{2B00}-\u{2BFF}\u{2300}-\u{23FF}\u{FE0F}\u{20E3}]/gu;
  function svgForEmoji(ch, tone) {
    var g = EMOJI[ch] || EMOJI[ch.replace(/\uFE0F/g, '')] || 'star';
    var col = TONE[tone] || TONE.gold;
    return '<svg class="jemb" viewBox="0 0 24 24" aria-hidden="true" focusable="false" style="width:1.05em;height:1.05em;' +
      'vertical-align:-.16em;fill:none;stroke:' + col + ';stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round">' + (G[g] || G.star) + '</svg>';
  }
  /* DOM 안의 이모지 문자를 SVG span 으로 치환 — 텍스트 노드 단위 (이미 처리한 노드는 표시해 건너뜀) */
  var DONE = (typeof WeakSet !== 'undefined') ? new WeakSet() : null;
  function cleanText(root) {
    if (!root) return 0;
    var n = 0;
    var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
    var nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    for (var i = 0; i < nodes.length; i++) {
      var node = nodes[i];
      if (DONE && DONE.has(node)) continue;
      var txt = node.nodeValue || '';
      if (!EMOJI_RE.test(txt)) { EMOJI_RE.lastIndex = 0; if (DONE) DONE.add(node); continue; }
      EMOJI_RE.lastIndex = 0;
      var parent = node.parentNode;
      if (!parent) continue;
      var frag = document.createDocumentFragment();
      var last = 0, m;
      while ((m = EMOJI_RE.exec(txt)) !== null) {
        if (m.index > last) frag.appendChild(document.createTextNode(txt.slice(last, m.index)));
        var sp = document.createElement('span');
        sp.className = 'jemb-wrap';
        sp.innerHTML = svgForEmoji(m[0]);
        frag.appendChild(sp);
        n++;
        last = m.index + m[0].length;
      }
      if (last < txt.length) frag.appendChild(document.createTextNode(txt.slice(last)));
      parent.replaceChild(frag, node);
    }
    return n;
  }
  function sweepTimer() {
    let busy = false;
    setInterval(function () {
      if (busy || (typeof document !== 'undefined' && document.hidden)) return;
      busy = true;
      try { cleanText(document.body); } catch (e) {} finally { busy = false; }
    }, 2600);
  }
  global.JIUEmblem = { svg: svg, svgForEmoji: svgForEmoji, cleanText: cleanText, sweepTimer: sweepTimer, tone: TONE };
})(window);
