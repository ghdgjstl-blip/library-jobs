"""discovered.json(탐색 결과) -> sources_auto.json(수집 대상) 변환"""
import json
kinds = json.load(open("kinds.json", encoding="utf-8"))
d = json.load(open("discovered.json", encoding="utf-8"))
man = {s["name"] for s in json.load(open("sources.json", encoding="utf-8"))}
out = []
for r in d:
    u = r.get("url")
    if not u or r["name"] in man:
        continue
    k = kinds.get(r["name"], "")
    out.append({"name": r["name"], "category": "대학", "check_detail": True, "staff": True, "max_detail": 8,
                "junior": k in ("전문대학", "기능대학") or "폴리텍" in r["name"], "urls": [u.split("#")[0]]})
json.dump(out, open("sources_auto.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(out), "곳 저장")
