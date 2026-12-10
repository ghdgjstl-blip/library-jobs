import requests,re,collections
from bs4 import BeautifulSoup
H={"User-Agent":"Mozilla/5.0"}
cnt=collections.Counter();rows=[]
for p in range(1,13):
    r=requests.get("https://www.nst.re.kr/www/selectBbsNttList.do?bbsNo=19&key=61&pageIndex=%d"%p,headers=H,timeout=30);r.encoding='utf-8'
    s=BeautifulSoup(r.text,"html.parser")
    for tr in s.select("tbody tr"):
        t=" | ".join(tr.get_text(" ",strip=True).split())
        rows.append((p,t))
print("rows",len(rows))
for p,t in rows[:12]: print(p,t[:150])
print("...")
for p,t in rows[-6:]: print(p,t[:150])
orgs=collections.Counter()
for p,t in rows:
    m=re.search(r"\d+ \| (.+?) \|",t)
    for line in [t]:
        pass
print(open('/dev/null').read())
