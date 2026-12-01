"""v10 (brief r5 section C): employer source rule, both companies, all years printed.
For every counted gift of this set (Anthropic side: tables/gifts.tsv; Nvidia side 2025-26: tables/nvside_gifts.tsv counted rows; Nvidia side
2019-24: pages/nvside-tables-gifts_nvidia_2020_2024.tsv counted rows) find the same gift in the OTHER source (a conduit's earmark line for a
committee line; the committee's own line for a conduit line) and compare the employers.
Same gift = same surname, amount to the cent, date within 3 days, the conduit line earmarked for the committee.
Partner sources: committee lines = the committees' own .fec reports on disk (M/filings/<id>/) + the FEC bulk file indiv26 (emp_source/indiv26_pair.txt,
one pass by emp_source/extract.sh) + the lake (2019-24); conduit lines = the bulk file + the Nvidia measurement's conduit hits (../nvidia-side-20261130/raw:
every ActBlue/WinRed line naming either company, all report versions Jan. 2025-Oct. 14, 2026) + M/conduit/conduit_lines_api.tsv + the lake (2019-24).
Project rule applied (M/rulings.tsv R10 and R36, Kevin 2026-11-27 "keep them but make a note"): a gift that one filing lists with the company and
the other with another employer stays counted, and the card says what each filing shows. Applied the same way to both companies.
Writes tables/employer_source.tsv (one row per counted gift) and prints the count. Control: the Pritchard line of Sept. 11, 2024 (lake) must be found
as differing; a planted copy of a committee line with its employer changed must be found as differing.
v11: conduit partner lines now from every platform report in force, read whole for the pair (emp_source/conduit_extract.sh).
Run: python3 -I tools/emp_source.py"""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, re, subprocess, sys, datetime as dt
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parents[1]
M = HERE.parents[2]
T, P = HERE / 'tables', HERE / 'pages'
NVS = HERE.parent / 'nvidia-side-20261130'
CMTES = {'C00503185': 'khanna', 'C00561530': 'moolenaar', 'C00938795': 'moolenaar', 'C00583526': 'moolenaar'}
CO = {'anthropic': re.compile(r'ANTHROP|ANTROPIC|ANTRHOPIC', re.I), 'nvidia': re.compile(r'\bN[IV]{1,3}D[IE]{0,2}A\b|MELLANOX', re.I)}
NVW = re.compile(r'\b(NVIDIA|NVDIA|NIVIDIA|NVIDA|NIVIDA|NVIDEA)\b', re.I)   # the measurement's whole-word spellings (Mellanox not counted)


def rd(p):
    return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))


def sur(name):
    return re.sub(r'[^A-Z]', '', name.split(',')[0].upper()) if ',' in name else re.sub(r'[^A-Z]', '', name.split()[-1].upper())


def key(name):
    """v11: surname + first initial (v10 matched on surname only, which paired Jesus Alvarez's $25 with David Alvarez's $25 of the same day)."""
    if ',' in name:
        last, first = name.split(',', 1)
    else:
        parts = name.split(); last, first = parts[-1], ' '.join(parts[:-1])
    return keyf(last, first)


def keyf(last, first):
    f = re.sub(r'[^A-Z]', '', first.upper())
    return re.sub(r'[^A-Z]', '', last.upper()) + '|' + f[:1]


def d8(s):   # YYYYMMDD or MMDDYYYY or YYYY-MM-DD -> date
    s = s.strip()
    if '-' in s:
        return dt.date.fromisoformat(s[:10])
    if s[:2] in ('19', '20') and int(s[4:6]) <= 12:
        return dt.date(int(s[:4]), int(s[4:6]), int(s[6:8]))
    return dt.date(int(s[4:8]), int(s[:2]), int(s[2:4]))


def has(side, emp):
    return bool((NVW if side == 'nvidia' else CO['anthropic']).search(emp or ''))


# ---- committee lines (own reports): .fec files on disk + bulk
COMM = []   # (cmte, surname, date, amount, employer, source)
for cid in CMTES:
    for f in sorted((M / 'filings' / cid).glob('*.fec')):
        for ln in f.read_text(errors='replace').split('\n'):
            if ln.startswith('SA1'):
                x = ln.split('\x1c')
                try:
                    COMM.append((cid, keyf(x[7], x[8]), d8(x[19]), round(float(x[20]), 2), x[23], f'{cid}/{f.name}', x[22] + ' ' + (x[44] if len(x) > 44 else '')))
                except (ValueError, IndexError):
                    pass
CONDUIT = []   # (cmte earmarked for, surname, date, amount, employer, source)
for ln in (HERE / 'emp_source/indiv26_pair.txt').read_text(errors='replace').split('\n'):
    x = ln.split('|')
    if len(x) < 21 or not x[13].strip():
        continue
    rec_ = (key(x[7]), d8(x[13]), round(float(x[14]), 2), x[11], f'bulk indiv26 sub_id {x[20]}')
    if x[0] in CMTES:
        COMM.append((x[0],) + rec_ + (x[19],))
    elif x[15] in CMTES:
        CONDUIT.append((x[15],) + rec_)
