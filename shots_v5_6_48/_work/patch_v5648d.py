#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.48d — #88680: ① 가방 오픈 시 학습 대상 기본값 = 현재 리더 강제 고정
   ② 스킬북 카드 학습 대상 [세아 ▾] 전환 셀렉트(파티원 즉시 전환 → [배우기]/[직업 전용] 실시간 갱신)
   ③ 정령 소환 설명 깨진 기호(🔥⚡❄✨🌑) → 한글 정리 ④ 여정 휠 두루마리 아이콘 중복 → 카테고리별 아이콘."""
import io, os

ROOT = '/workspace/work/jiu-3d-ghp-v5636'
P = ROOT + '/index.html'
HERE = os.path.dirname(os.path.abspath(__file__))
s = io.open(P, encoding='utf-8').read()
LOG = []


def rep(tag, old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit(f'[{tag}] expected {count} got {n} :: {old[:200]!r}')
    s = s.replace(old, new)
    LOG.append(tag)


# ① openSheet('bag') — 학습/착용 대상 기본값 = 현재 리더 고정
rep('bag.open.leader', "  if (name === 'bag') { state.bagTab = state.bagTab || 'bag'; state.bagCat = state.bagCat || 'weapon'; state.bagWearer = state.bagWearer || 'karina'; }",
    "  /* v5.6.48 #88680: 가방 오픈 시 «학습 대상» 기본값 = 현재 리더(leader) 강제 고정 — 명시적 동료 [장비 열기]만 예외(state._bagWearerExplicit) */\n  if (name === 'bag') {\n    const _lcB = (typeof leaderCompOf === 'function') ? leaderCompOf() : null;\n    state.bagWearer = state._bagWearerExplicit || ((_lcB && _lcB.id) ? _lcB.id : 'karina');\n    state._bagWearerExplicit = null;\n    state.bagTab = state.bagTab || 'bag'; state.bagCat = state.bagCat || 'weapon';\n    try { if (state.bagTab === 'books') { const _wb = compById(state.bagWearer); if (_wb) state.lastBookLearner = _wb.name; } } catch (eBL) {}\n  }")
rep('bag.explicit1', "    state.bagWearer = cid; state.bagTab = 'equip'; openSheet('bag'); return;",
    "    state._bagWearerExplicit = cid; state.bagWearer = cid; state.bagTab = 'equip'; openSheet('bag'); return;")
rep('bag.explicit2', "    state.bagWearer = cid; state.bagTab = 'equip';\n    openSheet('bag'); return;",
    "    state._bagWearerExplicit = cid; state.bagWearer = cid; state.bagTab = 'equip';\n    openSheet('bag'); return;")
# wearer 폴백도 리더 기준으로
rep('bag.wearers.fallback', "const wearers = partyComps().filter(Boolean);\n    if (!wearers.some(c => c.id === state.bagWearer)) state.bagWearer = 'karina';",
    "const wearers = partyComps().filter(Boolean);\n    if (!wearers.some(c => c.id === state.bagWearer)) state.bagWearer = ((typeof leaderCompOf === 'function' && leaderCompOf()) || { id: 'karina' }).id;   /* v5.6.48 #88680: 기본 학습 대상 = 현재 리더 */", count=2)
rep('bag.books.fallback', "var wearers = partyComps().filter(Boolean);\n  if (!wearers.some(function (c) { return c.id === state.bagWearer; })) state.bagWearer = 'karina';",
    "var wearers = partyComps().filter(Boolean);\n  if (!wearers.some(function (c) { return c.id === state.bagWearer; })) state.bagWearer = ((typeof leaderCompOf === 'function' && leaderCompOf()) || { id: 'karina' }).id;   /* v5.6.48 #88680: 기본 학습 대상 = 현재 리더 */")

# ② 스킬북 카드 «학습 대상 [세아 ▾]» 전환 셀렉트
rep('bag.learner.select', "<span class=\"r\">1권 소모 · 학습 대상 <b>' + v5633Esc(c ? c.name : '-') + '</b></span></div>' +",
    "<span class=\"r\">1권 소모 · 학습 대상 ' + (function () { const ws = (typeof partyComps === 'function') ? partyComps().filter(Boolean) : []; const opts = ws.map(function (x) { const cl = (typeof v5631ClassOf === 'function') ? (v5631ClassOf(x) || '-') : '-'; return '<option value=\"' + v5633Esc(x.id) + '\"' + (c && x.id === c.id ? ' selected' : '') + '>' + v5633Esc(x.name) + ' · ' + v5633Esc(cl) + '</option>'; }).join(''); return '<select class=\"v5633-wearer-sel\" id=\"v5633LearnerSel\" data-v5633-wearer-sel aria-label=\"학습 대상 전환\">' + opts + '</select>'; })() + '</span></div>' +")

# ③ 정령 소환 스킬북 설명 — 깨진 이모지 기호 제거
rep('spirit.desc', "desc: '영웅 이상 마법사 전용 — 5속성(🔥 화염 · ⚡ 번개 · ❄️ 서리 · ✨ 신성 · 🌑 어둠) 중 습득 시 1종 랜덤 영구 각인",
    "desc: '영웅 이상 마법사 전용 — 5속성(화염 · 번개 · 서리 · 신성 · 어둠) 중 습득 시 1종 랜덤 영구 각인")

# ④ 여정 휠 아이콘 — speakerType npc 로 두루마리 아이콘이 몰리던 것 수정: 카테고리(이야기·NPC)일 때만 두루마리
rep('journey.icon.cat', "    if (it.speakerType === 'npc' || /이야기|NPC/.test(cat)) return { cls: 'npc', ico: 'npc', col: '#5fe08a', glow: 'rgba(95,224,138,.82)' };",
    "    if (/이야기|NPC/.test(cat)) return { cls: 'npc', ico: 'npc', col: '#5fe08a', glow: 'rgba(95,224,138,.82)' };   /* v5.6.48 #88680 참고: 말하는 이가 NPC여도 사냥터는 «검» 아이콘 — 두루마리 3중복 해소 */")

# ⑤ v5.6.48 모듈에 학습 대상 전환 change 핸들러 + CSS 추가
rep('bag.change.hook', "  document.addEventListener('click', function (ev) {\n    try {\n      const tg = ev.target; if (!tg || !tg.closest) return;\n      const b = tg.closest('[data-act=\"v5648-book-grant\"]'); if (!b) return;",
    "  /* v5.6.48 #88680: 스킬북 카드 «학습 대상 [세아 ▾]» 전환 — 즉시 재렌더로 [배우기]/[직업 전용] 실시간 갱신 */\n  document.addEventListener('change', function (ev) {\n    try {\n      const sel = ev.target; if (!sel || !sel.matches || !sel.matches('[data-v5633-wearer-sel]')) return;\n      state.bagWearer = sel.value || (((typeof leaderCompOf === 'function' && leaderCompOf()) || { id: 'karina' }).id);\n      const st = document.getElementById('sheetBody'); const sc = st ? st.scrollTop : 0;\n      try { renderSheet(); } catch (eR) {}\n      try { if (st) st.scrollTop = sc; } catch (eS) {}\n    } catch (eC) {}\n  }, true);\n\n  document.addEventListener('click', function (ev) {\n    try {\n      const tg = ev.target; if (!tg || !tg.closest) return;\n      const b = tg.closest('[data-act=\"v5648-book-grant\"]'); if (!b) return;")
rep('bag.css', "      '.v5648-group{margin-top:6px!important}',",
    "      '.v5648-group{margin-top:6px!important}',\n      '.v5633-wearer-sel{appearance:auto;-webkit-appearance:menulist;background:rgba(12,16,20,.92);color:#ffe9a8;border:1px solid rgba(242,206,110,.65);border-radius:8px;padding:2px 6px;font:inherit;font-size:11px;font-weight:800;line-height:1.5;max-width:130px;cursor:pointer}',\n      '.v5633-wearer-sel option{background:#10151b;color:#f3ecdf}',")

io.open(P, 'w', encoding='utf-8').write(s)
io.open(HERE + '/patch_v5648d_log.txt', 'w', encoding='utf-8').write('\n'.join(LOG) + f'\nlen {len(s)}\n')
print('OK', len(LOG), 'edits · bytes', len(s))
for t in LOG:
    print('  -', t)
