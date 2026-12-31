/* ============================================================================
   《JIU ONLINE》 3D · v5.6.15 — 「영웅 서사」 도감 UI + 말투/컷인 대사 직결 (0 크레딧 · 의존성 0)
   jiu3d_hero_stories_ui.js · window.JIU3D_HERO_STORY_UI · ?v=5615
   ────────────────────────────────────────────────────────────────────────────
   · 데이터: window.JIU3D_HERO_STORIES_15 (assets/jiu3d_hero_stories_15.js?v=5615)
   · 적용 대상: 고유 영웅 15인(히든 3 · 전설 5 · 영웅 7) ONLY
     - 일반·매직·희귀 보급 유닛(무작위 생성)에는 고정 서사·[서사 보기]·전용 말풍선을 절대 넣지 않는다.
   · 공식 색: 히든 #ffd25a · 전설 #c07cff · 영웅 #ff4d57
   · 미보유 영웅: 미리보기 정책 — 2D 전신 누끼 + 이명 + 한 줄 요약 공개, '미리보기' 표시
   · 제4의 벽 보호: 금지 메타 용어 0건 · 성좌 호칭 사용 · 유니코드 이모지 0
   ============================================================================ */
(function (global) {
  'use strict';

  var VERSION = '5.6.15';
  var ASSET_VER = '5631';
  var GRADE_ORDER = ['hidden', 'legend', 'epic'];
  var GRADE_KR = { hidden: '히든', legend: '전설', epic: '영웅' };
  var GRADE_COLOR = { hidden: '#ffd25a', legend: '#c07cff', epic: '#ff4d57' };
  var REL_COLOR = { common: '#cfd6e2', uncommon: '#5fe08a', rare: '#4aa2ff', epic: '#ff4d57', legend: '#c07cff', hidden: '#ffd25a' };
  var REL_KR = { common: '일반', uncommon: '매직', rare: '희귀', epic: '영웅', legend: '전설', hidden: '히든' };

  var MAP = {};
  var LIST = [];
  var READY = false;

  function esc(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }

  function ensure() {
    if (READY) return true;
    var D = global.JIU3D_HERO_STORIES_15;
    if (!D || !D.heroes || !D.heroes.length) return false;
    MAP = {}; LIST = [];
    D.heroes.forEach(function (h) {
      if (!h || !h.id) return;
      if (h.grade_key !== 'hidden' && h.grade_key !== 'legend' && h.grade_key !== 'epic') return;
      MAP[h.id] = h; LIST.push(h);
    });
    LIST.sort(function (a, b) { return (a.no || 0) - (b.no || 0); });
    READY = LIST.length >= 15;   // v5.6.26: 셀레네(16번째 영웅) 추가 — 15인 이상이면 준비 완료
    return READY;
  }

  function all() { ensure(); return LIST.slice(); }
  function get(id) { ensure(); return MAP[id] || null; }
  function hasKey(key) { ensure(); return !!MAP[key]; }
  function gradeKr(h) { return (h && (h.grade || GRADE_KR[h.grade_key])) || ''; }
  function colorOf(h) { return (h && h.grade_color) || GRADE_COLOR[h && h.grade_key] || '#cfd6e2'; }
  function jobOf(h) { return h ? (h.job_story || h.job || '') : ''; }
  function cutoutUrl(id) { return 'assets/fullbody_2d/fb_' + encodeURIComponent(id) + '_cutout.webp?v=' + ASSET_VER; }

  function counts() {
    var c = { total: 0, hidden: 0, legend: 0, epic: 0 };
    all().forEach(function (h) { c.total++; if (c[h.grade_key] != null) c[h.grade_key]++; });
    return c;
  }
  function gradeColors() { return { hidden: '#ffd25a', legend: '#c07cff', epic: '#ff4d57' }; }

  /* ── ① 스토리 도감 [영웅 서사] 목록 ────────────────────────────────── */
  function cardHtml(h, ownedSet) {
    var col = colorOf(h), owned = ownedSet ? !!ownedSet[h.id] : false;
    var name = h.name || '';
    var title = h.title || '';
    var log = h.logline || '';
    return '<button type="button" class="hs-card' + (owned ? ' is-owned' : ' is-preview') + '" data-act="hs-open" data-hero="' + esc(h.id) + '" data-grade="' + esc(h.grade_key) + '" data-owned="' + (owned ? '1' : '0') + '" style="--hsc:' + col + '"' +
      ' aria-label="' + esc(name + ' · ' + title + ' · 영웅 서사 상세') + '">' +
      '<span class="hs-card-art"><img src="' + cutoutUrl(h.id) + '" alt="" draggable="false" loading="lazy"></span>' +
      '<span class="hs-card-shade"></span>' +
      '<span class="hs-card-top"><span class="hs-grade">' + esc(gradeKr(h)) + '</span>' +
      '<span class="hs-own' + (owned ? ' is-owned' : '') + '">' + (owned ? '보유' : '미리보기') + '</span></span>' +
      '<span class="hs-card-info">' +
      '<span class="hs-card-name">' + esc(name) + '</span>' +
      '<span class="hs-card-title">«' + esc(title) + '»</span>' +
      '<span class="hs-card-log">' + esc(log) + '</span>' +
      '</span></button>';
  }

  function listHtml(opts) {
    ensure();
    opts = opts || {};
    var ownedSet = {}; (opts.owned || []).forEach(function (k) { ownedSet[k] = true; });
    var filter = (opts.filter === 'hidden' || opts.filter === 'legend' || opts.filter === 'epic') ? opts.filter : 'all';
    var c = counts();
    var list = LIST.filter(function (h) { return filter === 'all' || h.grade_key === filter; });
    var chip = function (key, label, n, col) {
      return '<button type="button" class="hs-chip' + (filter === key ? ' on' : '') + '" data-act="hs-filter" data-grade="' + key + '"' +
        (col ? ' style="--hsc:' + col + '"' : '') + ' aria-pressed="' + (filter === key) + '">' + label + '<b>' + n + '</b></button>';
    };
    var h = '<div class="hs-heroes" data-hs-root="list">' +
      '<div class="hs-hhead">' +
      '<div class="hs-ht"><span class="hs-hkick">고유 영웅 ' + c.total + '인 · 이야기 도감</span><span class="hs-htitle">영웅 서사</span></div>' +
      '<div class="hs-chips" role="tablist" aria-label="영웅 서사 분류">' +
      chip('all', '전체', c.total, '') +
      chip('hidden', '히든', c.hidden, GRADE_COLOR.hidden) +
      chip('legend', '전설', c.legend, GRADE_COLOR.legend) +
      chip('epic', '영웅', c.epic, GRADE_COLOR.epic) +
      '</div></div>' +
      '<div class="hs-grid" data-hs-filter="' + filter + '">' + list.map(function (x) { return cardHtml(x, ownedSet); }).join('') + '</div>' +
      '<div class="hs-note">보유한 영웅은 [동료] 상세에서 [서사 보기]로 바로 이어집니다 · 아직 만나지 못한 영웅은 미리보기로 공개됩니다.</div>' +
      '</div>';
    return h;
  }

  /* ── ① 스토리 도감 [영웅 서사] 상세 카드 ──────────────────────────── */
  function relHtml(r) {
    var col = REL_COLOR[r.grade] || '#cfd6e2';
    var gr = REL_KR[r.grade] || '';
    var who = esc(r.with_name || '');
    if (r.with_type === 'npc' && r.npc_title) who += ' · ' + esc(r.npc_title);
    var whoHtml = (r.with_type === 'hero' && r.with_id && MAP[r.with_id])
      ? '<button type="button" class="hs-rel-jump" data-act="hs-open" data-hero="' + esc(r.with_id) + '" title="' + esc(r.with_name || '') + ' 서사 열기">' + who + '</button>'
      : '<em>' + who + '</em>';
    return '<div class="hs-rel" data-rel-with="' + esc(r.with_type || '') + '" data-rel-id="' + esc(r.with_id || '') + '" style="--rc:' + col + '">' +
      '<div class="hs-rel-h"><b>' + esc(r.relation || '') + '</b><i>' + esc(gr) + '</i>' + whoHtml + '</div>' +
      '<p>' + esc(r.note || '') + '</p></div>';
  }

  function detailHtml(id, opts) {
    ensure();
    var h = MAP[id]; if (!h) return '';
    opts = opts || {};
    var owned = false; (opts.owned || []).forEach(function (k) { if (k === id) owned = true; });
    var col = colorOf(h);
    var sp = h.speech || {};
    var c = h.cutin || {};
    var rels = (h.relations || []).slice();
    var hHtml = '<div class="hs-detail" data-hs-root="detail" data-hero="' + esc(h.id) + '" data-owned="' + (owned ? '1' : '0') + '" style="--hsc:' + col + '">' +
      '<div class="hs-dhead">' +
        '<div class="hs-dart"><img src="' + cutoutUrl(h.id) + '" alt="" draggable="false"></div>' +
        '<div class="hs-dinfo">' +
          '<div class="hs-dtop">' +
            '<button type="button" class="btn hs-back" data-act="hs-back">← 영웅 목록</button>' +
            '<span class="hs-grade">' + esc(gradeKr(h)) + '</span>' +
            '<span class="hs-own' + (owned ? ' is-owned' : '') + '">' + (owned ? '보유' : '미리보기') + '</span>' +
          '</div>' +
          '<div class="hs-dname">' + esc(h.name) + '</div>' +
          '<div class="hs-dtitle">«' + esc(h.title) + '»</div>' +
          '<div class="hs-dsub">' + esc(h.sex || '') + ' · ' + esc(jobOf(h)) + ' · 출신 ' + esc(h.origin || '') + ' · 거점 ' + esc(h.base || '') + ' · 말투 결 ' + esc(h.voice_trait || '') + '</div>' +
          '<div class="hs-dlog">' + esc(h.logline || '') + '</div>' +
          '<div class="hs-dnote">' + (owned
            ? '함께하는 영웅 — [동료] 상세의 [서사 보기]로 이 카드를 바로 엽니다.'
            : '아직 성좌 곁에 서지 않은 영웅 — 서사 미리보기. 함께하게 되면 [동료] 상세와 이어집니다.') + '</div>' +
        '</div>' +
      '</div>' +
      '<div class="hs-dgrid">' +
        '<div class="hs-col">' +
          '<section class="hs-sec" data-hs-sec="past"><h4>과거사</h4><p>' + esc(h.past || '') + '</p></section>' +
          '<section class="hs-sec" data-hs-sec="motive"><h4>현재 동기 &amp; 욕망</h4><p>' + esc(h.motive || '') + '</p></section>' +
          '<section class="hs-sec" data-hs-sec="persona"><h4>성격 · 트라우마 · 버릇</h4>' +
            '<div class="hs-kv"><span>성격</span><p>' + esc(h.personality || '') + '</p></div>' +
            '<div class="hs-kv"><span>트라우마</span><p>' + esc(h.trauma || '') + '</p></div>' +
            '<div class="hs-kv"><span>집착</span><p>' + esc(h.obsession || '') + '</p></div>' +
            '<div class="hs-kv"><span>버릇</span><p>' + esc((h.habits || []).join(' · ')) + '</p></div>' +
            '<div class="hs-kv"><span>강점</span><p>' + esc((h.strengths || []).join(' · ')) + '</p></div>' +
            '<div class="hs-kv"><span>약점</span><p>' + esc((h.weaknesses || []).join(' · ')) + '</p></div>' +
          '</section>' +
        '</div>' +
        '<div class="hs-col">' +
          '<section class="hs-sec" data-hs-sec="speech"><h4>말투 3줄</h4>' +
            '<div class="hs-speech"><span>평상시</span><q data-hs-speech="casual">' + esc(sp.casual || '') + '</q></div>' +
            '<div class="hs-speech"><span>전투 직전</span><q data-hs-speech="pre_battle">' + esc(sp.pre_battle || '') + '</q></div>' +
            '<div class="hs-speech star"><span>성좌에게 속마음</span><q data-hs-speech="inner_to_master">' + esc(sp.inner_to_master || '') + '</q></div>' +
          '</section>' +
          '<section class="hs-sec" data-hs-sec="relations"><h4>인연 ' + rels.length + '건</h4>' + rels.map(relHtml).join('') + '</section>' +
          '<section class="hs-sec hs-cutin-sec" data-hs-sec="cutin"><h4>4초 컷인 대사</h4>' +
            '<div class="hs-cutin-quote" data-hs-cutin-line>' + esc(c.line || '') + '</div>' +
            '<div class="hs-cmeta"><b>포즈</b> ' + esc(c.pose || '') + '</div>' +
            '<div class="hs-cmeta"><b>표정</b> ' + esc(c.expression || '') + ' · <b>빛</b> ' + esc(c.light || '') + '</div>' +
            '<div class="hs-cmeta"><b>바람</b> ' + esc(c.wind || '') + ' · <b>파티클</b> ' + esc(c.particles || '') + '</div>' +
            '<div class="hs-cmeta"><b>4초</b> ' + esc(c.loop_4s || '') + '</div>' +
          '</section>' +
        '</div>' +
      '</div>' +
    '</div>';
    return hHtml;
  }

  function sheetHtml(opts) {
    ensure();
    opts = opts || {};
    if (opts.openId && MAP[opts.openId]) return detailHtml(opts.openId, opts);
    return listHtml(opts);
  }

  /* ── ② [동료] 상세 직결 — 보유한 고유 영웅 15인만 (key 일치 · 보급 유닛 0) ── */
  function rosterStoryHtml(comp) {
    ensure();
    if (!comp) return '';
    var h = MAP[comp.key]; if (!h) return '';
    return '<div class="rd-story" id="rosterHeroStory" data-hero="' + esc(h.id) + '" style="--hsc:' + colorOf(h) + '">' +
      '<div class="rd-story-l">' +
        '<b class="rd-story-title">«' + esc(h.title) + '»</b>' +
        '<span class="rd-story-log">' + esc(h.logline || '') + '</span>' +
      '</div>' +
      '<button class="btn hs-story-btn" type="button" data-act="hero-story" data-hero="' + esc(h.id) + '" data-cid="' + esc(comp.id || '') + '">서사 보기</button>' +
      '</div>';
  }

  /* ── ③ 말풍선 말투 합류 — 고유 영웅 15인만 (전투 직전 = pre_battle · 평상시 = casual) ── */
  function bubbleLine(comp, key) {
    ensure();
    if (!comp) return null;
    var h = MAP[comp.key]; if (!h || !h.speech) return null;
    if (key === 'start') return h.speech.pre_battle || null;
    if (key === 'casual' || key === 'idle') return h.speech.casual || null;
    return null;
  }

  /* ── ③ 소환 컷인/결과 자막 — 고유 영웅 15인만 (보급 유닛 null) ── */
  function cutinLine(comp) {
    ensure();
    if (!comp) return null;
    var h = MAP[comp.key]; if (!h || !h.cutin || !h.cutin.line) return null;
    return h.cutin.line;
  }

  global.JIU3D_HERO_STORY_UI = {
    VERSION: VERSION,
    ASSET_VER: ASSET_VER,
    GRADE_ORDER: GRADE_ORDER,
    GRADE_COLOR: GRADE_COLOR,
    REL_COLOR: REL_COLOR,
    ready: function () { return ensure(); },
    all: all,
    get: get,
    hasKey: hasKey,
    counts: counts,
    gradeColors: gradeColors,
    gradeKr: gradeKr,
    colorOf: colorOf,
    jobOf: jobOf,
    cutoutUrl: cutoutUrl,
    sheetHtml: sheetHtml,
    listHtml: listHtml,
    detailHtml: detailHtml,
    rosterStoryHtml: rosterStoryHtml,
    bubbleLine: bubbleLine,
    cutinLine: cutinLine
  };
})(typeof globalThis !== 'undefined' ? globalThis : (typeof window !== 'undefined' ? window : this));
