import json, re, crawler as c
from bs4 import BeautifulSoup
for n in ("585","584"):
    u=f"https://www.gimcheon.ac.kr/site/gimcheon/html/sub6/060302.html?mode=V&rmng_no={n}"
    try:
        h=c.fetch(u); s=BeautifulSoup(h,'html.parser'); t=' '.join(s.get_text(' ').split())
        i=t.find('채용 공고'); print('==',n,len(t)); print(t[max(0,i-200):i+1800])
        print('CLOSEWORDS',re.findall(r'.{25}(?:완료|마감|종료|모집 ?끝).{20}',t)[:8])
    except Exception as e: print('ERR',n,e)
