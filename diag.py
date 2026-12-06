import requests
for h in [{}, {"X-Requested-With":"XMLHttpRequest","Referer":"https://gmsportal.korea.ac.kr/modules/ngen/njob/NPER3201Q.xrf?menu_pgm_id=NJOB02.NPER3201Q.00"}]:
    try:
        s=requests.Session()
        s.get("https://gmsportal.korea.ac.kr/recruit/index_staff.jsp",timeout=20,verify=False)
        r=s.post("https://gmsportal.korea.ac.kr/njob/nPER3201Q/list.do",data={"strReqMenuPgmId":"NJOB02.NPER3201Q.00","page_cnt":"50","start_page":"1","end_page":"50","campus":"","title":"","apply_id":""},headers=h,timeout=30,verify=False)
        print(r.status_code,r.headers.get("content-type"),len(r.text),repr(r.text[:300]))
    except Exception as e: print("ERR",e)
