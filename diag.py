import crawler as c, re
from bs4 import BeautifulSoup
urls=["https://search.incruit.com/list/search.asp?col=job&kw=%EB%8C%80%ED%95%99%EA%B5%90+%EC%A7%81%EC%9B%90",
"https://linkareer.com/list/recruit?filterBy_categoryIDs=&filterBy_jobTypes=&orderBy_direction=DESC&orderBy_field=RECENT&page=1&filterBy_q=%EB%8C%80%ED%95%99%EA%B5%90%20%EC%A7%81%EC%9B%90",
"https://www.saramin.co.kr/zf_user/search/recruit?searchword=%EB%8C%80%ED%95%99%EA%B5%90+%EC%A7%81%EC%9B%90&recruitSort=reg_dt",
"https://www.jobkorea.co.kr/Search/?stext=%EB%8C%80%ED%95%99%EA%B5%90%20%EC%A7%81%EC%9B%90&tabType=recruit&Ord=RegDtDesc",
"https://www.albamon.com/jobs/search?keyword=%EB%8C%80%ED%95%99%EA%B5%90%20%EC%82%AC%EC%84%9C"]
for u in urls:
    try:
        h=c.fetch(u); s=BeautifulSoup(h,"html.parser"); t=" ".join(s.get_text(" ").split())
        print("OK",len(h),u[:50],"|",t[:300])
    except Exception as e: print("ERR",str(e)[:80],u[:50])
