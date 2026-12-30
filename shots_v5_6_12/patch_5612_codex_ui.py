#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《JIU ONLINE》 3D v5.6.12 — 도감 UI: 정수 1/5/10/50 4단계 마일스톤 진행·달성·보상 표시 (codex_ui_core.js)"""
import io
ROOT = '/workspace/work/jiu-3d-test-ghpages'
P = f'{ROOT}/assets/codex_ui_core.js'
src = io.open(P, encoding='utf-8').read()
LOG = []

def rep(old, new, n=1, tag=''):
    global src
    c = src.count(old)
    if c != n:
        raise SystemExit('ANCHOR %d != %d :: %s :: %r' % (c, n, tag, old[:140]))
    src = src.replace(old, new); LOG.append(tag)

# ── A. normalizeMilestones 헬퍼 추가 ──
rep('''  function normalizeBonus(b) {
    var out = {};
    if (!b || typeof b !== 'object') return out;
    Object.keys(b).forEach(function (k) {
      var kk = String(k).toUpperCase();
      if (kk === 'DEF' || kk === 'ARMOR') kk = 'AC';
      if (kk === 'POWER' || kk === 'CP') return;
      var v = Number(b[k]);
      if (isFinite(v) && v !== 0) out[kk] = Math.round(v);
    });
    return out;
  }''',
'''  function normalizeBonus(b) {
    var out = {};
    if (!b || typeof b !== 'object') return out;
    Object.keys(b).forEach(function (k) {
      var kk = String(k).toUpperCase();
      if (kk === 'DEF' || kk === 'ARMOR') kk = 'AC';
      if (kk === 'POWER' || kk === 'CP') return;
      var v = Number(b[k]);
      if (isFinite(v) && v !== 0) out[kk] = Math.round(v);
    });
    return out;
  }
  /* v5.6.12 (#62923·#62958): 정수 4단계 마일스톤 1 · 5 · 10 · 50 */
  var MILESTONES = [1, 5, 10, 50];
  function normalizeMilestones(ms, total) {
    var t = Math.max(0, toInt(total, 0));
    if (Array.isArray(ms) && ms.length) {
      return ms.map(function (x, i) {
        var n = Math.max(1, toInt(x && x.n, MILESTONES[i] || 1));
        return { step: i, n: n, bonus: normalizeBonus(x && x.bonus), reached: !!(x && x.reached), claimed: !!(x && x.claimed) };
      });
    }
    return MILESTONES.map(function (n, i) { return { step: i, n: n, bonus: {}, reached: t >= n, claimed: false }; });
  }''', 1, 'ui:normalizeMilestones')

