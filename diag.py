import json, crawler, copy
from bs4 import BeautifulSoup
S=json.load(open('sources.json'))
for s in S:
    if not s['name'].startswith(('알리오','정책','NST')): continue
    raw=[];err=0
    for u in s['urls']:
        url,data=(u['url'],u.get('data')) if isinstance(u,dict) else (u,None)
        try:
            h=crawler.fetch(url,data)
        except Exception as e:
            err+=1;print('  ERR',str(e)[:100]);continue
        for a in BeautifulSoup(h,'html.parser').select(s['selector']):
            raw.append(' '.join(a.get_text(' ',strip=True).split()))
    try: kept=crawler.crawl_nationwide(s)
    except Exception as e: kept=[];print('  crawl ERR',e)
    print('==',s['name'],'pages',len(s['urls']),'err',err,'raw',len(set(raw)),'kept',len(kept))
    kt={k['title'] for k in kept}
    for r in sorted(set(raw)):
        print('   ','O' if r in kt else 'x',r[:70])
