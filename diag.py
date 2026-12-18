import re, requests, urllib3, crawler as c
from bs4 import BeautifulSoup
urllib3.disable_warnings()
for u in ["https://www.gojobs.go.kr/apmList.do?menuNo=401","https://www.gojobs.go.kr/apmList.do?menuNo=401&selMenuNo=400&upperMenuNo=","https://www.gojobs.go.kr/","https://www.korea.kr/recruit/recruitList.do","https://www.korea.kr/archive/recruitInfoList.do"]:
    try:
        r=requests.get(u,headers=c.hdr(u),timeout=30,verify=False); r.encoding=r.apparent_encoding or 'utf-8'
        s=BeautifulSoup(r.text,'html.parser')
        print('==',u,r.status_code,len(r.text),(s.title.get_text(strip=True) if s.title else ''))
        rows=s.select('table tbody tr')
        print(' rows',len(rows))
        for tr in rows[:3]: print('  ',' | '.join(td.get_text(' ',strip=True)[:40] for td in tr.find_all('td'))[:230], '||', [a.get('href','')[:70] for a in tr.find_all('a')][:2], [a.get('onclick','')[:70] for a in tr.find_all('a')][:1])
        f=s.find('form'); 
        if f: print(' form',f.get('action'),[(i.get('name'),i.get('value')) for i in f.find_all(['input','select']) if i.get('name')][:25])
    except Exception as e: print('ERR',u,type(e).__name__,str(e)[:80])
