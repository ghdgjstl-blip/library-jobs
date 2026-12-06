"""대학 채용 게시판 자동 탐색: 학교명 -> 검색으로 홈페이지 -> 홈페이지 링크 중 채용/공지 게시판 후보 -> 채용글이 많은 게시판 선택"""
import json, re, sys, time, concurrent.futures
from urllib.parse import urljoin, urlparse, quote
import requests, urllib3
from bs4 import BeautifulSoup
urllib3.disable_warnings()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
      "Accept-Language": "ko-KR,ko;q=0.9"}
REC = re.compile(r"채용|모집|임용|공고")
STAFF = re.compile(r"직원|계약직|기간제|행정|사무|조교|사서|도서관")
MENU = re.compile(r"채용|인사|공고|공지|새소식|알림|소식")
BAD_DOM = re.compile(r"namu|wikipedia|tistory|naver|daum|youtube|facebook|instagram|jobkorea|saramin|incruit|albamon|linkareer|jasoseol|jobplanet|korea\.kr|go\.kr|or\.kr|co\.kr|\.com")


def get(url, to=15):
    r = requests.get(url, headers=UA, timeout=to, verify=False)
    r.raise_for_status()
    r.encoding = r.apparent_encoding or "utf-8"
    return r.text


def search(q):
    outs = []
    for u in ("https://www.bing.com/search?q=" + quote(q) + "&setlang=ko",
              "https://html.duckduckgo.com/html/?q=" + quote(q)):
        try:
            soup = BeautifulSoup(get(u), "html.parser")
            for a in soup.select("li.b_algo h2 a, a.result__a"):
                h = a.get("href", "")
                m = re.search(r"uddg=([^&]+)", h)
                if m:
                    from urllib.parse import unquote
                    h = unquote(m[1])
                if h.startswith("http"):
                    outs.append(h)
            if outs:
                break
        except Exception:
            continue
    return outs


def clean(n):
    return re.sub(r"\(.*?\)", "", n).strip()


def score_page(url):
    try:
        html = get(url)
    except Exception:
        return -1, 0
    soup = BeautifulSoup(html, "html.parser")
    n = s = 0
    for a in soup.find_all("a"):
        t = " ".join(a.get_text(" ", strip=True).split())
        if len(t) < 6:
            continue
        if REC.search(t):
            n += 1
            if STAFF.search(t):
                s += 1
    return n + s, n


def wikidata_site(kw):
    """위키데이터에서 학교 공식 홈페이지(P856)를 찾는다"""
    api = "https://www.wikidata.org/w/api.php"
    H = {"User-Agent": "library-jobs-bot/1.0 (https://github.com/ghdgjstl-blip/library-jobs)"}
    r = requests.get(api, params={"action": "wbsearchentities", "search": kw, "language": "ko", "uselang": "ko", "type": "item", "limit": 5, "format": "json"}, headers=H, timeout=15)
    ids = [x["id"] for x in r.json().get("search", []) if x.get("label", "").replace(" ", "") == kw.replace(" ", "")] or [x["id"] for x in r.json().get("search", [])[:2]]
    if not ids:
        return None
    r = requests.get(api, params={"action": "wbgetentities", "ids": "|".join(ids), "props": "claims", "format": "json"}, headers=H, timeout=15)
    for i in ids:
        for c in r.json().get("entities", {}).get(i, {}).get("claims", {}).get("P856", []):
            try:
                u = c["mainsnak"]["datavalue"]["value"]
            except KeyError:
                continue
            if urlparse(u).netloc.lower().endswith(".ac.kr"):
                return u
    return None


HOME = json.load(open("homepages.json", encoding="utf-8"))


def homepage_of(name):
    if name in HOME:
        return HOME[name], None
    kw = clean(name)
    try:
        u = wikidata_site(kw)
        if u:
            return urlparse(u).scheme + "://" + urlparse(u).netloc.lower(), u
    except Exception:
        pass
    for q in (kw + " 홈페이지", kw + " 직원 채용 공고"):
        for u in search(q):
            host = urlparse(u).netloc.lower()
            if host.endswith(".ac.kr") and not BAD_DOM.search(host):
                return urlparse(u).scheme + "://" + host, u
    return None, None


def find_board(name):
    home, hit = homepage_of(name)
    res = {"name": name, "home": home}
    if not home:
        res["fail"] = "홈페이지 못 찾음"
        return res
    cands = {}
    if hit and REC.search(hit + ""):
        cands[hit] = 5
    try:
        soup = BeautifulSoup(get(home), "html.parser")
        for a in soup.find_all("a", href=True):
            t = " ".join(a.get_text(" ", strip=True).split())
            h = urljoin(home + "/", a["href"])
            if h.startswith("http") and urlparse(h).netloc.endswith(urlparse(home).netloc.split(".", 1)[-1]) and MENU.search(t) and len(t) < 20:
                cands.setdefault(h, 0)
                cands[h] += 3 if "채용" in t else 1
    except Exception as e:
        res["note"] = "홈페이지 열기 실패: " + str(e)[:80]
    best = (0, None, 0)
    for u, _ in sorted(cands.items(), key=lambda x: -x[1])[:10]:
        sc, n = score_page(u)
        if sc > best[0]:
            best = (sc, u, n)
    if best[1] and best[0] >= 3:
        res["url"], res["score"] = best[1], best[0]
    else:
        res["fail"] = "채용 게시판 후보 없음"
        res["cands"] = list(cands)[:5]
    return res


def main():
    names = [l.strip() for l in open("univ_list.txt", encoding="utf-8") if l.strip() and l.strip() != "학교명"]
    only = sys.argv[1:] 
    if only:
        names = [n for n in names if n in only]
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        out = list(ex.map(find_board, names))
    json.dump(out, open("discovered.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    ok = sum(1 for r in out if r.get("url"))
    print(f"{ok}/{len(out)} 게시판 발견")
    for r in out[:15]:
        print(r)


if __name__ == "__main__":
    main()
