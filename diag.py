import requests,re,urllib3
urllib3.disable_warnings()
H={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36","Accept-Language":"ko"}
U="""https://www.gachon.ac.kr/kor/4008/subview.do
https://www.hallym.ac.kr/hallym/1137/subview.do
https://daejin.ac.kr/daejin/1007/subview.do
https://www.sogang.ac.kr/ko/story/notification-general?page=1&option=TITLE&keyword=%EC%B1%84%EC%9A%A9
https://www.skuniv.ac.kr/notice?term=%EC%B1%84%EC%9A%A9%EA%B3%B5%EC%A7%80
https://www.kentech.ac.kr/submenu.do?menuurl=jqT3e4f8LlSqyw5r7LOGhQ%3D%3D&
https://jj.ac.kr/jj/community/notice07.do?mode=list&article.offset=0
https://www.bu.ac.kr/applicant/9108/subview.do
https://www.bufs.ac.kr/bbs/board.php?bo_table=notice_rec
https://job.hanbat.ac.kr/campusRecrtInfo/a/m/getCampusRecrtInfo.do""".split()
for u in U:
    print("=====",u)
    try:
        r=requests.get(u,headers=H,timeout=25,verify=False);print(r.status_code,len(r.text))
        n=0
        for m in re.finditer(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>',r.text,re.S):
            t=re.sub(r"\s+"," ",re.sub(r"<.*?>","",m.group(2))).strip()
            if len(t)>8 and re.search("채용|모집|공고|직원",t) and not re.search("입학|학생",t[:6]):
                print("  ",m.group(1)[:90],"|",t[:55]);n+=1
                if n>=5:break
    except Exception as e:print("ERR",str(e)[:100])
