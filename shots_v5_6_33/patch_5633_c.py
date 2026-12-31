#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.33 통합 패치 C — 🎒 리니지W식 격자 [가방 · 장비 · 물약 · 강화 · 세공 · 스킬북] 전면 이식."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
SRC = os.path.join(ROOT, 'index.html')
s = open(SRC, encoding='utf-8').read()
if 'v5.6.33 통합 모듈 C' in s:
    raise SystemExit('already patched C')


def rep(name, old, new, count=1):
    global s
    c = s.count(old)
    if c != count:
        raise SystemExit(f'FAIL [{name}] count={c} expected={count} :: {old[:160]!r}')
    s = s.replace(old, new)


MODULE = r'''
/* ═════════════ v5.6.33 통합 모듈 C — 🎒 리니지W식 격자 [가방 · 장비 · 물약 · 강화 · 세공 · 스킬북] ═════════════
   · 시제품 work/aden-idle-rpg/ui_20270101_grid_bag_prototype/ 48/48 PASS 이식 (히든 견본 1칸 제외)
   · 7×7 정사각 등급 테두리 격자(64px) + 좌상단 +N + 우하단 ×N + ×0 숨김 + 우측 상세 카드(장착 비교·강화 pips·세공 티어 확률 바·원탭 버튼)
   · 저장 스키마 변경 0 — 표시 레이어만 교체 (기존 equipItem·enhanceItem·reforgeItem·usePotion·v5631Learn 그대로 호출) */
const V5633_BAG = { sel: {}, cat: 'all' };
const V5633_BAG_TABS = [['bag', '가방'], ['equip', '장비'], ['potion', '물약'], ['enhance', '강화'], ['reforge', '세공'], ['books', '스킬북']];
const V5633_BAG_SVG = {
  bag: '<svg viewBox="0 0 24 24"><path d="M5 8h14l1.2 11.1a1.6 1.6 0 0 1-1.6 1.9H5.4a1.6 1.6 0 0 1-1.6-1.9L5 8Z"/><path d="M8.5 8V6.4a3.5 3.5 0 0 1 7 0V8"/></svg>',
  equip: '<svg viewBox="0 0 24 24"><path d="M12 3l7 2.6v5.6c0 4.6-2.9 8-7 9.8-4.1-1.8-7-5.2-7-9.8V5.6L12 3Z"/><path d="M12 8.5v6M9 11.5h6"/></svg>',
  potion: '<svg viewBox="0 0 24 24"><path d="M9 3h6"/><path d="M10 3v6l-4.5 8.3A2.4 2.4 0 0 0 7.6 21h8.8a2.4 2.4 0 0 0 2.1-3.7L14 9V3"/><path d="M7.4 15h9.2"/></svg>',
  enhance: '<svg viewBox="0 0 24 24"><path d="M12 19.5V5"/><path d="M6 11l6-6 6 6"/><path d="M5 21h14"/><path d="M19 5v3M21.5 6.5h-5"/></svg>',
  reforge: '<svg viewBox="0 0 24 24"><path d="M7 4h10l4 5.5L12 21 3 9.5 7 4Z"/><path d="M3 9.5h18"/><path d="M12 21 8.2 9.5 12 4l3.8 5.5L12 21Z"/></svg>',
  books: '<svg viewBox="0 0 24 24"><path d="M12 6.5C10.2 5.2 7.6 4.6 5 4.5v13c2.6.1 5.2.7 7 2 1.8-1.3 4.4-1.9 7-2v-13c-2.6.1-5.2.7-7 2Z"/><path d="M12 6.5v13"/></svg>'
};
const V5633_BAG_TIER = { common: { name: '일반', color: '#cfd6e2' }, uncommon: { name: '매직', color: '#5fe08a' }, rare: { name: '희귀', color: '#4aa2ff' }, epic: { name: '영웅', color: '#ff4d57' }, legend: { name: '전설', color: '#c07cff' }, hidden: { name: '히든', color: '#ffd25a' } };
function v5633Fmt(n) { return Number(n || 0).toLocaleString('en-US'); }
function v5633R1(v) { return Math.round(v * 10) / 10; }
function v5633Esc(s2) { return escHtml(String(s2 == null ? '' : s2)); }
function v5633IconBox(inner) { return '<span class="v5633-ic">' + inner + '</span>'; }
function v5633GearIcon(it) { return atlasIcon(it.icon || gearIconName(it.slot, it.rarity, it.name)); }

/* ── 1) 인벤토리 엔트리 (게임 실데이터) ── */
function v5633GearEntriesAll() {
  const out = [];
  for (const cid in (save.equip || {})) {
    const m = save.equip[cid]; if (!m) continue;
    for (const sl of GEAR_SLOT_KEYS) { const it = m[sl]; if (it) out.push({ uid: String(it.id), kind: 'gear', rarity: it.rarity, it: it, worn: cid, wornName: (compById(cid) || {}).name || cid }); }
  }
  for (const it of (save.inv || [])) out.push({ uid: String(it.id), kind: 'gear', rarity: it.rarity, it: it, worn: null, wornName: null });
  out.sort((a, b) => ((ITEM_RARITY[b.it.rarity] || {}).rank - (ITEM_RARITY[a.it.rarity] || {}).rank) || ((b.it.enchant || 0) - (a.it.enchant || 0)) || ((b.it.ilvl || 0) - (a.it.ilvl || 0)) || (a.uid < b.uid ? -1 : 1));
  return out;
}
function v5633BagGearEntries() { return v5633GearEntriesAll().filter(e => !e.worn); }
function v5633StackEntries() {
  const out = [];
  if ((save.stones || 0) > 0) out.push({ uid: 'stack:stones', kind: 'mat', rarity: 'rare', name: '세공석', count: save.stones, iconHtml: stoneIcon(), desc: '옵션 재련(세공) 재료 · 세공 1회당 1개 소모', action: 'reforge',
    info: [['용도', '옵션 재련(세공)'], ['소모', '세공 1회당 1개'], ['가격', '600 루멘']] });
  if (((save.scrolls || {}).weapon || 0) > 0) out.push({ uid: 'stack:scr_w', kind: 'mat', rarity: 'common', name: SCROLL_TYPES.weapon.name, count: save.scrolls.weapon, iconHtml: scrollIcon('weapon'), desc: '주무기·보조무기 강화 재료 · 재료', action: 'enhance',
    info: [['용도', '주무기·보조무기 강화'], ['소모', '강화 1회당 1장'], ['가격', '450 루멘']] });
  if (((save.scrolls || {}).armor || 0) > 0) out.push({ uid: 'stack:scr_a', kind: 'mat', rarity: 'common', name: SCROLL_TYPES.armor.name, count: save.scrolls.armor, iconHtml: scrollIcon('armor'), desc: '방어구·장신구 강화 재료 · 재료', action: 'enhance',
    info: [['용도', '방어구·장신구 강화'], ['소모', '강화 1회당 1장'], ['가격', '450 루멘']] });
  if ((save.teleportScrolls || 0) > 0) out.push({ uid: 'stack:tele', kind: 'scroll', rarity: 'uncommon', name: '순간이동 주문서', count: save.teleportScrolls, iconHtml: '<img class="v5633-ic-img" src="assets/icons/scroll_teleport_256.webp" alt="" draggable="false">', desc: '다른 지역(① ↔ ② ↔ 관문길) 입구로 워프 · 1장 소모',
    info: [['효과', '다른 지역 입구로 워프'], ['소모', '1장'], ['사용처', '월드맵 지역 선택']] });
  if ((save.returnScrolls || 0) > 0) out.push({ uid: 'stack:ret', kind: 'scroll', rarity: 'common', name: '귀환 주문서', count: save.returnScrolls, iconHtml: '<img class="v5633-ic-img" src="assets/icons/scroll_return_256.webp" alt="" draggable="false">', desc: '현재 지역 마을로 즉시 귀환 · 1장 소모',
    info: [['효과', '현재 지역 마을로 귀환'], ['소모', '1장'], ['사용처', '월드맵 · 귀환']] });
  if ((save.reviveScrolls || 0) > 0) out.push({ uid: 'stack:revive', kind: 'scroll', rarity: 'rare', name: '부활 주문서', count: save.reviveScrolls, iconHtml: '<span class="lol-ic" style="--c:3;--r:0"></span>', desc: '성녀 제작 · 전몰 24시간 유예 동료 1명을 되살립니다',
    info: [['효과', '전몰 동료 1명 부활'], ['유예', '24시간'], ['사용처', '동료 시트 · 전몰 명단']] });
  if ((save.oblivionScrolls || 0) > 0) out.push({ uid: 'stack:oblivion', kind: 'scroll', rarity: 'rare', name: '망각의 주문서', count: save.oblivionScrolls, iconHtml: '<img class="v5633-ic-img" src="assets/icons/scroll_oblivion_512.webp" alt="" draggable="false">', desc: '공용 스킬 1개를 망각 (고유 스킬 제외)',
    info: [['효과', '습득한 공용 스킬 망각'], ['소모', '1장'], ['사용처', '스킬북 탭 아래 망각 섹션']] });
  return out;
}
function v5633PotionEntries() {
  const out = [];
  for (const k of POTION_KEYS) {
    const n = (save.pots || {})[k] || 0; if (n <= 0) continue;
    const d = POTION_DEFS[k];
    out.push({ uid: 'pot:' + k, kind: 'potion', rarity: k === 'green' ? 'uncommon' : 'common', name: d.name, count: n, iconHtml: potionIcon(k), potKey: k, desc: d.desc,
      info: [['효과', d.desc], ['쿨타임', '0.8초'], ['자동 복용', (save.potCfg && save.potCfg[k]) ? 'AUTO ON' : 'AUTO OFF'], ['판매', v5633Fmt(POTION_PRICE[k] || 30) + ' 루멘']] });
  }
  return out;
}
function v5633BookEntries() {
  const out = [];
  for (const sk of V5631_SKILLS) {
    const cnt = v5631BookCount(sk.bookId); if (cnt <= 0) continue;
    out.push({ uid: 'book:' + sk.id, kind: 'book', rarity: sk.tier, name: sk.name, count: cnt, iconHtml: '<img class="v5633-ic-img" src="' + sk.icon + '" alt="" draggable="false">', sk: sk, desc: sk.desc });
  }
  try {
    const all = (CS && CS.synth && CS.synth.books()) ? CS.synth.books() : [];
    for (const b of all) {
      if (!b || V5631_BOOK_SKILL[b.id]) continue;
      const cnt = v5631BookCount(b.id); if (cnt <= 0) continue;
      const tr = ['common', 'uncommon', 'rare', 'epic', 'legend'][b.grade] || 'common';
      out.push({ uid: 'book:' + b.id, kind: 'booklegacy', rarity: tr, name: (b.name || b.id), count: cnt, iconHtml: '<span class="v5633-ic-legacy">' + v5633Esc(String(b.name || '?').slice(0, 2)) + '</span>', desc: '합성 재료 스킬북 (v90)' });
    }
  } catch (e) {}
  return out;
}
function v5633BookTierOrder(e2) { return ({ common: 0, uncommon: 1, rare: 2, epic: 3, legend: 4 })[e2.rarity] != null ? ({ common: 0, uncommon: 1, rare: 2, epic: 3, legend: 4 })[e2.rarity] : 9; }
function v5633BagList(tab) {
  if (tab === 'equip') return [];
  if (tab === 'potion') return v5633PotionEntries();
  if (tab === 'books') return v5633BookEntries().sort((a, b) => v5633BookTierOrder(a) - v5633BookTierOrder(b));
  const allGear = v5633GearEntriesAll();
  if (tab === 'enhance' || tab === 'reforge') return allGear;
  const cat = V5633_BAG.cat || 'all';
  const g = v5633BagGearEntries(), st = v5633StackEntries(), po = v5633PotionEntries(), bk = v5633BookEntries().sort((a, b) => v5633BookTierOrder(a) - v5633BookTierOrder(b));
  if (cat === 'gear') return g;
  if (cat === 'mat') return st;
  if (cat === 'potion') return po;
  if (cat === 'book') return bk;
  return g.concat(st, po, bk);
}
function v5633BagWearer() { let c = null; try { c = compById(state.bagWearer || 'karina'); } catch (e) {} return c || compById('karina'); }
function v5633BagEquipAt(slot, cid) { const m = (save.equip || {})[cid || ''];
  if (m && m[slot]) return m[slot];
  const map = equipMapOf(cid || (v5633BagWearer() || {}).id || 'karina'); return map ? (map[slot] || null) : null; }
function v5633BagFindGear(uid) { const all = v5633GearEntriesAll(); for (const e of all) if (e.uid === uid) return e; return null; }
function v5633BagDefaultSel(tab) {
  const list = v5633BagList(tab).map(e => e.uid);
  if (tab === 'equip') { const w = v5633BagWearer(); const map = equipMapOf(w ? w.id : 'karina') || {}; for (const sl of GEAR_SLOT_KEYS) if (map[sl]) return String(map[sl].id); return null; }
  if (!list.length) return null;
  const cur = V5633_BAG.sel[tab];
  if (cur && list.indexOf(cur) >= 0) return cur;
  if (tab === 'enhance' || tab === 'reforge') { const w = v5633BagWearer(); const map = equipMapOf(w ? w.id : 'karina') || {}; for (const sl of GEAR_SLOT_KEYS) if (map[sl] && list.indexOf(String(map[sl].id)) >= 0) return String(map[sl].id); }
  if (tab === 'bag') { for (const e of v5633BagList('bag')) if (e.kind === 'gear') return e.uid; }
  return list[0];
}
function v5633BagSelEntry(tab) {
  const uid = v5633BagDefaultSel(tab); if (!uid) return null;
  V5633_BAG.sel[tab] = uid;
  if (tab === 'equip') {
    const w = v5633BagWearer(); const map = equipMapOf(w ? w.id : 'karina') || {};
    for (const sl of GEAR_SLOT_KEYS) if (map[sl] && String(map[sl].id) === uid) return { uid: uid, kind: 'gear', rarity: map[sl].rarity, it: map[sl], worn: w ? w.id : 'karina', wornName: w ? w.name : '카리나' };
    return null;
  }
  const list = v5633BagList(tab);
  for (const e of list) if (e.uid === uid) return e;
  return list[0] || null;
}

/* ── 2) 공식 헬퍼 (게임 공식 그대로) ── */
function v5633StatPairs(st) {
  const o = [];
  if (st.atk) o.push(['ATK', '+' + st.atk]); if (st.def) o.push(['DEF', '+' + st.def]); if (st.hp) o.push(['HP', '+' + st.hp]); if (st.mp) o.push(['MP', '+' + st.mp]);
  if (st.crit) o.push(['치명타', '+' + st.crit + '%']); if (st.critDmg) o.push(['치명피해', '+' + st.critDmg + '%']); if (st.skill) o.push(['스킬', '+' + st.skill + '%']); if (st.spd) o.push(['공속', '+' + st.spd + '%']);
  return o;
}
function v5633CmpBox(titleL, titleR, fromIt, toIt) {
  const a = itemStats(fromIt), b = itemStats(toIt);
  const defs = [['atk', 'ATK', ''], ['def', 'DEF', ''], ['hp', 'HP', ''], ['mp', 'MP', ''], ['crit', '치명타', '%'], ['critDmg', '치명피해', '%'], ['skill', '스킬', '%'], ['spd', '공속', '%']];
  const rows = [];
  for (const [k, label, unit] of defs) { const va = a[k] || 0, vb = b[k] || 0; if (!va && !vb) continue; rows.push({ k: k, label: label, unit: unit, va: va, vb: vb, d: v5633R1(vb - va) }); }
  rows.sort((x, y) => Math.abs(y.d) - Math.abs(x.d));
  const body = rows.slice(0, 4).map(r => {
    const cls = r.d > 0 ? 'up' : r.d < 0 ? 'dn' : 'eq';
    const sign = r.d > 0 ? '▲+' : r.d < 0 ? '▼−' : '±';
    const av = Math.abs(r.d); const dv = r.d === 0 ? '0' : (Number.isInteger(av) ? String(av) : av.toFixed(1));
    return '<div class="v5633-cmp-row"><span class="k">' + r.label + '</span><span class="v">' + r.va + r.unit + '<i>→</i>' + r.vb + r.unit + '</span><span class="d ' + cls + '">' + sign + dv + r.unit + '</span></div>';
  }).join('');
  return '<div class="v5633-ctx"><div class="v5633-ctx-t"><span class="l">' + titleL + '</span><span class="r">' + titleR + '</span></div><div class="v5633-cmp">' + body + '</div></div>';
}
function v5633CtxCompareBag(e) {
  const it = e.it; const w = v5633BagWearer(); const eq = v5633BagEquipAt(it.slot, w ? w.id : 'karina');
  const nm = x => v5633Esc(x.name) + ((x.enchant || 0) > 0 ? ' +' + x.enchant : '');
  const sl = (GEAR_SLOTS[it.slot] || {}).name || it.slot;
  if (!eq) return '<div class="v5633-ctx"><div class="v5633-ctx-t"><span class="l">' + sl + ' 빈 슬롯</span><span class="r">미착용</span></div><div class="v5633-ctx-note"><b>[장착]</b>하면 빈 ' + sl + ' 슬롯에 바로 장착됩니다.</div></div>';
  return v5633CmpBox('장착 비교 — ' + nm(it), '현재 ' + nm(eq), eq, it);
}
function v5633CtxCompareEquip(e) {
  const it = e.it; const cands = v5633BagGearEntries().filter(x => x.it.slot === it.slot);
  const nm = x => v5633Esc(x.name) + ((x.enchant || 0) > 0 ? ' +' + x.enchant : '');
  const sl = (GEAR_SLOTS[it.slot] || {}).name || it.slot;
  if (!cands.length) return '<div class="v5633-ctx"><div class="v5633-ctx-t"><span class="l">가방의 ' + sl + '</span><span class="r">없음</span></div><div class="v5633-ctx-note">가방에 같은 부위 장비가 없습니다.</div></div>';
  return v5633CmpBox('교체 비교 — 가방 ' + nm(cands[0].it), '현재 ' + nm(it), it, cands[0].it);
}
function v5633CtxEnhance(e) {
  const it = e.it; const cur = Math.max(0, Math.floor(it.enchant || 0)), sl = GEAR_SLOTS[it.slot] || { safe: 1, scroll: 'weapon' };
  if (cur >= ENH_MAX) return '<div class="v5633-ctx"><div class="v5633-ctx-t"><span class="l">최대 강화 달성 <b>+' + ENH_MAX + '</b></span><span class="r">더 오를 수 없음</span></div><div class="v5633-ctx-note">이 장비는 최대 강화치(+' + ENH_MAX + ')에 도달했습니다.</div></div>';
  const next = cur + 1, safe = sl.safe, rate = enhRate(it.slot, next), lum = ENH_LUMEN[next];
  const stype = sl.scroll, sn = SCROLL_TYPES[stype].short, haveScr = (save.scrolls || {})[stype] || 0, haveLum = save.lumen || 0;
  let pips = '';
  for (let i = 1; i <= ENH_MAX; i++) { let cls = ''; if (i <= cur) cls = i <= safe ? ' on' : ' on dz'; else if (i === next) cls = ' nx'; pips += '<span class="v5633-pip' + cls + '"></span>'; }
  const nextSt = itemStats(Object.assign({}, it, { enchant: next }));
  const prevPairs = v5633StatPairs(itemStats(it)), nextPairs = v5633StatPairs(nextSt); const prevMap = {}; prevPairs.forEach(p => { prevMap[p[0]] = p[1]; });
  const preview = nextPairs.slice(0, 4).map(p => p[0] + ' <b>' + p[1] + '</b>' + (prevMap[p[0]] && prevMap[p[0]] !== p[1] ? ' (' + prevMap[p[0]] + ')' : '')).join(' · ');
  return '<div class="v5633-ctx">' +
    '<div class="v5633-ctx-t"><span class="l">강화 <b>+' + cur + '</b> → <b>+' + next + '</b></span><span class="r">성공률 <b class="' + (next <= safe ? 'safe' : 'hot') + '">' + rate + '%</b>' + (next <= safe ? ' <span style="color:#8ff5d6">안전</span>' : '') + '</span></div>' +
    '<div class="v5633-pips">' + pips + '</div>' +
    '<div class="v5633-pip-lbl"><span>안전 <b>+' + safe + '</b></span><span>현재 <b>+' + cur + '</b></span><span>최대 <b>+' + ENH_MAX + '</b></span></div>' +
    '<div class="v5633-cost"><span class="n">' + v5633Esc(SCROLL_TYPES[stype].name) + ' <b>1장</b></span><span class="h ' + (haveScr >= 1 ? 'ok' : 'no') + '">' + (haveScr >= 1 ? ('보유 ' + haveScr) : '없음') + '</span></div>' +
    '<div class="v5633-cost"><span class="n">루멘 <b>' + v5633Fmt(lum) + '</b></span><span class="h ' + (haveLum >= lum ? 'ok' : 'no') + '">' + (haveLum >= lum ? ('보유 ' + v5633Fmt(haveLum)) : ('부족 ' + v5633Fmt(lum - haveLum))) + '</span></div>' +
    (preview ? '<div class="v5633-ctx-note">성공 시 ' + preview + '</div>' : '') +
    '<div class="v5633-ctx-note">' + (next > safe ? '<b>안전 구간(+' + safe + ') 초과</b> — 실패해도 장비는 유지되고 주문서 1장만 소모됩니다.' : '안전 구간(+' + safe + ') 이내 — 성공률 100%.') + '</div></div>';
}
function v5633CtxReforge(e) {
  const it = e.it; const cost = reforgeCost(it), lines = OPT_LINES[it.rarity] || 1;
  const stone = save.stones || 0, canStone = stone >= 1, canLum = (save.lumen || 0) >= cost;
  const tw = OPT_TIER_W[it.rarity] || OPT_TIER_W.common; const p1 = Math.round(tw[0] * 100), p2 = Math.round(tw[1] * 100), p3 = 100 - p1 - p2;
  return '<div class="v5633-ctx">' +
    '<div class="v5633-ctx-t"><span class="l">옵션 재련</span><span class="r"><b>' + lines + '줄</b> 새로 뽑기</span></div>' +
    '<div class="v5633-cost"><span class="n">세공석 <b>1개</b></span><span class="h ' + (canStone ? 'ok' : 'no') + '">' + (canStone ? ('보유 ' + stone) : '없음') + '</span></div>' +
    '<div class="v5633-cost"><span class="n">루멘 <b>' + v5633Fmt(cost) + '</b></span><span class="h ' + (canLum ? 'ok' : 'no') + '">' + (canLum ? ('보유 ' + v5633Fmt(save.lumen || 0)) : ('부족 ' + v5633Fmt(cost - (save.lumen || 0)))) + '</span></div>' +
    '<div class="v5633-tierbar"><i class="t1" style="width:' + p1 + '%"></i><i class="t2" style="width:' + p2 + '%"></i><i class="t3" style="width:' + p3 + '%"></i></div>' +
    '<div class="v5633-tierlbl"><span class="t1">1티어 ' + p1 + '%</span><span class="t2">2티어 ' + p2 + '%</span><span class="t3">3티어 ' + p3 + '%</span></div>' +
    '<div class="v5633-ctx-note"><b>1티어</b> 스탯·흡혈·공속·공격력·명중 · <b>2티어</b> AC·MR·리덕·치명 · <b>3티어</b> HP·MP·회복·이속</div></div>';
}

/* ── 3) 슬롯 · 그리드 · 상세 카드 ── */
function v5633SlotHtml(cell, tab) {
  if (cell.empty) return '<div class="v5633-slot empty" aria-hidden="true">' + (cell.slot ? '<span class="sil">' + atlasIcon(gearIconName(cell.slot, 'common', '')) + '</span>' : '') + (cell.cap ? '<span class="cap">' + v5633Esc(cell.cap) + '</span>' : '') + '</div>';
  const e = cell.entry; const rarity = e.rarity || 'common';
  const selCls = (V5633_BAG.sel[tab] === e.uid) ? ' sel' : '';
  let b = '';
  if (e.kind === 'gear') { if ((e.it.enchant || 0) > 0) b += '<span class="badge b-enh">+' + e.it.enchant + '</span>'; if (e.worn) b += '<span class="badge b-eq" title="' + v5633Esc(e.wornName) + ' 착용 중"></span>'; }
  else b += '<span class="badge b-cnt">×' + e.count + '</span>';
  const ic = e.kind === 'gear' ? v5633GearIcon(e.it) : e.iconHtml;
  return '<div class="v5633-slot r-' + rarity + selCls + '" role="button" tabindex="0" data-v5633-sel="' + v5633Esc(e.uid) + '" data-uid="' + v5633Esc(e.uid) + '" aria-label="' + v5633Esc(e.name) + '" title="' + v5633Esc(e.name) + '">' + v5633IconBox(ic) + b + (cell.cap ? '<span class="cap">' + v5633Esc(cell.cap) + '</span>' : '') + '</div>';
}
function v5633GridCells(tab) {
  const pad = (arr, n) => { const c = arr.slice(); while (c.length < n) c.push({ empty: true }); return c; };
  if (tab === 'equip') {
    const w = v5633BagWearer(); const map = equipMapOf(w ? w.id : 'karina') || {};
    return GEAR_SLOT_KEYS.map(sl => { const it = map[sl]; return it ? { entry: { uid: String(it.id), kind: 'gear', rarity: it.rarity, it: it, worn: w ? w.id : 'karina', wornName: w ? w.name : '' }, cap: GEAR_SLOTS[sl].name } : { empty: true, slot: sl, cap: GEAR_SLOTS[sl].name }; });
  }
  const list = v5633BagList(tab);
  const n7 = Math.max(14, Math.ceil(list.length / 7) * 7); if (tab === 'bag') return pad(list.map(e => ({ entry: e })), 49);
  return pad(list.map(e => ({ entry: e })), n7);
}
function v5633ActionsFor(e, tab) {
  if (!e) return { primary: null, sec: [] };
  if (e.kind === 'gear') {
    const enh = { act: 'goto-enhance', label: '강화' }, ref = { act: 'goto-reforge', label: '세공' };
    const sell = e.worn ? { act: 'sell', label: '판매', off: true } : { act: 'sell', label: '판매' };
    if (tab === 'bag') return { primary: { act: 'equip', label: '장착', big: true }, sec: [enh, ref, sell] };
    if (tab === 'equip') return { primary: { act: 'unequip', label: '해제', big: true }, sec: [enh, ref, { act: 'sell', label: '판매', off: true }] };
    if (tab === 'enhance') {
      const cur = Math.max(0, Math.floor(e.it.enchant || 0));
      if (cur >= ENH_MAX) return { primary: { act: 'noop', label: '최대 강화 +' + ENH_MAX, big: true, off: true }, sec: [ref, sell] };
      const next = cur + 1, lum = ENH_LUMEN[next], sl = GEAR_SLOTS[e.it.slot] || { scroll: 'weapon' };
      const ok = (((save.scrolls || {})[sl.scroll] || 0) >= 1) && (save.lumen || 0) >= lum;
      return { primary: { act: 'enhance', label: '강화 +' + next, big: true, off: !ok }, sec: [ref, sell] };
    }
    if (tab === 'reforge') {
      const ok = (save.stones || 0) >= 1 && (save.lumen || 0) >= reforgeCost(e.it);
      return { primary: { act: 'reforge', label: '세공', big: true, off: !ok }, sec: [enh, sell] };
    }
  }
  if (e.kind === 'potion') return { primary: { act: 'use-potion', label: '사용', big: true }, sec: [{ act: 'sell', label: '판매' }] };
  if (e.kind === 'book' || e.kind === 'booklegacy') return { primary: { act: 'learn-book', label: '배우기', big: true }, sec: [] };
  if (e.action === 'enhance') return { primary: { act: 'goto-enhance', label: '강화', big: true }, sec: [] };
  if (e.action === 'reforge') return { primary: { act: 'goto-reforge', label: '세공', big: true }, sec: [] };
  return { primary: null, sec: [] };
}
function v5633BookBtnInfo(e, c) {
  if (e.kind === 'booklegacy') return { label: '합성 재료 스킬북', off: true };
  const sk = e.sk; if (!sk) return { label: '—', off: true };
  if (v5631IsLearned(c, sk)) return { label: '습득 완료', off: true, cls: 'learned' };
  if (!v5631CanUseClass(c, sk)) return { label: sk.jobText + ' 전용', off: true };
  if ((e.count || 0) < 1) return { label: '스킬북 없음', off: true };
  return { label: '배우기', off: false, cls: '' };
}
function v5633DetailHtml(tab, e) {
  if (!e) return '<div class="v5633-dempty">표시할 아이템이 없습니다.</div>';
  const rarity = e.rarity || 'common', R = V5633_BAG_TIER[rarity] || V5633_BAG_TIER.common;
  const acts = v5633ActionsFor(e, tab);
  let head = '', body = '';
  if (e.kind === 'gear') {
    const it = e.it, sl = GEAR_SLOTS[it.slot] || { name: it.slot }, st = itemStats(it), pairs = v5633StatPairs(st), enh = Math.max(0, Math.floor(it.enchant || 0)), lines = OPT_LINES[it.rarity] || 1;
    head = '<div class="v5633-d-head"><div class="v5633-d-frame r-' + rarity + '">' + v5633IconBox(v5633GearIcon(it)) + '</div><div class="v5633-d-title">' +
      '<div class="v5633-d-name rar-' + rarity + '">' + v5633Esc(it.name) + (enh > 0 ? '<span class="enh">+' + enh + '</span>' : '') + '</div>' +
      '<div class="v5633-d-tags"><span class="v5633-tag grade" style="--rc:' + R.color + '">' + R.name + '</span><span class="v5633-tag">' + sl.name + '</span>' +
      (e.worn ? '<span class="v5633-tag eq">' + v5633Esc(e.wornName) + ' 착용 중</span>' : '<span class="v5633-tag">가방</span>') + '</div>' +
      '<div class="v5633-d-subline">' + sl.name + ' · ' + R.name + ' · 아이템 레벨 ' + (it.ilvl || 1) + (enh > 0 ? ' · 강화 +' + enh : '') + ' · ID ' + v5633Esc(it.id) + '</div></div></div>' +
      '<div class="v5633-rule"></div>' +
      '<div class="v5633-sec"><div class="v5633-sec-lbl">기본 능력치<span class="r">' + (enh > 0 ? ('강화 +' + enh + ' 반영') : '강화 +0') + '</span></div><div class="v5633-stats">' + pairs.map(p => '<div class="v5633-st"><span class="k">' + p[0] + '</span><span class="v">' + p[1] + '</span></div>').join('') + '</div></div>' +
      '<div class="v5633-sec"><div class="v5633-sec-lbl">세공 옵션<span class="r">' + ((it.opts || []).length) + ' / ' + lines + '줄</span></div><div class="v5633-opts">' + ((it.opts && it.opts.length) ? it.opts.map(optChipHtml).join('') : '<span class="v5633-opt none">옵션 없음 — 세공으로 새로 뽑기</span>') + '</div></div>';
    if (tab === 'enhance') body = v5633CtxEnhance(e);
    else if (tab === 'reforge') body = v5633CtxReforge(e);
    else if (tab === 'bag') body = v5633CtxCompareBag(e);
    else if (tab === 'equip') body = v5633CtxCompareEquip(e);
  } else {
    const tags = ['<span class="v5633-tag grade" style="--rc:' + R.color + '">' + R.name + '</span>'];
    const kdName = { mat: '재료', scroll: '주문서', potion: '물약', book: '스킬북', booklegacy: '스킬북' }[e.kind] || '재료';
    tags.push('<span class="v5633-tag">' + kdName + '</span>');
    if (e.kind === 'book' && e.sk) tags.push('<span class="v5633-tag eq">' + v5633Esc(e.sk.jobText) + '</span>');
    head = '<div class="v5633-d-head"><div class="v5633-d-frame r-' + rarity + '">' + v5633IconBox(e.iconHtml) + '</div><div class="v5633-d-title">' +
      '<div class="v5633-d-name" style="color:' + R.color + '">' + v5633Esc(e.name) + '<span class="enh" style="color:#ffe9a8">×' + e.count + '</span></div>' +
      '<div class="v5633-d-tags">' + tags.join('') + '</div>' +
      '<div class="v5633-d-subline">' + ({ mat: '주문서 · 재료', scroll: '소모품 · 주문서', potion: '소모품 · 파티 공용', book: '스킬북 · 1회 사용', booklegacy: '스킬북 · 합성 재료' }[e.kind] || '') + '</div></div></div><div class="v5633-rule"></div>';
    if (e.kind === 'book' && e.sk) {
      const sk = e.sk; const info = [['위력', (sk.mult || 1) + '×'], ['반경', (sk.radius || 0) + 'u'], ['MP', sk.mp], ['쿨타임', sk.cdSec + '초'], ['직업', sk.jobText]];
      body += '<div class="v5633-sec"><div class="v5633-sec-lbl">스킬 정보<span class="r">「' + v5633Esc(sk.name) + '」</span></div><div class="v5633-stats">' + info.map(p => '<div class="v5633-st"><span class="k">' + p[0] + '</span><span class="v">' + v5633Esc(p[1]) + '</span></div>').join('') + '</div></div>' +
        '<div class="v5633-sec"><div class="v5633-desc">' + v5633Esc(sk.desc) + '</div></div>';
    } else if (e.kind === 'booklegacy') {
      body += '<div class="v5633-sec"><div class="v5633-desc">' + v5633Esc(e.desc || '') + '</div></div>';
    } else {
      body += '<div class="v5633-sec"><div class="v5633-sec-lbl">효과</div><div class="v5633-stats">' + (e.info || []).map(p => '<div class="v5633-st' + (String(p[1]).length > 14 ? ' wide' : '') + '"><span class="k">' + v5633Esc(p[0]) + '</span><span class="v">' + v5633Esc(p[1]) + '</span></div>').join('') + '</div></div>' +
        (e.desc ? '<div class="v5633-sec"><div class="v5633-desc">' + v5633Esc(e.desc) + '</div></div>' : '');
    }
    if (e.kind === 'book' && e.sk) {
      const c = v5633BagWearer(); const bi = v5633BookBtnInfo(e, c);
      body += '<div class="v5633-ctx"><div class="v5633-ctx-t"><span class="l">스킬북 사용</span><span class="r">1권 소모 · 학습 대상 <b>' + v5633Esc(c ? c.name : '-') + '</b></span></div>' +
        '<div class="v5633-ctx-note">사용하면 해당 영웅이 <b>「' + v5633Esc(e.sk.name) + '」</b>을(를) 영구 습득하고 스킬 슬롯이 개방됩니다. ' + (bi.off ? ('<b>' + v5633Esc(bi.label) + '</b>') : '<b>[배우기]</b> 원탭') + '</div></div>';
      if (bi.off) acts.primary = { act: 'noop', label: bi.label, big: true, off: true };
      else acts.primary = { act: 'learn-book', label: '배우기', big: true };
    } else if (e.kind === 'potion') {
      body += '<div class="v5633-ctx"><div class="v5633-ctx-t"><span class="l">자동 복용 AUTO</span><span class="r"><b>' + ((save.potCfg && save.potCfg[e.potKey]) ? 'ON' : 'OFF') + '</b> · 파티 공용</span></div><div class="v5633-ctx-note">지휘 % 기준에 닿으면 전투 중 <b>0.8초</b> 간격으로 자동 복용합니다. 현재 지휘 — <b>HP ≤ ' + (save.potCfg.hp) + '%</b> · <b>MP ≤ ' + (save.potCfg.mp) + '%</b></div></div>';
    } else if (e.action === 'enhance' || e.action === 'reforge') {
      body += '<div class="v5633-ctx"><div class="v5633-ctx-t"><span class="l">' + (e.action === 'enhance' ? '강화 재료' : '세공 재료') + '</span><span class="r">1회 <b>' + (e.action === 'enhance' ? '1장' : '1개') + '</b> 소모</span></div><div class="v5633-ctx-note"><b>[' + (e.action === 'enhance' ? '강화' : '세공') + ']</b> 버튼으로 ' + (e.action === 'enhance' ? '강화' : '세공') + ' 탭에서 이 재료를 쓰는 장비를 바로 고릅니다.</div></div>';
    } else if (e.kind === 'scroll') {
      body += '<div class="v5633-ctx"><div class="v5633-ctx-t"><span class="l">소모품</span><span class="r">사용처 안내</span></div><div class="v5633-ctx-note">이 주문서는 각 사용처에서 소모됩니다 — ' + v5633Esc((e.info && e.info[2] && e.info[2][1]) || '') + '</div></div>';
    }
  }
  const btn = a => a ? '<button class="v5633-btn' + (a.big ? ' big' : '') + ((a.big && a.act !== 'noop' && !a.off) ? ' primary' : '') + (a.off ? ' off' : '') + (a.cls ? ' ' + a.cls : '') + '" type="button" data-v5633-act="' + a.act + '"' + (a.off ? ' aria-disabled="true"' : '') + '>' + v5633Esc(a.label) + '</button>' : '';
  return head + body + '<div class="v5633-d-btns">' + btn(acts.primary) + ((acts.sec && acts.sec.length) ? '<div class="v5633-btn-row">' + acts.sec.map(btn).join('') + '</div>' : '') + '</div>';
}

/* ── 4) 렌더 ── */
function v5633RenderBagSheet() {
  const sub = (state.bagTab && V5633_BAG_TABS.some(t => t[0] === state.bagTab)) ? state.bagTab : 'bag';
  state.bagTab = sub;
  try { const shEl = sheetModal.querySelector('.sheet'); if (shEl) shEl.classList.add('v5633-bag-mode'); } catch (e) {}
  sheetTabs.innerHTML = V5633_BAG_TABS.map(t => '<button class="tabbtn v5633-tabbtn' + (sub === t[0] ? ' on' : '') + '" type="button" data-bagtab="' + t[0] + '">' + V5633_BAG_SVG[t[0]] + '<span>' + t[1] + '</span></button>').join('');
  const w = v5633BagWearer();
  const hidden = (POTION_KEYS.filter(k => !((save.pots || {})[k] > 0)).length) + (((save.scrolls || {}).weapon || 0) <= 0 ? 1 : 0) + (((save.scrolls || {}).armor || 0) <= 0 ? 1 : 0) + ((save.stones || 0) <= 0 ? 1 : 0);
  const gearAll = v5633GearEntriesAll();
  const bagGearN = gearAll.filter(e => !e.worn).length;
  const curLine = '<span class="v5633-cur">' + v5633IconBox(lumenIcon()) + '루멘 <b>' + v5633Fmt(save.lumen) + '</b></span><span class="sep">·</span><span class="v5633-cur">' + v5633IconBox(stoneIcon()) + '세공석 <b>' + (save.stones || 0) + '</b></span>';
  let left = '';
  if (sub === 'bag') left = '<span class="v5633-mi">' + V5633_BAG_SVG.bag + '</span>가방 <b>' + (bagGearN + v5633StackEntries().length + v5633PotionEntries().length + v5633BookEntries().length) + '</b>/' + INV_CAP + '<span class="v5633-mnote">×0 숨김 <b>' + hidden + '</b>종</span>';
  else if (sub === 'equip') left = '<span class="v5633-mi">' + V5633_BAG_SVG.equip + '</span>' + v5633Esc(w ? w.name : '') + ' 장비 <b>' + (Object.values(equipMapOf(w ? w.id : 'karina') || {}).filter(Boolean).length) + '</b>/10';
  else if (sub === 'potion') { const l = v5633PotionEntries(); left = '<span class="v5633-mi">' + V5633_BAG_SVG.potion + '</span>물약 <b>' + l.length + '</b>종 · 보유 <b>' + v5633Fmt(l.reduce((a, x) => a + x.count, 0)) + '</b>개'; }
  else if (sub === 'enhance') left = '<span class="v5633-mi">' + V5633_BAG_SVG.enhance + '</span>강화 가능 장비 <b>' + gearAll.length + '</b>종<span class="v5633-mnote">+0 → +' + ENH_MAX + ' · 루멘 + 주문서</span>';
  else if (sub === 'reforge') left = '<span class="v5633-mi">' + V5633_BAG_SVG.reforge + '</span>세공 가능 장비 <b>' + gearAll.length + '</b>종<span class="v5633-mnote">세공석 1 + 루멘 · 옵션 재련</span>';
  else { const l = v5633BookEntries(); left = '<span class="v5633-mi">' + V5633_BAG_SVG.books + '</span>스킬북 <b>' + l.length + '</b>종 · 보유 <b>' + v5633Fmt(l.reduce((a, x) => a + x.count, 0)) + '</b>권'; }
  let html = '<div class="v5633-bagmeta"><div class="left">' + left + '</div><div class="right">' + curLine + '</div></div>';
  let bagTotalN = 0;
  /* 하위 줄: 필터 / 착용자 / 안내 + 기존 자동 장착·일괄 판매 유지 */
  if (sub === 'bag') {
    const st = v5633StackEntries(), po = v5633PotionEntries(), bk = v5633BookEntries();
    bagTotalN = bagGearN + st.length + po.length + bk.length;
    const counts = { all: bagTotalN, gear: bagGearN, mat: st.length, potion: po.length, book: bk.length };
    const cats = [['all', '전체'], ['gear', '장비'], ['mat', '주문서·재료'], ['potion', '물약'], ['book', '스킬북']];
    const cat = V5633_BAG.cat || 'all';
    const sellN = sellableBagItems(!!state.bulkSellRare).length;
    html += '<div class="v5633-bagsub">' + cats.map(c => '<button class="v5633-chip' + (cat === c[0] ? ' on' : '') + '" type="button" data-v5633-cat="' + c[0] + '">' + c[1] + '<span class="n">' + counts[c[0]] + '</span></button>').join('') +
      '<span class="v5633-bagacts"><button class="v5633-chip act" type="button" data-act="auto-equip">⚡ 자동 장착</button><button class="v5633-chip act" type="button" data-act="auto-equip-all">⚡ 전원 자동 장착</button><button class="v5633-chip act' + (sellN ? '' : ' dim') + '" type="button" data-act="bulk-sell">💰 일괄 판매 (' + sellN + ')</button><button class="v5633-chip act' + (state.bulkSellRare ? ' on' : '') + '" type="button" data-act="bulk-sell-rare">희귀 포함 ' + (state.bulkSellRare ? 'ON' : 'OFF') + '</button></span></div>';
  } else if (sub === 'equip' || sub === 'books') {
    const wearers = partyComps().filter(Boolean);
    if (!wearers.some(c => c.id === state.bagWearer)) state.bagWearer = 'karina';
    html += '<div class="v5633-bagsub">' + wearers.map(x => '<button class="v5633-chip' + (x.id === (w ? w.id : '') ? ' on' : '') + '" type="button" data-v5633-wearer="' + v5633Esc(x.id) + '">' + (x.id === 'karina' ? '★ ' : '') + v5633Esc(x.name) + '</button>').join('') +
      (sub === 'equip' ? '<span class="v5633-hint" style="margin-left:6px">착용 <b>' + Object.values(equipMapOf(w ? w.id : 'karina') || {}).filter(Boolean).length + '</b>/10 · 빈 슬롯 <b>' + (GEAR_SLOT_KEYS.filter(sl => !(equipMapOf(w ? w.id : 'karina') || {})[sl]).map(sl => GEAR_SLOTS[sl].name).join(' · ') || '없음') + '</b></span>' : '<span class="v5633-hint" style="margin-left:6px">학습 대상 <b>' + v5633Esc(w ? w.name : '-') + '</b> (' + v5633Esc(w ? (v5631ClassOf(w) || '-') : '-') + ')</span>') + '</div>';
  } else if (sub === 'enhance') html += '<div class="v5633-bagsub"><span class="v5633-hint">안전 구간(무기 <b>+5</b> · 방어구 <b>+3</b> · 장신구 <b>+1</b>) 100% · 초과 시 <b>60% → 35% → 18% → 8%</b> · 실패해도 장비는 유지</span></div>';
  else if (sub === 'reforge') html += '<div class="v5633-bagsub"><span class="v5633-hint">줄 수 — 일반·매직 <b>1</b> · 희귀 <b>2</b> · 영웅 <b>3</b> · 전설 <b>4줄</b> · <span class="hl">세공석 1 + 루멘</span>으로 옵션을 새로 뽑습니다</span></div>';
  else if (sub === 'potion') html += '<div class="v5633-bagsub"><span class="v5633-hint">소모품 — 파티 공용 · <b>자동 복용 AUTO</b> 는 지휘 % 기준 연동 · 쿨타임 <b>0.8초</b></span></div>';
  /* 그리드 + 상세 카드 */
  const cells = v5633GridCells(sub);
  const det = v5633BagSelEntry(sub);
  html += '<div class="v5633-bagwrap"><div class="v5633-bagleft"><div class="v5633-grid" id="v5633BagGrid" data-tab="' + sub + '">' + cells.map(c => v5633SlotHtml(c, sub)).join('') + '</div>' +
    (sub === 'books' ? '<details class="v5633-forget"><summary>📜 망각의 주문서 — 습득한 공용 스킬</summary><div class="v5633-forget-body">' + (w ? v5632ForgetSectionHtml(w) : '') + '</div></details>' : '') +
    '</div><aside class="v5633-detail" id="v5633BagDetail">' + v5633DetailHtml(sub, det) + '</aside></div>';
  if (sub === 'bag' && !cells.some(c => !c.empty)) html += '<div class="empty-note">조건에 맞는 아이템이 없어요.<br>다른 필터를 골라 보세요.</div>';
  sheetBody.innerHTML = html;
  const hint = sub === 'bag' ? ('가방 <b>' + bagTotalN + '/100</b> · ×0 자동 숨김 <b>' + hidden + '</b>종 · 슬롯 탭 → 우측 카드 원탭 <b>[장착·사용] [강화] [세공] [판매]</b>')
    : sub === 'equip' ? ('착용 장비 <b>' + Object.values(equipMapOf(w ? w.id : 'karina') || {}).filter(Boolean).length + '/10</b> · 슬롯 탭 → 카드 <b>[해제]</b> · 가방으로 돌아가면 격자에 그대로 표시')
    : sub === 'potion' ? ('물약 <b>' + v5633PotionEntries().length + '</b>종 · ×0 자동 숨김 · 카드 <b>[사용]</b> 원탭 · 쿨타임 0.8초')
    : sub === 'enhance' ? ('강화 <b>+0 → +' + ENH_MAX + '</b> · 실패해도 장비 유지 · 주문서 <b>' + (((save.scrolls || {}).weapon || 0) + ((save.scrolls || {}).armor || 0)) + '</b>장 · 루멘 <b>' + v5633Fmt(save.lumen) + '</b>')
    : sub === 'reforge' ? ('세공석 <b>' + (save.stones || 0) + '</b>개 · 루멘 <b>' + v5633Fmt(save.lumen) + '</b> · 옵션은 장비 능력치·전투력에 즉시 반영')
    : ('스킬북 <b>' + v5633BookEntries().length + '</b>종 · 1권 사용 = 영구 습득 · ×0 자동 숨김');
  sheetFoot.innerHTML = '<span class="hud-sub">' + hint + '</span><button class="btn primary" type="button" data-act="close">닫기</button>';
}

/* ── 5) 원탭 액션 ── */
function v5633SellEntry(e) {
  if (!e) return false;
  if (e.kind === 'gear') {
    if (e.worn) { try { toast('착용 중인 장비는 먼저 해제해야 팝니다', ''); } catch (x) {} return false; }
    const price = gearSellPrice(e.it);
    const before = (save.inv || []).length;
    save.inv = (save.inv || []).filter(x => String(x.id) !== e.uid);
    if ((save.inv || []).length === before) return false;
    save.lumen = (save.lumen || 0) + price; saveNow(); updateHud();
    try { toast(e.it.name + ' 판매 — 루멘 +' + v5633Fmt(price), 'gold'); } catch (x2) {}
    renderSheet(); return true;
  }
  if (e.kind === 'potion') {
    if (((save.pots || {})[e.potKey] || 0) < 1) return false;
    save.pots[e.potKey]--; const price = POTION_PRICE[e.potKey] || 30; save.lumen = (save.lumen || 0) + price; saveNow(); updateHud();
    try { toast(e.name + ' 판매 — 루멘 +' + v5633Fmt(price), 'gold'); } catch (x3) {}
    renderSheet(); return true;
  }
  return false;
}
function v5633BagAction(act, e) {
  const tab = state.bagTab || 'bag';
  if (act === 'noop' || !act) return;
  if (act === 'equip') { if (e && e.kind === 'gear') { const w = v5633BagWearer(); equipItem(e.it.id, w ? w.id : 'karina'); try { renderSheet(); } catch (x) {} } return; }
  if (act === 'unequip') { if (e && e.kind === 'gear') { const w = v5633BagWearer(); unequipItem(w ? w.id : 'karina', e.it.slot); try { renderSheet(); } catch (x) {} } return; }
  if (act === 'enhance') { if (e && e.kind === 'gear') { try { enhanceItem(e.it.id); } catch (x) {} try { renderSheet(); } catch (x2) {} } return; }
  if (act === 'reforge') { if (e && e.kind === 'gear') { try { reforgeItem(e.it.id); } catch (x) {} try { renderSheet(); } catch (x2) {} } return; }
  if (act === 'sell') { v5633SellEntry(e); return; }
  if (act === 'use-potion') { if (e && e.kind === 'potion') { try { usePotion(e.potKey); } catch (x) {} try { renderSheet(); } catch (x2) {} } return; }
  if (act === 'learn-book') {
    if (e && e.kind === 'book' && e.sk) {
      const c = v5633BagWearer(); if (!c) return;
      const r = v5631Learn(c, e.sk.bookId);
      if (r && r.ok) { try { V5631_UI.sel = r.skillId || V5631_UI.sel; } catch (x) {} }
      try { v5631AfterLearn(); } catch (x2) {} renderSheet(); return;
    }
    return;
  }
  if (act === 'goto-enhance') { state.bagTab = 'enhance'; if (e && e.kind === 'gear') V5633_BAG.sel.enhance = e.uid; try { renderSheet(); } catch (x) {} return; }
  if (act === 'goto-reforge') { state.bagTab = 'reforge'; if (e && e.kind === 'gear') V5633_BAG.sel.reforge = e.uid; try { renderSheet(); } catch (x) {} return; }
}
/* 클릭 처리 — document 캡처 (기존 data-act 핸들러와 분리된 data-v5633-*) */
document.addEventListener('click', function (ev) {
  try {
    const tg = ev.target; if (!tg || !tg.closest) return;
    const chip = tg.closest('[data-v5633-cat]');
    if (chip) { V5633_BAG.cat = chip.dataset.v5633Cat || 'all'; const st = sheetBody.scrollTop; renderSheet(); try { sheetBody.scrollTop = st; } catch (e) {} return; }
    const wr = tg.closest('[data-v5633-wearer]');
    if (wr) { state.bagWearer = wr.dataset.v5633Wearer || 'karina'; const st2 = sheetBody.scrollTop; renderSheet(); try { sheetBody.scrollTop = st2; } catch (e2) {} return; }
    const cell = tg.closest('[data-v5633-sel]');
    if (cell) { const tb = state.bagTab || 'bag'; V5633_BAG.sel[tb] = cell.dataset.v5633Sel; const st3 = sheetBody.scrollTop; renderSheet(); try { sheetBody.scrollTop = st3; } catch (e3) {} return; }
    const act = tg.closest('[data-v5633-act]');
    if (act) { const tb2 = state.bagTab || 'bag'; const ent = v5633BagSelEntry(tb2); v5633BagAction(act.dataset.v5633Act, ent); return; }
  } catch (e) {}
}, true);

/* renderBagSheet 전면 교체 + 시트 모드 클래스 토글 */
var _v5633OrigRenderSheet = renderSheet;
renderSheet = function () {
  try { const shEl = sheetModal.querySelector('.sheet'); if (shEl) shEl.classList.toggle('v5633-bag-mode', state.sheet === 'bag'); } catch (e) {}
  return _v5633OrigRenderSheet.apply(this, arguments);
};
renderBagSheet = function () {
  try { return v5633RenderBagSheet(); }
  catch (e) { try { window.__errors && window.__errors.push('v5633bag:' + (e && e.message)); } catch (e2) {} return _v5631OrigRenderBagSheet.apply(this, arguments); }
};

/* CSS — 시제품 48/48 PASS 스타일 이식 (모든 클래스 v5633- 접두) */
(function () { try {
  const st = document.createElement('style'); st.id = 'v5633BagCss';
  st.textContent = [
    '.sheet.v5633-bag-mode{max-width:1000px;padding:8px 10px 8px;height:calc(100vh - 8px);max-height:calc(100vh - 8px)}',
    '.sheet.v5633-bag-mode .sheet-body{overflow-y:auto;overflow-x:hidden;gap:0;padding-bottom:2px}',
    '.sheet.v5633-bag-mode .sheet-tabs{gap:5px}',
    '.v5633-tabbtn{height:34px;padding:0 12px;font-size:12px;display:inline-flex;align-items:center;gap:5px;border-radius:10px}',
    '.v5633-tabbtn svg{width:14px;height:14px;stroke:currentColor;fill:none;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}',
    '.v5633-bagmeta{display:flex;align-items:center;justify-content:space-between;gap:8px;height:22px;margin-top:2px;font-size:11px;color:#cbbf9f;flex:0 0 auto}',
    '.v5633-bagmeta b{color:#ffe9a8;font-weight:800;font-family:"JetBrains Mono",ui-monospace,monospace;font-size:11px}',
    '.v5633-bagmeta .left,.v5633-bagmeta .right{display:flex;align-items:center;gap:6px;white-space:nowrap;min-width:0}',
    '.v5633-mi{width:14px;height:14px;display:inline-block;flex:0 0 auto}.v5633-mi svg{width:14px;height:14px;stroke:#e6c877;fill:none;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round;display:block}',
    '.v5633-mnote{margin-left:4px;padding:1px 7px;border-radius:999px;border:1px solid rgba(200,155,60,.32);background:rgba(15,20,22,.7);color:#cbbf9f;font-size:10px;font-weight:700}',
    '.v5633-cur{display:inline-flex;align-items:center;gap:4px}.v5633-cur .v5633-ic{width:14px;height:14px}',
    '.v5633-bagsub{display:flex;align-items:center;height:30px;margin-top:3px;gap:4px;flex:0 0 auto;overflow:hidden}',
    '.v5633-bagsub .v5633-hint{font-size:11px;color:#9fb0a6;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.v5633-bagsub .v5633-hint b{color:#ffe9a8}.v5633-bagsub .v5633-hint .hl{color:#8ff5d6}',
    '.v5633-chip{flex:0 0 auto;height:26px;padding:0 10px;border-radius:999px;border:1px solid rgba(200,155,60,.34);background:rgba(15,20,22,.82);color:#cbbf9f;font:inherit;font-size:11px;font-weight:800;cursor:pointer;white-space:nowrap;display:inline-flex;align-items:center;gap:4px;-webkit-tap-highlight-color:transparent}',
    '.v5633-chip .n{font-family:"JetBrains Mono",ui-monospace,monospace;font-size:10px;opacity:.85}',
    '.v5633-chip.on{background:linear-gradient(180deg,#5a4418,#2f2410);color:#ffe9a8;border-color:#f2ce6e}',
    '.v5633-chip.act{border-color:rgba(143,245,214,.34);color:#a9cfc2}.v5633-chip.act.dim{opacity:.55}',
    '.v5633-bagacts{margin-left:auto;display:inline-flex;gap:4px;align-items:center}',
    '.v5633-bagwrap{display:flex;gap:14px;align-items:flex-start;margin-top:4px;min-height:0}',
    '.v5633-bagleft{flex:0 0 484px;min-width:0}',
    '.v5633-grid{display:grid;grid-template-columns:repeat(7,64px);grid-auto-rows:64px;gap:6px;align-content:start}',
    '.v5633-slot{position:relative;width:64px;height:64px;border-radius:11px;cursor:pointer;overflow:hidden;border:1.5px solid var(--rc,#6a675c);background:linear-gradient(180deg,rgba(23,31,35,.97),rgba(8,12,14,.99));box-shadow:inset 0 1px 0 rgba(255,255,255,.05),0 2px 8px rgba(0,0,0,.45);display:flex;align-items:center;justify-content:center;-webkit-tap-highlight-color:transparent}',
    '.v5633-slot::before{content:"";position:absolute;inset:0;pointer-events:none;border-radius:9px;background:radial-gradient(120% 72% at 50% 102%,rgba(255,255,255,.05),transparent 72%)}',
    '.v5633-slot:active{transform:scale(.955)}',
    '.v5633-slot .v5633-ic{position:relative;z-index:1;width:53px;height:53px;border-radius:7px;overflow:hidden;display:block}',
    '.v5633-slot.r-epic{box-shadow:inset 0 1px 0 rgba(255,255,255,.06),inset 0 0 14px -6px var(--rc),0 0 12px -5px rgba(255,77,87,.75),0 2px 8px rgba(0,0,0,.45)}',
    '.v5633-slot.r-legend{box-shadow:inset 0 1px 0 rgba(255,255,255,.06),inset 0 0 14px -6px var(--rc),0 0 13px -4px rgba(192,124,255,.8),0 2px 8px rgba(0,0,0,.45)}',
    '.v5633-slot.sel{border-color:#ffe9a8;z-index:3;box-shadow:0 0 0 2px rgba(242,206,110,.95),0 0 20px -2px rgba(242,206,110,.62),inset 0 0 14px -6px rgba(242,206,110,.55)}',
    '.v5633-slot.empty{cursor:default;border:1px dashed rgba(190,170,120,.17);background:rgba(8,12,13,.5);box-shadow:inset 0 0 18px rgba(0,0,0,.4)}.v5633-slot.empty::before{display:none}',
    '.v5633-slot.empty .sil{position:absolute;inset:9px;opacity:.16;filter:grayscale(1);display:block}.v5633-slot.empty .sil .v845-ic{width:100%;height:100%}',
    '.v5633-slot .cap{position:absolute;left:0;right:0;bottom:0;height:17px;line-height:15px;text-align:center;z-index:2;font-size:8.5px;font-weight:800;letter-spacing:.02em;color:#d8c8a5;background:linear-gradient(180deg,rgba(4,7,8,0),rgba(4,7,8,.9) 46%)}',
    '.v5633-slot.empty .cap{color:#8b8676}',
    '.v5633-slot .badge{position:absolute;z-index:4;font-family:"JetBrains Mono",ui-monospace,monospace;font-weight:900;line-height:1;letter-spacing:-.03em;border-radius:5px;white-space:nowrap}',
    '.v5633-slot .b-enh{left:3px;top:3px;font-size:10.5px;padding:2px 4px;color:#ffe9a8;background:rgba(6,9,10,.84);border:1px solid rgba(242,206,110,.62);text-shadow:0 0 7px rgba(255,210,90,.55)}',
    '.v5633-slot .b-cnt{right:3px;bottom:3px;font-size:10.5px;padding:2px 4px;color:#fff3c4;background:rgba(6,9,10,.86);border:1px solid rgba(200,155,60,.5)}',
    '.v5633-slot .b-eq{right:4px;top:4px;width:8px;height:8px;border-radius:50%;padding:0;background:linear-gradient(180deg,#ffe9a8,#c79a3e);border:1px solid #2a1f0b;box-shadow:0 0 6px rgba(242,206,110,.85)}',
    '.v5633-ic-img{display:block;width:100%;height:100%;object-fit:cover}',
    '.v5633-ic-legacy{display:flex;width:100%;height:100%;align-items:center;justify-content:center;font-size:15px;font-weight:900;color:#ffe9a8;background:linear-gradient(180deg,#2a2415,#14110a)}',
    '.v5633-detail{flex:1 1 auto;min-width:0;min-height:480px;padding:11px 13px 11px;border-radius:14px;border:1px solid rgba(200,155,60,.36);background:linear-gradient(180deg,rgba(17,26,28,.9),rgba(7,11,13,.95));box-shadow:inset 0 1px 0 rgba(255,230,160,.08),0 10px 26px rgba(0,0,0,.35);display:flex;flex-direction:column;overflow:hidden}',
    '.v5633-dempty{padding:14px;color:#8fa39a;font-size:12px}',
    '.v5633-d-head{display:flex;gap:11px;align-items:center;flex:0 0 auto}',
    '.v5633-d-frame{position:relative;flex:0 0 80px;width:80px;height:80px;padding:5px;border-radius:13px;overflow:hidden;border:1.5px solid var(--rc,#6a675c);background:linear-gradient(180deg,rgba(23,31,35,.97),rgba(8,12,14,.99));box-shadow:inset 0 1px 0 rgba(255,255,255,.06),0 0 16px -5px var(--rc,#000),0 2px 10px rgba(0,0,0,.5)}',
    '.v5633-d-frame .v5633-ic{position:relative;z-index:1;width:100%;height:100%;border-radius:8px;overflow:hidden;display:block}',
    '.v5633-d-title{flex:1 1 auto;min-width:0;display:flex;flex-direction:column;gap:4px}',
    '.v5633-d-name{font-size:17px;font-weight:900;line-height:1.22;letter-spacing:-.01em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}',
    '.v5633-d-name .enh{font-family:"JetBrains Mono",ui-monospace,monospace;font-weight:900;color:#ffd25a;font-size:17px;margin-left:4px;text-shadow:0 0 10px rgba(255,210,90,.45)}',
    '.v5633-d-tags{display:flex;gap:4px;flex-wrap:wrap;align-items:center}',
    '.v5633-tag{font-size:10.5px;font-weight:800;line-height:1;padding:4px 7px;border-radius:6px;border:1px solid rgba(200,155,60,.32);background:rgba(15,20,22,.72);color:#cbbf9f;white-space:nowrap}',
    '.v5633-tag.grade{color:var(--rc);border-color:var(--rc)}',
    '.v5633-tag.eq{color:#ffe9a8;border-color:rgba(242,206,110,.6);background:rgba(242,206,110,.10)}',
    '.v5633-d-subline{font-size:10.5px;color:#8fa39a;line-height:1.3;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}',
    '.v5633-rule{height:1px;margin:8px 0;flex:0 0 auto;background:linear-gradient(90deg,rgba(242,206,110,.44),rgba(242,206,110,.10) 60%,transparent)}',
    '.v5633-sec{flex:0 0 auto;display:flex;flex-direction:column;gap:4px;margin-bottom:7px}',
    '.v5633-sec-lbl{font-size:10px;font-weight:900;letter-spacing:.12em;color:#c9a85c;display:flex;align-items:center;gap:6px;line-height:1}',
    '.v5633-sec-lbl::before{content:"";width:4px;height:4px;transform:rotate(45deg);background:#c9a85c;flex:none}',
    '.v5633-sec-lbl .r{margin-left:auto;letter-spacing:0;color:#9fb0a6;font-weight:700;font-size:10px}',
    '.v5633-stats{display:grid;grid-template-columns:1fr 1fr;column-gap:12px;row-gap:0}',
    '.v5633-st{display:flex;justify-content:space-between;align-items:baseline;font-size:11.5px;padding:2px 0;border-bottom:1px dotted rgba(200,155,60,.14);min-width:0}',
    '.v5633-st .k{color:#9fb0a6;white-space:nowrap}.v5633-st .v{color:#ffe9a8;font-weight:800;font-family:"JetBrains Mono",ui-monospace,monospace;font-size:11px;letter-spacing:-.02em;white-space:nowrap}',
    '.v5633-st.wide{grid-column:1 / -1}',
    '.v5633-opts{display:flex;flex-wrap:wrap;gap:4px}',
    '.v5633-opts .opt-chip{font-size:11px;font-weight:800;line-height:1;padding:4px 7px;border-radius:6px;border:1px solid rgba(200,155,60,.4);background:rgba(15,20,22,.6);white-space:nowrap;letter-spacing:-.01em}',
    '.v5633-opt.none{font-size:11px;color:#9fb0a6;border:1px dashed rgba(200,155,60,.4);border-radius:6px;padding:4px 7px}',
    '.v5633-desc{font-size:12px;line-height:1.45;color:#b9c6bd;letter-spacing:-.01em}',
    '.v5633-ctx{flex:0 0 auto;border-radius:11px;padding:7px 10px 8px;margin-bottom:8px;display:flex;flex-direction:column;gap:5px;border:1px solid rgba(200,155,60,.30);background:linear-gradient(180deg,rgba(34,27,11,.6),rgba(10,13,12,.7));box-shadow:inset 0 1px 0 rgba(255,230,160,.08)}',
    '.v5633-ctx-t{display:flex;justify-content:space-between;align-items:baseline;gap:8px}',
    '.v5633-ctx-t .l{font-size:11.5px;font-weight:900;color:#ffe9a8;letter-spacing:-.01em;white-space:nowrap}.v5633-ctx-t .l b{color:#ffd25a;font-family:"JetBrains Mono",ui-monospace,monospace;font-weight:900}',
    '.v5633-ctx-t .r{font-size:11.5px;font-weight:800;color:#9fb0a6;white-space:nowrap}.v5633-ctx-t .r b{font-family:"JetBrains Mono",ui-monospace,monospace;font-size:14px;font-weight:900;color:#ffe9a8}',
    '.v5633-ctx-t .r b.hot{color:#ffd25a;text-shadow:0 0 10px rgba(255,210,90,.5)}.v5633-ctx-t .r b.safe{color:#8ff5d6}',
    '.v5633-pips{display:flex;gap:3px;align-items:center;height:8px}',
    '.v5633-pip{flex:1 1 0;height:5px;border-radius:2px;background:rgba(255,255,255,.08)}',
    '.v5633-pip.on{background:linear-gradient(180deg,#ffe9a8,#c79a3e);box-shadow:0 0 8px -2px rgba(242,206,110,.7)}',
    '.v5633-pip.on.dz{background:linear-gradient(180deg,#ff9a7a,#c9542e)}.v5633-pip.nx{background:rgba(242,206,110,.22);box-shadow:inset 0 0 0 1px rgba(242,206,110,.85)}',
    '.v5633-pip-lbl{display:flex;justify-content:space-between;font-size:9.5px;color:#8fa39a;line-height:1}.v5633-pip-lbl b{color:#d8c8a5;font-weight:700}',
    '.v5633-cost{display:flex;justify-content:space-between;align-items:baseline;font-size:11.5px;line-height:1.35}',
    '.v5633-cost .n{color:#d8c8a5;white-space:nowrap}.v5633-cost .n b{color:#ffe9a8;font-weight:800;font-family:"JetBrains Mono",ui-monospace,monospace;font-size:11px}',
    '.v5633-cost .h{font-size:10.5px;color:#9fb0a6;white-space:nowrap;font-family:"JetBrains Mono",ui-monospace,monospace}.v5633-cost .h.ok{color:#8ff5d6}.v5633-cost .h.no{color:#ff7a6e}',
    '.v5633-ctx-note{font-size:10px;line-height:1.4;color:#9fb0a6}.v5633-ctx-note b{color:#ffd88a;font-weight:800}',
    '.v5633-cmp{display:flex;flex-direction:column;gap:1px}',
    '.v5633-cmp-row{display:grid;grid-template-columns:64px 1fr 56px;align-items:baseline;font-size:11px;line-height:17px;border-bottom:1px dotted rgba(200,155,60,.13)}',
    '.v5633-cmp-row:last-child{border-bottom:0}',
    '.v5633-cmp-row .k{color:#9fb0a6}.v5633-cmp-row .v{color:#fff3c4;font-family:"JetBrains Mono",ui-monospace,monospace;font-weight:800;font-size:10.5px;white-space:nowrap}.v5633-cmp-row .v i{font-style:normal;color:#8b8676;margin:0 4px}',
    '.v5633-cmp-row .d{text-align:right;font-family:"JetBrains Mono",ui-monospace,monospace;font-weight:900;font-size:10.5px;white-space:nowrap}',
    '.v5633-cmp-row .d.up{color:#8ff5c8}.v5633-cmp-row .d.dn{color:#ff8f7e}.v5633-cmp-row .d.eq{color:#8b8676}',
    '.v5633-tierbar{display:flex;height:7px;border-radius:4px;overflow:hidden;gap:2px}.v5633-tierbar i{display:block;height:100%;border-radius:2px}',
    '.v5633-tierbar .t1{background:linear-gradient(180deg,#ffe9a8,#c79a3e)}.v5633-tierbar .t2{background:linear-gradient(180deg,#a9d2ff,#4d86c8)}.v5633-tierbar .t3{background:linear-gradient(180deg,#9be8c0,#3c9a78)}',
    '.v5633-tierlbl{display:flex;justify-content:space-between;font-size:9.5px;line-height:1}.v5633-tierlbl .t1{color:#ffe08a}.v5633-tierlbl .t2{color:#9fd0ff}.v5633-tierlbl .t3{color:#9be8c0}',
    '.v5633-d-btns{margin-top:auto;flex:0 0 auto;display:flex;flex-direction:column;gap:6px}',
    '.v5633-btn{height:34px;padding:0 10px;border-radius:10px;border:1px solid rgba(200,155,60,.42);background:rgba(15,20,22,.86);color:#e9dfc8;font:inherit;font-size:12.5px;font-weight:800;cursor:pointer;white-space:nowrap;display:inline-flex;align-items:center;justify-content:center;gap:5px;-webkit-tap-highlight-color:transparent}',
    '.v5633-btn.primary{background:linear-gradient(180deg,rgba(78,60,22,.95),rgba(40,31,13,.95));border-color:#f2ce6e;color:#ffe9a8;box-shadow:0 0 16px -5px rgba(242,206,110,.8),inset 0 1px 0 rgba(255,235,170,.22)}',
    '.v5633-btn.big{height:42px;font-size:14px;font-weight:900;letter-spacing:.01em}',
    '.v5633-btn.off{opacity:.42;cursor:default;box-shadow:none}',
    '.v5633-btn-row{display:flex;gap:6px}.v5633-btn-row .v5633-btn{flex:1 1 0}',
    '.v5633-forget{margin-top:6px;border:1px solid rgba(200,155,60,.25);border-radius:10px;padding:5px 8px;font-size:11px;color:#cbbf9f;background:rgba(10,14,16,.7)}',
    '.v5633-forget summary{cursor:pointer;font-weight:800;color:#d8b88a}',
    '.v5633-forget-body{margin-top:4px;max-height:170px;overflow:auto}',
    '@media (max-height:600px){.v5633-grid{grid-template-columns:repeat(7,54px);grid-auto-rows:54px;gap:5px}.v5633-slot{width:54px;height:54px}.v5633-slot .v5633-ic{width:44px;height:44px}.v5633-bagleft{flex-basis:412px}.v5633-detail{min-height:360px}}',
  ].join('\n');
  document.head.appendChild(st);
} catch (e) {} })();
/* ═════════════ v5.6.33 통합 모듈 C 끝 ═════════════ */
'''

