import crawler as c, re, time
from bs4 import BeautifulSoup
h=c.fetch("https://jj.ac.kr/jj/community/notice07.do?mode=list&article.offset=0")
s=BeautifulSoup(h,"html.parser")
for a in s.select("a[href*='articleNo=']")[:20]:
    print("JJ", " ".join(a.get_text(" ",strip=True).split())[:80])
for i in range(3):
    try:
        t=c.fetch("https://cju.ac.kr/www/selectBbsNttList.do?bbsNo=883&key=4580&"); print("CJU ok",len(t))
    except Exception as e: print("CJU err",str(e)[:100])
    time.sleep(5)
