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
# v11 (audit-r6 read_n hpsci-4-48/-52; brief B1): the members' chip-export bills that the project table misses (chip-bills-gap-20261130 leaders.tsv:
#      H.R. 6322 for Crawford). A bill named in no report enters with zero counts; its plain words rest on its CRS summary (checked against the status file).
PLAIN['H.R. 6322'] = ('rewards for export-control whistleblowers',
                      'whistleblower incentive program and establishes whistleblower protections for individuals who provide information')
have = {(b[0], b[1]) for b in bills}
CGL = rd(P / 'chipgap-leaders.tsv')
for r in sorted([r for r in CGL if r['leader'] in KEYS], key=lambda r: r['date']):
    if (r['leader'], r['bill']) in have:
        old = next(b for b in bills if b[0] == r['leader'] and b[1] == r['bill'])
        assert old[6] == r['date'] and int(old[12]) == int(r['anthropic_reports_naming_family']) - (2 if r['bill'] == 'H.R. 5885' else 0), (r['bill'], old[6], old[12])   # H.R. 5885: the measure counts the 2 by title only
        assert int(old[16]) == int(r['nvidia_reports_naming_family']), r['bill']
        continue
    assert r['anthropic_reports_naming_family'] == '0' and r['nvidia_reports_naming_family'] == '0', 'a bill added here is named in no report (brief B1)'
    import xml.etree.ElementTree as ET
    x = ET.parse(P / f'BILLSTATUS-119{r["bill"].replace("H.R. ", "hr").replace("S. ", "s")}.xml').getroot().find('bill')
    cos = [c for c in x.findall('cosponsors/item') if c.findtext('bioguideId') == KEYS[r['leader']]]
    assert len(cos) == 1 and cos[0].findtext('sponsorshipDate') == r['date']
    rel = [f'{"S." if i.findtext("type") == "S" else "H.R."} {i.findtext("number")}' for i in x.findall('relatedBills/item')]
    bills.append([r['leader'], r['bill'], r['bill'].replace('H.R. ', 'hr').replace('S. ', 's'), r['family'], r['title'], 'cosponsor', r['date'],
                  str(cos[0].findtext('isOriginalCosponsor') == 'True'), x.findtext('introducedDate'), '; '.join(rel), '0', '0', '0', '0', '0', '', '0', '',
                  PLAIN[r['bill']][0], PLAIN[r['bill']][1]])
assert sorted(b[1] for b in bills if b[0] == 'crawford') == sorted(r['bill'] for r in CGL if r['leader'] == 'crawford') and not [b for b in bills if b[0] == 'himes']
bills.sort(key=lambda b: (b[0], b[6]))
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
THROUGH = '2026-10-21'   # v7 (audit-r3 read_n): the last filing on file, Navigators Global's Q3 2026 report for Anthropic (7b077098), posted Oct. 21, 2026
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
# v12 (audit-r7 read_s r7s-006): Nvidia's total by the card's own rule (a report naming any of Crawford's chip-export bills or its Senate companion by number,
#      latest version, each report once), beside Anthropic's 10
nvany = {}
for b in [x for x in bills if x[0] == 'crawford']:
    f_lat = [r for r in nvl if _pat(b[1]).search(_atext(r)) or (b[9] and _pat(b[9]).search(_atext(r)))]
    assert len(f_lat) == int(b[16]), (b[1], len(f_lat), b[16])
    for r in f_lat:
        nvany.setdefault(r['filing_uuid'], (r, set()))[1].add(b[1])
w('nvidia_reports_any.tsv', ['uuid', 'registrant', 'year', 'period', 'posted', 'filing_type', 'crawford_bills_named'],
  [[u, r['registrant']['name'], r['filing_year'], r['filing_period'], r['dt_posted'][:10], r['filing_type'], '; '.join(sorted(bs))] for u, (r, bs) in sorted(nvany.items(), key=lambda x: x[1][0]['dt_posted'])])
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


