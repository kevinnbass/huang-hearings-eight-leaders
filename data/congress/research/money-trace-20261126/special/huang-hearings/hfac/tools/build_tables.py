"""Build the hfac pair's tables from the project's checked record (read-only) and the saved pages in pages/.
Run: python3 -I tools/build_tables.py   (from anywhere; writes only to this folder's tables/ and pages/txt/)

Reads (never writes): M/members.sqlite (gifts_card, pac_gifts_pack, donor_member), M/rankings.tsv, M/jfc_all/jfc_member_shares.tsv,
M/bills/committee_approved_chip_bills.tsv, M/bills/member_named_bills.tsv, M/bills/member_subject_bills.tsv,
research/posts-study-20261126/posts_all.tsv, M/lanes/mt6-{mast,meeks}/rows.tsv, pages/cl-committee-membership-current.html.
Writes tables/*.tsv (see DATA.md) and pages/txt/<page>.txt (plain text of each saved page, for the quotation check)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, hashlib, html, json, re, sqlite3, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]; T = HERE / 'tables'; PG = HERE / 'pages'; TX = PG / 'txt'
T.mkdir(exist_ok=True); TX.mkdir(exist_ok=True)
ROOT = HERE.parents[4]            # .../congress
M = ROOT / 'research' / 'money-trace-20261126'
POSTS = ROOT / 'research' / 'posts-study-20261126' / 'posts_all.tsv'
csv.field_size_limit(10 ** 9)
PAIR = [('mast', 'M001199'), ('meeks', 'M001137')]
LEADERS = ['mast', 'meeks', 'crawford', 'himes', 'moolenaar', 'khanna', 'scott', 'warren']   # the eight hearing leaders (brief)
LEADER_NAME = {'mast': 'Mast', 'meeks': 'Meeks', 'crawford': 'Crawford', 'himes': 'Himes', 'moolenaar': 'Moolenaar', 'khanna': 'Khanna',
               'scott': 'Tim Scott', 'warren': 'Warren'}

def w(name, hdr, rows):
    with open(T / name, 'w', newline='') as f:
        x = csv.writer(f, delimiter='\t', lineterminator='\n'); x.writerow(hdr); x.writerows(rows)
    print(name, len(rows))

def rd(p):
    return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

# ------------------------------------------------------------------ inputs fingerprint
inputs = [M / 'special' / 'chip-bills-gap-20261130' / 'bills.tsv', M / 'special' / 'chip-bills-gap-20261130' / 'leaders.tsv', M / 'members.sqlite', M / 'rankings.tsv', M / 'jfc_all' / 'jfc_member_shares.tsv', M / 'bills' / 'committee_approved_chip_bills.tsv',
          M / 'bills' / 'member_named_bills.tsv', M / 'bills' / 'member_subject_bills.tsv', POSTS,
          M / 'lanes' / 'mt6-mast' / 'rows.tsv', M / 'lanes' / 'mt6-meeks' / 'rows.tsv', M / 'members.sqlite.buildinfo']
w('inputs.tsv', ['path', 'sha256', 'bytes'], [(str(p), sha(p), p.stat().st_size) for p in inputs])

db = sqlite3.connect(f'file:{M / "members.sqlite"}?mode=ro', uri=True); db.row_factory = sqlite3.Row

# ------------------------------------------------------------------ gifts (as counted on the project's cards)
gifts = []
for k, bg in PAIR:
    for r in db.execute('select * from gifts_card where member_key=? order by seq', (k,)):
        gifts.append([k, r['seq'], r['date'], f"{float(r['usd']):.2f}", r['person'], r['person_key'], r['occupation'], r['kind'], r['committee'],
                      int(r['joint']), r['filing_committee_id'], r['filing_file'], r['filing_line_no'], r['filing_tran'], r['pack_row_id']])
w('gifts.tsv', ['member', 'seq', 'date', 'usd', 'person_as_filed', 'person_key', 'occupation_as_filed', 'kind', 'committee', 'joint',
                'filing_committee_id', 'filing_file', 'filing_line_no', 'filing_tran', 'pack_row_id'], gifts)

pac = []
for k, bg in PAIR:
    for r in db.execute('select * from pac_gifts_pack where member_key=?', (k,)):
        d = dict(r); two = db.execute('select receipt_date, receipt_file, receipt_tran from anthropac_two_sides where member_key=? and anthropac_date=?', (k, d.get('date'))).fetchone()
        # ruling R199 (Kevin, 2026-11-30): a PAC's gift is dated the day the PAC reported sending it (AnthroPAC Schedule B); the campaign's receipt date kept apart
        pac.append([k, d.get('date'), f"{float(d.get('usd')):.2f}", d.get('recipient'), d.get('row_id'), two[0], two[1], two[2]])
w('anthropac.tsv', ['member', 'date', 'usd', 'recipient', 'pack_row_id', 'receipt_date', 'receipt_file', 'receipt_tran'], pac)

# ------------------------------------------------------------------ where the joint-committee gifts ended up (recipients' own memo lines)
CNAME = {'C00632257': ('Mast for Congress', 'his campaign'), 'C00583153': ('Valor PAC', 'his leadership PAC'),
         'C00430991': ('Friends for Gregory Meeks', 'his campaign'), 'C00377143': ('Build America PAC', 'his leadership PAC')}
ended = []
for r in rd(M / 'jfc_all' / 'jfc_member_shares.tsv'):
    if r['member_key'] in ('mast', 'meeks'):
        given = float(r['given_to_cutoff']) + float(r['given_after_cutoff'] or 0)
        reached = 0.0
        for part in r['committees'].split(';'):
            cid, amt = part.split(':'); reached += float(amt)
            ended.append([r['member_key'], r['surname'], r['first'], r['jfc_id'], r['jfc_name'], cid, CNAME[cid][0], CNAME[cid][1], f'{float(amt):.2f}', 'memo line of the recipient', r['memo_lines']])
        if given - reached > 0.005:
            ended.append([r['member_key'], r['surname'], r['first'], r['jfc_id'], r['jfc_name'], '', 'NRCC' if r['member_key'] == 'mast' else '?', 'party or other committee',
                          f'{given - reached:.2f}', 'given less the shares his committees report (rankings.tsv party_other_named)', ''])
w('jfc_shares.tsv', ['member', 'surname', 'first', 'jfc_id', 'jfc_name', 'recipient_id', 'recipient', 'recipient_kind', 'usd', 'basis', 'memo_lines'], ended)

# summary of where each member's counted dollars ended up
where = []
for k, _ in PAIR:
    direct = {}
    for g in gifts:
        if g[0] == k and not g[9]:
            cid = g[10]; direct[cid] = direct.get(cid, 0) + float(g[3])
    tot = dict(direct)
    for e in ended:
        if e[0] == k:
            key = e[5] or 'party'; tot[key] = tot.get(key, 0) + float(e[8])
    for cid, v in sorted(tot.items(), key=lambda x: -x[1]):
        nm, kind = CNAME.get(cid, ('NRCC', 'party committee'))
        where.append([k, cid, nm, kind, f'{v:.2f}'])
w('where_ended.tsv', ['member', 'recipient_id', 'recipient', 'recipient_kind', 'usd'], where)

# ------------------------------------------------------------------ ranks (rankings.tsv, counted basis)
rk = {r['key']: r for r in rd(M / 'rankings.tsv')}
# v6 (R200): the rank printed is rank_counted (rankings.tsv), never printed_rank_text, which records what earlier cards printed (Meeks: #12 there, #13 on the counted basis);
# "(tied)" when another member of the same chamber holds the same rank_counted; the denominator is the one printed_rank_text gives (433 House members)
def rank_text(k):
    r = rk[k]; n = re.search(r'of all (\d+) House', r['printed_rank_text']).group(1)
    tied = sum(1 for x in rk.values() if x['chamber'] == r['chamber'] and x['rank_counted'] == r['rank_counted']) > 1
    return f"#{r['rank_counted']}{' (tied)' if tied else ''} of all {n} House members"
w('ranks.tsv', ['member', 'name', 'counted', 'rank_counted', 'printed_rank_text', 'people', 'gifts', 'largest_gift', 'own_doc', 'party_other_named', 'party_doc', 'rank_text_counted'],
  [[k, rk[k]['name'], rk[k]['counted'], rk[k]['rank_counted'], rk[k]['printed_rank_text'], rk[k]['people'], rk[k]['gifts'], rk[k]['largest_gift'],
    rk[k]['own_doc'], rk[k]['party_other_named'], rk[k]['party_doc'], rank_text(k)] for k, _ in PAIR])

# ------------------------------------------------------------------ givers and their gifts to the other hearing leaders (donor_member)
people = sorted({g[5] for g in gifts})
giv = []
for p in people:
    rows = {r['member_key']: r for r in db.execute('select * from donor_member where person_key=?', (p,))}
    n_sets = len(rows)
    others = [m for m in LEADERS if m in rows and m not in ('mast', 'meeks')]
    occ = sorted({g[6] for g in gifts if g[5] == p})
    giv.append([p, ' / '.join(occ), f"{float(rows['mast']['dollars']) if 'mast' in rows else 0:.2f}", f"{float(rows['meeks']['dollars']) if 'meeks' in rows else 0:.2f}",
                ';'.join(others), ';'.join(f"{m}:{float(rows[m]['dollars']):.2f}:{rows[m]['first_date']}" for m in others), len(others), n_sets])
w('givers.tsv', ['person_key', 'occupation_as_filed', 'to_mast', 'to_meeks', 'other_leaders', 'other_leaders_detail', 'other_leaders_n', 'sets_given_to_n'], giv)

# ------------------------------------------------------------------ committee posts (congress-legislators YAML, saved page)
y = (PG / 'cl-committee-membership-current.html').read_text(encoding='utf-8', errors='replace')
blk = y[y.find('HSFA:'):]; blk = blk[:blk.find('\nHSFA', 5)] if '\nHSFA' in blk[5:] else blk[:3000]
posts = []
for k, bg in PAIR:
    m = re.search(r'- name: ([^\n]+)\n  party: (\w+)\n  rank: 1\n  title: ([^\n]+)\n  bioguide: ' + bg, blk)
    posts.append([k, bg, 'HSFA', 'House Foreign Affairs Committee', m.group(1), m.group(3), 'pages/cl-committee-membership-current.html'])
w('committee_posts.tsv', ['member', 'bioguide', 'thomas_id', 'committee', 'name_as_listed', 'title', 'source'], posts)

# ------------------------------------------------------------------ bills
cab = rd(M / 'bills' / 'committee_approved_chip_bills.tsv')
named = rd(M / 'bills' / 'member_named_bills.tsv'); subj = rd(M / 'bills' / 'member_subject_bills.tsv')
for r in named: r['member_key'] = r['key']   # member_named_bills.tsv names the member 'key'
# v11 (B1, special/chip-bills-gap-20261130): the committee approved seven chip-export bills, not four. The shared M/bills table lists four (its
# reader a7_text_checks check 31 words counts only to six, and Mast's promoted card reads it): it is left as it is and reported to the session; this set's
# own table tables/committee_approved_chip_bills.tsv carries all seven. The three added (approved April 22, 2026) are named in no report of either company
# (chip-bills-gap bills.tsv family counts, companions included); votes, dates and roles read here from the saved bill status files (pages/, sha256 in SOURCES.tsv).
GAP = M / 'special' / 'chip-bills-gap-20261130'
gb = {r['bill']: r for r in rd(GAP / 'bills.tsv')}; gl = rd(GAP / 'leaders.tsv')
ADDED = ('H.R. 6322', 'H.R. 6058', 'H.R. 8287')
SHORT = {'H.R. 6322': 'Stop Stealing our Chips Act', 'H.R. 6058': 'STRIDE Act', 'H.R. 8287': 'Semiconductor Controls Effectiveness Act'}
BIO = {'mast': 'M001199', 'meeks': 'M001137'}
def role_xml(x, bg):
    sp = re.search(r'<sponsors>.*?</sponsors>', x, re.S).group(0); co = re.search(r'<cosponsors>.*?</cosponsors>', x, re.S)
    if bg in sp: return 'sponsor'
    if co and re.search(r'<bioguideId>' + bg + r'</bioguideId>(?:(?!</item>).)*?<sponsorshipWithdrawnDate>', co.group(0), re.S): return ''
    return 'cosponsor' if co and bg in co.group(0) else ''
# v12: the shared table now carries the three added rows too (round 7, item 4); the set derives them again from the bill files and asserts the shared rows agree
shared_added = {r['bill']: r for r in cab if r['key'] == 'mast' and r['bill'] in ADDED}
cabx = [dict(r, mast_role='', meeks_role='') for r in cab if r['key'] == 'mast' and r['bill'] not in ADDED]
for r in cabx:
    r['mast_role'] = next((x['role'] for x in subj + named if x['member_key'] == 'mast' and x['bill'] == r['bill']), '')
    r['meeks_role'] = next((x['role'] for x in subj + named if x['member_key'] == 'meeks' and x['bill'] == r['bill']), '')
for b in ADDED:
    g = gb[b]; assert g['class'] == 'in', b
    x = (PG / f'BILLSTATUS-119{g["code"]}.xml').read_text(encoding='utf-8')
    t = re.search(r'<text>([^<]*Ordered to be Reported[^<]*Yeas and Nays: (\d+) - (\d+)[^<]*)</text>', x)
    pre = x[:t.start()]; d = re.findall(r'<actionDate>([^<]+)</actionDate>', pre)[-1]
    assert '<systemCode>hsfa00</systemCode>' in pre[pre.rfind('<actionDate>'):] or 'hsfa00' in x[t.start() - 600:t.start()], b   # House Foreign Affairs
    roles = {m: role_xml(x, BIO[m]) for m in ('mast', 'meeks')}
    for m in ('mast', 'meeks'):   # leaders.tsv (the measurement) and the bill status file agree
        lr_ = next((y['role'] for y in gl if y['leader'] == m and y['bill'] == b), '')
        assert lr_ == roles[m], (b, m, lr_, roles[m])
    cabx.append({'key': 'mast', 'bill': b, 'name': SHORT[b], 'committee': 'House Foreign Affairs', 'action': 'ordered reported (amended)', 'date': d,
                 'vote': t.group(2) + '-' + t.group(3), 'source': f'pages/BILLSTATUS-119{g["code"]}.xml ({t.group(1)})',
                 'anthropic_reports': g['anthropic_reports_family'], 'nvidia_reports': g['nvidia_reports_family'],
                 'note': 'added v11 (B1, chip-bills-gap-20261130 bills.tsv/leaders.tsv): named in no report of either company', 'mast_role': roles['mast'], 'meeks_role': roles['meeks']})
for r in cabx:
    if r['bill'] in shared_added: assert all(shared_added[r['bill']][k] == r[k] for k in ('date', 'vote', 'anthropic_reports', 'nvidia_reports')), r['bill']
CABH = ['key', 'bill', 'name', 'committee', 'action', 'date', 'vote', 'source', 'anthropic_reports', 'nvidia_reports', 'note', 'mast_role', 'meeks_role']
w('committee_approved_chip_bills.tsv', CABH, [[r[k] for k in CABH] for r in cabx])
bills = []
for r in cabx:
    b = r['bill']
    bills.append([b, r['name'], r['action'], r['date'], r['vote'], r['anthropic_reports'], r['nvidia_reports'],
                  r['mast_role'], r['meeks_role'], 'committee approved', r['source']])
# Meeks's own chip bills that his subject table lists (sponsor), with their Anthropic report counts
for x in subj:
    if x['member_key'] == 'meeks' and x['role'] == 'sponsor' and 'chip' in x['rules']:
        bills.append([x['bill'], x['chip_exports_phrase'] if x['chip_exports_field'] == 'BILLSTATUS short title' else x['ai_phrase'], 'introduced', x['introduced'], '',
                      str(int(x['in_house_reports'] or 0) + int(x['outside_reports'] or 0)), '', '', 'sponsor', 'his own bill', x['status_source']])
w('bills.tsv', ['bill', 'name', 'action', 'date', 'vote', 'anthropic_reports', 'nvidia_reports', 'mast_role', 'meeks_role', 'row_kind', 'source'], bills)

lob = []
for x in named:
    if x['member_key'] == 'mast' and x['bill'] == 'H.R. 6875':
        for u in x['uuids'].split(';'): lob.append([x['bill'], u])
w('hr6875_reports.tsv', ['bill', 'lda_uuid'], lob)
nm = {x['member_key']: x for x in named if x['bill'] == 'H.R. 6875'}
w('hr6875_roles.tsv', ['member', 'role', 'role_date', 'introduced', 'reports', 'in_house', 'outside', 'quarters', 'first_posted'],
  [[k, nm[k]['role'], nm[k]['role_date'], nm[k]['introduced'], nm[k]['reports'], nm[k]['in_house'], nm[k]['outside'], nm[k]['quarters'], nm[k]['first_posted']] for k in ('mast', 'meeks')])

# ------------------------------------------------------------------ posts naming Huang / Nvidia / chips (text read; the stance column is never used)
RX = re.compile(r'\bhuang\b|\bjensen\b|nvidia|\bchips?\b|semiconductor', re.I)
NEG = re.compile(r'jensen beach', re.I)   # a place name in Mast's district (control: it must be excluded)
pp = []
for r in csv.DictReader(open(POSTS, newline='', encoding='utf-8'), delimiter='\t'):
    if r['bioguide'] not in ('M001199', 'M001137'): continue
    t = r['text'] + ' ' + (r['quoted_text'] or '')
    hit = bool(RX.search(NEG.sub(' ', t)))
    if RX.search(t):
        pp.append([{'M001199': 'mast', 'M001137': 'meeks'}[r['bioguide']], r['date'], r['time_utc'], r['handle'], r['account_type'], r['is_repost'], r['url'],
                   'yes' if hit else 'no (place name Jensen Beach only)', re.sub(r'\s+', ' ', r['text'])])
w('posts_huang.tsv', ['member', 'date', 'time_utc', 'handle', 'account_type', 'is_repost', 'url', 'counted', 'text'], pp)
span = {}
for r in csv.DictReader(open(POSTS, newline='', encoding='utf-8'), delimiter='\t'):
    if r['bioguide'] in ('M001199', 'M001137'):
        s = span.setdefault(r['bioguide'], [r['date'], r['date'], 0]); s[0] = min(s[0], r['date']); s[1] = max(s[1], r['date']); s[2] += 1
w('posts_span.tsv', ['bioguide', 'first', 'last', 'posts'], [[k] + v for k, v in sorted(span.items())])

# ------------------------------------------------------------------ plain text of every saved page (quotation check reads these)
for p in sorted(PG.iterdir()):
    if p.is_dir() or p.name in ('SOURCES.tsv',) or p.suffix == '.log' or p.name.startswith('census-'): continue   # v6: the Census table is read as data, not text
    out = TX / (p.name + '.txt')
    if p.suffix == '.pdf':
        subprocess.run(['pdftotext', '-layout', str(p), str(out)], check=True)
    else:
        t = p.read_text(encoding='utf-8', errors='replace')
        if p.suffix in ('.html', '.xml', '.htm'):
            t = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', t, flags=re.S | re.I)
            t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
        out.write_text(t)
print('pages', len(list(TX.iterdir())))

# ------------------------------------------------------------------ committee votes, read from the saved BILLSTATUS files
votes = []
for b in ('hr6875', 'hr3447', 'hr8170', 'hr2683', 'hr6322', 'hr6058', 'hr8287'):   # v11: + the three approved April 22, 2026 (B1)
    x = (PG / f'BILLSTATUS-119{b}.xml').read_text(encoding='utf-8')
    for t in re.finditer(r'<text>([^<]*Ordered to be Reported[^<]*Yeas and Nays: (\d+) - (\d+)[^<]*)</text>', x):
        d = re.findall(r'<actionDate>([^<]+)</actionDate>', x[:t.start()])   # the nearest action date before the text
        votes.append([b, d[-1], t.group(2) + '-' + t.group(3), t.group(1)])
votes = [list(v) for v in dict.fromkeys(tuple(v) for v in votes)]
w('committee_votes.tsv', ['code', 'date', 'vote', 'action_text'], votes)

# ------------------------------------------------------------------ lobbying reports that name each bill (own number), Anthropic and Nvidia (nvidia project's table, read-only)
LBR = Path((_RNV + '/research/lobbying_bill_reports.csv'))
lr = {}
for r in csv.DictReader(open(LBR, newline='', encoding='utf-8')):
    lr[(r['side'], r['bill'])] = r
rep = []
for b in ('H.R. 6875', 'H.R. 3447', 'H.R. 8170', 'H.R. 2683', 'H.R. 6879'):
    for side in ('anthropic', 'nvidia'):
        r = lr.get((side, b))
        rep.append([b, side, r['reports'] if r else '0', r['in_house_reports'] if r else '0', r['outside_firm_reports'] if r else '0',
                    r['first_quarter'] if r else '', r['last_quarter'] if r else '', r['uuids'] if r else ''])
w('bill_reports.tsv', ['bill', 'side', 'reports', 'in_house', 'outside', 'first_quarter', 'last_quarter', 'uuids'], rep)
w('bill_reports_input.tsv', ['path', 'sha256', 'rows_total'], [[str(LBR), sha(LBR), len(lr)]])
# filing dates of the Anthropic reports naming H.R. 6875 (project table, own number)
ARB = M / 'bills' / 'anthropic_report_bills.tsv'
w('hr6875_report_dates.tsv', ['uuid', 'registrant', 'in_house', 'quarter', 'posted'],
  sorted([[r['uuid'], r['registrant'], r['in_house'], f"{r['year']} {r['quarter']}", r['posted']] for r in rd(ARB) if r['bill'] == 'H.R. 6875'], key=lambda x: x[4]))


# ------------------------------------------------------------------ the three-chairmen repository (read-only copies in pages/): Mast's Google ad, and a reconciliation of its money figure
ads = [r for r in csv.DictReader(open(PG / 'repo-google-political-ads-pfa-20260916.csv', newline='', encoding='utf-8'))
       if '33403,Florida' in r['Geo_Targeting_Included']]   # the entry aimed at FL-21 zip codes (the repository's reading: its README, "The ads as they ran")
assert len(ads) == 1
a = ads[0]; zips = [z for z in re.findall(r'(\d{5}),Florida', a['Geo_Targeting_Included'])]
w('pfa_ad_mast.tsv', ['ad_id', 'advertiser', 'start', 'end', 'days', 'impressions', 'spend_min_usd', 'spend_max_usd', 'zip_codes_n', 'source'],
  [[a['Ad_ID'], a['Advertiser_Name'], a['Date_Range_Start'], a['Date_Range_End'], a['Num_of_Days'], a['Impressions'], a['Spend_Range_Min_USD'], a['Spend_Range_Max_USD'],
    len(zips), 'pages/repo-google-political-ads-pfa-20260916.csv']])
repo = [r for r in csv.DictReader(open(PG / 'repo-employee_gifts.csv', newline='', encoding='utf-8')) if r['side'] == 'anthropic' and r['member'] == 'mast']
rt = {r['tran_id'] for r in repo}
rec = [['mast', 'repository', f"{sum(float(r['usd']) for r in repo):.2f}", len(repo), len({r['donor_id'] for r in repo}), 'FEC bulk file of Nov. 13, 2026, employer field naming Anthropic', '']]
rec.append(['mast', 'this set', f"{sum(float(g[3]) for g in gifts if g[0] == 'mast'):.2f}", sum(1 for g in gifts if g[0] == 'mast'), len({g[5] for g in gifts if g[0] == 'mast'}),
            'the project ledger: Anthropic in the employer or occupation field (RUNBOOK section 7)', ''])
for g in gifts:
    if g[0] == 'mast' and g[13] not in rt:
        emp = db.execute('select employer_as_filed, occupation_as_filed from donor_gifts where member_key=? and filing_tran=?', ('mast', g[13])).fetchone()
        rec.append(['mast', 'line in this set only', f'{float(g[3]):.2f}', 1, g[5], f'filed with employer "{emp[0]}" and occupation "{emp[1]}" (fields swapped)', g[13]])
w('reconcile_repo.tsv', ['member', 'basis', 'usd', 'lines', 'people_or_person', 'rule', 'filing_tran'], rec)

# ------------------------------------------------------------------ v3: the window of Mast's run across all members, and AnthroPAC's first sending date (audit-v2 V24, V25)
WIN = ('2026-04-29', '2026-05-11')
wm = db.execute('select g.member_key, m.name, sum(g.usd), count(*) from gifts_card g left join members m on m.member_key = g.member_key '
                'where g.date between ? and ? group by g.member_key order by sum(g.usd) desc', WIN).fetchall()
w('window_members.tsv', ['member', 'name', 'usd', 'gifts'], [[a, b, f'{float(c):.2f}', d] for a, b, c, d in wm])
pac_all = db.execute("select a.member_key, m.name, a.anthropac_date, a.amount, a.anthropac_recipient from anthropac_two_sides a left join members m on m.member_key = a.member_key "
                     "where a.anthropac_date != '' order by a.anthropac_date, a.member_key").fetchall()
first = pac_all[0][2]
w('anthropac_first_day.tsv', ['member', 'name', 'pac_report_date', 'usd', 'recipient_as_filed', 'is_first_date'],
  [[a, b, c, d, e, 'yes' if c == first else 'no'] for a, b, c, d, e in pac_all if c == first])
w('anthropac_dates_census.tsv', ['rows_with_date', 'rows_without_date', 'first_date', 'last_date'],
  [[len(pac_all), db.execute("select count(*) from anthropac_two_sides where anthropac_date = ''").fetchone()[0], first, pac_all[-1][2]]])

# ------------------------------------------------------------------ v4: Anthropic report counts by the project's companion rule (a report naming either chamber's version counts; M/bills/companion_counts.tsv)
CC = M / 'bills' / 'companion_counts.tsv'
cc = {}
for r in rd(CC):
    cc.setdefault(r['bill'], r)
cm = {r['bill']: r['companion'] for r in rd(M / 'bills' / 'companion_map.tsv')}
comp = []
for b in ('H.R. 6875', 'H.R. 3447', 'H.R. 8170', 'H.R. 2683', 'H.R. 6879'):
    r = cc.get(b)
    if r:
        comp.append([b, r['companion'], r['a_own'], r['a_companion_only'], r['a_either'], r['a_either_in_house'], r['a_either_outside'], r['a_uuids_own'], r['a_uuids_companion_only'], 'companion_counts.tsv'])
    else:   # no companion in companion_map.tsv: own number only (bill_reports.tsv)
        assert b not in cm
        o = next(x for x in rd(T / 'bill_reports.tsv') if x['bill'] == b and x['side'] == 'anthropic')
        comp.append([b, '', o['reports'], '0', o['reports'], o['in_house'], o['outside'], o['uuids'], '', 'no companion in companion_map.tsv; own number (bill_reports.tsv)'])
w('bill_reports_companion.tsv', ['bill', 'companion', 'own', 'companion_only', 'either', 'either_in_house', 'either_outside', 'uuids_own', 'uuids_companion_only', 'basis'], comp)
w('companion_input.tsv', ['path', 'sha256'], [[str(CC), sha(CC)]])
# the nvidia session's independent LD-2 read (read-only), compared bill by bill
NV = Path((_RNV + '/research/nv13_v4_20261130/lobbying/rows/reports_naming_bills.tsv'))
nvu = {}
for r in rd(NV):
    if r['side'] == 'anthropic': nvu.setdefault(r['bill'], set()).add(r['uuid'])
cmp_rows = []
for c in comp:
    mine = set(c[7].split()) | set(c[8].split()); theirs = nvu.get(c[0], set())
    cmp_rows.append([c[0], len(mine), len(theirs), 'same' if mine == theirs else 'differs', ' '.join(sorted(mine - theirs)), ' '.join(sorted(theirs - mine)),
                     '' if c[0] in nvu else 'the nvidia rows hold no Anthropic report naming this bill (0 there too)'])
w('companion_vs_nvidia_session.tsv', ['bill', 'this_set', 'nvidia_session', 'uuids', 'only_here', 'only_there', 'note'], cmp_rows)
w('nvidia_session_input.tsv', ['path', 'sha256'], [[str(NV), sha(NV)]])

# ------------------------------------------------------------------ v5 (cross-check X20): Public First Action's broadcast TV time in Mast's market, from the stations' FCC political files
# (copied read-only from huang-three-chairmen-ties data/ads_key/raw/fcc/txt with sha256 in pages/SOURCES.tsv). Orders/contracts give spots and gross ordered;
# invoices give the spots that aired (one line per spot carrying the spot code PFA26FL21TV01H) and their gross. Duplicates (WPBF revision 199a0b7e, WFLX copy a14c4af8) not copied.
FCC = [('fcc-wptv-order-333cee1f.txt', 'WPTV-TV', 'order'), ('fcc-wpbf-order-70ac30b0.txt', 'WPBF', 'order'), ('fcc-wpec-order-602b407c.txt', 'WPEC', 'order'),
       ('fcc-wtvx-order-f0e850a5.txt', 'WTVX', 'order'), ('fcc-wflx-order-0da11bcf.txt', 'WFLX', 'order'),
       ('fcc-wpbf-invoice-f5caebd0.txt', 'WPBF', 'invoice'), ('fcc-wpec-invoice-26185e02.txt', 'WPEC', 'invoice'),
       ('fcc-wtvx-invoice-af51b82c.txt', 'WTVX', 'invoice'), ('fcc-wflx-invoice-e9c4f531.txt', 'WFLX', 'invoice')]
tv = []
for fn, st, kind in FCC:
    raw = (PG / fn).read_text(errors='replace'); t = re.sub(r'\s+', ' ', raw)
    assert 'Public First Action' in t and '9237' in t and re.search(r'(?i)palm beach', t), fn      # advertiser, the agency's estimate, the market
    if kind == 'order':
        m = re.findall(r'(?:Grand Total:|Totals) (\d+) \$([\d,]+\.\d\d)', t); assert len(set(m)) == 1, (fn, m)
        n, usd = int(m[0][0]), float(m[0][1].replace(',', '')); aired = ''
    else:
        lines = [l for l in raw.splitlines() if 'PFA26FL21TV01H' in l]
        when = [re.search(r'(\d\d)/(\d\d)/(\d\d)\s+(\d\d?:\d\d\s*[AaPp][Mm])', l) for l in lines]; assert all(when), fn
        aired = '; '.join(f'20{x.group(3)}-{x.group(1)}-{x.group(2)} {x.group(4).upper()}' for x in when)
        g = re.findall(r'Gross Total \$?([\d,]+\.\d\d)', t); assert len(g) == 1, (fn, g)
        n, usd = len(lines), float(g[0].replace(',', ''))
    tv.append([st, kind, n, f'{usd:.2f}', aired, 'pages/' + fn, sha(PG / fn)])
w('pfa_tv_mast.tsv', ['station', 'kind', 'spots', 'gross_usd', 'aired_station_time', 'page', 'sha256'], tv)

# ------------------------------------------------------------------ v5 (cross-check X01): pair_summary's Dec. 1 role no longer merges the two joint letters
PS = T / 'pair_summary.tsv'
ps = list(csv.DictReader(open(PS, newline='', encoding='utf-8'), delimiter='\t')); hdr = list(ps[0].keys())
rkt = {r['member']: r for r in rd(T / 'ranks.tsv')}
for r in ps:
    # v6 (R200): the pair's money columns and rank follow ranks.tsv (rank_counted), so the combined set reads the current rank
    k = r['key']; r['counted_usd'] = rkt[k]['counted']; r['rank_counted'] = rkt[k]['rank_counted']; r['rank_text'] = rkt[k]['rank_text_counted']
    r['givers'] = rkt[k]['people']; r['gifts'] = rkt[k]['gifts']; r['largest_gift'] = rkt[k]['largest_gift']
    if r['key'] == 'mast':
        r['dec1_role'] = ('Chair: co-signed, with Moolenaar and Crawford, the joint letter of Nov. 4 (released Nov. 5) asking Huang for a closed-door briefing on Nov. 18, '
                          'and the joint letter of Nov. 12 requesting the Dec. 1 closed-door transcribed interview or a subpoena')
# v11 (B1, B3): fields the combined set reads: each member's chip-export bills (chip-bills-gap leaders.tsv), the bills the committee approved, and the gift lines
# whose two filings name different employers (employer_sources.tsv; ruling R201)
esr = [x for x in rd(T / 'employer_sources.tsv') if x['sources_differ'] == 'yes'] if (T / 'employer_sources.tsv').exists() else []
for h in ('chip_export_bills_n', 'chip_export_bills', 'committee_approved_chip_bills_n', 'committee_approved_chip_bills', 'employer_two_filings_lines', 'employer_two_filings_usd', 'employer_two_filings_note'):
    if h not in hdr: hdr.append(h)
for r in ps:
    k = r['key']; mine = [x for x in gl if x['leader'] == k]
    r['chip_export_bills_n'] = str(len(mine)); r['chip_export_bills'] = '; '.join(f"{x['bill']} {x['role']} {x['date']}" for x in mine)
    r['committee_approved_chip_bills_n'] = str(len(cabx)); r['committee_approved_chip_bills'] = '; '.join(f"{x['bill']} {x['vote']} {x['date']}" for x in cabx)
    e = [x for x in esr if x['member'] == k]
    r['employer_two_filings_lines'] = str(len(e)); r['employer_two_filings_usd'] = f"{sum(float(x['usd']) for x in e):.2f}"
    r['employer_two_filings_note'] = '; '.join(f"{x['giver']} {x['date']} {x['usd']}: committee {x['committee_employer']}, conduit {x['conduit_employers']}" for x in e)
w('pair_summary.tsv', hdr, [[r[h] for h in hdr] for r in ps])

# ------------------------------------------------------------------ v6 (re-read of card 6): the Google entry's zip codes against the Census Bureau's district-by-zip table (119th Congress)
# pages/census-tab20_cd11920_zcta520_natl.txt (copied read-only from the three-chairmen repository data/ads_key/raw/census, sha256 in SOURCES.tsv)
zips = re.findall(r'(\d{5}),Florida', a['Geo_Targeting_Included'])
cdz = {}
for r in csv.DictReader(open(PG / 'census-tab20_cd11920_zcta520_natl.txt', newline='', encoding='utf-8-sig'), delimiter='|'):
    if r['GEOID_ZCTA5_20'] in zips and int(r['AREALAND_PART'] or 0) > 0: cdz.setdefault(r['GEOID_ZCTA5_20'], []).append((r['GEOID_CD119_20'], int(r['AREALAND_PART'])))
w('pfa_ad_zips_cd.tsv', ['zip', 'districts_cd119', 'fl21_land_share', 'in_fl21', 'wholly_fl21'],
  [[z, ';'.join(c for c, _ in cdz.get(z, [])), f"{sum(x for c, x in cdz.get(z, []) if c == '1221') / max(1, sum(x for _, x in cdz.get(z, []))):.3f}",
    'yes' if any(c == '1221' for c, _ in cdz.get(z, [])) else 'no', 'yes' if cdz.get(z) and all(c == '1221' for c, _ in cdz[z]) else 'no'] for z in zips])
# Public First Action's July 17 release: the number it states and the names it lists (page text)
pt = re.sub(r'\s+', ' ', (TX / 'pfa-consensus-20260717.html.txt').read_text(errors='replace'))
seg = pt[pt.index('Over the next month'):]; seg = seg[:seg.index('“The loudest voices')]
names = re.findall(r'Rep\. ([A-Z][\w.]*(?: [A-Z][\w.]*)*) ?, ([A-Z]{2}-\d\d)', seg)
stated = re.search(r'records of (\d+) Republican members', seg).group(1)
w('pfa_release_list.tsv', ['n', 'name', 'district', 'stated_n'], [[i + 1, n, d, stated] for i, (n, d) in enumerate(names)])

# ------------------------------------------------------------------ v7 (reader round 3): the records behind this round's rewordings
# (a) the House comparison for Mast's 13 days: every member in window_members.tsv with chamber H in rankings.tsv (counted basis, gifts_card)
# v9 (reader round 4, read_n): the card compares the 433 serving House members, so a candidate in rankings.tsv (is_candidate=yes: Scott Wiener) is listed apart, not counted
wh = [[a, b, c, d, rk[a]['chamber'] if a in rk else '', rk[a].get('is_candidate', '') if a in rk else ''] for a, b, c, d in [(r['member'], r['name'], r['usd'], r['gifts']) for r in rd(T / 'window_members.tsv')]]
w('window_house.tsv', ['member', 'name', 'usd', 'gifts', 'chamber'], [r[:5] for r in wh if r[4] == 'H' and r[5] != 'yes'])
w('window_house_candidates.tsv', ['member', 'name', 'usd', 'gifts', 'chamber', 'is_candidate'], [r for r in wh if r[4] == 'H' and r[5] == 'yes'])
# (b) AnthroPAC's own report for June 2026 (pages/anthropac-1999114.fec, Schedule B): every gift dated June 29, 2026; members' rows by the committees in anthropac_first_day.tsv
first_rcp = {r['recipient_as_filed'].upper() for r in rd(T / 'anthropac_first_day.tsv')}
jun = []
for l in (PG / 'anthropac-1999114.fec').read_text(encoding='utf-8', errors='replace').split('\n'):   # split on newlines only: str.splitlines() also splits on \x1c, the FEC field separator
    x = l.split('\x1c')
    if not x[0].startswith('SB') or '20260629' not in x: continue
    i = x.index('20260629'); e = next(j for j, v in enumerate(x) if v in ('PTY', 'PAC', 'CCM', 'COM', 'ORG', 'CAN')); nm = x[e + 1]
    jun.append([x[2], nm, x[e], f'{float(x[i + 1]):.2f}', x[i + 3], next((v for v in x[i + 4:] if v.startswith('C00')), ''), 'member' if nm.upper() in first_rcp else 'other committee'])
w('anthropac_jun29.tsv', ['tran', 'recipient_as_filed', 'entity', 'usd', 'description', 'recipient_committee_id', 'kind'], jun)
# (c) the NRCC's own memo line naming the $3,000 share of the gift through Mast Victory Committee (FEC file 2000696, read in place; sha256 recorded)
NR = M / 'filings' / 'C00075820' / '2000696.fec'; nm_ = []
with open(NR, encoding='utf-8', errors='replace') as f:
    for l in f:
        if 'JFC ATTRIB: MAST VICTORY COMMITTEE' in l and 'ANTHROPIC' in l.upper():
            x = [v.strip('"') for v in l.rstrip('\n').split('\x1c')]
            d = next(v for v in x if re.fullmatch(r'20\d{6}', v)); i = x.index(d)
            nm_.append([x[2], x[7] + ', ' + x[8], f'{d[:4]}-{d[4:6]}-{d[6:]}', f'{float(x[i + 1]):.2f}', 'JFC ATTRIB: MAST VICTORY COMMITTEE', x[-2] if x[-2] else '', str(NR), sha(NR)])
w('nrcc_memo_mast.tsv', ['tran', 'person_as_filed', 'date', 'usd', 'memo', 'memo_field', 'file', 'sha256'], nm_)
# (d) gifts listing Nvidia in the six committees' own filings on file (every Schedule A line; control: the Anthropic lines the same scan finds)
SIX = [('mast', 'C00632257', 'Mast for Congress'), ('mast', 'C00583153', 'Valor PAC'), ('mast', 'C00583161', 'Mast Victory Committee'),
       ('meeks', 'C00430991', 'Friends for Gregory Meeks'), ('meeks', 'C00377143', 'Build America PAC'), ('meeks', 'C00833319', 'Meeks Victory')]
ng = []
for m, cid, cname in SIX:
    sa = an = nv = 0; files = sorted((M / 'filings' / cid).glob('*.fec'))
    for fp in files:
        for l in fp.read_text(encoding='utf-8', errors='replace').split('\n'):
            if not l.startswith('SA'): continue
            sa += 1; u = l.upper(); an += 'ANTHROPIC' in u; nv += 'NVIDIA' in u
    ng.append([m, cid, cname, len(files), sa, an, nv])
w('nvidia_gifts_check.tsv', ['member', 'committee_id', 'committee', 'files', 'schedule_a_lines', 'lines_naming_anthropic', 'lines_naming_nvidia'], ng)
# (e) Nvidia's lobbying reports naming each bill or its Senate companion: the nvidia session's independent LD-2 read (read-only; sha256 in nvidia_session_input.tsv)
nvr = rd(NV); nb = []
for b in ('H.R. 6875', 'H.R. 3447', 'H.R. 8170', 'H.R. 2683', 'H.R. 6879'):
    rs = [r for r in nvr if r['side'] == 'nvidia' and r['bill'] == b]; us = {r['uuid'] for r in rs}
    ih = {r['uuid'] for r in rs if r['in_house'] == 'yes'}; co = {r['uuid'] for r in rs if r['how_named'].startswith('companion')} - {r['uuid'] for r in rs if r['how_named'] == 'own number'}
    nb.append([b, len(us), len(ih), len(us - ih), len(co), ' '.join(sorted(us))])
w('nvidia_bill_reports.tsv', ['bill', 'either', 'in_house', 'outside', 'companion_only', 'uuids'], nb)
