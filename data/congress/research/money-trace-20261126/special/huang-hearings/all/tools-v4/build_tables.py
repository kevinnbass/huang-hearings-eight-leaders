"""Build the combined hearing set's tables (all eight leaders of the four committees before which Jensen Huang appears, Dec. 1 and Dec. 3, 2026).
Run: python3 -I tools/build_tables.py      (read-only on the project; writes only tables/ and pages/ of this folder)
Inputs (sha256 in tables/inputs.tsv): M/rankings.tsv, M/members.sqlite (gifts_card), M/bills/companion_counts.tsv, companion_reports.tsv,
member_named_bills.tsv, BILLSTATUS files, posts_all.tsv (text, date, url, is_repost only; the stance column is never read), the four pair folders'
saved pages (copied here with sha256) and their pair_summary.tsv (compared, never edited), china/tables/bills.tsv (GAIN AI Act reports without a number).
Bill report counts: the project's rule, a report naming either chamber's version (bills/companion_counts.tsv); for a bill with no companion in that table,
reports naming it by its own number (bills/member_named_bills.tsv)."""
import csv, hashlib, html, json, re, shutil, sqlite3, subprocess, sys
from collections import defaultdict
from datetime import date
from pathlib import Path
import xml.etree.ElementTree as ET
csv.field_size_limit(10 ** 9)
HERE = Path(__file__).resolve().parents[1]; HH = HERE.parent; ROOT = HERE.parents[4]; M = ROOT / 'research' / 'money-trace-20261126'
T = HERE / 'tables'; PG = HERE / 'pages'; TX = PG / 'txt'; T.mkdir(exist_ok=True); TX.mkdir(parents=True, exist_ok=True)
POSTS = ROOT / 'research' / 'posts-study-20261126' / 'posts_all.tsv'
KEYS = ['mast', 'meeks', 'crawford', 'himes', 'moolenaar', 'khanna', 'scott', 'warren']
BIO = {'mast': 'M001199', 'meeks': 'M001137', 'crawford': 'C001087', 'himes': 'H001047', 'moolenaar': 'M001194', 'khanna': 'K000389', 'scott': 'S001184', 'warren': 'W000817'}
# committee code in the congress-legislators YAML, short name, hearing
CMTE = {'mast': ('HSFA', 'Foreign Affairs', 'hfac'), 'meeks': ('HSFA', 'Foreign Affairs', 'hfac'), 'crawford': ('HLIG', 'Intelligence', 'hpsci'),
        'himes': ('HLIG', 'Intelligence', 'hpsci'), 'moolenaar': ('HSZS', 'China', 'china'), 'khanna': ('HSZS', 'China', 'china'),
        'scott': ('SSBK', 'Banking', 'banking'), 'warren': ('SSBK', 'Banking', 'banking')}
DISPLAY = {'mast': ('Brian Mast', 'Mast', 'R', 'Fla.'), 'meeks': ('Gregory Meeks', 'Meeks', 'D', 'N.Y.'), 'crawford': ('Rick Crawford', 'Crawford', 'R', 'Ark.'),
           'himes': ('Jim Himes', 'Himes', 'D', 'Conn.'), 'moolenaar': ('John Moolenaar', 'Moolenaar', 'R', 'Mich.'), 'khanna': ('Ro Khanna', 'Khanna', 'D', 'Calif.'),
           'scott': ('Tim Scott', 'Scott', 'R', 'S.C.'), 'warren': ('Elizabeth Warren', 'Warren', 'D', 'Mass.')}