# ================= v7 (audit-r3 fix round): tables behind the v7 wording, each from a saved page
# (a) the lobbyist's gift dated by the receiving committee (the set's rule for a person's gift): Rural America Counts PAC's own report, FEC 1976862
fec = (P / 'fec-1976862.fec').read_bytes().decode('latin-1').split('\n')
kl = [l.split('\x1c') for l in fec if l.startswith('SA11A') and '"KEISER"' in l]
assert len(kl) == 1, 'one Keiser line in FEC 1976862'
k_date = f'{kl[0][19][:4]}-{kl[0][19][4:6]}-{kl[0][19][6:]}'
assert abs(float(kl[0][20]) - 3500) < 0.01 and 'NAVIGATORS' in kl[0][23]
om = rd(T / 'other_money.tsv')
for o in om:
    o['ld203_date'] = o['date'] if o['channel'].startswith('lobbyist') else ''
    if o['channel'].startswith('lobbyist'):
        o['date'] = k_date
        o['recipient_date'] = k_date
        o['source'] = (o['source'] + ' | receiving committee: Rural America Counts PAC, FEC 1976862 ' + kl[0][2] + ', dated ' + k_date).strip(' |')
w('other_money.tsv', list(om[0].keys()), [list(o.values()) for o in om])

# (b) the lobbying filings on file, each side: count and the last posted
def _onfile(side):
    seen = {}
    for f in sorted(P.glob(f'lda-api-{side}-*.json')):
        for r in json.loads(f.read_text())['results']:
            seen[r['filing_uuid']] = r
    last = max(seen.values(), key=lambda r: r['dt_posted'])
    return [side, len(seen), last['dt_posted'], last['dt_posted'][:10], last['filing_uuid'], last['registrant']['name'], last['filing_type']]
w('lda_on_file.tsv', ['side', 'filings_in_api_listing', 'last_posted_as_printed', 'last_posted_date', 'last_uuid', 'last_registrant', 'last_type'],
  [_onfile('anthropic'), _onfile('nvidia')])

# (c) the chairmen's four bills (Nov. 12 release), both companies' lobbying reports naming each by number or companion number
#     (latest version of each report; the first posted date of a report naming it)
QT = {r['qid']: r['quote'] for r in rd(T / 'quotes.tsv')}
FOURB = [('AI OVERWATCH Act', 'H.R. 6875', 'S. 4456'), ('Chip Security Act', 'H.R. 3447', 'S. 1705'), ('MATCH Act', 'H.R. 8170', 'S. 4281'),
         ('Remote Access Security Act', 'H.R. 2683', 'S. 3519')]   # S. 3519: the companion as Nvidia's reports pair it ("H.R. 2683/S. 3519"); H.R. 2683's status file lists no related bill
anl = _latest(_api('anthropic')); nvl2 = _latest(_api('nvidia'))
four = []
for fam, num, comp in FOURB:
    a = [r for r in anl if _pat(num).search(_atext(r)) or _pat(comp).search(_atext(r))]
    n = [r for r in nvl2 if _pat(num).search(_atext(r)) or _pat(comp).search(_atext(r))]
    cr = next((b for b in bills if b[0] == 'crawford' and b[1] == num), None)
    four.append([fam, num, comp, 'yes' if fam in QT['C2'] else 'no', 'yes' if fam in QT['A1'] else 'no', 'yes' if cr else 'no',
                 len(a), min((r['dt_posted'][:10] for r in a), default=''), len(n), min((r['dt_posted'][:10] for r in n), default=''),
                 cr[12] if cr else '', cr[16] if cr else ''])
for r in four:   # the API count equals the project table for Crawford's bills
    if r[5] == 'yes':
        assert str(r[6]) == str(r[10]) and str(r[8]) == str(r[11]), r
w('chairmen_four_both_sides.tsv', ['family', 'bill', 'companion', 'in_chairmen_nov12', 'in_heck_nov22', 'crawford_cosponsor', 'anthropic_reports', 'anthropic_first_posted',
                                   'nvidia_reports', 'nvidia_first_posted', 'bills_tsv_anthropic', 'bills_tsv_nvidia'], four)

# (d) Himes's bills (own number and related bills) against Nvidia's reports too (rule: Nvidia's side stated or said not searched)
nnamed = {}
for r in _api('nvidia'):
    for m in BILLRX.finditer(_atext(r)):
        nnamed.setdefault(_key(m.group(1), m.group(2)), set()).add(r['filing_uuid'])
hbn = []
for r in rd(T / 'himes_bills_vs_reports.tsv'):
    keys = [r['code'].lower()] + r['related_bills_119'].split()
    hbn.append([r['bill'], len({u for k in keys for u in nnamed.get(k, ())})])
