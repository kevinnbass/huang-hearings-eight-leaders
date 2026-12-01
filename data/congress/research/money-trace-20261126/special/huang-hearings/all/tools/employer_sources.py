"""v10 (brief r5 part C): employer source rule, both companies, all years printed.
For every counted gift (Anthropic side: tables/gifts.tsv; Nvidia side: N/tables/gifts_nvidia.tsv and gifts_nvidia_2020_2024.tsv, counted rows) find the
other source for the same gift (the receiving committee's own line, or the platform's earmark line: ActBlue C00401224, WinRed C00694323) and compare the
employer each files. A difference = one source names the company and the other names another employer (or none).
Sources read: the committees' filings on file (M/filings/<cid>/*.fec, every version), the platforms' lines that name the eight's committees and match the
company pattern (N/raw, conduit reports, latest version of each), and for 2020-2024 the FEC bulk tables in the lake (lake-psql, read-only; cached in
tables/employer_sources_lake.tsv so a rerun reads no database).
The project's rule (rulings R36 and R10, M/rulings.tsv): a gift a platform files with the company as employer and the committee files under another employer
stays counted, the card saying what both filings show; the same rule is applied here to both companies.
Run: python3 -I tools/employer_sources.py [--plant OUTFILE]   (--plant: control, flips one platform line's employer; the run must then report one difference)
Writes tables/employer_sources.tsv and tables/employer_sources_summary.tsv (or, with --plant, build/checks/employer_sources_plant.tsv)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, re, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]; HH = HERE.parent; M = HERE.parents[2] if False else HERE.parents[2]
M = Path((_RC + '/research/money-trace-20261126')); N = HH / 'nvidia-side-20261130'; T = HERE / 'tables'
PLANT = '--plant' in sys.argv
csv.field_size_limit(10 ** 9)
def rd(p): return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))
CMTES = {'mast': 'C00632257 C00583161 C00583153', 'meeks': 'C00430991 C00833319 C00377143', 'crawford': 'C00462374 C00927939 C00570770',
         'himes': 'C00434191 C00494112', 'moolenaar': 'C00561530 C00938795 C00583526', 'khanna': 'C00503185',
         'scott': 'C00540302 C00776526 C00827519 C00495887', 'warren': 'C00500843 C00916700 C00912543'}
CID2M = {c: k for k, v in CMTES.items() for c in v.split()}
CO = {'anthropic': re.compile(r'\b(ANTHROPIC|ANTROPIC|ANTRHOPIC)', re.I), 'nvidia': re.compile(r'\bN[IV]{1,3}D[IE]{0,2}A\b', re.I)}
def sur(name):
    n = name.upper().replace('"', '').strip()
    return re.split(r'[ ,]', n.split(',')[0].strip())[-1] if ',' in n else n.split()[-1]
def first(name):
    n = name.upper().replace('"', '').strip()
    return (n.split(',', 1)[1].strip().split() or [''])[0] if ',' in n else n.split()[0]
def amt(x): return round(float(x), 2)
def K(last): return re.sub(r'[^A-Z]', '', last.upper())
# ---- committees' own lines, every filing on file (any employer)
OWN = {}
for cid in CID2M:
    for f in sorted((M / 'filings' / cid).glob('*.fec')):
        for i, l in enumerate(f.read_bytes().decode('latin-1').split('\n'), 1):
            if not l.startswith(('SA11A', 'SA11B', 'SA11C', 'SA17', 'SA12')): continue
            q = [x.strip().strip('"') for x in l.split('\x1c')]
            if len(q) < 25 or q[5] != 'IND': continue
            try: a = amt(q[20])
            except ValueError: continue
            OWN.setdefault((cid, K(q[7]), q[19], a), []).append(dict(file=f.stem, line=i, last=q[7], first=q[8], employer=q[23], occupation=q[24],
                                                                        memo=q[-2] if len(q) > 2 else '', earmarked='earmark' in l.lower()))
# ---- platforms' earmark lines that match a company pattern and name one of the eight's committees (N/raw, conduit reports)
PLAT = {}
for f in sorted((N / 'raw').glob('*.tsv')):
    lines = f.read_text(errors='replace').split('\n')
    if not lines or not lines[0].startswith('#\tconduit'): continue
    hdr = lines[0].split('\t'); conduit, fileno = hdr[2], hdr[3]
    for l in lines[1:]:
        if not l.startswith('SA11'): continue
        q = [x.strip().strip('"') for x in l.split('|')]
        m = re.search(r'\((C\d{8})\)', l)
        if not m or m.group(1) not in CID2M: continue
        PLAT.setdefault((m.group(1), K(q[7]), q[19], amt(q[20])), []).append(dict(conduit=conduit, file=fileno, tran=q[2], employer=q[23], occupation=q[24]))
# the platform lines of earmarked gifts whose line does not match the company pattern: read from the platform's report itself (extracted byte for byte by
# file number from M/fec-efile-bulk/<day>.zip, member <file>.fec; pages/fetch-v10/platform_lines_targeted.tsv: file, zip, raw line)
for l in (HERE / 'pages' / 'fetch-v10' / 'platform_lines_targeted.tsv').read_bytes().decode('latin-1').split('\n'):
    if not l.strip(): continue
    fileno, zipname, rawl = l.split('\t', 2)
    q = [x.strip().strip('"') for x in rawl.split('\x1c')]
    m = re.search(r'\((C\d{8})\)', rawl); assert q[0] == 'SA11AI' and m and m.group(1) in CID2M, q[:8]
    PLAT.setdefault((m.group(1), K(q[7]), q[19], amt(q[20])), []).append(dict(conduit=q[1], file=fileno, tran=q[2], employer=q[23], occupation=q[24]))
if PLANT:   # control: one platform line of a counted Anthropic gift made to name another employer
    k0 = next(k for k, v in sorted(PLAT.items()) if CO['anthropic'].search(v[0]['employer']))
    PLAT[k0] = [dict(PLAT[k0][0], employer='PLANTED OTHER EMPLOYER')]
def plat_lookup(cid, last, d, a, whole=None):
    # a platform passes one earmark that the committee may split into lines (Meeks: $7,000 filed as two $3,500 lines, primary and general)
    hit = PLAT.get((cid, K(last), d, a), [])
    if not hit and whole is not None: hit = PLAT.get((cid, K(last), d, whole), [])
    return hit
def own_lookup(cid, last, d, a): return OWN.get((cid, K(last), d, a), [])
def says(co, emp, occ): return bool(CO[co].search(emp or '')) or bool(CO[co].search(occ or ''))
out = []
# ---- Anthropic side: tables/gifts.tsv (67 lines)
GA = rd(T / 'gifts.tsv')
for g in GA:
    d = g['date'].replace('-', ''); a = amt(g['usd']); last = g['person_as_filed'].split(',')[0].strip()
    cid = g['filing_committee_id']
    if not g['filing_file']:   # no pointer in the table: the committee's own line found by name, date and amount, else the platform's line
        hits = [(c, o) for c in CMTES[g['member']].split() for o in own_lookup(c, last, d, a)]
        if len(hits) == 1:
            cid, o = hits[0]; g = dict(g, filing_committee_id=cid, filing_file=o['file'], filing_line_no=str(o['line']))
        else:
            pls = [(c, p) for c in CMTES[g['member']].split() for p in plat_lookup(c, last, d, a)]
            assert len(pls) == 1 and not hits, (g, hits, pls)
            cid = pls[0][1]['conduit']; g = dict(g, filing_committee_id=cid, filing_file=pls[0][1]['file'], filing_tran=pls[0][1]['tran'])
    if cid in ('C00401224', 'C00694323'):   # dated by the platform's report (no committee line)
        pl = [dict(conduit=cid, file=g['filing_file'], tran=g['filing_tran'], employer='(platform line)', occupation='')]
        ow = [o for c in CMTES[g['member']].split() for o in own_lookup(c, last, d, a)]
        pe = 'Anthropic (platform, counted from it)'
        oe = '; '.join(f"{o['employer']} (file {o['file']} line {o['line']})" for o in ow) or 'no committee line'
        res = 'differ' if ow and not any(says('anthropic', o['employer'], o['occupation']) for o in ow) else ('agree' if ow else 'one source only (platform)')
        out.append(['anthropic', g['member'], g['person_as_filed'], g['date'], f'{a:.2f}', 'platform', pe, oe, res, f"{cid} file {g['filing_file']} tran {g['filing_tran']}"])
        continue
    raw = (M / 'filings' / cid / f"{g['filing_file']}.fec").read_bytes().decode('latin-1').split('\n')[int(g['filing_line_no']) - 1]
    q = [x.strip().strip('"') for x in raw.split('\x1c')]
    emp, occ = q[23], q[24]; earm = 'earmark' in raw.lower()
    whole = round(sum(float(x['usd']) for x in GA if x['member'] == g['member'] and x['person_key'] == g['person_key'] and x['date'] == g['date'] and x['filing_committee_id'] == cid), 2)
    pl = plat_lookup(cid, last, d, a, whole)
    if not pl and earm:
        res = 'earmarked; platform line not among the company-pattern lines: CHECK'
    elif pl:
        res = 'agree' if all(says('anthropic', p['employer'], p['occupation']) for p in pl) else 'differ'
    else:
        res = 'one source only (committee; not earmarked)'
    out.append(['anthropic', g['member'], g['person_as_filed'], g['date'], f'{a:.2f}', 'committee', f'{emp} / {occ}',
                '; '.join(f"{p['employer']} ({p['conduit']} file {p['file']})" for p in pl) or ('earmarked, no pattern line' if earm else '-'), res,
                f"{cid} file {g['filing_file']} line {g['filing_line_no']}"])
# ---- Nvidia side, Jan. 2025 on: N/tables/gifts_nvidia.tsv counted rows
# v11 (B2): N's spelling-and-refund measurement v2 adds two Warren lines of 2026 (first filed 'Nvidia', amended to 'Nuidiacarp') and five of 2020-2021 ('NUIDIA CORP')
NL2 = rd(N / 'spelling-v2' / 'new_lines.tsv')
V2_2526 = [dict(member=r['member'], committee_id=r['committee_id'], giver=r['giver'], employer='Nvidia (first filed, report 2024347; latest: Nuidiacarp)', occupation=r['occupation'],
                date=r['date'], amount=r['amount'], filing=r['filing'], line_no=r['line_no'], tran=r['tran'], kind='counted', source='committee report') for r in NL2 if r['period'] == '2025-26']
V2_EARLY = [dict(member=r['member'], committee_id=r['committee_id'], giver=r['giver'], employer=r['employer_as_filed'], occupation=r['occupation'], date=r['date'], amount=r['amount'],
                 file_num=r['filing'], tran_id=r['tran'], kind='counted') for r in NL2 if r['period'].startswith('2020-24')]
assert len(V2_2526) == 2 and len(V2_EARLY) == 5
for g in rd(N / 'tables' / 'gifts_nvidia.tsv') + V2_2526:
    if not g['kind'].startswith('counted'): continue
    d = g['date'].replace('-', ''); a = amt(g['amount']); last = sur(g['giver']) if ',' in g['giver'] else g['giver'].split()[-1]
    last = g['giver'].split(',')[0].strip()
    cid = g['committee_id']
    if g['kind'] == 'counted (conduit)':
        ow = [o for c in CMTES[g['member']].split() for o in own_lookup(c, last, d, a)]
        res = 'differ' if ow and not any(says('nvidia', o['employer'], o['occupation']) for o in ow) else ('agree' if ow else 'one source only (platform)')
        out.append(['nvidia', g['member'], g['giver'], g['date'], f'{a:.2f}', 'platform', f"{g['employer']} / {g['occupation']}",
                    '; '.join(f"{o['employer']} (file {o['file']} line {o['line']})" for o in ow) or 'no committee line', res, f"{g['source']} file {g['filing']} tran {g['tran']}"])
        continue
    if g['kind'] == 'counted (notice)':
        out.append(['nvidia', g['member'], g['giver'], g['date'], f'{a:.2f}', '48-hour notice', f"{g['employer']} / {g['occupation']}", '-',
                    'one source only (48-hour notice; no report yet)', f"file {g['filing']} tran {g['tran']}"]); continue
    raw = (M / 'filings' / cid / f"{g['filing']}.fec").read_bytes().decode('latin-1').split('\n')[int(g['line_no']) - 1]
    earm = 'earmark' in raw.lower(); pl = plat_lookup(cid, last, d, a)
    if not pl and earm: res = 'earmarked; platform line not among the company-pattern lines: CHECK'
    elif pl: res = 'agree' if all(says('nvidia', p['employer'], p['occupation']) for p in pl) else 'differ'
    else: res = 'one source only (committee; not earmarked)'
    out.append(['nvidia', g['member'], g['giver'], g['date'], f'{a:.2f}', 'committee', f"{g['employer']} / {g['occupation']}",
                '; '.join(f"{p['employer']} ({p['conduit']} file {p['file']})" for p in pl) or ('earmarked, no pattern line' if earm else '-'), res,
                f"{cid} file {g['filing']} line {g['line_no']}"])
# ---- Nvidia side, 2020-2024 (printed apart): FEC bulk tables in the lake; counterpart by name, date and amount on the other source
early = [g for g in rd(N / 'tables' / 'gifts_nvidia_2020_2024.tsv') if g['kind'].startswith('counted')] + V2_EARLY
cache = T / 'employer_sources_lake.tsv'
if not cache.exists():
    names = sorted({g['giver'].upper() for g in early})
    sql = ("copy (select lower(name), cmte_id, transaction_dt, transaction_amt, employer, occupation, other_id, memo_text, file_num, tran_id, cycle "
           "from lake.fec_individual_contributions where lower(name) in (" + ','.join("'" + n.lower().replace("'", "''") + "'" for n in names) + ")) to stdout with (format csv, header, delimiter E'\\t')")
    r = subprocess.run(['lake-psql', '-X', '-c', sql], capture_output=True, text=True, check=True); cache.write_text(r.stdout)
LK = rd(cache)
for g in early:
    d = g['date']; mmddyyyy = d[5:7] + d[8:10] + d[:4]; a = amt(g['amount'])
    recips = set(CMTES[g['member']].split())
    other = [r for r in LK if r['lower'] == g['giver'].lower() and r['transaction_dt'] == mmddyyyy and amt(r['transaction_amt']) == a and r['sub_id' if False else 'tran_id'] != g['tran_id']
             and ((r['cmte_id'] in recips) != (g['committee_id'] in recips) or (r['cmte_id'] in ('C00401224', 'C00694323') and g['committee_id'] in recips))]
    other = [r for r in other if (r['cmte_id'] in recips) or any(c in (r['memo_text'] or '') for c in recips) or r['other_id'] in recips]
    if other: res = 'agree' if all(says('nvidia', r['employer'], r['occupation']) for r in other) else 'differ'
    else: res = 'one source only'
    out.append(['nvidia (2020-2024)', g['member'], g['giver'], g['date'], f'{a:.2f}', 'platform' if g['committee_id'] in ('C00401224', 'C00694323') else 'committee',
                f"{g['employer']} / {g['occupation']}", '; '.join(f"{r['employer']} ({r['cmte_id']} file {r['file_num']})" for r in other) or '-', res, f"{g['committee_id']} file {g['file_num']} tran {g['tran_id']}"])
# ---- the other direction: platform lines naming a company to the eight's committees that no counted gift holds
counted_keys = {(o[1], o[3], o[4]) for o in out}
for (cid, last, d, a), ps in sorted(PLAT.items()):
    for p in ps:
        for co in ('anthropic', 'nvidia'):
            if not says(co, p['employer'], p['occupation']): continue
            ds = f'{d[:4]}-{d[4:6]}-{d[6:]}'
            if any(o[1] == CID2M[cid] and o[3] == ds and o[0].startswith(co) and K(o[2].split(',')[0]) == last
                   and (o[4] == f'{a:.2f}' or abs(sum(float(x[4]) for x in out if x[1] == o[1] and x[3] == ds and x[2] == o[2] and x[0] == o[0]) - a) < .01) for o in out): continue
            ow = own_lookup(cid, last, d, a)
            if ds < '2025-01-01': continue   # before the window of the cards' main figures (2020-2024 handled above from the bulk tables)
            out.append([co, CID2M[cid], last, ds, f'{a:.2f}', 'platform, not counted', f"{p['employer']} / {p['occupation']}",
                        '; '.join(f"{o['employer']} (file {o['file']} line {o['line']})" for o in ow) or 'no committee line',
                        'differ (platform names the company; not counted)' if ow and not any(says(co, o['employer'], o['occupation']) for o in ow) else 'not counted: CHECK',
                        f"{p['conduit']} file {p['file']} tran {p['tran']}"])
hdr = ['side', 'member', 'giver_as_filed', 'date', 'usd', 'counted_from', 'employer_on_counted_source', 'employer_on_other_source', 'result', 'pointer']
dst = Path(sys.argv[sys.argv.index('--plant') + 1]) if PLANT else (T / 'employer_sources.tsv')   # --plant <out file> (checks.py passes its own output folder)
dst.parent.mkdir(parents=True, exist_ok=True)
with open(dst, 'w', newline='') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(hdr); w.writerows(out)
from collections import Counter
c = Counter((o[0], o[8]) for o in out)
for k, v in sorted(c.items()): print(v, *k, sep='\t')
if not PLANT:
    with open(T / 'employer_sources_summary.tsv', 'w', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(['side', 'result', 'gifts'])
        for k, v in sorted(c.items()): w.writerow([*k, v])
