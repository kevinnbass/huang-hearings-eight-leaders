"""v10 (brief C): employer source rule, both companies. For every counted gift of this set (tables/gifts.tsv, Anthropic side; the Nvidia side has none,
tables/nvidia_side.tsv) and every line in the five committees' bulk extract that names either company in employer or occupation, compare the employer the
receiving committee files (its own line: tables/gifts_employer_as_filed.tsv, read from the e-filed reports) with the employer the conduit (ActBlue C00401224,
WinRed C00694323) files on its earmark of the same gift (tables/indiv26_five_committees.tsv: name, date, amount, earmarked for the committee).
Project rule applied the same way to both companies: rulings R10/R36/R58 (members.sqlite rulings; research/money-trace-20261126/rulings.tsv): a gift the
conduit files with the company and the committee files under another employer stays counted, matched by name, day and amount, and the card says what both show;
a gift the committee files with the company counts on the committee's line (first-filed rule R11). Writes tables/employer_sources.tsv and
tables/employer_sources_summary.tsv. Run: python3 -I tools/employer_sources.py [--plant] (--plant: control, alters one conduit employer in memory only)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
T = HERE / 'tables'
def rd(n): return list(csv.DictReader(open(T / n, newline='', encoding='utf-8'), delimiter='\t'))
CONDUITS = {'C00401224': 'ActBlue', 'C00694323': 'WinRed'}
X = {}
for r in rd('indiv26_five_committees.tsv'):
    X[r['SUB_ID']] = r            # the zip holds the same line in two members; one row per SUB_ID
X = list(X.values())
if '--plant' in sys.argv:
    for r in X:
        if r['CMTE_ID'] in CONDUITS and r['NAME'].startswith('BILLS, STEVEN'):
            r['EMPLOYER'] = 'GOOGLE'; break
def co(s):
    u = re.sub(r'[^A-Z]', '', s.upper())
    return 'anthropic' if ('ANTHROPIC' in u or 'ANTRHOPIC' in u) else 'nvidia' if 'NVIDIA' in u else 'other' if u else 'none'
def d8(s): return f'{s[4:8]}-{s[0:2]}-{s[2:4]}'
G = rd('gifts.tsv')
EMP = {(r['fec_file'], r['fec_tran']): r['employer_as_filed'] for r in rd('gifts_employer_as_filed.tsv')}
out = []
for g in G:
    last = g['giver_as_filed'].split(',')[0].replace('GOLDMANWETZLER', 'GOLDMAN-WETZLER')
    cl = [r for r in X if r['CMTE_ID'] in CONDUITS and r['OTHER_ID'] == g['committee_id'] and r['NAME'].upper().startswith(last)
          and d8(r['TRANSACTION_DT']) == g['date'] and abs(float(r['TRANSACTION_AMT']) - float(g['usd'])) < 0.005]
    ce = EMP[(g['fec_file'], g['fec_tran'])]
    for c in (cl or [None]):
        e2 = c['EMPLOYER'] if c else ''
        out.append(['anthropic', g['member'], g['giver_as_filed'], g['date'], g['usd'], g['committee_id'], ce, co(ce),
                    CONDUITS[c['CMTE_ID']] if c else 'no conduit line', e2, co(e2) if c else '',
                    ('differ' if c and co(e2) != co(ce) else 'same' if c else 'one source'), f"committee {g['fec_file']} {g['fec_tran']}" + (f"; conduit sub_id {c['SUB_ID']} file {c['FILE_NUM']}" if c else '')])
# lines in the extract that name either company on either source but are not counted gifts above (e.g. a conduit earmark for a gift the committee files elsewhere)
counted = {(g['giver_as_filed'].split(',')[0], g['date'], float(g['usd'])) for g in G}
for r in X:
    c = co(r['EMPLOYER'] + ' ' + r['OCCUPATION'])
    if c in ('anthropic', 'nvidia') and (r['NAME'].split(',')[0].replace('-', ''), d8(r['TRANSACTION_DT']), abs(float(r['TRANSACTION_AMT']))) not in {(a.replace('-', ''), b, cc) for a, b, cc in counted}:
        out.append([c, '', r['NAME'], d8(r['TRANSACTION_DT']), r['TRANSACTION_AMT'], r['OTHER_ID'] or r['CMTE_ID'], '' if r['CMTE_ID'] in CONDUITS else r['EMPLOYER'], '',
                    CONDUITS.get(r['CMTE_ID'], 'committee line'), r['EMPLOYER'] if r['CMTE_ID'] in CONDUITS else '', '', 'not a counted gift: ' + (r['MEMO_TEXT'][:50] or r['TRANSACTION_TP']), f"sub_id {r['SUB_ID']} file {r['FILE_NUM']}"])
H = ['company', 'member', 'giver', 'date', 'usd', 'committee_id', 'committee_employer', 'committee_company', 'conduit', 'conduit_employer', 'conduit_company', 'comparison', 'pointers']
if '--plant' not in sys.argv:
    with open(T / 'employer_sources.tsv', 'w', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(H); w.writerows(out)
sm = []
for comp in ('anthropic', 'nvidia'):
    rows = [o for o in out if o[0] == comp and o[1]]
    sm.append([comp, len(rows), sum(1 for o in rows if o[11] != 'one source'), sum(1 for o in rows if o[11] == 'differ'), sum(1 for o in out if o[0] == comp and not o[1]),
               'R10/R36/R58 (conduit vs committee: counted with a note); R11 (first-filed committee line)', 'tables/indiv26_five_committees.tsv (indiv26.zip, 2026-11-22); tables/gifts_employer_as_filed.tsv'])
if '--plant' not in sys.argv:
    with open(T / 'employer_sources_summary.tsv', 'w', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(['company', 'counted_gift_lines', 'with_a_conduit_line', 'sources_differ', 'other_lines_naming_company', 'rule', 'source']); w.writerows(sm)
for s in sm: print('\t'.join(map(str, s[:5])))