# ── B. normalizeMonster — total/milestones 유지 · dropPct 소수 유지 ──
rep('''  function normalizeMonster(m) {
    m = m || {};
    var rank = normalizeRank(m.rank != null ? m.rank : m.grade);
    var rk = RANK[rank];
    var target = Math.max(1, toInt(m.target != null ? m.target : m.registerGoal, 1));
    var registered = Math.max(0, Math.min(target, toInt(m.registered, 0)));
    var owned = Math.max(0, toInt(m.owned, 0));
    var claimed = !!m.claimed;
    var discovered = (m.discovered != null) ? !!m.discovered : (registered > 0 || owned > 0 || claimed || toInt(m.kills, 0) > 0);
    var dropPct = Math.max(0, toInt(m.dropPct != null ? m.dropPct : m.drop_rate, 0));
    var expd = Math.max(0, toInt(m.expedDropPct != null ? m.expedDropPct : m.exped_drop_rate, Math.round(dropPct * 0.5)));
    var regionId = normalizeRegion(m.region != null ? m.region : (m.region_key != null ? m.region_key : m.zone));
    return {
      id: String(m.id != null ? m.id : (m.monsterId || m.monster_id || '')),
      name: String(m.name || m.monster_name || m.id || '???'),
      rank: rank, rankName: String(m.rankName || m.rank_name || rk.name), rankColor: rk.color,
      region: regionId,
      group: GROUP_IDS.indexOf(m.group) >= 0 ? m.group : (REGIONS[regionId] ? REGIONS[regionId].group : 'gboss'),
      spawn: String(m.spawn || m.region_name || ''),
      expedition: (m.expedition != null) ? !!m.expedition : true,
      icon: iconOf(String(m.icon || m.icon_key || 'generic')),
      essenceName: String(m.essenceName || m.essence_name || m.tokenName || '정수'),
      lore: String(m.lore || m.lore_1line || ''),
      target: target, registered: registered, owned: owned, claimed: claimed, discovered: discovered,
      kills: Math.max(0, toInt(m.kills, 0)),
      dropPct: dropPct, expedDropPct: expd,
      bonus: normalizeBonus(m.bonus || m.bonus_stat)
    };
  }''',
'''  function normalizeMonster(m) {
    m = m || {};
    var rank = normalizeRank(m.rank != null ? m.rank : m.grade);
    var rk = RANK[rank];
    var target = Math.max(1, toInt(m.target != null ? m.target : m.registerGoal, 50));
    var registered = Math.max(0, Math.min(target, toInt(m.registered, 0)));
    var total = Math.max(registered, toInt(m.total, registered));
    var owned = Math.max(0, toInt(m.owned, 0));
    var milestones = normalizeMilestones(m.milestones, total);
    var claimedAny = milestones.some(function (x) { return x.claimed; }) || !!m.claimed;
    var claimable = milestones.some(function (x) { return x.reached && !x.claimed; });
    var claimedCount = milestones.filter(function (x) { return x.claimed; }).length;
    var reachedCount = milestones.filter(function (x) { return x.reached; }).length;
    var discovered = (m.discovered != null) ? !!m.discovered : (total > 0 || owned > 0 || claimedAny || toInt(m.kills, 0) > 0);
    var dropRaw = (m.dropPct != null ? m.dropPct : m.drop_rate);
    var dropPct = (dropRaw != null && isFinite(Number(dropRaw))) ? Math.max(0, Number(dropRaw)) : 0;
    var expRaw = (m.expedDropPct != null ? m.expedDropPct : m.exped_drop_rate);
    var expd = (expRaw != null && isFinite(Number(expRaw))) ? Math.max(0, Number(expRaw)) : Math.round(dropPct * 5) / 10;
    var regionId = normalizeRegion(m.region != null ? m.region : (m.region_key != null ? m.region_key : m.zone));
    return {
      id: String(m.id != null ? m.id : (m.monsterId || m.monster_id || '')),
      name: String(m.name || m.monster_name || m.id || '???'),
      rank: rank, rankName: String(m.rankName || m.rank_name || rk.name), rankColor: rk.color,
      region: regionId,
      group: GROUP_IDS.indexOf(m.group) >= 0 ? m.group : (REGIONS[regionId] ? REGIONS[regionId].group : 'gboss'),
      spawn: String(m.spawn || m.region_name || ''),
      expedition: (m.expedition != null) ? !!m.expedition : true,
      icon: iconOf(String(m.icon || m.icon_key || 'generic')),
      essenceName: String(m.essenceName || m.essence_name || m.tokenName || '정수'),
      lore: String(m.lore || m.lore_1line || ''),
      target: target, registered: registered, total: total, owned: owned, claimed: claimedAny, discovered: discovered,
      milestones: milestones, claimable: claimable, claimedCount: claimedCount, reachedCount: reachedCount,
      kills: Math.max(0, toInt(m.kills, 0)),
      dropPct: dropPct, expedDropPct: expd,
      bonus: normalizeBonus((milestones[0] && milestones[0].bonus) || m.bonus || m.bonus_stat)
    };
  }''', 1, 'ui:normalizeMonster')

# ── C. computeSummary — 4단계 마일스톤 기준 ──
rep('''  function computeSummary(list) {
    var total = list.length, completed = 0, discovered = 0, claimable = 0, ready = 0, claimed = 0;
    var bonus = { STR: 0, ATK: 0, HP: 0, AC: 0 };
    for (var i = 0; i < list.length; i++) {
      var m = list[i];
      if (m.registered >= m.target) completed++;
      if (m.discovered) discovered++;
      if (m.registered >= m.target && !m.claimed) claimable++;
      if (m.owned > 0 && m.registered < m.target) ready++;
      if (m.claimed) {
        claimed++;
        STAT_KEYS.forEach(function (k) { if (m.bonus[k]) bonus[k] = (bonus[k] || 0) + Number(m.bonus[k]); });
      }
    }
    return { total: total, completed: completed, discovered: discovered, claimable: claimable, ready: ready, claimed: claimed, bonus: bonus, power: powerOf(bonus) };
  }''',
'''  function computeSummary(list) {
    var total = list.length, completed = 0, discovered = 0, claimable = 0, ready = 0, claimed = 0;
    var bonus = { STR: 0, ATK: 0, HP: 0, AC: 0 };
    for (var i = 0; i < list.length; i++) {
      var m = list[i];
      var ms = m.milestones || [];
      if (ms.length && ms.every(function (x) { return x.reached; })) completed++;
      if (m.discovered) discovered++;
      ms.forEach(function (x) {
        if (x.reached && !x.claimed) claimable++;
        if (x.claimed) {
          claimed++;
          STAT_KEYS.forEach(function (k) { if (x.bonus[k]) bonus[k] = (bonus[k] || 0) + Number(x.bonus[k]); });
        }
      });
      if (m.owned > 0 && ms.some(function (x) { return !x.reached; })) ready++;
    }
    return { total: total, completed: completed, discovered: discovered, claimable: claimable, ready: ready, claimed: claimed, bonus: bonus, power: powerOf(bonus) };
  }''', 1, 'ui:computeSummary')

