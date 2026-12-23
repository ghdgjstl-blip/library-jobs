import crawler as c, re
from bs4 import BeautifulSoup
h=c.fetch("https://www.saramin.co.kr/zf_user/search/recruit?searchword=%EC%95%84%EC%A3%BC%EB%8C%80%ED%95%99%EA%B5%90&recruitSort=reg_dt&recruitPageCount=40")
s=BeautifulSoup(h,"html.parser")
its=s.select(".item_recruit")
print("N",len(its))
for it in its[:4]:
    print("HTML",str(it)[:1800].replace("\n"," "))