for f in sorted((NVS / 'raw').glob('*.tsv')):
    for ln in f.read_text(errors='replace').split('\n'):
        x = ln.split('|')
        if len(x) > 23 and x[1] in ('C00401224', 'C00694323') and x[0].startswith('SA'):
            m = re.search(r'\((C00\d{6})\)', ln)
            if m and m.group(1) in CMTES:
                CONDUIT.append((m.group(1), keyf(x[7], x[8]), d8(x[19]), round(float(x[20]), 2), x[23], f'conduit report {f.stem} {x[2]}'))
# v11: every ActBlue/WinRed report in force (emp_source/conduit_extract.sh: latest version per coverage period in the e-filing archive),
# ALL lines earmarked for the pair's committees, any employer (the v10 scan read only lines that named a company, so a partner line
# listing another employer, e.g. "NOT EMPLOYED", was never seen: Countouris $20 of Apr. 22, 2025, ActBlue 1909062).
CPAIR = HERE / 'emp_source/conduit_pair'
IN_FORCE = [ln.split('\t')[0] for ln in (CPAIR / 'IN_FORCE.tsv').read_text().split('\n') if ln.strip()]
assert IN_FORCE and all((CPAIR / f'{fn}.txt').exists() for fn in IN_FORCE), 'conduit extract incomplete: run emp_source/conduit_extract.sh'
N_CPAIR = 0
for fn in IN_FORCE:
    for ln in (CPAIR / f'{fn}.txt').read_text(encoding='latin-1').split('\n'):
        x = ln.split('\x1c')
        if len(x) > 23 and x[0].startswith('SA') and x[1] in ('C00401224', 'C00694323'):
            m = re.search(r'\((C00\d{6})\)', ln)
            if m and m.group(1) in CMTES:
                try:
                    CONDUIT.append((m.group(1), keyf(x[7], x[8]), d8(x[19]), round(float(x[20]), 2), x[23], f'conduit report {fn} {x[2]}'))
                    N_CPAIR += 1
                except (ValueError, IndexError):
                    pass
for r in rd(M / 'conduit/conduit_lines_api.tsv'):
    if r['earmarked_for_id'] in CMTES:
        CONDUIT.append((r['earmarked_for_id'], key(r['name']), d8(r['transaction_dt']), round(float(r['transaction_amt']), 2), r['employer'], f'FEC API sub_id {r["sub_id"]}'))


LAKE_CACHE = HERE / 'emp_source/lake_2019_2024.tsv'


def lake_all(surnames):
    """One query (trigram index on name) for every 2019-24 giver's surname; lines to or earmarked for Khanna's committee; cached on disk."""
    if not LAKE_CACHE.exists():
        cond = ' or '.join(f"name ilike '{s_},%'" for s_ in sorted(surnames))
        q = (f"select cmte_id, other_id, transaction_tp, name, employer, transaction_dt, transaction_amt, sub_id from lake.fec_individual_contributions "
             f"where ({cond}) and cycle in (2020,2022,2024) and (cmte_id = 'C00503185' or other_id = 'C00503185')")
        out = subprocess.run(['lake-psql', '-At', '-F', '\t', '-c', q], capture_output=True, text=True, check=True).stdout
        LAKE_CACHE.write_text('cmte_id\tother_id\ttp\tname\temployer\tdate\tamount\tsub_id\n' + out)
    return rd(LAKE_CACHE)


def lake(member, cid_set, name, date, amt):
    rows = []
    for r in LAKE:
        if key(r['name']) == key(name) and abs(float(r['amount']) - amt) < 0.005 and abs((d8(r['date']) - date).days) <= 3:
            rows.append((r['cmte_id'], r['other_id'], r['tp'], r['employer'], r['sub_id']))
    return rows


def near(rows, cid, s, d, a):
    return [r for r in rows if r[0] == cid and r[1] == s and abs(r[3] - a) < 0.005 and abs((r[2] - d).days) <= 3]


out = []
# Anthropic side
for g in rd(T / 'gifts.tsv'):
    cid, s, d, a = g['committee_id'], key(g['name_as_filed']), d8(g['date']), round(float(g['usd']), 2)
    if g['extra_kind'] == 'conduit':
        own, part_kind = g['employer_as_filed'], 'committee'
        partners = near(COMM, cid, s, d, a)
    else:
        own, part_kind = g['employer_as_filed'], 'conduit'
        partners = near(CONDUIT, cid, s, d, a)
    out.append(('anthropic', g['member_key'], g['name_as_filed'], g['date'], a, 'conduit' if g['extra_kind'] == 'conduit' else 'committee', own, part_kind, partners))
# Nvidia side 2025-26
for g in rd(T / 'nvside_gifts.tsv'):
    if not g['kind'].startswith('counted'):
        continue
    cid, s, d, a = g['committee_id'], key(g['giver']), d8(g['date']), round(float(g['amount']), 2)
    if g['kind'] == 'counted (conduit)':
        out.append(('nvidia', g['member'], g['giver'], g['date'], a, 'conduit', g['employer'], 'committee', near(COMM, cid, s, d, a)))
    elif g['kind'] == 'counted (notice)':
        out.append(('nvidia', g['member'], g['giver'], g['date'], a, 'notice', g['employer'], 'none (a 48-hour notice; no report yet)', []))
    else:
        out.append(('nvidia', g['member'], g['giver'], g['date'], a, 'committee', g['employer'], 'conduit', near(CONDUIT, cid, s, d, a)))
