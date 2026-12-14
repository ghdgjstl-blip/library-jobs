import requests,re,time
from urllib.parse import urljoin
H={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120 Safari/537.36"}
hp="www.add.re.kr www.kanc.re.kr www.kriso.re.kr www.kisti.re.kr www.nfs.go.kr www.kopti.re.kr www.kiro.re.kr www.rist.re.kr www.katech.re.kr www.kcl.re.kr www.ktl.re.kr www.ktc.re.kr www.fiti.re.kr www.ktr.or.kr www.kimm.re.kr www.dgmif.re.kr www.gumi.re.kr www.kiip.re.kr www.innopolis.or.kr www.nstmc.go.kr www.science.go.kr www.kofac.re.kr www.kistep.re.kr www.dips.or.kr www.kcarbon.or.kr www.gjtp.or.kr www.jbtp.or.kr www.dtp.or.kr www.btp.or.kr www.ctp.or.kr www.gbtp.or.kr www.gbsa.or.kr www.k-water.re.kr".split()
for h in hp:
    u="https://"+h
    try:
        r=requests.get(u,timeout=15,headers=H);r.encoding=r.apparent_encoding
        out=[];seen=set()
        for m in re.finditer(r'<a[^>]+href="([^"#][^"]*)"[^>]*>(.*?)</a>',r.text,re.S):
            t=re.sub(r'<[^>]+>|\s+',' ',m[2]).strip()
            if re.search(r'채용|인재|공고',t) and len(t)<25 and m[1] not in seen:
                seen.add(m[1]);out.append(t+'|'+urljoin(u,m[1]).replace('&amp;','&')[:110])
        print(h,r.status_code,out[:3])
    except Exception as e: print(h,'ERR',str(e)[:40])
    time.sleep(0.5)