cbn = sorted({u for b in bills if b[0] == 'crawford' for k in (b[2], re.sub(r'[\s.]', '', b[9]).lower()) for u in nnamed.get(k, ())})   # control: Crawford's bills are found
w('himes_bills_vs_nvidia.tsv', ['bill', 'nvidia_filings_naming_it_or_a_related_bill'], hbn + [['CONTROL: Crawford’s four chip-export bills', len(cbn)]])

# (e) Anthropic's PAC: members it gave to on each day it gave to these two (pack table hard_money.csv, distinct member ids)
HMF = ROOT / 'research/hard_money.csv'
with open(HMF, newline='') as f:
    next(f)
    hm = [r for r in csv.DictReader(f) if r['payer_id'] == 'C00946111']
apd = []
for o in om:
    if o['channel'].startswith('AnthroPAC'):
        ms = sorted({r['member_bioguide'] for r in hm if r['date'] == o['date'] and r['member_bioguide']})
        apd.append([o['member'], o['date'], o['usd'], o['recipient_date'], len(ms), ' '.join(ms), f'research/hard_money.csv sha256 {sha(HMF)[:16]}'])
        assert KEYS[o['member']] in ms
w('anthropac_same_day.tsv', ['member', 'pac_date', 'usd', 'recipient_date', 'members_given_that_day', 'bioguides', 'source'], apd)

# (f) plain words: terms defined on the cards, each from a saved page
TERMS = [('Megaspeed', 'Megaspeed International, a Singapore-based company formerly led by Alice Huang', 'aol-20261115-crawford-thehill.html'),
         ('CCP', 'Select Committee on the Chinese Communist Party', 'hfac-20261117-huang-agree.html'),
         ('NDAA', 'National Defense Authorization Act', 'ld2-d0b9f104-2212-4fcc-8304-5c978c366768.html'),
         ('chairmen report', 'The three chairmen who summoned Huang: the records that tie them to Anthropic', 'chairmen-repo-README.md'),
         ('chairmen report date', 'fourth version (Nov 30, 2026)', 'chairmen-repo-README.md'),
         ('Himes May 12 occasion', 'at the Politico Security Summit', 'meritalk-20260512-himes.html'),
         ('Himes May 12 occasion', 'conflict between the Trump administration and Anthropic', 'meritalk-20260512-himes.html'),
         ('Himes May 12 occasion', 'Rep. Jim Himes, D-Conn., ranking member of the House Intelligence Committee, said at the same event', 'meritalk-20260512-himes.html')]
w('terms.tsv', ['term', 'phrase', 'page', 'found'], [[a, b, c, 'yes' if norm(b) in norm(page_text(P / c)) else 'no'] for a, b, c in TERMS])
print('v7 tables written')
# ------------------------------------------------------------------ v8 (Nvidia's side; AnthroPAC's same-day counts from its own reports)
# (a) gifts from people who list Nvidia as their employer: rows copied from the Nvidia-side measurement (pages/nvidia-side-*.tsv, sha256 in SOURCES.tsv),
#     with the on-filing confirmation of this round (tables/nvidia_confirm.tsv, tools/nvidia_confirm.py)
NVB = {r['member']: r for r in rd(P / 'nvidia-side-by_member.tsv')}
NVC = rd(P / 'nvidia-side-committees_read.tsv')
NVG = rd(P / 'nvidia-side-gifts_nvidia.tsv')
CTL = {r['member']: r for r in rd(P / 'nvidia-side-control_anthropic.tsv')}
CONF = rd(T / 'nvidia_confirm.tsv')
nvs = []
for k in ('crawford', 'himes'):
    b = NVB[k]; cs = [c for c in NVC if c['member'] == k]
    counted = [g for g in NVG if g['member'] == k and g['kind'].startswith('counted')]
    own_mine = [c for c in CONF if c['member'] == k]
    ours = sum(float(r['usd']) for r in rd(T / 'gifts.tsv') if r['member'] == k)
    assert abs(float(CTL[k]['recomputed_usd']) - ours) < 0.005, 'the measurement’s Anthropic control differs from this set'
    nvs.append([k, b['nvidia_counted_usd'], b['nvidia_people'], b['nvidia_gifts'], len(counted), b['nvidia_from_committee_reports_usd'], b['nvidia_conduit_only_usd'],
                b['nvidia_notice_only_usd'], b['nvidia_2020_2024_usd'], b['nvpac_usd'], b['trade_pacs_listing_nvidia_usd'], b['anthropic_counted_usd'], f'{ours:.2f}',
                '; '.join(f"{c['committee']} ({c['kind']}, {c['reports']} reports, {c['covers_from']}..{c['covers_to']})" for c in cs), max(c['covers_to'] for c in cs),
                len(own_mine), sum(int(c['nvidia_lines']) for c in own_mine), sum(int(c['anthropic_lines']) for c in own_mine),
                'pages/nvidia-side-by_member.tsv; nvidia-side-gifts_nvidia.tsv; nvidia-side-committees_read.tsv; tables/nvidia_confirm.tsv'])
