import requests, re, crawler as c, urllib3
from bs4 import BeautifulSoup
urllib3.disable_warnings()
u="https://job.alio.go.kr/recruit.do"
r=requests.get(u,headers=c.hdr(u),timeout=20,verify=False); r.encoding='utf-8'
s=BeautifulSoup(r.text,'html.parser')
f=s.find('form')
print([(i.get('name'),i.get('type'),i.get('value')) for i in f.find_all(['input','select']) if i.get('name')!='detail_code'])
print([ (i.get('value'),i.find_next('span').get_text()) for i in f.find_all('input',{'name':'detail_code'})])
print([ (sel.get('name'),[(o.get('value'),o.get_text()) for o in sel.find_all('option')][:25]) for sel in f.find_all('select')])
links=s.select('a[href*=recruitview], a[onclick*=recruitview]')
print(len(links))
for a in links[:2]:
    tr=a.find_parent('tr'); print(str(tr)[:1500])
print([a.get('href') for a in links[:3]],[a.get('onclick') for a in links[:3]])
for a in s.select('div.paging a, .page a, .pagination a')[:12]: print(a)
print(re.findall(r'[^>]{0,40}(?:건|페이지)[^<]{0,30}',r.text)[:8])
# POST test
d={'pageNo':'2','s_date':'2026.12.01','e_date':'2026.12.17','detail_code':'R600002'}
r2=requests.post(u,data=d,headers=c.hdr(u),timeout=20,verify=False); r2.encoding='utf-8'
s2=BeautifulSoup(r2.text,'html.parser'); l2=s2.select('a[href*=recruitview], a[onclick*=recruitview]')
print('POST',r2.status_code,len(l2),[a.get_text(' ',strip=True)[:50] for a in l2[:4]])
