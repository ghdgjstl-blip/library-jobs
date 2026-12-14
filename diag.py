import json,crawler as c
src=[x for x in json.load(open('sources.json')) if x['name'].startswith('인크루트')][0]
r=c.crawl_nationwide(src)
print(len(r))
for i in r[:25]: print(i['school'][:20],'|',i['title'][:45],'|',i.get('date'),i.get('deadline'),i['url'][-45:])
import requests,re
from urllib.parse import urljoin
H={"User-Agent":"Mozilla/5.0"}
for u in ["https://www.nl.go.kr/NL/contents/N50602000000.do","https://www.nanet.go.kr/usermadang/notice/noticeList.do"]:
    t=requests.get(u,headers=H,timeout=25).text
    print('##',u,len(t));k=0
    for m in re.finditer(r'<a[^>]+href="([^"#][^"]*)"[^>]*>(.*?)</a>',t,re.S):
        x=re.sub(r'<[^>]+>|\s+',' ',m[2]).strip()
        if re.search(r'채용|공고',x) and len(x)>10: print('  ',x[:50],'|',urljoin(u,m[1])[-100:]);k+=1
        if k>=6:break