cdt = next(c for c in CONF if c['member'] == 'CONDUIT')
w('nvidia_side.tsv', ['member', 'nvidia_usd', 'nvidia_people', 'nvidia_gifts', 'counted_lines_in_gifts_nvidia', 'from_committee_reports_usd', 'conduit_only_usd', 'notice_only_usd',
                      'nvidia_2020_2024_usd', 'nvpac_usd', 'trade_pacs_listing_nvidia_usd', 'anthropic_usd_measurement', 'anthropic_usd_this_set', 'committees_read', 'reports_through',
                      'filings_read_this_round', 'nvidia_lines_on_filings', 'anthropic_lines_on_filings_control', 'source'],
  nvs + [['CONDUIT', '', '', '', '', '', '', '', '', '', '', '', '', cdt['committee'], '', '', cdt['nvidia_lines'], cdt['anthropic_lines'], 'tables/nvidia_confirm.tsv (the measurement’s raw scan of ActBlue and WinRed)']])
# (b) Nvidia's PAC: its Form 1 and its one report (pages/nvpac-*.fec): registration date, coverage, gifts to candidates or committees (lines 23/24/22) vs other spending
def fec_lines(p):
    return [l.split('\x1c') for l in (P / p).read_text(encoding='latin-1').split('\n') if l.strip()]
f1 = next(x for x in fec_lines('nvpac-2009877.fec') if x[0].startswith('F1'))
assert f1[40] == 'NVIDIA Corporation' and re.fullmatch(r'20\d{6}', f1[14])
f3 = next(x for x in fec_lines('nvpac-2022059.fec') if x[0].startswith('F3X'))
sb = [x for x in fec_lines('nvpac-2022059.fec') if x[0].startswith('SB')]
gifts_out = [x for x in sb if x[0][:4] in ('SB22', 'SB23', 'SB24')]
w('nvpac.tsv', ['committee_id', 'name', 'connected_organization', 'form1_date', 'report_cov_from', 'report_cov_through', 'schedule_b_lines', 'gift_lines_22_23_24', 'gift_usd', 'other_lines', 'source'],
  [[f1[1], f1[3], f1[40], f1[14], f3[13], f3[14], len(sb), len(gifts_out), f'{sum(float(x[next(i for i, v in enumerate(x) if re.fullmatch(r"20\d{6}", v)) + 1]) for x in gifts_out):.2f}',
    ';'.join(sorted({x[0] for x in sb})),
    'pages/nvpac-2009877.fec (Form 1); pages/nvpac-2022059.fec (Q3 2026 report)']])
# (c) trade groups whose members include Nvidia: their PACs' gifts to the two (the measurement's own reading of their reports)
PG_ = rd(P / 'nvidia-side-pac_gifts.tsv'); PR_ = rd(P / 'nvidia-side-pac_reports_read.tsv')
w('trade_pacs.tsv', ['pac_id', 'pac', 'reports_read', 'gifts_to_crawford', 'gifts_to_himes', 'gifts_to_others_of_the_eight', 'source'],
  [[pid, nm, sum(1 for r in PR_ if r['pac_id'] == pid), sum(1 for g in PG_ if g['pac_id'] == pid and g['member'] == 'crawford'),
    sum(1 for g in PG_ if g['pac_id'] == pid and g['member'] == 'himes'), sum(1 for g in PG_ if g['pac_id'] == pid and g['member'] not in ('crawford', 'himes')),
    'pages/nvidia-side-pac_reports_read.tsv; nvidia-side-pac_gifts.tsv'] for pid, nm in sorted({(r['pac_id'], r['pac']) for r in PR_}) if 'NVPAC' not in nm])