# ── D. filtered ──
rep('''    function filtered(list) {
      return list.filter(function (m) {
        if (!inRegion(m)) return false;
        if (state.tab === 'ready') return m.owned > 0 && m.registered < m.target;
        if (state.tab === 'reward') return m.registered >= m.target;
        return true;
      });
    }''',
'''    function filtered(list) {
      return list.filter(function (m) {
        if (!inRegion(m)) return false;
        var ms = m.milestones || [];
        if (state.tab === 'ready') return m.owned > 0 && ms.some(function (x) { return !x.reached; });
        if (state.tab === 'reward') return ms.some(function (x) { return x.reached && !x.claimed; }) || (m.claimedCount || 0) > 0;
        return true;
      });
    }''', 1, 'ui:filtered')

# ── E. cardHtml ──
a = src.index("    /* ── 카드 ── */\n    function cardHtml(m) {")
b = src.index("    function emptyHtml(title, sub) {")
NEW_CARD = '''    /* ── 카드 — v5.6.12: 정수 4단계 마일스톤 1/5/10/50 미니 표시 ── */
    function cardHtml(m) {
      var ms = (m.milestones && m.milestones.length) ? m.milestones : normalizeMilestones(null, m.total);
      var undisc = !m.discovered;
      var allDone = ms.length > 0 && ms.every(function (x) { return x.claimed; });
      var anyReached = ms.some(function (x) { return x.reached; });
      var claim = ms.some(function (x) { return x.reached && !x.claimed; });
      var ready = !claim && m.owned > 0 && ms.some(function (x) { return !x.reached; });
      var isEmpty = m.discovered && !anyReached && m.owned === 0 && !claim;
      var cls = 'cdx-card';
      if (undisc) cls += ' cdx-is-undisc';
      else if (isEmpty) cls += ' cdx-is-empty';
      if (ready) cls += ' cdx-is-ready';
      if (claim) cls += ' cdx-is-claim';
      if (allDone) cls += ' cdx-is-done';
      if (m.id === state.selectedId) cls += ' cdx-is-sel';

      var badge = '';
      if (ready) badge = '<span class="cdx-card-badge">등록</span>';
      else if (claim) badge = '<span class="cdx-card-badge cdx-card-badge-claim">보상</span>';
      else if (allDone) badge = '<span class="cdx-card-seal" aria-hidden="true"><svg viewBox="0 0 32 32"><use href="#cdx-i-check"/></svg></span>';

      var pct = undisc ? 0 : Math.min(100, Math.max(0, Math.round(m.total / 50 * 100)));
      var name = undisc ? '???' : esc(m.name);
      var msMini = ms.map(function (x) { return '<i class="' + (x.claimed ? 'is-c' : (x.reached ? 'is-r' : '')) + '">' + x.n + '</i>'; }).join('');
      var num = undisc
        ? '<span class="cdx-card-num">미발견</span>'
        : '<span class="cdx-card-num">정수 <b>' + m.total + '</b>/50<span class="cdx-ms-mini" aria-hidden="true">' + msMini + '</span></span>';

      return '<button type="button" class="' + cls + '" style="--cdx-rc:' + m.rankColor + '" data-cdx-card="' + escAttr(m.id) + '" aria-label="' + escAttr(undisc ? '미발견 몬스터' : m.name) + '">' +
        badge +
        '<span class="cdx-card-ico"><svg viewBox="0 0 32 32" aria-hidden="true"><use href="#cdx-i-' + m.icon + '"/></svg></span>' +
        '<span class="cdx-card-name">' + name + '</span>' +
        '<span class="cdx-card-bar"><i style="width:' + pct + '%"></i></span>' +
        num + '</button>';
    }

'''
src = src[:a] + NEW_CARD + src[b:]
LOG.append('ui:cardHtml')

