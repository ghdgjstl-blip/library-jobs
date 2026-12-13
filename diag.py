import requests,re
for i in (418,413,409,408,400,395):
    r=requests.get(f"https://www.bufs.ac.kr/bbs/board.php?bo_table=notice_rec&wr_id={i}",headers={"User-Agent":"Mozilla/5.0"},timeout=30)
    t=re.sub(r'<script.*?</script>|<style.*?</style>','',r.text,flags=re.S)
    t=re.sub(r'<[^>]+>',' ',t);t=re.sub(r'\s+',' ',t)
    k=t.find('제목') 
    print(i,r.status_code,len(t));print(t[:100]);
    for m in re.finditer(r'(접수|기간|마감|기한|지원)',t):
        print('  ..',t[max(0,m.start()-30):m.start()+80]);
    print('-----')
