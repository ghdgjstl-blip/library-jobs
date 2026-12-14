import requests,re
from urllib.parse import urljoin
H={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120 Safari/537.36"}
for u in ["https://www.kcl.re.kr/site/program/board/basicboard/list.do?boardtypeid=88&menuid=001016006001","https://www.kcarbon.or.kr/board/jobnotice.do","https://www.kistep.re.kr/menu.es?mid=a10405010000","https://www.btp.or.kr/kor/CMS/Board/Board.do?mCode=MN086"]:
    r=requests.get(u,timeout=25,headers=H);r.encoding=r.apparent_encoding
    print('##',u,r.status_code)
    k=0
    for m in re.finditer(r'<a[^>]+href="([^"#][^"]*)"[^>]*>(.*?)</a>',r.text,re.S):
        t=re.sub(r'<[^>]+>|\s+',' ',m[2]).strip()
        if len(t)>14 and not re.search(r'개인정보|사이트맵',t):
            print('  ',t[:45],'|',urljoin(u,m[1]).replace('&amp;','&')[-90:]);k+=1
            if k>=7:break
