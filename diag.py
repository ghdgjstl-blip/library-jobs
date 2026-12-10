import requests,json,concurrent.futures as cf
H={"User-Agent":"Mozilla/5.0","X-Requested-With":"XMLHttpRequest"}
ab="kimm kriss kasi kigam kisti kribb kari kaeri etri keri kims kier kict krri kfe kiost kist krict kiom kopri kfri kitox nsr kitech kiat kiser kosef kisdi kistep stepi kdi kiet kli kihasa kwdi nypi kice kedi krivet kipa kiep krei krihs kipf kcti keei kmi kict nrf koreahistory kinac kins kaist gist dgist unist kossa kriss2 kcl nfri nibr kcsc ibs ire kbsi kmi kmou kriss3 kbri kopo kiaps kisti2 kriibb krcf nre nrc".split()
def t(a):
    u="https://%s.recruiter.co.kr/app/jobnotice/list.json"%a
    try:
        r=requests.post(u,data={"currentPage":"1","pageSize":"30"},headers=H,timeout=12)
        j=r.json();L=j.get("list",[])
        op=[x["jobnoticeName"] for x in L if x.get("receiptState")=="접수중"]
        return "%s OK total=%s open=%d %s"%(a,j["pageUtil"]["recordCount"],len(op),op[:3])
    except Exception as e: return "%s -"%a
with cf.ThreadPoolExecutor(16) as ex:
    for x in ex.map(t,dict.fromkeys(ab)):
        if not x.endswith(" -"): print(x)
