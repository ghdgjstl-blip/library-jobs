import json, crawler
from bs4 import BeautifulSoup
A=json.load(open('sources_auto.json'))
names=["한국외국어대학교","숭실대학교","서울시립대학교","인하대학교","아주대학교","건국대학교","한남대학교","경북대학교","충남대학교","동아대학교","국민대학교"]
for s in A:
    if s['name'] not in names: continue
    print('==',s['name'],s['urls'])
    try:
        h=crawler.fetch(s['urls'][0])
        soup=BeautifulSoup(h,'html.parser')
        print('  len',len(h),'a',len(soup.find_all('a')))
        for a in soup.find_all('a')[:400]:
            t=' '.join(a.get_text(' ',strip=True).split())
            if len(t)>8 and any(k in t for k in('채용','모집','직원','사서')): print('   A',t[:70],'|',(a.get('href') or '')[:70])
        s2=dict(s); s2['_cand']=0
        r=crawler.crawl(s2,{})
        print('  crawl found',len(r),[x['title'][:30] for x in r][:5])
    except Exception as e: print('  ERR',str(e)[:120])
