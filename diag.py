import asyncio,re
from playwright.async_api import async_playwright
D="kimm.re.kr kasi.re.kr kigam.re.kr kribb.re.kr kari.re.kr etri.re.kr keri.re.kr kict.re.kr krri.re.kr nfri.re.kr kiost.ac.kr kist.re.kr krict.re.kr kiom.re.kr kriss.re.kr kisti.re.kr kier.re.kr kaeri.re.kr wikim.re.kr nsr.re.kr kitox.re.kr kbsi.re.kr kitech.re.kr kopri.re.kr kfri.re.kr kins.re.kr kinac.re.kr add.re.kr".split()
K=re.compile(r"채용|인재|공고|Recruit|recruit|career|Career|입사")
async def one(ctx,sem,d):
    async with sem:
        p=await ctx.new_page()
        for pre in ("https://www.","https://"):
            try:
                await p.goto(pre+d,timeout=25000,wait_until="domcontentloaded")
                try: await p.wait_for_load_state("networkidle",timeout=6000)
                except: pass
                a=await p.evaluate("""()=>Array.from(document.querySelectorAll('a[href]')).map(a=>[(a.textContent||'').replace(/\\s+/g,' ').trim(),a.href])""")
                o=[];seen=set()
                for t,h in a:
                    if (K.search(t) or re.search(r"recruit|career|job|employ",h)) and len(t)<40 and h not in seen and not h.startswith("javascript"):
                        seen.add(h);o.append(t+" -> "+h)
                await p.close()
                return "== %s (%s)\n%s"%(d,p.url[:50],"\n".join(o[:8]))
            except Exception as e: err=str(e)[:60]
        await p.close();return "== %s ERR %s"%(d,err)
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch();ctx=await b.new_context(user_agent="Mozilla/5.0",ignore_https_errors=True,locale="ko-KR")
        sem=asyncio.Semaphore(8)
        for r in await asyncio.gather(*[one(ctx,sem,d) for d in D]): print(r,flush=True)
asyncio.run(main())
