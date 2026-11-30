"""Save official pages into this folder's pages/: python3 -I tools/fetch.py <tsv of id<TAB>url>.
Writes pages/<id>.<ext>, appends pages/fetch_log.tsv (id, url, final url, status, bytes, sha256, fetched_utc).
An id already saved with status 200 is skipped. Never fetches archive.org (wayback-get only)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv,hashlib,sys,time,requests
from datetime import datetime,timezone
from pathlib import Path
P=Path(__file__).resolve().parents[1]/'pages'; LOG=P/'fetch_log.tsv'
UA='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36'
done=set()
if LOG.exists():
    for r in csv.reader(open(LOG),delimiter='\t'):
        if len(r)>3 and r[3]=='200': done.add(r[0])
for line in open(sys.argv[1]):
    if not line.strip() or line.startswith('#'): continue
    sid,url=line.rstrip('\n').split('\t')[:2]
    if sid in done or 'archive.org' in url: print(sid,'skip'); continue
    try:
        r=requests.get(url,headers={'User-Agent':UA},timeout=(15,60)); raw=r.content; st=r.status_code; fu=r.url; ct=r.headers.get('content-type','')
    except Exception as e:
        raw=b'';st=0;fu=str(e)[:200];ct=''
    ext='pdf' if 'pdf' in ct else ('json' if 'json' in ct else ('csv' if 'csv' in ct else 'html'))
    if raw: (P/f'{sid}.{ext}').write_bytes(raw)
    sha=hashlib.sha256(raw).hexdigest() if raw else ''
    with open(LOG,'a') as f: f.write('\t'.join([sid,url,fu,str(st),str(len(raw)),sha,datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),f'{sid}.{ext}'])+'\n')
    print(sid,st,len(raw),ext); time.sleep(1)
