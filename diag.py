import requests,re
H={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36","Accept-Language":"ko"}
for rid in (55806680,55821165):
    for u in (f"https://www.saramin.co.kr/zf_user/jobs/relay/view?rec_idx={rid}",f"https://www.saramin.co.kr/zf_user/jobs/relay/view-ajax?rec_idx={rid}",f"https://www.saramin.co.kr/zf_user/jobs/view?rec_idx={rid}"):
        try:
            r=requests.get(u,headers=H,timeout=25,allow_redirects=True)
            t=r.text;print(u[-50:],r.status_code,r.url[-80:],len(t))
            for m in re.finditer(r'https?://[^"\'\s<>]+',t):
                h=m.group(0)
                if re.search(r"\.ac\.kr|\.go\.kr|\.or\.kr",h):print("   ",h[:160])
            txt=re.sub(r"\s+"," ",re.sub(r"<script.*?</script>|<style.*?</style>|<.*?>"," ",t,flags=re.S))
            i=txt.find("홈페이지");print("   TXT",txt[:200],"...",txt[max(0,i-100):i+200])
        except Exception as e:print(u[-50:],"ERR",e)
