import json, re, traceback, crawler as c
from bs4 import BeautifulSoup
J=json.load(open('docs/jobs.json')); J=J['jobs'] if isinstance(J,dict) else J
def pick(sub): return next((j for j in J if sub in j['title']),None)
for sub in ["건국대학교 연구처 공동기기원","특성화 선도대학 육성사업 관련","창업보육센터 한시","행정원 라급","한성공지","스마트모빌리티공학과 행정직원","상명대학교산학협력단 무기계약직"]:
    j=pick(sub)
    if not j: print("없음",sub); continue
    print("==",j['school'],j['title'][:30],'date=',j.get('date'),'first=',j.get('first_seen'),j['url'][:90])
    try:
        html=c.fetch(j['url']); soup=BeautifulSoup(html,'html.parser'); txt=soup.get_text(' ')
        flat=' '.join(txt.split())
        posted=j.get('date') or j.get('first_seen')
        print(' page dl:',repr(c.deadline_from_text(txt,posted)),'len',len(flat))
        for m in list(re.finditer(r'접수|마감|기간',flat))[:3]: print('   ..',flat[max(0,m.start()-40):m.start()+110])
        ls=c.attach_links(soup,j['url']); print(' links:',ls[:4])
        for u in ls[:3]:
            try:
                b=c.fetch_bytes(u); print('  bytes',len(b),b[:4])
                t=c.text_from_bytes(b); print('   text',len(t),repr(c.deadline_from_text(t,posted)), ' '.join(t.split())[:120])
            except Exception as e: print('   ERR',type(e).__name__,str(e)[:120])
    except Exception as e: print(' ERR',type(e).__name__,str(e)[:100])
