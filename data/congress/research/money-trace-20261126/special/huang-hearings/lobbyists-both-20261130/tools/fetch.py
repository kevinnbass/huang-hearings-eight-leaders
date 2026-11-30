#!/usr/bin/env python3
"""Fetch lda.gov public API pages, following 'next', at least 2.1 s apart; save each response with sha256 (raw/MANIFEST.tsv).
Usage: python3 -I tools/fetch.py <outdir> <slug> <url>   (skips pages already saved: idempotent)"""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import sys, os, json, time, hashlib, subprocess, datetime, re
out, slug, url = sys.argv[1], sys.argv[2], sys.argv[3]
O = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
man = os.path.join(O, 'raw', 'MANIFEST.tsv')
os.makedirs(out, exist_ok=True)
STAMP = os.path.join(O, 'work', '.last_fetch')
p = 1
d = {}
while url:
    fp = os.path.join(out, f'{slug}-p{p:03d}.json')
    if not os.path.exists(fp):
        try:
            last = float(open(STAMP).read())
        except Exception:
            last = 0
        w = 2.1 - (time.time() - last)
        if w > 0: time.sleep(w)
        for attempt in range(8):
            r = subprocess.run(['curl', '-s', '-A', 'lda-research-client/1.0', '-o', fp + '.part', '-w', '%{http_code}', url], capture_output=True, text=True)
            open(STAMP, 'w').write(str(time.time()))
            code = r.stdout.strip()
            if code == '200': break
            wait = 30 * (attempt + 1)
            if code == '429':
                try:
                    m = re.search(r'(\d+) second', json.load(open(fp + '.part')).get('detail', ''))
                    if m: wait = int(m.group(1)) + 2
                except Exception: pass
            sys.stderr.write(f'{code} on {url}; waiting {wait}s\n'); time.sleep(wait)
        else:
            sys.exit(f'failed {url}')
        os.replace(fp + '.part', fp)
        b = open(fp, 'rb').read()
        with open(man, 'a') as m:
            m.write('\t'.join([os.path.relpath(fp, O), hashlib.sha256(b).hexdigest(), datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), url, str(len(b))]) + '\n')
    d = json.load(open(fp))
    url = d.get('next'); p += 1
print(slug, 'count', d.get('count'))
