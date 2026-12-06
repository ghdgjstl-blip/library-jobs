import json,re,requests
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
h=json.load(open('homepages.json',encoding='utf-8'))
names="서강대학교 서울시립대학교 충남대학교 전남대학교 아주대학교 부산대학교 한국외국어대학교 숭실대학교 인하대학교 경북대학교 전북대학교 강원대학교 충북대학교 제주대학교 서울대학교 한양대학교 건국대학교 세종대학교 단국대학교 가톨릭대학교 부경대학교 경상국립대학교 순천대학교 목포대학교 군산대학교".split()
K=re.compile(r"채용|인사|공고|직원|모집")
def f(n):
    u=h.get(n)
    if not u: return n+" 없음"
    out=[]
    try:
        r=requests.get(u,timeout=20,headers={"User-Agent":"Mozilla/5.0"});r.encoding=r.apparent_encoding
        s=BeautifulSoup(r.text,"html.parser")
        for a in s.find_all("a",href=True):
            t=a.get_text(" ",strip=True)
            if K.search(t) and len(t)<40 and not a['href'].startswith('javascript'):
                out.append(t+" -> "+requests.compat.urljoin(r.url,a['href']))
    except Exception as e: out.append("ERR "+str(e)[:80])
    return "== "+n+" "+u+"\n"+"\n".join(dict.fromkeys(out[:25]))
with ThreadPoolExecutor(12) as ex:
    for x in ex.map(f,names): print(x,flush=True)
