import requests,re
c="etri kisti kict krri kims kari kfe nims wikim nsr kit gtc kei krihs koti kipa klri kicj kinu krivet kicce kiat nrf aks kaist kriss kbsi kigam krict kiom kimm kier kaeri kasi kitech kist ibs kbri ktl kitox kiost kriss kofst kiee kosef keit kdi kiep kosi nanoint kihasa nrich krcf kofac kirs kirsh kicet kiisc kisa krei nihc krmi kmi kcmi kric kita kistep kibi kmcric kodi hira".split()
for x in c:
    try:
        r=requests.get(f"https://{x}.recruiter.co.kr",timeout=12,headers={"User-Agent":"Mozilla/5.0"})
        t=re.search(r"<title>(.*?)</title>",r.text,re.S)
        print(x,r.status_code,(t.group(1).strip()[:50] if t else ''),len(r.text))
    except Exception as e: print(x,'ERR',str(e)[:40])
