import requests, re, crawler as c, urllib3
urllib3.disable_warnings()
U=["https://job.alio.go.kr/recruit.do","https://job.alio.go.kr/recruit.do?pageNo=1&s_date=2026.12.01&e_date=2026.12.31","https://www.alio.go.kr/main.do","https://job.alio.go.kr/","https://www.gojobs.go.kr/apmList.do?menuNo=401","https://www.alioplus.go.kr/news/recruitList.do",
"https://www.korea.kr/archive/recruitInfoList.do","https://apis.data.go.kr/1051000/recruitment/list","https://job.incruit.com/jobdb_list/searchjob.asp?occ1=170&ct=3","https://www.jobkorea.co.kr/recruit/joblist?menucode=duty&duty=1000023","https://www.saramin.co.kr/zf_user/search?searchword=%EB%8F%84%EC%84%9C%EA%B4%80+%EC%82%AC%EC%84%9C","https://www.catch.co.kr/NCS/RecruitSearch","https://www.worknet.go.kr/"]
for u in U:
    try:
        r=requests.get(u,headers=c.hdr(u),timeout=20,verify=False)
        t=re.search(r"<title>(.*?)</title>",r.text,re.S)
        print(r.status_code,len(r.text),u,'|',(t.group(1).strip()[:50] if t else ''), '| recruitview' , r.text.count('recruitview'))
    except Exception as e: print('ERR',u,type(e).__name__,str(e)[:70])
