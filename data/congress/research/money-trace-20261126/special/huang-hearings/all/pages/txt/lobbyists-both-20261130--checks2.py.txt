#!/usr/bin/env python3
"""v2 checks (round 2). PASS/FAIL lines; exit 1 on any FAIL. Runs tools/gifts2.py --plant and tools/combine2.py --plant itself (they write
only to work/plant/ and work/plant2/).  python3 -I tools/checks2.py
Carried from v1 (on the v2 LD-203 table): the independent re-derivation from the raw lda.gov pages, the repository controls, the planted
LD-203 item, near matches, the lake and honoree second routes, the saved-page hashes. New: by_member = rows (all bases); every figure of
READ_SUMMARY.txt recomputed from the rows and every dollar figure in it written by the script (planted wrong figure caught); coverage
re-derived from the FEC listings; dates by rule R199 re-checked against the raw .fec lines; registration test redone on the gift date;
planted refund and planted other-name line found; CHANGES_v2.tsv complete; no street address from a matched line in any output."""
import csv, json, glob, os, re, sys, subprocess, collections, hashlib
O = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = '/home/kevin/code/huang-three-chairmen-ties'
PROJ = '/mnt/data/projects/anthropic/congress/research/money-trace-20261126/filings'
fails = 0
def check(ok, what, detail=''):
    global fails
    print(('PASS ' if ok else 'FAIL ') + what + (f'  [{detail}]' if detail else '')); fails += 0 if ok else 1
T = lambda p: list(csv.DictReader(open(os.path.join(O, p)), delimiter='\t'))
G = T('tables/gifts.tsv'); B = {b['member']: b for b in T('tables/by_member.tsv')}; L = T('tables/gifts_ld203.tsv')
MEM = ['mast', 'meeks', 'crawford', 'himes', 'moolenaar', 'khanna', 'scott', 'warren']
R = json.load(open(os.path.join(O, 'work/roster.json')))
REG = collections.defaultdict(list)
for g in R.values(): REG[g['registrant']].append(g)
def raw(cid, fn, n):
    for p in (f'{PROJ}/{cid}/{fn}.fec', os.path.join(O, 'fec/files', cid, f'{fn}.fec')):
        if os.path.exists(p): return [v.strip().strip('"') for v in open(p, encoding='latin-1').read().replace('\r\n', '\n').split('\n')[int(n) - 1].split('\x1c')]
    return None
# ---------------------------------------------------------------- 1. by_member equals the rows (independent sums, every basis)
def tot(m, s, f): return round(sum(float(g['amount']) for g in G if g['member'] == m and g['client_side'] == s and f(g)), 2)
cnt = lambda g: g['counted'] == 'yes'
kind = lambda g: 'firmpac' if g['item_class'].startswith('firm PAC') else ('named' if g['named_for_client_that_quarter'] == 'yes' else 'other')
bad = []
for m in MEM:
    for s in ('anthropic', 'nvidia'):
        exp = {f'{s}_named_usd': tot(m, s, lambda g: cnt(g) and kind(g) == 'named'), f'{s}_other_usd': tot(m, s, lambda g: cnt(g) and kind(g) == 'other'),
               f'{s}_firmpac_usd': tot(m, s, lambda g: cnt(g) and kind(g) == 'firmpac'), f'{s}_total_usd': tot(m, s, cnt),
               f'{s}_lobbyist_reports_basis_usd': tot(m, s, lambda g: cnt(g) and g['ld203_filing_uuid'] != ''), f'{s}_from2024_total_usd': tot(m, s, lambda g: cnt(g) and g['gift_date'] >= '2024-01-01'),
               f'{s}_from2024_lobbyist_reports_basis_usd': tot(m, s, lambda g: cnt(g) and g['gift_date'] >= '2024-01-01' and g['ld203_filing_uuid'] != ''),
               f'{s}_apart_company_pac_usd': tot(m, s, lambda g: 'company PAC' in g['item_class'] and g['counted'] == 'no')}
        for k, v in exp.items():
            if abs(v - float(B[m][k])) > 0.005: bad.append((m, k, v, B[m][k]))
        if abs(sum(float(B[m][f'{s}_{k}_usd']) for k in ('named', 'other', 'firmpac')) - float(B[m][f'{s}_total_usd'])) > 0.005: bad.append((m, s, 'parts'))