APIC = r'''
/* ═════════════ v5.6.33 통합 모듈 C — 검증 API (bag) ═════════════ */
(function () {
  function attach() {
    try {
      const A = window.__JIU3D__; if (!A) return;
      A.v5633 = Object.assign(A.v5633 || {}, {
        openBag: (tab) => { if (tab) state.bagTab = tab; V5633_BAG.cat = V5633_BAG.cat || 'all'; state.sheet = null; openSheet('bag'); return state.sheet; },
        bagSetTab: (tab) => { state.bagTab = tab; renderSheet(); try { sheetBody.scrollTop = 0; } catch (e) {} return state.bagTab; },
        bagSetCat: (cat) => { V5633_BAG.cat = cat || 'all'; renderSheet(); return V5633_BAG.cat; },
        bagSelect: (uid) => { const tb = state.bagTab || 'bag'; V5633_BAG.sel[tb] = uid; renderSheet(); return V5633_BAG.sel[tb]; },
        bagAct: (act) => { const tb = state.bagTab || 'bag'; const e = v5633BagSelEntry(tb); v5633BagAction(act, e); return { act: act, uid: e ? e.uid : null }; },
        bagInfo: () => { const tb = state.bagTab || 'bag'; const e = v5633BagSelEntry(tb); const grid = document.getElementById('v5633BagGrid'); const det = document.getElementById('v5633BagDetail');
          const slots = grid ? Array.from(grid.querySelectorAll('.v5633-slot:not(.empty)')) : [];
          const rectOf = el => { const r = el.getBoundingClientRect(); return { x: +r.x.toFixed(1), y: +r.y.toFixed(1), w: +r.width.toFixed(1), h: +r.height.toFixed(1) }; };
          let overlap = 0; const rs = Array.from(grid ? grid.querySelectorAll('.v5633-slot') : []).map(rectOf);
          for (let i = 0; i < rs.length; i++) for (let j = i + 1; j < rs.length; j++) { const a = rs[i], b = rs[j]; if (Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x) > 0.5 && Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y) > 0.5) overlap++; }
          const cell0 = grid ? grid.querySelector('.v5633-slot:not(.empty)') : null;
          return { sheet: state.sheet, tab: tb, cat: V5633_BAG.cat, css: !!document.getElementById('v5633BagCss'),
            tabs: Array.from(document.querySelectorAll('.v5633-tabbtn')).map(b => ({ id: b.dataset.bagtab, on: b.classList.contains('on'), text: (b.textContent || '').trim() })),
            chips: Array.from(document.querySelectorAll('[data-v5633-cat]')).map(b => ({ cat: b.dataset.v5633Cat, on: b.classList.contains('on'), text: (b.textContent || '').replace(/\s+/g, ' ').trim() })),
            gridCells: grid ? grid.querySelectorAll('.v5633-slot').length : 0, filled: slots.length, cols: grid ? getComputedStyle(grid).gridTemplateColumns.split(' ').length : 0,
            slotSize: cell0 ? rectOf(cell0) : null, slotOverlapPairs: overlap,
            enhBadges: grid ? Array.from(grid.querySelectorAll('.b-enh')).map(x => ({ text: x.textContent, slot: rectOf(x.closest('.v5633-slot')), badge: rectOf(x), left: +(rectOf(x).x - rectOf(x.closest('.v5633-slot')).x).toFixed(1), top: +(rectOf(x).y - rectOf(x.closest('.v5633-slot')).y).toFixed(1) })) : [],
            cntBadges: grid ? Array.from(grid.querySelectorAll('.b-cnt')).map(x => ({ text: x.textContent, right: +(rectOf(x.closest('.v5633-slot')).x + rectOf(x.closest('.v5633-slot')).w - (rectOf(x).x + rectOf(x).w)).toFixed(1), bottom: +(rectOf(x.closest('.v5633-slot')).y + rectOf(x.closest('.v5633-slot')).h - (rectOf(x).y + rectOf(x).h)).toFixed(1) })) : [],
            hasZeroText: grid ? /×0\b/.test(grid.textContent || '') : null,
            gridText: grid ? (grid.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 300) : null,
            selUid: e ? e.uid : null, selName: e ? e.name : null, selRarity: e ? e.rarity : null,
            detailText: det ? (det.textContent || '').replace(/\s+/g, ' ').trim() : null,
            detailOverflow: det ? (det.scrollHeight - det.clientHeight) : null,
            detailBtns: det ? Array.from(det.querySelectorAll('.v5633-btn')).map(b => ({ act: b.dataset.v5633Act, label: b.textContent, off: b.classList.contains('off') })) : [],
            hasHiddenSample: det ? /태초의 성약/.test(det.textContent || '') : null,
            lumen: save ? save.lumen : null, stones: save ? save.stones : null, scrolls: save ? Object.assign({}, save.scrolls) : null, pots: save ? Object.assign({}, save.pots) : null,
            sheetRect: (() => { const sh = sheetModal.querySelector('.sheet'); return sh ? rectOf(sh) : null; })() };
        },
      });
    } catch (e) { try { window.__errors && window.__errors.push('v5633apiC:' + (e && e.message)); } catch (e2) {} }
  }
  setTimeout(attach, 0);
})();
/* ═════════════ v5.6.33 통합 모듈 C API 끝 ═════════════ */
'''
rep('insert module C',
    "/* ═════════════ v5.6.32 통합 모듈 — 검증 API (window.__JIU3D__.v5632) ═════════════ */",
    MODULE + "\n/* ═════════════ v5.6.32 통합 모듈 — 검증 API (window.__JIU3D__.v5632) ═════════════ */")
rep('insert API v5633 C',
    "/* ═════════════ v5.6.33 통합 모듈 B API 끝 ═════════════ */\n\nboot();",
    "/* ═════════════ v5.6.33 통합 모듈 B API 끝 ═════════════ */\n" + APIC + "\nboot();")

open(SRC, 'w', encoding='utf-8').write(s)
print('patch C OK — bytes', len(s.encode('utf-8')))
