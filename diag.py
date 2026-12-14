import requests,re
from urllib.parse import urljoin
H={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120 Safari/537.36"}
for u in ["https://nnfc.recruiter.co.kr/career/job","https://katech.recruiter.co.kr/career/home","https://add.applyin.co.kr/jobs/","https://kari.applyin.co.kr/jobs/23500","https://recruit.incruit.com/kisti/job/","https://www.kriso.re.kr/board.es?mid=a10402030000&bid=0012","https://www.kopti.re.kr/ko/notice/employ.do"]:
    try:
        r=requests.get(u,timeout=25,headers=H);r.encoding=r.apparent_encoding
        print('##',u,r.status_code,len(r.text))
        k=0
        for m in re.finditer(r'<a[^>]+href="([^"#][^"]*)"[^>]*>(.*?)</a>',r.text,re.S):
            t=re.sub(r'<[^>]+>|\s+',' ',m[2]).strip()
            if len(t)>10 and re.search(r'채용|모집|공고|공개|직원|연구|\d{4}',t):
                print('  ',t[:50],'|',urljoin(u,m[1]).replace('&amp;','&')[-100:]);k+=1
                if k>=6:break
        if k==0:
            t=re.sub(r'<script.*?</script>|<style.*?</style>','',r.text,flags=re.S);t=re.sub(r'<[^>]+>',' ',t);print('  TEXT',re.sub(r'\s+',' ',t)[:300])
    except Exception as e: print(u,'ERR',str(e)[:60])