def rd(p): return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))
def wr(name, hdr, rows):
    with open(T / name, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(hdr); w.writerows(rows)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def norm(s):
    s = html.unescape(s).replace(' ', ' ').replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"').replace('–', '-').replace('—', '-')
    return re.sub(r'\s+', ' ', s).strip()

# ---------------------------------------------------------------- inputs
INPUTS = [M / 'rankings.tsv', M / 'members.sqlite', M / 'bills' / 'companion_counts.tsv', M / 'bills' / 'companion_reports.tsv',
          M / 'bills' / 'member_named_bills.tsv', POSTS] + [HH / p / 'tables' / 'pair_summary.tsv' for p in ('hfac', 'hpsci', 'china', 'banking')] + [HH / 'china' / 'tables' / 'bills.tsv', M / 'donor_gifts.tsv', HH / 'hfac' / 'tables' / 'where_ended.tsv', HH / 'banking' / 'tables' / 'nrsc_direct.tsv', HH / 'banking' / 'tables' / 'nrsc_nine_via_other_jfc.tsv', Path('/home/kevin/code/huang-three-chairmen-ties/README.md'), M / 'filings' / 'C00503185' / '2036910.fec', M / 'filings' / 'C00027466' / '2014360.fec']
wr('inputs.tsv', ['path', 'sha256', 'bytes'], [(str(p), sha(p), p.stat().st_size) for p in INPUTS])

# ---------------------------------------------------------------- pages: copy what the cards quote (no fetches)
SRC = []
REPO_ROOT = Path('/home/kevin/code/huang-three-chairmen-ties')
def page(rel):
    """Copy a pair folder's saved page here (once); return its local name and its text version."""
    # 'M:' the money-trace folder; 'R:' the three-chairmen repository (read-only; its saved primary records only); otherwise a pair folder
    src = (M / rel[2:]) if rel.startswith('M:') else (REPO_ROOT / rel[2:]) if rel.startswith('R:') else HH / rel
    name = ('M' if rel.startswith('M:') else 'repo' if rel.startswith('R:') else rel.split('/')[0]) + '--' + rel.split('/')[-1]; dst = PG / name
    if not dst.exists() or sha(dst) != sha(src): shutil.copyfile(src, dst)
    txt = TX / (name + '.txt')
    if not txt.exists():
        if name.endswith('.pdf'): out = subprocess.run(['pdftotext', '-layout', str(dst), '-'], capture_output=True, text=True, check=True).stdout
        elif name.endswith('.fec'): out = dst.read_text(errors='replace').replace('\x1c', ' | ')
        elif name.endswith(('.html', '.htm', '.xml')):
            raw = dst.read_text(errors='replace'); raw = re.sub(r'(?s)<(script|style)[^>]*>.*?</\1>', ' ', raw); out = re.sub(r'<[^>]+>', ' ', raw)
        else: out = dst.read_text(errors='replace')
        txt.write_text(out)
    if name not in {s[0] for s in SRC}: SRC.append((name, sha(dst), dst.stat().st_size, str(src)))
    return name, norm(txt.read_text(errors='replace'))
for extra in ('china/pages/cl-committee-membership-current.txt',):
    page(extra)

POSTROWS = {}
for r in csv.DictReader(open(POSTS, newline='', encoding='utf-8'), delimiter='\t'):
    if r['bioguide'] in BIO.values(): POSTROWS.setdefault(r['url'], r)

# ---------------------------------------------------------------- members: posts, money, ranks
yaml = norm((TX / 'china--cl-committee-membership-current.txt.txt').read_text(errors='replace'))
rk = {r['key']: r for r in rd(M / 'rankings.tsv')}
serving = [r for r in rk.values() if not r['is_candidate']]
house_n = sum(1 for r in serving if r['chamber'] == 'H'); senate_n = sum(1 for r in serving if r['chamber'] == 'S')
senate_zero = sum(1 for r in serving if r['chamber'] == 'S' and float(r['counted']) == 0)
house_zero = sum(1 for r in serving if r['chamber'] == 'H' and float(r['counted']) == 0)
con = sqlite3.connect(f'file:{M / "members.sqlite"}?mode=ro', uri=True)
G = con.execute(f"select member_key, seq, date, usd, person, person_key, kind, committee, joint, source, occupation, filing_committee_id, filing_file, filing_line_no, filing_tran "
                f"from gifts_card where member_key in ({','.join('?' * 8)}) order by date, member_key, seq", KEYS).fetchall()
wr('gifts.tsv', ['member', 'seq', 'date', 'usd', 'person_as_filed', 'person_key', 'kind', 'committee', 'joint', 'source', 'occupation_as_filed',
                 'filing_committee_id', 'filing_file', 'filing_line_no', 'filing_tran'], [[('' if v is None else v) for v in g] for g in G])
mem = []
for k in KEYS:
    code, short, hearing = CMTE[k]; r = rk[k]
    # the YAML lists the member's title under the committee code: "name: <full> ... title: <title>"
    full = {'mast': 'Brian J. Mast', 'meeks': 'Gregory W. Meeks', 'crawford': 'Eric A. "Rick" Crawford', 'himes': 'James A. Himes', 'moolenaar': 'John R. Moolenaar',
            'khanna': 'Ro Khanna', 'scott': 'Tim Scott', 'warren': 'Elizabeth Warren'}[k]
    seg = yaml[yaml.find(code + ':'):]; m = re.search(re.escape('name: ' + full) + r'.{0,200}?title: (Chair|Chairman|Ranking Member)\b', seg)
    assert m, k
    gk = [g for g in G if g[0] == k]
    assert abs(sum(g[3] for g in gk) - float(r['counted'])) < .01 and len(gk) == int(r['gifts']) and len({g[5] for g in gk}) == int(r['people']), k
    nm, sn, party, st = DISPLAY[k]
    tied = sum(1 for x in serving if x['chamber'] == r['chamber'] and x['rank_counted'] == r['rank_counted']) > 1 and float(r['counted']) > 0
    mem.append([k, BIO[k], nm, sn, party, st, r['chamber'], code, short, hearing, m.group(1), 'chair' if m.group(1) != 'Ranking Member' else 'ranking',
                '2026-12-01' if hearing != 'banking' else '2026-12-03', f'{float(r["counted"]):.2f}', r['rank_counted'], r['printed_rank_text'],
                house_n if r['chamber'] == 'H' else senate_n, r['people'], r['gifts'], min((g[2] for g in gk), default=''), max((g[2] for g in gk), default=''),
                r['largest_gift'], r['own_campaign'], r['own_lpac'], r['own_share_unplaced'], r['party_doc'], r['other_doc'], r['in_no_report'], r['placement'], 'yes' if tied else ''])
MH = ['key', 'bioguide', 'name', 'short', 'party', 'state', 'chamber', 'committee_code', 'committee', 'hearing', 'title_as_listed', 'post', 'hearing_date', 'counted_usd',
      'rank', 'rank_text', 'rank_of', 'people', 'gifts', 'first_date', 'last_date', 'largest_gift', 'own_campaign', 'own_lpac', 'own_share_unplaced', 'party_doc',
      'other_doc', 'in_no_report', 'placement', 'rank_tied']
wr('members.tsv', MH, mem)
MEM = {r[0]: dict(zip(MH, r)) for r in mem}
# where it ended up (rankings.tsv receiver basis), one row per member and kind
WK = [('own_campaign', 'his or her own campaign'), ('own_lpac', 'own leadership PAC'), ('own_share_unplaced', 'own committees, through a joint committee (not split by its report)'),
      ('party_doc', 'a party committee, through his joint committee'), ('other_doc', 'other committees'), ('in_no_report', 'a joint committee; no report yet shows where it went')]
wr('where.tsv', ['member', 'kind', 'label', 'usd'], [(k, a, b, f'{float(MEM[k][a]):.2f}') for k in KEYS for a, b in WK])
# all serving members (for the scale card)
wr('chamber_counted.tsv', ['key', 'chamber', 'counted', 'rank'], sorted([(r['key'], r['chamber'], f'{float(r["counted"]):.2f}', r['rank_counted']) for r in serving],
                                                                         key=lambda x: (x[1], -float(x[2]), x[0])))
# givers across the eight
gv = defaultdict(lambda: defaultdict(float)); gn = defaultdict(lambda: defaultdict(int))
for g in G: gv[g[5]][g[0]] += g[3]; gn[g[5]][g[0]] += 1
grows = []
for pk_, d in gv.items():
    grows.append([pk_, len(d), f'{sum(d.values()):.2f}', sum(gn[pk_].values())] + [f'{d.get(k, 0):.2f}' for k in KEYS])
grows.sort(key=lambda x: (-float(x[2]), x[0]))
for i, r in enumerate(grows): r.insert(1, i + 1)
# names, employers and occupations as filed, from the project's line-level donor table (sums asserted equal to gifts_card per member)
AF = defaultdict(lambda: {'name': [], 'emp': [], 'occ': []}); dsum = defaultdict(float)
for r in csv.DictReader(open(M / 'donor_gifts.tsv', newline='', encoding='utf-8'), delimiter='\t'):
    if r['member_key'] in KEYS and not r['is_candidate']:
        dsum[r['member_key']] += float(r['usd'])
        for a, b in (('name', 'name_as_filed'), ('emp', 'employer_as_filed'), ('occ', 'occupation_as_filed')):
            if r[b] and r[b].casefold() not in [x.casefold() for x in AF[r['person_key']][a]]: AF[r['person_key']][a].append(r[b])
for k in KEYS: assert abs(dsum[k] - sum(g[3] for g in G if g[0] == k)) < .01, k
assert set(AF) == set(gv), set(AF) ^ set(gv)
def display(names):
    nm = next((x for x in names if x != x.upper()), names[0])
    last, _, first = nm.partition(','); out = f'{first.strip()} {last.strip()}'
    return out if nm != nm.upper() else out.title()
for r in grows:
    a = AF[r[0]]; isco = lambda x: re.search(r'anthrop|antrhop', x, re.I) is not None
    emp, occ = [], []
    for x in a['emp'] + a['occ']:
        tgt = emp if isco(x) else occ
        if x.casefold() not in [y.casefold() for y in tgt]: tgt.append(x)
    swapped = 'yes' if any(isco(o) for o in a['occ']) else ''
    r += [display(a['name']), ' / '.join(a['name']), ' / '.join(emp), ' / '.join(occ), swapped]
wr('givers.tsv', ['person_key', 'rank_dollars', 'members_n', 'usd', 'gifts'] + [f'to_{k}' for k in KEYS] + ['name', 'names_as_filed', 'employers_as_filed', 'occupations_as_filed', 'fields_swapped_on_some_lines'], grows)
shutil.copyfile(HH / 'hfac' / 'tables' / 'where_ended.tsv', T / 'hfac_where_ended.tsv')
# months
mon = defaultdict(float)
for g in G: mon[g[2][:7]] += g[3]
wr('months.tsv', ['month', 'usd'], [(m, f'{v:.2f}') for m, v in sorted(mon.items())])

# ---------------------------------------------------------------- bills
FAM = [  # family, house, senate, plain words (from the official titles in the BILLSTATUS files), in the chairmen's Nov. 12 list
    ('AI OVERWATCH Act', 'H.R. 6875', 'S. 4456', 'a license to export certain advanced chips', 'yes'),
    ('Chip Security Act', 'H.R. 3447', 'S. 1705', 'standards for security mechanisms in chips', 'yes'),
    ('MATCH Act', 'H.R. 8170', 'S. 4281', 'export limits on chipmaking equipment', 'yes'),
    ('Remote Access Security Act', 'H.R. 2683', 'S. 3519', 'export control of remote access to controlled items', 'yes'),
    ('GAIN AI Act', 'H.R. 5885', 'S. 3150', 'U.S. buyers first before AI chips are licensed to countries of concern', 'no'),
    ('Ratepayer Protection Act', 'H.R. 9340', '', 'costs of grid upgrades for large-load customers', 'no'),
    ('Kids Online Safety Act', '', 'S. 1748', 'online safety duties toward minors', 'no'),
    ('BLADE Act', '', 'S. 5252', 'foreign adversaries extracting features of U.S. AI models', 'no')]
XML = {'H.R. 9340': HH / 'china/pages/BILLSTATUS-119hr9340.xml', 'S. 1748': M / 'lanes/mt6-hydesmith/pages/BILLSTATUS-119s1748.xml',
       'S. 5252': HH / 'banking/pages/BILLSTATUS-119s5252.xml'}
def xml_of(b):
    if b in XML: return XML[b]
    c = b.replace('H.R. ', 'hr').replace('S. ', 's'); return M / 'bills' / f'BILLSTATUS-119{c}.xml'
roles = []
for fam, h, s, plain, nov12 in FAM:
    for b in (h, s):
        if not b: continue
        p = xml_of(b); x = ET.parse(p).getroot().find('bill')
        intro = x.findtext('introducedDate'); spn = x.find('sponsors/item/bioguideId').text
        nsp = sum(1 for it in x.findall('sponsors/item') + x.findall('cosponsors/item'))
        for k in KEYS:
            if spn == BIO[k]: roles.append((fam, b, k, 'sponsor', intro, '', str(p.relative_to(ROOT))))
            for it in x.findall('cosponsors/item'):
                if it.findtext('bioguideId') == BIO[k] and not it.findtext('sponsorshipWithdrawnDate'):
                    roles.append((fam, b, k, 'cosponsor', it.findtext('sponsorshipDate'), it.findtext('isOriginalCosponsor'), str(p.relative_to(ROOT))))
        roles.append((fam, b, '_bill', 'introduced', intro, f'sponsor {spn}; sponsors and cosponsors {nsp}', str(p.relative_to(ROOT))))
wr('bill_roles.tsv', ['family', 'bill', 'member', 'role', 'date', 'original_or_note', 'status_file'], roles)
cc = rd(M / 'bills' / 'companion_counts.tsv'); mnb = rd(M / 'bills' / 'member_named_bills.tsv'); crep = rd(M / 'bills' / 'companion_reports.tsv')
china_b = {r['bill']: r for r in rd(HH / 'china' / 'tables' / 'bills.tsv')}
posted = {r['uuid']: (r['posted'], r['registrant'], r['registrant_class']) for r in crep}
brows, rep_rows = [], {}
for fam, h, s, plain, nov12 in FAM:
    c = [r for r in cc if r['family'] == fam]
    if c:
        r = c[0]; n, ih, out = r['a_either'], r['a_either_in_house'], r['a_either_outside']; basis = 'either chamber (companion_counts.tsv)'
        uu = set((r['a_uuids_own'] + ' ' + r['a_uuids_companion_only']).split())
        for r2 in c: assert (r2['a_either'], r2['a_either_in_house'], r2['a_either_outside']) == (n, ih, out), fam
    else:
        b = h or s; r = [x for x in mnb if x['bill'] == b]; n, ih, out = r[0]['reports'], r[0]['in_house'], r[0]['outside']; basis = 'own number (member_named_bills.tsv)'
        uu = set(r[0]['uuids'].split(';'))
        for r2 in r: assert r2['reports'] == n
    assert len(uu - {''}) == int(n), (fam, uu, n)
    nonum = china_b['H.R. 5885']['anthropic_family_extra'] if fam == 'GAIN AI Act' else '0'
    first = min((posted[u][0] for u in uu if u), default='')
    who = {k: '; '.join(f'{x[3]} {x[1]}' for x in roles if x[0] == fam and x[2] == k) for k in KEYS}
    brows.append([fam, h, s, plain, nov12, n, ih, out, basis, nonum, first, ' '.join(sorted(uu - {''}))] + [who[k] for k in KEYS])
    for u in uu - {''}:
        rep_rows.setdefault(u, [u, posted[u][1], posted[u][2], posted[u][0], set()])[4].add(fam)
wr('bills.tsv', ['family', 'house', 'senate', 'plain', 'in_nov12_list', 'anthropic_reports', 'in_house', 'outside', 'basis', 'reports_without_number', 'first_posted',
                 'uuids'] + [f'role_{k}' for k in KEYS], brows)
wr('reports.tsv', ['uuid', 'registrant', 'registrant_class', 'posted', 'families'], sorted([r[:4] + ['; '.join(sorted(r[4]))] for r in rep_rows.values()], key=lambda x: (x[3], x[1])))

# ---------------------------------------------------------------- quotations, contacts, landmarks: every passage found on its saved page
def cut_after(tx, text):
    """'yes' when the source sentence goes on after the quoted words (the card then ends the quotation with an ellipsis)."""
    n = norm(text).rstrip('.'); i = tx.find(n); rest = tx[i + len(n):].lstrip()
    if text.rstrip().endswith(('.', '?', '!')) or not rest: return 'no'
    if rest[0] in '.?!"|': return 'no'
    if rest[0] == ',' and rest[1:2] == '"': return 'no'      # spoken words closed by an attribution (," Mast said)
    return 'yes'
def cut_before(tx, text):
    """'yes' when the quoted words begin inside a sentence of the source (the card then opens the quotation with an ellipsis)."""
    n = norm(text).rstrip('.'); i = tx.find(n); pre = tx[:i].rstrip()
    if not pre or not text[:1].isupper(): return 'no'
    return 'no' if pre[-1] in '.?!"\'|:>/' or pre.endswith(('...', '–', '-')) else 'yes'
CUTB = {}
CUT = {}
def found(src, text):
    if src.startswith('posts:'):
        r = POSTROWS[src[6:]]; tx = norm(r['text']); CUT[text] = cut_after(tx, text); CUTB[text] = cut_before(tx, text); return 'posts_all.tsv', r['url'], norm(text).rstrip('.') in tx
    name, tx = page(src); CUT[text] = cut_after(tx, text); CUTB[text] = cut_before(tx, text); return name, '', norm(text).rstrip('.') in tx
qrows = []
for q in rd(HERE / 'tools' / 'spec_quotes.tsv'):
    name, url, ok = found(q['src'], q['text']); assert ok, q['qid']
    qrows.append([q['qid'], q['card'], q['member'], q['date'], q['venue'], name, url, q['text'], CUT[q['text']], CUTB[q['text']]])
wr('quotes.tsv', ['qid', 'card', 'member', 'date', 'venue', 'page', 'url', 'text', 'cut', 'cut_before'], qrows)
erows = []
for e in rd(HERE / 'tools' / 'spec_events.tsv'):
    pages = []
    for s, p in zip(e['src'].split(' || '), e['passage'].split(' || ')):
        name, _, ok = found(s, p); assert ok, (e['eid'], s); pages.append(name)
    for mk in e['members'].split(';'):
        erows.append([e['eid'], e['date'], mk, CMTE[mk][1], e['label'], ' || '.join(pages), e['passage']])
wr('contacts.tsv', ['eid', 'date', 'member', 'committee', 'label', 'pages', 'passage'], erows)
lrows = []
for l in rd(HERE / 'tools' / 'spec_landmarks.tsv'):
    name = ''
    if l['src'] != 'none':
        name, _, ok = found(l['src'], l['passage']); assert ok, l['lid']
    lrows.append([l['lid'], l['date'], l['row'], l['kind'], l['label'], name, l['passage']])
wr('landmarks.tsv', ['lid', 'date', 'row', 'kind', 'label', 'page', 'passage'], lrows)
# records behind the v4 wording fixes (xcheck-20261130 X03, X07): each passage found on its saved page, copied here with sha256
rrows = []
for r in rd(HERE / 'tools' / 'spec_records.tsv'):
    pages = []
    for p_ in r['passage'].split(' || '):
        name, _, ok = found(r['src'], p_); assert ok, (r['rid'], p_); pages.append(name)
    rrows.append([r['rid'], r['date'], r['use'], ' || '.join(pages), r['passage']])
wr('records.tsv', ['rid', 'date', 'use', 'pages', 'passage'], rrows)
# posts naming Huang, Jensen or Nvidia (text match; "Jensen Beach", a place name, removed first), Oct. 27 to Nov. 26, 2026 collection
prow = []; span = defaultdict(list)
for u, r in POSTROWS.items():
    k = next(a for a, b in BIO.items() if b == r['bioguide']); span[k].append(r['date'])
    if re.search(r'(huang|jensen|nvidia)', r['text'].replace('Jensen Beach', ''), re.I):
        prow.append([k, r['date'], r['is_repost'], r['handle'], r['url']])
prow.sort(key=lambda x: (x[0], x[1], x[4]))
wr('posts_huang.tsv', ['member', 'date', 'is_repost', 'handle', 'url'], prow)
wr('posts_span.tsv', ['member', 'posts', 'first', 'last'], [(k, len(span[k]), min(span[k]), max(span[k])) for k in KEYS])

# ---------------------------------------------------------------- compare with the four pair sets (read only)
cmp_rows = []
def pv(p, key, col):
    rows = [r for r in rd(HH / p / 'tables' / 'pair_summary.tsv') if r['key'] == key]; return rows[0].get(col, '') if rows else ''
for k in KEYS:
    p = CMTE[k][2]
    for mine, col in (('counted_usd', 'counted_usd'), ('people', 'givers'), ('gifts', 'gifts')):
        a = MEM[k][mine]; b = pv(p, k, col)
        cmp_rows.append([k, p, mine, a, b, 'same' if b and abs(float(a) - float(b)) < .01 else 'DIFFERENT'])
    b = pv(p, k, 'rank_counted') or pv(p, k, 'rank')
    if float(MEM[k]['counted_usd']) == 0: cmp_rows.append([k, p, 'rank', MEM[k]['rank'], b, 'same (no rank printed for $0 on either side)'])
    else: cmp_rows.append([k, p, 'rank', MEM[k]['rank'], b, 'same' if b == MEM[k]['rank'] else 'DIFFERENT'])
# where-it-ended-up: hfac placed joint shares by memo lines; rankings.tsv keeps them unsplit
we = rd(HH / 'hfac' / 'tables' / 'where_ended.tsv')
for k in ('mast', 'meeks'):
    for kind, mine in (('his leadership PAC', 'own_lpac'), ('his campaign', 'own_campaign')):
        b = sum(float(r['usd']) for r in we if r['member'] == k and r['recipient_kind'] == kind)
        cmp_rows.append([k, 'hfac', f'where: {kind}', MEM[k][mine], f'{b:.2f}', 'same' if abs(b - float(MEM[k][mine])) < .01 else 'DIFFERENT (basis: hfac places joint shares by memo lines; rankings.tsv leaves them unsplit)'])
wr('pair_compare.tsv', ['member', 'pair', 'field', 'this_set', 'pair_set', 'result'], cmp_rows)

# ---------------------------------------------------------------- Banking v4's NRSC tables (copied; sha256 in inputs.tsv)
for n in ('nrsc_direct.tsv', 'nrsc_nine_via_other_jfc.tsv'):
    shutil.copyfile(HH / 'banking' / 'tables' / n, T / n)
# the three-chairmen repository v4 (read only): its own README table of employees' totals
REPO = Path('/home/kevin/code/huang-three-chairmen-ties/README.md'); repo_txt = REPO.read_text()
assert 'fourth version' in repo_txt
rrows = []
for k, nm in (('mast', 'Rep. Brian Mast'), ('moolenaar', 'Rep. John Moolenaar'), ('crawford', 'Rep. Rick Crawford')):
    m = re.search(r'\| ' + re.escape(nm) + r' \| \$([\d,]+) \| (\d+) \|', repo_txt); assert m, nm
    rrows.append([k, m.group(1).replace(',', ''), m.group(2), MEM[k]['counted_usd'], MEM[k]['people'],
                  'same' if abs(float(m.group(1).replace(',', '')) - float(MEM[k]['counted_usd'])) < .01 and m.group(2) == MEM[k]['people'] else 'DIFFERENT'])
wr('repo_v4_check.tsv', ['member', 'repo_usd', 'repo_people', 'this_set_usd', 'this_set_people', 'result'], rrows)
# Jandali: the memo line and whether the pre-general report (filing 2036910, Oct. 1-14, 2026) carries any line of his
jq = (M / 'filings' / 'C00503185' / '2025567.fec').read_text(errors='replace'); jp = (M / 'filings' / 'C00503185' / '2036910.fec').read_text(errors='replace')

# ---------------------------------------------------------------- facts
F = {}
tot = sum(float(MEM[k]['counted_usd']) for k in KEYS)
F['all_usd'] = tot; F['with_money_n'] = sum(1 for k in KEYS if float(MEM[k]['counted_usd']) > 0); F['leaders_n'] = len(KEYS)
F['gifts_n'] = len(G); F['people_n'] = len(gv); F['house_n'] = house_n; F['senate_n'] = senate_n; F['senate_zero'] = senate_zero; F['house_zero'] = house_zero
for k in KEYS:
    for c in ('counted_usd', 'people', 'gifts', 'rank'):
        if MEM[k][c] != '': F[f'{k}_{c}'] = float(MEM[k][c]) if c == 'counted_usd' else int(MEM[k][c])
    F[f'{k}_first'] = MEM[k]['first_date']; F[f'{k}_last'] = MEM[k]['last_date']
CM = ['Foreign Affairs', 'Intelligence', 'China', 'Banking']
for c in CM:
    ks = [k for k in KEYS if MEM[k]['committee'] == c]; F[f'cmte_{c}'] = sum(float(MEM[k]['counted_usd']) for k in ks)
F['top_cmte_usd'] = max(F[f'cmte_{c}'] for c in CM)
F['party_R'] = sum(float(MEM[k]['counted_usd']) for k in KEYS if MEM[k]['party'] == 'R'); F['party_D'] = sum(float(MEM[k]['counted_usd']) for k in KEYS if MEM[k]['party'] == 'D')
F['chairs_usd'] = sum(float(MEM[k]['counted_usd']) for k in KEYS if MEM[k]['post'] == 'chair'); F['ranking_usd'] = sum(float(MEM[k]['counted_usd']) for k in KEYS if MEM[k]['post'] == 'ranking')
F['house_top25_n'] = sum(1 for k in KEYS if MEM[k]['chamber'] == 'H' and MEM[k]['rank'] and int(MEM[k]['rank']) <= 25)
F['house_leaders_n'] = sum(1 for k in KEYS if MEM[k]['chamber'] == 'H')
for a, _ in WK: F[f'where_{a}'] = sum(float(MEM[k][a]) for k in KEYS)
F['where_direct_own'] = F['where_own_campaign'] + F['where_own_lpac']
F['multi_givers_n'] = sum(1 for r in grows if r[2] > 1)
F['top3_usd'] = sum(float(r[3]) for r in grows[:3]); F['top3_share'] = F['top3_usd'] / tot
F['top_giver_members'] = max(r[2] for r in grows); F['top_giver_usd'] = float(grows[0][3])
F['givers_4plus_n'] = sum(1 for r in grows if r[2] >= 4)
F['months_span'] = (date.fromisoformat(max(g[2] for g in G)).year - date.fromisoformat(min(g[2] for g in G)).year) * 12 + date.fromisoformat(max(g[2] for g in G)).month - date.fromisoformat(min(g[2] for g in G)).month + 1
F['top_month_usd'] = max(mon.values()); F['top_month'] = max(mon, key=mon.get)
F['usd_2026'] = sum(v for m, v in mon.items() if m.startswith('2026')); F['share_2026'] = F['usd_2026'] / tot
F['bills_n'] = sum(1 for b in brows if int(b[5]) > 0)
F['bills_members_n'] = sum(1 for k in KEYS if any(b[12 + KEYS.index(k)] for b in brows if int(b[5]) > 0))
for k in KEYS: F[f'bills_{k}'] = sum(1 for b in brows if int(b[5]) > 0 and b[12 + KEYS.index(k)])
F['bills_max'] = max(F[f'bills_{k}'] for k in KEYS)
F['reports_n'] = len(rep_rows); F['reports_inhouse_n'] = sum(1 for r in rep_rows.values() if r[2].endswith('in-house'))
F['nov12_n'] = sum(1 for b in brows if b[4] == 'yes'); F['nov12_named_n'] = sum(1 for b in brows if b[4] == 'yes' and int(b[5]) > 0)
F['nov12_backers_n'] = sum(1 for k in KEYS if any(b[12 + KEYS.index(k)] for b in brows if b[4] == 'yes'))
F['contacts_members_n'] = len({r[2] for r in erows}); F['contacts_n'] = len({r[0] for r in erows}); F['contacts_cmte_n'] = len({r[3] for r in erows})
F['khanna_givers_n'] = sum(1 for r in grows if float(r[5 + KEYS.index('khanna')]) > 0)
F['khanna_only_n'] = sum(1 for r in grows if float(r[5 + KEYS.index('khanna')]) > 0 and r[2] == 1)
F['max_givers_other'] = max(sum(1 for r in grows if float(r[5 + KEYS.index(k)]) > 0) for k in KEYS if k != 'khanna')
so = [r for r in grows if r[2] == 1 and float(r[5 + KEYS.index('khanna')]) == 0]
F['singles_n'] = sum(1 for r in grows if r[2] == 1); F['singles_other_n'] = len(so); F['singles_other_usd'] = sum(float(r[3]) for r in so)
F['singles_other_max_usd'] = max(float(r[3]) for r in so)
F['hfac_mast_campaign'] = sum(float(r['usd']) for r in rd(T / 'hfac_where_ended.tsv') if r['member'] == 'mast' and r['recipient_kind'] == 'his campaign')
F['jandali_lines_q3'] = jq.count('Jandali'); F['jandali_lines_pregeneral'] = jp.count('Jandali')
assert F['jandali_lines_q3'] == 2 and 'F3N' in jp[:400] and '20261001' in jp[:400]
nd = rd(T / 'nrsc_direct.tsv'); nv = rd(T / 'nrsc_nine_via_other_jfc.tsv')
F['nrsc_nine_direct_n'] = len({r['giver'] for r in nd if r['one_of_the_nine'] == 'yes'}); F['nrsc_nine_direct_usd'] = sum(float(r['usd']) for r in nd if r['one_of_the_nine'] == 'yes')
F['nrsc_pac_usd'] = sum(float(r['usd']) for r in nd if r['one_of_the_nine'] == 'no'); F['nrsc_pac_date'] = [r['date_used'] for r in nd if r['one_of_the_nine'] == 'no'][0]
F['nrsc_memo_lines'] = len(nv); F['nrsc_memo_people'] = len({r['one_of_the_nine'] for r in nv}); F['nrsc_memo_usd'] = round(sum(float(r['usd']) for r in nv), 2)
F['nrsc_memo_parents'] = len({r['parent_from_id'] for r in nv}); F['nrsc_memo_via_scott'] = sum(1 for r in nv if 'SCOTT' in r['parent_from'])
nf = (M / 'filings' / 'C00027466' / '2014360.fec').read_text(errors='replace')
pl = next(l for l in nf.split('\n') if 'SA11C.30984703' in l).split('\x1c'); F['nrsc_pac_name_as_filed'] = pl[6].strip('"')
F['repo_same_n'] = sum(1 for r in rrows if r[5] == 'same')
F['letter_others'] = (TX / 'china--khanna-letter-amodei-20260810.txt.txt').read_text().count('Member of Congress') - 1
F['nov12_named_backers_n'] = sum(1 for k in KEYS if any(b[12 + KEYS.index(k)] for b in brows if b[4] == 'yes' and int(b[5]) > 0))
F['warren_contacts_n'] = len({r[0] for r in erows if r[2] == 'warren'})
for k in KEYS:
    F[f'posts_{k}'] = sum(1 for r in prow if r[0] == k); F[f'posts_own_{k}'] = sum(1 for r in prow if r[0] == k and r[2] == 'no')
F['posts_n'] = len(prow)
with open(T / 'facts.tsv', 'w', newline='') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(['key', 'value'])
    for k, v in F.items(): w.writerow([k, v])
with open(PG / 'SOURCES.tsv', 'w', newline='') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(['file', 'sha256', 'bytes', 'copied_from'])
    w.writerows(sorted(SRC))
# the pair summary for this set
wr('all_summary.tsv', ['key', 'name', 'party', 'state', 'committee', 'post', 'hearing_date', 'counted_usd', 'rank', 'rank_of', 'people', 'gifts', 'first_date', 'last_date',
                       'posts_huang_nvidia', 'posts_huang_nvidia_own', 'bills_named_by_anthropic_reports'],
   [[k, MEM[k]['name'], MEM[k]['party'], MEM[k]['state'], MEM[k]['committee'], MEM[k]['post'], MEM[k]['hearing_date'], MEM[k]['counted_usd'], MEM[k]['rank'],
     MEM[k]['rank_of'], MEM[k]['people'], MEM[k]['gifts'], MEM[k]['first_date'], MEM[k]['last_date'], F[f'posts_{k}'], F[f'posts_own_{k}'],
     '; '.join(b[0] for b in brows if int(b[5]) > 0 and b[12 + KEYS.index(k)])] for k in KEYS])
print(json.dumps({k: F[k] for k in ('all_usd', 'with_money_n', 'gifts_n', 'people_n', 'bills_n', 'reports_n', 'multi_givers_n', 'top3_usd', 'contacts_members_n', 'posts_n')}))
print('pair_compare DIFFERENT:', sum(1 for r in cmp_rows if r[5] != 'same'))
