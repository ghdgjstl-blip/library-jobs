import asyncio,re
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();ctx=await b.new_context(user_agent="Mozilla/5.0",ignore_https_errors=True)
        p=await ctx.new_page()
        reqs=[]
        p.on("response",lambda r: reqs.append((r.status,r.request.method,r.url)) if ("jobnotice" in r.url or "json" in r.url) else None)
        for u in ["https://kins.recruiter.co.kr/app/jobnotice/list","https://kins.recruiter.co.kr/career/jobs"]:
            try:
                await p.goto(u,timeout=30000,wait_until="domcontentloaded")
                try: await p.wait_for_load_state("networkidle",timeout=10000)
                except: pass
                t=await p.evaluate("document.body.innerText.slice(0,600)")
                a=await p.evaluate("""()=>Array.from(document.querySelectorAll('a[href]')).map(a=>[(a.textContent||'').replace(/\\s+/g,' ').trim(),a.href]).filter(x=>x[0].length>6).slice(0,25)""")
                print("==",u,p.url);print(t.replace("\n"," | "));[print(x) for x in a]
            except Exception as e: print("ERR",u,str(e)[:100])
        for r in reqs[:15]: print(r)
asyncio.run(main())
