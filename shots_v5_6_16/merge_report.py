import json
ab=json.load(open('verify_v5616_report_ab.json',encoding='utf-8'))
cde=json.load(open('verify_v5616_report_cde.json',encoding='utf-8'))
checks={}
for k,v in ab['checks'].items(): checks[k]=v
for k,v in cde['checks'].items():
    if k.startswith('S'): continue
    checks[k]=v
ordered={}
for k in sorted(checks.keys(), key=lambda x:(x[0], x)):
    ordered[k]=checks[k]
data={}; data.update(ab.get('data',{})); data.update(cde.get('data',{}))
passed=sum(1 for v in ordered.values() if v['ok']); total=len(ordered)
out={'checks':ordered,'data':data,'meta':{'version':'v5.6.16','at':ab['meta']['at'],'url':'local','elapsedSec':round(ab['meta']['elapsedSec']+cde['meta']['elapsedSec'],1)},
     'errors':ab.get('errors',[]),'bad_responses':ab.get('bad_responses',[]),'summary':{'pass':passed,'total':total,'all_pass':passed==total}}
json.dump(out, open('verify_v5616_report.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('merged', passed, '/', total, 'all_pass', passed==total)
print('FAILED:', [k for k,v in ordered.items() if not v['ok']])