check(not bad, 'by_member.tsv equals an independent sum of gifts.tsv: every member, company, kind and basis (all, LD-203 alone, from 2024, company PAC apart)', str(bad[:4]))
# ---------------------------------------------------------------- 2. READ_SUMMARY.txt: every figure by script and equal to the rows
NUM = T('work/summary_numbers.tsv')
def recompute(recipe):
    p = recipe.split('|')
    if p[0] == 'S':
        ms, s, b, ld, y = p[1].split('+'), p[2], p[3], p[4] == 'ld=1', p[5] == 'y24=1'
        return round(sum(float(g['amount']) for g in G if g['member'] in ms and g['client_side'] == s and cnt(g) and (b == 'all' or kind(g) == b) and (not ld or g['ld203_filing_uuid'])
                         and (not y or g['gift_date'] >= '2024-01-01')), 2)
    if p[0] == 'A':
        ms, s, k = p[1].split('+'), p[2], p[3]
        return round(sum(float(g['amount']) for g in G if g['member'] in ms and g['client_side'] == s and g['shown_apart_as'] in k.split('+')), 2)
    if p[0] == 'R': return [float(g['amount']) for g in G if g['member'] == p[1] and g['giver'] == p[2] and g['gift_date'] == p[3]][0]
    if p[0] == 'Q':     # a dollar figure quoted inside a row's reason cell: it must be in that cell
        cell = ' '.join(g['reason'] for g in G if g['member'] == p[1] and g['giver'] == p[2] and g['gift_date'] == p[3])
        return None if not cell else ('Q', cell)
    if p[0] == 'P': return [float(x['amount']) for x in T('tables/payments_to_givers.tsv') if x['file'] == p[1] and x['line_no'] == p[2]][0]
def summary_ok(text, nums):
    errs = []
    for n in nums:
        v = recompute(n['recipe'])
        if isinstance(v, tuple):
            if n['text'].replace('$', '') not in v[1].replace('$-', '$').replace('$', ''): errs.append(n['recipe'])
        elif v is None or abs(v - float(n['value'])) > 0.005 or n['text'] != (f"${float(n['value']):,.2f}" if '.' in n['text'] else f"${float(n['value']):,.0f}"): errs.append(n['recipe'])
    # every dollar figure in the text, in order, is one the script wrote (rule text figures: none besides "$200", the itemisation threshold)
    found = [x.replace('$-', '$') for x in re.findall(r'\$-?[0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9]{2})?', text) if x != '$200']
    want = [n['text'] for n in nums]
    if found != want: errs.append(f'text figures differ from the script record: {len(found)} vs {len(want)}; first diff ' + str(next(((a, b) for a, b in zip(found, want) if a != b), None)))
    return errs
TXT = open(os.path.join(O, 'READ_SUMMARY.txt')).read()
e = summary_ok(TXT, NUM)
check(not e, f'READ_SUMMARY.txt: all {len(NUM)} dollar figures written by tools/summary2.py and each equals its recomputation from gifts.tsv', str(e[:3]))
planted = TXT.replace('$9,500', '$10,000', 1)
check(planted != TXT and bool(summary_ok(planted, NUM)), 'control: a planted wrong total in the summary text ($10,000 for $9,500) makes the summary check fail')
NUM2 = [dict(n) for n in NUM]; NUM2[0]['value'] = '%.2f' % (float(NUM2[0]['value']) + 1)
check(bool(summary_ok(TXT, NUM2)), 'control: a figure whose recorded value differs from the rows makes the summary check fail')
# 2. an independent re-derivation of the LD-203 basis straight from the saved API pages (no code shared with gifts.py)
F = {}
for fp in glob.glob(os.path.join(O, 'raw/filings/*.json')):
    for f in json.load(open(fp))['results']:
        cn = f['client']['name'].upper()
        side = 'anthropic' if re.search(r'\bANTHROPIC\b', cn) else 'nvidia' if re.search(r'\bNVIDIA\b', cn) else None
        if not side: continue
        x = F.setdefault((f['registrant']['id'], side), dict(eff='9999', term='', q=collections.defaultdict(set)))
        if f['client'].get('effective_date'): x['eff'] = min(x['eff'], f['client']['effective_date'])
        if f.get('termination_date'): x['term'] = max(x['term'], f['termination_date'])
        per = {'first_quarter': 1, 'second_quarter': 2, 'third_quarter': 3, 'fourth_quarter': 4}.get(f['filing_period'])
        if per:
            for a in f.get('lobbying_activities') or []:
                for l in a.get('lobbyists') or []: x['q'][(f['filing_year'], per)].add(l['lobbyist']['id'])
