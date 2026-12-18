"""규칙 정답집: 지금까지 틀렸던 사례를 고정해 두고, 코드를 바꿀 때마다 같은 실수가 재발하는지 검사한다.
실행: python tests/test_rules.py  (실패가 있으면 종료코드 1)"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import crawler as c
from bs4 import BeautifulSoup as B

fails = []


def check(name, got, want):
    if got != want:
        fails.append(f"{name}: 기대 {want!r} / 실제 {got!r}")


# 1) 사무·행정·사서가 아닌 직종은 빠져야 한다 (True = 제외)
NON_OFFICE = [
    ("서울대학교 경영대학 1급상담사/2급상담사 채용 공고", True),
    ("KAIST 디지털인문사회과학부 2027학년도 (3.1.부) 신규 강사 채용", True),
    ("한림대학교 겸임교수 채용 안내", True),
    ("2027년 한국해양수산개발원 제1차 무기계약직 공무직(안전관리자) 채용 공고", True),
    ("○○대학교 간호사 채용 공고", True),
    ("○○대학교 시설관리 직원 채용", True),
    ("「2026년 중소기업 장기 정보화 전략 수립 컨설팅 지원 사업」 참여기업 모집 공고", True),
    ("2026년 하반기 소규모 중소기업 혁신 도약 지원 사업 참여기업 모집 공고", True),
    ("창업 경진대회 참가자 모집", True),
    ("카운슬링센터 촉탁직원 채용 공고", True),
    ("[Apple제조업R&D지원센터] 정밀 조립 공정 슈퍼바이저 및 시니어 오퍼레이터 채용", True),
    ("카운슬링센터 행정직원 채용 공고", False),
    ("국립공주대학교 산학협력단 학교기업 카페 프린세스 바리스타(계약직) 신규 채용 공고", True),
    ("1. 상명대학교 산학연구처·산학협력단 한시계약직 채용 공고문.pdf", True),
    ("(테스트) 2026년도 DGIST 인재경영팀 행정원(계약직) 공개채용 공고", True),
    ("2027학년도 학교법인 동국대학교 직원 공개채용 2차 전형(필기고사) 고사장 조회", True),
    ("2026년 제8회 국립목포해양대학교 일반직공무원 경력경쟁채용 공고(해양수산 9급)", True),
    ("2027년도 제1차 한국조폐공사 화폐본부 대체 기간제근로자 채용공고", True),
    ("2026년도 제2회 전남대학교 국가공무원 경력경쟁채용 공고(사서8급, 공업9급, 전산8급, 해양수산9급)", False),
    # 아래는 남아야 하는 정상 공고
    ("아주대학교 사서 채용공고(~12.21)", False),
    ("동국대학교 중앙도서관 학술정보서비스팀 직원(한시계약직) 채용 공고", False),
    ("한국기계연구원 2026년도 제7회 기간제 근로자 공개채용(연구직, 기술직, 행정직)", False),
    ("○○대학교 학생상담센터 행정직원 채용", False),
    ("광주과학기술원 연구지원팀 행정지원직 채용 공고", False),
    ("세종대학교 미래교육원 행정조교 모집(~12/18)", False),
]
for t, want in NON_OFFICE:
    check("직종필터 " + t[:30], c.non_office(t), want)

# 2) 날짜: 제목 속 임용일은 게시일·마감일이 아니다
check("게시일 공백형", c.find_date("x 2026. 12. 09 198"), "2026-12-09")
check("게시일 미래 임용일 건너뜀", c.find_date("세종대 모집공고(2027.01.01채용) 2026.12.08"), "2026-12-08")
check("임용일만 있으면 비움", c.find_date("(2027.01.01채용)"), "")
t = "2027.01.01.부 산학협력단 계약직 채용 공고"
check("마감 임용일(부) 제외", c.find_deadline(t, t + " 2026-12-10", "2026-12-10"), "")
t = "세종대학교 일반사무 계약직 모집공고(2027.01.01채용)"
check("마감 임용일(채용) 제외", c.find_deadline(t, t + " 2026.12.01", "2026-12-01"), "")
check("마감 일반 접수기간", c.find_deadline("a", "a 2026.12.01 2026.12.14", "2026-12-01"), "2026-12-14")

# 3) 본문에서 마감일 읽기
check("본문 12월 17일까지", c.deadline_from_text("모집기간 2026.12.10 ~ 12월 17일 까지", "2026-12-10"), "2026-12-17")
check("본문 서류 제출", c.deadline_from_text("서류 제출 : 12월 17일(수) 17:00까지 이메일", "2026-12-10"), "2026-12-17")
check("본문 임용/근무 종료일은 마감 아님", c.deadline_from_text("근무 개시일 2027.01.01.부 2027년 1월 5일까지 근무", "2026-12-10"), "")

# 4) 상세 페이지의 '채용완료' 표시
check("채용완료 라벨", c.page_closed(B('<div><span class="s">채용완료</span><h3>제목</h3></div>', "html.parser")), True)
check("문장 속 채용완료는 무시", c.page_closed(B("<p>채용완료 후 안내드립니다</p>", "html.parser")), False)
check("메뉴 마감 링크 무시", c.page_closed(B('<ul><li><a href="#">마감</a></li></ul>', "html.parser")), False)

# 5) 상세 정보 오탐
i = c.info_from_text("x", "근무시간 : 10:00~16:30) 근무기간 1년] 경력무관 제출서류 양식(합본).hwp 접수")
check("근무기간 시간대 제외", "term" in i, False)
check("제출서류 파일명 제외", "docs" in i, False)
i = c.info_from_text("x", "근무기간 : 2027.01.01 ~ 2027.12.31 제출서류 : 입사지원서, 자기소개서 접수")
check("근무기간 정상", i.get("term"), "2027.01.01 ~ 2027.12.31")

# 6) 첨부파일 글자 읽기·마감일
import io as _io, zipfile as _zf
_b = _io.BytesIO(); _z = _zf.ZipFile(_b, "w")
_z.writestr("Contents/section0.xml", "<s><hp:p><hp:t>접수기간: 2026. 12. 16.(수) ~ 2026. 12. 28.(월)</hp:t></hp:p></s>"); _z.close()
check("hwpx 마감", c.deadline_from_text(c.text_from_bytes(_b.getvalue()), "2026-12-16"), "2026-12-28")
check("끝 연도 오기", c.deadline_from_text("접수기간: 2026. 12. 16.(수) ~ 2026. 1. 22.(화) 09:00", "2026-12-16"), "2027-01-22")
check("공백 낀 일까지", c.deadline_from_text("접수기간 2026. 12. 15. 일부터 2026. 12. 23 일까지", "2026-12-15"), "2026-12-23")
check("지원서 양식은 첨부 후보 제외", c.attach_links(B('<a href="/a.hwp">양식_입사지원서.hwp</a><a href="/b.hwp">공고문.hwp</a>', "html.parser"), "http://x/p"), ["http://x/b.hwp"])

check("공고기간 라벨", c.deadline_from_text("4. 공고기간 : 2026. 12. 15. 일부터 2026. 12. 23 일까지", "2026-12-04"), "2026-12-23")
check("근무기간 끝은 마감 아님", c.deadline_from_text("근무기간 : 2027. 1. 5 일부터 2027. 2. 3 일까지", "2027-01-02"), "")
check("채용 시까지 감지", bool(c.ROLLING.search("모집기간 : 모집시 까지")), True)


check("지난 공고는 옛 접수기간을 마감일로", c.deadline_from_text("채용지원서 접수 2026. 7. 9.(목) ~ 7. 23.(목) 15일", "2026-12-14"), "2026-07-23")
check("정상 공고는 그대로", c.deadline_from_text("접수 2026. 12. 9.(수) ~ 12. 23.(수)", "2026-12-14"), "2026-12-23")

# 7) 정답 표본(tests/golden.json): 보여야 할 공고가 걸러지거나, 걸러야 할 공고가 통과하면 실패
import json as _json
check("끝 날짜에 월 없는 접수기간", c.deadline_from_text("제출기간: 2026.12.08.(화)~14.(월), 13:00까지", "2026-12-08"), "2026-12-14")
check("일부터 일까지", c.deadline_from_text("모집기간 2026. 12. 15. 일부터 2026. 12. 23 일까지 5. 접수방법", "2026-12-04"), "2026-12-23")
check("근무기간 범위는 마감일 아님", c.deadline_from_text("근무기간 2027.1.1~31일", "2026-12-08"), "")
_g = _json.load(open(os.path.join(os.path.dirname(__file__), "golden.json"), encoding="utf8"))
_miss = [t for t in _g["keep"] if c.non_office(t)]
_leak = [t for t in _g["drop"] if not c.non_office(t)]
for t in _miss:
    fails.append("정답 표본: 보여야 하는 공고가 걸러짐 → " + t[:60])
for t in _leak:
    fails.append("정답 표본: 걸러야 하는 공고가 통과함 → " + t[:60])
print("정답 표본: 보존 %d건 중 %d건 손실, 제외 %d건 중 %d건 누출" % (len(_g["keep"]), len(_miss), len(_g["drop"]), len(_leak)))

if fails:
    print("실패 %d건" % len(fails))
    for f in fails:
        print(" -", f)
    sys.exit(1)
print("모든 규칙 검사 통과")
