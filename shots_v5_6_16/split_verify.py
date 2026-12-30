s=open('verify_v5616.py',encoding='utf-8').read()
marker = "    # ══════════════════════════ SESSION C (1280×720) — 등급 색 · 프로필 · 자동 편성 · 일괄 합성 ══════════════════════════"
i = s.index(marker)
head = s[:i]; tail = s[i:]
assert head.rstrip().endswith('b.close()')
summary = '''
R['errors'] = errs[:20]; R['bad_responses'] = bad[:20]
ok('Z01_zero_page_errors', len(errs) == 0, errs[:5])
ok('Z02_zero_404_or_error_responses', len(bad) == 0, bad[:5])
ck = R['checks']; passed = sum(1 for v in ck.values() if v['ok']); total = len(ck)
R['summary'] = {'pass': passed, 'total': total, 'all_pass': passed == total}
R['meta']['elapsedSec'] = round(time.time() - T0, 1)
json.dump(R, open(f'{OUT}/verify_v5616_report_%s.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\\n=== PART %s SUMMARY %%d/%%d PASS — %%.0fs ===' %% (passed, total, time.time() - T0), flush=True)
if passed != total: print('FAILED:', [k for k, v in ck.items() if not v['ok']], flush=True)
'''
open('verify_v5616_ab.py','w',encoding='utf-8').write(head + summary % ('ab','AB'))
k0 = head.index("# ══════════════════════════ 정적 검사 ══════════════════════════")
k1 = head.index("# ══════════════════════════ SESSION A (1280×720) ══════════════════════════")
pre = head[:k0]; static = head[k0:k1]
t_sum = tail.index("# ══════════════════════════ 집계 ══════════════════════════")
cde = pre + static + "\nwith sync_playwright() as p:\n" + tail[:t_sum] + "\n" + summary % ('cde','CDE')
open('verify_v5616_cde.py','w',encoding='utf-8').write(cde)
import ast; ast.parse(open('verify_v5616_ab.py',encoding='utf-8').read()); ast.parse(open('verify_v5616_cde.py',encoding='utf-8').read())
print('split ok')
