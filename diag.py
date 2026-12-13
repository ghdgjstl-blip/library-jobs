import json,crawler as c
src=[x for x in json.load(open('sources.json')) if x['name']=='부산외국어대학교'][0]
r=c.crawl(src,{});items=r[0];err=r[1:]
print('ERR',err,len(items))
for i in items[:12]: print(i['date'],'|',i['deadline'],'|',i['title'][:40])
