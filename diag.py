import requests, re, crawler as c, urllib3
from bs4 import BeautifulSoup
urllib3.disable_warnings()
u="https://job.alio.go.kr/recruit.do"
r=requests.get(u,headers=c.hdr(u),timeout=20,verify=False); r.encoding='utf-8'
s=BeautifulSoup(r.text,'html.parser')
tb=s.find('table')
print(str(tb)[:3500] if tb else 'no table')
print('---forms')
for f in s.find_all('form')[:3]:
    print(f.get('action'),f.get('method'),[ (i.get('name'),i.get('value')) for i in f.find_all('input')][:30])
print('---paging', [a.get('href') or a.get('onclick') for a in s.select('.pagination a, .paging a, a[onclick*=goPage], a[href*=pageNo]')][:8])
print(re.findall(r'총\s*[\d,]+\s*건',r.text)[:3])
