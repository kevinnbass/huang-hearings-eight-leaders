"""Banking pair (Tim Scott, chair; Elizabeth Warren, ranking member): build tables/ from saved primary files and the project's checked tables.
Run: python3 -I tools/build_tables.py      (writes only under this folder's tables/)
Reads (read-only): pages/ (saved here, SOURCES.tsv), the project's FEC filings on disk, rankings.tsv, where_it_went_by_member.tsv,
bills/anthropic_report_bills.tsv, posts_all.tsv, the hearing-posts file. Never prints an address; keeps none in a table."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, re, html, hashlib, sys, json
import xml.etree.ElementTree as ET
from pathlib import Path
from decimal import Decimal

HERE = Path(__file__).resolve().parent.parent
T = HERE / 'tables'
P = HERE / 'pages'
ROOT = Path(_RC)
M = ROOT / 'research/money-trace-20261126'
FIL = M / 'filings'
POSTS = ROOT / 'research/posts-study-20261126/posts_all.tsv'
HEAR = M / 'special/huang-hearings/common/hearing_posts.tsv'
csv.field_size_limit(10 ** 9)
T.mkdir(exist_ok=True)

SCOTT, WARREN = 'S001184', 'W000817'
SCOTT_JFC = 'C00776526'
WARREN_CMTES = {'C00500843': 'WARREN FOR SENATE, INC.', 'C00916700': 'FIGHT AND WIN FUND', 'C00912543': 'FIGHT PAC'}
WINDOW = ('2026-10-27', '2026-11-26')
ANTH_RX = re.compile(r'\bANTHROPIC\b', re.I)   # whole word: 'philanthropy' (6 lines in her filings) must not match   # posts-study WINDOW.txt


def wt(name, rows, cols):
    with open(T / name, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter='\t', lineterminator='\n', extrasaction='raise')
        w.writeheader()
        for r in rows:
            w.writerow(r)


def rd(p):
    return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def text_of(p):
    p = Path(p)
    if p.suffix == '.pdf':
        import subprocess
        t = subprocess.run(['pdftotext', '-layout', str(p), '-'], capture_output=True, text=True, check=True).stdout
    else:
        t = p.read_text(encoding='utf-8', errors='replace')
        if p.suffix in ('.html', '.htm'):
            t = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', t, flags=re.S)
            t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
    t = t.replace('​', '')
    return re.sub(r'\s+', ' ', t)


def fec_records(p):
    return [l.split('\x1c') for l in Path(p).read_text(encoding='latin-1').split('\n') if l.strip()]


facts = {}


def coverage(rr):
    h = [r for r in rr if r[0][:2] == 'F3'][0]
    d = [x for x in h if re.fullmatch(r'20\d{6}', x)]
    if d[0] > d[1]:          # a pre-election report leads with the election date
        d = d[1:]
    return f'{d[0][:4]}-{d[0][4:6]}-{d[0][6:]}', f'{d[1][:4]}-{d[1][4:6]}-{d[1][6:]}'



def fact(k, v, src):
    facts[k] = (v, src)


# ---------------------------------------------------------------- 1. Scott's gifts, from the joint committee's own report
fec = P / 'fec-C00776526-2026545.fec'
recs = fec_records(fec)
hdr = [r for r in recs if r[0].startswith('F3X')][0]
i_signed = hdr.index('20261015')
cov = (hdr[hdr.index('20260701')], hdr[hdr.index('20260930')])
indiv = [r for r in recs if r[0] == 'SA11AI' and len(r) == 25]          # itemised individual lines (the 11 long lines are WinRed memo totals, memo code X)
memo = [r for r in recs if r[0] == 'SA11AI' and len(r) > 25]
assert all(r[42] == 'X' for r in memo), 'a long SA11AI line is not a memo line'
gifts = []
for r in indiv:
    if ANTH_RX.search(r[23]):
        gifts.append({'date': f'{r[19][:4]}-{r[19][4:6]}-{r[19][6:]}', 'usd': f'{float(r[20]):.2f}', 'surname': r[7], 'first': r[8], 'middle': r[9],
                      'employer_as_filed': r[23], 'occupation_as_filed': r[24], 'tran_id': r[2], 'committee_id': r[1],
                      'committee': 'TIM SCOTT VICTORY FUND', 'kind': 'joint fundraising committee',
                      'filing': '2026545 (F3X, July 1 to Sept. 30, 2026)', 'earmarked_via': r[22]})
gifts.sort(key=lambda g: (g['date'], g['surname']))
wt('gifts.tsv', gifts, list(gifts[0].keys()))
g_usd = sum(Decimal(g['usd']) for g in gifts)
indiv_usd = sum(Decimal(r[20]) for r in indiv)
line_11ai = Decimal(hdr[i_signed + 8])
assert indiv_usd == line_11ai, (indiv_usd, line_11ai)
# cross-checks against the project's own tables (read-only)
rk = {r['key']: r for r in rd(M / 'rankings.tsv')}
assert Decimal(rk['scott']['counted']) == g_usd == Decimal('75000.00'), 'gifts != rankings.tsv counted'
assert int(rk['scott']['gifts']) == len(gifts) == 9
assert rk['scott']['placement'] == 'ended_up'
sl = [r for r in rd(M / 'dossier-scott/share_lines.tsv') if r['anthropic_employer'] == 'yes']
assert sorted(r['tran'] for r in sl) == sorted(g['tran_id'] for g in gifts), 'share_lines disagree'
fact('scott_usd', f'{g_usd:.2f}', 'tables/gifts.tsv sum; = rankings.tsv counted')
fact('scott_gifts', len(gifts), 'tables/gifts.tsv rows')
fact('scott_givers', len({(g['surname'], g['first']) for g in gifts}), 'tables/gifts.tsv distinct surname+first')
fact('scott_first', gifts[0]['date'], 'tables/gifts.tsv')
fact('scott_last', gifts[-1]['date'], 'tables/gifts.tsv')
fact('scott_largest', f"{max(Decimal(g['usd']) for g in gifts):.2f}", 'tables/gifts.tsv')
fact('scott_smallest', f"{min(Decimal(g['usd']) for g in gifts):.2f}", 'tables/gifts.tsv')
fact('scott_days', None, '')
from datetime import date
d0, d1 = date.fromisoformat(gifts[0]['date']), date.fromisoformat(gifts[-1]['date'])
fact('scott_days', (d1 - d0).days, 'last gift date minus first gift date')
fact('scott_jul13_n', sum(1 for g in gifts if g['date'] == '2026-07-13'), 'tables/gifts.tsv date 2026-07-13')
fact('scott_rank', int(rk['scott']['rank_counted']), 'rankings.tsv rank_counted')

# ---------------------------------------------------------------- 2. the joint committee's quarter: receipts, transfers out, cash
transfers = []
for r in recs:
    if r[0][:4] in ('SB18', 'SB22') or (r[0].startswith('SB') and r[0][2:4] in ('18', '22')):
        transfers.append({'line': r[0], 'date': f'{r[19][:4]}-{r[19][4:6]}-{r[19][6:]}', 'usd': f'{float(r[20]):.2f}', 'recipient': r[6],
                          'recipient_id': r[24] if len(r) > 24 else '', 'purpose': r[22], 'tran_id': r[2]})
wt('fund_transfers_q3.tsv', transfers, ['line', 'date', 'usd', 'recipient', 'recipient_id', 'purpose', 'tran_id'])
fund = {'committee_id': SCOTT_JFC, 'committee': 'TIM SCOTT VICTORY FUND', 'filing': '2026545', 'covers_from': cov[0], 'covers_to': cov[1],
        'cash_begin': hdr[i_signed + 1], 'receipts': hdr[i_signed + 2], 'cash_close': hdr[i_signed + 5], 'itemised_individual_usd': f'{indiv_usd:.2f}',
        'itemised_individual_lines': len(indiv), 'anthropic_usd': f'{g_usd:.2f}', 'anthropic_lines': len(gifts),
        'anthropic_share': f'{g_usd / indiv_usd:.6f}', 'transfers_out_usd': f"{sum(Decimal(t['usd']) for t in transfers):.2f}",
        'transfers_out_n': len(transfers), 'transfers_to_his_campaign_usd': f"{sum(Decimal(t['usd']) for t in transfers if 'SCOTT FOR AMERICA' in t['recipient']):.2f}",
        'transfers_to_nrsc_usd': f"{sum(Decimal(t['usd']) for t in transfers if t['recipient'] == 'NRSC'):.2f}"}
cs = [r for r in rd(M / 'dossier-scott/committee_status.tsv') if r['file'] == '2026545'][0]
assert Decimal(cs['receipts']) == Decimal(fund['receipts']) and Decimal(cs['cash_at_close']) == Decimal(fund['cash_close'])
assert Decimal(cs['transfers_to_authorized_18']) == Decimal(fund['transfers_out_usd'])
wt('fund_q3.tsv', [fund], list(fund.keys()))
for k in ('anthropic_share', 'itemised_individual_usd', 'transfers_out_usd', 'transfers_to_nrsc_usd', 'transfers_to_his_campaign_usd', 'cash_close', 'itemised_individual_lines'):
    fact('fund_' + k, fund[k], 'tables/fund_q3.tsv (from pages/fec-C00776526-2026545.fec)')
fact('fund_transfer_date', ';'.join(sorted({t['date'] for t in transfers})), 'tables/fund_transfers_q3.tsv')
fact('fund_other_givers', len({(r[7], r[8]) for r in indiv}) - len(gifts), 'tables/fund_q3 lines: distinct non-Anthropic givers')

# ---------------------------------------------------------------- 3. where it ended up: the project's receiver-basis table
ww = [r for r in rd(M / 'complete/k2/where_it_went_by_member.tsv') if r['member_key'] == 'scott']
assert len(ww) == 1
wt('where_it_went.tsv', ww, list(ww[0].keys()))
for k in ('own_committees', 'party_committees_at_least', 'other_committees_at_least', 'in_no_report_yet'):
    fact('ww_' + k, ww[0][k], 'tables/where_it_went.tsv (complete/k2/where_it_went_by_member.tsv)')
assert Decimal(ww[0]['in_no_report_yet']) == g_usd

# ---------------------------------------------------------------- 4. Warren's $0: every filing of her three committees, with a control
zrows = []
for cid, cname in WARREN_CMTES.items():
    for f in sorted((FIL / cid).glob('*.fec')):
        rr = fec_records(f)
        h = [r for r in rr if r[0][:2] == 'F3'][0]
        sa = [r for r in rr if r[0].startswith('SA')]
        hit = [r for r in sa if any(ANTH_RX.search(x) for x in r)]
        cf, ct = coverage(rr)
        zrows.append({'role': 'test', 'committee_id': cid, 'committee': cname, 'file': f.stem, 'form': h[0], 'covers_from': cf, 'covers_to': ct, 'sha256': sha(f),
                      'schedule_a_lines': len(sa), 'lines_naming_anthropic_anywhere': len(hit),
                      'usd_naming_anthropic': f"{sum(Decimal(r[20] or '0') for r in hit):.2f}"})
rr = fec_records(fec)
sa = [r for r in rr if r[0].startswith('SA')]
hit = [r for r in sa if any(ANTH_RX.search(x) for x in r)]
zrows.append({'role': 'control (same test on Scott’s joint committee; must find 9 lines, $75,000)', 'committee_id': SCOTT_JFC, 'committee': 'TIM SCOTT VICTORY FUND',
              'file': '2026545', 'form': 'F3XN', 'covers_from': '2026-07-01', 'covers_to': '2026-09-30', 'sha256': sha(fec), 'schedule_a_lines': len(sa), 'lines_naming_anthropic_anywhere': len(hit),
              'usd_naming_anthropic': f"{sum(Decimal(r[20] or '0') for r in hit):.2f}"})
wt('warren_zero_check.tsv', zrows, list(zrows[0].keys()))
test = [z for z in zrows if z['role'] == 'test']
ctl = [z for z in zrows if z['role'] != 'test'][0]
assert ctl['lines_naming_anthropic_anywhere'] == 9 and Decimal(ctl['usd_naming_anthropic']) == Decimal('75000.00'), 'control failed'
assert sum(z['lines_naming_anthropic_anywhere'] for z in test) == 0
assert Decimal(rk['warren']['counted']) == 0
fact('warren_usd', '0.00', 'tables/warren_zero_check.tsv; rankings.tsv counted')
fact('warren_filings', len(test), 'tables/warren_zero_check.tsv test rows')
fact('warren_sa_lines', sum(z['schedule_a_lines'] for z in test), 'tables/warren_zero_check.tsv')
fact('warren_committees', len(WARREN_CMTES), 'tables/warren_zero_check.tsv')
fact('warren_from', min(z['covers_from'] for z in test), 'tables/warren_zero_check.tsv covers_from')
fact('warren_to', max(z['covers_to'] for z in test), 'tables/warren_zero_check.tsv covers_to')

# v2 (audit BK1-48): the same whole-word test on all of Scott's reports on disk; the 9 lines must all sit in the fund's July-Sept. report
SCOTT_CMTES = {'C00540302': 'TIM SCOTT FOR AMERICA', 'C00776526': 'TIM SCOTT VICTORY FUND', 'C00827519': 'TOMORROW IS MEANINGFUL PAC - FEDERAL', 'C00495887': 'TOMORROW IS MEANINGFUL PAC'}
srows = []
for cid, cname in SCOTT_CMTES.items():
    for f in sorted((FIL / cid).glob('*.fec')):
        rr = fec_records(f)
        cf, ct = coverage(rr)
        sa_ = [r for r in rr if r[0].startswith('SA')]
        hit_ = [r for r in sa_ if any(ANTH_RX.search(x) for x in r)]
        srows.append({'committee_id': cid, 'committee': cname, 'file': f.stem, 'covers_from': cf, 'covers_to': ct, 'sha256': sha(f), 'schedule_a_lines': len(sa_),
                      'lines_naming_anthropic': len(hit_), 'usd_naming_anthropic': f"{sum(Decimal(r[20] or '0') for r in hit_):.2f}",
                      'substring_anthrop_lines': sum(1 for r in sa_ if any('ANTHROP' in x.upper() for x in r))})
wt('scott_all_reports_check.tsv', srows, list(srows[0].keys()))
assert sum(r['lines_naming_anthropic'] for r in srows) == 9 and [r['file'] for r in srows if r['lines_naming_anthropic']] == ['2026545']
fact('scott_reports', len(srows), 'tables/scott_all_reports_check.tsv rows')
fact('scott_reports_from', min(r['covers_from'] for r in srows), 'tables/scott_all_reports_check.tsv')
fact('scott_reports_to', max(r['covers_to'] for r in srows), 'tables/scott_all_reports_check.tsv')
fact('scott_reports_with_hits', sum(1 for r in srows if r['lines_naming_anthropic']), 'tables/scott_all_reports_check.tsv')

# v2 (audit BK1-26): the NRSC's own report of the Aug. 28 transfer and the memo lines that say whose gifts it carried
NRSC_FILE = FIL / 'C00027466/2014360.fec'
nr = fec_records(NRSC_FILE)
parents = {r[2]: r for r in nr if r[0] in ('SA12', 'SA17') and len(r) > 25 and r[25] == SCOTT_JFC and r[19] == '20260828'}
nine = {(g['surname'].upper(), g['first'].upper()) for g in gifts}
arows = []
for r in nr:
    if r[0] in ('SA12', 'SA17') and r[3] in parents and r[5].strip('"') == 'IND':
        sn, fn = r[7].strip('"').upper(), r[8].strip('"').upper()
        arows.append({'parent_tran': r[3], 'parent_line': parents[r[3]][0], 'parent_usd': parents[r[3]][20], 'memo_tran': r[2], 'surname': sn, 'first': fn,
                      'date': r[19], 'usd': r[20], 'memo_text': r[-2].strip('"') if r[-1] == '' else r[-1].strip('"'), 'one_of_the_nine': 'yes' if (sn, fn) in nine or sn in {n[0] for n in nine} else 'no'})
wt('nrsc_jfc_attrib.tsv', arows, list(arows[0].keys()))
assert len(parents) == 2 and sorted(Decimal(p[20]) for p in parents.values()) == [Decimal('34425.00'), Decimal('107015.00')]
fact('nrsc_file', '2014360', 'filings/C00027466/2014360.fec (NRSC, August 2026 monthly)')
fact('nrsc_attrib_lines', len(arows), 'tables/nrsc_jfc_attrib.tsv')
fact('nrsc_attrib_people', len({(a['surname'], a['first']) for a in arows}), 'tables/nrsc_jfc_attrib.tsv distinct names')
fact('nrsc_nine_named', sum(1 for a in arows if a['one_of_the_nine'] == 'yes'), 'tables/nrsc_jfc_attrib.tsv (surname match, wider than name match)')
assert facts['nrsc_nine_named'][0] == 0

# v3 (session ruling on BK2-10, and the same test made general): gifts straight to the NRSC, which Scott chairs, by the nine and by AnthroPAC,
# in the NRSC's own 2026 reports on disk; separate from the $75,000. Individual gift dated as the NRSC reports it; AnthroPAC dated by its own
# reported sending date (rule R199), its receipt date kept beside it.
ANTHROPAC = 'C00946111'
NR_DIR = FIL / 'C00027466'
nr_files = []
for f in sorted(NR_DIR.glob('*.fec')):
    rr = fec_records(f)
    cf, ct = coverage(rr)
    if ct >= '2026-01-01':
        nr_files.append((f, rr, cf, ct))
assert sorted(x[2] for x in nr_files)[0] == '2026-01-01' and len({x[2] for x in nr_files}) == len(nr_files), 'NRSC 2026 reports: one per period'
drows, other_anth, mrows = [], 0, []
for f, rr, cf, ct in nr_files:
    for r in rr:
        if not r[0].startswith('SA'):
            continue
        q = [x.strip('"') for x in r]
        memo = len(q) > 42 and q[42] == 'X' or (len(q) > 3 and q[3] and q[0] in ('SA12', 'SA17'))
        if q[0] == 'SA11C' and len(q) > 25 and q[25] == ANTHROPAC:
            drows.append({'giver': 'AnthroPAC (Anthropic PBC Political Action Committee)', 'one_of_the_nine': 'no', 'kind': 'PAC contribution', 'nrsc_line': q[0],
                          'nrsc_date': f'{q[19][:4]}-{q[19][4:6]}-{q[19][6:]}', 'usd': q[20], 'aggregate_as_filed': q[21], 'employer_as_filed': '', 'occupation_as_filed': '',
                          'earmark': '', 'nrsc_file': f.stem, 'tran_id': q[2]})
            continue
        if q[0] == 'SA11AI' and ANTH_RX.search(q[23] if len(q) > 23 else ''):
            key = (q[7].upper(), q[8].upper())
            if key in nine:
                drows.append({'giver': f"{q[8].title()} {q[7].title()}", 'one_of_the_nine': 'yes', 'kind': 'individual contribution', 'nrsc_line': q[0],
                              'nrsc_date': f'{q[19][:4]}-{q[19][4:6]}-{q[19][6:]}', 'usd': q[20], 'aggregate_as_filed': q[21], 'employer_as_filed': q[23],
                              'occupation_as_filed': q[24], 'earmark': q[-1] if q[-1] else (q[-2] if len(q) > 1 else ''), 'nrsc_file': f.stem, 'tran_id': q[2]})
                continue
        if any(ANTH_RX.search(x) for x in q):
            other_anth += 1
            # v4 (BK3-13): the nine's own gifts passed on to the NRSC by other joint committees (memo lines), names as filed
            if q[0] in ('SA12', 'SA17') and q[3]:
                sn, fn = q[7].upper(), q[8].upper()
                parts = set(re.split(r'[- ]', sn)) | {sn}
                hit9 = [g for g in gifts if g['first'].upper() == fn and (g['surname'].upper() in parts or f"{g['middle']}-{g['surname']}".upper() == sn)]
                par_ = [r2 for r2 in rr if r2[2] == q[3]]
                memo_txt = [x for x in q[40:] if x and x != 'X']
                if hit9:
                    mrows.append({'name_as_filed': f'{q[7]}, {q[8]}', 'one_of_the_nine': f"{hit9[0]['first'].title()} {hit9[0]['surname'].title()}", 'nrsc_line': q[0],
                                  'date': f'{q[19][:4]}-{q[19][4:6]}-{q[19][6:]}', 'usd': q[20], 'memo_text': memo_txt[0] if memo_txt else '',
                                  'parent_tran': q[3], 'parent_from': par_[0][6].strip('"') if par_ else '', 'parent_from_id': par_[0][25] if par_ and len(par_[0]) > 25 else '',
                                  'nrsc_file': f.stem, 'tran_id': q[2]})
# AnthroPAC's own report: its sending date (R199)
ap = []
for f in sorted((FIL / ANTHROPAC).glob('*.fec')):
    for r in fec_records(f):
        if r[0].startswith('SB') and 'C00027466' in r:
            ap.append({'file': f.stem, 'line': r[0], 'date': f'{r[19][:4]}-{r[19][4:6]}-{r[19][6:]}' if re.fullmatch(r'20\d{6}', r[19]) else '', 'usd': r[20], 'tran_id': r[2]})
assert len(ap) == 1, ap
for d in drows:
    d['date_used'] = ap[0]['date'] if d['giver'].startswith('AnthroPAC') else d['nrsc_date']
    d['date_basis'] = ("AnthroPAC's own report, sending date (R199); filing " + ap[0]['file']) if d['giver'].startswith('AnthroPAC') else "the NRSC's report (the giver files none)"
drows.sort(key=lambda d: d['date_used'])
wt('nrsc_direct.tsv', drows, ['date_used', 'date_basis', 'giver', 'one_of_the_nine', 'kind', 'usd', 'aggregate_as_filed', 'nrsc_date', 'nrsc_line', 'nrsc_file', 'tran_id',
                               'employer_as_filed', 'occupation_as_filed', 'earmark'])
# agreement with the project's tables
dof = [r for r in rd(M / 'donor_other_federal.tsv') if r['recipient_id'] == 'C00027466' and r['date'] >= '2026-01-01']
agr = []
for d in drows:
    if d['one_of_the_nine'] == 'yes':
        m = [r for r in dof if r['tran_id'] == d['tran_id']]
        agr.append({'line': d['tran_id'], 'giver': d['giver'], 'ours_date': d['date_used'], 'ours_usd': d['usd'], 'table': 'donor_other_federal.tsv',
                    'table_date': m[0]['date'] if m else '', 'table_usd': m[0]['gross_usd'] if m else '', 'agree': 'yes' if m and m[0]['date'] == d['date_used'] and Decimal(m[0]['gross_usd']) == Decimal(d['usd']) else 'NO'})
    else:
        m = [r for r in rd(M / 'network/anthropac_gifts.tsv') if 'C00027466' in r.values()]
        mm = m[0] if m else {}
        tdate = [v for v in mm.values() if re.fullmatch(r'2026-\d\d-\d\d', v or '')]
        tusd = [v for v in mm.values() if re.fullmatch(r'\d+\.\d\d', v or '')]
        agr.append({'line': d['tran_id'], 'giver': 'AnthroPAC', 'ours_date': d['date_used'], 'ours_usd': d['usd'], 'table': 'network/anthropac_gifts.tsv',
                    'table_date': tdate[0] if tdate else '', 'table_usd': tusd[0] if tusd else '',
                    'agree': 'yes' if tdate and tdate[0] == d['date_used'] and Decimal(tusd[0]) == Decimal(d['usd']) else 'NO'})
# lines in the project table for the nine at the NRSC that we do not have (control in the other direction)
ours = {d['tran_id'] for d in drows}
for r in dof:
    if (r['person_key'].split(',')[0], r['person_key'].split(',')[1] if ',' in r['person_key'] else '') in nine and r['tran_id'] not in ours:
        agr.append({'line': r['tran_id'], 'giver': r['name'], 'ours_date': '', 'ours_usd': '', 'table': 'donor_other_federal.tsv', 'table_date': r['date'], 'table_usd': r['gross_usd'], 'agree': 'NO (missing from ours)'})
wt('nrsc_direct_agreement.tsv', agr, ['line', 'giver', 'ours_date', 'ours_usd', 'table', 'table_date', 'table_usd', 'agree'])
assert all(a['agree'] == 'yes' for a in agr), agr
nine_direct = [d for d in drows if d['one_of_the_nine'] == 'yes']
fact('nrsc_direct_nine_usd', f"{sum(Decimal(d['usd']) for d in nine_direct):.2f}", 'tables/nrsc_direct.tsv one_of_the_nine = yes')
fact('nrsc_direct_nine_people', len({d['giver'] for d in nine_direct}), 'tables/nrsc_direct.tsv')
fact('nrsc_direct_nine_lines', len(nine_direct), 'tables/nrsc_direct.tsv')
fact('nrsc_anthropac_usd', [d['usd'] for d in drows if d['giver'].startswith('AnthroPAC')][0], 'tables/nrsc_direct.tsv')
fact('nrsc_anthropac_sent', ap[0]['date'], f"AnthroPAC filing {ap[0]['file']} {ap[0]['line']} (R199)")
fact('nrsc_anthropac_received', [d['nrsc_date'] for d in drows if d['giver'].startswith('AnthroPAC')][0], 'the NRSC report line SA11C')
fact('nrsc_reports_from', min(x[2] for x in nr_files), 'NRSC 2026 reports on disk')
fact('nrsc_reports_to', max(x[3] for x in nr_files), 'NRSC 2026 reports on disk')
fact('nrsc_reports_n', len(nr_files), 'NRSC 2026 reports on disk')
wt('nrsc_nine_via_other_jfc.tsv', mrows, list(mrows[0].keys()))
assert all('JFC ATTRIB' in m['memo_text'] for m in mrows) and not any(m['parent_from_id'] == SCOTT_JFC for m in mrows)
fact('nrsc_via_jfc_lines', len(mrows), 'tables/nrsc_nine_via_other_jfc.tsv')
fact('nrsc_via_jfc_people', len({m['one_of_the_nine'] for m in mrows}), 'tables/nrsc_nine_via_other_jfc.tsv')
fact('nrsc_via_jfc_usd', f"{sum(Decimal(m['usd']) for m in mrows):.2f}", 'tables/nrsc_nine_via_other_jfc.tsv')
fact('nrsc_via_jfc_names', '; '.join(sorted({m['name_as_filed'] for m in mrows})), 'tables/nrsc_nine_via_other_jfc.tsv (as filed)')
fact('nrsc_via_jfc_committees', len({m['parent_from'] for m in mrows}), 'tables/nrsc_nine_via_other_jfc.tsv distinct parent committees')
fact('nrsc_rest_lines', other_anth - len(mrows), 'other Anthropic-named lines, less the nine via other joint committees')
for d in drows:
    d['how_filed'] = 'through WinRed' if 'WINRED' in (d.get('earmark') or '').upper() else 'directly'
wt('nrsc_direct.tsv', drows, ['date_used', 'date_basis', 'giver', 'one_of_the_nine', 'kind', 'usd', 'aggregate_as_filed', 'nrsc_date', 'nrsc_line', 'nrsc_file', 'tran_id',
                               'employer_as_filed', 'occupation_as_filed', 'earmark', 'how_filed'])
fact('nrsc_other_anthropic_lines', other_anth, 'other NRSC lines naming Anthropic (memo lines from other joint committees; people not among the nine)')

# ---------------------------------------------------------------- 5. the Senate: who received such gifts
sen = [r for r in rd(M / 'rankings.tsv') if r['chamber'] == 'S' and not r['is_candidate']]   # serving senators; candidates (elsayed) are out
assert len(sen) == 100
pos = [r for r in sen if float(r['counted']) > 0]
fact('senate_n', len(sen), 'rankings.tsv chamber S')
fact('senate_with', len(pos), 'rankings.tsv chamber S, counted > 0')
fact('senate_without', len(sen) - len(pos), 'rankings.tsv chamber S, counted = 0')
fact('senate_total', f"{sum(Decimal(r['counted']) for r in pos):.2f}", 'rankings.tsv chamber S, sum counted')
fact('senate_max', f"{max(Decimal(r['counted']) for r in pos):.2f}", 'rankings.tsv chamber S')
wt('senate_counted.tsv', [{'key': r['key'], 'name': r['name'], 'counted': r['counted'], 'rank_counted': r['rank_counted']} for r in sorted(sen, key=lambda r: -float(r['counted']))],
   ['key', 'name', 'counted', 'rank_counted'])

# ---------------------------------------------------------------- 6. the bills in their committee (status files fetched to pages/)
PLAIN = {'s1705': 'standards for chip security mechanisms', 's3150': 'United States persons get priority for AI chips',
         's3374': 'no licenses for advanced integrated circuits to foreign adversaries', 's3519': 'export control of remote access',
         's4281': 'export restrictions on semiconductor manufacturing equipment', 's4456': 'license for the export of certain integrated circuits',
         's5252': 'foreign adversaries extracting features of closed-source AI models'}
HOUSE = {'s1705': 'hr3447', 's3150': 'hr5885', 's4281': 'hr8170', 's4456': 'hr6875', 's3519': 'hr2683'}
arb = rd(M / 'bills/anthropic_report_bills.tsv')
billrows, reprows = [], []
for code, plain in PLAIN.items():
    b = ET.parse(P / f'BILLSTATUS-119{code}.xml').getroot().find('bill')
    acts = [(a.findtext('actionDate'), a.findtext('text') or '') for a in b.findall('actions/item')]
    comms = [c.findtext('name') for c in b.findall('committees/item')]
    cos = {c.findtext('bioguideId'): c.findtext('sponsorshipDate') for c in b.findall('cosponsors/item')}
    spon = b.find('sponsors/item').findtext('bioguideId')
    titles = [x.findtext('title') for x in b.findall('titles/item')]
    short = [x.findtext('title') for x in b.findall('titles/item') if (x.findtext('titleType') or '') == 'Display Title'][0]
    official = [x.findtext('title') for x in b.findall('titles/item') if (x.findtext('titleType') or '').startswith('Official Title as Introduced')][0]
    after_ref = [a for a in acts if not a[1].startswith(('Read twice and referred', 'Introduced in Senate'))]
    num = f"S. {b.findtext('number')}"
    reps = [r for r in arb if r['code'] == code]
    for r in reps:
        reprows.append({'bill': num, 'code': code, 'uuid': r['uuid'], 'registrant': r['registrant'], 'in_house': r['in_house'], 'year': r['year'],
                        'quarter': r['quarter'], 'filed': r['posted'], 'source': r['source']})
    hv = {}
    if code in HOUSE:
        hb = ET.parse(P / f'BILLSTATUS-119{HOUSE[code]}.xml').getroot().find('bill')
        ha = [(a.findtext('actionDate'), a.findtext('text') or '') for a in hb.findall('actions/item')]
        mk = sorted([a for a in ha if a[1].startswith('Ordered to be Reported')])
        ps = sorted([a for a in ha if a[1].startswith('Passed/agreed to in House')])
        hv = {'house_version': f"H.R. {hb.findtext('number')}", 'house_ordered_reported': mk[0][0] if mk else '',
              'house_vote': (re.search(r'(\d+ - \d+)', mk[0][1]).group(1).replace(' - ', '–') if mk else ''), 'house_passed': ps[0][0] if ps else ''}
    billrows.append({'bill': num, 'code': code, 'short_title': short, 'plain': plain, 'official_title': official, 'introduced': b.findtext('introducedDate'),
                     'sponsor_id': spon, 'committee': ';'.join(comms), 'actions_after_referral': len(after_ref), 'status_updated': b.findtext('updateDate'),
                     'warren_role': 'sponsor' if spon == WARREN else ('cosponsor' if WARREN in cos else ''), 'warren_date': cos.get(WARREN, ''),
                     'scott_role': 'sponsor' if spon == SCOTT else ('cosponsor' if SCOTT in cos else ''), 'scott_date': cos.get(SCOTT, ''),
                     'anthropic_reports': len(reps), 'in_house': sum(1 for r in reps if r['in_house'] == '1'), 'outside': sum(1 for r in reps if r['in_house'] != '1'),
                     'first_filed': min((r['posted'] for r in reps), default=''), 'house_version': hv.get('house_version', ''),
                     'house_ordered_reported': hv.get('house_ordered_reported', ''), 'house_vote': hv.get('house_vote', ''), 'house_passed': hv.get('house_passed', ''),
                     'status_file': f'pages/BILLSTATUS-119{code}.xml', 'status_sha256': sha(P / f'BILLSTATUS-119{code}.xml')})
# v2 (audit BK1-31): the project's companion rule: a report counts for a Senate bill when it names that bill or its House companion (bills/companion_reports.tsv)
CR = [r for r in rd(M / 'bills/companion_reports.tsv') if r['side'] == 'anthropic']
cc = {(r['member_key'], r['bill']): r for r in rd(M / 'bills/companion_counts.tsv')}
erows = []
for b in billrows:
    us = {}
    for r in CR:
        if r['bill'] == b['bill']:
            us[r['uuid']] = {'registrant': r['registrant'], 'in_house': '1' if r['registrant_class'].endswith('in-house') else '0', 'filed': r['posted'],
                             'names_senate': r['names_own'] or 'no', 'names_house': r['names_companion'] or ''}
    for r in reprows:
        if r['code'] == b['code'] and r['uuid'] not in us:
            us[r['uuid']] = {'registrant': r['registrant'], 'in_house': r['in_house'], 'filed': r['filed'], 'names_senate': 'yes', 'names_house': ''}
    for u, v in us.items():
        erows.append({'bill': b['bill'], 'code': b['code'], 'uuid': u, **v})
    b['reports_either'] = len(us)
    b['in_house_either'] = sum(1 for v in us.values() if v['in_house'] == '1')
    b['outside_either'] = sum(1 for v in us.values() if v['in_house'] != '1')
    b['first_filed_either'] = min((v['filed'] for v in us.values()), default='')
    b['house_only_reports'] = sum(1 for v in us.values() if v['names_senate'] != 'yes')
    k = ('warren', b['bill'])
    if k in cc and b['warren_role']:
        assert int(cc[k]['a_either']) == b['reports_either'] and int(cc[k]['a_either_in_house']) == b['in_house_either'], (k, b['reports_either'])
wt('bills.tsv', billrows, list(billrows[0].keys()))
wt('anthropic_reports_either.tsv', erows, ['bill', 'code', 'uuid', 'registrant', 'in_house', 'filed', 'names_senate', 'names_house'])
wt('anthropic_reports.tsv', reprows, list(reprows[0].keys()))
named = [b for b in billrows if b['reports_either'] > 0]
assert all('Banking' in b['committee'] for b in billrows)
fact('bills_named_in_banking', len(named), 'tables/bills.tsv anthropic_reports > 0 (all referred to Banking)')
fact('bills_named_warren', sum(1 for b in named if b['warren_role']), 'tables/bills.tsv')
fact('bills_named_scott', sum(1 for b in named if b['scott_role']), 'tables/bills.tsv')
fact('bills_named_moved', sum(1 for b in named if b['actions_after_referral'] > 0), 'tables/bills.tsv actions after referral')
fact('bills_named_house_moved', sum(1 for b in named if b['house_ordered_reported'] or b['house_passed']), 'tables/bills.tsv house columns')
fact('reports_distinct', len({r['uuid'] for r in reprows}), 'tables/anthropic_reports.tsv distinct uuids')
fact('reports_either_distinct', len({r['uuid'] for r in erows if r['bill'] in {b['bill'] for b in named}}), 'tables/anthropic_reports_either.tsv distinct uuids')
fact('reports_either_first', min(r['filed'] for r in erows), 'tables/anthropic_reports_either.tsv')
fact('reports_either_last', max(r['filed'] for r in erows), 'tables/anthropic_reports_either.tsv')
fact('reports_inhouse_distinct', len({r['uuid'] for r in reprows if r['in_house'] == '1'}), 'tables/anthropic_reports.tsv')
# Warren's other named bill (not a Banking bill): KOSA, from the project's member_named_bills table
mnb = [r for r in rd(M / 'bills/member_named_bills.tsv') if r['key'] in ('warren', 'scott')]
wt('member_named_bills.tsv', mnb, list(mnb[0].keys()))
fact('named_all_warren', sum(1 for r in mnb if r['key'] == 'warren'), 'bills/member_named_bills.tsv (all committees)')
fact('named_all_scott', sum(1 for r in mnb if r['key'] == 'scott'), 'bills/member_named_bills.tsv (all committees)')

# ---------------------------------------------------------------- 7. posts in the window (text rule; the stance column is never read)
RULE = {'huang': r'\bhuang\b|\bjensen\b', 'nvidia': r'nvidia', 'chips': r'\bchips?\b|semiconductor|export control', 'anthropic': r'anthropic|amodei'}
posts = []
for r in csv.DictReader(open(POSTS, newline='', encoding='utf-8'), delimiter='\t'):
    if r['bioguide'] not in (SCOTT, WARREN):
        continue
    own = r['text'] or ''
    tags = [k for k, rx in RULE.items() if re.search(rx, own, re.I)]
    posts.append({'bioguide': r['bioguide'], 'handle': r['handle'], 'account_type': r['account_type'], 'date': r['date'], 'time_utc': r['time_utc'],
                  'url': r['url'], 'is_repost': r['is_repost'], 'tags': ';'.join(tags), 'text': own.replace('\t', ' ').replace('\n', ' ⏎ ')})
on = [p for p in posts if p['tags']]
wt('posts_on_topic.tsv', on, list(on[0].keys()))
cnt = []
for bg, key in ((SCOTT, 'scott'), (WARREN, 'warren')):
    mine = [p for p in posts if p['bioguide'] == bg]
    own = [p for p in mine if p['is_repost'] == 'no']
    row = {'key': key, 'posts_in_window': len(mine), 'own_posts': len(own), 'accounts': ';'.join(sorted({p['handle'] for p in mine}))}
    for k in RULE:
        row['own_' + k] = sum(1 for p in own if k in p['tags'].split(';'))
    row['own_huang_or_nvidia'] = sum(1 for p in own if {'huang', 'nvidia'} & set(p['tags'].split(';')))
    cnt.append(row)
    for k, v in row.items():
        if k != 'key':
            fact(f'posts_{key}_{k}', v, 'tables/post_counts.tsv (posts_all.tsv, window 2026-10-27..2026-11-26, own posts, rule in build_tables.py RULE)')
wt('post_counts.tsv', cnt, list(cnt[0].keys()))

# ---------------------------------------------------------------- 8. dated events (landmarks), each from a saved page or a table row
E = []


def ev(d, lane, kind, label, src, quote=''):
    E.append({'date': d, 'lane': lane, 'kind': kind, 'label': label, 'source': src, 'quote': quote})


ev('2026-06-10', 'anthropic', 'letter', 'Anthropic writes to Scott and Warren about Alibaba’s “distillation attack” on Claude', 'pages/anthropic_scott_letter_20260610.pdf',
   'penalize PRC labs responsible for distillation attacks')
ev('2026-06-11', 'scott', 'hearing', 'At his AI hearing, Scott cites Anthropic’s letter', 'pages/ai_hearing_transcript.html',
   'we received a letter just recently today from Anthropic that Alibaba executed the largest known')
ev('2026-08-05', 'scott', 'bill', 'Scott cosponsors S. 5252, the BLADE Act, on the day it is introduced', 'pages/BILLSTATUS-119s5252.xml', '')
ev('2026-11-12', 'scott', 'request', 'Scott asks Huang to appear Dec. 3, and Lutnick Dec. 10', 'pages/scott_letters_20261112_p1.jpg; pages/scott_letters_20261112_p3.jpg', '')
ev('2026-12-03', 'both', 'hearing_next', 'Banking hearing with Jensen Huang', 'pages/banking_huang_scheduled.html', 'The witness will be: Mr. Jensen Huang')
ev('2026-02-10', 'warren', 'meeting', 'Warren meets Anthropic’s CEO; they discuss chip export limits (Axios)', 'pages/axios-amodei-meeting-rendered.txt',
   "Warren's announcement followed a meeting with Anthropic CEO Dario Amodei on Tuesday.")
ev('2026-03-23', 'warren', 'letter_out', 'Warren writes to the defense secretary about the Pentagon’s “supply chain risk” label on Anthropic', 'pages/pentagon-anthropic-letters.pdf',
   'what appears to be retaliation by the Department of Defense')
ev('2026-10-27', 'warren', 'letter_out', 'Warren writes to Anthropic’s CEO about its planned IPO', 'pages/warren-ipo-letter.pdf',
   'I write with concern following your company’s disclosure')
for b in billrows:
    if b['warren_role'] and b['anthropic_reports']:
        ev(b['warren_date'], 'warren', 'bill', f"Warren cosponsors {b['bill']} ({b['short_title'].replace(' of 2025', '')})", b['status_file'], '')
# v5 (audit r2, number reader 5): every bill the member cosponsors that Anthropic's reports name, inside Banking or not, so the card-2 square legend is true of what is drawn
_banking = {b['code'] for b in billrows}
for r in mnb:
    if r['code'] not in _banking and int(r['reports']) > 0 and r['role'] in ('cosponsor', 'sponsor'):
        ev(r['role_date'], r['key'], 'bill', f"{r['key'].title()} cosponsors {r['bill']} ({r['title']}); outside Banking", f"pages/BILLSTATUS-119{r['code']}.xml", '')
byfile = {}
for r in erows:      # v2: companion rule
    byfile.setdefault(r['filed'], set()).add(r['bill'])
for d, bs in sorted(byfile.items()):
    ev(d, 'anthropic', 'report', 'Lobbying report(s) for Anthropic name (or name the House version of) ' + ', '.join(sorted(bs, key=lambda s: int(s.split()[1]))), 'tables/anthropic_reports.tsv', '')
for g in gifts:
    ev(g['date'], 'scott', 'gift', f"{g['first'].title()} {g['surname'].title()}: ${float(g['usd']):,.0f} to the Tim Scott Victory Fund", 'tables/gifts.tsv', '')
E.sort(key=lambda e: (e['date'], e['lane']))
wt('events.tsv', E, ['date', 'lane', 'kind', 'label', 'source', 'quote'])

# BLADE between gifts: the dates as the record gives them
gd = sorted(g['date'] for g in gifts)
blade = [b for b in billrows if b['code'] == 's5252'][0]
before = max(d for d in gd if d < blade['scott_date'])
after = min(d for d in gd if d > blade['scott_date'])
fact('blade_date', blade['scott_date'], 'tables/bills.tsv s5252 scott_date')
_bx = ET.parse(P / 'BILLSTATUS-119s5252.xml').getroot().find('bill')
_sp = _bx.find('sponsors/item')
_orig = [(_sp.findtext('lastName'), _sp.findtext('party'), 'sponsor')] + [(c_.findtext('lastName'), c_.findtext('party'), 'original cosponsor') for c_ in _bx.findall('cosponsors/item')
          if c_.findtext('sponsorshipDate') == _bx.findtext('introducedDate')]
wt('blade_original.tsv', [{'name': a, 'party': b, 'role': r} for a, b, r in _orig], ['name', 'party', 'role'])
fact('blade_original_n', len(_orig), 'tables/blade_original.tsv (sponsor + cosponsors dated the introduction day)')
fact('blade_original_parties', ';'.join(sorted({b for _, b, _ in _orig})), 'tables/blade_original.tsv')
fact('blade_title_full', [x.findtext('title') for x in _bx.findall('titles/item') if 'Distillation' in (x.findtext('title') or '')][0], 'pages/BILLSTATUS-119s5252.xml short title')
fact('gifts_jul_n', sum(1 for g in gifts if g['date'] < '2026-08-01'), 'tables/gifts.tsv')
fact('blade_gift_before', before, 'tables/gifts.tsv')
fact('blade_gift_after', after, 'tables/gifts.tsv')
fact('blade_inhouse_filed', [r['filed'] for r in reprows if r['code'] == 's5252' and r['in_house'] == '1'][0], 'tables/anthropic_reports.tsv')
fact('letter_to_last_gift_days', (d1 - date(2026, 6, 10)).days, 'last gift date minus 2026-06-10')

# ---------------------------------------------------------------- 9. quotations: each printed quotation, its page and whether it is found word for word
Q = [('q_letter', 'pages/anthropic_scott_letter_20260610.pdf', 'penalize PRC labs responsible for distillation attacks'),
     ('q_letter_open', 'pages/anthropic_scott_letter_20260610.pdf', 'Alibaba executed the largest known distillation attack on Anthropic to date.'),
     ('q_hearing', 'pages/ai_hearing_transcript.html', 'we received a letter just recently today from Anthropic that Alibaba executed the largest known'),
     ('q_blade', 'pages/kim_blade.html', 'Industrial-scale distillation attacks are unacceptable, and the BLADE Act gives the Commerce Department the tools to expose and punish bad actors targeting American AI models'),
     ('q_hegseth', 'pages/pentagon-anthropic-letters.pdf', 'what appears to be retaliation by the Department of Defense'),
     ('q_ipo', 'pages/warren-ipo-letter.pdf', 'I believe the risks presented by this technology demand greater scrutiny'),
     ('q_axios', 'pages/axios-amodei-meeting-rendered.txt', "Warren's announcement followed a meeting with Anthropic CEO Dario Amodei on Tuesday."),
     ('q_huang_letter_subpoena', None, None),
     ('q_hearing_page', 'pages/banking_huang_scheduled.html', 'Protecting America’s AI Advantage: Oversight of U.S. Export Controls'),
     ('q_hearing_open', 'pages/banking_huang_scheduled.html', 'will meet in OPEN SESSION'),
     ('q_hearing_time', 'pages/banking_huang_scheduled.html', 'Date: Thursday, December 3, 2026'),
     ('q_nrsc', 'pages/gop_leadership.html', 'National Republican Senatorial Committee Chair Tim Scott (R-SC)')]
qrows = []
for k, pth, q in Q:
    if pth is None:
        continue
    t = text_of(HERE / pth)
    hit = re.sub(r'\[\d+:\d+\]\s*', '', t) if 'transcript' in pth else t
    qrows.append({'key': k, 'page': pth, 'quote': q, 'found': 'yes' if q in hit else 'NO'})
wt('quotes.tsv', qrows, ['key', 'page', 'quote', 'found'])
assert all(r['found'] == 'yes' for r in qrows), [r for r in qrows if r['found'] != 'yes']

# ---------------------------------------------------------------- 10. pair summary (read by the later combined set)
ps = []
for key, bg, name, party, state, post in (('scott', SCOTT, 'Tim Scott', 'R', 'S.C.', 'chair'), ('warren', WARREN, 'Elizabeth Warren', 'D', 'Mass.', 'ranking member')):
    pc = [c for c in cnt if c['key'] == key][0]
    gg = gifts if key == 'scott' else []
    ps.append({'key': key, 'bioguide': bg, 'name': name, 'party': party, 'state': state, 'committee': 'Senate Banking, Housing, and Urban Affairs', 'post': post,
               'hearing': '2026-12-03 (official notice, pages/banking_huang_scheduled.html)', 'counted_usd': f"{Decimal(rk[key]['counted']):.2f}",
               'rank': rk[key]['rank_counted'] if float(rk[key]['counted']) > 0 else '', 'rank_of': 100,
               'givers': len({(g['surname'], g['first']) for g in gg}), 'gifts': len(gg), 'first_date': gg[0]['date'] if gg else '', 'last_date': gg[-1]['date'] if gg else '',
               'largest_gift': f"{max((Decimal(g['usd']) for g in gg), default=Decimal(0)):.2f}", 'placement': rk[key]['placement'],
               'ended_up_own': ww[0]['own_committees'] if key == 'scott' else '0.00', 'in_no_report_yet': ww[0]['in_no_report_yet'] if key == 'scott' else '0.00',
               'posts_window': f'{WINDOW[0]}..{WINDOW[1]}', 'own_posts': pc['own_posts'], 'posts_huang': pc['own_huang'], 'posts_nvidia': pc['own_nvidia'], 'posts_chips': pc['own_chips'],
               'posts_anthropic': pc['own_anthropic'],
               'banking_bills_named_sponsored': sum(1 for b in named if b[f'{key}_role'] == 'sponsor'),
               'banking_bills_named_cosponsored': sum(1 for b in named if b[f'{key}_role'] == 'cosponsor'),
               'all_bills_named_sponsored': sum(1 for r in mnb if r['key'] == key and r['role'] == 'sponsor'),
               'all_bills_named_cosponsored': sum(1 for r in mnb if r['key'] == key and r['role'] == 'cosponsor'),
               'party_cmte_chaired': 'NRSC' if key == 'scott' else '',
               'givers_direct_to_that_party_cmte_usd': facts['nrsc_direct_nine_usd'][0] if key == 'scott' else '',
               'anthropac_to_that_party_cmte_usd': facts['nrsc_anthropac_usd'][0] if key == 'scott' else ''})
wt('pair_summary.tsv', ps, list(ps[0].keys()))

# ---------------------------------------------------------------- 11. v5 (audit r2): records behind the v5 wording, each from a saved page
# (a) Scott's committees and their FEC designations (D = leadership PAC), from the FEC committee master saved in pages/
cm = rd(P / 'fec_cm26_scott_committees.tsv')
own_ids = {r['committee_id'] for r in srows}
assert {r['cmte_id'] for r in cm} == own_ids, (own_ids, cm)
fact('scott_committees', len(own_ids), 'tables/scott_all_reports_check.tsv distinct committee_id')
fact('scott_leadership_pacs', sum(1 for r in cm if r['cmte_dsgn'] == 'D'), 'pages/fec_cm26_scott_committees.tsv cmte_dsgn = D')
fact('warren_committees_n', len(WARREN_CMTES), 'WARREN_CMTES')
# (b) NRSC payments to Anthropic (subscriptions), 2026 reports: not gifts
pay = []
for f, rr, cf, ct in nr_files:
    for r in rr:
        q = [x.strip('"') for x in r]
        if q[0].startswith('SB') and len(q) > 20 and ANTH_RX.search(q[6]) and q[19] >= '20260101':
            pay.append({'date': f'{q[19][:4]}-{q[19][4:6]}-{q[19][6:]}', 'usd': q[20], 'payee': q[6], 'purpose': next((x for x in q[21:40] if 'SUBSCRIPTION' in x.upper()), ''),
                        'line': q[0], 'nrsc_file': f.stem, 'tran_id': q[2]})
pay.sort(key=lambda x: x['date'])
wt('nrsc_payments_to_anthropic.tsv', pay, ['date', 'usd', 'payee', 'purpose', 'line', 'nrsc_file', 'tran_id'])
fact('nrsc_pay_anthropic_n', len(pay), 'tables/nrsc_payments_to_anthropic.tsv')
fact('nrsc_pay_first', pay[0]['date'], 'tables/nrsc_payments_to_anthropic.tsv')
fact('nrsc_pay_last', pay[-1]['date'], 'tables/nrsc_payments_to_anthropic.tsv')
fact('nrsc_pay_anthropic_usd', f"{sum(Decimal(x['usd']) for x in pay):.2f}", 'tables/nrsc_payments_to_anthropic.tsv')
# (c) NRSC contributions to candidates' campaigns (SB23) in its 2026 reports; none to his campaign (C00540302)
sb23 = []
for f, rr, cf, ct in nr_files:
    for r in rr:
        q = [x.strip('"') for x in r]
        if q[0] == 'SB23' and len(q) > 24 and q[19] >= '20260101':
            sb23.append({'date': q[19], 'usd': q[20], 'recipient': q[6], 'recipient_id': q[24], 'nrsc_file': f.stem, 'tran_id': q[2]})
wt('nrsc_contrib_to_candidates.tsv', sb23, ['date', 'usd', 'recipient', 'recipient_id', 'nrsc_file', 'tran_id'])
fact('nrsc_sb23_n', len(sb23), 'tables/nrsc_contrib_to_candidates.tsv')
fact('nrsc_sb23_to_scott', sum(1 for x in sb23 if x['recipient_id'] == 'C00540302'), 'tables/nrsc_contrib_to_candidates.tsv recipient C00540302')
# (d) reports that name the GAIN AI Act without a bill number, Q4 2025 to Q3 2026 (S. 3150 introduced Nov. 6, 2025)
lda = []
for pth in ('lda-anthropic-2026-p1.json', 'lda-anthropic-2026-p2.json'):
    for x in json.loads((P / pth).read_text(encoding='utf-8'))['results']:
        lda.append((x['filing_uuid'], x['registrant']['name'], x['filing_year'], x['filing_period'], x['dt_posted'][:10],
                    ' '.join(a.get('description') or '' for a in x['lobbying_activities']), pth))
for x in json.loads((P / 'lda-anthropic-from-2025-10-lake.json').read_text(encoding='utf-8')):
    lda.append((x['filing_uuid'], x['registrant'], str(x['filing_year']), x['filing_period'], x['dt_posted'][:10], ' '.join(d or '' for d in (x['descriptions'] or [])),
                'lda-anthropic-from-2025-10-lake.json'))
QN = {'first_quarter': 1, 'second_quarter': 2, 'third_quarter': 3, 'fourth_quarter': 4}
gain = []
for u, reg, y, per, posted, t, pth in lda:
    yq = (int(y), QN.get(per, 0))
    if not ((2025, 4) <= yq <= (2026, 3)) or not re.search(r'\bGAIN\b|Guaranteeing Access and Innovation', t, re.I):
        continue
    gain.append({'uuid': u, 'registrant': reg, 'in_house': '1' if reg.upper().startswith('ANTHROPIC') else '0', 'year': y, 'period': per, 'posted': posted,
                 'names_number': 'yes' if re.search(r'S\.?\s*3150|H\.?\s*R\.?\s*5885', t) else 'no',
                 'names_amendment': 'yes' if re.search(r'3505', t) else 'no', 'source': f'pages/{pth}'})
wt('gain_reports_scan.tsv', gain, ['uuid', 'registrant', 'in_house', 'year', 'period', 'posted', 'names_number', 'names_amendment', 'source'])
numbered = {r['uuid'] for r in erows if r['code'] == 's3150'}
assert {g['uuid'] for g in gain if g['names_number'] == 'yes'} <= numbered, 'scan control: every numbered GAIN report it sees is in the counted set'
nonum = [g for g in gain if g['names_number'] == 'no' and g['uuid'] not in numbered]
fact('s3150_no_number_n', len(nonum), 'tables/gain_reports_scan.tsv names_number = no (Q4 2025 to Q3 2026)')
fact('s3150_no_number_registrant', '; '.join(g['registrant'] for g in nonum), 'tables/gain_reports_scan.tsv')
fact('s3150_no_number_posted', '; '.join(g['posted'] for g in nonum), 'tables/gain_reports_scan.tsv')
fact('gain_scan_numbered_seen', sum(1 for g in gain if g['names_number'] == 'yes'), 'tables/gain_reports_scan.tsv (control: the scan sees numbered reports)')
# (e) Warren's KOSA cosponsorship (outside Banking; named in Anthropic's Oct. 20, 2026 report), from the status file
kx = ET.parse(P / 'BILLSTATUS-119s1748.xml').getroot().find('bill')
kd = {c_.findtext('bioguideId'): c_.findtext('sponsorshipDate') for c_ in kx.findall('cosponsors/item')}.get(WARREN, '')
assert kd == [r['role_date'] for r in mnb if r['code'] == 's1748'][0], kd
fact('kosa_warren_date', kd, 'pages/BILLSTATUS-119s1748.xml cosponsors W000817')
# (f) Huang's resignation and reinstatement, from Nvidia's own 8-K filings
for k, pth, rx in (('huang_resigned', 'nvda-20261111-8k.htm', r'On (\w+ \d+, \d{4}), the Board of Directors, or the Board, of NVIDIA Corporation accepted the resignation of Jen-Hsun Huang'),
                   ('huang_reinstated', 'nvda-20261122-8k.htm', r'On (\w+ \d+, \d{4}), the Board of Directors of NVIDIA Corporation reinstated Jen-Hsun Huang')):
    m_ = re.search(rx, text_of(P / pth))
    assert m_, k
    from datetime import datetime as _dt
    fact(k, _dt.strptime(m_.group(1), '%B %d, %Y').date().isoformat(), f'pages/{pth} Item 5.02')
# (g) the committee's own release: Scott led the June 11 hearing (the transcript names no speaker)
rel = text_of(P / 'banking_ai_release_20260611.html')
assert 'Chairman Scott Leads AI Hearing' in rel and 'June 11, 2026' in rel
fact('june11_led_by', 'Scott', 'pages/banking_ai_release_20260611.html: “Chairman Scott Leads AI Hearing”, June 11, 2026')
# (h) how the nine filed: employer and occupation (all employer Anthropic or Anthropic PBC; occupations as filed)
fact('nine_employer_forms', '; '.join(sorted({g['employer_as_filed'] for g in gifts})), 'tables/gifts.tsv employer_as_filed')
fact('nine_occupations', '; '.join(sorted({g['occupation_as_filed'] for g in gifts})), 'tables/gifts.tsv occupation_as_filed')

# ================= 12. v6 (audit r3, readers N and S, and the session's rulings): Nvidia's side of each Anthropic fact; the split of the other lines; AnthroPAC's day
# (a) Nvidia's lobbying reports naming the same bills (Senate number or House version), same reporting periods as the Anthropic count (2025 Q4 to 2026 Q3),
#     from the LDA API pages saved here (copied from the huang-three-chairmen-ties repository's raw files); one report per registrant and period, latest version
NV_SEEN = {}
for pth in ('lda-api-nvidia-2025.json', 'lda-api-nvidia-2026.json'):
    d_ = json.loads((P / pth).read_text(encoding='utf-8'))
    assert d_['count'] == len(d_['results']) and not d_['next'], pth   # the saved page is the whole list
    for x in d_['results']:
        assert 'NVIDIA' in x['client']['name'].upper()
        NV_SEEN[x['filing_uuid']] = (x, pth)
QN2 = {'first_quarter': 1, 'second_quarter': 2, 'third_quarter': 3, 'fourth_quarter': 4}
nv_latest = {}
for u, (x, pth) in NV_SEEN.items():
    yq = (int(x['filing_year']), QN2.get(x['filing_period'], 0))
    if not ((2025, 1) <= yq <= (2026, 3)):   # v8: all reports on file (2025 Q1 to 2026 Q3), the basis of the other four sets; the earlier window kept as a column
        continue
    k_ = (x['registrant']['id'], yq)
    if k_ not in nv_latest or x['dt_posted'] > nv_latest[k_][0]['dt_posted']:
        nv_latest[k_] = (x, pth)
def _nvtext(x):
    return ' '.join((a.get('description') or '') for a in x['lobbying_activities'])
def _rx(lab):
    k_, n_ = lab.split(' ')
    return re.compile((r'\bH\.?\s?R\.?\s?' if k_ == 'H.R.' else r'(?<![A-Za-z.])S\.?\s?') + n_ + r'\b')
brow = rd(T / 'bills.tsv')
nvb = []
for b in brow:
    pats = [_rx(b['bill'])] + ([_rx(b['house_version'])] if b['house_version'] else [])
    us = sorted(x['filing_uuid'] for x, pth in nv_latest.values() if any(p.search(_nvtext(x)) for p in pats))
    us_any = sorted(u for u, (x, pth) in NV_SEEN.items() if (2025, 1) <= (int(x['filing_year']), QN2.get(x['filing_period'], 0)) <= (2026, 3)
                    and any(p.search(_nvtext(x)) for p in pats))
    us_win = [u for (rid, yq), (x, pth) in nv_latest.items() if (2025, 4) <= yq <= (2026, 3) and any(p.search(_nvtext(x)) for p in pats)]
    nvb.append({'bill': b['bill'], 'code': b['code'], 'house_version': b['house_version'], 'anthropic_reports_either': b['reports_either'],
                'nvidia_reports_either': len(us), 'nvidia_reports_oct2025_sep2026': len(us_win), 'nvidia_filings_any_version': len(us_any), 'nvidia_uuids': ' '.join(u[:8] for u in us),
                'by_title_blade_or_distillation': sum(1 for x, pth in nv_latest.values() if re.search(r'BLADE|distillation', _nvtext(x), re.I)) if b['code'] == 's5252' else '',
                'window': 'all on file: 2025 Q1 to 2026 Q3, latest version per registrant and period', 'source': 'pages/lda-api-nvidia-2025.json; pages/lda-api-nvidia-2026.json'})
wt('nvidia_reports_bills.tsv', nvb, list(nvb[0].keys()))
# control: the same scan finds the Chip Security Act in Nvidia's reports (so a zero can be seen as a zero)
nvd = {r['code']: r for r in nvb}
assert nvd['s1705']['nvidia_reports_either'] > 0, 'control: Nvidia scan sees S. 1705 / H.R. 3447'
named5 = [r for r in nvb if int(r['anthropic_reports_either']) > 0]
fact('nv_reports_n', len(nv_latest), 'tables/nvidia_reports_bills.tsv (Nvidia reports on file, 2025 Q1 to 2026 Q3, latest versions)')
fact('nv_reports_n_oct2025_sep2026', sum(1 for (rid, yq) in nv_latest if (2025, 4) <= yq <= (2026, 3)), 'v7 basis, kept for the record')
fact('nv_reports_first_period', min(f'{yq[0]} Q{yq[1]}' for (rid, yq) in nv_latest), 'tables/nvidia_reports_bills.tsv: earliest period on file')
fact('nv_bills_named_of5', sum(1 for r in named5 if r['nvidia_reports_either'] > 0), 'tables/nvidia_reports_bills.tsv: of the bills Anthropic reports name, those Nvidia reports also name')
fact('nv_blade_reports', nvd['s5252']['nvidia_reports_either'], 'tables/nvidia_reports_bills.tsv S. 5252 (by number)')
fact('nv_blade_by_title', nvd['s5252']['by_title_blade_or_distillation'], 'tables/nvidia_reports_bills.tsv S. 5252 (BLADE or distillation by words)')
fact('nv_s1705_control', nvd['s1705']['nvidia_reports_either'], 'control: the scan sees Nvidia reports naming S. 1705 or H.R. 3447')
fact('nv_last_posted', max(x['dt_posted'][:10] for x, pth in nv_latest.values()), 'pages/lda-api-nvidia-2026.json')
# agreement with the project's companion counts (bills/companion_counts.tsv n_either is over all periods on file; ours is the four-quarter window)
# (b) gifts from people who list Nvidia as their employer (whole word, employer field), in the same reports the Anthropic test reads
NV_RX = re.compile(r'\bNVIDIA\b', re.I)
nvg = []
src_sets = [('scott', FIL / r['committee_id'] / f"{r['file']}.fec") for r in rd(T / 'scott_all_reports_check.tsv')]
src_sets += [('warren', FIL / r['committee_id'] / f"{r['file']}.fec") for r in rd(T / 'warren_zero_check.tsv') if r['role'] == 'test']
src_sets += [('nrsc', f) for f, rr, cf, ct in nr_files]
ctl_anth = {'scott': 0, 'warren': 0, 'nrsc': 0}
for who, f in src_sets:
    for r in fec_records(f):
        if not r[0].startswith('SA'):
            continue
        q = [x.strip('"') for x in r]
        if len(q) < 25 or (who == 'nrsc' and q[19] < '20260101'):
            continue
        if ANTH_RX.search(q[23]):
            ctl_anth[who] += 1
        if NV_RX.search(q[23]) or NV_RX.search(q[24]):
            nvg.append({'recipient': who, 'file': f.stem, 'committee_id': q[1], 'line': q[0], 'date': f'{q[19][:4]}-{q[19][4:6]}-{q[19][6:]}', 'usd': q[20],
                        'surname': q[7].title(), 'first': q[8].title(), 'employer_as_filed': q[23], 'occupation_as_filed': q[24],
                        'memo': 'yes' if (len(q) > 42 and q[42] == 'X') else 'no', 'tran_id': q[2]})
wt('nvidia_employer_gifts.tsv', nvg, ['recipient', 'file', 'committee_id', 'line', 'date', 'usd', 'surname', 'first', 'employer_as_filed', 'occupation_as_filed', 'memo', 'tran_id'])
assert ctl_anth['scott'] == 9 and ctl_anth['warren'] == 0, ctl_anth   # control: the same reading finds the nine's lines
for who in ('scott', 'warren', 'nrsc'):
    rows_ = [g for g in nvg if g['recipient'] == who and g['memo'] == 'no']
    pre = 'nv' if who == 'nrsc' else 'nvown'   # v8 (brief D): the members' like-for-like figures (conduits included) take the nv_<who>_* keys in section 13
    fact(f'{pre}_{who}_usd', f"{sum(Decimal(g['usd']) for g in rows_):.2f}", f'tables/nvidia_employer_gifts.tsv recipient {who}, not memo lines' + ('' if who == 'nrsc' else '; v10: a scan of latest report versions with the word NVIDIA only, not the counted figure (that is nv7_<who>_own_usd: first-filed rule and misspellings, spelling-v2)'))
    fact(f'{pre}_{who}_people', len({(g['surname'], g['first']) for g in rows_}), f'tables/nvidia_employer_gifts.tsv recipient {who}')
    fact(f'{pre}_{who}_gifts', len(rows_), f'tables/nvidia_employer_gifts.tsv recipient {who}')
fact('nv_pac_to_nrsc', sum(1 for f, rr, cf, ct in nr_files for r in rr if r[0] == 'SA11C' and NV_RX.search(r[6] if len(r) > 6 else '')), 'NRSC 2026 SA11C lines from a committee named Nvidia')
# (c) the 14 other Anthropic-named NRSC lines (people not among the nine): memo lines and direct gifts, no addresses
orows = []
for f, rr, cf, ct in nr_files:
    for r in rr:
        if not r[0].startswith('SA'):
            continue
        q = [x.strip('"') for x in r]
        if not any(ANTH_RX.search(x) for x in q):
            continue
        if q[0] == 'SA11C' and len(q) > 25 and q[25] == ANTHROPAC:
            continue
        sn, fn = q[7].upper(), q[8].upper()
        parts = set(re.split(r'[- ]', sn)) | {sn}
        if any(g['first'].upper() == fn and (g['surname'].upper() in parts or f"{g['middle']}-{g['surname']}".upper() == sn) for g in gifts):
            continue
        kind = 'memo line (gift passed on by another committee)' if (q[0] in ('SA12', 'SA17') and q[3]) else 'direct gift' + (' through WinRed' if any('WINRED' in x.upper() for x in q) else '')
        orows.append({'name_as_filed': f'{q[7]}, {q[8]}', 'line': q[0], 'kind': kind, 'date': f'{q[19][:4]}-{q[19][4:6]}-{q[19][6:]}', 'usd': q[20], 'nrsc_file': f.stem, 'tran_id': q[2]})
wt('nrsc_other_people_lines.tsv', orows, ['name_as_filed', 'line', 'kind', 'date', 'usd', 'nrsc_file', 'tran_id'])
assert len(orows) == int(facts['nrsc_rest_lines'][0]), (len(orows), facts['nrsc_rest_lines'])
fact('nrsc_rest_memo', sum(1 for o in orows if o['kind'].startswith('memo')), 'tables/nrsc_other_people_lines.tsv')
fact('nrsc_rest_direct', sum(1 for o in orows if o['kind'].startswith('direct')), 'tables/nrsc_other_people_lines.tsv')
# (d) AnthroPAC's own report: how many gifts it lists on the day it sent the NRSC's (ruling 2)
apd = []
for f in sorted((FIL / ANTHROPAC).glob('*.fec')):
    for r in fec_records(f):
        if r[0].startswith('SB') and len(r) > 20 and r[19] == ap[0]['date'].replace('-', ''):
            apd.append({'file': f.stem, 'line': r[0], 'date': ap[0]['date'], 'recipient': r[6].strip('"'), 'usd': r[20], 'tran_id': r[2]})
wt('anthropac_same_day.tsv', apd, ['file', 'line', 'date', 'recipient', 'usd', 'tran_id'])
fact('anthropac_sameday_dscc_usd', sum(Decimal(a['usd']) for a in apd if a['recipient'] == 'DSCC'), 'tables/anthropac_same_day.tsv recipient DSCC')
fact('anthropac_sameday_other_n', len(apd) - 1, 'v8: AnthroPAC SB lines on the NRSC gift’s day other than the NRSC gift itself')
fact('anthropac_sameday_n', len(apd), f"tables/anthropac_same_day.tsv (AnthroPAC SB lines dated {ap[0]['date']})")
# (e) the fund's Aug. 28 transfer: the NRSC's memo lines for it come to at least the transfer, per account (so the transfer is accounted for by other people's gifts)
NFX = [x for x in nr_files if x[0].stem == '2014360'][0]
par_ = [[x.strip('"') for x in r] for r in NFX[1] if r[0][:4] in ('SA12', 'SA17') and len(r) > 25 and r[25] == SCOTT_JFC and r[19] == '20260828']
kid_ = [[x.strip('"') for x in r] for r in NFX[1] if r[0][:4] in ('SA12', 'SA17') and len(r) > 3 and r[3] in {p[2] for p in par_}]
fact('fund_transfer_memo_cover', 'yes' if all(sum(Decimal(k[20]) for k in kid_ if k[3] == p[2]) >= Decimal(p[20]) for p in par_) else 'no',
     'NRSC filing 2014360: per account, the memo lines under the fund transfer sum to at least the transfer')

# ================= 13. v7 (Nvidia's side, counted the same way): the measurement in special/huang-hearings/nvidia-side-20261130 (N), read by script.
# Rule identical to Anthropic's (employer or occupation names the company; the members' campaign, joint and leadership committees, latest report
# versions, net of refunds; plus ActBlue/WinRed earmarks no committee report lists and 48-hour notices no report covers). N's control reproduces every
# Anthropic figure with the same code. Rows used are copied here with their filing pointers; city and ZIP left out (no addresses in a table).
NS = HERE.parent / 'nvidia-side-20261130'
bym = {r['member']: r for r in rd(NS / 'tables/by_member.tsv')}
wt('nvidia_side_by_member.tsv', [bym['scott'], bym['warren']], list(bym['scott'].keys()))
gcols = ['member', 'committee_id', 'committee', 'committee_kind', 'giver', 'employer', 'occupation', 'state', 'date', 'amount', 'filing', 'line_no', 'tran', 'kind', 'source', 'note']
gn = [{k: r[k] for k in gcols} for r in rd(NS / 'tables/gifts_nvidia.tsv') if r['member'] in ('scott', 'warren')]
wt('nvidia_side_gifts.tsv', gn, gcols)
ecols = ['member', 'cycle_table', 'committee_id', 'earmarked_for', 'giver', 'employer', 'occupation', 'state', 'date', 'amount', 'tp', 'memo_cd', 'file_num', 'tran_id', 'sub_id', 'kind']
ge = [{k: r[k] for k in ecols} for r in rd(NS / 'tables/gifts_nvidia_2020_2024.tsv') if r['member'] in ('scott', 'warren')]
# v10 (brief r6 B2): spelling and refunds, measurement N/spelling-v2 (read by script). Lines first filed 'Nvidia' and amended to a misspelling count under
# the first-filed rule (R11); misspelt 2020-21 lines ('NUIDIA CORP') count; every refund the committee reports to a counted giver is netted (R38).
SV2 = NS / 'spelling-v2'
bym2 = {r['member']: r for r in rd(SV2 / 'by_member_v2.tsv')}
for r in rd(SV2 / 'new_lines.tsv'):
    if r['member'] not in ('scott', 'warren'):
        continue
    if r['period'] == '2025-26':
        assert r['committee_id'] == 'C00500843' and 'files employer \'Nvidia\'' in r['first_filed'], r
        gn.append({'member': r['member'], 'committee_id': r['committee_id'], 'committee': 'WARREN FOR SENATE, INC.', 'committee_kind': 'campaign committee',
                   'giver': r['giver'], 'employer': r['employer_as_filed'], 'occupation': r['occupation'], 'state': r['state'], 'date': r['date'], 'amount': r['amount'],
                   'filing': r['filing'], 'line_no': r['line_no'], 'tran': r['tran'], 'kind': 'counted', 'source': 'committee report',
                   'note': 'v10 spelling-v2, first-filed rule R11: ' + r['first_filed']})
    else:
        ge.append({'member': r['member'], 'cycle_table': r['period'].split('table ')[1].rstrip(')'), 'committee_id': r['committee_id'], 'earmarked_for': '',
                   'giver': r['giver'], 'employer': r['employer_as_filed'], 'occupation': r['occupation'], 'state': r['state'], 'date': r['date'], 'amount': r['amount'],
                   'tp': '', 'memo_cd': '', 'file_num': r['filing'], 'tran_id': r['tran'], 'sub_id': r['source'].split('sub_id ')[1].rstrip(')'), 'kind': 'counted'})
for r in rd(SV2 / 'refunds.tsv'):
    if r['company'] != 'nvidia' or r['member'] not in ('scott', 'warren'):
        continue
    assert r['period'] == '2020-24' and r['nets'].startswith('netted'), r
    assert any(g['member'] == r['member'] and g['date'] == r['gift_date'] and Decimal(g['amount']) == Decimal(r['gift_amount']) and g['kind'] == 'counted' for g in ge), r
    ge.append({'member': r['member'], 'cycle_table': '2024', 'committee_id': r['committee_id'], 'earmarked_for': '', 'giver': r['payee'], 'employer': r['gift_employer'],
               'occupation': '', 'state': '', 'date': r['refund_date'], 'amount': f"-{Decimal(r['refund_amount']):.2f}", 'tp': '22Y', 'memo_cd': '', 'file_num': r['filing'],
               'tran_id': r['tran'], 'sub_id': '', 'kind': 'counted (refund of the gift of ' + r['gift_date'] + ')'})
wt('nvidia_side_2020_2024.tsv', ge, ecols)
wt('nvidia_side_gifts.tsv', gn, gcols)
anth_ctl = {r['member']: r for r in rd(NS / 'tables/control_anthropic.tsv')}
for who in ('scott', 'warren'):
    cr = [g for g in gn if g['member'] == who and g['kind'].startswith('counted')]
    own = [g for g in cr if g['kind'] == 'counted']
    cnd = [g for g in cr if g['kind'] == 'counted (conduit)']
    ppl = lambda rr: {re.sub(r'\s+', ' ', g['giver'].upper()) for g in rr}
    usd_ = sum(Decimal(g['amount']) for g in cr)
    b_ = bym[who]
    # recomputed from the copied rows; must equal N's summary table
    b2 = bym2[who]   # v10: must equal the spelling-v2 corrected figures
    assert f'{usd_:.2f}' == b2['p2526_corrected'] and len(ppl(cr)) == int(b2['p2526_people']) and len(cr) == int(b2['p2526_gifts']), (who, usd_)
    assert f"{sum(Decimal(g['amount']) for g in own):.2f}" == b2['p2526_from_committee_reports'] and f"{sum(Decimal(g['amount']) for g in cnd):.2f}" == b2['p2526_conduit_only']
    assert not [g for g in cr if g['kind'] == 'counted (notice)']
    fact(f'nv7_{who}_usd', f'{usd_:.2f}', f'tables/nvidia_side_gifts.tsv member {who}, kind counted*; = N tables/by_member.tsv')
    fact(f'nv7_{who}_people', len(ppl(cr)), f'tables/nvidia_side_gifts.tsv member {who} (people by name as filed)')
    fact(f'nv7_{who}_gifts', len(cr), f'tables/nvidia_side_gifts.tsv member {who}')
    fact(f'nv7_{who}_own_usd', f"{sum(Decimal(g['amount']) for g in own):.2f}", f'tables/nvidia_side_gifts.tsv member {who}, kind counted (on the committee’s own reports)')
    fact(f'nv7_{who}_own_people', len(ppl(own)), f'tables/nvidia_side_gifts.tsv member {who}, kind counted')
    fact(f'nv7_{who}_own_gifts', len(own), f'tables/nvidia_side_gifts.tsv member {who}, kind counted')
    fact(f'nv7_{who}_conduit_usd', f"{sum(Decimal(g['amount']) for g in cnd):.2f}", f'tables/nvidia_side_gifts.tsv member {who}, kind counted (conduit)')
    fact(f'nv7_{who}_conduit_gifts', len(cnd), f'tables/nvidia_side_gifts.tsv member {who}, kind counted (conduit)')
    fact(f'nv7_{who}_conduit_new_people', len(ppl(cnd) - ppl(own)), f'tables/nvidia_side_gifts.tsv member {who}: conduit-only givers not on the committee’s reports')
    fact(f'nv7_{who}_conduits', '; '.join(sorted({re.search(r'conduit (\w+)', g['source']).group(1) for g in cnd})), f'tables/nvidia_side_gifts.tsv member {who} source')
    fact(f'nv7_{who}_first', min(g['date'] for g in cr), f'tables/nvidia_side_gifts.tsv member {who}')
    fact(f'nv7_{who}_last', max(g['date'] for g in cr), f'tables/nvidia_side_gifts.tsv member {who}')
    fact(f'nv7_{who}_largest', f"{max(Decimal(g['amount']) for g in cr):.2f}", f'tables/nvidia_side_gifts.tsv member {who}')
    fact(f'nv7_{who}_recipients', '; '.join(sorted({g['committee'] for g in cr})), f'tables/nvidia_side_gifts.tsv member {who}')
    # N's Anthropic control with the same code equals what this set counts from the filings (Scott $75,000 / 9 / 9; Warren 0)
    assert anth_ctl[who]['result'] == 'PASS' and Decimal(anth_ctl[who]['recomputed_usd']) == Decimal(facts[f'{who}_usd'][0]), (who, anth_ctl[who])
    fact(f'nv7_{who}_anth_same_code', anth_ctl[who]['recomputed_usd'], f'N tables/control_anthropic.tsv {who} (same code, employer word Anthropic, conduits included)')
    # earlier years, kept apart
    ec = [g for g in ge if g['member'] == who and g['kind'].startswith('counted')]
    fact(f'nv7_{who}_early_usd', f"{sum(Decimal(g['amount']) for g in ec):.2f}", f'tables/nvidia_side_2020_2024.tsv member {who}, kind counted*')
    fact(f'nv7_{who}_early_people', len({g['giver'].upper() for g in ec}), f'tables/nvidia_side_2020_2024.tsv member {who}')
    fact(f'nv7_{who}_early_first', min((g['date'] for g in ec), default=''), f'tables/nvidia_side_2020_2024.tsv member {who}')
    fact(f'nv7_{who}_early_last', max((g['date'] for g in ec), default=''), f'tables/nvidia_side_2020_2024.tsv member {who}')
    assert f"{sum(Decimal(g['amount']) for g in ec):.2f}" == b2['p2020_24_corrected'] and len({g['giver'].upper() for g in ec}) == int(b2['p2020_24_people']), (who, sum(Decimal(g['amount']) for g in ec))
    _rf = [g for g in ec if g['kind'].startswith('counted (refund')]
    fact(f'nv7_{who}_early_refund_usd', f"{-sum(Decimal(g['amount']) for g in _rf):.2f}", f'tables/nvidia_side_2020_2024.tsv member {who}, refund rows (N spelling-v2 refunds.tsv)')
    fact(f'nv7_{who}_early_refund_n', len(_rf), f'tables/nvidia_side_2020_2024.tsv member {who}, refund rows')
    _ff = [g for g in cr if 'first-filed rule' in g['note']]
    fact(f'nv7_{who}_firstfiled_n', len(_ff), f'tables/nvidia_side_gifts.tsv member {who}: lines counted by the first-filed rule (original report files Nvidia; amendments misspell it)')
    fact(f'nv7_{who}_firstfiled_usd', f"{sum(Decimal(g['amount']) for g in _ff):.2f}", f'tables/nvidia_side_gifts.tsv member {who}: first-filed-rule lines')
    fact(f'nv7_{who}_trade_pacs_usd', b_['trade_pacs_listing_nvidia_usd'], 'N tables/by_member.tsv trade_pacs_listing_nvidia_usd (SIA, ITI, TechNet PACs, their own reports)')
# the conduits' reports read (N raw/ headers: '#', 'conduit', filer, file, form, from, through, ...)
_ch = [l.split('\t') for f_ in sorted((NS / 'raw').glob('*.tsv')) for l in [f_.open(encoding='latin-1').readline()] if l.startswith('#\tconduit')]
assert len(_ch) == 21, len(_ch)
fact('nv7_conduit_through', max(f'{h[6][:4]}-{h[6][4:6]}-{h[6][6:8]}' for h in _ch), 'N raw/ conduit report headers (ActBlue and WinRed reports in force)')
fact('nv7_conduit_reports', len(_ch), 'N raw/ conduit report headers')
# Anthropic in the earlier years: the same lake extracts (N lake/, 2020-2024) hold no line naming Anthropic as employer or occupation for either member's committees;
# control: the same reading sees Nvidia lines there and Anthropic lines in the 2026 extract
SW_IDS = {'C00540302', 'C00776526', 'C00827519', 'C00495887', 'C00500843', 'C00916700', 'C00912543'}
def _lake(kind, yr):
    rr_ = rd(NS / f'lake/{kind}_{yr}.tsv')
    return [r for r in rr_ if r['cmte_id'] in SW_IDS or any(i in ((r.get('memo_text') or '') + (r.get('other_id') or '')) for i in SW_IDS)]
_ew = lambda r, rx: re.search(rx, (r.get('employer') or '') + ' ' + (r.get('occupation') or ''), re.I)
early_anth = sum(1 for yr in (2020, 2022, 2024) for k in ('own', 'conduit') for r in _lake(k, yr) if _ew(r, r'\bANTHROPIC\b'))
early_nv_seen = sum(1 for yr in (2020, 2022, 2024) for k in ('own', 'conduit') for r in _lake(k, yr) if _ew(r, r'\bNVIDIA\b'))
anth26_seen = sum(1 for k in ('own', 'conduit') for r in rd(NS / f'lake/{k}_2026.tsv') if _ew(r, r'\bANTHROPIC\b'))
assert early_nv_seen > 0 and anth26_seen > 0, (early_nv_seen, anth26_seen)
fact('anth_early_lines_sw', early_anth, 'N lake/own_ and conduit_ 2020-2024 extracts, Scott’s and Warren’s committees: lines naming Anthropic (whole word)')
fact('anth_early_ctl_nvidia_seen', early_nv_seen, 'control: the same reading sees Nvidia lines for their committees in 2020-2024')
fact('anth_early_ctl_2026_seen', anth26_seen, 'control: the same reading sees Anthropic lines in the 2026 extract')
# Nvidia's own PAC: its registration (Form 1) and its one report on file (Q3 2026), copied into pages/
f1 = [r for r in fec_records(P / 'nvpac-form1-2009877.fec') if r[0].startswith('F1')][0]
assert f1[1] == 'C00960070' and 'NVIDIA' in f1[3].upper()
fact('nvpac_name', f1[3].replace('Political Action Committee', 'PAC').replace(' (NVPAC)', ''), 'pages/nvpac-form1-2009877.fec F1N committee name')
assert re.fullmatch(r'2026\d{4}', f1[14])
fact('nvpac_registered', f'{f1[14][:4]}-{f1[14][4:6]}-{f1[14][6:]}', 'pages/nvpac-form1-2009877.fec F1N date')
q3 = fec_records(P / 'nvpac-q3-2022059.fec')
h3 = [r for r in q3 if r[0].startswith('F3X')][0]
assert re.fullmatch(r'2026\d{4}', h3[13]) and re.fullmatch(r'2026\d{4}', h3[14]) and h3[9] == 'Q3'
fact('nvpac_report_from', f'{h3[13][:4]}-{h3[13][4:6]}-{h3[13][6:]}', 'pages/nvpac-q3-2022059.fec F3XN coverage from')
fact('nvpac_report_to', f'{h3[14][:4]}-{h3[14][4:6]}-{h3[14][6:]}', 'pages/nvpac-q3-2022059.fec F3XN coverage through')
gifts_out = [r for r in q3 if r[0][:4] in ('SB21', 'SB22', 'SB23', 'SB24', 'SB25', 'SB26', 'SB27', 'SB28', 'SB29') and r[0][:4] != 'SB21']
assert sum(1 for r in q3 if r[0].startswith('SB')) > 0   # control: the report has schedule B lines, so a gift line could be seen
fact('nvpac_gifts_n', len(gifts_out), 'pages/nvpac-q3-2022059.fec: schedule B lines other than operating expenses (SB21)')
fact('nvpac_sb_lines', sum(1 for r in q3 if r[0].startswith('SB')), 'pages/nvpac-q3-2022059.fec: all schedule B lines (control)')

# ================= 14. v8 (brief B and D): lobbyists' gifts for both companies, one rule (special/huang-hearings/lobbyists-both-20261130, LB), read by script.
# A gift counts for a company when the giver is a lobbyist at, or the PAC of, a firm registered to lobby for that company on the gift's date, to one of the
# member's own committees; split named (on the firm's filing for that client that quarter) / other lobbyist at the firm / the firm's PAC; read from the
# lobbyists' own contribution reports (LD-203, Jan. 2023 to June 2026) or, where none matches, the receiving committee's FEC report (through Sept. 30, 2026 here).
LB = HERE.parent / 'lobbyists-both-20261130'
lbm = {r['member']: r for r in rd(LB / 'tables/by_member.tsv')}
wt('lobbyists_by_member.tsv', [lbm['scott'], lbm['warren']], list(lbm['scott'].keys()))
lbg_all = rd(LB / 'tables/gifts.tsv')
lbcols = list(lbg_all[0].keys())
lbg = [r for r in lbg_all if r['member'] in ('scott', 'warren')]
assert not any(re.search(r'\d+ [A-Z][A-Z]+ (ST|AVE|RD|DR|LN)\b', ' '.join(r.values())) for r in lbg)   # no addresses copied
wt('lobbyist_gifts.tsv', lbg, lbcols)
# v9: the corrected measurement (v2 schema): counted yes/no; item_class; on_lobbyist_report; gift_date by rule R199 (a PAC's gift by the PAC's own report)
FIRMPAC = lambda g: g['item_class'] == 'firm PAC contribution'
LBK = {'named': lambda g: not FIRMPAC(g) and g['named_for_client_that_quarter'] == 'yes',
       'other': lambda g: not FIRMPAC(g) and g['named_for_client_that_quarter'] != 'yes',
       'firmpac': FIRMPAC}
for who in ('scott', 'warren'):
    for side in ('anthropic', 'nvidia'):
        cg = [g for g in lbg if g['member'] == who and g['client_side'] == side and g['counted'] == 'yes']
        tot = sum(Decimal(g['amount']) for g in cg)
        b_ = lbm[who]
        assert f'{tot:.2f}' == b_[f'{side}_total_usd'] and len(cg) == int(b_[f'{side}_total_gifts']), (who, side, tot)
        for k, fn in LBK.items():
            v = sum(Decimal(g['amount']) for g in cg if fn(g))
            assert f'{v:.2f}' == b_[f'{side}_{k}_usd'], (who, side, k, v)
            fact(f'lb_{who}_{side}_{k}_usd', f'{v:.2f}', f'tables/lobbyist_gifts.tsv member {who}, {side}, counted, {k}; = LB tables/by_member.tsv')
        cmo = [g for g in cg if g['on_lobbyist_report'] != 'yes']
        ld = [g for g in cg if g['on_lobbyist_report'] == 'yes']
        assert f"{sum(Decimal(g['amount']) for g in ld):.2f}" == b_[f'{side}_lobbyist_reports_basis_usd'] and f"{sum(Decimal(g['amount']) for g in cmo):.2f}" == b_[f'{side}_committee_reports_only_usd']
        f24 = [g for g in cg if g['from_2024'] == 'yes']
        assert f"{sum(Decimal(g['amount']) for g in f24):.2f}" == b_[f'{side}_from2024_total_usd']
        assert f"{sum(Decimal(g['amount']) for g in f24 if g['on_lobbyist_report'] == 'yes'):.2f}" == b_[f'{side}_from2024_lobbyist_reports_basis_usd']
        assert Decimal(b_[f'{side}_in_doubt_usd']) == 0
        fact(f'lb_{who}_{side}_usd', f'{tot:.2f}', f'tables/lobbyist_gifts.tsv member {who}, {side}, counted; = LB tables/by_member.tsv')
        fact(f'lb_{who}_{side}_gifts', len(cg), f'tables/lobbyist_gifts.tsv member {who}, {side}, counted')
        fact(f'lb_{who}_{side}_ld203_usd', f"{sum(Decimal(g['amount']) for g in ld):.2f}", 'counted gifts on the lobbyists’ own reports (LD-203, through June 30, 2026) = LB lobbyist_reports_basis_usd')
        fact(f'lb_{who}_{side}_cmte_only_usd', f"{sum(Decimal(g['amount']) for g in cmo):.2f}", 'counted gifts on the committees’ reports only (LD-203 for July-Dec. 2026 due Jan. 30, 2027)')
        fact(f'lb_{who}_{side}_from2024_usd', b_[f'{side}_from2024_total_usd'], 'LB by_member.tsv from2024_total_usd (with the committees’ reports, from Jan. 2024)')
        fact(f'lb_{who}_{side}_from2024_ld203_usd', b_[f'{side}_from2024_lobbyist_reports_basis_usd'], 'LB by_member.tsv from2024_lobbyist_reports_basis_usd (the lobbyists’ own reports alone, from Jan. 2024)')
        # v10 (r6 read_n b6, read_s): the gifts on no lobbyist's report yet, split lobbyists / firm PAC; the firm PAC's is also on the PAC's own report
        fact(f'lb_{who}_{side}_cmte_only_n', len(cmo), 'counted gifts on no lobbyist’s report (LD-203) yet')
        fact(f'lb_{who}_{side}_cmte_only_lobbyist_usd', f"{sum(Decimal(g['amount']) for g in cmo if not FIRMPAC(g)):.2f}", 'counted lobbyists’ gifts on no LD-203 yet (only on the committees’ reports)')
        fact(f'lb_{who}_{side}_cmte_only_lobbyist_n', sum(1 for g in cmo if not FIRMPAC(g)), 'counted lobbyists’ gifts on no LD-203 yet')
        fact(f'lb_{who}_{side}_cmte_only_firmpac_usd', f"{sum(Decimal(g['amount']) for g in cmo if FIRMPAC(g)):.2f}", 'counted firm-PAC gifts on no LD-203 (on the PAC’s own FEC report and the receiving committee’s)')
        assert all(g['pac_filing'] for g in cmo if FIRMPAC(g))
        if cmo:
            fact(f'lb_{who}_{side}_cmte_only_first', min(g['gift_date'] for g in cmo), 'tables/lobbyist_gifts.tsv gift_date (rule R199)')
            fact(f'lb_{who}_{side}_cmte_only_last', max(g['gift_date'] for g in cmo), 'tables/lobbyist_gifts.tsv gift_date (rule R199)')
        if cg:
            fact(f'lb_{who}_{side}_first', min(g['gift_date'] for g in cg), 'tables/lobbyist_gifts.tsv gift_date (rule R199)')
# the firm PAC's gift to Scott, dated by the PAC's own report (v2, rule R199)
_fp = [g for g in lbg if g['member'] == 'scott' and g['counted'] == 'yes' and FIRMPAC(g)]
assert len(_fp) == 1 and _fp[0]['gift_date'] == _fp[0]['pac_report_date'] and _fp[0]['gift_date_basis'].startswith("PAC's own report")
fact('lb_scott_firmpac_date', _fp[0]['pac_report_date'], f"LB gifts.tsv pac_report_date (PAC's own report, filing {_fp[0]['pac_filing']}); the receiving PAC booked it {_fp[0]['committee_date']}")
fact('lb_scott_firmpac_cmte_date', _fp[0]['committee_date'], 'LB gifts.tsv committee_date')
# coverage, one rule for all: every report and 48-hour notice on file, per committee (LB tables/coverage.tsv)
lbcov = [r for r in rd(LB / 'tables/coverage.tsv') if r['member'] in ('scott', 'warren')]
wt('lobbyist_coverage.tsv', lbcov, list(lbcov[0].keys()))
for who in ('scott', 'warren'):
    ce = sorted(r['coverage_end'] for r in lbcov if r['member'] == who)
    assert all(r['files_missing'] in ('-', '0', '') for r in lbcov if r['member'] == who)
    fact(f'lb_{who}_cov_first', ce[0], f'LB tables/coverage.tsv: earliest coverage_end of {who}’s committees')
    fact(f'lb_{who}_cov_last', ce[-1], f'LB tables/coverage.tsv: latest coverage_end of {who}’s committees')
    fact(f'lb_{who}_cov_n', len(ce), f'LB tables/coverage.tsv: {who}’s committees read')
# every counted line with an e-filing pointer, re-read on the committee's own report: name, date and amount (a bulk-file pointer is listed, not re-read)
conf = []
for g in lbg:
    if g['counted'] != 'yes':
        continue
    m_ = re.match(r'file (\d+) line (\d+) \((SA\w+)[^)]*\) (C\d{8}) ', g['fec_filing_and_line'])
    if not m_:
        conf.append({'member': g['member'], 'giver': g['giver'], 'side': g['client_side'], 'amount': g['amount'], 'date': g['committee_date'], 'file': '', 'line': '',
                     'as_filed': '', 'result': 'bulk-file pointer: ' + g['fec_filing_and_line'][:80]})
        continue
    fno, lno, sch, cid = m_.groups()
    fp = FIL / cid / f'{fno}.fec'
    if not fp.exists():
        fp = P / f'fec-{cid}-{fno}.fec'
    q = [x.strip('"') for x in fp.read_text(encoding='latin-1').split('\n')[int(lno) - 1].split('\x1c')]
    nm = q[6] if q[5] in ('PAC', 'ORG', 'CCM', 'PTY') else f'{q[7]}, {q[8]}' + (f' {q[9]}' if q[9] else '')
    dt = f'{q[19][:4]}-{q[19][4:6]}-{q[19][6:]}'
    sur = g['fec_filing_and_line'].split(f'{cid} ', 1)[1].split(',')[0].split(' (')[0]
    ok = q[0] == sch and q[1] == cid and Decimal(q[20]) == Decimal(g['amount']) and dt == g['committee_date'] and nm.upper().startswith(sur.upper()[:12])
    conf.append({'member': g['member'], 'giver': g['giver'], 'side': g['client_side'], 'amount': g['amount'], 'date': g['committee_date'], 'file': fno, 'line': lno,
                 'as_filed': f'{q[0]} {nm} | employer {q[23] if len(q) > 23 else ""} | occupation {q[24] if len(q) > 24 else ""}', 'result': 'confirmed' if ok else 'MISMATCH'})
wt('lobbyist_lines_confirmed.tsv', conf, ['member', 'giver', 'side', 'amount', 'date', 'file', 'line', 'as_filed', 'result'])
assert not [c_ for c_ in conf if c_['result'] == 'MISMATCH'], [c_ for c_ in conf if c_['result'] == 'MISMATCH']
top3 = sorted((c_ for c_ in conf if c_['member'] == 'scott'), key=lambda c_: -Decimal(c_['amount']))[:3]
assert all(c_['result'] == 'confirmed' for c_ in top3), top3
fact('lb_lines_confirmed', sum(1 for c_ in conf if c_['result'] == 'confirmed'), 'tables/lobbyist_lines_confirmed.tsv (re-read on the committee’s own e-filing)')
fact('lb_lines_bulk', sum(1 for c_ in conf if c_['result'].startswith('bulk')), 'tables/lobbyist_lines_confirmed.tsv (bulk-file pointer only)')
# the Nvidia-side lines on the same Victory Fund report as the nine's $75,000 (filing 2026545)
onq3 = [g for g in lbg if g['member'] == 'scott' and g['client_side'] == 'nvidia' and g['counted'] == 'yes' and g['fec_filing_and_line'].startswith('file 2026545 ')]
fact('lb_scott_nvidia_on_fund_q3_usd', f"{sum(Decimal(g['amount']) for g in onq3):.2f}", 'tables/lobbyist_gifts.tsv: counted Nvidia-side lines in filing 2026545')
fact('lb_scott_nvidia_on_fund_q3_n', len(onq3), 'tables/lobbyist_gifts.tsv: counted Nvidia-side lines in filing 2026545')
# v9: the lines' own dates and the fund's report period (for the "same fund, same quarter" sentence)
fact('lb_scott_nvidia_on_fund_q3_first', min(g['gift_date'] for g in onq3), 'tables/lobbyist_gifts.tsv gift_date, filing 2026545 lines')
fact('lb_scott_nvidia_on_fund_q3_last', max(g['gift_date'] for g in onq3), 'tables/lobbyist_gifts.tsv gift_date, filing 2026545 lines')
_fq = [r for r in lbcov if r['committee_id'] == SCOTT_JFC][0]['last_report']
_m = re.search(r'file 2026545 \((\d{4}-\d\d-\d\d) to (\d{4}-\d\d-\d\d)', _fq)
assert _m, _fq
fact('fund_q3_from', _m.group(1), 'LB tables/coverage.tsv last_report of C00776526 (filing 2026545)')
fact('fund_q3_to', _m.group(2), 'LB tables/coverage.tsv last_report of C00776526 (filing 2026545)')
# the dates covered, as LB states them (asserted on its v2 summary text, written by script)
_lbs = re.sub(r'\s+', ' ', (LB / 'READ_SUMMARY.txt').read_text(encoding='utf-8'))
# v11: the v3 summary no longer repeats the dates covered; they are recomputed from the line table (LD-203 items dated 2023 through the mid-year 2026 reports)
_ldd = [g['ld203_date'] for g in lbg_all if g.get('ld203_date') and g['on_lobbyist_report'] == 'yes']
assert ('from Jan. 1, 2023 (coverage.tsv); LD-203s filed to the mid-year 2026 reports' in _lbs and 'LD-203s for July-Dec. 2026 (due Jan. 30, 2027)' in _lbs) or \
    ('TOTALS BY MEMBER, v3' in _lbs and '(b) from 2023' in _lbs and min(_ldd) >= '2023-01-01' and max(_ldd) <= '2026-06-30'), (min(_ldd), max(_ldd))
fact('lb_ld203_from', '2023-01-01', 'LB READ_SUMMARY.txt: LD-203s filed Jan. 2023 to the mid-year 2026 reports')
fact('lb_ld203_through', '2026-06-30', 'LB READ_SUMMARY.txt')
# brief D: the members' Nvidia figures under the shared keys are the like-for-like ones (conduits included), so a set comparing keys shows no false difference
for who in ('scott', 'warren'):
    for k in ('usd', 'people', 'gifts'):
        fact(f'nv_{who}_{k}', facts[f'nv7_{who}_{k}'][0], f'= nv7_{who}_{k} (v8: like-for-like, conduits included; the committees’ own reports alone: nvown_{who}_{k})')
# pair summary (read by the combined set): the like-for-like Nvidia figures and the lobbyists' figures beside each member's row
for r in ps:
    k = r['key']
    r['nvidia_employer_usd'] = facts[f'nv7_{k}_usd'][0]
    r['nvidia_employer_people'] = facts[f'nv7_{k}_people'][0]
    r['nvidia_employer_gifts'] = facts[f'nv7_{k}_gifts'][0]
    # v10 (spelling-v2): the committees' own reports apart from the conduits, the earlier years net of refunds, and the first-filed lines
    r['nvidia_employer_own_reports_usd'] = facts[f'nv7_{k}_own_usd'][0]
    r['nvidia_employer_conduit_only_usd'] = facts[f'nv7_{k}_conduit_usd'][0]
    r['nvidia_employer_2020_2024_usd'] = facts[f'nv7_{k}_early_usd'][0]
    r['nvidia_employer_2020_2024_refunds_netted_usd'] = facts[f'nv7_{k}_early_refund_usd'][0]
    r['nvidia_employer_first_filed_lines'] = facts[f'nv7_{k}_firstfiled_n'][0]
    r['nvidia_employer_basis'] = 'nvidia-side-20261130 with spelling-v2 (by_member_v2.tsv: new spelling list, first-filed rule R11, refunds netted)'
    for side in ('anthropic', 'nvidia'):
        for part in ('usd', 'named_usd', 'other_usd', 'firmpac_usd', 'ld203_usd', 'cmte_only_usd', 'from2024_usd', 'from2024_ld203_usd'):
            r[f'lobbyists_{side}_firms_{part}'] = facts[f'lb_{k}_{side}_{part}'][0]
    for side in ('anthropic', 'nvidia'):
        for part in ('cmte_only_lobbyist_usd', 'cmte_only_firmpac_usd'):
            r[f'lobbyists_{side}_firms_{part}'] = facts[f'lb_{k}_{side}_{part}'][0]
    r['lobbyists_own_reports_only_note'] = 'ld203_usd = the lobbyists’ own reports alone (from Jan. 2023); from2024_ld203_usd = the same from Jan. 2024; usd = with the committees’ reports (from Jan. 2023)'
    r['lobbyists_coverage'] = f"committees’ reports and 48-hour notices on file as of Nov. 30, 2026, through {facts[f'lb_{k}_cov_first'][0]}" + (f" to {facts[f'lb_{k}_cov_last'][0]}" if facts[f'lb_{k}_cov_first'][0] != facts[f'lb_{k}_cov_last'][0] else '') + ' by committee (LB tables/coverage.tsv); LD-203s Jan. 2023-June 2026'
    r['lobbyists_basis'] = 'measurement v2: special/huang-hearings/lobbyists-both-20261130 (tables/by_member.tsv, gifts.tsv, coverage.tsv)'
wt('pair_summary.tsv', ps, list(ps[0].keys()))

# ================= 15. v9 (reader round 5): trade-group PACs (Nvidia-side measurement N: tables/pac_gifts.tsv, pac_reports_read.tsv), read by script
_NS = HERE.parent / 'nvidia-side-20261130/tables'
_tg = {'C00613521': 'Semiconductor Industry Association', 'C00419036': 'ITI', 'C00328369': 'TechNet'}
_pg = rd(_NS / 'pac_gifts.tsv')
_pr = [r for r in rd(_NS / 'pac_reports_read.tsv') if r['pac_id'] in _tg]
assert {r['pac_id'] for r in _pr} == set(_tg)
_sw = [g for g in _pg if g['pac_id'] in _tg and g['member'] in ('scott', 'warren')]
_ctl = [g for g in _pg if g['pac_id'] in _tg and g['member'] not in ('scott', 'warren')]
assert _ctl, 'control: the same read finds the trade-group gifts to other leaders (Mast, Meeks)'
fact('tg_scott_warren_gifts', len(_sw), 'N tables/pac_gifts.tsv: SIA, ITI, TechNet PAC lines to Scott’s or Warren’s committees')
fact('tg_control_other_gifts', len(_ctl), 'N tables/pac_gifts.tsv: the same PACs’ lines to the other leaders (control: the read finds gifts)')
fact('tg_reports_n', len(_pr), 'N tables/pac_reports_read.tsv: reports read of the three PACs')
_f = min(r['cov_from'] for r in _pr); _t = min(max(r['cov_through'] for r in _pr if r['pac_id'] == k) for k in _tg)
fact('tg_from', f'{_f[:4]}-{_f[4:6]}-{_f[6:]}', 'N tables/pac_reports_read.tsv: earliest coverage start')
fact('tg_through', f'{_t[:4]}-{_t[4:6]}-{_t[6:]}', 'N tables/pac_reports_read.tsv: the earliest of the three PACs’ last coverage end')
# employer source rule (brief r5 C): tables/employer_source_summary.tsv, written by tools/employer_sources.py
_es = {r['side']: r for r in rd(T / 'employer_source_summary.tsv')}
for side in ('anthropic', 'nvidia'):
    fact(f'es_{side}_both', _es[side]['gifts_in_both_sources'], 'tables/employer_source_summary.tsv (tools/employer_sources.py)')
    fact(f'es_{side}_differ', _es[side]['employer_differs_company'], 'tables/employer_source_summary.tsv (tools/employer_sources.py)')
for r in ps:
    r['trade_group_pacs_to_member'] = facts['tg_scott_warren_gifts'][0]
    r['employer_source_pairs'] = f"{facts['es_anthropic_both'][0]} Anthropic-side and {facts['es_nvidia_both'][0]} Nvidia-side gifts in both a platform's and the committee's report (set-wide); employer differs: {facts['es_anthropic_differ'][0]} / {facts['es_nvidia_differ'][0]}"
wt('pair_summary.tsv', ps, list(ps[0].keys()))

# ================= 16. v10 (brief r6 B1): chip-export bills by the project's rule, measurement special/chip-bills-gap-20261130 (CB), read by script.
# Senate measures of the 22 that were sent to Banking (status file on disk) and that no Anthropic report names: the card's "also in Banking" note.
CB = HERE.parent.parent / 'chip-bills-gap-20261130'
_ROOT = HERE.parents[4]
_ld = [r for r in rd(CB / 'leaders.tsv') if r['leader'] in ('scott', 'warren')]
assert not [r for r in _ld if r['leader'] == 'scott']   # CB: Scott none (borderline only)
_role = {(r['leader'], r['bill']): r['role'].split(' ')[0] for r in _ld}
cbx = []
for r in rd(CB / 'bills.tsv'):
    if r['class'] != 'in' or not r['bill'].startswith('S'):
        continue
    x = ET.parse(_ROOT / r['status_source']).getroot().find('bill')
    acts = [(a.findtext('actionDate'), a.findtext('text') or '') for a in x.findall('actions/item')]
    if not any('Banking, Housing' in t for d, t in acts):
        continue
    ps_ = sorted(d for d, t in acts if t.startswith('Passed Senate'))
    cbx.append({'bill': r['bill'], 'code': r['code'], 'title': r['title'] if len(r['title']) < 80 else '', 'anthropic_reports_family': r['anthropic_reports_family'],
                'nvidia_reports_family': r['nvidia_reports_family'], 'warren_role': _role.get(('warren', r['bill']), ''), 'scott_role': '',
                'passed_senate': ps_[0] if ps_ else '', 'in_this_set_v9': 'yes' if r['code'] in {b['code'] for b in billrows} else 'no', 'status_source': r['status_source']})
wt('chip_bills_banking.tsv', cbx, list(cbx[0].keys()))
_named = {b['code'] for b in billrows if int(b['reports_either']) > 0}
assert {r['code'] for r in cbx if int(r['anthropic_reports_family']) > 0} == _named - {'s5252'}, 'the four chip bills Anthropic reports name (BLADE is not a chip-export bill)'
fact('cb_banking_unnamed', '; '.join(r['bill'] for r in cbx if int(r['anthropic_reports_family']) == 0), 'tables/chip_bills_banking.tsv: Senate chip-export measures sent to Banking that no Anthropic report names (CB bills.tsv)')
fact('cb_warren_n', sum(1 for r in _ld if not r['bill'].startswith('S.Res')), 'CB leaders.tsv: Warren’s chip-export bills (resolutions apart)')
fact('cb_warren_res', '; '.join(r['bill'] for r in _ld if r['bill'].startswith('S.Res')), 'CB leaders.tsv: Warren’s chip-export resolutions')
fact('cb_scott_n', 0, 'CB leaders.tsv: Scott none (borderline only)')

# ================= 17. v11 (brief r7): every committee of the member's own in the 2020-2024 election cycles (committees-v3, CV3), the lobbyists' in-doubt lines,
# and the shared joint committee One Team Senate Majority (tables/shared_jfc_*.tsv, written by tools/shared_jfc.py from the committee's own filings)
CV3 = NS / 'spelling-v2/committees-v3'
_bm3 = {(r['company'], r['member']): r for r in rd(CV3 / 'by_member_v3.tsv')}
_al3 = [r for r in rd(CV3 / 'added_lines.tsv') if r['member'] == 'warren' and r['kind'] in ('counted', 'counted (conduit)')]
_wp = sum(Decimal(r['amount']) for r in _al3)
assert {r['committee_id'] for r in _al3} == {'C00693234'} and f'{_wp:.2f}' == _bm3[('nvidia', 'warren')]['p2020_24_added_committees']
assert Decimal(_bm3[('nvidia', 'warren')]['p2020_24_with_added']) == Decimal(facts['nv7_warren_early_usd'][0]) + _wp
assert all(Decimal(_bm3[(c_, w_)]['p2526_added_committees']) == 0 for c_ in ('anthropic', 'nvidia') for w_ in ('scott', 'warren'))
assert all(Decimal(_bm3[('anthropic', w_)]['p2020_24_with_added']) == 0 for w_ in ('scott', 'warren')) and Decimal(_bm3[('nvidia', 'scott')]['p2020_24_added_committees']) == 0
fact('nv11_warren_pres_usd', f'{_wp:.2f}', 'CV3 added_lines.tsv: Warren for President, Inc. (C00693234), counted lines (committee and ActBlue-only), = by_member_v3')
fact('nv11_warren_pres_lines', len(_al3), 'CV3 added_lines.tsv')
fact('nv11_warren_pres_people', len({r['giver'].upper() for r in _al3}), 'CV3 added_lines.tsv (name as filed)')
fact('nv11_warren_pres_first', min(r['date'] for r in _al3), 'CV3 added_lines.tsv')
fact('nv11_warren_pres_last', max(r['date'] for r in _al3), 'CV3 added_lines.tsv')
fact('nv11_warren_cycles_usd', _bm3[('nvidia', 'warren')]['p2020_24_with_added'], 'CV3 by_member_v3.tsv p2020_24_with_added (Senate campaign net of refunds + presidential campaign)')
fact('nv11_scott_cycles_usd', _bm3[('nvidia', 'scott')]['p2020_24_with_added'], 'CV3 by_member_v3.tsv')
# lobbyists v3: lines in doubt inside a firm's registration on the line's date (a set whose member has one says so on its sources card)
_idb = [r for r in rd(LB / 'tables/in_doubt.tsv') if r['member'] in ('scott', 'warren')]
fact('lb3_in_doubt_inside_registration_sw', sum(1 for r in _idb if r['decision'] == 'in doubt'), 'LB v3 tables/in_doubt.tsv: Scott’s and Warren’s lines in doubt inside a registration (the rest are outside the firm’s registration on the date)')
fact('lb3_in_doubt_outside_registration_sw', sum(1 for r in _idb if r['decision'] != 'in doubt'), 'LB v3 tables/in_doubt.tsv')
# the shared joint committee
_sj = rd(T / 'shared_jfc_context.tsv')
_sp = rd(T / 'shared_jfc_participants.tsv')
_ss = rd(T / 'shared_jfc_scott_shares.tsv')
_sx = rd(T / 'shared_jfc_transfers.tsv')
_nk = lambda n: ((n.split(',')[0].upper().replace('-', ' ').split() or [''])[-1], (n.split(',')[1].split() or [''])[0].upper())
fact('sj_lines', len(_sj), 'tables/shared_jfc_context.tsv (One Team Senate Majority’s own reports)')
fact('sj_usd', f"{sum(Decimal(r['usd']) for r in _sj):.2f}", 'tables/shared_jfc_context.tsv')
fact('sj_people', len({_nk(r['name_as_filed']) for r in _sj}), 'tables/shared_jfc_context.tsv (surname and first name)')
fact('sj_first', min(r['date'] for r in _sj), 'tables/shared_jfc_context.tsv')
fact('sj_last', max(r['date'] for r in _sj), 'tables/shared_jfc_context.tsv')
fact('sj_of_nine', len({_nk(r['name_as_filed']) for r in _sj if r['among_the_nine'] == 'yes'}), 'tables/shared_jfc_context.tsv among_the_nine')
fact('sj_participants', len(_sp), 'tables/shared_jfc_participants.tsv (Form 1 amendment 2010870, Sept. 4, 2026)')
fact('sj_participants_scott', '; '.join(r['participant'] for r in _sp if r['scott_committee']), 'tables/shared_jfc_participants.tsv')
fact('sj_scott_share_memos', sum(1 for r in _ss if r['kind'] == 'share memo'), 'tables/shared_jfc_scott_shares.tsv: share memo lines on Scott’s reports through Sept. 30, 2026')
fact('sj_scott_share_memos_these_givers', 0, 'tools/shared_jfc.py asserts none names one of these givers or Anthropic')
fact('sj_transfers_since_first_usd', f"{sum(Decimal(r['usd']) for r in _sx if r['date'] >= min(x['date'] for x in _sj)):.2f}", 'tables/shared_jfc_transfers.tsv: transfers out dated on or after the first Anthropic line')
fact('sj_transfers_to_scott_since_first', '; '.join(f"{r['date']} {r['usd']} {r['recipient']}" for r in _sx if r['scott_committee'] and r['date'] >= min(x['date'] for x in _sj)), 'tables/shared_jfc_transfers.tsv')
fact('sj_latest_report_with_transfer', max(r['report_period'] for r in _sx), 'tables/shared_jfc_transfers.tsv: latest report listing a transfer (its pre-general report, Oct. 1-14, 2026, lists none)')
assert int(facts['sj_lines'][0]) == 26 and facts['sj_usd'][0] == '487392.55' and int(facts['sj_people'][0]) == 18 and any(r['participant_id'] == 'C00540302' for r in _sp)
for r in ps:
    k = r['key']
    r['nvidia_employer_2020_2024_all_committees_usd'] = facts[f'nv11_{k}_cycles_usd'][0]
    r['nvidia_employer_2020_2024_basis'] = 'committees-v3 by_member_v3.tsv: every committee of the member’s own (Warren: Senate campaign net of a $675 refund + Warren for President, Inc.)'
    r['shared_jfc_context'] = (f"One Team Senate Majority (C00897918, shared by {facts['sj_participants'][0]} committees): {facts['sj_lines'][0]} gifts, ${Decimal(facts['sj_usd'][0]):,.2f}, from {facts['sj_people'][0]} people who list Anthropic, "
                               f"{facts['sj_first'][0]} to {facts['sj_last'][0]}; no share on Scott’s reports through 2026-09-30; not counted (R38)") if k == 'scott' else 'none'
wt('pair_summary.tsv', ps, list(ps[0].keys()))

# ---------------------------------------------------------------- facts
wt('facts.tsv', [{'key': k, 'value': v, 'source': s} for k, (v, s) in facts.items()], ['key', 'value', 'source'])
print(f'tables written: {len(list(T.glob("*.tsv")))}; facts {len(facts)}')