# ── F. renderGrid reward 탭 ──
rep('''          var claimable = items.filter(function (m) { return !m.claimed; });
          var done = items.filter(function (m) { return m.claimed; });
          html += '<div class="cdx-sec-head"><span>수령 대기</span><b>' + claimable.length + '</b></div>';
          html += claimable.length ? '<div class="cdx-grid">' + claimable.map(cardHtml).join('') + '</div>' : '<div class="cdx-sec-note">수령 대기 중인 보상이 없습니다.</div>';
          html += '<div class="cdx-sec-head"><span>수령 완료</span><b>' + done.length + '</b></div>';
          html += done.length ? '<div class="cdx-grid">' + done.map(cardHtml).join('') + '</div>' : '<div class="cdx-sec-note">아직 수령한 보상이 없습니다.</div>';''',
'''          var claimable = items.filter(function (m) { return m.claimable; });
          var done = items.filter(function (m) { return !m.claimable && (m.claimedCount || 0) > 0; });
          html += '<div class="cdx-sec-head"><span>수령 대기</span><b>' + claimable.length + '</b></div>';
          html += claimable.length ? '<div class="cdx-grid">' + claimable.map(cardHtml).join('') + '</div>' : '<div class="cdx-sec-note">수령 대기 중인 보상이 없습니다.</div>';
          html += '<div class="cdx-sec-head"><span>수령 완료</span><b>' + done.length + '</b></div>';
          html += done.length ? '<div class="cdx-grid">' + done.map(cardHtml).join('') + '</div>' : '<div class="cdx-sec-note">아직 수령한 보상이 없습니다.</div>';''', 1, 'ui:grid-reward')
rep("          html = emptyHtml('완성한 도감이 아직 없습니다', '정수를 모아 목표를 채우면 영구 보너스를 받을 수 있습니다');",
    "          html = emptyHtml('수령할 마일스톤 보상이 아직 없습니다', '정수를 모아 1 · 5 · 10 · 50개 단계를 달성하면 영구 보너스를 받을 수 있습니다');", 1, 'ui:grid-reward-empty')

