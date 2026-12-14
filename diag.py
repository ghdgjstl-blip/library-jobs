import requests,re
from urllib.parse import urljoin,quote
H={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120 Safari/537.36"}
def get(u):
    try:
        r=requests.get(u,timeout=25,headers=H);r.encoding=r.apparent_encoding
        print('##',u,r.status_code,len(r.text));return r.text
    except Exception as e: print('##',u,'ERR',str(e)[:60])
def anchors(t,u,pat,n=10):
    k=0
    for m in re.finditer(r'<a[^>]+href="([^"#][^"]*)"[^>]*>(.*?)</a>',t,re.S):
        x=re.sub(r'<[^>]+>|\s+',' ',m[2]).strip()
        if len(x)>8 and re.search(pat,x):
            print('  ',x[:55],'|',urljoin(u,m[1]).replace('&amp;','&')[-110:]);k+=1
            if k>=n:break
t=get("https://www.nl.go.kr/NL/contents/N50602000000.do"); t and anchors(t,"https://www.nl.go.kr/NL/contents/N50602000000.do",r'채용|공고')
for u in ["https://search.incruit.com/list/search.asp?col=job&kw=%EC%82%AC%EC%84%9C","https://www.saramin.co.kr/zf_user/search/recruit?searchword=%EC%82%AC%EC%84%9C&recruitPageCount=40","https://www.jobkorea.co.kr/Search/?stext=%EC%82%AC%EC%84%9C","https://www.kla.kr","https://www.nanet.go.kr","https://www.worknet.go.kr"]:
    t=get(u)
    if t and 'incruit' in u or t and 'saramin' in u: anchors(t,u,r'사서|도서관',8)
    elif t: anchors(t,u,r'채용|구인|공고',5)
