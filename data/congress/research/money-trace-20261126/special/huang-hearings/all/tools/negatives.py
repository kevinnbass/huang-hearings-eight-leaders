"""Two scoped negatives the v4 number reader could not check (N8, N9), each with a control that the search could hit.
Run: python3 -I tools/negatives.py     reads the four pair folders' pages/ (read only); writes tables/negatives.tsv
N8: no saved page says that the Intelligence or China committees' ranking members (Himes, Khanna) take part on Dec. 1; control: Meeks's page says the
    Foreign Affairs ranking member does (it must be found).
N9: no saved page records a contact between Crawford and Anthropic; every page naming both is listed with what it is; control: Himes's MeriTalk page
    (a counted contact) must be found by the same search."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, html, re
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]; HH = HERE.parent
def text(p):
    t = p.read_text(errors='replace'); t = re.sub(r'(?s)<(script|style)[^>]*>.*?</\1>', ' ', t); t = html.unescape(re.sub(r'<[^>]+>', ' ', t)); return re.sub(r'\s+', ' ', t)
files = sorted(p for s in ('hfac', 'hpsci', 'china', 'banking') for p in (HH / s / 'pages').rglob('*')
               if p.is_file() and p.suffix.lower() not in ('.png', '.jpg', '.jpeg', '.json', '.pdf') and p.stat().st_size < 5e6)
rows = []
part = []
for p in files:
    t = text(p)
    for m in re.finditer(r'(?i)(Himes|Khanna|Meeks|ranking member)', t):
        seg = t[max(0, m.start() - 250):m.start() + 250]
        if re.search(r'(?i)(December 1|Dec\. 1|transcribed interview)', seg) and re.search(r'(?i)(participat|take part|attend|join|with the)', seg):
            part.append((str(p.relative_to(HH)), m.group(1))); break
both = []
for p in files:
    t = text(p)
    for m in re.finditer(r'Crawford|CRAWFORD', t):
        seg = t[max(0, m.start() - 400):m.start() + 400]
        if re.search(r'(?i)anthropic', seg): both.append(str(p.relative_to(HH))); break
himes = [str(p.relative_to(HH)) for p in files if 'meritalk' in p.name and re.search(r'Himes', text(p)) and re.search(r'(?i)anthropic', text(p))]
rows.append(['N8', 'pages read', len(files), ''])
rows.append(['N8', 'pages where a ranking member is said to take part in the Dec. 1 interview', len({x[0] for x in part}), '; '.join(sorted({x[0] for x in part}))])
rows.append(['N8', 'control: Meeks page found', int(any('hfacdem-meeks-public-hearing' in x[0] for x in part)), ''])
rows.append(['N8', 'Himes or Khanna said to take part', sum(1 for x in part if 'hfacdem-meeks' not in x[0]), ''])
rows.append(['N9', 'pages naming Crawford within 400 characters of Anthropic', len(both), '; '.join(both)])
rows.append(['N9', 'control: Himes MeriTalk page (counted contact) found by the same kind of search', len(himes), '; '.join(himes)])
with open(HERE / 'tables' / 'negatives.tsv', 'w', newline='') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(['finding', 'measure', 'n', 'pages']); w.writerows(rows)
for r in rows: print(*r[:3], r[3][:200])
