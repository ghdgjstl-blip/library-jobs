import re, crawler as c
from bs4 import BeautifulSoup
u="https://www.gimcheon.ac.kr/site/gimcheon/html/sub6/060302.html?mode=V&rmng_no=561"
h=c.fetch(u); s=BeautifulSoup(h,'html.parser'); t=' '.join(s.get_text(' ').split())
i=t.find('채용내용상세'); print(len(t)); print(t[max(0,i-300):i+1500])
