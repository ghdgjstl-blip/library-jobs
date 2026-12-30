"""사서 채용공고 크롤러 (v4: 학교별 게시판 + 전국 통합 검색)
- 학교별 소스: 목록에서 채용 글을 찾고, 행/본문에 사서 관련 표현이 있으면 채택
- 전국 소스(mode: nationwide): 통합 게시판의 검색 결과에서 '제목'이 사서 관련인 글만 채택
"""
from html import escape as _esc
import threading
import concurrent.futures
import json, re, sys, time, datetime
from urllib.parse import urljoin, urlparse
import os, requests
from bs4 import BeautifulSoup
import urllib3
try:
    sys.stdout.reconfigure(errors="replace")   # 윈도우 창에서 특수문자 때문에 멈추지 않게
except Exception:
    pass
urllib3.disable_warnings()

VERSION = 3
MAX_AGE_DAYS = 40   # 이보다 오래된 공고는 숨김
RECRUIT = ["채용", "모집", "초빙"]
CLOSE_PAT = re.compile(r"최종\s*합격|합격자|채용\s*결과|전형\s*결과|서류\s*결과|채용\s*완료|모집\s*완료|모집\s*마감|채용\s*종료|공고\s*종료|마감\s*안내|취소\s*안내")
CLOSE_WORDS = re.compile(r"공고|안내|공지|최종|합격자|합격|결과|발표|채용|모집|완료|마감|종료|취소|전형|서류|면접")
EXCLUDE_TITLE = ["결과", "발표", "합격", "친인척", "현황", "계획 사전", "입찰", "교섭", "근로학생"]
PAT = re.compile(r"사서|도서관\s*(직원|근무|업무|운영|사무)|학술정보(지원)?팀|학술정보처")
NOISE_SEL = ("nav,header,footer,aside,script,style,"
             "[id*=gnb],[id*=snb],[id*=menu],[id*=footer],"
             "[class*=gnb],[class*=snb],[class*=menu],[class*=footer],[class*=sitemap]")

# 전국 통합 소스용 (제목 기준, 더 엄격)
N_PAT = re.compile(r"사서(?!비스)|문헌정보|자료관리|도서관|학술정보")
N_REC = re.compile(r"채용|모집|초빙|공고|구인")
N_EXCLUDE = ["교원", "교사", "강사", "방호", "미화", "경비", "조리", "급식", "입찰", "합격", "발표",
             "결과", "용역", "위탁", "행사", "공모전", "체험행사", "체험프로그램", "체험학습", "자원봉사", "강연", "친인척"]

# 정출연·연구소 행정직용 (org_pat 이 있는 전국 소스)
ADM = re.compile(r"행정|사무직|사무원|사무보조|사무행정|경영지원|일반직|지원직|총무|인사|회계|재무|홍보|사서")
GEN = re.compile(r"직원|공개채용|정규직|계약직|신입|기간제|인턴")
RES = re.compile(r"연구직|연구위원|박사|[Pp]ost|[Dd]oc|연수|연구인력|연구보조|전문연구|연구단|연구클러스터|연구원\s*(채용|모집)|\(연구원|연구원\)|인턴연구원|연구인턴|전문원|연구기술|연구교원|연구교수")
IRR = re.compile(r"의사직|전공의|전임의|통·번역|통번역|교원|교수|초빙|임용|변호사|노무사|자문|간호|의료|병원|약사|방사선|시설|기계직|전기직|경비|방호|미화|조리|급식|운전|영양|입찰|위탁|용역|NCS|HISTORY|^채용정보$|필독|친인척|운동지도|운동지원")
R_EXCLUDE = ["입찰", "합격", "발표", "결과", "용역", "방호", "미화", "경비", "조리", "급식", "운전원"]

OUT = "docs/jobs.json"
HEADERS = {"User-Agent": "Mozilla/5.0 (library-job-watcher)"}
BROWSER_HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36", "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8", "Accept-Language": "ko-KR,ko;q=0.9,en;q=0.8"}


def hdr(url):
    # 일부 사이트(DGIST 등)는 크롤러 신분을 차단하므로 일반 브라우저처럼 접속한다
    return BROWSER_HEADERS if "dgist.ac.kr" in url else HEADERS
STAFF_REG = re.compile(r"행정조교|학사조교|사무조교|계약직|기간제|행정원|사무원|사무보조|정규직|공개\s*채용|신규\s*직원|일반직|행정직|교직원|직원\s*(채용|모집|공개)|사무직")
ORG_OK = re.compile(r"대학|캠퍼스|사업단|산학협력단|학부|행정실|연구소|대학원|학과|본부|도서관")
LIB_T = re.compile(r"사서|도서관|학술정보|문헌정보")
STAFF_NO = re.compile(r"진흥원|\(재\)|\(사\)|재단법인|취업\s*\[|주식회사|\(주\)|㈜|투어|증권|은행|보험|건설|제약|선물|캐피탈|카드|강사|심사|프로젝트|연구원|연구교수|(?<!행정)(?<!학사)(?<!사무)조교|교원|교수|초빙|임용|파견|인턴|아르바이트|근로학생|합격|발표|경비|미화|시설|조리|간호|병원|의료|전문경력|장애인|취소|지원센터|환경관리|판매원|사육|수의사|변호사|관리주임|실험동물|개발자|파트타임|재학생|휴학생|뇌연구소|봉사|참가자|서포터즈|상공회의소|지원시스템|시스템입니다|농장|안전|출판|편집|상담|기숙사|체육|청소")
KST = datetime.timezone(datetime.timedelta(hours=9))
MAX_DETAIL = 25
TIMEOUT = 20
_cache = {}
_host_locks = {}   # 같은 사이트는 한 번에 하나씩(예의상 간격), 다른 사이트는 동시에 수집
_dead_hosts = set()
FLAKY_HOSTS = ("korea.kr", "alio.go.kr", "alioplus.go.kr", "gojobs.go.kr", "recruiter.co.kr")
_dead_att = set()
_LIST_URLS = set()  # 게시판 목록 주소(공고 개별 주소가 아닌 것)
_dl_cache = {}      # url -> 이전에 찾은 마감일
_dl_budget = [60]  # 한 번 실행에서 상세페이지를 열어볼 최대 횟수


def fetch(url, data=None):
    key = url + (json.dumps(data, sort_keys=True, ensure_ascii=False) if data else "")
    if key in _cache:
        return _cache[key]
    host = urlparse(url).netloc
    if host in _dead_hosts:
        raise RuntimeError(host + " 접속 불가(앞선 요청 시간 초과, 건너뜀)")
    with _host_locks.setdefault(host, threading.Lock()):
        return _fetch_locked(url, data, key, host)


