import requests, time, crawler as c, urllib3
urllib3.disable_warnings()
u="https://job.alio.go.kr/recruit.do"
for i in range(4):
    for m in ("GET","POST"):
        t=time.time()
        try:
            if m=="GET": r=requests.get(u,headers=c.hdr(u),timeout=25,verify=False)
            else: r=requests.post(u,data={'pageNo':'1','s_date':'2026.11.01','e_date':'2026.12.17','detail_code':['R600002'],'pageSet':'50'},headers=c.hdr(u),timeout=25,verify=False)
            print(i,m,r.status_code,len(r.text),round(time.time()-t,1),r.text.count('recruitview'))
        except Exception as e: print(i,m,'ERR',type(e).__name__,round(time.time()-t,1))
    time.sleep(8)