COM = {'mast': ['MAST FOR CONGRESS', 'MAST VICTORY', 'VALOR PAC', 'BRIAN MAST'], 'meeks': ['GREGORY MEEKS', 'GREG MEEKS', 'MEEKS VICTORY', 'BUILD AMERICA PAC'],
       'crawford': ['CRAWFORD FOR CONGRESS', 'CRAWFORD VICTORY', 'RURAL AMERICA COUNTS'], 'himes': ['HIMES', 'BEEPAC'], 'moolenaar': ['MOOLENAAR', 'TULIP PAC'],
       'khanna': ['RO FOR CONGRESS', 'RO KHANNA'], 'scott': ['TIM SCOTT', 'TIMOTHY SCOTT', 'TIMOTHY EUGENE SCOTT', 'TOMORROW IS MEANINGFUL'], 'warren': ['WARREN FOR SENATE', 'ELIZABETH WARREN', 'FIGHT PAC', 'FIGHT AND WIN']}
latest = {}
reps = []
for fp in glob.glob(os.path.join(O, 'raw/ld203/reg*.json')):
    for r in json.load(open(fp))['results']:
        k = (r['registrant']['id'], (r.get('lobbyist') or {}).get('id') if r['filer_type'] == 'lobbyist' else 0, r['filing_year'], r['filing_period'])
        if k not in latest or r['dt_posted'] > latest[k]['dt_posted']: latest[k] = r
