import json, re, crawler as c
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor
d=json.load(open("docs/jobs.json"))["jobs"]
def one(i):
    j=d[i]
    try:
        h=c.fetch(j["link"] if j.get("link") and "alio" not in j["url"] else j["url"])
        s=BeautifulSoup(h,"html.parser"); t=" ".join(s.get_text(" ").split())
    except Exception as e:
        return i,"ERR "+str(e)[:50]
    sn=[]
    for m in re.finditer(r"접수\s*기간|접수\s*기한|모집\s*기간|지원\s*기간|공고\s*기간|제출\s*기간|마감|까지",t):
        sn.append(t[max(0,m.start()-15):m.start()+60]); 
        if len(sn)>=3: break
    return i," || ".join(sn)
with ThreadPoolExecutor(6) as ex:
    for i,r in ex.map(one,range(len(d))):
        print("R",i,d[i]["title"][:28],"| DL",d[i].get("deadline"),"|",r)