# ── G. sheetHtml 발견 몬스터 블록 교체 ──
g_a = src.index("      var complete = m.registered >= m.target;\n      var pips = '';")
g_b = src.index("    function debugHtml() {")
OLD_G = src[g_a:g_b]
assert 'function debugHtml' not in OLD_G and 'cdx-bonus' in OLD_G and len(OLD_G) > 1200
NEW_G = r'''      var ms = (m.milestones && m.milestones.length) ? m.milestones : normalizeMilestones(null, m.total);
      var claimableMs = ms.filter(function (x) { return x.reached && !x.claimed; });
      var pendingMs = ms.filter(function (x) { return !x.reached; });
      var nextClaim = claimableMs[0] || null;
      var allDone = ms.length > 0 && ms.every(function (x) { return x.claimed; });
      var msHtml = ms.map(function (x, i) {
        var prev = i === 0 ? 0 : ms[i - 1].n;
        var span = Math.max(1, x.n - prev);
        var frac = Math.min(1, Math.max(0, (m.total - prev) / span));
        var st = x.claimed ? 'done' : (x.reached ? 'ready' : 'wait');
        var bchips = '';
        STAT_KEYS.forEach(function (k) { if (x.bonus[k]) bchips += '<span class="cdx-bchip"><i>' + (k === 'AC' ? '-AC' : k) + '</i><b>' + signed(x.bonus[k]) + '</b></span>'; });
        if (!bchips) bchips = '<span class="cdx-bonus-undisc">보너스 없음</span>';
        var stTxt = x.claimed ? '수령 완료' : (x.reached ? '달성 · 수령 가능' : ('앞으로 ' + Math.max(0, x.n - m.total) + '개'));
        var claimBtn = (x.reached && !x.claimed) ? '<button type="button" class="cdx-btn cdx-btn-gold cdx-btn-claim cdx-ms-claim" data-cdx-act="claim" data-cdx-tier="' + i + '">보상 받기</button>' : '';
        return '<div class="cdx-ms-row cdx-ms-' + st + '" data-cdx-ms="' + i + '" data-cdx-ms-n="' + x.n + '">' +
          '<div class="cdx-ms-head"><span class="cdx-ms-n">' + x.n + '개</span><span class="cdx-ms-bar"><i style="width:' + Math.round(frac * 100) + '%"></i></span><span class="cdx-ms-st">' + stTxt + '</span></div>' +
          '<div class="cdx-ms-b">' + bchips + '</div>' + claimBtn +
        '</div>';
      }).join('');

      var actType = 'register', label = '정수 등록', disabled = false, cls = 'cdx-btn cdx-btn-gold', note = '', icon = '', btnTier = '';
      if (nextClaim) {
        actType = 'claim'; label = '보상 받기 (' + nextClaim.n + '개 단계)'; cls = 'cdx-btn cdx-btn-gold cdx-btn-claim'; btnTier = String(nextClaim.step);
        note = nextClaim.n + '개 달성 — 영구 보너스 <b>' + bonusText(nextClaim.bonus) + '</b> 를 받으세요';
      } else if (m.owned > 0 && pendingMs.length) {
        note = '보유 정수 <b>' + m.owned + '</b> · 누적 <b>' + m.total + '</b>/50 — [정수 등록]으로 마일스톤을 채우세요';
      } else if (!pendingMs.length) {
        actType = 'done'; label = allDone ? '마일스톤 완성' : '모두 수령 완료'; disabled = true; cls = 'cdx-btn cdx-btn-done';
        note = '1 · 5 · 10 · 50개 마일스톤을 모두 달성했습니다';
        icon = '<svg viewBox="0 0 32 32" aria-hidden="true"><use href="#cdx-i-check"/></svg>';
      } else {
        disabled = true; cls = 'cdx-btn';
        note = '보유 정수가 없습니다 — 처치·원정으로 모으세요';
      }
      var regBtn = (m.owned > 0 && pendingMs.length) ? '<button type="button" class="cdx-btn cdx-btn-gold" data-cdx-act="register">정수 등록 (' + m.owned + ' 보유)</button>' : '';
      var mainBtn = (actType === 'done')
        ? ('<button type="button" class="' + cls + '" disabled>' + icon + label + '</button>')
        : ('<button type="button" class="' + cls + '" data-cdx-act="' + actType + '"' + (btnTier !== '' ? ' data-cdx-tier="' + btnTier + '"' : '') + (disabled ? ' disabled' : '') + '>' + icon + label + '</button>');

      return '' +
        '<div class="cdx-hero">' +
          '<div class="cdx-hero-ico" style="--cdx-rc:' + rk.color + '"><svg viewBox="0 0 32 32" aria-hidden="true"><use href="#cdx-i-' + m.icon + '"/></svg></div>' +
          '<div class="cdx-hero-txt">' +
            '<div class="cdx-hero-rank" style="color:' + rk.color + '">' + esc(m.rankName || rk.name) + '</div>' +
            '<h2 class="cdx-hero-name">' + esc(m.name) + '</h2>' +
            '<div class="cdx-hero-loc"><svg viewBox="0 0 32 32" aria-hidden="true"><use href="#cdx-i-pin"/></svg><span>' + esc(locName + ' · ' + (m.spawn || '전 지역')) + '</span>' + tag + '</div>' +
          '</div>' +
        '</div>' +
        '<div class="cdx-ess" style="--cdx-rc:' + rk.color + '">' +
          '<div class="cdx-ess-head">' +
            '<span class="cdx-ess-orb"><svg viewBox="0 0 32 32" aria-hidden="true"><use href="#cdx-i-orb"/></svg></span>' +
            '<span class="cdx-ess-name">' + esc(m.essenceName) + '</span>' +
            '<span class="cdx-ess-drop">드롭 <b>' + m.dropPct + '%</b></span>' +
          '</div>' +
          '<p class="cdx-ess-lore">' + esc(m.lore) + '</p>' +
          '<div class="cdx-ess-prog"><div class="cdx-pips" aria-hidden="true">' + ms.map(function (x) { return '<span class="cdx-pip' + (x.reached ? ' cdx-is-on' : '') + '"></span>'; }).join('') + '</div><div class="cdx-ess-count"><b>' + m.total + '</b> / 50</div></div>' +
          '<div class="cdx-ess-meta"><span>처치 <b>' + m.kills + '</b>회</span><span>보유 <b>' + m.owned + '</b></span><span>원정 귀환 <b>' + m.expedDropPct + '%</b></span></div>' +
        '</div>' +
        '<div class="cdx-bonus">' +
          '<div class="cdx-bonus-head"><span>정수 마일스톤 1 · 5 · 10 · 50</span><em>1단계 전투력 <b>+' + powerOf((ms[0] && ms[0].bonus) || m.bonus) + '</b></em></div>' +
          '<div class="cdx-ms-list">' + msHtml + '</div>' +
        '</div>' +
        '<div class="cdx-act">' +
          '<div class="cdx-act-note">' + note + '</div>' +
          '<div class="cdx-act-btns">' + regBtn + mainBtn + '</div>' +
          debugHtml() +
        '</div>';
    }

'''
src = src[:g_a] + NEW_G + src[g_b:]
LOG.append('ui:sheetHtml')

