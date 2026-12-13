import json,crawler as c
src=[x for x in json.load(open('sources.json')) if x['name']=='부산외국어대학교'][0]
r=c.crawl(src,{})
items=r[0] if isinstance(r,tuple) else r
if isinstance(items,dict): items=list(items.values())
print(type(r),type(r[0]) if isinstance(r,tuple) else '')
for i in list(items)[:12]:
    print({k:i.get(k) for k in ('date','deadline','first_seen')},i['title'][:40])
