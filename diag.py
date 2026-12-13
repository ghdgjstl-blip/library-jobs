import json,crawler as c
src=[x for x in json.load(open('sources.json')) if x['name']=='부산외국어대학교'][0]
items,err=c.crawl(src,{})
print('ERR',err,len(items))
for i in items[:12]: print(i['date'],'|',i['deadline'],'|',i['title'][:40])