def _fetch_locked(url, data, key, host):
    if key in _cache:
        return _cache[key]
    if host in _dead_hosts:
        raise RuntimeError(host + " 접속 불가(앞선 요청 시간 초과, 건너뜀)")

    def do(verify, to=TIMEOUT):
        if data:
            return requests.post(url, data=data, headers=hdr(url), timeout=to, verify=verify)
        return requests.get(url, headers=hdr(url), timeout=to, verify=verify)
    flaky = any(h in host for h in FLAKY_HOSTS)   # 가끔 느려지는 공공 사이트: 포기하기 전에 몇 번 더 시도
    tries = 4 if flaky else 1
    r = None
    for attempt in range(tries):
        try:
            try:
                r = do(True, TIMEOUT * (1 + attempt // 2))
            except requests.exceptions.SSLError:
                r = do(False)
            break
        except (requests.exceptions.ConnectTimeout, requests.exceptions.ReadTimeout):
            if attempt == 0 and not flaky:
                # 느린 사이트는 한 번 더 길게 기다려 보고, 그래도 안 되면 그 사이트는 건너뛴다
                try:
                    time.sleep(3)
                    r = do(True, TIMEOUT * 2)
                    break
                except requests.exceptions.RequestException:
                    _dead_hosts.add(host)
                    raise
            if attempt == tries - 1:
                _dead_hosts.add(host)
                raise
            time.sleep(12 * (attempt + 1))
        except requests.exceptions.ConnectionError:
            if attempt == tries - 1:
                _dead_hosts.add(host)
                raise
            time.sleep(12 * (attempt + 1))
    r.raise_for_status()
    r.encoding = r.apparent_encoding or "utf-8"
    for wait in (60, 120):
        if "접속이 제한되었습니다" not in r.text[:3000]:
            break
        time.sleep(wait)          # 너무 빨리 요청해 사이트가 잠시 막은 경우: 쉬었다가 다시 시도
        r = do(True, TIMEOUT * 2)
        r.encoding = r.apparent_encoding or "utf-8"
    if "접속이 제한되었습니다" in r.text[:3000]:
        _dead_hosts.add(host)
        raise RuntimeError(host + " 접속 제한(요청이 너무 잦아 잠시 막힘)")
    _cache[key] = r.text
    time.sleep(2.2 if "alioplus" in host else 0.7)
    return r.text


def _bar(n, total, el, eta):
    """진행률 게이지바. 윈도우에서는 로그로 가지 않고 검은 창(CON)에만 한 줄로 갱신해 보여준다."""
    w = 30
    fill = w * n // total
    line = "\r[%s%s] %3d%%  %d/%d  경과 %d분 %02d초  남은 약 %d분   " % ("#" * fill, "-" * (w - fill), n * 100 // total, n, total, el // 60, el % 60, eta // 60 + 1)
    try:
        if os.name == "nt":
            with open("CON", "w") as c:
                c.write(line + ("\n" if n >= total else ""))
                c.flush()
        else:
            sys.stderr.write(line + ("\n" if n >= total else ""))
            sys.stderr.flush()
    except Exception:
        pass


def find_date(text):
    text = re.sub(r"\[?\s*20\d\d\s*[.\-/]\s*\d{1,2}\s*[.\-/]\s*\d{1,2}\s*\.?\s*(?:부|자)\s*\]?", " ", text)   # "[2027.1.1.부]" 임용일은 게시일이 아님
    lim = (datetime.datetime.now(KST) + datetime.timedelta(days=2)).date()
    for m in re.finditer(r"(20\d{2})\s*[.\-/]\s*(\d{1,2})\s*[.\-/]\s*(\d{1,2})", text):   # "2026. 12. 09"처럼 공백 낀 날짜도
        try:
            d = datetime.date(int(m[1]), int(m[2]), int(m[3]))
        except ValueError:
            continue
        if d <= lim:   # 제목 속 "2027.01.01채용" 같은 미래 임용일은 게시일이 아님
            return d.isoformat()
    return ""


ORG_T = re.compile(r"([가-힣A-Za-z0-9·]+(?:대학교|대학|의료원|도서관|문화재단|재단|공단|박물관|연구소|연구원|시청|구청|군청|교육청|공사|협회))")


def find_deadline(title, row_text, posted):
    """마감일(YYYY-MM-DD) 추정. 못 찾으면 빈 문자열."""
    try:
        base = datetime.date.fromisoformat(posted) if posted else None
    except ValueError:
        base = None
    m = re.search(r"~\s*(\d{1,2})\s*[/.]\s*(\d{1,2})", title)
    if m and not base:
        # 게시일을 모르면 오늘에 가장 가까운 해로 본다(지난 7월 공고가 내년 7월로 둔갑하지 않게)
        today = datetime.datetime.now(KST).date()
        best = None
        for y in (today.year - 1, today.year, today.year + 1):
            try:
                d = datetime.date(y, int(m[1]), int(m[2]))
            except ValueError:
                continue
            if best is None or abs((d - today).days) < abs((best - today).days):
                best = d
        if best:
            return best.isoformat()
    if m and base:
        mo, dd = int(m[1]), int(m[2])
        for y in (base.year, base.year + 1):
            try:
                d = datetime.date(y, mo, dd)
            except ValueError:
                break
            if d >= base - datetime.timedelta(days=30):
                return d.isoformat()
    ds = []
    row_text = re.sub(r"20\d\d\s*[.\-/]\s*\d{1,2}\s*[.\-/]\s*\d{1,2}\s*\.?\s*(?:부|자)\s*(?:채용|임용|근무|입사|시작|개시)?|20\d\d\s*[.\-/]\s*\d{1,2}\s*[.\-/]\s*\d{1,2}\s*\.?\s*(?:채용|임용|근무|입사|시작|개시)", " ", row_text)   # "(2027.01.01채용)"은 임용일
    for y, mo, dd in re.findall(r"(20\d{2})\s*[.\-/]\s*(\d{1,2})\s*[.\-/]\s*(\d{1,2})", row_text):
        try:
            ds.append(datetime.date(int(y), int(mo), int(dd)))
        except ValueError:
            pass
    if len(ds) >= 2 and max(ds) >= ds[0]:
        return max(ds).isoformat()
    return ""


def body_text(html):
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup.select(NOISE_SEL):
        tag.decompose()
    return soup.get_text(" ")


def crawl(src, old):
    items, detail_n = [], 0
    src["_cand"] = 0
    for page_url in src["urls"]:
        soup = BeautifulSoup(fetch(page_url), "html.parser")
        if src.get("onclick_url"):
            # 제목이 링크가 아니라 버튼(onclick)인 게시판: 버튼 안의 글번호로 링크를 만든다
            for b in soup.select("button[onclick]"):
                mm = re.search(r"'([^']+)'", b.get("onclick", ""))
                if mm:
                    b.name = "a"
                    b["href"] = src["onclick_url"].format(id=mm[1])
        if src.get("a_onclick_url"):
            # href가 '#'이고 onclick="함수(글번호)"로 상세로 가는 게시판
            for aa in soup.select("a[onclick]"):
                mm = re.search(r"\((\d+)\)", aa.get("onclick", ""))
                if mm:
                    aa["href"] = src["a_onclick_url"].format(id=mm[1])
        if src.get("js_url"):
            # 제목 링크가 javascript:함수('글번호') 형태인 게시판: 글번호로 실제 주소를 만든다
            for aa in soup.select("a[href^='javascript']"):
                mm = re.search(r"\('([^']+)'", aa.get("href", ""))
                if mm:
                    aa["href"] = src["js_url"].format(id=mm[1])
        seen_rows = set()
        for a in soup.select(src.get("selector", "a")):
            href = a.get("href", "")
            title = " ".join(a.get_text(" ", strip=True).split())
            row = a.find_parent("tr") or a.find_parent("li") or a.parent
            row_text = " ".join(row.get_text(" ", strip=True).split()) if row else title
            if not title or id(row) in seen_rows:
                continue
            if src.get("href_must") and not re.search(src["href_must"], href):
                continue   # 메뉴·배너 링크를 거르고 게시글 링크만 쓴다
            if src.get("title_must") and not re.search(src["title_must"], title):
                continue   # 종합 공지 게시판처럼 채용 외 글이 섞인 곳은 제목에 채용 관련 단어가 있는 글만 쓴다
            if not any(w in row_text for w in RECRUIT) or (any(x in title for x in EXCLUDE_TITLE) and not CLOSE_PAT.search(title)):
                continue
            seen_rows.add(id(row))
            src["_cand"] += 1
            if re.match(r"^\W*(?:접수\s*)?(?:마감|종료)", title) or re.search(r"[\(\[]\s*(?:접수\s*)?(?:마감|종료)\s*[\)\]]", row_text) or (src.get("top") and src["_cand"] > src["top"] * len(src["urls"])):
                continue   # 이미 마감된 글, 또는 최신 N건 이후의 지난 공고

            if src.get("title_from_row") and row is not None and row.name == "tr":
                cells = [c.get_text(" ", strip=True) for c in row.find_all("td")]
                if len(cells) > 5 and any(w in cells[5] for w in ("종료", "마감")):
                    continue
                title = " · ".join(dict.fromkeys(c for c in cells[1:5] if c))
            title = re.sub(r"D-\d+\s*", "", title)
            url = page_url if (not href or href.startswith(("javascript", "#"))) else urljoin(page_url, href)

            reason = ""
            if src.get("non_research"):
                if not RES.search(title) and not IRR.search(title):
                    reason = "목록"
            elif PAT.search(row_text):
                reason = "목록"
            elif src.get("check_detail") and url != page_url:
                key = src["name"] + title + find_date(row_text)
                if key in old:
                    items.append(old[key])
                    continue
                if re.search(r"교수|교원|초빙|겸임|강사|비전임|연구원", title) and not PAT.search(title):
                    continue   # 교원 채용 공고는 본문에 '사서'가 언급돼도 사서 공고가 아니다
                if not PAT.search(title) and (re.search(r"상담|심리|간호|영양|조리|청소|경비|운전|시설|의무|임상|약사|치과|통역|번역|코치|트레이너|감독|연구보조|연구참여", title) or not re.search(r"채용|모집|공고|선발|공개", title)):
                    continue   # 상담사·간호사 등 다른 직종이거나 채용 글이 아닌 제목은 본문에 '사서'가 언급돼도 사서 공고가 아니다
                if detail_n < src.get("max_detail", MAX_DETAIL):
                    detail_n += 1
                    try:
                        if PAT.search(body_text(fetch(url))):
                            reason = "본문"
                    except Exception:
                        pass
            staff_cat = ""
            if not reason and src.get("staff") and (STAFF_REG.search(title) or (src.get("staff_any") and re.search(src["staff_any"], title))) and (not STAFF_NO.search(title) or (src.get("staff_ok") and re.search(src["staff_ok"], title))) and not (src.get("exclude") and re.search(src["exclude"], title) and not re.search(r"행정|사무|경영지원|지원직", title)):
                reason, staff_cat = "행정", src.get("staff_cat", "대학(행정직)")   # 사서가 아닌 정규직 교직원(행정직) 공고
            if src.get("junior") and "조교" in title:
                continue   # 전문대(폴리텍 포함)의 조교 공고는 제외, 4년제는 유지
            if src.get("auto") and reason:
                # 자동 탐색한 게시판은 메뉴 링크·외부 기업 공고·강의 모집이 섞이기 쉬워서 한 번 더 거른다
                short = re.sub(r"(대학교|대학)$", "", re.sub(r"\(.*?\)", "", src["name"])).strip()
                if len(re.sub(r"\s", "", title)) < 9:
                    reason = ""
                elif staff_cat:
                    if not (ORG_OK.search(title) or (len(short) >= 2 and short in title)):
                        reason = ""
                elif not LIB_T.search(title):
                    reason = ""
            if reason:
                it = {"school": src["name"], "title": title, "url": url,
                      "date": find_date(row_text), "reason": reason,
                      "deadline": find_deadline(title, row_text, find_date(row_text))}
                if staff_cat:
                    it["category"] = staff_cat
                if CLOSE_PAT.search(title):
                    it["closing"] = True
                items.append(it)
    return items


def auto_ok(src, it):
    t = it.get("title", "")
    if len(re.sub(r"\s", "", t)) < 9:
        return False
    if src.get("junior") and "조교" in t:
        return False
    if it.get("category") == "대학(행정직)":
        short = re.sub(r"(대학교|대학)$", "", re.sub(r"\(.*?\)", "", src["name"])).strip()
        return bool(STAFF_REG.search(t) and not STAFF_NO.search(t) and (ORG_OK.search(t) or (len(short) >= 2 and short in t)))
    return bool(LIB_T.search(t))


KU_NO = re.compile(r"프로젝트|농장|안전|시설|출판|편집|상담|병원|의료|간호|조리|미화|경비|운전|청소|기숙사|체육|연구소|산학협력단.{0,12}(연구|과제)")


def crawl_hongik(src):
    """홍익대 직원채용(ninsa): 진행 중 공고를 읽고, 상세에 사서직이 있으면 사서직으로 분류한다."""
    items = []
    base = "https://ninsa.hongik.ac.kr/applicant/"
    soup = BeautifulSoup(fetch(base + "recruit.jsp"), "html.parser")
    for tr in soup.select("table.table_board tbody tr"):
        f = tr.find("form")
        tds = tr.find_all("td")
        if not f or len(tds) < 3 or "접수중" not in tds[2].get_text():
            continue
        vals = {i["name"]: i.get("value", "") for i in f.find_all("input")}
        title = vals.get("p_subject", "").strip()
        m = re.findall(r"(\d{4})년\s*(\d{1,2})월\s*(\d{1,2})일", tds[1].get_text(" "))
        fd = lambda t: "%s-%02d-%02d" % (t[0], int(t[1]), int(t[2]))
        st, dl = (fd(m[0]), fd(m[-1])) if m else ("", "")
        det = ""
        try:
            det = BeautifulSoup(fetch(base + "recruit_view.jsp", vals), "html.parser").get_text(" ")
        except Exception:
            pass
        lib = "사서" in det
        part = re.findall(r"(서울|세종)캠퍼스\s*([가-힣()]+?직(?:\([가-힣]+\))?)", det.replace(" ", ""))
        items.append({"school": "홍익대학교", "category": "대학" if lib else "대학(행정직)",
                      "title": title + (" · 사서직 포함" if lib else ""), "region": "서울",
                      "url": base + "recruit.jsp", "date": st, "reason": "직접", "deadline": dl})
    return items


def crawl_cau(src):
    """중앙대 채용공고: 목록이 AJAX(JSON)로 내려오므로 직접 호출한다. 진행중 공고만, 직원/사서만 남긴다."""
    items = []
    data = {"pageNo": "1", "pagePerCnt": "40", "MENU_ID": "1670", "SITE_NO": "2", "BOARD_SEQ": "17", "S_CATE_SEQ": "", "BOARD_TYPE": "C0306",
            "BOARD_CATEGORY_NO": "", "P_TAB_NO": "", "TAB_NO": "", "SEARCH_FLD": "SUBJECT", "SEARCH": ""}
    rows = json.loads(fetch("https://www.cau.ac.kr/ajax/FR_SVC/BBSViewList2.do", data))["data"]["list"]
    for r in rows:
        t = re.sub(r"^\[공지\]\s*", "", r["SUBJECT"].strip())
        if r.get("GONGO_GUBUN") not in ("ING", None) :
            continue
        lib = bool(re.search(r"사서|도서관|학술정보", t))
        if not lib and (not STAFF_REG.search(t) or STAFF_NO.search(t) or re.search(r"연구행정|전문연구|전임연구", t) and False):
            continue
        fd = lambda x: (x or "")[:10].replace(".", "-")
        items.append({"school": "중앙대학교", "category": "대학" if lib else "대학(행정직)", "title": t, "region": "서울",
                      "url": "https://www.cau.ac.kr/cms/FR_CON/BoardView.do?MENU_ID=1670&CONTENTS_NO=&SITE_NO=2&P_TAB_NO=&TAB_NO=&BOARD_SEQ=17&BOARD_CATEGORY_NO=&BBS_SEQ=%s&pageNo=1" % r["BBS_SEQ"],
                      "date": fd(r.get("WRITE_DATE")), "reason": "직접", "deadline": fd(r.get("TO_DATE"))})
    return items


def crawl_recruiter(src):
    """recruiter.co.kr 계열 공공기관 채용사이트(list.json): 접수중 공고만, 장애인 제한경쟁·입찰은 제외."""
    items = []
    base = src["urls"][0].rstrip("/")
    txt = fetch(base + "/app/jobnotice/list.json", {"currentPage": "1", "pageSize": "30"})
    rows = json.loads(txt).get("list", [])
    kst = datetime.timezone(datetime.timedelta(hours=9))
    fd = lambda ms: datetime.datetime.fromtimestamp(ms / 1000, kst).date().isoformat() if ms else ""
    for r in rows:
        if r.get("receiptState") != "접수중":
            continue
        t = (r.get("jobnoticeName") or "").strip()
        if not t or disabled_only(t) or re.search(r"입찰|합격|발표|결과|테스트", t):
            continue
        if src.get("filter", True) and (IRR.search(t) or (RES.search(t) and not ADM.search(t)) or not (ADM.search(t) or GEN.search(t))):
            continue                                                  # 연구직·시설직 등은 빼고 행정/직원/계약직/인턴만
        items.append({"school": src["name"], "category": src.get("category", "정출연·연구소"), "title": t, "region": src.get("region", ""),
                      "url": "%s/app/jobnotice/view?systemKindCode=%s&jobnoticeSn=%s" % (base, r.get("systemKindCode") or "MRS2", r["jobnoticeSn"]),
                      "date": fd((r.get("applyStartDate") or {}).get("time")), "reason": "직접",
                      "deadline": fd((r.get("applyEndDate") or {}).get("time"))})
    return items


def crawl_saramin(src):
    """사람인 검색 결과에서 그 학교(회사명 일치)가 올린 직원 채용만 가져온다. 학교 홈페이지가 서버에서 막힐 때의 보조 수단."""
    items = []
    name = src["saramin"]
    today = datetime.datetime.now(KST).date()
    for u in src["urls"]:
        soup = BeautifulSoup(fetch(u), "html.parser")
        for it in soup.select(".item_recruit"):
            corp = " ".join(it.select_one(".corp_name").get_text(" ", strip=True).split()) if it.select_one(".corp_name") else ""
            a = it.select_one(".job_tit a")
            if not a or name not in corp.replace(" ", ""):
                continue
            t = " ".join((a.get("title") or a.get_text(" ", strip=True)).split())
            if not t or non_office(t) or disabled_only(t) or IRR.search(t) or re.search(r"교원|교수|초빙|강사|입찰|합격", t):
                continue
            if not (CORE_OK.search(t) or ADM.search(t) or GEN.search(t)):
                continue
            m = re.search(r"rec_idx=(\d+)", a.get("href", ""))
            if not m:
                continue
            dt = (it.select_one(".job_date .date").get_text(" ", strip=True) if it.select_one(".job_date .date") else "")
            dl = ""
            md = re.search(r"~\s*(\d{1,2})/(\d{1,2})", dt)
            if md:
                try:
                    d = datetime.date(today.year, int(md[1]), int(md[2]))
                    if d < today - datetime.timedelta(days=200):
                        d = datetime.date(today.year + 1, int(md[1]), int(md[2]))
                    dl = d.isoformat()
                except ValueError:
                    pass
            lib = bool(re.search(r"사서|도서관|학술정보", t))
            items.append({"school": name, "category": "대학" if lib else src.get("category", "대학(행정직)"), "title": t,
                          "url": "https://www.saramin.co.kr/zf_user/jobs/relay/view?rec_idx=" + m[1],
                          "date": today.isoformat(), "reason": "직접", "deadline": dl})
    return items


def crawl_ku(src):
    """고려대 채용시스템(gmsportal): 진행중 공고를 JSON으로 받아 사서직/행정직으로 나눈다."""
    items = []
    url = src["urls"][0]
    for p in range(2):
        data = {"page_cnt": "50", "start_page": str(p * 50 + 1), "end_page": str(p * 50 + 50), "campus": "", "title": "", "apply_id": ""}
        txt = fetch(url, data)
        if txt.lstrip().startswith("<"):
            import xml.etree.ElementTree as ET
            rows = [{c.tag: (c.text or "") for c in row} for row in ET.fromstring(txt.encode("utf-8")).iter("row")]
        else:
            rows = json.loads(txt)["root"]["mainList"]
        for r in rows:
            if r.get("nper406_sit") != "진행중":
                return items
            t = r["nper406_noti_title_kor"].strip()
            if not re.search(r"직원|사서|사무|채용", t) or re.search(r"교원|교수|연구원|연구교수|조교|인턴|강사|초빙|임용|펠로우", t):
                continue
            lib = bool(re.search(r"사서|도서관|학술정보", t))
            if not lib and KU_NO.search(t):
                continue   # 고려대는 계약직·프로젝트 직원도 보여주고, 행정과 무관한 부서만 뺀다
            st, en = r.get("nper405_st_dt", ""), r.get("nper405_end_dt", "")
            fd = lambda x: f"{x[:4]}-{x[4:6]}-{x[6:8]}" if len(x) == 8 else ""
            seju = r.get("nper406_campus_nm") == "세종"
            items.append({"school": "고려대학교(세종)" if seju else "고려대학교", "category": "대학" if lib else "대학(행정직)",
                          "title": t, "region": "세종" if seju else "서울",
                          "url": "https://gmsportal.korea.ac.kr/modules/ngen/njob/NPER3201Q.xrf?menu_pgm_id=NJOB02.NPER3201Q.00&req_gbn=ext#" + r["nper406_recruit_noti_no"],  # 상세 직링크는 세션 없으면 오류 → 목록 페이지로 연결(#는 중복 구분용)
                          "date": fd(st), "reason": "직접", "deadline": fd(en)})
        if len(rows) < 50:
            break
    return items


def crawl_sogang(src):
    """서강대: 게시판이 자바스크립트로 그려져서, 화면이 부르는 JSON 주소(일반공지, 제목에 '채용')를 직접 읽는다."""
    items = []
    api = "https://www.sogang.ac.kr/api/api/v1/mainKo/BbsData/boardList?pageNum=%d&pageSize=30&bbsConfigFk=1&category&regDateFrom=01-01-2018&title=%%EC%%B1%%84%%EC%%9A%%A9&content&username"
    for p in (1, 2):
        rows = json.loads(fetch(api % p))["data"]["list"]
        for r in rows:
            t = " ".join(r["title"].split())
            if re.search(r"합격자|발표|결과|면접|강사|교수|연구교수|초빙", t):
                continue
            if not re.search(r"직원|정규직|계약직|사무|행정|조교", t) or (re.search(r"연구원", t) and not re.search(r"행정|사무|직원", t)):
                continue
            if disabled_only(t):
                continue
            d = str(r.get("regDate", ""))
            posted = f"{d[:4]}-{d[4:6]}-{d[6:8]}" if len(d) >= 8 else ""
            items.append({"school": "서강대학교", "category": "대학(행정직)", "title": t, "region": "서울",
                          "url": "https://www.sogang.ac.kr/ko/detail/%s?bbsConfigFk=1" % r["pkId"],
                          "date": posted, "reason": "행정", "deadline": find_deadline(t, t, posted)})
    return items


def _fill_date(v):
    """설정의 {d0}, {d-60} 같은 자리표시자를 오늘 기준 날짜(YYYY.MM.DD)로 바꾼다."""
    if not isinstance(v, str):
        return v
    def rep(m):
        d = datetime.datetime.now(KST).date() + datetime.timedelta(days=int(m[1] or 0))
        return d.strftime("%Y.%m.%d")
    return re.sub(r"\{d(-?\d*)\}", rep, v)


def crawl_nationwide(src):
    items = []
    for u in src["urls"]:
        url, data = (u["url"], u.get("data")) if isinstance(u, dict) else (u, None)
        if data:
            data = {k: _fill_date(v) for k, v in data.items()}   # "{d-60}" → 60일 전 날짜
        if isinstance(u, dict) and u.get("json_list"):
            rows = json.loads(fetch(url, data))["data"]["list"]
            page_html = "".join('<li><a href="%s">%s</a> %s</li>' % (
                _esc(u["json_list"].format(id=r["BBS_SEQ"])), _esc(r["SUBJECT"].strip()), r.get("WRITE_DATE") or "")
                for r in rows)
        else:
            page_html = fetch(url, data)
        soup = BeautifulSoup(page_html, "html.parser")
        seen = set()
        for a in soup.select(src.get("selector", "a")):
            href = a.get("href", "")
            tt = a.select_one(".tit")
            row = a.find_parent(["li", "tr"]) or a.parent
            if src.get("title_sel") and row is not None and row.select_one(src["title_sel"]):
                title = " ".join(row.select_one(src["title_sel"]).get_text(" ", strip=True).split())
            else:
                title = " ".join((tt or a).get_text(" ", strip=True).split())
            if not title or not href or href.startswith(("javascript", "#")):
                continue
            if id(row) in seen:
                continue
            seen.add(id(row))
            row_text = " ".join(row.get_text(" ", strip=True).split())
            tds = row.find_all("td") if row.name == "tr" else []
            if src.get("org_td") and len(tds) > src["org_td"]:
                org = tds[src["org_td"]].get_text(" ", strip=True)
            elif len(tds) >= 3:
                org = tds[1].get_text(" ", strip=True)
            else:
                m = re.search(r"\d{4}[.\-]\d{2}[.\-]\d{2}\s*/\s*(.+)$", row_text)
                org = m[1].strip() if m else src["name"]
            if src.get("org_from_title"):
                mo = ORG_T.search(re.sub(r"^\[[^\]]*\]\s*", "", title))
                org = mo[1] if mo else src["name"]
            if src.get("org_pat"):
                if not re.search(src["org_pat"], org or "") or any(x in title for x in R_EXCLUDE):
                    continue
                if src.get("irr") and (IRR.search(title) or RES.search(title) or STAFF_NO.search(title)):
                    continue
                if src.get("org_not") and re.search(src["org_not"], org or ""):
                    continue
                if not (ADM.search(title) or (GEN.search(title) and not RES.search(title))):
                    continue
            elif src.get("title_pat"):
                # 공기업 등: 제목에 행정·사무·기록물·정보 계열이 있고, 연구직·시설직 등은 뺀다
                if not re.search(src["title_pat"], title) or RES.search(title) or IRR.search(title) or any(x in title for x in R_EXCLUDE):
                    continue
                if src.get("title_exclude") and re.search(src["title_exclude"], title):
                    continue
                if src.get("org_exclude") and re.search(src["org_exclude"], org or ""):
                    continue
                if not (N_REC.search(title) or GEN.search(title)):
                    continue
            elif not N_PAT.search(title) or not N_REC.search(title) or any(x in title for x in N_EXCLUDE):
                continue
            if src.get("org_skip") and re.search(src["org_skip"], (org or "") + " " + title):
                continue   # 대학은 학교 게시판·다른 모음에서 따로 수집하므로 뺀다
            dl = find_deadline(title, row_text, find_date(row_text))
            if src.get("dl_td") and len(tds) > src["dl_td"]:
                mm = re.search(r"(\d{2,4})[.\-](\d{2})[.\-](\d{2})", tds[src["dl_td"]].get_text(" ", strip=True))
                if mm:
                    yy = int(mm[1]) + (2000 if int(mm[1]) < 100 else 0)
                    dl = "%04d-%s-%s" % (yy, mm[2], mm[3])
                if re.search(r"마감|종료", tds[-1].get_text(" ", strip=True)) and "진행" not in tds[-1].get_text(" ", strip=True):
                    continue
            if not dl and src.get("detail_deadline"):
                full = urljoin(url, href)
                dl = _dl_cache.get(full, "")
                if not dl and _dl_budget[0] > 0:
                    _dl_budget[0] -= 1
                    try:
                        txt = BeautifulSoup(fetch(full), "html.parser").get_text(" ")
                        mm = re.search(r"공고기간\s*\d{4}[.\-]\d{2}[.\-]\d{2}\s*~\s*(\d{4})[.\-](\d{2})[.\-](\d{2})", txt)
                        if mm:
                            dl = f"{mm[1]}-{mm[2]}-{mm[3]}"
                    except Exception:
                        pass
            full_url = urljoin(url, href)
            also_u = []
            if isinstance(u, dict) and u.get("json_list"):
                # 모음 게시판 글 본문에 적힌 원문(사람인 등) 링크가 있으면 그쪽을 대표 링크로
                try:
                    raw = fetch(full_url)
                    for h2 in re.findall(r'https?://[^"\'\s<>]+', raw):
                        h2 = h2.replace("&amp;", "&")
                        if re.search(r"saramin\.co\.kr/.*rec_idx|jobkorea\.co\.kr/Recruit|incruit\.com/.*job|work\.go\.kr|recruiter\.co\.kr|alio\.go\.kr", h2):
                            also_u, full_url = [full_url], h2
                            if "saramin.co.kr" in h2:
                                # 사람인 공고 페이지에 적힌 학교 채용 페이지(경로가 있는 것만)가 있으면 그쪽으로
                                try:
                                    rid = re.search(r"rec_idx=(\d+)", h2)
                                    sp = fetch("https://www.saramin.co.kr/zf_user/jobs/view?rec_idx=" + rid[1]) if rid else ""
                                    for h3 in re.findall(r'https?://[^"\'\s<>]+', sp):
                                        h3 = h3.replace("&amp;", "&")
                                        if re.search(r"\.(ac|go|or)\.kr/.{4,}", h3) and "ftc.go.kr" not in h3 and "saramin" not in h3:
                                            also_u.append(h2)
                                            full_url = LINK_FIX.get(re.search(r"https?://([^/]+)", h3)[1], h3)
                                            break
                                except Exception:
                                    pass
                            break
                except Exception:
                    pass
            items.append({"school": org or src["name"], **({"also": also_u} if also_u else {}),
                          "category": ("국공립·공공" if src.get("category") == "대학" and not re.search(r"대학|학교|교육|학원|과학기술원", org or "") else src.get("category", "기타")),
                          "title": title, "url": full_url,
                          "date": find_date(row_text), "reason": "전국", "deadline": dl})
    return items


DIS_MIX = re.compile(r"일반|비장애|병행|동시|포함|통합|(사서|사무|행정|직원|일반직)\s*[·및,/+&와과]\s*장애인|장애인\s*[·및,/+&와과]\s*(사서|사무|행정|직원|일반)")


def disabled_only(t):
    """장애인 제한경쟁(장애인만 지원 가능)이면 True. 일반과 함께 뽑으면 False."""
    return ("장애인" in t or re.search(r"\(장애\)|\[장애\]|장애\s*제한|장애\s*전형", t) is not None) and not DIS_MIX.search(t)


DL_KEY = re.compile(r"(접수|모집|공고|지원|마감|원서|서류)[^~]{0,30}?~\s*(?:(20\d{2})\s*[.\-/년]\s*)?(\d{1,2})\s*[.\-/월]\s*(\d{1,2})")
DL_END = re.compile(r"마감(?:일|일시)?\s*[:：]?\s*(20\d{2})\s*[.\-/년]\s*(\d{1,2})\s*[.\-/월]\s*(\d{1,2})")
DL_UNTIL = re.compile(r"(?:접수|마감|지원|모집)\s*기?간?\s*[:：]?\s*(20\d{2})\s*[.\-/년]\s*(\d{1,2})\s*[.\-/월]\s*(\d{1,2})\s*일?\s*(?:\(\s*[월화수목금토일]\s*\))?\s*(?:\d{1,2}\s*:\s*\d{2}\s*)?까지")
DL_BARE = re.compile(r"(?:(20\d{2})\s*[.\-/년]\s*)?(\d{1,2})\s*[.\-/월]\s*(\d{1,2})\s*일?\s*\.?\s*(?:\(\s*[월화수목금토일]\s*\))?\s*(?:\d{1,2}\s*(?::|시)\s*\d{0,2}\s*분?\s*)?까지")
_tried = set()
_dl_budget2 = [400]


DL_RANGE = re.compile(r"(20\d\d)\s*\.\s*(\d{1,2})\s*\.\s*(\d{1,2})\s*\.?\s*(?:\([^)]{1,3}\))?\s*(?:\d{1,2}\s*:\s*\d{2})?\s*[~～∼]\s*(?:(20\d\d)\s*\.\s*)?(\d{1,2})\s*\.\s*(\d{1,2})")


DL_RANGE_D = re.compile(r"(20\d\d)\s*\.\s*(\d{1,2})\s*\.\s*(\d{1,2})\s*\.?\s*(?:\([^)]{1,3}\))?\s*(?:\d{1,2}\s*:\s*\d{2})?\s*[~～∼]\s*(\d{1,2})\s*(?:\.\s*)?(?:\(\s*[월화수목금토일]\s*\)|일)")
DL_FROMTO = re.compile(r"(20\d\d)\s*[.\-/년]\s*(\d{1,2})\s*[.\-/월]\s*(\d{1,2})\s*[.일]?\s*(?:\([^)]{1,3}\))?\s*부터\s*(?:(20\d\d)\s*[.\-/년]\s*)?(\d{1,2})\s*[.\-/월]\s*(\d{1,2})\s*일?\s*(?:\([^)]{1,3}\))?\s*(?:\d{1,2}\s*(?::|시)\s*\d{0,2}\s*분?\s*)?까지")


DL_KEY2 = re.compile(r"(?:접수|모집|지원|제출|마감|원서)[^~]{0,25}?~\s*(\d{2})\s*\.\s*(\d{1,2})\s*\.\s*(\d{1,2})")


def deadline_from_text(txt, posted):
    """공고 본문에서 접수 마감일(YYYY-MM-DD) 추출. 못 찾으면 빈 문자열."""
    txt = " ".join(txt.split())
    txt = re.sub(r"\[?\s*20\d\d\s*\.\s*\d{1,2}\s*\.\s*\d{1,2}\s*\.?\s*(?:부|자)\s*\]?", " ", txt)   # "[2027.1.1.부]" 같은 임용일은 마감일이 아님
    try:
        base = datetime.date.fromisoformat(posted) if posted else None
    except ValueError:
        base = None
    cands = []
    for m in DL_KEY.finditer(txt):
        try:
            y = int(m[2]) if m[2] else (base.year if base else datetime.date.today().year)
            d = datetime.date(y, int(m[3]), int(m[4]))
            if not m[2] and base and d < base - datetime.timedelta(days=30):
                d = datetime.date(y + 1, int(m[3]), int(m[4]))
        except ValueError:
            continue
        cands.append((m.start(), d))
    for m in DL_KEY2.finditer(txt):           # "접수 기간: ~ 26. 12. 22.(화)" 처럼 연도를 두 자리로 쓴 경우
        try:
            cands.append((m.start(), datetime.date(2000 + int(m[1]), int(m[2]), int(m[3]))))
        except ValueError:
            pass
    for m in DL_END.finditer(txt):
        try:
            cands.append((m.start(), datetime.date(int(m[1]), int(m[2]), int(m[3]))))
        except ValueError:
            pass
    for m in DL_UNTIL.finditer(txt):
        try:
            cands.append((m.start(), datetime.date(int(m[1]), int(m[2]), int(m[3]))))
        except ValueError:
            pass
    for m in DL_BARE.finditer(txt):           # "12월 17일까지", "2026. 12. 17.(수) 17:00까지"
        ctx = txt[max(0, m.start() - 60): m.start()]
        labs = re.findall(r"접수|제출|지원|마감|모집|원서|서류|공고|신청|일시|근무|계약|임용|재직|급여|수당|연장", ctx)
        if not labs or labs[-1] in ("근무", "계약", "임용", "재직", "급여", "수당", "연장"):
            continue   # "근무기간 … 12월 31일까지" 같은 계약 기간 끝은 마감일이 아니다
        try:
            y = int(m[1]) if m[1] else (base.year if base else datetime.date.today().year)
            d = datetime.date(y, int(m[2]), int(m[3]))
            if not m[1] and base and d < base - datetime.timedelta(days=30):
                d = datetime.date(y + 1, int(m[2]), int(m[3]))
            cands.append((m.start(), d))
        except ValueError:
            pass
    for m in DL_RANGE.finditer(txt):          # "2026. 12. 10.(목) 10:00 ～ 12. 16.(수) 24:00" 처럼 뒤쪽 날짜에 연도가 없는 접수기간
        try:
            y1, m1 = int(m[1]), int(m[2])
            y2 = int(m[4]) if m[4] else (y1 if int(m[5]) >= m1 else y1 + 1)
            d2 = datetime.date(y2, int(m[5]), int(m[6]))
            if m[4] and d2 < datetime.date(y1, m1, int(m[3])) and y2 == y1:
                d2 = datetime.date(y2 + 1, int(m[5]), int(m[6]))   # "2026.12.16 ~ 2026.1.22"처럼 끝 연도를 잘못 쓴 경우
            cands.append((m.start(), d2))
        except ValueError:
            pass
    for m in DL_RANGE_D.finditer(txt):        # "2026.12.08.(화)~14.(월)" 처럼 끝 날짜에 월이 없는 접수기간
        if re.search(r"근무|계약|임용|재직|급여|연장|기간제", txt[max(0, m.start() - 20): m.start()]):
            continue
        try:
            y1, m1, d1, d2 = int(m[1]), int(m[2]), int(m[3]), int(m[4])
            e = datetime.date(y1, m1, d2) if d2 >= d1 else datetime.date(y1 + (m1 == 12), m1 % 12 + 1, d2)
            cands.append((m.start(), e))
        except ValueError:
            pass
    for m in DL_FROMTO.finditer(txt):         # "2026. 12. 15. 일부터 2026. 12. 23 일까지"
        if re.search(r"근무|계약|임용|재직|급여|연장|기간제", txt[max(0, m.start() - 20): m.start()]):
            continue
        try:
            y1, m1 = int(m[1]), int(m[2])
            y2 = int(m[4]) if m[4] else (y1 if int(m[5]) >= m1 else y1 + 1)
            cands.append((m.start(), datetime.date(y2, int(m[5]), int(m[6]))))
        except ValueError:
            pass
    if base:
        old_end = [c[1] for c in cands if c[1] < base - datetime.timedelta(days=45)]
        if old_end and not any(base - datetime.timedelta(days=45) <= c[1] <= base + datetime.timedelta(days=60) for c in cands):
            # 접수기간이 모두 기준일보다 한참 전이면 지난 공고(예: 모음 사이트가 옛 공고 페이지로 연결)라서 가장 늦은 날짜를 마감일로 둔다
            return max(old_end).isoformat()
        # 이미 마감된 공고도 마감일을 채워 두면 자동으로 숨겨진다(기준일 45일 전까지 허용)
        cands = [c for c in cands if base - datetime.timedelta(days=45) <= c[1] <= base + datetime.timedelta(days=60)]   # 계약기간 끝날짜 등 먼 날짜를 마감일로 착각하지 않게
    return min(cands)[1].isoformat() if cands else ""


ATT_EXT = re.compile(r"\.(?:pdf|hwpx?|docx?)\b|download|filedown|fileDown|atch|attach|getFile", re.I)
ATT_FORM = re.compile(r"양식|서식|지원서|이력서|자기소개|동의서|개인정보|신청서|증명서|프로필|서약|확인서|위임장")


def attach_links(soup, page_url):
    """상세 페이지에서 공고문 첨부파일(PDF·한글·워드) 주소를 찾는다. 지원서 양식류는 뺀다."""
    got = []
    for a in soup.find_all("a", href=True):
        h = a["href"].strip()
        if not h or h.startswith(("javascript", "#", "mailto")):
            continue
        lab = a.get_text(" ", strip=True)
        if len(lab) < 3 and a.parent and len(a.parent.find_all("a")) == 1:
            lab = a.parent.get_text(" ", strip=True)[:120]
        if "미리보기" in a.get_text() or ATT_FORM.search(lab):
            continue
        if not (re.search(r"\.(?:pdf|hwpx?|docx?)\b", lab + " " + h, re.I) or ATT_EXT.search(h)):
            continue
        u2 = urljoin(page_url, h)
        if u2 not in got:
            got.append(u2)
    # 공고문처럼 보이는 이름(공고·채용·모집·계획)을 앞으로
    got.sort(key=lambda u: 0)
    return got


ROLLING = re.compile(r"(?:채용|모집|충원|선발|결원)\s*(?:시|될\s*때)\s*까지|(?:채용|모집|충원)\s*시\s*마감|상시\s*(?:채용|모집|접수)|수시\s*(?:채용|모집|접수)|~\s*채용\s*시|소정\s*인원\s*충원")
_pdf_budget = [70]


def fetch_bytes(url):
    host = urlparse(url).netloc
    if host in _dead_hosts or host in _dead_att:
        raise RuntimeError(host)
    try:
        r = requests.get(url, headers=hdr(url), timeout=TIMEOUT, verify=False)
    except (requests.exceptions.ConnectTimeout, requests.exceptions.ReadTimeout, requests.exceptions.ConnectionError):
        _dead_att.add(host)   # 첨부 내려받기만 건너뛴다(게시판 목록 수집은 막지 않는다)
        raise
    r.raise_for_status()
    time.sleep(0.7)
    return r.content if len(r.content) <= 6_000_000 else b""


def _hwp_text(data):
    """한글(.hwp) 파일 본문 글자만 뽑는다(압축·암호 없는 일반 문서). 실패하면 빈 문자열."""
    import io, zlib, struct
    import olefile
    ole = olefile.OleFileIO(io.BytesIO(data))
    head = ole.openstream("FileHeader").read()
    compressed = bool(head[36] & 1) if len(head) > 36 else True
    if len(head) > 36 and head[36] & 2:
        return ""   # 암호 걸린 문서
    out = []
    for name in sorted(n for n in ole.listdir() if n[0] == "BodyText"):
        raw = ole.openstream(name).read()
        if compressed:
            raw = zlib.decompress(raw, -15)
        out.append(_hwp_records(raw))
        if sum(map(len, out)) > 20000:
            break
    return " ".join(out)


def _hwp_records(raw):
    import struct
    i, n, parts = 0, len(raw), []
    while i + 4 <= n:
        h = struct.unpack_from("<I", raw, i)[0]
        i += 4
        tag, size = h & 0x3FF, h >> 20
        if size == 0xFFF:
            if i + 4 > n:
                break
            size = struct.unpack_from("<I", raw, i)[0]
            i += 4
        if tag == 67:   # HWPTAG_PARA_TEXT
            t = raw[i:i + size].decode("utf-16le", "ignore")
            t = "".join(ch if (ch >= " " or ch in "\n\t") else " " for ch in t)
            parts.append(t)
        i += size
    return " ".join(parts)


def _zip_text(data):
    """한글(.hwpx)·워드(.docx) 안의 글자를 뽑는다."""
    import io, zipfile
    z = zipfile.ZipFile(io.BytesIO(data))
    names = sorted(n for n in z.namelist() if re.search(r"(Contents/section\d+\.xml|word/document\.xml)$", n))
    out = []
    for n in names[:4]:
        x = z.read(n).decode("utf-8", "ignore")
        x = re.sub(r"</(?:hp:p|w:p)>", "\n", x)
        out.append(re.sub(r"<[^>]+>", "", x))
    return " ".join(out)


def attach_text(url):
    """첨부파일(PDF·한글·워드)을 받아 글자를 돌려준다. 읽을 수 없으면 빈 문자열."""
    import io
    data = fetch_bytes(url)
    return text_from_bytes(data)


def ocr_bytes(data):
    """이미지(공고문 사진)를 글자로 바꾼다. tesseract가 없으면 빈 문자열."""
    import shutil, subprocess, tempfile
    exe = shutil.which("tesseract")
    if not exe or len(data) < 15000:
        return ""
    with tempfile.NamedTemporaryFile(suffix=".img") as f:
        f.write(data)
        f.flush()
        try:
            r = subprocess.run([exe, f.name, "-", "-l", "kor+eng", "--psm", "6"], capture_output=True, timeout=60)
            return r.stdout.decode("utf8", "replace")
        except Exception:
            return ""


_ocr_budget = [20]
IMG_SKIP = re.compile(r"logo|icon|btn|button|banner|common|sns|blank|bg_|arrow|profile|thumb|qr|footer|header|menu|bullet|ico_", re.I)


def image_links(soup, page_url):
    """본문 안의 공고문 이미지 주소(로고·버튼 등은 제외)."""
    from urllib.parse import urljoin
    out = []
    for im in soup.find_all("img"):
        src = (im.get("src") or "").strip()
        if not src or src.startswith("data:") or IMG_SKIP.search(src) or IMG_SKIP.search(" ".join(im.get("class") or [])):
            continue
        u = urljoin(page_url, src)
        if u not in out:
            out.append(u)
    return out


def text_from_bytes(data):
    import io
    if data[:4] == b"\x89PNG" or data[:3] == b"\xff\xd8\xff":
        return ocr_bytes(data)
    if data[:4] == b"%PDF":
        from pypdf import PdfReader
        rd = PdfReader(io.BytesIO(data))
        return " ".join((p.extract_text() or "") for p in rd.pages[:3])
    if data[:2] == b"PK":
        return _zip_text(data)
    if data[:4] == b"\xd0\xcf\x11\xe0":
        return _hwp_text(data)
    return ""


pdf_text = attach_text   # 예전 이름 호환


def info_from_text(title, txt):
    """공고 요약(근무 형태 · 사서자격증 · 급여)을 본문에서 뽑는다. 못 찾은 항목은 뺀다."""
    txt = " ".join(txt.split())
    info = {}
    kind = r"무기계약직|정규직|공무직|임기제|기간제|계약직|위촉직|시간제|인턴|별정직"
    m = re.search(kind, title) or re.search(kind, txt[:3000])
    if m:
        info["type"] = m[0]
    m = re.search(r"사서\s*자격증|정사서|준사서|사서\s*자격", txt)
    if m:
        ctx = txt[max(0, m.start() - 30): m.end() + 60]
        if "우대" in ctx:
            info["cert"] = "사서자격증 우대"
        elif re.search(r"필수|소지자|소지\s*한|보유자|요함|자격을\s*갖춘", ctx):
            info["cert"] = "사서자격증 필요"
    m = re.search(r"(연봉|월\s*급여|월급|급여|보수|시급)\s*[:：]?\s*(약\s*)?[\d,]+\s*(만\s*원|원)", txt)
    if m:
        info["pay"] = re.sub(r"\s+", " ", m[0])[:24]
    m = re.search(r"(?:모집|채용|선발)\s*(?:인원|규모)\s*[:：]?\s*(?:각\s*)?(?:약\s*)?(\d{1,3})\s*명", txt) or re.search(r"(\d{1,3})\s*명\s*(?:을\s*)?(?:모집|채용|선발)", txt)
    if m:
        info["n"] = m[1] + "명"
    m = re.search(r"(?:근무|계약|고용)\s*기간\s*[:：]?\s*([^\n]{4,45}?)(?=\s{2,}|\s*(?:근무|급여|보수|접수|모집|지원|응시|제출|담당|문의|$)|[※○●ㅇ])", txt)
    if m and re.search(r"\d", m[1]) and not re.search(r"\d{1,2}\s*:\s*\d{2}|[\]\[]|경력", m[1]):
        info["term"] = re.sub(r"\s+", " ", m[1]).strip(" .,:-")[:40]
    ways = [w for w, p in (("이메일", r"e-?mail|이메일|메일\s*접수"), ("우편", r"우편|등기"), ("방문", r"방문\s*(?:접수|제출)|직접\s*(?:방문|제출)"), ("온라인", r"온라인\s*접수|채용\s*(?:시스템|사이트)|홈페이지\s*접수|인터넷\s*접수")) if re.search(p, txt, re.I)]
    if ways:
        info["way"] = "·".join(ways[:3])
    m = re.search(r"(?:제출\s*서류|구비\s*서류)\s*[:：]?\s*(.{6,70}?)(?=\s*(?:접수|제출\s*방법|전형|문의|※|○|●|$))", txt)
    if m and not re.search(r"\.(hwp|pdf|docx?|xlsx?)|양식|첨부", m[1], re.I):
        info["docs"] = re.sub(r"\s+", " ", m[1]).strip(" .,:-")[:60]
    return info


BAD_HOST = re.compile(r"alio\.go\.kr|alioplus|mofe\.go\.kr|youtube|facebook|instagram|play\.google|apple\.com|cnu\.ac\.kr|\.pdf|\.hwp", re.I)


CLOSED_LABEL = re.compile(r"^\s*[\[(<【]?\s*(채용\s*완료|모집\s*완료|채용\s*종료|모집\s*종료|공고\s*종료|접수\s*종료|접수\s*마감|채용\s*마감|모집\s*마감|마감\s*됨|마감\s*되었습니다)\s*[\])>】]?\s*$")


def page_closed(soup):
    """상세 페이지에 '채용완료' 같은 상태 표시가 따로 붙어 있는지(본문 문장 속 단어는 제외)."""
    for el in soup.find_all(["span", "em", "strong", "b", "i", "label", "p", "div", "td", "dd"], limit=4000):
        if el.find(True) and len(el.find_all(True)) > 2:
            continue
        t = el.get_text(" ", strip=True)
        if t and len(t) <= 12 and CLOSED_LABEL.match(t):
            if el.name == "a" and el.get("href"):
                continue   # 메뉴 링크는 제외
            return True
    return False


NON_OFFICE = re.compile(r"강사|비전임|교수|교원|초빙|겸임|상담|심리|간호|영양|조리|급식|청소|미화|경비|방호|운전|시설\s*(?:관리|직)|안전\s*관리자|임상|약사|치과|의사|통\s*[·ㆍ]?\s*번역|코치|트레이너|박사\s*후|[Pp]ost-?\s*[Dd]oc|참여\s*기업|참가\s*기업|입주\s*기업|수혜\s*기업|지원\s*사업|참가자|참여자|수강생|교육생|공모전|설명회|경진대회|세미나|입찰|카운[슬셀]|오퍼레이터|슈퍼바이저|바리스타|카페|커피|매점|판매원|제과|제빵|사감|미용사|조리사|영업사원|멘토링|집필|편찬|건강\s*코디|주방|종사원")
OFFICE_OK = re.compile(r"행정|사무|사서|일반직|교학|총무|도서관|학술정보|지원직|연구관리|연구지원")
CORE_OK = re.compile(r"사서|행정|사무|직원|계약직|기간제|무기계약|정규직|조교|인턴|전담|일반직|교직원|총무|교학|기록|학술정보")


HEALTH = "docs/health.json"


def update_health(sources, results, today):
    """소스별 마지막 성공·연속 실패·0건 지속을 기록한다(서버 'gh'와 PC 'pc'를 따로)."""
    who = "gh" if os.environ.get("GITHUB_ACTIONS") else "pc"
    try:
        h = json.load(open(HEALTH, encoding="utf-8"))
    except Exception:
        h = {}
    for src, (found, err) in zip(sources, results):
        e = h.setdefault(src["name"], {})
        r = e.setdefault(who, {})
        hard = bool(err) and not err.endswith("0건 수집") and "0건 수집" not in err
        r["run"] = today
        r["n"] = len(found)
        if hard:
            r["fails"] = r.get("fails", 0) + 1
            r["err"] = err.split(": ", 1)[-1][:80]
        else:
            r["fails"] = 0
            r["ok"] = today
            r.pop("err", None)
        if found:
            r["nonzero"] = today
        e["cat"] = src.get("category", "대학")
    h = {k: v for k, v in h.items() if k in {s["name"] for s in sources}}
    json.dump(h, open(HEALTH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return h


def non_office(title):
    """사무·행정·사서 계열이 아닌 직종(강사·상담사·간호 등)이면 True. 모든 수집 경로에 공통으로 적용한다."""
    if re.search(r"\.(?:pdf|hwpx?|docx?|xlsx?|zip)\s*$", title.strip(), re.I) or re.search(r"\(\s*테스트\s*\)|테스트\s*공고", title):
        return True   # 첨부파일 이름 그대로인 글, 시험용 글
    if re.search(r"(?:해양수산|공업|농업|시설|토목|전기|기계|화공|임업|수의|건축|환경)\s*\d\s*급", title) and not re.search(r"사서|행정|전산|사무|도서관", title):
        return True   # 기술직 공무원 채용(사서·행정이 같이 적힌 공고만 남긴다)
    if re.search(r"생산직|제조직|기능직|현장직|화폐본부|제지본부|생산\s*(?:근로|사원)", title) and not re.search(r"사무|행정|사서", title):
        return True
    if re.search(r"환경\s*관리원|환경\s*미화원|시설\s*관리원", title):
        return True   # 도서관 이름이 들어 있어도 청소·시설 관리 인력은 사무직이 아니다
    if re.search(r"고사장|합격자|최종\s*합격|면접\s*(?:일정|대상|전형\s*안내)|전형\s*결과|결과\s*(?:안내|발표|공지)", title):
        return True   # 채용 결과·시험 안내(모집 공고 아님)
    return bool(NON_OFFICE.search(title)) and not OFFICE_OK.search(title)


def low_conf(j):
    """제목만으로는 사서·행정 공고인지 애매하게 통과한 공고(화면에 '확인 필요' 표시)."""
    return j.get("link_bad") or j.get("reason") == "본문" or not CORE_OK.search(j.get("title", ""))


def fill_deadlines(jobs):
    """상세 페이지(필요하면 첨부 PDF)를 열어 마감일이 비어 있으면 채우고, 공고 요약도 만든다."""
    today_s = datetime.datetime.now(KST).date().isoformat()
    todo = [j for j in jobs if (j.get("dl_tried") != 5 or j.get("info_ver") != 3 or j.get("dl_ver") != 9 or ("nst.re.kr" in j.get("url", "") and j.get("lk_ver") != 2)) and j.get("url")]
    seen_ids = {id(j) for j in todo}
    soon = (datetime.date.today() + datetime.timedelta(days=4)).isoformat()
    todo += [j for j in jobs if id(j) not in seen_ids and j.get("chk") != today_s and j.get("url") and (not j.get("deadline") or j["deadline"] <= soon) and j.get("category") != "공기업"]
    todo.sort(key=lambda j: j["date"] or j["first_seen"], reverse=True)
    for j in todo:
        if _dl_budget2[0] <= 0:
            break
        _dl_budget2[0] -= 1
        posted = j["date"] or j["first_seen"]
        try:
            page_url = j["url"]
            soup = BeautifulSoup(fetch(page_url), "html.parser")
            txt = soup.get_text(" ")
            j["chk"] = today_s
            if page_closed(soup):
                j["closed"] = "채용 완료"
            elif j.get("closed") == "채용 완료" and not j.get("closing"):
                j.pop("closed", None)   # 다시 열렸으면 표시 해제
            if "nst.re.kr" in page_url:
                # NST 게시판 상세 페이지는 각 연구소 공고 주소만 담고 있어서 그 링크를 따라간다
                m = re.search(r"주소 링크\s*(https?://\S+)", txt)
                if m:
                    page_url = m[1].replace("&amp;", "&")
                    # 화학연: NST에 적힌 주소가 잘못된 형태라 실제 공고 주소 형식으로 고친다
                    page_url = re.sub(r"(krict\.re\.kr/prog/jobOffer/)kor(sub\d+_\d+_\d+_\d+)\.do\?nttId=(\d+)\S*", r"\1kor/\2/view.do?nttId=\3&pageIndex=1", page_url)
                    j["link"] = page_url
                    try:
                        raw = fetch(page_url)
                        if re.search(r"존재하지\s*않는|찾을\s*수\s*없|삭제된\s*(게시|글|공고)|잘못된\s*(접근|경로|주소)", raw[:6000]):
                            j.pop("link", None)   # 연구소 쪽에서 없어진 페이지면 NST 게시글 주소를 그대로 쓴다
                        else:
                            soup = BeautifulSoup(raw, "html.parser")
                            txt = soup.get_text(" ")
                    except Exception as e:
                        if re.search(r"\b(404|410)\b", str(e)):
                            j.pop("link", None)
                        # 그 밖의 접속 실패(시간 초과 등)는 링크를 그대로 둔다
            elif "alio.go.kr" in page_url or "lis.cnu.ac.kr" in page_url:
                # 중계 사이트 상세 페이지 안에 있는 원문 공고 주소를 찾는다
                for a in soup.find_all("a", href=True):
                    h = a["href"].strip()
                    t = a.get_text(" ").strip()
                    if h.startswith("http") and t.startswith("http") and "download" not in h and not BAD_HOST.search(h):
                        j["link"] = h
                        break
                if j.get("link") and "lis.cnu.ac.kr" in page_url:
                    # 모음 사이트가 알려 준 원문 주소가 엉뚱한 글인지 확인: 학교 이름이 원문에 없으면 링크를 버린다
                    try:
                        lt = " ".join(BeautifulSoup(fetch(j["link"]), "html.parser").get_text(" ").split())
                        sch = re.search(r"([가-힣]{2,8}?)(?:대학교|대학|대)", re.sub(r"^\[[^\]]*\]\s*", "", j["title"]))
                        if sch and sch[1][:2] not in lt:
                            j.pop("link", None)
                            j["link_bad"] = True
                    except Exception:
                        pass   # 접속 실패는 링크를 그대로 둔다
            dl_txt = txt
            flat0 = " ".join(txt.split())
            if page_url in _LIST_URLS and len(re.findall(r"20\d\d[.\-/]\s?\d{1,2}[.\-/]\s?\d{1,2}", flat0)) >= 10:
                # 여러 공고가 한 화면에 나열된 목록 페이지: 이 공고의 제목 바로 근처에서만 날짜를 찾는다
                kp = flat0.find(j["title"][:14])
                if kp >= 0:
                    dl_txt = flat0[max(0, kp - 10): kp + len(j["title"]) + 160]
            if page_url in _LIST_URLS:
                kp2 = flat0.find(j["title"].strip())
                if kp2 < 0:
                    kp2 = flat0.find(j["title"][:14])
                if kp2 >= 0 and re.search(r"[\(\[]\s*(?:접수\s*)?(?:마감|종료)\s*[\)\]]", flat0[kp2: kp2 + len(j["title"]) + 12]):
                    j["closed"] = "마감"   # 목록 화면에서 이 공고 제목 옆에 (마감) 표시가 있다
            new_dl = deadline_from_text(dl_txt, posted)
            if not j.get("deadline") or (new_dl and j.get("dl_ver") != 9):
                j["deadline"] = new_dl or j.get("deadline", "")   # 개선된 규칙으로 다시 읽은 값이 있으면 옛 값을 바로잡는다
            alltxt = txt
            if not j["deadline"] and _pdf_budget[0] > 0:
                links = attach_links(soup, page_url)
                for u2 in links[:3]:
                    if _pdf_budget[0] <= 0:
                        break
                    _pdf_budget[0] -= 1
                    try:
                        ptxt = pdf_text(u2)
                    except Exception:
                        continue
                    alltxt += " " + ptxt
                    j["deadline"] = deadline_from_text(ptxt, posted)
                    if j["deadline"]:
                        break
            if not j["deadline"] and _ocr_budget[0] > 0:
                # 글자로는 못 찾았으면 본문 이미지(공고문 사진)를 글자로 바꿔 읽어 본다
                for u3 in image_links(soup, page_url)[:4]:
                    if _ocr_budget[0] <= 0:
                        break
                    try:
                        data3 = fetch_bytes(u3)
                    except Exception:
                        continue
                    if len(data3) < 15000:
                        continue
                    _ocr_budget[0] -= 1
                    otxt = ocr_bytes(data3)
                    alltxt += " " + otxt
                    j["deadline"] = deadline_from_text(otxt, posted)
                    if j["deadline"]:
                        j["ocr"] = True
                        break
            if not j.get("deadline") and ROLLING.search(" ".join(alltxt.split())):
                j["rolling"] = True   # "채용 시까지" 같은 상시 모집
            else:
                j.pop("rolling", None)
            if not j.get("deadline"):
                # 마감일을 못 찾은 이유를 나중에 분석할 수 있게 주변 문구를 남긴다
                flat = " ".join(alltxt.split())
                sn = []
                for mm in re.finditer(r"접수|마감|지원\s*기간|공고\s*기간|모집\s*기간|원서", flat):
                    sn.append(flat[max(0, mm.start() - 30): mm.start() + 90])
                    if len(sn) >= 4:
                        break
                att = [a.get_text(" ", strip=True)[:40] for a in soup.find_all("a", href=True) if re.search(r"hwp|pdf|download|첨부|file", a["href"] + a.get_text(), re.I)][:4]
                j["dl_hint"] = {"len": len(flat), "snip": sn, "att": att}
            info = info_from_text(j["title"], alltxt)
            if info:
                j["info"] = info
            j["dl_tried"] = 5
            j["info_ver"] = 3   # 근무기간·모집인원·접수방법·제출서류까지 뽑았다는 표시
            j["dl_ver"] = 9   # 마감일 패턴 개선 후 한 번 다시 시도했다는 표시
            j["lk_ver"] = 2   # 연구소 링크를 확인·보정했다는 표시
        except Exception:
            pass   # 접속 실패는 다음에 다시 시도


# 학교 채용시스템(지원 화면) 주소 → 공고를 볼 수 있는 학교 채용공고 게시판
LINK_FIX = {"paims.ajou.ac.kr": "https://www.ajou.ac.kr/kr/guide/recruit.do"}
ORG_STRIP = re.compile(r"\(주\)|㈜|\s|한국|학교")


def dedupe(rows):
    """같은 공고가 여러 출처에서 들어오면 하나로 합친다(마감일이 있는 쪽을 대표로)."""
    out, toks = [], []
    for j in rows:
        t = norm_title(j["title"])
        o = ORG_STRIP.sub("", j["school"])
        hit = None
        for i, k in enumerate(out):
            if t and toks[i] and (j.get("reason") == "전국") != (k.get("reason") == "전국"):
                # 모음 게시판 글과 학교 자체 공고: 같은 학교이고 부서(…팀·센터 등) 이름이 같으면 같은 공고로 본다
                ko_ = ORG_STRIP.sub("", k["school"])
                if o and ko_ and (o in ko_ or ko_ in o):
                    dept = [w for w in (t & toks[i]) if re.search(r"(팀|센터|처|실|단|부|과|원|관)$", w) and not re.search(r"대학|공고|채용|모집", w)]
                    if dept and any("도서관" in w for w in (t & toks[i])):
                        hit = i
                        break
            if not t or not toks[i] or abs(len(t) - len(toks[i])) > 3:
                continue
            jac = len(t & toks[i]) / len(t | toks[i])
            ko = ORG_STRIP.sub("", k["school"])
            same_org = bool(o and ko and (o in ko or ko in o))
            if (jac >= 0.7 and same_org) or jac >= 0.85:
                hit = i
                break
            # 모음 게시판의 "사서직 채용" 글 = 같은 학교 자체 게시판의 "도서관 포함" 통합 공고
            if same_org and (j.get("reason") == "전국") != (k.get("reason") == "전국"):
                ag, di = (j, k) if j.get("reason") == "전국" else (k, j)
                if "사서" in ag["title"] and "도서관" in di["title"] and di["category"] != "대학":
                    di["category"] = "대학"
                    hit = i
                    break
        if hit is None:
            out.append(j)
            toks.append(t)
            continue
        k = out[hit]
        # 대표 링크는 학교 자체 게시판 글을 우선(전국 통합 게시판 글은 다른 학교 사이트로 연결되므로 뒤로 미룬다)
        j_agg, k_agg = j.get("reason") == "전국", k.get("reason") == "전국"
        if (k_agg and not j_agg) or (k_agg == j_agg and j.get("deadline") and not k.get("deadline")):
            rep, other = j, k
        else:
            rep, other = k, j
        if other.get("deadline") and not rep.get("deadline"):
            rep["deadline"] = other["deadline"]
        rep["also"] = list(dict.fromkeys(rep.get("also", []) + other.get("also", []) + [other["url"]]))
        if other.get("closed") and not rep.get("closed"):
            rep["closed"] = other["closed"]
        out[hit] = rep
    return out


def norm_title(t):
    return set(re.findall(r"[0-9A-Za-z가-힣]+", CLOSE_WORDS.sub(" ", t)))


def mark_closed(jobs):
    """새 공지(최종합격자 안내 등)로 마감하는 학교: 같은 학교의 원본 공고에 closed 표시."""
    closers = [j for j in jobs.values() if j.get("closing")]
    for c in closers:
        ct = norm_title(c["title"])
        if not ct:
            continue
        for o in jobs.values():
            if o.get("closing") or o["school"] != c["school"]:
                continue
            if o["date"] and c["date"] and o["date"] > c["date"]:
                continue
            ot = norm_title(o["title"])
            if ot and len(ot & ct) / len(ot | ct) >= 0.7:
                o["closed"] = "채용 완료"
    return [j for j in jobs.values() if not j.get("closing")]


try:
    REGIONS = json.load(open("regions.json", encoding="utf-8"))
except Exception:
    REGIONS = {}


DROPPED = {}


def main():
    sources = json.load(open("sources.json", encoding="utf-8"))
    try:
        auto = json.load(open("sources_auto.json", encoding="utf-8"))   # 자동 탐색으로 찾은 대학 게시판
        manual = {x["name"] for x in sources} | {"고려대학교(세종)", "홍익대학교", "한양대학교", "중앙대학교", "성균관대학교", "동국대학교", "경희대학교", "이화여자대학교"}
        auto = [x for x in auto if x["name"] not in manual]   # 직접 설정한 학교는 자동 탐색분을 쓰지 않는다
        for x in auto:
            x["auto"] = True
        sources += auto
    except FileNotFoundError:
        pass
    _LIST_URLS.update(u for s_ in sources for u in s_.get("urls", []) if isinstance(u, str))
    try:
        prev = json.load(open(OUT, encoding="utf-8"))
        for j in prev["jobs"]:
            j["title"] = re.sub(r"D-\d+\s*", "", j["title"])
        old = {j["school"] + j["title"] + j["date"]: j for j in prev["jobs"]} if prev.get("v") == VERSION else {}
        _dl_cache.update({j["url"]: j["deadline"] for j in prev["jobs"] if j.get("deadline")})
    except Exception:
        old = {}
    now = datetime.datetime.now(KST)
    today = now.strftime("%Y-%m-%d")
    jobs, errors = {}, []

    def run_src(src):
        if not src.get("urls"):
            return [], f"{src['name']}: URL 미설정"
        try:
            found = crawl_recruiter(src) if src.get("mode") == "recruiter" else crawl_saramin(src) if src.get("mode") == "saramin" else crawl_cau(src) if src.get("mode") == "cau" else crawl_hongik(src) if src.get("mode") == "hongik" else crawl_ku(src) if src.get("mode") == "korea_univ" else crawl_sogang(src) if src.get("mode") == "sogang" else crawl_nationwide(src) if src.get("mode") == "nationwide" else crawl(src, old)
            err = ""
            if src.get("warn_empty") and not found:
                html = fetch(src["urls"][0])
                i = html.find("articleNo=")
                err = f"{src['name']}: 0건 수집(후보글 {src.get('_cand', 0)}개 검사, 페이지 {len(html)}자, 링크 {html.count('<a ')}개, articleNo {html.count('articleNo=')}회, 샘플: {html[max(0, i - 120): i + 160] if i >= 0 else html[:200]})".replace("\n", " ")
            for it in found:
                if not it.get("deadline"):   # 이전 결과를 재사용한 항목도 제목의 마감일을 다시 읽는다
                    it["deadline"] = find_deadline(it.get("title", ""), it.get("title", ""), it.get("date", ""))
            if src.get("auto"):
                found = [it for it in found if auto_ok(src, it)]   # 이전 결과를 재사용한 항목도 같은 기준으로 다시 거른다
            return found, err
        except Exception as e:
            return [], f"{src['name']}: {str(e)[:160]}"

    _prog = {"n": 0, "t0": time.time()}
    _plock = threading.Lock()
    _total = len(sources)
    _run_src = run_src

    def run_src(src):                                                     # 진행률 표시(PC 창에서 확인용)
        r = _run_src(src)
        with _plock:
            _prog["n"] += 1
            n = _prog["n"]
            el = time.time() - _prog["t0"]
            eta = el / n * (_total - n)
            _bar(n, _total, el, eta)
        return r

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(run_src, sources))   # 순서는 sources.json 순서 그대로 유지
    health = update_health(sources, results, today)
    for src, (found, err) in zip(sources, results):
        if err:
            errors.append(err)
        for it in found:
            if it["school"] in REGIONS and not it.get("region"):
                it["region"] = REGIONS[it["school"]]   # 학교개황의 소재지
            it.setdefault("category", src.get("category", "대학"))
            key = it["school"] + it["title"] + it["date"]
            it["first_seen"] = old.get(key, {}).get("first_seen", today)
            if old.get(key, {}).get("closed"):
                it["closed"] = old[key]["closed"]
            if old.get(key, {}).get("dl_tried"):
                it["dl_tried"] = old[key]["dl_tried"]
                for f in ("info", "link", "rolling", "ocr", "link_bad", "dl_hint", "dl_ver", "lk_ver", "info_ver", "chk"):
                    if old[key].get(f):
                        it[f] = old[key][f]
                if not it.get("deadline") and old[key].get("deadline"):
                    it["deadline"] = old[key]["deadline"]
            jobs[key] = it
    auto_names = {x["name"] for x in sources if x.get("auto")}
    have_st = {(j["school"], j["title"]) for j in jobs.values()}   # 게시일이 새로 읽혀 키가 바뀐 공고가 옛 항목과 겹쳐 남지 않게
    for k, v in old.items():
        if (v.get("school"), v.get("title")) in have_st:
            continue
        if k not in jobs and v.get("school") not in auto_names and not (v.get("school", "").startswith("고려대학교") and (KU_NO.search(v["title"]) or "펠로우" in v["title"])) and not (v.get("category") == "공기업" and re.search(r"지킴이|순찰|노무원|환경관리|현장관리|휴게소|경륜|경정|투표권|전문경력|본부장", v["title"])) and not re.search(r"NCS|HISTORY|^채용정보$|^(?:GISTian|공지|채용공고|취업정보|공지사항|취업상담신청|인쇄|기타|알림마당|발전기금|모바일.*메뉴.*|전체 메뉴 닫기)$", v["title"]) and (now.date() - datetime.date.fromisoformat(v["first_seen"])).days <= 30:
            jobs[k] = v

    def fresh(j):
        d = j["date"] or j["first_seen"]
        if j.get("deadline"):
            if j["deadline"] < today:
                return False   # 마감일이 지난 공고는 숨김
            return (now.date() - datetime.date.fromisoformat(d)).days <= 90
        if j["school"].startswith(("충남대 문헌정보학과", "숙명여대 문헌정보학과")):
            return (now.date() - datetime.date.fromisoformat(d)).days <= 10   # 사서 공고 모음 게시판은 마감일이 없는 글이 많아 열흘만 보여줌
        return (now.date() - datetime.date.fromisoformat(d)).days <= 21   # 마감일을 모르면 3주 지난 공고는 숨김
    dropped = {"직종": []}
    live = [j for j in mark_closed(jobs) if fresh(j) and not disabled_only(j["title"]) and not re.search(r"지킴이|전문경력", j["title"])]
    for j in list(live):
        if non_office(j["title"]):
            dropped["직종"].append(j["school"] + " | " + j["title"][:50])
            live.remove(j)
    DROPPED.update(dropped)
    fill_deadlines(live)
    if os.environ.get("CRAWL_DEBUG"):
        for j in jobs.values():
            if j.get("category") in ("공기업", "국공립·공공") and (j["date"] or j["first_seen"]) >= "2026-11-01":
                print("DBG", "KEEP" if (j in live and fresh(j)) else "DROP", j.get("category"), j["school"][:12], "|", j["title"][:60], "| dl=", j.get("deadline"), "| closed=", j.get("closed"), "| dt=", j["date"])
    live = [j for j in live if fresh(j)]
    live.sort(key=lambda j: (j["date"] or j["first_seen"]), reverse=True)
    for j in live:
        if low_conf(j):
            j["conf"] = "low"
        else:
            j.pop("conf", None)
    for j in live:
        # 제목 끝에 붙은 "2026.12.02 / 기관명", 접수기간 날짜 꼬리표를 정리
        j["title"] = re.sub(r"\s*\d{4}[.\-]\d{2}[.\-]\d{2}\s*/.*$", "", j["title"]).strip()
        j["title"] = re.sub(r"\s*·\s*20\d{2}[-.]\d{2}[-.]\d{2}.*$", "", j["title"], flags=re.S).strip()
        t0 = j["title"]
        t0 = re.sub(r"\s+20\d\d\.\d{1,2}\.\d{1,2}\.?\s*조회\s*\d+\s*$", "", t0)
        t0 = re.sub(r"\s*조회\s*\d+\s*$", "", t0)
        t0 = re.sub(r"\s*조회수\s*\d+.*$", "", t0)                                  # 게시판 목록의 조회수 꼬리표
        t0 = re.sub(r"\s*작성일(자)?\s*:?\s*\d{4}[-.]\d{2}[-.]\d{2}.*$", "", t0)       # 작성일 꼬리표
        t0 = re.sub(r"\s+\d{4}-\d{2}-\d{2}\s+\d+\s*$", "", t0)                       # 끝의 '날짜 조회수'
        t0 = re.sub(r"^(?!20(2[4-9])\b)\d{1,4}\s+(?=[가-힣\[(])", "", t0)               # 앞의 글번호
        t0 = re.sub(r"^(공지|채용|경력|신입|상시|새글)\s+", "", t0)
        t0 = re.sub(r"^(공지|채용|경력|신입|상시|새글)\s+", "", t0)
        t0 = re.sub(r"\s+상시$", "", t0)
        t0 = re.sub(r"\s*#\S.*$", "", t0) if len(t0) > 70 else t0              # 본문 미리보기 뒤의 #태그 꼬리
        if len(t0) > 70:                                                          # 본문 미리보기가 붙은 긴 제목은 '…채용 공고'까지만
            m = re.match(r"(.{8,90}?(?:채용|모집|선발)(?:\s*(?:공고|안내|공지))?)(?=\W|$)", t0)
            t0 = m.group(1) if m else t0[:70].rstrip() + "…"
        if j.get("category") in ("대학(행정직)", "과기원", "정출연·연구소") and (j.get("info") or {}).get("cert") == "사서자격증 필요" and (j.get("info") or {}).get("type") != "인턴":
            j["category"] = "대학"                                                 # 사서자격증이 필요한 직원 공고는 사서 탭으로
            if "사서" not in t0:
                t0 += " · 사서자격증 필요"
        j["title"] = t0.strip() or j["title"]
    result = dedupe(live)
    result = [j for j in result if j.get("title") and j.get("url")]
    _STOP = set("공고 채용 공개채용 공개 모집 안내 신규 직원 인력 한국 차 년 년도 상반기 하반기".split())
    def _tok(t):
        return {w for w in re.findall(r"[가-힣A-Za-z]+|\d+", t) if w not in _STOP}
    _keep = []
    for j in result:
        dup = False
        if j.get("category") in ("정출연·연구소", "공기업") and j.get("deadline"):
            ta = _tok(j["title"])
            for k in _keep:
                if k["school"] == j["school"] and k.get("deadline") == j["deadline"] and k.get("category") == j["category"]:
                    tb = _tok(k["title"])
                    if ta and tb and len(ta & tb) / min(len(ta), len(tb)) >= 0.75:
                        dup = True
                        break
        if not dup:
            _keep.append(j)
    result = _keep
    _seen_u = set()
    _tmp = []
    for j in result:                                                            # 같은 링크가 두 번 들어간 경우 하나만 남긴다
        if j["url"] in _seen_u:
            continue
        _seen_u.add(j["url"]); _tmp.append(j)
    result = _tmp
    def _core(t):
        t = re.sub(r"\([^)]*\)|새글|채용|공고|안내|모집|공개|\s+", "", t)
        return t
    AGG = ("숙명여대 문헌정보학과", "충남대 문헌정보학과")
    direct = [_core(j["title"]) for j in result if not j["school"].startswith(AGG)]
    result = [j for j in result if not (j["school"].startswith(AGG) and len(_core(j["title"])) >= 8 and any(_core(j["title"]) in d or d in _core(j["title"]) for d in direct if len(d) >= 8))]   # 취업정보 모음 게시판의 중복 공고 제거
            # 제목·주소가 없는 깨진 항목 제거
    for j in result:
        t0 = j["title"]
        if len(t0) > 70:
            t0 = re.sub(r"\s*#\S.*$", "", t0)
            m = re.match(r"(.{8,90}?(?:채용|모집|선발)(?:\s*(?:공고|안내|공지))?)(?=\W|$)", t0)
            j["title"] = m.group(1) if m else t0[:70].rstrip() + "…"
    for j in result:
        if j.get("link"):
            j["link"] = j["link"].replace("&amp;", "&")
    json.dump({"v": VERSION, "updated": now.strftime("%Y-%m-%d %H:%M KST"),
               "errors": errors, "jobs": result},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    if DROPPED:
        json.dump({"updated": now.strftime("%Y-%m-%d %H:%M KST"), **DROPPED}, open("docs/dropped.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(result)}건 저장, 오류 {len(errors)}건")
    for e in errors:
        print(" -", e)


if __name__ == "__main__":
    sys.exit(main())
