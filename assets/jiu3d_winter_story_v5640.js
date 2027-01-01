/* ============================================================================
   《JIU ONLINE》 3D · v5.6.40 — 🌨️ 「백야의 설원」 반전 스토리 메타 + 「루루」 2D 누끼 자산 등록
   jiu3d_winter_story_v5640.js · window.JIU3D_WINTER_STORY · 0 크레딧 · 의존성 0
   ────────────────────────────────────────────────────────────────────────────
   · 정본: work/aden-idle-rpg/BIBLE.md 「백야의 설원」 메인 스토리 〈얼음 구슬을 굴리는 아이〉 (#82329 · #82334 · #82346)
   · 스포일러 0% 기본 잠금: 백야의 빙룡을 직접 토벌하기 전에는 정체 불명의 설원 마법사로만 표기.
     토벌 후( save.winterDragonSlain )에만 진실(정체 = 백야의 빙룡의 인간 화신) · 반전 대사 · 전설 동료 루트가 열린다.
   · 2D 대화 누끼: assets/npc_2d/npc_lulu_dialog_2d_cutout.webp (art_20270101_lulu_v5_matched · 864×1152 RGBA)
   · 유니코드 이모지 0% (게임 안 문구는 전부 텍스트) · 4×4 등 금지 메타 용어 0건
   ============================================================================ */
(function (global) {
  'use strict';

  var VERSION = '5.6.40';
  var DATA = {
    id: 'lulu',
    version: 'v5640',
    map: 'winter_field',
    mapName: '백야의 설원',
    grade: 'legend',
    gradeKr: '전설',
    gradeColor: '#c07cff',
    portrait: 'assets/npc_2d/npc_lulu_dialog_2d_cutout.webp',
    portraitW: 864, portraitH: 1152,
    /* 잠금 상태(스포일러 0%) 표기 */
    lockedName: '정체불명 설원 마법사',
    lockedTitle: '청빙 오브를 굴리는 아이다운 마법사',
    lockedLine: '설원의 전환 길에 가끔 모습을 보이는, 청빙 오브를 굴리며 노는 아담한 마법사. 이름만 겨우 들었다 — 루루.',
    /* 해금 상태 표기 */
    trueName: '루루',
    trueTitle: '백야의 빙룡 — 인간 화신',
    trueLine: '……흥, 들켜버렸네?',
    unlockFlag: 'winterDragonSlain',
    unlockBossKind: 'white_night_ice_dragon',
    unlockBossName: '백야의 빙룡',
    unlockHint: '백야의 빙룡을 토벌하면 열린다',
    acts: [
      { act: 1, title: '설선의 장난꾸러기', spoiler: false,
        text: '요정숲 너머 서리가 내리는 전환 길. 청빙 오브를 굴리며 나타난 아담한 마법사가 가벼운 농담과 함께 설원 몬스터의 힌트를 남기고 눈보라 속으로 사라졌다.' },
      { act: 2, title: '빙결 호수의 결투', spoiler: false,
        text: '원형 제단 앞에서의 교전. 상처 하나 없이 눈보라로 흩어졌다. 문득 눈동자와 청빙 오브 코어가 — 호수 밑바닥의 얼음과 같은 빛으로 맥동했다.' },
      { act: 3, title: '반전 · 깨어나는 백야', spoiler: true,
        text: '대륙의 오염이 설원에 닿자 청빙 오브가 부서지고, 하늘을 가리는 거대 고룡이 깨어났다. 그 이름은 백야의 빙룡. 아담한 마법사는 처음부터 그곳에 없었다.' },
      { act: 4, title: '「블리자드」와 히든 진실', spoiler: true,
        text: '직접 토벌한 자에게만 열린 진실. 전설 마법 스킬북 「블리자드」, 반전 대사 "……흥, 들켜버렸네?", 그리고 전설 동료 루루의 영입 루트. 그 뒤 태초의 섬 · 오염된 세계수의 진실로 이어진다.' }
    ]
  };

  function flagOn(save) {
    if (!save) return false;
    try {
      if (save[DATA.unlockFlag]) return true;
      if (save.winterSlain && save.winterSlain[DATA.unlockBossKind]) return true;
      if (save.contBossKills && save.contBossKills[DATA.unlockBossKind]) return true;
    } catch (e) {}
    return false;
  }
  /* 화면 표시용 가시 상태 — 잠금이 기본값(스포일러 0%) */
  function visible(save) {
    var unlocked = flagOn(save);
    return {
      id: DATA.id, unlocked: unlocked, spoilerLocked: !unlocked,
      name: unlocked ? DATA.trueName : DATA.lockedName,
      title: unlocked ? DATA.trueTitle : DATA.lockedTitle,
      line: unlocked ? DATA.trueLine : DATA.lockedLine,
      portrait: DATA.portrait, grade: DATA.grade, gradeKr: DATA.gradeKr, gradeColor: DATA.gradeColor,
      unlockHint: unlocked ? null : DATA.unlockHint,
      acts: DATA.acts.map(function (a) { return { act: a.act, title: (a.spoiler && !unlocked) ? '???' : a.title, text: (a.spoiler && !unlocked) ? null : a.text, locked: !!(a.spoiler && !unlocked) }; })
    };
  }
  /* 백야의 빙룡 최초 토벌 시 호출 — 이후 진실 도감 · 반전 대사 · 전설 동료 루트 개방 */
  function markSlain(save, kind) {
    try {
      if (kind && kind !== DATA.unlockBossKind) return false;
      if (!save) return false;
      if (flagOn(save)) return false;
      save[DATA.unlockFlag] = true; save[DATA.unlockFlag + 'At'] = Date.now();
      return true;
    } catch (e) { return false; }
  }
  function summary() {
    return { version: VERSION, id: DATA.id, acts: DATA.acts.length, spoilerDefaultLocked: true, portrait: DATA.portrait, unlockBoss: DATA.unlockBossName };
  }

  global.JIU3D_WINTER_STORY = {
    version: VERSION, DATA: DATA, visible: visible, markSlain: markSlain, isUnlocked: flagOn, summary: summary,
    html: function (save) {
      var v = visible(save);
      var h = '<div class="pm-sec" style="margin-top:6px">' + (v.unlocked ? '설원의 진실' : '설원의 소문') + ' <span class="n">' + (v.unlocked ? '토벌 완료 · 해금' : '스포일러 잠금') + '</span></div>';
      h += '<div class="pm-story" style="display:flex;gap:10px;align-items:flex-start">' +
        '<img src="' + v.portrait + '?v=5640" alt="" style="width:64px;height:85px;object-fit:contain;border-radius:8px;border:1px solid ' + v.gradeColor + ';background:rgba(8,12,20,.9);flex:0 0 auto">' +
        '<div><div style="font-weight:900;color:' + v.gradeColor + '">' + v.name + ' <span class="hud-sub">' + v.gradeKr + '</span></div>' +
        '<div class="st" style="margin-top:2px">' + v.title + '</div>' +
        '<div class="st" style="margin-top:2px">' + v.line + '</div>' +
        (v.unlocked ? '' : '<div class="st" style="margin-top:3px;color:#8fa39a">잠금 — ' + v.unlockHint + '</div>') + '</div></div>';
      v.acts.forEach(function (a) {
        h += '<div class="pm-story"><div class="sh"><b>' + a.act + '막</b><span>' + a.title + '</span></div><div class="st">' + (a.locked ? '아직 열리지 않았다 — ' + DATA.unlockHint : a.text) + '</div></div>';
      });
      return h;
    }
  };
})(typeof window !== 'undefined' ? window : this);
