import requests,re
from urllib.parse import urljoin
H={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120 Safari/537.36"}
def show(u,n=8):
    try:
        r=requests.get(u,timeout=25,headers=H);r.encoding=r.apparent_encoding
        print('##',u,r.status_code,len(r.text))
        k=0
        for m in re.finditer(r'<a[^>]+href="([^"#][^"]*)"[^>]*>(.*?)</a>',r.text,re.S):
            t=re.sub(r'<[^>]+>|\s+',' ',m[2]).strip()
            if len(t)>12 and re.search(r'채용|모집|공고|공개',t):
                print('  ',t[:50],'|',urljoin(u,m[1]).replace('&amp;','&')[:140]);k+=1
                if k>=n:break
        return r.text
    except Exception as e: print(u,'ERR',str(e)[:60])
for u in ["https://kit.fairy.im/","https://kit.fairy.im/jobnotice","https://kit.fairy.im/jobnotices","https://etri.fairy.im/jobnotice","https://www.kims.re.kr/v17/bbx/board.php?bx_table=03_05","https://www.krri.re.kr/web/contents/krri030502.do","https://www.kfe.re.kr/board.es?mid=a10304010000&bid=0013","https://www.nims.re.kr/noticeYard/post/recruit","https://www.kict.re.kr/announcementRecruitWeb/getAnnouncementRecruitList.es?mid=a10513030000","https://www.wikim.re.kr/","https://www.etri.re.kr/kor/bbs/list.etri?b_board_id=ETRI39"]:
    t=show(u)
    if u.endswith('kit.fairy.im/') and t: print(re.findall(r'href="([^"]+)"',t)[:30])
    if u.endswith('wikim.re.kr/') and t: print([ (re.sub(r'<[^>]+>','',a)[:20],b) for b,a in re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>',t,re.S) if '채용' in a or 'recruit' in b.lower()][:10])
