import requests,re,time
H={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120 Safari/537.36"}
c=["kisti.recruiter.co.kr","etri.recruiter.co.kr","kict.recruiter.co.kr","krri.recruiter.co.kr","kims.recruiter.co.kr","kbsi.recruiter.co.kr","kier.recruiter.co.kr","kaeri.recruiter.co.kr","kasi.recruiter.co.kr","kist.recruiter.co.kr","krict.recruiter.co.kr","kiost.recruiter.co.kr","kriss.recruiter.co.kr","kfe.recruiter.co.kr","wikim.recruiter.co.kr","kit.recruiter.co.kr","kitox.recruiter.co.kr","gtc.recruiter.co.kr","krihs.recruiter.co.kr","kipa.recruiter.co.kr","kiat.recruiter.co.kr","etri.fairy.im","kict.fairy.im","kari.applyin.co.kr","kisti.recruitment.kr","kitox.re.kr","www.kitox.re.kr","www.etri.re.kr","www.kict.re.kr","www.krri.re.kr","www.kisti.re.kr","www.kims.re.kr","www.kari.re.kr","www.kfe.re.kr","www.wikim.re.kr","www.nsr.re.kr","www.nims.re.kr"]
for x in c:
    try:
        r=requests.get("https://"+x,timeout=15,headers=H)
        t=re.search(r"<title>(.*?)</title>",r.text,re.S)
        print(x,r.status_code,(re.sub(r'\s+',' ',t.group(1))[:50] if t else ''),len(r.text))
    except Exception as e: print(x,'ERR',str(e)[:50])
    time.sleep(1.5)
