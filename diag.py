import asyncio,re
from playwright.async_api import async_playwright
U=["https://hyu.careerlink.kr/jobs","https://apply.sogang.ac.kr/","https://www.semyung.ac.kr/prog/vwBoard/bbs05/kor/sub08_02_07/list.do","https://research.uos.ac.kr/notice?field_notice_category_target_id=209","https://www.hufs.ac.kr/hufs/11284/subview.do"]
async def one(ctx,u):
    p=await ctx.new_page()
    try:
        await p.goto(u,timeout=30000,wait_until="domcontentloaded")
        try: await p.wait_for_load_state("networkidle",timeout=8000)
        except: pass
        a=await p.evaluate("""()=>Array.from(document.querySelectorAll('a[href]')).map(a=>[(a.textContent||'').replace(/\\s+/g,' ').trim(),a.href])""")
        t=await p.evaluate("document.body.innerText.slice(0,500)")
        o=[x+" -> "+h for x,h in a if 8<len(x)<90 and not h.startswith('javascript')]
        return "== %s\nTEXT: %s\n%s"%(u,t.replace("\n"," | ")[:300],"\n".join(o[:40]))
    except Exception as e: return "== %s ERR %s"%(u,str(e)[:100])
    finally: await p.close()
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();ctx=await b.new_context(user_agent="Mozilla/5.0",ignore_https_errors=True)
        for r in await asyncio.gather(*[one(ctx,u) for u in U]): print(r,flush=True)
asyncio.run(main())
