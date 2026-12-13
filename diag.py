import requests,re
r=requests.get("https://www.bufs.ac.kr/bbs/board.php?bo_table=notice_rec",headers={"User-Agent":"Mozilla/5.0"},timeout=30)
h=r.text
i=h.find('wr_id=418')
print(h[i-600:i+900])
r=requests.get("https://www.bufs.ac.kr/bbs/board.php?bo_table=notice_rec&wr_id=413",headers={"User-Agent":"Mozilla/5.0"},timeout=30)
for m in re.finditer(r'(view_file|bo_v_|download|\.hwp|\.pdf|<img[^>]+src="[^"]*(data|file)[^"]*")',r.text): print(r.text[max(0,m.start()-100):m.start()+200].replace('\n',' '));print('==')
