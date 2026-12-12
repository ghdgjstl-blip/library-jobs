import requests,re
H={"User-Agent":"Mozilla/5.0"}
r=requests.get("https://gmsportal.korea.ac.kr/",headers=H,timeout=25);print(r.text[:2700])
for u in ("https://gmsportal.korea.ac.kr/njob/nPER3201Q/main.xrf","https://gmsportal.korea.ac.kr/modules/ngen/njob/NPER3201Q.xrf?menu_pgm_id=NJOB02.NPER3201Q.00&req_gbn=ext","https://gmsportal.korea.ac.kr/modules/ngen/njob/NPER3201Q.xrf?req_gbn=ext"):
    r=requests.get(u,headers=H,timeout=25);print(u[-70:],r.status_code,len(r.text),re.sub(r"\s+"," ",r.text)[:200])
