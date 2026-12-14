import json,sys,re
# Rebuild a paged impect result from the session transcript: page 1 = impect_analyze result whose code
# contains MARKER; pages 2..N = impect_resources results for result:<token>/<n>. Writes the joined JSON.
marker, token, out, tr = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
L=[json.loads(l) for l in open(tr)]
uses={}
for x in L:
    m=x.get('message',{}); c=m.get('content') if isinstance(m,dict) else None
    if isinstance(c,list):
        for b in c:
            if isinstance(b,dict) and b.get('type')=='tool_use':
                s=json.dumps(b.get('input',{}))
                if 'impect_analyze' in b.get('name','') and marker in s: uses[b['id']]=1
                sec=b.get('input',{}).get('section','')
                if sec.startswith('result:'+token+'/'): uses[b['id']]=int(sec.rsplit('/',1)[1])
pages={}
for x in L:
    m=x.get('message',{}); c=m.get('content') if isinstance(m,dict) else None
    if isinstance(c,list):
        for b in c:
            if isinstance(b,dict) and b.get('type')=='tool_result' and b.get('tool_use_id') in uses:
                cc=b['content']; t=cc if isinstance(cc,str) else ''.join(i.get('text','') for i in cc if isinstance(i,dict))
                pages[uses[b['tool_use_id']]]=t
n=max(pages); assert sorted(pages)==list(range(1,n+1)), sorted(pages)
body=''
for k in range(1,n+1):
    t=pages[k]
    if not (n == 1 and t.lstrip().startswith('{')): t=t.split('\n',1)[1]  # drop the "[Page k of n ...]" header line (unpaged results have none)
    t=re.sub(r'\n+\[End of page \d+ of \d+[^\]]*\]\s*$','',t)
    body+=t
d=json.loads(body); assert d['success'] and d['error'] is None
json.dump(d['result'],open(out,'w'),ensure_ascii=False,indent=0); print('pages',n,'ok',len(body))
