import asyncio,json,re
from playwright.async_api import async_playwright
h=json.load(open('homepages.json',encoding='utf-8'))
names="공주교육대학교 공주대학교 한국전통문화대학교 한국기술교육대학교 건양대학교 금강대학교 나사렛대학교 남서울대학교 백석대학교 선문대학교 세한대학교 순천향대학교 유원대학교 청운대학교 한서대학교 호서대학교 충남도립대학교 백석문화대학교 신성대학교 아주자동차대학교 연암대학교 혜전대학교 충북대학교 청주교육대학교 한국교원대학교 한국교통대학교 극동대학교 가톨릭꽃동네대학교 서원대학교 세명대학교 우석대학교 중원대학교 강동대학교 충북도립대학교 충북보건과학대학교 충청대학교".split()
K=re.compile(r"채용|구인|직원|교직원|모집공고")
async def one(ctx,sem,n):
    async with sem:
        u=h.get(n)
        if not u: return "== %s 홈페이지없음"%n
        p=await ctx.new_page()
        try:
            await p.goto(u,timeout=25000,wait_until="domcontentloaded")
            try: await p.wait_for_load_state("networkidle",timeout=7000)
            except: pass
            a=await p.evaluate("""()=>Array.from(document.querySelectorAll('a[href]')).map(a=>[(a.textContent||'').replace(/\\s+/g,' ').trim(),a.href])""")
            seen=[];o=[]
            for t,hr in a:
                if K.search(t) and not re.search("인사말|교직원 ?사칭|입찰|증명|메일|VPN|교수",t) and len(t)<45 and not hr.startswith('javascript') and hr not in seen:
                    seen.append(hr);o.append(t+" -> "+hr)
            return "== %s %s\n%s"%(n,u,"\n".join(o[:10]))
        except Exception as e: return "== %s ERR %s"%(n,str(e)[:60])
        finally: await p.close()
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();ctx=await b.new_context(user_agent="Mozilla/5.0",ignore_https_errors=True)
        sem=asyncio.Semaphore(8)
        for r in await asyncio.gather(*[one(ctx,sem,n) for n in names]): print(r,flush=True)
asyncio.run(main())
