import requests,re,time
from urllib.parse import urljoin
H={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120 Safari/537.36"}
for u in ["https://www.kitox.re.kr","https://www.krri.re.kr","https://www.kims.re.kr","https://www.kfe.re.kr","https://www.wikim.re.kr","https://www.nims.re.kr","https://www.kict.re.kr","https://www.etri.re.kr"]:
    try:
        r=requests.get(u,timeout=20,headers=H);r.encoding=r.apparent_encoding
        print('##',u,r.status_code)
        seen=set()
        for m in re.finditer(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>',r.text,re.S):
            t=re.sub(r'<[^>]+>|\s+',' ',m[2]).strip()
            if re.search(r'채용|인재|공고|인력',t) and m[1] not in seen and len(t)<30:
                seen.add(m[1]);print('  ',t,'|',urljoin(u,m[1]))
    except Exception as e: print(u,'ERR',str(e)[:60])
for u in ["https://etri.fairy.im","https://kict.fairy.im"]:
    r=requests.get(u,timeout=20,headers=H);print('##',u)
    for m in list(re.finditer(r'href="([^"]*(?:notice|job|recruit)[^"]*)"',r.text))[:15]: print('  ',m[1])
    t=re.sub(r'<script.*?</script>|<style.*?</style>','',r.text,flags=re.S);t=re.sub(r'<[^>]+>',' ',t);print(re.sub(r'\s+',' ',t)[:500])
