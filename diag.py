import re, requests, urllib3, crawler as c
from bs4 import BeautifulSoup
urllib3.disable_warnings()
def look(name,u):
    print('==',name,u)
    try:
        r=requests.get(u,headers=c.hdr(u),timeout=30,verify=False,allow_redirects=True); r.encoding=r.apparent_encoding or 'utf-8'
        print(' ',r.status_code,len(r.text),r.url)
        s=BeautifulSoup(r.text,'html.parser')
        for a in s.find_all('a',href=True):
            t=' '.join(a.get_text(' ',strip=True).split())
            if re.search(r'채용|공고|모집|직원|교직원|임용',t) and len(t)<70: print('   ',t[:50],'|',a['href'][:90])
    except Exception as e: print('  ERR',type(e).__name__,str(e)[:90])
look('청주대 현재','https://www.cju.ac.kr/www/selectBbsNttList.do?bbsNo=1624&key=8573&')
look('청주대 홈','https://www.cju.ac.kr/')
look('전남과학대 현재','https://www.cntu.ac.kr/menu.es?mid=a20601040000')
look('전남과학대 홈','https://www.cntu.ac.kr/')
look('영산선학','https://youngsan.ac.kr/bbs/board.php?bo_table=info4')
look('영산선학 홈','https://youngsan.ac.kr/')
look('명지대','https://www.mju.ac.kr/bbs/mjukr/141/artclList.do')
look('목원대','https://www.mokwon.ac.kr/kr/html/sub06/0601.html?mode=L&GotoPage=1')
look('원자력안전기술원','https://kins.recruiter.co.kr')