# ── H. doRegister / doClaim / onClick ──
rep('''    function doRegister(id) {
      if (typeof api.register !== 'function') return;
      var res = api.register(id, 1);
      if (!res || res.ok === false) { showToast('등록할 정수가 없습니다'); return; }
      render();
      var list = getList(); var cur = findIn(list, id);
      if (cur) {
        if (cur.registered >= cur.target) showToast('목표 달성 — ' + cur.essenceName + ' · 보상 받기');
        else showToast(cur.essenceName + ' 등록 (' + cur.registered + '/' + cur.target + ')');
        if (typeof api.onEvent === 'function') { try { api.onEvent('register', { id: id, registered: cur.registered, target: cur.target, complete: cur.registered >= cur.target }); } catch (e) {} }
      }
    }
    function doClaim(id) {
      if (typeof api.claim !== 'function') return;
      var res = api.claim(id);
      if (!res || res.ok === false) { showToast('아직 보상을 받을 수 없습니다'); return; }
      render();
      var list = getList(); var cur = findIn(list, id);
      if (cur) {
        showToast('영구 보너스 획득 — ' + bonusText(cur.bonus));
        if (typeof api.onEvent === 'function') { try { api.onEvent('claim', { id: id, bonus: cur.bonus }); } catch (e) {} }
      }
    }''',
'''    function doRegister(id) {
      if (typeof api.register !== 'function') return;
      var res = api.register(id, 1);
      if (!res || res.ok === false) { showToast('등록할 정수가 없습니다'); return; }
      render();
      var list = getList(); var cur = findIn(list, id);
      if (cur) {
        var hit = (cur.milestones || []).filter(function (x) { return x.n === cur.total; })[0];
        var openM = (cur.milestones || []).filter(function (x) { return x.reached && !x.claimed; })[0];
        if (hit) showToast(hit.n + '개 달성 — ' + cur.essenceName + ' · 보상 받기');
        else showToast(cur.essenceName + ' 등록 (' + cur.total + '/50)');
        if (typeof api.onEvent === 'function') { try { api.onEvent('register', { id: id, registered: cur.registered, total: cur.total, target: cur.target, complete: cur.total >= 50, milestone: hit ? hit.n : null, claimable: !!openM }); } catch (e) {} }
      }
    }
    function doClaim(id, tier) {
      if (typeof api.claim !== 'function') return;
      var res = api.claim(id, tier);
      if (!res || res.ok === false) { showToast('아직 보상을 받을 수 없습니다'); return; }
      render();
      var list = getList(); var cur = findIn(list, id);
      if (cur) {
        var b = res.bonus || cur.bonus || {};
        showToast((res.milestone ? (res.milestone + '개 단계 — ') : '') + '영구 보너스 획득 — ' + bonusText(b));
        if (typeof api.onEvent === 'function') { try { api.onEvent('claim', { id: id, bonus: b, step: res.step, milestone: res.milestone }); } catch (e) {} }
      }
    }''', 1, 'ui:doRegister-claim')

rep("      if (act === 'register') { doRegister(state.selectedId); return; }\n      if (act === 'claim') { doClaim(state.selectedId); return; }",
    "      if (act === 'register') { doRegister(state.selectedId); return; }\n      if (act === 'claim') { doClaim(state.selectedId, el.getAttribute('data-cdx-tier')); return; }", 1, 'ui:onClick-tier')

