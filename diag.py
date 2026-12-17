import json, crawler as c
J=json.load(open('docs/jobs.json')); J=J['jobs'] if isinstance(J,dict) else J
nd=[j for j in J if not j.get('deadline')]
for j in nd: j.pop('dl_ver',None)
c._dl_budget2[0]=300
c.fill_deadlines(nd)
ok=0
for j in nd:
    if j.get('deadline'): ok+=1
    print(j.get('deadline') or '-', j['school'][:12], j['title'][:30], (j.get('dl_hint') or {}).get('att'))
print('채움',ok,'/',len(nd))
