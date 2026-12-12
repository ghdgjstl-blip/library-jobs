import re,requests
H={"User-Agent":"Mozilla/5.0"}
def g(u,**k):
    try:
        r=requests.get(u,headers=H,timeout=25,**k);return r.status_code,r.url,r.text
    except Exception as e:return 0,u,str(e)
for sq in (36690,36688):
    u=f"https://lis.kku.ac.kr/cms/FR_CON/BoardView.do?SITE_NO=62&BOARD_SEQ=10&MENU_ID=370&BBS_SEQ={sq}"
    s,_,t=g(u);print("KKU",sq,s,len(t))
    i=t.find("채용");print(re.sub(r"\s+"," ",re.sub(r"<script.*?</script>","",t,flags=re.S))[:0])
    for m in re.finditer(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>',t,re.S):
        h=m.group(1)
        if h.startswith("http") and "kku.ac.kr" not in h or "download" in h.lower() or "FileDown" in h:
            print("  LINK",h,re.sub(r"<.*?>","",m.group(2)).strip()[:60])
    b=re.search(r'(view_cont|board_view|bbs_view|contents?)[^>]*>(.*?)</div>',t,re.S)
    txt=re.sub(r"<.*?>"," ",t);txt=re.sub(r"\s+"," ",txt)
    k=txt.find("아주대") if sq==36690 else txt.find("대덕대")
    print("  TXT",txt[max(0,k-100):k+700])
for u in ("https://gmsportal.korea.ac.kr/njob/nPER3201Q/list.do","https://gmsportal.korea.ac.kr/","https://gmsportal.korea.ac.kr/njob/nPER3201Q/main.do","https://gmsportal.korea.ac.kr/modules/ngen/njob/NPER3202Q.xrf?menu_pgm_id=NJOB02.NPER3202Q.00&recruit_noti_no=719320262R0133010001&req_gbn=ext"):
    s,fu,t=g(u);print("KU",u[-60:],s,fu[-60:],len(t),re.sub(r"\s+"," ",re.sub(r"<.*?>"," ",t))[:150])