# Nvidia side 2019-24 (lake, both sources)
E24 = [g for g in rd(P / 'nvside-tables-gifts_nvidia_2020_2024.tsv') if g['member'] == 'khanna' and g['kind'].startswith('counted')]
LAKE = lake_all({sur(g['giver']) for g in E24})
seen = set()
for g in E24:
    if g['member'] != 'khanna' or not g['kind'].startswith('counted') or g['sub_id'] in seen:
        continue
    seen.add(g['sub_id'])
    cid, d, a = 'C00503185', d8(g['date']), round(float(g['amount']), 2)
    lk = [r for r in lake('khanna', [cid], g['giver'], d, a) if r[4] != g['sub_id']]
    via = 'conduit' if g['committee_id'] != cid else 'committee'
    part = [(cid, key(g['giver']), d, a, r[3], f'lake sub_id {r[4]}') for r in lk if (r[0] == cid) != (via == 'committee')]
    out.append(('nvidia', 'khanna', g['giver'], g['date'], a, via + ' (2019-24)', g['employer'], 'committee' if via == 'conduit' else 'conduit', part))

def differs_of(side, own, partners):
    pe = sorted({p[4] for p in partners})
    return 'no partner line' if not partners else ('yes' if any(not has(side, e) for e in pe) or not has(side, own) else 'no')


rows = []
for side, mem, giver, date, a, via, own, pk, partners in out:
    pe = sorted({p[4] for p in partners})
    differs = differs_of(side, own, partners)
    rows.append({'side': side, 'member_key': mem, 'giver_as_filed': giver, 'date': date, 'usd': f'{a:.2f}', 'counted_from': via, 'employer_counted_line': own,
                 'other_source': pk, 'other_source_employers': ' | '.join(pe), 'other_source_lines': ' | '.join(p[5] for p in partners)[:400], 'employers_differ': differs,
                 'rule': 'R10/R36: counted if either filing lists the company; the card says what each shows' if differs == 'yes' else ''})
with open(T / 'employer_source.tsv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(rows[0]), delimiter='\t'); w.writeheader(); w.writerows(rows)

# controls: (1) Pritchard (2024) found differing; (2) a planted committee line with its employer changed is found differing
pr = [r for r in rows if 'PRITCHARD' in r['giver_as_filed'].upper()]
ok1 = len(pr) == 1 and pr[0]['employers_differ'] == 'yes' and 'UC IRVINE' in pr[0]['other_source_employers']
c0 = next(r for r in out if r[8] and differs_of(r[0], r[6], r[8]) == 'no')
pl = [c0[8][0][:4] + ('UNIVERSITY OF NOWHERE',) + c0[8][0][5:]]
ok2 = differs_of(c0[0], c0[6], pl) == 'yes'
diff = [r for r in rows if r['employers_differ'] == 'yes']
nop = [r for r in rows if r['employers_differ'] == 'no partner line']
print('counted gifts read:', len(rows), {s: sum(1 for r in rows if r['side'] == s) for s in ('anthropic', 'nvidia')})
print('employers differ:', len(diff), [(r['side'], r['giver_as_filed'], r['date'], r['usd'], r['employer_counted_line'], r['other_source_employers']) for r in diff])
print('same gift found in the other source:', sum(1 for r in rows if r['employers_differ'] == 'no'), '; no partner line:', len(nop),
      {k: sum(1 for r in nop if r['counted_from'] == k) for k in sorted({r['counted_from'] for r in nop})})
# control 3 (v11): Countouris's $20 of Apr. 22, 2025 (Khanna's report Nvidia; ActBlue 1909062 NOT EMPLOYED) must be found as differing,
# and the v10 reading (company-named conduit lines only) must miss it.
co = [r for r in rows if 'COUNTOURIS' in r['giver_as_filed'].upper() and r['date'] == '2025-04-22']
ok3 = len(co) == 1 and co[0]['employers_differ'] == 'yes' and 'NOT EMPLOYED' in co[0]['other_source_employers'] and '1909062' in co[0]['other_source_lines']
v10_conduit = [c for c in CONDUIT if not c[5].startswith('conduit report') or has('nvidia', c[4]) or has('anthropic', c[4])]
ok3c = not near(v10_conduit, 'C00503185', 'COUNTOURIS|C', dt.date(2025, 4, 22), 20.0) or all(has('nvidia', p[4]) for p in near(v10_conduit, 'C00503185', 'COUNTOURIS|C', dt.date(2025, 4, 22), 20.0))
print('conduit reports in force read whole (pair lines):', len(IN_FORCE), 'reports,', N_CPAIR, 'SA lines')
print('controls: Pritchard found differing', ok1, '; planted employer change detected', ok2, '; Countouris found differing', ok3, '; v10 reading misses it', ok3c)
assert ok1 and ok2 and ok3 and ok3c