# (d) Anthropic's PAC on July 7 and Sept. 25, 2026, from its own reports (Schedule B, line by line), each recipient committee mapped to its member:
#     a candidate committee by the candidate id the PAC's line gives, a leadership PAC by its sponsor (FEC committee record, pages/fec-api-committee-*.json, and Form 1),
#     member ids from roster-serving.csv (fec_candidate_ids). Replaces the v7 count from research/hard_money.csv, which holds duplicate rows (80 rows for July 7's 8 gifts).
ros = {}
with open(P / 'roster-serving.csv', newline='') as f:
    next(f)
    for r in csv.DictReader(f):
        for c in re.split(r'[;,\s]+', r['fec_candidate_ids']):
            if c:
                ros[c] = (r['member_bioguide'], r['member_name'])
spons = {}
for fj in sorted(P.glob('fec-api-committee-*.json')):
    d = json.loads(fj.read_text())['results'][0]
    spons[d['committee_id']] = (d.get('designation_full') or '', (d.get('sponsor_candidate_ids') or [''])[0])
apl = []
for fn, day in (('anthropac-2007147.fec', '20260707'), ('anthropac-2031402.fec', '20260925')):
    for x in fec_lines(fn):
        if not x[0].startswith('SB') or day not in x:
            continue
        i = x.index(day); ent = x[5]; cid = x[24]   # FEC 8.5 SB: 24 beneficiary committee id, 26 beneficiary candidate id
        cand = x[26] if ent == 'CCM' else ''
        if ent == 'CCM':
            route, mid = 'campaign committee', cand
        elif spons.get(cid, ('', ''))[1]:
            route, mid = 'leadership PAC', spons[cid][1]
        else:
            route, mid = ('party committee' if ent == 'PTY' else 'other committee (' + (spons.get(cid, ('PAC', ''))[0] or ent) + ', no sponsoring member)'), ''
        bg, nm = ros.get(mid, ('', ''))
        apl.append([f'{day[:4]}-{day[4:6]}-{day[6:]}', fn.split('-')[1].split('.')[0], x[2], x[6], cid, ent, f'{float(x[i + 1]):.2f}', route, mid, bg, nm])
w('anthropac_days.tsv', ['pac_date', 'fec_file', 'tran', 'recipient_as_filed', 'recipient_committee_id', 'entity', 'usd', 'route', 'candidate_or_sponsor_id', 'member_bioguide', 'member_name'], apl)
# summary per day, and the v7 count from hard_money.csv beside it (duplicates shown)
with open(HMF, newline='') as f:
    next(f)
    hmall = [r for r in csv.DictReader(f) if r['payer_id'] == 'C00946111']
sd = []
for o in om:
    if not o['channel'].startswith('AnthroPAC'):
        continue
    d_ = [r for r in apl if r[0] == o['date']]
    mem = {r[9] for r in d_ if r[9]}
    assert all(r[9] for r in d_ if r[8]), 'a candidate or sponsor id is not in the serving roster'
    assert KEYS[o['member']] in mem
    hm_d = [r for r in hmall if r['date'] == o['date']]
    sd.append([o['member'], o['date'], o['recipient_date'], len(d_), len(mem), sum(1 for r in d_ if r[9]), sum(1 for r in d_ if r[7] == 'campaign committee'),
               sum(1 for r in d_ if r[7] == 'leadership PAC'), sum(1 for r in d_ if not r[9]), '; '.join(r[3] for r in d_ if not r[9]),
               len(hm_d), len({r['member_bioguide'] for r in hm_d if r['member_bioguide']}), f'tables/anthropac_days.tsv (pages/anthropac-{d_[0][1]}.fec)'])
w('anthropac_days_summary.tsv', ['member', 'pac_date', 'recipient_date', 'gifts_that_day', 'members_that_day', 'gifts_to_members', 'to_campaign_committees', 'to_leadership_pacs',
                                 'gifts_to_other_committees', 'other_committees', 'hard_money_rows_that_day', 'hard_money_distinct_members', 'source'], sd)
print('v8 tables written')