tot2 = collections.defaultdict(float); seen = set()
for r in latest.values():
    for it in r['contribution_items'] or []:
        t = (it['payee_name'] + ' ' + it['honoree_name']).upper()
        ms = [m for m, ws in COM.items() if any(re.search(r'\b' + w + r'\b', t) for w in ws)]
        if 'MILLER' in t or not ms: continue
        m = ms[0]; d = it['date']
        if d < '2023-01-01' or it['contribution_type'] != 'feca': continue
        for side in ('anthropic', 'nvidia'):
            x = F.get((r['registrant']['id'], side))
            if not x or not (x['eff'] <= d and (not x['term'] or d <= x['term'][:10])): continue
            key = (r['registrant']['id'], k, m, it['payee_name'].upper(), d, it['amount'])
            if r['filer_type'] == 'organization':
                kind = 'company' if r['registrant']['id'] in (401108320, 401109419) else 'firmpac'
            else:
                y, q = int(d[:4]), (int(d[5:7]) - 1) // 3 + 1
                kind = 'named' if r['lobbyist']['id'] in x['q'].get((y, q), ()) and d >= (x['eff'] if (y, q) == (int(x['eff'][:4]), (int(x['eff'][5:7]) - 1) // 3 + 1) else '0') else 'other'
            dk = (r['registrant']['id'], (r.get('lobbyist') or {}).get('id'), m, it['payee_name'].upper(), d, it['amount'])
            if dk in seen: continue
            seen.add(dk); tot2[(m, side, kind)] += float(it['amount'])
tot1 = collections.defaultdict(float)
for g in L:
    if g['status'] == 'not counted': continue
    k = 'company' if g['company_pac'] == 'yes' else 'firmpac' if g['firm_pac'] == 'yes' else 'named' if g['named_for_client_that_quarter'] == 'yes' else 'other'
    tot1[(g['member'], g['client_side'], k)] += float(g['amount'])
keys = set(tot1) | set(tot2)
bad = [(k, tot1[k], tot2[k]) for k in sorted(keys) if abs(tot1[k] - tot2[k]) > 0.005]
check(not bad, 'LD-203 basis re-derived from the raw pages by a second, independent reading gives the same dollars per member, side and kind (v1 check, on the v2 LD-203 table)', str(bad))
# 3. controls: the repository's figures (README; research/lobbyist_gifts.csv; data/money/rows/lobbyist_gifts.tsv), same window (2024-01-01 to 2026-06-30)
rep = list(csv.DictReader(open(os.path.join(REPO, 'research/lobbyist_gifts.csv'))))
rt = list(csv.DictReader(open(os.path.join(REPO, 'data/money/rows/lobbyist_gifts.tsv')), delimiter='\t'))
mine = [g for g in L if g['status'] == 'counted' and '2024-01-01' <= g['ld203_date'] <= '2026-06-30' and g['member'] in ('mast', 'moolenaar', 'crawford')]
def S(rows, m, s, f=lambda r: True): return round(sum(float(r['amount'] if 'amount' in r else r['amount_usd']) for r in rows if r['member'] == m and (r.get('client_side') or r.get('side')) == s and f(r)), 2)
for m, s, want in (('crawford', 'anthropic', 6000.0), ('crawford', 'nvidia', 1000.0), ('mast', 'nvidia', 13625.0), ('moolenaar', 'nvidia', 2875.0), ('mast', 'anthropic', 0.0), ('moolenaar', 'anthropic', 0.0)):
    check(S(mine, m, s) == want == S(rep, m, s), f'control: {m} {s} ${want:,.0f} (README / research/lobbyist_gifts.csv) reproduced, window 2024 - June 2026', f'mine {S(mine, m, s)}, repo csv {S(rep, m, s)}')
    tr = [r for r in rt if r['unit'] == m and r['side'] == s and r['kind'] == 'lobbyist_total']
    check(tr and abs(float(tr[0]['usd'] or 0) - want) < 0.005, f'control: {m} {s} equals data/money/rows/lobbyist_gifts.tsv total', tr[0]['usd'] if tr else 'none')
for m, s, want in (('crawford', 'anthropic', 3500.0), ('moolenaar', 'nvidia', 2625.0), ('mast', 'nvidia', 1500.0)):
    a = S(mine, m, s, lambda r: r['named_for_client_that_quarter'] == 'yes'); b = S(rep, m, s, lambda r: r['lobbyist_listed'] == 'yes')
    check(a == want == b, f'control: {m} {s} named lobbyists ${want:,.0f} reproduced', f'mine {a}, repo {b}')
ri = {(r['member'], r['date'], '%.2f' % float(r['amount_usd'])) for r in rep if r['side'] in ('anthropic', 'nvidia')}
mi = {(g['member'], g['ld203_date'], g['amount']) for g in mine}
check(ri == mi, 'control: item by item, the repository\'s 22 Anthropic/Nvidia rows = these rows in its window', f'only repo {sorted(ri - mi)}; only here {sorted(mi - ri)}')
extra = [g for g in L if g['status'] == 'counted' and g['member'] in ('mast', 'moolenaar', 'crawford') and g['ld203_date'] < '2024-01-01']
check(all(g['member'] == 'crawford' and g['giver'] == 'LINDSEY LEDWIN' for g in extra), 'difference from the repository outside its window explained: only Ledwin (Tiber Creek) $500 to Crawford, June 30, 2023 (the repository reads from 2024)', str([(g['member'], g['giver'], g['amount']) for g in extra]))
# 5. near matches all read; no honoree of the eight unbound
NF = T('tables/not_found.tsv')
check(all(n['read_as'] != 'UNREAD' for n in NF), f'all {len(NF)} near-match honoree/payee lines read (none is one of the eight)')
# 6. second routes: lake (2023-2025) and honoree search (2026)
lake = {l.split('\t')[0] for l in open(os.path.join(O, 'lake/ld203_lake.tsv'))}
miss = [g for g in L if g['status'] != 'not counted' and g['ld203_date'] < '2025-07-01' and g['ld203_filing_uuid'] not in lake]
check(not miss, 'every counted LD-203 item dated before July 2025 is also in the lake copy (lake.lda_contributions)', str([(g['member'], g['giver'], g['ld203_filing_uuid']) for g in miss][:5]))
ROST = {int(k.split('|')[1]) for k in json.load(open(os.path.join(O, 'work/roster.json')))}
reg = {r['filing_uuid'] for fp in glob.glob(os.path.join(O, 'raw/ld203/reg*-2026-*.json')) for r in json.load(open(fp))['results']}
hon = [r for fp in glob.glob(os.path.join(O, 'raw/honoree/*.json')) for r in json.load(open(fp))['results'] if r['registrant']['id'] in ROST]
check(hon and all(r['filing_uuid'] in reg for r in hon), f'2026: all {len(hon)} roster-firm reports found by the honoree search (8 names) are in the registrant pull')

# ---------------------------------------------------------------- 4. planted LD-203 item (v1 control, on gifts2)
r = subprocess.run([sys.executable, '-I', os.path.join(O, 'tools/gifts2.py'), '--plant'], capture_output=True, text=True)
check('PLANT found' in r.stdout, 'control: a planted LD-203 item (Tiber Creek lobbyist, Himes for Congress, $777, May 5, 2026) is found and counted by tools/gifts2.py', r.stdout.strip().splitlines()[-1][:100] if r.stdout.strip() else r.stderr[-200:])
# v2 committee lines reproduce v1's LD-203 matches
a1 = T('tables-v1/gifts_ld203.tsv')
k = lambda r: (r['member'], r['giver'], r['ld203_date'], r['amount'], r['ld203_filing_uuid'], r['client_side'], r['fec_filing_and_line'], r['status'])
check(sorted(map(k, a1)) == sorted(map(k, L)), f'the v2 reading of the committees\' filings (all reports and notices) gives the same LD-203 matches as v1 ({len(L)} items)')
# ---------------------------------------------------------------- 7. coverage re-derived from the FEC listings
COV = T('tables/coverage.tsv'); badc = []
for c in COV:
    fs = [f for p in sorted(glob.glob(os.path.join(O, 'fec/api', c['committee_id'] + '-filings-2023on-p*.json'))) for f in json.load(open(p))['results']]
    ends = [str(f['coverage_end_date'])[:10] for f in fs if (f['form_type'] or '').startswith('F3') and f.get('most_recent')]
    f6 = [f for f in fs if (f['form_type'] or '').startswith('F6')]
    if max(ends) != c['report_coverage_end'] or len(f6) != int(c['notices_on_file']) or c['notices_read'] != c['notices_on_file'] or c['files_missing'] != '-': badc.append(c['committee_id'])
    for f in fs:
        if ((f['form_type'] or '').startswith('F6') or ((f['form_type'] or '').startswith('F3') and f.get('most_recent') and str(f['coverage_end_date'])[:10] >= '2025-01-01')) and not (os.path.exists(f"{PROJ}/{c['committee_id']}/{f['file_number']}.fec") or os.path.exists(os.path.join(O, 'fec/files', c['committee_id'], f"{f['file_number']}.fec"))): badc.append((c['committee_id'], f['file_number']))
check(len(COV) == 22 and not badc, 'coverage.tsv: 22 committees; last report end and notice counts equal the FEC listings; every current 2025-26 report and every 48-hour notice is on disk', str(badc[:5]))
check(any(c['committee_id'] == 'C00916700' and c['report_coverage_end'] >= '2026-09-30' for c in COV), 'control (the v1 gap): Fight and Win Fund is read through its Sept. 30, 2026 report')
nf = os.path.exists(os.path.join(O, 'fec/files', 'C00916700', '999999999.fec'))
check(not nf, 'control: the on-disk test can fail (a file number not fetched is reported absent)')
# ---------------------------------------------------------------- 8. dates by rule R199, against the raw .fec lines
bad = []
for g in G:
    if g['pac_report_date']:
        if g['gift_date'] != g['pac_report_date']: bad.append(('pac date not used', g['giver'], g['member']))
        for m_ in re.finditer(r'file (\d+) line (\d+) \(([^;]+);', g['pac_filing']):
            fn, ln = m_.group(1), m_.group(2)
            pac = [d for d in ('C00359588', 'C00390583', 'C00946111') if os.path.exists(os.path.join(O, 'fec/files', d, fn + '.fec'))]
            if pac:
                x = raw(pac[0], fn, ln)
                if not x or not x[0].startswith('SB') or x[19] != g['pac_report_date'].replace('-', ''): bad.append(('raw pac line', fn, ln))
    elif g['item_class'].startswith(('firm PAC', 'company PAC')) and g['client_side'] != '-': bad.append(('PAC row inside a registration without its PAC report line', g['giver'], g['member']))
    if g['item_class'].startswith('lobbyist') and g['committee_date'] and g['gift_date'] != g['committee_date']: bad.append(('individual not by committee date', g['giver']))
check(not bad, 'every PAC row inside a registration carries its PAC report line, dated as the raw .fec line of the PAC\'s own report; every individual row with a committee line is dated by it', str(bad[:4]))
x = raw('C00390583', '2012734', '211')
check(x and x[19] == '20260831' and x[24] == 'C00495887' and float(x[20]) == 2500, 'control (the reader\'s case): BHFS-E PC PAC report 2012734 line 211 pays Tomorrow Is Meaningful PAC $2,500 on Aug. 31, 2026, and the row is dated so',
      str([g['gift_date'] for g in G if g['member'] == 'scott' and 'BHFS' in g['giver']]))
# ---------------------------------------------------------------- 9. registration test redone on the gift date (independent of combine2)
def reg_in(firm, side, d): return any(g['side'] == side and g['eff'] <= d and (not g['term'] or d <= g['term']) for g in REG[firm])
bad = [(g['member'], g['giver']) for g in G if g['counted'] == 'yes' and not reg_in(g['firm'], g['client_side'], g['gift_date'])]
bad += [(g['member'], g['giver'], 'out but inside') for g in G if g['client_side'] == '-' and 'superseded' not in g['reason'] and any(reg_in(g['firm'], s, g['gift_date']) for s in ('anthropic', 'nvidia'))]
check(not bad, 'registration test redone on each row\'s gift date: every counted row inside, every before/after row outside', str(bad[:4]))
kk = [g for g in G if g['giver'] == 'MATTHEW B. KEELEN' and g['member'] == 'mast'][0]
check(kk['counted'] == 'no' and reg_in(kk['firm'], 'nvidia', kk['ld203_date']) and not reg_in(kk['firm'], 'nvidia', kk['gift_date']), 'control: the Keelen row would pass the test on the LD-203 date and fails it on the committee\'s date (the test can tell the dates apart)')
x1, x2 = raw('C00632257', '1920222', '1209'), raw('C00632257', '1932456', '1738')
def akey(x):
    SUF = {'DR', 'DRIVE', 'ST', 'STREET', 'AVE', 'AVENUE', 'RD', 'ROAD', 'CT', 'COURT', 'LN', 'LANE', 'BLVD', 'WAY', 'PL', 'TER', 'CIR', 'N', 'S', 'E', 'W'}
    return ([w for w in re.sub(r'[^A-Z0-9 ]', ' ', x[12].upper()).split() if w not in SUF], x[16][:5])
check(x1[7].upper() == 'KEELEN' and x1[8].upper() == 'MATTHEW' and x1[19] == '20250804' and x2[8].upper() == 'JENNIFER' and x2[19] == '20251231' and akey(x1) == akey(x2) and x1[16] == x2[16],
      'Keelen: raw lines read again: Matthew Keelen $1,000 Aug. 4, 2025 (1920222/1209); Jennifer Keelen $1,000 Dec. 31, 2025 (1932456/1738); same house number, street words and ZIP+4 (not printed)')
# ---------------------------------------------------------------- 10. item 1: classes, paid back, controls
bad = [(g['member'], g['giver']) for g in G if g['counted'] == 'yes' and (g['paid_back'] != 'none found' or 'in-kind' in g['item_class'] or 'firm\'s own' in g['item_class'] or 'company PAC' in g['item_class'])]
check(not bad, 'no counted row is in-kind, paid back, reported by the firm itself, or a company PAC', str(bad))
x = raw('C00430991', '1994519', '172')
bg = [g for g in G if g['member'] == 'meeks' and g['amount'] == '973.31'][0]
check(x and x[0].startswith('SB') and 'BGR PAC' in x[6].upper() and float(x[20]) == 973.0 and x[19] == '20260630' and bg['counted'] == 'no' and bg['paid_back'] == 'reimbursed',
      "Meeks/BGR: raw line 1994519/172 is the campaign paying BGR PAC $973.00 on June 30, 2026 ('" + (x[22] if x else '') + "'); BGR PAC's own report lists in-kind contributions summing to $973.31; the row is not counted")
r = subprocess.run([sys.executable, '-I', os.path.join(O, 'tools/combine2.py'), '--plant'], capture_output=True, text=True)
P2 = list(csv.DictReader(open(os.path.join(O, 'work/plant2/gifts.tsv')), delimiter='\t')); A2 = open(os.path.join(O, 'work/plant2/aliases.tsv')).read()
pr = [g for g in P2 if g['member'] == 'himes' and g['giver'] == 'JASON M ROSENSTOCK' and g['gift_date'] == '2026-04-23']
check(r.returncode == 0 and pr and pr[0]['paid_back'] == 'refunded' and pr[0]['counted'] == 'no' and sum(1 for g in P2 if g['paid_back'] == 'refunded') == 1,
      'control: a planted refund ($500 to Jason Rosenstock by Himes for Congress, May 1, 2026) is found, nets out that one gift and no other')
check('STEINMETZ, PLANTED' in A2, 'control: a planted same-surname line beside an LD-203-only item (Steinmetz, Nov. 20, 2025, $125) is found as context')
# ---------------------------------------------------------------- 11. CHANGES_v2.tsv complete
CH = T('CHANGES_v2.tsv'); v1 = T('tables-v1/gifts.tsv')
v1c = collections.Counter((r['member'], r['client_side']) for r in v1 if r['status'] == 'counted')
v2c = collections.Counter((r['member'], r['client_side']) for r in G if r['counted'] == 'yes')
movers = sum(abs(v1c[k] - v2c[k]) for k in set(v1c) | set(v2c))
listed = sum(1 for c in CH if c['table'] == 'gifts.tsv' and (c['field'] == 'counted' or (c['field'] == 'row' and 'counted yes' in c['new'])))
check(movers <= listed and listed > 0, f'CHANGES_v2.tsv lists every change in counted rows ({movers} net moves in member/company counts; {listed} listed)')
b1 = {r['member']: r for r in T('tables-v1/by_member.tsv')}
miss = [(m, c) for m in b1 for c in b1[m] if c in B[m] and b1[m][c] != B[m][c] and not any(x['table'] == 'by_member.tsv' and x['key'] == m and x['field'] == c for x in CH)]
check(not miss, 'CHANGES_v2.tsv lists every changed by_member.tsv cell', str(miss[:3]))
# ---------------------------------------------------------------- 12. no street address from a matched committee line in any output
streets = set()
for g in G:
    for m_ in re.finditer(r'file (\d+) line (\d+)', g['fec_filing_and_line']):
        cid = g['committee'].split()[0] if g['committee'] else ''
        x = raw(cid, m_.group(1), m_.group(2)) if cid else None
        if x and x[0].startswith('SA') and len(x) > 12 and len(x[12]) > 5: streets.add(x[12].upper())
        if x and x[0].startswith('F65') and len(x) > 10 and len(x[10]) > 5: streets.add(x[10].upper())
outs = ''.join(open(p).read().upper() for p in glob.glob(os.path.join(O, 'tables/*.tsv')) + [os.path.join(O, 'READ_SUMMARY.txt'), os.path.join(O, 'CHANGES_v2.tsv')])
hit = [s for s in streets if s in outs]
check(len(streets) > 20 and not hit, f'no street address of the {len(streets)} matched committee lines appears in tables/, CHANGES_v2.tsv or READ_SUMMARY.txt', f'{len(hit)} found')
# ---------------------------------------------------------------- 13. saved pages hashed
for man, globs in (('raw/MANIFEST.tsv', ['raw/*/*.json']), ('fec/MANIFEST.tsv', ['fec/api/*.json', 'fec/files/*/*.fec'])):
    rows_ = [l.rstrip('\n').split('\t') for l in open(os.path.join(O, man))]
    badh = [m_[0] for m_ in rows_ if hashlib.sha256(open(os.path.join(O, m_[0]), 'rb').read()).hexdigest() != m_[1]]
    n = sum(len(glob.glob(os.path.join(O, g_))) for g_ in globs)
    check(not badh and len({m_[0] for m_ in rows_}) == n, f'{man}: {len(rows_)} saved responses/files, sha256 match, none unlisted', str(badh[:3]) + f' listed {len({m_[0] for m_ in rows_})} on disk {n}')
print(f'{fails} FAIL'); sys.exit(1 if fails else 0)
