import requests,re
from bs4 import BeautifulSoup
H={"User-Agent":"Mozilla/5.0"}
for u in ["https://kiom.re.kr/board.es?mid=a10503020000&bid=0038"]:
    r=requests.get(u,headers=H,timeout=30);r.encoding=r.apparent_encoding
    s=BeautifulSoup(r.text,"html.parser")
    print(r.status_code,len(r.text))
    for a in s.select("a[href]"):
        t=a.get_text(" ",strip=True)
        if "채용" in t or "act=view" in a["href"]: print(t[:60],"->",a["href"][:100])
