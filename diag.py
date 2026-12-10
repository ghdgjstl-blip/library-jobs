import requests,re
from bs4 import BeautifulSoup
H={"User-Agent":"Mozilla/5.0"}
r=requests.get("https://lis.cnu.ac.kr/lis/notice/notice-job.do",headers=H,timeout=30);r.encoding='utf-8'
s=BeautifulSoup(r.text,"html.parser")
for tr in s.select("tr")[:14]: print(" | ".join(tr.get_text(" ",strip=True).split())[:160])
for u in ["https://lis.cnu.ac.kr/lis/notice/notice-job.do?mode=view&articleNo=592284","https://lis.cnu.ac.kr/lis/notice/notice-job.do?mode=view&articleNo=593747"]:
    r=requests.get(u,headers=H,timeout=30);r.encoding='utf-8'
    t=BeautifulSoup(r.text,"html.parser").get_text(" ",strip=True)
    i=t.find("채용");print("DETAIL",u[-6:],t[max(0,i-100):i+600])
