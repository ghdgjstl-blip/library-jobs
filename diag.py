import json, traceback, crawler as c
from bs4 import BeautifulSoup
J=json.load(open('docs/jobs.json')); J=J['jobs'] if isinstance(J,dict) else J
def pick(sub): return next((j for j in J if sub in j['title']),None)
for sub in ["관평도서관 직원","김천대학교 도서관 사서직","공동기기원 연구행정","우송정보대학","특성화 선도대학 육성사업 관련"]:
    j=pick(sub)
    if not j: print("없음",sub); continue
    print("==",j['school'],j['title'][:30],'date=',j.get('date'),'first=',j.get('first_seen'))
    try:
        html=c.fetch(j['url']); soup=BeautifulSoup(html,'html.parser'); txt=soup.get_text(' ')
        posted=j.get('date') or j.get('first_seen')
        print(' page dl:',repr(c.deadline_from_text(txt,posted)),'len',len(txt))
        ls=c.attach_links(soup,j['url']); print(' links:',ls[:4])
        for u in ls[:3]:
            try:
                b=c.fetch_bytes(u); print('  ',u[-60:],'bytes',len(b),b[:4])
                t=c.text_from_bytes(b); print('   text',len(t),repr(c.deadline_from_text(t,posted)), ' '.join(t.split())[:150])
            except Exception as e: print('   ERR',type(e).__name__,str(e)[:120])
    except Exception: traceback.print_exc()
# jinhakpro 목록 구조
import requests
for u in ["https://www.jinhakpro.com/recruit","https://www.jinhakpro.com/recruit/45167"]:
    try:
        r=requests.get(u,headers=c.hdr(u),timeout=20); print(u,r.status_code,len(r.text)); 
        import re
        print(re.findall(r'<script[^>]*src="([^"]+)"',r.text)[:8]); print(re.findall(r'(?:api|/v\d)[^"\']{3,60}',r.text)[:10]); print(r.text[:300].replace('\n',' '))
        print('__NEXT_DATA__' in r.text, r.text.count('/recruit/'))
    except Exception as e: print(u,'ERR',e)
