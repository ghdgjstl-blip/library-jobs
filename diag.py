import requests,re,json
H={"User-Agent":"Mozilla/5.0","X-Requested-With":"XMLHttpRequest","Referer":"https://kins.recruiter.co.kr/app/jobnotice/list"}
r=requests.get("https://kins.recruiter.co.kr/app/jobnotice/list",headers=H,timeout=30)
print("GET",r.status_code,len(r.text),"jobnoticeSn" in r.text, re.findall(r"jobnoticeSn=\d+",r.text)[:5])
for d in [{}, {"pageIndex":"1"}, {"currentPage":"1","pageSize":"20"}]:
    r=requests.post("https://kins.recruiter.co.kr/app/jobnotice/list.json",data=d,headers=H,timeout=30)
    print("POST",d,r.status_code,len(r.text),r.text[:700].replace("\n"," "))