# ── I. apiFromV56 getMasterMonsters ──
rep('''    function getMasterMonsters() {
      var st = (CS && CS.codex && typeof CS.codex.state === 'function') ? (CS.codex.state() || {}) : {};
      var killsMap = st.kills || {}, tokensMap = st.tokens || {}, claimedMap = st.claimed || {};
      var zord = {}; REGION_ORDER.forEach(function (id, i) { zord[id] = i; });
      var out = essenceList.map(function (e, i) {
        var id = String(e.monster_id || e.monsterId || '');
        var rank = rankOf(e.rank, e);
        var target = Math.max(1, Number(e.register_goal) || 1);
        var rec = tokensMap[id] || {};
        var reg = Math.max(0, Math.min(target, Number(rec.n) || 0));
        var claimed = claimedMap[id] === true;
        var kills = Number(killsMap[id] || 0);
        var owned = Math.max(0, Math.floor(Number(pending[id] || 0)));
        var iconKey = (typeof opts.iconOf === 'function') ? opts.iconOf(e) : '';
        if (!iconKey) iconKey = (ICON_KEYS.indexOf(e.icon_key) >= 0) ? e.icon_key : guessIcon(id, e.monster_name, kindOf(id));
        return {
          id: id, name: e.monster_name || id, rank: rank, rankName: e.rank_name || (RANK[rank] || RANK.normal).name,
          region: e.region_key || 'legend',
          spawn: regionLv[e.region_key] || e.lv_hint || '',
          expedition: true, icon: iconKey,
          essenceName: e.essence_name || '', lore: e.lore_1line || '',
          target: target, dropPct: pctOf(e.drop_rate, 0), expedDropPct: pctOf(e.exped_drop_rate, 0),
          bonus: parseBonus(e.bonus_stat),
          owned: owned, registered: reg, claimed: claimed,
          discovered: !!(kills > 0 || reg > 0 || owned > 0 || claimed), kills: kills, _i: i
        };
      });''',
'''    function getMasterMonsters() {
      var st = (CS && CS.codex && typeof CS.codex.state === 'function') ? (CS.codex.state() || {}) : {};
      var killsMap = st.kills || {}, tokensMap = st.tokens || {}, claimedTiersMap = st.claimedTiers || {};
      var zord = {}; REGION_ORDER.forEach(function (id, i) { zord[id] = i; });
      var out = essenceList.map(function (e, i) {
        var id = String(e.monster_id || e.monsterId || '');
        var rank = rankOf(e.rank, e);
        var rec = tokensMap[id] || {};
        var total = Math.max(0, Math.floor(Number(rec.total != null ? rec.total : rec.n) || 0));
        var tdef = (CS && CS.codex && typeof CS.codex.tokenDef === 'function') ? CS.codex.tokenDef(id) : null;
        var cm = claimedTiersMap[id] || {};
        var mdefs = (tdef && Array.isArray(tdef.milestones) && tdef.milestones.length) ? tdef.milestones : null;
        var milestones = mdefs ? mdefs.map(function (mm, mi) {
          var n = Math.max(1, Number(mm.n) || 1);
          return { step: mi, n: n, bonus: normalizeBonus(mm.bonus), reached: total >= n, claimed: cm[mi] === true };
        }) : normalizeMilestones(null, total);
        var dp = (tdef && tdef.dropPct != null) ? Number(tdef.dropPct) : (Number(e.drop_rate) || 0);
        var claimedAny = milestones.some(function (x) { return x.claimed; });
        var claimable = milestones.some(function (x) { return x.reached && !x.claimed; });
        var allReached = milestones.every(function (x) { return x.reached; });
        var claimedCount = milestones.filter(function (x) { return x.claimed; }).length;
        var reachedCount = milestones.filter(function (x) { return x.reached; }).length;
        var kills = Number(killsMap[id] || 0);
        var owned = Math.max(0, Math.floor(Number(pending[id] || 0)));
        var iconKey = (typeof opts.iconOf === 'function') ? opts.iconOf(e) : '';
        if (!iconKey) iconKey = (ICON_KEYS.indexOf(e.icon_key) >= 0) ? e.icon_key : guessIcon(id, e.monster_name, kindOf(id));
        return {
          id: id, name: e.monster_name || id, rank: rank, rankName: e.rank_name || (RANK[rank] || RANK.normal).name,
          region: e.region_key || 'legend',
          spawn: regionLv[e.region_key] || e.lv_hint || '',
          expedition: true, icon: iconKey,
          essenceName: e.essence_name || '', lore: e.lore_1line || '',
          target: 50, total: total, registered: Math.min(50, total), milestones: milestones,
          dropPct: dp, expedDropPct: Math.round(dp * 5) / 10,
          bonus: normalizeBonus((milestones[0] && milestones[0].bonus) || e.bonus_stat),
          owned: owned, claimed: claimedAny, claimedCount: claimedCount, reachedCount: reachedCount, complete: allReached, claimable: claimable,
          discovered: !!(kills > 0 || total > 0 || owned > 0 || claimedAny), kills: kills, _i: i
        };
      });''', 1, 'ui:getMasterMonsters')

