import json, crawler as c
S={x['name']:x for x in json.load(open('sources.json'))+json.load(open('sources_auto.json'))}
r=c.crawl(S['청주대학교'],[]); r=r[0] if isinstance(r,tuple) else r
print(len(r))
for i in r[:12]: print(i['category'],i['title'][:60],i['date'],i['deadline'],i['reason'])
