import json, crawler as c
S={x['name']:x for x in json.load(open('sources.json'))+json.load(open('sources_auto.json'))}
for n in ('명지대학교',):
    src=S[n]
    try:
        r=c.crawl(src,[]) 
        print(n,type(r),(r[0] if isinstance(r,tuple) else r)[:5], r[1] if isinstance(r,tuple) else '')
    except Exception as e: print('ERR',n,e)
import requests, re
from bs4 import BeautifulSoup
h=c.fetch("https://www.mju.ac.kr/bbs/mjukr/141/artclList.do"); s=BeautifulSoup(h,'html.parser')
a=s.select("a[href*='artclView']"); print(len(a), [x.get_text(' ',strip=True)[:40] for x in a[:3]])
print(s.select_one('tr') and str(s.select_one('tbody tr'))[:600])