# ------------------------------------------------------------------ v9 (lobbyists, both companies, one rule; the small-gift rule from the FEC's own pages)
# (a) lobbyists' and firm PACs' gifts to the two, Anthropic's firms and Nvidia's firms: copied by script from the lobbyists-both measurement
#     (pages/lobbyists-both-by_member.tsv, -gifts.tsv; sha256 in SOURCES.tsv) with each counted line confirmed on the filings (tables/lobby_confirm.tsv)
LBM = {r['member']: r for r in rd(P / 'lobbyists-both-by_member.tsv')}
# v10: the corrected (v2) measurement: counted yes/no, item_class, gift_date (individual: the receiving committee's date; PAC: the PAC's own report, ruling R199)
LBG = [r for r in rd(P / 'lobbyists-both-gifts.tsv') if r['member'] in KEYS and r['counted'] == 'yes']
LBC = rd(T / 'lobby_confirm.tsv')
LBL = rd(T / 'lobby_confirm_lake.tsv')
assert len(LBC) == len(LBG) and all(c['ld203_item_confirmed'] == 'yes' and c['fec_line_confirmed'] in ('yes', 'n/a') and c['pac_report_confirmed'] in ('yes', 'n/a') for c in LBC)
assert all(any(l['giver'] == c['giver'] and float(l['usd']) == float(c['usd']) for l in LBL) for c in LBC if c['fec_line_confirmed'] == 'n/a')
FIRM = {'NAVIGATORS GLOBAL LLC (FORMERLY DC NAVIGATORS, LLC)': 'Navigators Global', 'BALLARD PARTNERS': 'Ballard Partners', 'TIBER CREEK GROUP': 'Tiber Creek Group',
        'BROWNSTEIN HYATT FARBER SCHRECK, LLP': 'Brownstein Hyatt Farber Schreck', 'THORN RUN PARTNERS': 'Thorn Run Partners'}
COV = [r for r in rd(P / 'lobbyists-both-coverage.tsv') if r['member'] in KEYS]
lbo = []
for k in KEYS:
    b = LBM[k]
    cv = sorted(r['coverage_end'] for r in COV if r['member'] == k)
    for side in ('anthropic', 'nvidia'):
        gs = [g for g in LBG if g['member'] == k and g['client_side'] == side]
        tot = sum(float(g['amount']) for g in gs)
        assert abs(tot - float(b[f'{side}_total_usd'])) < 0.005 and len(gs) == int(b[f'{side}_total_gifts'])
        named = sum(float(g['amount']) for g in gs if g['named_for_client_that_quarter'] == 'yes')
        fpac = sum(float(g['amount']) for g in gs if g['item_class'] == 'firm PAC contribution')
        own = sum(float(g['amount']) for g in gs if g['on_lobbyist_report'] == 'yes')
        assert abs(named - float(b[f'{side}_named_usd'])) < 0.005 and abs(fpac - float(b[f'{side}_firmpac_usd'])) < 0.005
        assert abs(own - float(b[f'{side}_lobbyist_reports_basis_usd'])) < 0.005
        from24 = sum(float(g['amount']) for g in gs if g['gift_date'] >= '2024-01-01')
        own24 = sum(float(g['amount']) for g in gs if g['gift_date'] >= '2024-01-01' and g['on_lobbyist_report'] == 'yes')
        assert abs(from24 - float(b[f'{side}_from2024_total_usd'])) < 0.005 and abs(own24 - float(b[f'{side}_from2024_lobbyist_reports_basis_usd'])) < 0.005
        lbo.append([k, side, f'{tot:.2f}', len(gs), f'{named:.2f}', f'{tot - named - fpac:.2f}', f'{fpac:.2f}', f'{from24:.2f}',
                    '; '.join(sorted({FIRM[g['firm']] for g in gs})), '; '.join(sorted({g['giver'].title() for g in gs if g['named_for_client_that_quarter'] == 'yes'})),
                    min((g['gift_date'] for g in gs), default=''), max((g['gift_date'] for g in gs), default=''),
                    '; '.join(f"{g['giver']} {g['gift_date']} ({g['gift_date_basis']}) {float(g['amount']):.2f} LD-203 {g['ld203_filing_uuid'][:8]} / {g['fec_filing_and_line'][:60]}" for g in gs),
                    'pages/lobbyists-both-by_member.tsv; pages/lobbyists-both-gifts.tsv; tables/lobby_confirm.tsv',
                    f'{own:.2f}', f'{tot:.2f}', f'{own24:.2f}', b[f'{side}_named_usd'], cv[0], cv[-1], '2023-01-01', '2026-06-30'])
