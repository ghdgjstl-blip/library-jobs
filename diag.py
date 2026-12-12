import requests,re
r=requests.get("https://www.ddu.ac.kr/bbs/MN000000000114/list.htm",headers={"User-Agent":"Mozilla/5.0"},timeout=25)
print(r.status_code,len(r.text))
for m in re.finditer(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>',r.text,re.S):
    t=re.sub(r"<.*?>","",m.group(2)).strip()
    if t and ("채용" in t or "사서" in t or "view" in m.group(1)):print(m.group(1)[:100],"|",t[:60])
