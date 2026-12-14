import json,crawler as c
src=[x for x in json.load(open('sources.json')) if '한남대' in x['name']]
print(src)
for s in src:
    r=c.crawl(s,{});items=r[0] if isinstance(r,tuple) else r
    for i in items: print({k:i.get(k) for k in ('date','deadline')},i['title'][:60])