w('lobbyists_both.tsv', ['member', 'side', 'usd', 'gifts', 'named_usd', 'other_usd', 'firm_pac_usd', 'usd_from_2024', 'firms', 'named_lobbyists', 'first', 'last', 'lines', 'source',
                         'usd_lobbyist_reports_only', 'usd_with_committee_reports', 'usd_from_2024_lobbyist_reports_only', 'named_usd_v2', 'committee_coverage_from', 'committee_coverage_to',
                         'gifts_from', 'ld203_through'], lbo)
w('lobbyist_coverage.tsv', ['member', 'committee_id', 'committee', 'role', 'last_report', 'report_coverage_end', 'last_notice_line_date', 'coverage_end', 'source'],
  [[r['member'], r['committee_id'], r['committee'], r['role'], r['last_report'], r['report_coverage_end'], r['last_notice_line_date'], r['coverage_end'], 'pages/lobbyists-both-coverage.tsv'] for r in COV])
# (b) the small-gift rule, each part from the FEC's own pages (saved by tools/fetch.py, sha256 in SOURCES.tsv)
RULE = [('candidate committee: itemize over $200 in the election cycle', 'Aggregates over $200 when added to other contributions received from the same source during the election cycle', 'fec-help-cand-individual-contributions.html'),
        ('itemized entry carries employer', 'It includes the name, mailing address, employer, and occupation of the individual', 'fec-help-cand-individual-contributions.html'),
        ('PACs and party committees: over $200 in a calendar year', 'either by itself or when added to the contributor’s previous contributions made during the same calendar year', 'fec-help-recording-receipts.html'),
        ('authorized committees report on an election-cycle basis', 'are aggregated on a per-election basis for purposes of monitoring contribution limits, and on an', 'fec-help-recording-receipts.html'),
        ('conduit itemizes each earmarked gift, $200 or less included', 'The name and mailing address of each person making an earmarked contribution, including earmarked contributions of $200 or less', 'fec-help-pac-earmarked-v2.html'),
        ('conduit: employer for earmarked gifts over $200', 'The occupation and employer of each individual making an earmarked contribution exceeding $200', 'fec-help-pac-earmarked-v2.html')]
w('small_gift_rule.tsv', ['part', 'phrase', 'page', 'found'], [[a, b, c, 'yes' if norm(b) in norm(page_text(P / c)) else 'no'] for a, b, c in RULE])
print('v9 tables written')
# (c) v9: the reconciliation with the chairmen repository, lobbyists' rows restated on the one rule for both companies (lobbyists_both.tsv):
#     this set now counts each firm's gifts to Crawford on both sides; the repository reads from 2024, so Tiber Creek Group's 2023 gift is the one difference
RC9 = rd(T / 'reconcile_chairmen_repo.tsv')
for r in RC9:
    if r['item'].startswith('lobbyist gift'):
        firm = re.search(r'\d{4}-\d\d-\d\d (.+?) for ', r['lines']).group(1)
        gs = [g for g in LBG if g['member'] == 'crawford' and g['firm'] == firm]
        alln = sum(float(g['amount']) for g in gs); f24 = sum(float(g['amount']) for g in gs if g['gift_date'] >= '2024-01-01')
        r['this_set_usd'] = f'{alln:.2f}'
        r['reason'] = ('same gift, same rule (v9: lobbyists of both companies counted by one rule; card 2)' if abs(alln - float(r['repository_usd'])) < 0.005 else
                       f'this set counts from Jan. 2023 ({alln:.2f}); the repository from 2024 ({f24:.2f} here on its basis)')
        assert abs(f24 - float(r['repository_usd'])) < 0.005
w('reconcile_chairmen_repo.tsv', ['member', 'item', 'repository_usd', 'this_set_usd', 'lines', 'reason'], [[r[k] for k in ('member', 'item', 'repository_usd', 'this_set_usd', 'lines', 'reason')] for r in RC9])
print('v9 reconciliation restated')
