import asyncio,json,re
from playwright.async_api import async_playwright
h=json.load(open('homepages.json',encoding='utf-8'))
names="강서대학교 광운대학교 삼육대학교 상명대학교 서울시립대학교 서울한영대학교 총신대학교 추계예술대학교 한국외국어대학교 한성대학교 한양대학교 한국예술종합학교 덕성여자대학교 동덕여자대학교 서울여자대학교 숙명여자대학교 동양미래대학교 배화여자대학교 삼육보건대학교 서울여자간호대학교 한양여자대학교 서강대학교 명지대학교 서경대학교 성공회대학교 명지전문대학 서일대학교 숭의여자대학교 인덕대학교".split()
K=re.compile(r"채용|인사|구인|직원|모집공고|교직원|공고")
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
                if K.search(t) and len(t)<45 and not hr.startswith('javascript') and hr not in seen:
                    seen.append(hr);o.append(t+" -> "+hr)
            return "== %s %s\n%s"%(n,u,"\n".join(o[:14]))
        except Exception as e: return "== %s ERR %s"%(n,str(e)[:70])
        finally: await p.close()
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();ctx=await b.new_context(user_agent="Mozilla/5.0",ignore_https_errors=True)
        sem=asyncio.Semaphore(8)
        for r in await asyncio.gather(*[one(ctx,sem,n) for n in names]): print(r,flush=True)
asyncio.run(main())
