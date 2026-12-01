"""Raw e-filings (M/fec-efile-bulk, SSD) of the smaller conduits the committees name on earmarked lines (Democracy Engine PAC C00468314, AIPAC PAC
C00797670, Zinc Collective PAC C00679191, ARI PAC C00893883, AIPN PAC C00904532): every Schedule A / B line whose surname and first name match a counted
giver, in every F3X version filed 2025-01 to 2026-11 (all versions, not only the latest: a line that an amendment dropped is still shown).
Run: python3 -I tools/raw_conduits.py      writes work/raw_conduit_lines.tsv (bulk-format columns + version), resumable per file (work/raw_<file>.txt)."""
import csv, zipfile, re
from pathlib import Path
O = Path(__file__).resolve().parents[1]; M = O.parents[1]; B = M / 'fec-efile-bulk'; W = O / 'work'
FILERS = {'C00468314', 'C00797670', 'C00679191', 'C00893883', 'C00904532'}
pats = [l[1:].strip() for l in open(W / 'name_patterns.txt') if l.strip()]
keys = set()
for p in pats:
    s, f = p.split(', ', 1); keys.add((re.sub(r'[^A-Z]', '', s), re.sub(r'[^A-Z]', '', f)))
surs = {k[0] for k in keys}
idx = [r for r in csv.DictReader(open(B / 'index.tsv'), delimiter='\t') if r['filer_id'] in FILERS and r['base_form'] == 'F3X' and r['cov_through'] >= '20250101']
out = []
for r in idx:
    dst = W / f"raw_{r['file_number']}.txt"
    if not dst.exists():
        hits = []
        with zipfile.ZipFile(B / f"{r['day']}.zip") as z, z.open(r['member']) as fh:
            for ln in fh:
                x = ln.decode('latin-1').rstrip('\r\n').split('\x1c')
                if len(x) < 26 or not x[0].startswith(('SA', 'SB')): continue
                s = re.sub(r'[^A-Z]', '', x[7].upper()); f = re.sub(r'[^A-Z]', '', (x[8].upper().split() or [''])[0])
                if s in surs and any(s == k[0] and (f.startswith(k[1]) or k[1].startswith(f)) and f for k in keys): hits.append('|'.join(x))
        tmp = dst.with_suffix('.tmp'); tmp.write_text('\n'.join(hits) + ('\n' if hits else '')); tmp.rename(dst)
    for ln in dst.read_text().splitlines():
        x = ln.split('|')
        memo = ' '.join(x[22:26]) + ' ' + (x[43] if len(x) > 43 else '')
        m = re.search(r'(C\d{8})', memo)
        d = x[19]; d = f'{d[4:6]}{d[6:8]}{d[0:4]}' if re.fullmatch(r'\d{8}', d) else d
        out.append(dict(cmte=r['filer_id'], amndt=r['form_type'], rpt='', pgi='', image='', tp='24T' if x[0].startswith('SA') else 'SB', entity=x[5],
                        name=f'{x[7]}, {x[8]}', city=x[14] if len(x) > 14 else '', state=x[15] if len(x) > 15 else '', zip=x[16] if len(x) > 16 else '',
                        employer=x[23], occupation=x[24], dt=d, amt=x[20], other_id=m.group(1) if m else '', tran=x[2], file=r['file_number'], memo_cd=x[21] if len(x) > 21 else '',
                        memo=memo.strip(), sub_id=f"raw{r['file_number']}:{x[2]}"))
with open(W / 'raw_conduit_lines.tsv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['cmte', 'amndt', 'rpt', 'pgi', 'image', 'tp', 'entity', 'name', 'city', 'state', 'zip', 'employer', 'occupation', 'dt', 'amt',
                                      'other_id', 'tran', 'file', 'memo_cd', 'memo', 'sub_id'], delimiter='\t', lineterminator='\n')
    w.writeheader(); w.writerows(out)
print('files', len(idx), 'lines', len(out))
