"""Build every table of the hpsci pair set (Crawford, chair; Himes, ranking member; House Intelligence) from the project's records.
Run from the pair folder: python3 -I tools/build_tables.py
Reads (never writes): members.sqlite through scripts/member_db.py --member (read only), rankings.tsv, bills/*.tsv,
research/posts-study-20261126/posts_all.tsv, lanes/mt6-crawford/pages/ld2-*.html (the LD-2 census), pages/ of this folder.
Writes only tables/ of this folder. Every number on a card is computed here or in build_cards.py from these tables."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, json, re, html, hashlib, subprocess, sys, glob, collections
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
M = HERE.parents[2]                      # research/money-trace-20261126
ROOT = M.parents[1]                      # congress
T = HERE / 'tables'
P = HERE / 'pages'
T.mkdir(exist_ok=True)
csv.field_size_limit(10 ** 9)
KEYS = {'crawford': 'C001087', 'himes': 'H001047'}
POST = {'crawford': 'Chairman', 'himes': 'Ranking Member'}


def w(name, header, rows):
    with open(T / name, 'w', newline='') as f:
        x = csv.writer(f, delimiter='\t', lineterminator='\n')
        x.writerow(header)
        x.writerows(rows)


def rd(path):
    return list(csv.DictReader(open(path, newline='', encoding='utf-8'), delimiter='\t'))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def page_text(p):
    p = Path(p)
    if p.suffix == '.pdf':
        return subprocess.run(['pdftotext', '-layout', str(p), '-'], capture_output=True, text=True).stdout
    t = p.read_bytes().decode('utf-8', 'replace')
    if p.suffix in ('.html', '.htm', '.xml'):
        t = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', t, flags=re.S)
        t = re.sub(r'<[^>]+>', ' ', t)
    return html.unescape(t)


def norm(s):
    s = s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"').replace(' ', ' ')
    return re.sub(r'\s+', ' ', s).strip()


# ---------------- members' records (read only)
REC = {}
CACHED = '--cached' in sys.argv   # v6: read the members' records saved by an earlier run (tables/member_<key>.json) instead of calling member_db.py
for k in KEYS:
    if CACHED:
        REC[k] = json.loads((T / f'member_{k}.json').read_text())
        continue
    out = subprocess.run([sys.executable, '-I', str(ROOT / 'scripts/member_db.py'), '--member', k], capture_output=True, text=True, cwd=ROOT)
    if out.returncode != 0:
        raise SystemExit(f'member_db.py --member {k} failed: {out.stderr[:300]}')
    (T / f'member_{k}.json').write_text(out.stdout)
    REC[k] = json.loads(out.stdout)

RANK = {r['key']: r for r in rd(M / 'rankings.tsv')}

# ---------------- gifts (counted basis of rankings.tsv: employees' gifts on the card)
gifts = []
for k in KEYS:
    for g in REC[k]['money']['gifts_on_card']:
        kind = g['kind']
        dest = {'campaign committee': 'campaign', 'joint fundraising committee': 'joint', 'leadership PAC': 'leadership'}[kind]
        gifts.append([k, g['seq'], g['date'], f"{g['usd']:.2f}", g['person'], g['occupation'], dest, g['committee'], g['filing_committee_id'],
                      g['filing_file'], g['filing_tran'], g['source']])
gifts.sort(key=lambda r: (r[2], r[0], int(r[1])))
w('gifts.tsv', ['member', 'seq', 'date', 'usd', 'giver_as_filed', 'occupation_as_filed', 'to', 'committee', 'committee_id', 'fec_file', 'fec_tran', 'record_source'], gifts)
for k in KEYS:
    s = sum(float(r[3]) for r in gifts if r[0] == k)
    if abs(s - float(RANK[k]['counted'])) > 0.005:
        raise SystemExit(f'{k}: gifts sum {s} != rankings counted {RANK[k]["counted"]}')

# employer as filed, per gift line (the FEC line itself)
emp = {}
for k in KEYS:
    for g in REC[k]['money']['gifts_in_filings']:
        emp[(g['file'], g['tran'])] = g['employer']
w('gifts_employer_as_filed.tsv', ['member', 'date', 'usd', 'giver', 'employer_as_filed', 'fec_file', 'fec_tran'],
  [[r[0], r[2], r[3], r[4], emp.get((r[9], r[10]), ''), r[9], r[10]] for r in gifts])

# other money (not in the counted totals)
other = []
for k in KEYS:
    for a in REC[k]['money']['anthropac_in_pack']:
        rl = [g for g in REC[k]['money']['gifts_in_filings'] if g['why'] == 'AnthroPAC' and abs(g['amount'] - a['usd']) < 0.005]
        assert len(rl) == 1, (k, 'AnthroPAC line in the recipient filing')
        # v2b (ruling R199, Kevin): a PAC's gift is dated by the day the PAC reported sending it (AnthroPAC's own report);
        # the receiving committee's date is kept in its own column
        other.append([k, 'AnthroPAC (Anthropic’s PAC)', a['date'], f"{a['usd']:.2f}", a['recipient'], a['row_id'], '', f"AnthroPAC's report (pack {a['row_id']}); recipient FEC file {rl[0]['file']} {rl[0]['tran']}", rl[0]['date']])
    for l in REC[k]['money']['lobbyist_gifts_on_card']:
        other.append([k, f"lobbyist named for Anthropic ({l['firm']})", l['date'], f"{l['usd']:.2f}", 'leadership PAC' , f"LD-203 person {l['who']}", '', '', ''])
for k in KEYS:
    for r in (REC[k].get('leads_with_verdicts') or {}).get('outside_rows', []):
        if r['kind'] == 'LD-203 FECA':
            for o in other:
                if o[0] == k and o[1].startswith('lobbyist') and o[2] == r['date']:
                    o[4] = r['recipient']
                    o[6] = r['giver'].title()
                    o[7] = r['address_of_the_very_page']
w('other_money.tsv', ['member', 'channel', 'date', 'usd', 'recipient', 'record', 'person', 'source', 'recipient_date'], other)

# filed with another employer: not counted (both directions, A6)
nc = []
for k in KEYS:
    for r in (REC[k].get('not_counted_with_reasons') or {}).get('gk_other_employer_all', []):
        nc.append([k, r['giver'], r['date'], r['amount'], r['employer_on_this_line'], r['committee_id'], r['counted_on_cards'],
                   'audit A29 recount of the filings on disk: 115 lines in this name with any employer and any address; 94 filed with Anthropic (57 committees); '
                   'of the lines at the same address as this one, 68 filed with Anthropic (41 committees), all dated Oct. 28, 2025 or later; the same address is filed '
                   'with METR in Mar.-Apr. 2025 and on Sept. 8, 2025. The v1 figure "115 lines with Anthropic" was wrong. Name and address never printed on a card.'])
w('not_counted.tsv', ['member', 'giver', 'date', 'usd', 'employer_on_this_line', 'committee_id', 'why_not_counted', 'what_the_filings_show'], nc)

# joint committee: what it reported passing on (Crawford)
jfc = []
for k in KEYS:
    for r in REC[k].get('jfc_share') or []:
        jfc.append([k, r['jfc'], f"{r['given']:.2f}", f"{r['reported_to_own_committees']:.2f}", f"{r['reached']:.2f}"])
w('jfc.tsv', ['member', 'jfc_id', 'employees_gave', 'reported_to_own_committees', 'reached'], jfc)

# ---------------- ranks and the committee
w('ranks.tsv', ['member', 'bioguide', 'counted', 'own_doc', 'own_upto', 'direct', 'joint', 'own_campaign', 'own_lpac', 'in_no_report', 'people', 'gifts', 'largest_gift',
                'rank_counted', 'printed_rank_text', 'placement'],
  [[k, RANK[k]['bioguide'], RANK[k]['counted'], RANK[k]['own_doc'], RANK[k]['own_upto'], RANK[k]['direct'], RANK[k]['joint'], RANK[k]['own_campaign'], RANK[k]['own_lpac'],
    RANK[k]['in_no_report'], RANK[k]['people'], RANK[k]['gifts'], RANK[k]['largest_gift'], RANK[k]['rank_counted'], RANK[k]['printed_rank_text'], RANK[k]['placement']] for k in KEYS])

yml = html.unescape(re.sub(r'<[^>]+>', '', (P / 'cl-committee-membership-current.html').read_text(errors='replace')))
i = yml.find('\nHLIG:')
blk = yml[i + 1:]
blk = blk[:re.search(r'\n[A-Z]{4}[0-9]*:', blk[5:]).start() + 5]
BYB = {r['bioguide']: r for r in RANK.values()}
com = []
for m in re.finditer(r'- name: (.*)\n((?:  .*\n?)+)', blk):
    body = m.group(2)
    b = re.search(r'bioguide: (\w+)', body).group(1)
    title = (re.search(r'title: (.*)', body) or [None, ''])[1]
    party = re.search(r'party: (\w+)', body).group(1)
    r = BYB.get(b)
    com.append([b, m.group(1), party, title, (r or {}).get('key', ''), (r or {}).get('counted', ''), (r or {}).get('rank_counted', ''),
                'voting member (in the 433)' if r else 'not in the 433 voting members (delegate)'])
w('committee_members.tsv', ['bioguide', 'name_as_listed', 'side', 'title', 'key', 'counted', 'house_rank', 'basis'], com)

house = [float(r['counted'] or 0) for r in RANK.values() if r['chamber'] == 'H' and not r['is_candidate']]   # members only (a candidate set is excluded)
w('house_counted.tsv', ['n_house', 'n_with_any', 'max'], [[len(house), sum(1 for v in house if v > 0), f'{max(house):.2f}']])

# ---------------- bills
CC = {(r['member_key'], r['bill']): r for r in rd(M / 'bills/companion_counts.tsv')}
NB = {(r['key'], r['bill']): r for r in rd(M / 'bills/member_named_bills.tsv')}
ARB = rd(M / 'bills/anthropic_report_bills.tsv')
REP = {}
for r in ARB:
    REP.setdefault(r['uuid'], {'registrant': r['registrant'], 'in_house': r['in_house'], 'year': r['year'], 'quarter': r['quarter'], 'posted': r['posted'], 'bills': set()})
    REP[r['uuid']]['bills'].add(r['bill'])
PLAIN = {   # plain words: each paired with the source phrase it rests on (checked against the BILLSTATUS file in checks.py)
    'H.R. 3447': ('location checks built into advanced chips before export', 'location verification before the product is exported'),
    'H.R. 5885': ('U.S. buyers first in line before AI chips are licensed to countries of concern', 'certify that United States persons have priority in acquiring those chips'),
    'H.R. 6875': ('a license to export certain advanced chips', 'require a license for the export, reexport, or in-country transfer of certain integrated circuits'),
    'H.R. 8170': ('export limits on chipmaking equipment', 'export restrictions on certain semiconductor manufacturing equipment'),
}
bills, rep_rows = [], {}
for (k, b), c in sorted(CC.items(), key=lambda x: NB.get((x[0][0], x[0][1]), {}).get('role_date', '')):
    if k not in KEYS:
        continue
    nb = NB[(k, b)]
    uu = c['a_uuids_own'].split() + c['a_uuids_companion_only'].split()
    for u in uu:
        rep_rows.setdefault(u, set()).add(b)
    bills.append([k, b, nb['code'], c['family'], nb['title'], c['role'], nb['role_date'], nb['original'], nb['introduced'], c['companion'],
                  c['a_own'], c['a_companion_only'], c['a_either'], c['a_either_in_house'], c['a_either_outside'], c['a_quarters_either'],
                  c['n_either'], ' '.join(uu), PLAIN[b][0], PLAIN[b][1]])
w('bills.tsv', ['member', 'bill', 'code', 'family', 'title', 'role', 'role_date', 'original_cosponsor', 'introduced', 'companion', 'anthropic_reports_own_number',
                'anthropic_reports_companion_only', 'anthropic_reports_either', 'in_house', 'outside', 'quarters', 'nvidia_reports_either', 'report_uuids', 'plain', 'plain_source_phrase'], bills)
reps = []
for u, bs in sorted(rep_rows.items(), key=lambda x: REP[x[0]]['posted']):
    r = REP[u]
    reps.append([u, r['registrant'], r['in_house'], r['year'], r['quarter'], r['posted'], '; '.join(sorted(r['bills'])), '; '.join(sorted(bs)),
                 f'pages/ld2-{u}.html' if (P / f'ld2-{u}.html').exists() else ''])
w('reports.tsv', ['uuid', 'registrant', 'in_house', 'year', 'quarter', 'posted', 'bills_named_in_project_table', 'crawford_bills_or_companion', 'saved_page'], reps)

# the members' other AI bills that no report names (member_subject_bills.tsv)
sub = [r for r in rd(M / 'bills/member_subject_bills.tsv') if r['member_key'] in KEYS]
import xml.etree.ElementTree as ET, zipfile
def status_root(src):   # a status file path, or 'zip!member'
    src = str(src)
    if '!' in src:
        z, mem = src.split('!', 1)
        return ET.fromstring(zipfile.ZipFile(ROOT / z).read(mem)).find('bill')
    return ET.parse(ROOT / src).getroot().find('bill')
def short_title(src):   # v6 (audit-r2 story finding, H.R. 3514): the bill's short title as introduced, from its status file
    x = status_root(src)
    st = [t.findtext('title') for t in x.findall('titles/item') if (t.findtext('titleType') or '').startswith('Short Title(s) as Introduced')]
    return st[0] if st else x.findtext('title')
w('subject_bills.tsv', ['member', 'bill', 'role', 'date', 'original', 'subject', 'subject_phrase', 'named_own', 'named_companion', 'status_source', 'short_title'],
  [[r['member_key'], r['bill'], r['role'], r['date'], r['original'], r['rules'], r['ai_phrase'] or r['chip_exports_phrase'], r['named_own'], r['named_companion'], r['status_source'],
    short_title(r['status_source'])] for r in sub])

# the LD-2 census of Anthropic reports saved by lane mt6-crawford: which name the committee's bills, H.R. 2683 and the intelligence authorizations
cen = []
for f in sorted(glob.glob(str(M / 'lanes/mt6-crawford/pages/ld2-*.html'))):
    t = norm(page_text(f))
    cen.append([Path(f).name, sha(f), 'yes' if re.search('anthropic', t, re.I) else 'no',
                'yes' if re.search(r'H\.?\s?R\.?\s?9624\b', t) else 'no', 'yes' if re.search(r'H\.?\s?R\.?\s?5167\b', t) else 'no',
                'yes' if re.search(r'S\.?\s?4615\b', t) else 'no', 'yes' if re.search(r'H\.?\s?R\.?\s?2683\b|Remote Access Security', t, re.I) else 'no',
                'yes' if re.search(r'H\.?\s?R\.?\s?6875\b', t) else 'no',
                (re.match(r'\s*(LD-[12]) Disclosure Form', t) or re.search(r'(LD-[12]) Disclosure Form', t)).group(1),
                'yes' if re.search(r'9\. Check if this filing amends a previously filed version of this report\s*<input type="checkbox" disabled checked', Path(f).read_text(errors='replace')) else 'no'])   # v5 (card 3 re-read): registration (LD-1) or quarterly report (LD-2)
w('ld2_census.tsv', ['file', 'sha256', 'names_anthropic', 'names_hr9624', 'names_hr5167', 'names_s4615', 'names_hr2683_or_remote_access', 'names_hr6875_control', 'form', 'amends'], cen)

# ---------------- quotations (each checked word for word against its page or posts_all.tsv)
POSTS = ROOT / 'research/posts-study-20261126/posts_all.tsv'
prow = {}
pall = []
for r in csv.DictReader(open(POSTS, newline='', encoding='utf-8'), delimiter='\t'):
    if r['bioguide'] in KEYS.values():
        pall.append(r)
        prow[r['url']] = r
qs = []
for q in rd(HERE / 'tools/quotes_spec.tsv'):
    src = q['source']
    if src.startswith('posts_all.tsv#'):
        r = prow[src.split('#', 1)[1]]
        text = r['text']
        url = r['url']
        shaw = sha(POSTS)
    else:
        text = page_text(P / src)
        url = next((s['url'] for s in rd(P / 'SOURCES.tsv') if s['file'] == src), '')
        shaw = sha(P / src)
    found = norm(q['quote']) in norm(text)
    qs.append([q['qid'], q['who'], q['date'], q['kind'], q['venue'], src, url, shaw, 'yes' if found else 'NO', q['quote']])
w('quotes.tsv', ['qid', 'who', 'date', 'kind', 'venue', 'source', 'url', 'source_sha256', 'found_word_for_word', 'quote'], qs)

# ---------------- posts naming Huang / Nvidia / chips (text read by regex; the unaudited stance column is never used)
PAT = re.compile(r'huang|jensen|nvidia|\bchips?\b|semiconductor|export control|megaspeed|lutnick', re.I)
pp = []
span = {}
for r in pall:
    k = [x for x, b in KEYS.items() if b == r['bioguide']][0]
    span.setdefault(k, []).append(r['date'])
    t = (r['text'] or '') + ' ' + (r['quoted_text'] or '')
    if PAT.search(t):
        pp.append([k, r['date'], r['handle'], r['is_repost'], r['url'], ' '.join(sorted({m.lower() for m in PAT.findall(t)})), norm(r['text'])[:400]])
w('posts_matched.tsv', ['member', 'date', 'handle', 'is_repost', 'url', 'words_matched', 'text_start'], pp)
w('posts_span.tsv', ['member', 'rows', 'first', 'last'], [[k, len(v), min(v), max(v)] for k, v in span.items()])

# ---------------- hearing sources
w('hearing_sources.tsv', ['what', 'date', 'source_file', 'source_url', 'quote_id', 'official'],
  [['the three chairmen’s first joint letter to Huang (dated Nov. 4, released Nov. 5; v5, cross-check X02)', '2026-11-04', 'hfac-20261104-letter.pdf', 'see pages/SOURCES.tsv', 'D3', 'committee'],
   ['Moolenaar and Krishnamoorthi’s earlier letter to Huang (Select Committee on China)', '2025-04-16', 'chinaselect-20250416-nvidia-letter.pdf', 'see pages/SOURCES.tsv', 'D0', 'committee'],
   ['Huang agrees: transcribed interview Dec. 1; Teter Dec. 2', '2026-11-17', 'hpsci-20261117-huang-agree.html', 'https://intelligence.house.gov/2026/11/17/jensen-huang-and-nvidia-agree-to-appear-before-congress/', 'D1', 'committee'],
   ['same, Foreign Affairs release', '2026-11-17', 'hfac-20261117-huang-agree.html', 'https://foreignaffairs.house.gov/news/press-releases/jensen-huang-and-nvidia-agree-to-appear-before-congress', 'D1', 'committee'],
   ['confirmed after reinstatement', '2026-11-23', 'hpsci-20261123-reinstatement.html', 'https://intelligence.house.gov/2026/11/23/statement-on-jensen-huangs-reinstatement-at-nvidia/', 'D2', 'committee']])
# ---------------- v5 (cross-check X09): H.R. 9624's actions, from its bill status file
import xml.etree.ElementTree as ET
_b = ET.parse(P / 'BILLSTATUS-119hr9624.xml').getroot().find('bill')
_acts, _seen = [], set()
for a in _b.findall('actions/item'):
    k = (a.findtext('actionDate'), a.findtext('text'))
    if k not in _seen:
        _seen.add(k); _acts.append([k[0], k[1], a.findtext('type') or '', 'pages/BILLSTATUS-119hr9624.xml'])
w('hr9624_actions.tsv', ['date', 'action', 'type', 'source'], sorted(_acts))
print('tables written:', len(list(T.glob('*.tsv'))))

# ---------------- reconciliation with the published chairmen repository (<owner's machine>/huang-three-chairmen-ties; read only)
# v2: the repository was republished (v4, 2026-11-29 22:20 CST); its tables are read by column name, as they stand now.
REPO = Path((_RCH + '/research'))
eg = [r for r in csv.DictReader(open(REPO / 'employee_gifts.csv', newline='')) if r['member'] == 'crawford' and r['side'] == 'anthropic']
lg = [r for r in csv.DictReader(open(REPO / 'lobbyist_gifts.csv', newline='')) if r['member'] == 'crawford']
ti = [r for r in csv.DictReader(open(REPO / 'nv13_ties.csv', newline=''))]
here_tr = {r[10] for r in gifts if r[0] == 'crawford'}
repo_tr = {re.search(r'tran (\S+)', r['file_line']).group(1) for r in eg}
rec = [['crawford', 'employees’ own gifts', f"{sum(float(r['usd']) for r in eg):.2f}", f"{sum(float(r[3]) for r in gifts if r[0] == 'crawford'):.2f}",
        'lines here, not in the repository: ' + ('; '.join(sorted(here_tr - repo_tr)) or 'none') + ' | lines in the repository, not here: ' + ('; '.join(sorted(repo_tr - here_tr)) or 'none'),
        'same lines (the repository v4 adds the line filed “ANTRHOPIC”; its v1 README gave $42,000 without it)']]
for r in lg:
    named = r['lobbyist_listed'] == 'yes'
    rec.append(['crawford', f"lobbyist gift ({r['side']}, {'lobbyist listed for the client' if named else 'firm registered for the client; lobbyist not listed for it'})", r['amount_usd'],
                f"{sum(float(o[3]) for o in other if o[0] == 'crawford' and o[1].startswith('lobbyist') and o[2] == r['date']):.2f}",
                f"{r['item']} {r['date']} {r['registrant']} for {r['client']} to {r['payee']}",
                'this set counts only a lobbyist named for Anthropic on the filing for the quarter of the gift; the other basis is the repository’s'])
for r in ti:
    if r.get(list(r.keys())[1]) == 'crawford' and 'ari' in ','.join(r.values()).lower() and 'PAC' in ','.join(r.values()):
        vals = list(r.values())
        rec.append(['crawford', 'PAC of Americans for Responsible Innovation (the repository’s “network” basis: groups Open Philanthropy has funded)', vals[7], '0.00',
                    f'{vals[0]} {vals[8]}: {vals[6]}', 'outside this set’s Anthropic scope (a group’s own PAC, not Anthropic, its employees or its lobbyists)'])
w('reconcile_chairmen_repo.tsv', ['member', 'item', 'repository_usd', 'this_set_usd', 'lines', 'reason'], rec)

# ---------------- v4: the nvidia session's lobbying read (read only): reports naming Crawford's bills by any route
NVR = Path((_RNV + '/research/nv13_v4_20261130/lobbying/rows/reports_naming_bills.tsv'))
nvr = [r for r in csv.DictReader(open(NVR, newline='', encoding='utf-8'), delimiter='\t') if r['unit'] == 'crawford' and r['status'] == 'found']
cbills = {b[1] for b in bills if b[0] == 'crawford'}
our = {u for b in bills if b[0] == 'crawford' for u in b[17].split()}
un = []
for r in nvr:
    if r['bill'] in cbills and not r['how_named'].startswith(('own number', 'companion number')):
        un.append([r['row_id'], r['side'], r['bill'], r['how_named'], r['uuid'], r['registrant'], r['year'], r['quarter'], r['posted'][:10], r['passage'][:200],
                   f'pages/ld2-{r["uuid"]}.html' if (P / f'ld2-{r["uuid"]}.html').exists() else 'nvidia read only (' + NVR.name + ' sha256 ' + sha(NVR)[:12] + ')'])
w('bill_reports_no_number.tsv', ['nvidia_row', 'side', 'bill', 'how_named', 'uuid', 'registrant', 'year', 'quarter', 'posted', 'passage', 'saved_page'], un)
nv_a = {r['uuid'] for r in nvr if r['side'] == 'anthropic' and r['bill'] in cbills}
nv_a_any = {r['uuid'] for r in nvr if r['side'] == 'anthropic'}
w('reconcile_nvidia_read.tsv', ['item', 'this_set', 'nvidia_read', 'difference', 'reason'],
  [['Anthropic reports naming at least one of Crawford’s 4 chip bills', str(len(our)), str(len(nv_a)), ' '.join(sorted(nv_a - our)) or 'none',
    'this set counts a report that names the bill or its Senate companion by number; the nvidia read also counts a report naming the act by name only or as a Senate '
    'amendment (both GAIN AI Act, 2025 Q3-Q4); the card states those 2 apart'],
   ['Anthropic reports naming any bill of Crawford’s by any route (incl. S. 4615 for H.R. 9624)', '', str(len(nv_a_any)), ' '.join(sorted(nv_a_any - our)) or 'none',
    'the nvidia read’s 12; S. 4615’s report (812e5787) is already among this set’s 10 through the chip bills'],
   ['reports naming all four bills', '0', '0', '', 'no report names all four (both reads); the card headline is worded so it cannot be read otherwise']])


# ================= v6 (audit-r2 fix round): tables behind the v6 wording, each from a saved page
THROUGH = '2026-10-20'
def _api(side):
    seen = {}
    for f in sorted(P.glob(f'lda-api-{side}-*.json')):
        for r in json.loads(f.read_text())['results']:
            seen[r['filing_uuid']] = r
    return [r for r in seen.values() if r['dt_posted'][:10] <= THROUGH]
def _atext(r):
    return ' '.join((a.get('description') or '') for a in r['lobbying_activities'])
def _pat(b):
    k, n = b.split(' ')
    return re.compile((r'\bH\.?\s?R\.?\s?' if k == 'H.R.' else r'(?<![A-Za-z.])S\.?\s?') + n + r'\b')
CODE = re.compile(r'^(hr|s|hres|sres|hjres|sjres|hconres|sconres)(\d+)$')
LAB = {'hr': 'H.R.', 's': 'S.', 'hres': 'H.Res.', 'sres': 'S.Res.', 'hjres': 'H.J.Res.', 'sjres': 'S.J.Res.', 'hconres': 'H.Con.Res.', 'sconres': 'S.Con.Res.'}
BILLRX = re.compile(r'\b(H\.?\s?R\.?|S\.?|H\.?\s?J\.?\s?Res\.?|S\.?\s?J\.?\s?Res\.?|H\.?\s?Res\.?|S\.?\s?Res\.?|H\.?\s?Con\.?\s?Res\.?|S\.?\s?Con\.?\s?Res\.?)\s?(\d{1,5})\b')
def _key(lab, n):
    return re.sub(r'[\s.]', '', lab).lower() + str(int(n))

# (1) Himes: every bill he sponsored or cosponsored (bills/member_bill_roles.tsv, roles through its last row) against every bill any Anthropic filing names,
#     by its own number or by a related bill in its status file (companions), and by short title against the Senate bills the filings name.
anth = _api('anthropic')
named = {}
for r in anth:
    for m in BILLRX.finditer(_atext(r)):
        named.setdefault(_key(m.group(1), m.group(2)), set()).add(r['filing_uuid'])
ntitle = {}
for r in anth:   # "S.5051 - AI AGENT Act of 2026; ..." : the title as the filing prints it
    for m in re.finditer(r'\b(S|H\.R\.)\s?\.?(\d{1,5})\s+-\s+([^;]+)', _atext(r)):
        ntitle.setdefault(_key(m.group(1), m.group(2)), m.group(3).strip())
def tnorm(t):
    return re.sub(r'\s+', ' ', re.sub(r'\b(of )?20\d\d\b', '', re.sub(r'[^a-z0-9 ]', ' ', (t or '').lower()))).strip()
ntn = {tnorm(t): k for k, t in ntitle.items()}
hb = []
for r in rd(M / 'bills/member_bill_roles.tsv'):
    if r['bioguide'] != KEYS['himes']:
        continue
    x = status_root(r['status_source'])
    rel = sorted({_key(LAB[i.findtext('type').lower()], i.findtext('number')) for i in x.findall('relatedBills/item')
                  if i.findtext('congress') == '119' and (i.findtext('type') or '').lower() in LAB})
    sts = [t.findtext('title') for t in x.findall('titles/item') if 'Short Title' in (t.findtext('titleType') or '')] + [x.findtext('title')]
    own = r['code'].lower()
    hit_own = sorted(named.get(own, ()))
    hit_rel = sorted({u for k in rel for u in named.get(k, ())})
    hit_title = sorted({ntn[tnorm(t)] for t in sts if tnorm(t) in ntn})
    hb.append([r['bill'], r['code'], r['role'], r['date'], ' '.join(rel), (sts[0] or '')[:120], len(hit_own), len(hit_rel), ' '.join(hit_title), r['status_source']])
w('himes_bills_vs_reports.tsv', ['bill', 'code', 'role', 'date', 'related_bills_119', 'short_or_title', 'anthropic_filings_naming_own_number',
                                  'anthropic_filings_naming_a_related_bill', 'title_matched_bills_named', 'status_source'], hb)
w('anthropic_bills_named.tsv', ['bill_key', 'filings', 'title_as_printed'], [[k, len(v), ntitle.get(k, '')] for k, v in sorted(named.items())])

# (2) Nvidia: filings naming each of Crawford's bills (all versions) against reports (an amended report replaces its original; one per registrant, client, year, quarter)
nv = _api('nvidia')
def _latest(rs):
    by = {}
    for r in sorted(rs, key=lambda r: r['dt_posted']):
        by[(r['registrant']['id'], r['client']['id'], r['filing_year'], r['filing_period'])] = r
    return list(by.values())
nvl = _latest(nv)
nvrows = []
for b in [x for x in bills if x[0] == 'crawford']:
    num, comp = b[1], b[9]
    f_all = [r for r in nv if _pat(num).search(_atext(r)) or _pat(comp).search(_atext(r))]
    f_lat = [r for r in nvl if _pat(num).search(_atext(r)) or _pat(comp).search(_atext(r))]
    nvrows.append([num, comp, len(f_all), sum(1 for r in f_all if r['filing_type'].endswith('A')), len(f_lat), b[16],
                   ' '.join(sorted(r['filing_uuid'][:8] + ':' + r['filing_type'] for r in f_all))])
w('nvidia_filings_vs_reports.tsv', ['bill', 'companion', 'filings_any_version', 'of_which_amendments', 'reports_latest_version', 'bills_tsv_nvidia_reports', 'filings'], nvrows)

# (3) the two lobbyists' gifts to Crawford's committees in 2026 Q2 (LD-203), and whether the firm's Anthropic LD-2 for that quarter lists the lobbyist
QMAP = {1: 'first_quarter', 2: 'second_quarter', 3: 'third_quarter', 4: 'fourth_quarter'}
lob = []
for line in (P / 'ld203-items-three.jsonl').read_text().splitlines():
    d = json.loads(line)
    if d['filing_uuid'] not in ('8aa234bf-7fa3-4534-a2a4-1fca4a3292be', 'e86ac139-8912-4b46-83bd-7558e5fed401'):
        continue
    who = f"{d['lobbyist']['first_name'].title()} {d['lobbyist']['last_name'].title()}"
    reg = d['registrant']['name']
    for it in d['contribution_items_matching']:
        q = (int(it['date'][5:7]) - 1) // 3 + 1
        ld2 = [r for r in anth if r['registrant']['name'] == reg and r['filing_year'] == int(it['date'][:4]) and r['filing_period'] == QMAP[q]]
        listed = sorted({f"{(l['lobbyist']['first_name'] or '').title()} {(l['lobbyist']['last_name'] or '').title()}" for r in ld2 for a in r['lobbying_activities'] for l in a['lobbyists']})
        lob.append([d['filing_uuid'], who, reg, it['date'], it['amount'], it['payee_name'], f"{it['date'][:4]} Q{q}", ' '.join(r['filing_uuid'][:8] for r in ld2),
                    '; '.join(listed), 'yes' if who in listed else 'no'])
w('lobbyist_basis.tsv', ['ld203_uuid', 'lobbyist', 'firm', 'date', 'usd', 'payee', 'quarter', 'firm_anthropic_ld2_that_quarter', 'lobbyists_listed_on_it', 'listed'], lob)

# (4) Himes for Congress, Q3 2025 (FEC 1920779): the Bills redesignation memo lines (net zero)
memo = []
for line in (P / 'fec-1920779.fec').read_bytes().decode('latin-1').split('\n'):   # not splitlines(): it splits on the FEC field separator 0x1c
    f = line.split('\x1c')
    if f[0].startswith('SA11AI') and len(f) > 25 and f[7] == 'Bills' and f[8] == 'Steven':
        memo.append([f[2], f[3], f[17], f[18], f[19], f[20], f[23], f[24], 'X' if 'X' in [v.strip() for v in f[25:]] else '',
                     next((v.strip() for v in reversed(f) if v.strip().startswith('*')), '')])
w('himes_memo_lines.tsv', ['tran_id', 'back_ref', 'election_code', 'election_other', 'date', 'usd', 'employer', 'occupation', 'memo_flag', 'memo_text'], memo)

# (5) people named on the cards: title and committee as the saved pages print them
PEOPLE = [('Brian Mast', 'Chairman, House Committee on Foreign Affairs', 'chinaselect-20261112-letter-reading.txt', 'Brian J. Mast, Chairman, House Committee on Foreign Affairs'),
          ('John Moolenaar', 'Chairman, House Select Committee on the CCP', 'chinaselect-20261112-letter-reading.txt', 'John Moolenaar, Chairman, House Select Committee on the CCP'),
          ('Rick Crawford', 'Chairman, House Permanent Select Committee on Intelligence', 'chinaselect-20261112-letter-reading.txt', 'Chairman, House Permanent Select Committee on Intelligence'),
          ('Howard Lutnick', 'Commerce Secretary', 'aol-20261115-crawford-thehill.html', 'Commerce Secretary Howard Lutnick'),
          ('Howard Lutnick', 'Commerce Secretary', 'fox-20261122-live.html', 'Commerce Secretary Howard Lutnick')]
w('people_named.tsv', ['name', 'title_as_printed', 'page', 'phrase', 'found'],
  [[a, b, c, d, 'yes' if norm(d) in norm(page_text(P / c)) else 'no'] for a, b, c, d in PEOPLE])
