import json, crawler as c
S={x['name']:x for x in json.load(open('sources.json'))}
for n in [k for k in S if k.startswith('알리오 채용정보')]:
    try:
        it=c.crawl_nationwide(S[n]); print('##',n,len(it))
        for i in it[:40]: print('  ',i['school'],'|',i['title'][:50],'|',i['deadline'],'|',i['url'][-12:])
    except Exception as e: print('ERR',n,type(e).__name__,str(e)[:200])