# ── J. fallback getTokenListMonsters ──
rep('''        return {
          id: t.monsterId, name: ex.monster_name || m.name3d || m.name || t.monsterId,
          rank: rankOf(t.grade, ex), rankName: ex.rank_name || t.gradeName,
          region: (z && z.id != null) ? z.id : 'zl', spawn: z ? (z.name3d || z.name) : '', expedition: true,
          icon: ex.icon_key || ICON_BY_KIND[m.kind] || guessIcon(t.monsterId, m.name3d || m.name, m.kind),
          essenceName: ex.essence_name || t.tokenName, lore: ex.lore_1line || m.desc3d || '',
          target: (ex.register_goal != null && Number(ex.register_goal) > 0) ? Number(ex.register_goal) : Number(t.target || 1),
          dropPct: pctOf(ex.drop_rate, t.dropPct), expedDropPct: pctOf(ex.exped_drop_rate, Math.round((t.dropPct || 0) * 0.5)),
          bonus: parseBonus(ex.bonus_stat || t.bonus),
          owned: owned, registered: reg, claimed: !!t.claimed,
          discovered: !!(t.kills > 0 || reg > 0 || owned > 0 || t.claimed), kills: Number(t.kills || 0)
        };''',
'''        var tms = (t.milestones && t.milestones.length) ? t.milestones : normalizeMilestones(null, t.total || reg);
        return {
          id: t.monsterId, name: ex.monster_name || m.name3d || m.name || t.monsterId,
          rank: rankOf(t.grade, ex), rankName: ex.rank_name || t.gradeName,
          region: (z && z.id != null) ? z.id : 'zl', spawn: z ? (z.name3d || z.name) : '', expedition: true,
          icon: ex.icon_key || ICON_BY_KIND[m.kind] || guessIcon(t.monsterId, m.name3d || m.name, m.kind),
          essenceName: ex.essence_name || t.tokenName, lore: ex.lore_1line || m.desc3d || '',
          target: 50, total: t.total || reg, registered: t.registered != null ? t.registered : reg,
          milestones: tms.map(function (mm, mi) { return { step: mi, n: mm.n, bonus: normalizeBonus(mm.bonus), reached: !!mm.reached, claimed: !!mm.claimed }; }),
          dropPct: Number(t.dropPct != null ? t.dropPct : (ex.drop_rate || 0)), expedDropPct: Math.round(Number(t.dropPct != null ? t.dropPct : (ex.drop_rate || 0)) * 5) / 10,
          bonus: normalizeBonus((tms[0] && tms[0].bonus) || ex.bonus_stat || t.bonus),
          owned: owned, claimed: !!(t.claimedCount > 0), claimedCount: t.claimedCount || 0, reachedCount: t.reachedCount || 0,
          complete: !!t.complete, claimable: !!t.claimable,
          discovered: !!(t.kills > 0 || reg > 0 || owned > 0 || t.claimedCount > 0), kills: Number(t.kills || 0)
        };''', 1, 'ui:tokenListMonsters')

# ── K. api register/claim 반환 확장 ──
rep('''          return { ok: true, added: r.added, after: r.after, target: r.target, complete: r.complete, bonus: r.bonus };
        }
        return { ok: false, error: (r && r.error) || 'FAIL' };
      },
      claim: function (id) {
        var r = CS.codex.claimCodexBonus(save, id);
        if (r && r.ok) {
          if (typeof opts.onBonusApplied === 'function') { try { opts.onBonusApplied(r, byMonster[id] || null); } catch (e) {} }
          if (typeof opts.onChanged === 'function') { try { opts.onChanged('claim', r); } catch (e) {} }
          return { ok: true, bonus: r.bonus, bonusTotal: r.bonusTotal };
        }
        return { ok: false, error: (r && r.error) || 'FAIL' };
      },''',
'''          return { ok: true, added: r.added, after: r.after, total: r.total, target: r.target, complete: r.complete, bonus: r.bonus, milestones: r.milestones };
        }
        return { ok: false, error: (r && r.error) || 'FAIL' };
      },
      claim: function (id, tier) {
        var r = CS.codex.claimCodexBonus(save, id, tier);
        if (r && r.ok) {
          if (typeof opts.onBonusApplied === 'function') { try { opts.onBonusApplied(r, byMonster[id] || null); } catch (e) {} }
          if (typeof opts.onChanged === 'function') { try { opts.onChanged('claim', r); } catch (e) {} }
          return { ok: true, bonus: r.bonus, step: r.step, milestone: r.milestone, bonusTotal: r.bonusTotal };
        }
        return { ok: false, error: (r && r.error) || 'FAIL' };
      },''', 1, 'ui:api-register-claim')

io.open(P, 'w', encoding='utf-8').write(src)
print('PATCHED codex_ui_core.js OK:', LOG)
