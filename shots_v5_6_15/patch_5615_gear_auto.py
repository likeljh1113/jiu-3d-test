#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""v5.6.15 추가 (#65236 사용자 실기기 스샷 "자동장착 아직없네")
   · [장비] 휠 창 상단 .gw-head에 [자동 장착] 버튼 추가 (SET 1 | SET 2 | 영웅 | 자동 장착 | 닫기)
   · 클릭 → 가방 시트의 기존 autoEquipBest(현재 선택된 영웅) 동일 로직 → 휠 슬롯·전투력·스탯·SET 카운트 즉시 갱신
   · 900×432 접은 화면 · 4:3 펼친 화면 모두 헤더 한 줄 (white-space:nowrap · 간격 조정)
"""
import sys

ROOT = '/workspace/work/jiu-3d-test-ghpages'
p = f'{ROOT}/index.html'
s = open(p, encoding='utf-8').read()
orig_len = len(s)
changes = []

def rep(old, new, count=1, label=''):
    global s
    n = s.count(old)
    if n != count:
        print(f'[FAIL] {label}: expected {count}, found {n}')
        sys.exit(1)
    s = s.replace(old, new)
    changes.append(label)

# 1. .gw-head 버튼 추가
rep('''    <span id="gwWearers" style="display:flex;gap:4px"></span>
    <button class="gw-close" type="button" id="gwClose">닫기</button>''',
'''    <span id="gwWearers" style="display:flex;gap:4px"></span>
    <!-- v5.6.15 (#65236): [장비] 휠 창 [자동 장착] — 현재 선택 영웅에게 가방의 최고 전투력 장비를 자동 장착 -->
    <button class="gw-auto" type="button" id="gwAutoEquip" data-gw="auto-equip" title="현재 영웅의 최고 전투력 장비를 자동 장착"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 3L5 13.5h5.2L9.5 21 19 10.2h-5.4L13 3z"/></svg>자동 장착</button>
    <button class="gw-close" type="button" id="gwClose">닫기</button>''', 1, 'gw-head-auto-btn')

# 2. CSS
CSS = r'''<!-- v5.6.15 추가(#65236): [장비] 휠 창 [자동 장착] 버튼 · 900×432 / 4:3 한 줄 헤더 -->
<style id="v5615GearCss">
#gearWheel .gw-head{white-space:nowrap;flex-wrap:nowrap;max-width:calc(100vw - 12px);gap:6px}
#gearWheel .gw-head>*{flex:0 0 auto;white-space:nowrap}
#gearWheel .gw-auto{min-height:32px;padding:0 12px;border:1px solid rgba(242,206,110,.8);background:linear-gradient(180deg,#5a4418,#2f2410);color:#ffe9a8;font:inherit;font-size:11px;font-weight:900;letter-spacing:.03em;cursor:pointer;display:inline-flex;align-items:center;gap:4px;line-height:1;box-shadow:0 0 12px -5px rgba(242,206,110,.8);-webkit-tap-highlight-color:transparent}
#gearWheel .gw-auto svg{width:13px;height:13px;display:block;flex:0 0 auto}
#gearWheel .gw-auto:hover{border-color:#ffe9a8;color:#fff3c4}
#gearWheel .gw-auto:active{transform:scale(.96)}
#gearWheel .gw-auto:focus-visible{outline:2px solid #ffe9a8;outline-offset:1px}
@media (max-width:900px){#gearWheel .gw-head{gap:4px}#gearWheel .gw-title{font-size:12px;letter-spacing:.12em}#gearWheel .gw-setbtn,#gearWheel .gw-auto,#gearWheel .gw-close{padding:0 8px;font-size:10.5px}#gearWheel .gw-wearer{padding:0 8px;font-size:10.5px}}
@media (max-width:600px){#gearWheel .gw-title{display:none}}
</style>
'''
rep('</head>', CSS + '</head>', 1, 'gear-css')

# 3. onGearWheelAct — auto-equip 동작 (가방 시트의 기존 autoEquipBest 와 동일 로직)
rep("""  if (gw === 'set') { wheelSwitchSet(Number(el.dataset.set)); return; }
  const id = el.dataset.id;""",
"""  if (gw === 'set') { wheelSwitchSet(Number(el.dataset.set)); return; }
  /* v5.6.15 (#65236): [자동 장착] — 가방 시트 [⚡ 자동 장착] 과 동일한 autoEquipBest(현재 선택된 영웅) 실행 */
  if (gw === 'auto-equip') {
    const wc = wheelWearer(); if (!wc) return;
    const wr = autoEquipBest(wc.id);
    try { updateMiniStatus(); } catch (e) {}
    GW_SEL = null; GW_DROP_ARM = null;
    renderGearWheel();
    if (state.sheet === 'bag') renderSheet();
    return wr;
  }
  const id = el.dataset.id;""", 1, 'onGearWheelAct-auto-equip')

open(p, 'w', encoding='utf-8').write(s)
print('patched gear auto', orig_len, '→', len(s), 'bytes')
print('changes:', ', '.join(changes))
