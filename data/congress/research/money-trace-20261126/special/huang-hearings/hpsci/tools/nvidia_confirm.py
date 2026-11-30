"""v8 (Nvidia's side): confirm on the filings themselves that no line from a person who lists Nvidia as employer reached Crawford's or Himes's committees.
Run: python3 -I tools/nvidia_confirm.py  -> tables/nvidia_confirm.tsv (one row per filing read) and tables/nvidia_confirm_lines.tsv (every matching line).
Reads every filing (all forms and versions, 48-hour notices included) of the five committees in the project's e-filing archive (fec-efile-bulk, read only),
and the conduit lines the Nvidia-side measurement kept from ActBlue's and WinRed's reports (its raw/ scan, read only).
Pattern as the measurement's: N[IV]{1,3}D[IE]{0,2}A (Nvidia and its misspellings); control: ANTHROP|ANTROPIC|ANTRHOPIC must be seen."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, re, zipfile
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
M = HERE.parents[2]
B = M / 'fec-efile-bulk'
NVR = M / 'special/huang-hearings/nvidia-side-20261130/raw'
COMS = {'C00462374': ('crawford', 'Crawford for Congress'), 'C00927939': ('crawford', 'Crawford Victory Committee'), 'C00570770': ('crawford', 'Rural America Counts PAC'),
        'C00434191': ('himes', 'Himes for Congress'), 'C00494112': ('himes', 'BEEPAC')}
NV = re.compile(r'N[IV]{1,3}D[IE]{0,2}A', re.I)
AN = re.compile(r'ANTHROP|ANTROPIC|ANTRHOPIC', re.I)
rows, lines = [], []
idx = [r for r in csv.DictReader(open(B / 'index.tsv', encoding='utf-8'), delimiter='\t') if r['filer_id'] in COMS]
zcache = {}
for r in sorted(idx, key=lambda r: int(r['file_number'])):
    with zipfile.ZipFile(B / f"{r['day']}.zip") as z:
        t = z.read(r['member']).decode('latin-1')
    nv = an = 0
    for ln in t.split('\n'):   # newline only: \x1c is the FEC field separator
        a, b = bool(NV.search(ln)), bool(AN.search(ln))
        nv += a; an += b
        if a or b:
            x = ln.split('\x1c')
            lines.append(['own', COMS[r['filer_id']][0], r['filer_id'], r['file_number'], x[0], 'nvidia' if a else 'anthropic', '|'.join(v for v in x if v)[:240]])
    rows.append([COMS[r['filer_id']][0], r['filer_id'], COMS[r['filer_id']][1], r['file_number'], r['form_type'], r['cov_from'], r['cov_through'], r['day'], nv, an])
# conduit side: the measurement's raw scan kept every ActBlue/WinRed line matching either pattern; lines naming these five committees
nconduit = 0
for f in sorted(NVR.glob('*.tsv')):
    L = f.read_text(encoding='utf-8', errors='replace').split('\n')
    h = L[0].split('\t')
    if len(h) < 3 or h[1] != 'conduit':
        continue
    nconduit += 1
    for ln in L[1:]:
        for cid, (k, _) in COMS.items():
            if cid in ln:
                lines.append(['conduit', k, cid, f.stem, ln.split('|')[0], 'nvidia' if NV.search(ln) else 'anthropic', ln[:240]])
with open(HERE / 'tables/nvidia_confirm.tsv', 'w', newline='') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n')
    w.writerow(['member', 'committee_id', 'committee', 'fec_file', 'form', 'cov_from', 'cov_through', 'archive_day', 'nvidia_lines', 'anthropic_lines'])
    w.writerows(rows)
    w.writerow(['CONDUIT', 'ActBlue/WinRed', f'{nconduit} report versions scanned by the measurement', '', '', '', '', '',
                sum(1 for l in lines if l[0] == 'conduit' and l[5] == 'nvidia'), sum(1 for l in lines if l[0] == 'conduit' and l[5] == 'anthropic')])
with open(HERE / 'tables/nvidia_confirm_lines.tsv', 'w', newline='') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(['route', 'member', 'committee_id', 'fec_file', 'line_type', 'match', 'line'])
    w.writerows(lines)
print(len(rows), 'filings;', sum(r[8] for r in rows), 'nvidia lines,', sum(r[9] for r in rows), 'anthropic lines (own);',
      'conduit:', sum(1 for l in lines if l[0] == 'conduit' and l[5] == 'nvidia'), 'nvidia,', sum(1 for l in lines if l[0] == 'conduit' and l[5] == 'anthropic'), 'anthropic')
