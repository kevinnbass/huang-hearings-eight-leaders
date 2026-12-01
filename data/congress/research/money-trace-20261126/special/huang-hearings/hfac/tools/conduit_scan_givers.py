"""v10 (round 5, item C): every ActBlue / WinRed earmark line, ANY employer, to Mast's or Meeks's committees from a surname of the counted givers, in the conduit
report versions in force for the counted gifts' dates (latest version per coverage, M/fec-efile-bulk/index.tsv). The nvidia-side raw scan keeps only lines that
carry an Anthropic or Nvidia string, so a conduit line for the same gift filed under another employer would be missed there; this scan reads them.
Run: python3 -I tools/conduit_scan_givers.py     writes tables/conduit_giver_lines.tsv (resumable: a file already scanned is skipped via work/cg_<file>.tsv)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, zipfile, re
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]; T = HERE / 'tables'; M = HERE.parents[2]; B = M / 'fec-efile-bulk'
W = HERE / 'audit-r5' / 'work'; W.mkdir(parents=True, exist_ok=True)
CIDS = [b'C00632257', b'C00583161', b'C00583153', b'C00430991', b'C00833319', b'C00377143']
g = list(csv.DictReader(open(T / 'gifts.tsv'), delimiter='\t'))
SUR = sorted({r['person_as_filed'].split(',')[0].upper() for r in g})
idx = list(csv.DictReader(open(B / 'index.tsv'), delimiter='\t'))
pick = {}
for r in idx:
    if r['filer_id'] in ('C00401224', 'C00694323') and r['base_form'] == 'F3X':
        k = (r['filer_id'], r['cov_from'], r['cov_through'])
        if k not in pick or int(r['file_number']) > int(pick[k]['file_number']): pick[k] = r
dates = sorted({r['date'].replace('-', '') for r in g})
need = {}
for k, r in pick.items():
    for d in dates:
        # the gift's date or up to 3 days before it (conduit dates may precede the committee's)
        if r['cov_from'] <= d and str(int(d) - 3) <= r['cov_through'] or (r['cov_from'] <= d <= r['cov_through']): need[r['file_number']] = r
pat = re.compile(rb'\|(' + b'|'.join(s.encode() for s in SUR) + rb')\|', re.I)
out = []
for fn, r in sorted(need.items()):
    dst = W / f'cg_{fn}.tsv'
    if not dst.exists():
        hits = []
        with zipfile.ZipFile(B / f"{r['day']}.zip") as z, z.open(r['member']) as fh:
            tail = b''
            while True:
                buf = fh.read(64 << 20); data = tail + buf
                if buf:
                    cut = data.rfind(b'\n'); data, tail = data[:cut + 1], data[cut + 1:]
                for ln in data.split(b'\n'):
                    if any(c in ln for c in CIDS):
                        l2 = ln.replace(b'\x1c', b'|')
                        if pat.search(l2): hits.append(l2.rstrip(b'\r').decode('latin-1'))
                if not buf: break
        tmp = dst.with_suffix('.tmp'); tmp.write_text('\n'.join(hits) + '\n'); tmp.rename(dst)
    for ln in dst.read_text().split('\n'):
        if not ln: continue
        x = [v.strip('"') for v in ln.split('|')]
        if not x[0].startswith('SA'): continue
        m = re.search(r'(C\d{8})', (x[43] if len(x) > 43 else '') + ' ' + x[22] + ' ' + x[25])
        out.append(dict(conduit={'C00401224': 'ActBlue', 'C00694323': 'WinRed'}[r['filer_id']], file=fn, cov=f"{r['cov_from']}-{r['cov_through']}", tran=x[2], entity=x[5],
                        surname=x[7].upper(), first=x[8].upper(), city=x[14], date=x[19], amount=x[20], employer=x[23], occupation=x[24], earmarked_for=m.group(1) if m else ''))
with open(T / 'conduit_giver_lines.tsv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['conduit', 'file', 'cov', 'tran', 'entity', 'surname', 'first', 'city', 'date', 'amount', 'employer', 'occupation', 'earmarked_for'], delimiter='\t', lineterminator='\n')
    w.writeheader(); w.writerows(out)
print('files', sorted(need), 'lines', len(out))
