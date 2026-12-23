import crawler as c
for u in ["https://cju.ac.kr/www/selectBbsNttList.do?bbsNo=883&key=4580","https://cju.ac.kr/www/selectBbsNttList.do?bbsNo=883&key=4580&pageIndex=1","https://www.cju.ac.kr/www/selectBbsNttList.do?bbsNo=883&key=4580&","https://cju.ac.kr/www/selectBbsNttList.do?key=4580&bbsNo=883","https://cju.ac.kr/www/selectBbsNttList.do?bbsNo=883&pageUnit=10&key=4580&"]:
    try: t=c.fetch(u); print("OK",len(t),u)
    except Exception as e: print("ERR",str(e)[:60],u)
