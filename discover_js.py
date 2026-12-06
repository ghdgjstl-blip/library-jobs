"""자바스크립트로 메뉴가 그려지는 대학용 게시판 탐색(헤드리스 브라우저). discover.py가 못 찾은 학교만 처리한다."""
import asyncio, json, re
from urllib.parse import urljoin, urlparse
from playwright.async_api import async_playwright
import discover as D

TO = 20000


async def anchors(page):
    for _ in range(3):   # 페이지가 이동 중이면 잠시 기다렸다 다시 읽는다
        try:
            return await _anchors(page)
        except Exception:
            await asyncio.sleep(1.5)
    return []


async def _anchors(page):
    return await page.evaluate("""() => Array.from(document.querySelectorAll('a[href]')).map(a => [(a.textContent||'').replace(/\\s+/g,' ').trim(), a.href])""")


async def load(ctx, url):
    page = await ctx.new_page()
    try:
        await page.goto(url, timeout=TO, wait_until="domcontentloaded")
        try:
            await page.wait_for_load_state("networkidle", timeout=8000)
        except Exception:
            pass
        return page
    except Exception:
        await page.close()
        return None


async def score(ctx, url):
    page = await load(ctx, url)
    if not page:
        return -1
    try:
        n = s = 0
        for t, _ in await anchors(page):
            if len(t) < 6:
                continue
            if D.REC.search(t):
                n += 1
                if D.STAFF.search(t):
                    s += 1
        return n + s
    finally:
        await page.close()


async def work(ctx, r, sem):
    async with sem:
        name, home = r["name"], r.get("home") or D.HOME.get(r["name"])
        if not home:
            return r
        page = await load(ctx, home)
        if not page:
            r["note"] = "브라우저로도 홈페이지 열기 실패"
            return r
        cands, hubs = {}, []
        try:
            base = page.url
            root = urlparse(base).netloc.split(".", 1)[-1]
            for t, h in await anchors(page):
                h = h.split("#")[0]
                if not h.startswith("http") or not urlparse(h).netloc.endswith(root):
                    continue
                if D.MENU.search(t) and len(t) < 25:
                    cands[h] = cands.get(h, 0) + (3 if "채용" in t else 1)
                elif D.HREF_KW.search(h) and not re.search(r"\.(pdf|hwp|zip|jpg|png)$", h, re.I):
                    cands.setdefault(h, 0)
                if D.HUB.search(t) and len(t) < 15:
                    hubs.append(h)
        finally:
            await page.close()
        for h in list(dict.fromkeys(hubs))[:4]:
            p2 = await load(ctx, h)
            if not p2:
                continue
            try:
                for t, u in await anchors(p2):
                    u = u.split("#")[0]
                    if u.startswith("http") and D.MENU.search(t) and len(t) < 25:
                        cands[u] = cands.get(u, 0) + (3 if "채용" in t else 1)
            finally:
                await p2.close()
        best = (0, None)
        for u, _ in sorted(cands.items(), key=lambda x: -x[1])[:10]:
            sc = await score(ctx, u)
            if sc > best[0]:
                best = (sc, u)
        if best[1] and best[0] >= 3:
            r.pop("fail", None)
            r["url"], r["score"], r["js"] = best[1], best[0], True
        else:
            r["cands"] = list(cands)[:5]
        return r


async def main():
    d = json.load(open("discovered.json", encoding="utf-8"))
    todo = [r for r in d if not r.get("url") and r.get("home")]
    sem = asyncio.Semaphore(6)
    async with async_playwright() as p:
        br = await p.chromium.launch()
        ctx = await br.new_context(ignore_https_errors=True, locale="ko-KR",
                                   user_agent=D.UA["User-Agent"])
        res = await asyncio.gather(*[work(ctx, r, sem) for r in todo], return_exceptions=True)
        print("오류로 건너뜀:", sum(1 for x in res if isinstance(x, Exception)))
        await br.close()
    json.dump(d, open("discovered.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(sum(1 for r in d if r.get("url")), "/", len(d), "(브라우저로 추가", sum(1 for r in todo if r.get("js")), ")")


if __name__ == "__main__":
    asyncio.run(main())
