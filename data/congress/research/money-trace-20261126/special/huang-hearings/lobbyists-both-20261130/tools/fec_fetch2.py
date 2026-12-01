#!/usr/bin/env python3
"""v2: every FEC filing on file for the eight's 22 committees (all forms, receipt dates 2023-01-01 to today), from api.open.fec.gov
/filings/ (pages saved in fec/api/, sha256 in fec/MANIFEST.tsv); then every .fec file of a current periodic report (2025 onward) and
every Form 6 (48-hour notice) not already in the project's filings folder, from docquery.fec.gov (saved in fec/files/<cid>/, sha256).
Usage: python3 -I tools/fec_fetch2.py list | files      (idempotent: saved pages and files are skipped)
The API key is read from the pack's .env, sent only to api.open.fec.gov, never printed or saved (the saved URL omits it)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import sys, os, json, time, hashlib, datetime, urllib.request, urllib.parse, urllib.error, subprocess
O = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJ_FIL = (_RC + '/research/money-trace-20261126/filings')
CM = ['C00632257','C00583161','C00583153','C00430991','C00833319','C00377143','C00462374','C00927939','C00570770','C00434191','C00494112',
      'C00561530','C00938795','C00583526','C00503185','C00540302','C00776526','C00827519','C00495887','C00500843','C00916700','C00912543']
MAN = os.path.join(O, 'fec/MANIFEST.tsv')
UA = 'research-client'
def key():
    for ln in open((_RC + '/.env')):
        if ln.startswith('DATA_GOV_API_KEY='): return ln.split('=', 1)[1].strip().strip('\'"')
    sys.exit('no key')
def now(): return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
def record(fp, url):
    b = open(fp, 'rb').read()
    with open(MAN, 'a') as m: m.write('\t'.join([os.path.relpath(fp, O), hashlib.sha256(b).hexdigest(), now(), url, str(len(b))]) + '\n')
_last = [0.0]
def api(path, params):
    q = urllib.parse.urlencode(sorted(params.items()), doseq=True)
    shown = f'https://api.open.fec.gov/v1{path}?{q}'
    for attempt in range(8):
        w = 1.1 - (time.time() - _last[0])
        if w > 0: time.sleep(w)
        _last[0] = time.time()
        try:
            with urllib.request.urlopen(urllib.request.Request(shown + '&api_key=' + key(), headers={'User-Agent': UA}), timeout=120) as r:
                return r.read(), shown
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504): time.sleep(min(300, 15 * (attempt + 1))); continue
            sys.exit(f'HTTP {e.code} for {shown}')
        except (urllib.error.URLError, TimeoutError): time.sleep(10 * (attempt + 1))
    sys.exit('gave up ' + shown)
def pull(tag, path, params):
    out, page = [], 1
    while True:
        fp = os.path.join(O, 'fec/api', f'{tag}-p{page:03d}.json')
        if not os.path.exists(fp):
            b, shown = api(path, dict(params, page=page, per_page=100))
            open(fp + '.part', 'wb').write(b); os.replace(fp + '.part', fp); record(fp, shown)
        d = json.load(open(fp)); out += d['results']
        if page >= (d.get('pagination') or {}).get('pages', 1): break
        page += 1
    return out
def listing():
    allf = {}
    for c in CM:
        allf[c] = pull(f'{c}-filings-2023on', '/filings/', dict(committee_id=c, min_receipt_date='2023-01-01', sort='receipt_date'))
        print(c, len(allf[c]), flush=True)
    return allf
def want(allf):
    W = []
    for c, fs in allf.items():
        for f in fs:
            ft = f.get('form_type') or ''
            fn = f.get('file_number')
            if not fn: continue
            if ft.startswith('F6'): W.append((c, int(fn), 'notice', ft))
            elif ft[:3] in ('F3', 'F3X', 'F3P') or ft.startswith('F3'):
                if f.get('most_recent') and str(f.get('coverage_end_date') or '')[:10] >= '2025-01-01': W.append((c, int(fn), 'report', ft))
    return W
if __name__ == '__main__':
    allf = listing()
    if sys.argv[1:] == ['files']:
        got = have = 0
        for c, fn, kind, ft in want(allf):
            if os.path.exists(f'{PROJ_FIL}/{c}/{fn}.fec'): have += 1; continue
            d = os.path.join(O, 'fec/files', c); os.makedirs(d, exist_ok=True)
            fp = os.path.join(d, f'{fn}.fec')
            if os.path.exists(fp): have += 1; continue
            url = f'https://docquery.fec.gov/dcdev/posted/{fn}.fec'
            r = subprocess.run(['curl', '-sS', '-m', '900', '--retry', '3', '-A', UA, '-o', fp + '.part', url])
            if r.returncode == 0 and os.path.getsize(fp + '.part') > 100:
                os.replace(fp + '.part', fp); record(fp, url); got += 1
            else: print('FAILED', c, fn, kind, ft)
            time.sleep(0.5)
        print('files wanted', len(want(allf)), 'already on disk', have, 'downloaded', got)
