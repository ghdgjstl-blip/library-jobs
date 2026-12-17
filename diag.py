import json, requests, urllib3, concurrent.futures as cf
urllib3.disable_warnings()
L=json.load(open('labels_tmp.json'))
H={"User-Agent":"Mozilla/5.0"}
def t(u):
    try:
        r=requests.get(u,headers=H,timeout=12,verify=False,allow_redirects=True)
        return r.status_code,len(r.text),r.url
    except Exception as e: return 'ERR',0,type(e).__name__
def one(x):
    n,l=x; res={}
    for k,u in (("rec",f"https://{l}.recruiter.co.kr/career/job"),("inc",f"https://recruit.incruit.com/{l}/job/"),("app",f"https://{l}.applyin.co.kr/jobs/")):
        res[k]=t(u)
    return n,l,res
with cf.ThreadPoolExecutor(8) as ex:
    for n,l,res in ex.map(one,L):
        hit={k:v for k,v in res.items() if v[0]==200 and v[1]>3000}
        if hit: print(n,l,hit)
print('done')
