"""v10 (2026-11-30, round 11): L's corrected lobbyist measurement (v2; every figure from its rows), the employer each source files (tools/employer_sources.py), the 48-hour notice filing date.
v9 (2026-11-30, round 10): both companies' lobbyists (L = ../lobbyists-both-20261130), Nvidia PAC first transaction, the FEC small-gift pages, transcript line for Scott.
v8 (2026-11-30): adds Nvidia's side, counted the same way (N = ../nvidia-side-20261130), Nvidia's PAC, trade-group PACs, Nvidia's lobbying reports for the same bills.
Build the combined hearing set's tables (all eight leaders of the four committees before which Jensen Huang appears, Dec. 1 and Dec. 3, 2026).
Run: python3 -I tools/build_tables.py      (read-only on the project; writes only tables/ and pages/ of this folder)
Inputs (sha256 in tables/inputs.tsv): M/rankings.tsv, M/members.sqlite (gifts_card), M/bills/companion_counts.tsv, companion_reports.tsv,
member_named_bills.tsv, BILLSTATUS files, posts_all.tsv (text, date, url, is_repost only; the stance column is never read), the four pair folders'
saved pages (copied here with sha256) and their pair_summary.tsv (compared, never edited), china/tables/bills.tsv (GAIN AI Act reports without a number).
Bill report counts: the project's rule, a report naming either chamber's version (bills/companion_counts.tsv); for a bill with no companion in that table,
reports naming it by its own number (bills/member_named_bills.tsv)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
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
          M / 'bills' / 'member_named_bills.tsv', POSTS] + [HH / p / 'tables' / 'pair_summary.tsv' for p in ('hfac', 'hpsci', 'china', 'banking')] + [HH / 'china' / 'tables' / 'bills.tsv', M / 'filings' / 'C00503185' / '1901934.fec', M / 'donor_gifts.tsv', HH / 'hfac' / 'tables' / 'where_ended.tsv', HH / 'banking' / 'tables' / 'nrsc_direct.tsv', HH / 'banking' / 'tables' / 'nrsc_nine_via_other_jfc.tsv', Path((_RCH + '/README.md')), M / 'filings' / 'C00503185' / '2036910.fec', M / 'filings' / 'C00027466' / '2014360.fec',
          M / 'reattributions_applied.tsv', HH / 'hpsci' / 'pages' / 'lda-api-anthropic-2025.json', HH / 'banking' / 'pages' / 'lda-anthropic-from-2025-10-lake.json',
          HH / 'banking' / 'tables' / 'gain_reports_scan.tsv',
          # v8: Nvidia's side (N = nvidia-side-20261130) and the pair sets' Nvidia tables
          HH / 'nvidia-side-20261130' / 'tables' / 'by_member.tsv', HH / 'nvidia-side-20261130' / 'tables' / 'gifts_nvidia.tsv', HH / 'nvidia-side-20261130' / 'tables' / 'by_giver.tsv',
          HH / 'nvidia-side-20261130' / 'tables' / 'pac_gifts.tsv', HH / 'nvidia-side-20261130' / 'tables' / 'pac_reports_read.tsv', HH / 'nvidia-side-20261130' / 'CHECKS.txt',
          HH / 'china' / 'tables' / 'bills.tsv', HH / 'china' / 'tables' / 'gain_no_number.tsv', HH / 'hfac' / 'tables' / 'bill_reports.tsv', HH / 'hfac' / 'tables' / 'nvidia_gifts_check.tsv',
          HH / 'hpsci' / 'tables' / 'chairmen_four_both_sides.tsv', HH / 'banking' / 'tables' / 'nvidia_reports_bills.tsv', HH / 'banking' / 'tables' / 'facts.tsv',
          ROOT / 'research' / 'roster_serving.csv', M / 'fec-efile-bulk' / 'index.tsv',
          # v9: both companies' lobbyists (L = lobbyists-both-20261130) and N's earlier-years table
          HH / 'lobbyists-both-20261130' / 'tables' / 'by_member.tsv', HH / 'lobbyists-both-20261130' / 'tables' / 'gifts.tsv', HH / 'lobbyists-both-20261130' / 'READ_SUMMARY.txt',
          # v10: L's corrected measurement (v2) and this round's employer-source table
          HH / 'lobbyists-both-20261130' / 'tables' / 'coverage.tsv', HH / 'lobbyists-both-20261130' / 'CHANGES_v2.tsv', HH / 'lobbyists-both-20261130' / 'work' / 'checks2_run3.out', HERE / 'tables' / 'employer_sources.tsv',
          HH / 'nvidia-side-20261130' / 'tables' / 'gifts_nvidia_2020_2024.tsv',
          # v11 (reader round 6, B1-B3): N's spelling-and-refund measurement v2, the chip-export bill measurement, the reverse employer-conflict scan
          ] + [HH / 'nvidia-side-20261130' / 'spelling-v2' / f for f in ('READ_SUMMARY.txt', 'CHECKS.txt', 'by_member_v2.tsv', 'by_giver_v2.tsv', 'new_lines.tsv', 'refunds.tsv', 'first_filed.tsv', 'cards_affected.tsv', 'raw/2024347.tsv')] + [
          M / 'special' / 'chip-bills-gap-20261130' / f for f in ('READ_SUMMARY.txt', 'bills.tsv', 'leaders.tsv', 'contradictions.tsv')] + [
          M / 'special' / 'employer-conflicts-reverse-20261130' / f for f in ('conflicts.tsv', 'card_sentences.tsv')] + [M / 'rulings.tsv']
wr('inputs.tsv', ['path', 'sha256', 'bytes'], [(str(p), sha(p), p.stat().st_size) for p in INPUTS])

# ---------------------------------------------------------------- pages: copy what the cards quote (no fetches)
SRC = []
REPO_ROOT = Path(_RCH)
def page(rel):
    """Copy a pair folder's saved page here (once); return its local name and its text version."""
    # 'M:' the money-trace folder; 'R:' the three-chairmen repository (read-only; its saved primary records only); otherwise a pair folder
    if rel.startswith('E:'):   # v8: one filing from the FEC's daily e-filing archives on file (M/fec-efile-bulk/<day>.zip), extracted byte for byte
        ix = [r for r in rd(M / 'fec-efile-bulk' / 'index.tsv') if r['file_number'] == rel[2:]]; assert len(ix) == 1, rel
        src = M / 'fec-efile-bulk' / f"{ix[0]['day']}.zip"; name = f'efile--{rel[2:]}.fec'; dst = PG / name
        import zipfile
        b = zipfile.ZipFile(src).read(ix[0]['member'])
        if not dst.exists() or dst.read_bytes() != b: dst.write_bytes(b)
        src = f"{src}::{ix[0]['member']}"
    else:
        src = (M / rel[2:]) if rel.startswith('M:') else (REPO_ROOT / rel[2:]) if rel.startswith('R:') else (ROOT / 'research' / 'primary' / rel[2:]) if rel.startswith('P:') else HH / rel
        name = ('M' if rel.startswith('M:') else 'repo' if rel.startswith('R:') else 'primary' if rel.startswith('P:') else rel.split('/')[0]) + '--' + rel.split('/')[-1]; dst = PG / name
        if not dst.exists() or sha(dst) != sha(src): shutil.copyfile(src, dst)
    txt = TX / (name + '.txt')
    if not txt.exists():
        if name.endswith('.pdf'): out = subprocess.run(['pdftotext', '-layout', str(dst), '-'], capture_output=True, text=True, check=True).stdout
        elif name.endswith('.json'): out = dst.read_text(errors='replace')
        elif name.endswith('.fec'): out = dst.read_bytes().decode('latin-1').replace('\x1c', ' | ')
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
# v7 (ruling h): every rank is recomputed here from the counted totals (ties share a rank: 1 + the number of members of the chamber with more) and must equal
# rankings.tsv rank_counted; the printed-rank text columns of rankings.tsv are never read (they can be stale)
for r in serving:
    if float(r['counted']) > 0:
        want = 1 + sum(1 for x in serving if x['chamber'] == r['chamber'] and float(x['counted']) > float(r['counted']) + 1e-9)
        assert int(r['rank_counted']) == want, (r['key'], r['rank_counted'], want)
house_n = sum(1 for r in serving if r['chamber'] == 'H'); senate_n = sum(1 for r in serving if r['chamber'] == 'S')
senate_zero = sum(1 for r in serving if r['chamber'] == 'S' and float(r['counted']) == 0)
house_zero = sum(1 for r in serving if r['chamber'] == 'H' and float(r['counted']) == 0)
con = sqlite3.connect(f'file:{M / "members.sqlite"}?mode=ro', uri=True)
G = con.execute(f"select member_key, seq, date, usd, person, person_key, kind, committee, joint, source, occupation, filing_committee_id, filing_file, filing_line_no, filing_tran "
                f"from gifts_card where member_key in ({','.join('?' * 8)}) order by date, member_key, seq", KEYS).fetchall()
# R200 (v6): a reattribution counts for the person it names; M/reattributions_applied.tsv lists each applied line (the table repeats rows: deduplicated by filing and transaction)
RA = {}
for r in rd(M / 'reattributions_applied.tsv'):
    if r['member'] in KEYS: RA[(r['file'], r['tran'])] = r
RA_IN = {k: r for k, r in RA.items() if r['kind'] == 'reattributed_in'}
assert all(r['kind'] in ('reattributed_in',) for r in RA.values()), RA          # no reattributed_out among the eight
wr('gifts.tsv', ['member', 'seq', 'date', 'usd', 'person_as_filed', 'person_key', 'kind', 'committee', 'joint', 'source', 'occupation_as_filed',
                 'filing_committee_id', 'filing_file', 'filing_line_no', 'filing_tran', 'reattributed'],
   [[('' if v is None else v) for v in g] + ['yes' if (str(g[12]), str(g[14])) in RA_IN else ''] for g in G])
_got = [(str(g[12]), str(g[14])) for g in G if (str(g[12]), str(g[14])) in RA_IN]
assert sorted(_got) == sorted(RA_IN) and len(_got) == len(set(_got)), (_got, RA_IN)   # each applied line counted exactly once
wr('reattributions.tsv', ['member', 'filing', 'tran', 'date', 'usd', 'giver_as_filed', 'employer_as_filed', 'occupation_as_filed', 'election', 'memo_text', 'counterpart', 'source'],
   [[r['member'], r['file'], r['tran'], r['date'], r['amount'], r['giver_as_filed'], r['employer_as_filed'], r['occupation_as_filed'], r['election'], r['memo_text'], r['counterpart'], r['source']]
    for _, r in sorted(RA_IN.items())])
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
                '2026-12-01' if hearing != 'banking' else '2026-12-03', f'{float(r["counted"]):.2f}', r['rank_counted'], '#' + r['rank_counted'] + (' (tied)' if tied else '') if float(r['counted']) > 0 else '',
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
# v6: the reports that name the GAIN AI Act without a bill number, listed apart on one basis with the sibling sets (china bills.tsv family_extra uuids);
# registrant, year and period from the LDA listings saved by the Intelligence and Banking sets; the words as filed found on each saved LD-2 page
LDA = {}
for it in json.load(open(HH / 'banking' / 'pages' / 'lda-anthropic-from-2025-10-lake.json')) + json.load(open(HH / 'hpsci' / 'pages' / 'lda-api-anthropic-2025.json'))['results']:   # the Banking listing first (registrant as on the LD-2 page)
    u = it.get('filing_uuid'); reg = it['registrant']['name'] if isinstance(it.get('registrant'), dict) else it.get('registrant')
    LDA.setdefault(u, (reg, str(it['filing_year']), it['filing_period'], it['dt_posted'][:10]))
GAIN_WORDS = {'ba2fc44f-6b7a-42c0-abc8-a833ef824d69': 'S.Amdt. 3505 to S.2296 - Guaranteeing Access and Innovation for National Artificial Intelligence (GAIN AI) Act',
              '7d16065c-e4c6-465e-8b1b-1dc1e0bd3105': 'Export Controls GAIN AI Act'}
PER = {'first_quarter': ('01-01', '03-31'), 'second_quarter': ('04-01', '06-30'), 'third_quarter': ('07-01', '09-30'), 'fourth_quarter': ('10-01', '12-31')}
gn_rows = []
for u in china_b['H.R. 5885']['family_extra_uuids_anthropic'].split():
    reg, yr, per, posted_ = LDA[u]
    name, tx = page(f'hpsci/pages/ld2-{u}.html'); ok = norm(GAIN_WORDS[u]) in tx
    assert ok and u not in rep_rows, u
    gn_rows.append([u, reg, 'in-house' if reg.upper().startswith('ANTHROPIC') else 'outside', yr, per, f'{yr}-{PER[per][0]}', f'{yr}-{PER[per][1]}', posted_,
                    'Senate amendment 3505 to S. 2296, with the name' if '3505' in GAIN_WORDS[u] else 'by name, no number', name, GAIN_WORDS[u]])
gn_rows.sort(key=lambda r: r[5])
assert len(gn_rows) == int(china_b['H.R. 5885']['anthropic_family_extra']) == 2
wr('gain_nonum.tsv', ['uuid', 'registrant', 'class', 'year', 'period', 'period_from', 'period_to', 'posted', 'how_named', 'page', 'words_as_filed'], gn_rows)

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
REPO = Path((_RCH + '/README.md')); repo_txt = REPO.read_text()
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
# ---------------------------------------------------------------- v5: how the givers filed; memo lines; a gift the campaign did not itemise
ANTH = re.compile(r'anthrop|antrhop', re.I)
emp_lines = defaultdict(int); occ_only = []
for r in csv.DictReader(open(M / 'donor_gifts.tsv', newline='', encoding='utf-8'), delimiter='\t'):
    if r['member_key'] in KEYS and not r['is_candidate']:
        if ANTH.search(r['employer_as_filed']): emp_lines[r['person_key']] += 1
        elif ANTH.search(r['occupation_as_filed']): occ_only.append((r['person_key'], r['member_key'], float(r['usd'])))
        else: raise AssertionError(('no Anthropic in either field', r['person_key']))
F['givers_emp_field_n'] = sum(1 for k in gv if emp_lines[k] > 0); assert F['givers_emp_field_n'] == len(gv)
F['occ_only_lines'] = len(occ_only); F['occ_only_usd'] = sum(x[2] for x in occ_only); F['occ_only_members'] = '; '.join(sorted({x[1] for x in occ_only}))
F['occ_only_people'] = len({x[0] for x in occ_only})
F['first_year'] = min(g[2] for g in G)[:4]
# memo lines (memo code X) filed with an Anthropic employer or occupation on the eight's receiving committees' reports, not among the counted lines
cids = sorted({g[11] for g in G if g[11]}); seen = set(); memo = []
for cid in cids:
    for f in sorted((M / 'filings' / cid).glob('*.fec')):
        hdr = f.read_text(errors='replace').split('\n')[1].split('\x1c')
        for l in f.read_text(errors='replace').split('\n'):
            q = l.split('\x1c')
            if not q[0].startswith('SA') or len(q) < 44 or q[42] != 'X' or not ANTH.search(q[23] + ' ' + q[24]): continue
            if (cid, q[2]) in seen: continue
            seen.add((cid, q[2]))
            q = [x.strip('"') for x in q]
            pk = (re.sub(r'[^A-Z]', '', q[7].upper()) + ',' + q[8].upper().split(' ')[0]) if q[7] else ''
            memo.append([cid, f.name, q[2], q[3], 'yes' if pk in gv else 'no', q[19][:4] + '-' + q[19][4:6] + '-' + q[19][6:], f'{float(q[20]):.2f}', q[17], q[23], q[24], q[43], hdr[11] if len(hdr) > 11 else '', hdr[15] if len(hdr) > 15 else '', hdr[16] if len(hdr) > 16 else ''])
wr('memo_lines.tsv', ['committee_id', 'filing', 'tran_id', 'parent_tran', 'person_counted', 'date', 'usd', 'election', 'employer_as_filed', 'occupation_as_filed', 'memo_text', 'report', 'period_from', 'period_to'], memo)
# v6 (R200): every memo line of a person not counted would be a gap; the two reattribution lines (Ro for Congress, filing 1901934) are now counted
assert not [m for m in memo if m[4] == 'no'], [m for m in memo if m[4] == 'no']
kj = [m for m in memo if m[0] == 'C00503185' and 'Reattributed' in m[10]]
assert len(kj) == 2 and sorted((m[1].replace('.fec', ''), m[2]) for m in kj) == sorted(RA_IN), (kj, RA_IN)
kj = [m[:4] + m[5:] for m in kj]
F['reattr_lines'] = len(kj); F['reattr_usd'] = sum(float(m[5]) for m in kj); F['reattr_date'] = kj[0][4]; F['reattr_half_usd'] = float(kj[0][5])
F['reattr_from_date'] = '2025-03-14'; assert 'from 3/14/2025' in kj[0][9]
F['reattr_period_from'] = kj[0][11][:4] + '-' + kj[0][11][4:6] + '-' + kj[0][11][6:]; F['reattr_period_to'] = kj[0][12][:4] + '-' + kj[0][12][4:6] + '-' + kj[0][12][6:]
F['reattr_filing'] = kj[0][1].replace('.fec', '')
ra0 = next(iter(RA_IN.values()))
F['reattr_person_key'] = next(g[5] for g in G if (str(g[12]), str(g[14])) in RA_IN)
F['reattr_counted_n'] = sum(1 for g in G if (str(g[12]), str(g[14])) in RA_IN); F['reattr_counted_usd'] = sum(g[3] for g in G if (str(g[12]), str(g[14])) in RA_IN)
assert F['reattr_counted_usd'] == F['reattr_usd'] and F['reattr_counted_n'] == 2
assert not ANTH.search(ra0['counterpart']) and 'spouse' in ra0['memo_text']        # the spouse's original line was filed with another employer
F['reattr_person_members_n'] = sum(1 for k in KEYS if gv[F['reattr_person_key']].get(k, 0) > 0)
# Jandali's Aug. 19, 2026 second line ("Refund or reattribution will be made within 60 days") stays counted until a report shows otherwise
# a counted gift whose receiving committee itemised no line for it: dated by the conduit's (ActBlue's) report
DG = {}
for r in csv.DictReader(open(M / 'donor_gifts.tsv', newline='', encoding='utf-8'), delimiter='\t'):
    if r['member_key'] in KEYS and not r['is_candidate']: DG[(r['member_key'], r['seq'])] = r
cname = {g[7]: g[11] for g in G if g[11]}
unit = []
for g in G:
    cid = g[11] or cname.get(g[7], ''); nm = DG[(g[0], str(g[1]))]['name_as_filed']; last, _, first = nm.partition(','); first = first.strip().split(' ')[0].casefold()
    parts = [x.casefold() for x in re.split(r'[- ]', last.strip()) if x]
    hit = False
    for f in (M / 'filings' / cid).glob('*.fec'):
        for l in f.read_text(errors='replace').split('\n'):
            q = [x.strip('"') for x in l.split('\x1c')]
            if q[0].startswith('SA') and len(q) > 8 and q[8].casefold().startswith(first) and any(x in q[7].casefold() for x in parts): hit = True; break
        if hit: break
    if not hit: unit.append(g)
assert len(unit) == 1 and unit[0][0] == 'khanna' and unit[0][3] == 50, unit
F['conduit_n'] = len(unit); F['conduit_usd'] = unit[0][3]; F['conduit_date'] = unit[0][2]
wr('conduit_dated.tsv', ['member', 'seq', 'date', 'usd', 'person_key', 'committee', 'dated_by'], [[unit[0][0], unit[0][1], unit[0][2], unit[0][3], unit[0][5], unit[0][7], "ActBlue's report (conduit earmark; the campaign's reports carry no line for it)"]])
# card 5: who acted, under the headline's verbs (met, questioned, wrote to, spoke about); 'recipient' = Anthropic wrote to the member
acts = []
for e in rd(HERE / 'tools' / 'spec_events.tsv'):
    for a in e['acts'].split(';'):
        mk, act, basis = a.split(':'); acts.append([e['eid'], e['date'], mk, act, basis])
wr('contact_acts.tsv', ['eid', 'date', 'member', 'act', 'basis'], acts)
firm = {a[2] for a in acts if a[3] != 'recipient' and a[4] == 'record'}; ctx = {a[2] for a in acts if a[3] != 'recipient' and a[4] == 'context'} - firm
F['acts_firm_n'] = len(firm); F['acts_context_n'] = len(ctx); F['acts_context_member'] = '; '.join(sorted(ctx))
F['acts_n'] = len(firm | ctx)   # v7: Scott counted by the committee's account (its release says he led the June 11 hearing; records E06 passage)
for k in KEYS:
    F[f'acts_{k}'] = sum(1 for a in acts if a[2] == k and a[3] != 'recipient'); F[f'written_to_{k}'] = sum(1 for a in acts if a[2] == k and a[3] == 'recipient')
# card 11: House committees where both the chair and the ranking member received money
F['house_both_n'] = sum(1 for c in ('Foreign Affairs', 'Intelligence', 'China') if all(float(MEM[k]['counted_usd']) > 0 for k in KEYS if MEM[k]['committee'] == c))
F['house_cmte_n'] = 3
F['chairs_party'] = ''.join(sorted({MEM[k]['party'] for k in KEYS if MEM[k]['post'] == 'chair' and MEM[k]['chamber'] == 'H'}))
F['ranking_party'] = ''.join(sorted({MEM[k]['party'] for k in KEYS if MEM[k]['post'] == 'ranking' and MEM[k]['chamber'] == 'H'}))
# ---------------------------------------------------------------- v7 (round 8): Anthropic's PAC and the eight; gift concentration; Q3 2026 reports; lines under another employer
# the eight's committees (campaign, joint fundraising committee, leadership PAC), each verified by the committee name in its own latest filing
CMTES = {'mast': ['C00632257', 'C00583161', 'C00583153'], 'meeks': ['C00430991', 'C00833319', 'C00377143'], 'crawford': ['C00462374', 'C00927939', 'C00570770'],
         'himes': ['C00434191', 'C00494112'], 'moolenaar': ['C00561530', 'C00938795', 'C00583526'], 'khanna': ['C00503185'],
         'scott': ['C00540302', 'C00776526', 'C00827519'], 'warren': ['C00500843']}
for k in KEYS: assert set(g[11] for g in G if g[0] == k and g[11]) <= set(CMTES[k]), k        # every counted gift's committee is in the list
CNAME = {}
for k, cs in CMTES.items():
    for c in cs:
        f = sorted((M / 'filings' / c).glob('*.fec'))[-1]; CNAME[c] = f.read_text(errors='replace').split('\n')[1].split('\x1c')[2].strip('"')
PACID = 'C00946111'
# the PAC's side: every contribution line (SB23) in its reports on file, with its sent date, payee and candidate id
pac_lines, pac_files = [], []
for f in sorted((M / 'filings' / PACID).glob('*.fec')):
    lines = f.read_text(errors='replace').split('\n'); h = lines[1].split('\x1c'); pac_files.append((f.stem, h[13], h[14]))
    for l in lines:
        q = [x.strip('"') for x in l.split('\x1c')]
        if q[0].startswith('SB23'): pac_lines.append(dict(filing=f.stem, tran=q[2], kind=q[5], payee=q[6], date=q[19], usd=float(q[20]), purpose=q[22], cand=q[26] if len(q) > 26 else ''))
F['pac_reports_from'] = min(x[1] for x in pac_files); F['pac_reports_to'] = max(x[2] for x in pac_files); F['pac_reports_n'] = len(pac_files)
F['pac_reports_from'] = F['pac_reports_from'][:4] + '-' + F['pac_reports_from'][4:6] + '-' + F['pac_reports_from'][6:]; F['pac_reports_to'] = F['pac_reports_to'][:4] + '-' + F['pac_reports_to'][4:6] + '-' + F['pac_reports_to'][6:]
# the receiving side: every line naming the PAC (its id or name) on any report of the eight's committees, and any receipt line naming Nvidia (control-equipped negative)
ANTHPAC = re.compile(r'C00946111|ANTHROPIC PBC (?:POLITICAL ACTION COMMITTEE|PAC)', re.I)
recv, nv_recv = {}, []
for k, cs in CMTES.items():
    for c in cs:
        for f in sorted((M / 'filings' / c).glob('*.fec')):
            for l in f.read_text(errors='replace').split('\n'):
                q = [x.strip('"') for x in l.split('\x1c')]
                if not q[0].startswith('SA'): continue
                if ANTHPAC.search(l): recv.setdefault((c, q[2]), (k, c, f.stem, q[2], q[19], float(q[20]), q[6]))
                if q[5] != 'IND' and re.search(r'nvidia', l, re.I): nv_recv.append((k, c, f.stem, q[2]))   # a committee or organisation naming Nvidia (people who list Nvidia as employer are another measure)
assert not nv_recv, nv_recv
rows = []
for (c, t), (k, c_, fil, tran, rdate, usd, nm) in sorted(recv.items(), key=lambda x: x[1][4]):
    # the PAC's own line for it: same candidate committee name (case-insensitive) and amount
    m = [x for x in pac_lines if x['payee'].casefold() == CNAME[c].casefold() and abs(x['usd'] - usd) < .01]
    assert len(m) == 1, (k, c, m)
    m = m[0]; same = [x for x in pac_lines if x['date'] == m['date'] and x['kind'] == 'CCM' and x['usd'] > 0]
    rows.append([k, CNAME[c], c, m['filing'], m['tran'], m['date'][:4] + '-' + m['date'][4:6] + '-' + m['date'][6:], fil, tran, rdate[:4] + '-' + rdate[4:6] + '-' + rdate[6:],
                 f'{usd:.2f}', nm, len(same), m['cand']])
wr('pac_gifts.tsv', ['member', 'committee', 'committee_id', 'pac_filing', 'pac_tran', 'sent', 'receiving_filing', 'receiving_tran', 'received', 'usd', 'pac_name_as_filed',
                     'pac_candidate_committees_same_day', 'candidate_id'], rows)
# the PAC's lines to the eight, read from its side: by candidate id or by any of the eight's committee names; must equal the receiving side
CAND = {r[0]: r[12] for r in rows}
by_pac = [x for x in pac_lines if x['usd'] > 0 and (x['payee'].casefold() in {v.casefold() for v in CNAME.values()} or x['cand'] in CAND.values())]
assert sorted((x['filing'], x['tran']) for x in by_pac) == sorted((r[3], r[4]) for r in rows), (by_pac, rows)
assert not [x for x in pac_lines if re.search(r'moolenaar|khanna|ro for congress|tim scott|warren|tomorrow is meaningful|tulip', x['payee'], re.I)], 'a PAC line to one of the other four'
F['pac_members_n'] = len({r[0] for r in rows}); F['pac_usd'] = sum(float(r[9]) for r in rows); F['pac_lines'] = len(rows)
F['pac_members'] = '; '.join(r[0] for r in rows); F['pac_none'] = '; '.join(k for k in KEYS if k not in {r[0] for r in rows})
for r in rows: F[f'pac_{r[0]}_usd'] = float(r[9]); F[f'pac_{r[0]}_sent'] = r[5]; F[f'pac_{r[0]}_received'] = r[8]; F[f'pac_{r[0]}_sameday'] = r[11]
# the PAC's gifts to the four party committees on the same footing (each $15,000), and the NRSC's own receipt line
party = [x for x in pac_lines if x['kind'] == 'PTY' and x['usd'] > 0]
wr('pac_party.tsv', ['pac_filing', 'pac_tran', 'payee', 'sent', 'usd'], [[x['filing'], x['tran'], x['payee'], x['date'][:4] + '-' + x['date'][4:6] + '-' + x['date'][6:], f"{x['usd']:.2f}"] for x in party])
for x in party: F[f'pac_party_{x["payee"].lower()}_usd'] = x['usd']; F[f'pac_party_{x["payee"].lower()}_sent'] = x['date'][:4] + '-' + x['date'][4:6] + '-' + x['date'][6:]
assert F['pac_party_nrsc_usd'] == F['nrsc_pac_usd'] and F['pac_party_nrsc_sent'] == F['nrsc_pac_date'], (F['pac_party_nrsc_sent'], F['nrsc_pac_date'])
F['nrsc_pac_received'] = [r['nrsc_date'] for r in nd if r['one_of_the_nine'] == 'no'][0]
for f_ in [f'filings/{PACID}/{x[0]}.fec' for x in pac_files] + [f'filings/{r[2]}/{r[6]}.fec' for r in rows]:
    page('M:' + f_)
# Nvidia: no committee connected to it in the FEC's committee lists (tables/nvidia_pac_search.tsv, queried from the lake with a control: AnthroPAC found in 2026)
nps = rd(T / 'nvidia_pac_search.tsv')
assert all(r['nvidia_name_or_connected_org'] == '0' for r in nps) and [r for r in nps if r['cycle'] == '2026'][0]['anthropic_name_control'] == '1'
F['nvidia_pac_cycles'] = f"{min(r['cycle'] for r in nps)}-{max(r['cycle'] for r in nps)}"; F['nvidia_pac_list_date'] = max(r['list_ingested'] for r in nps)

# card 2: how bunched the gifts are in time (the fewest days that hold more than half the dollars), true on three readings of the reattributed gift
def bunch(gl):
    day = defaultdict(float)
    for d, usd in gl: day[d] += usd
    tot_ = sum(day.values()); v = sorted(day.values(), reverse=True); c = 0
    for i, x in enumerate(v, 1):
        c += x
        if c > tot_ / 2: return i, c, tot_, len(day)
base = [(g[2], g[3]) for g in G]
F['bunch_days'], F['bunch_usd'], _, F['gift_days'] = bunch(base); F['bunch_share'] = F['bunch_usd'] / tot
ra_ids = {(str(g[12]), str(g[14])) for g in G if (str(g[12]), str(g[14])) in RA_IN}
alt_orig = [(F['reattr_from_date'] if (str(g[12]), str(g[14])) in ra_ids else g[2], g[3]) for g in G]        # dated by the spouse's original gift
alt_none = [(g[2], g[3]) for g in G if (str(g[12]), str(g[14])) not in ra_ids]                                  # not counted at all (the v5 basis)
for alt in (alt_orig, alt_none):
    n_, u_, t_, _ = bunch(alt); assert n_ == F['bunch_days'], ('bunch days differ under another reading', n_)
for k in ('crawford', 'scott'):
    n_, u_, t_, _ = bunch([(g[2], g[3]) for g in G if g[0] == k]); top = max(defaultdict(float, {d: sum(g[3] for g in G if g[0] == k and g[2] == d) for d in {g[2] for g in G if g[0] == k}}).values())
    F[f'topday_share_{k}'] = top / F[f'{k}_counted_usd']
assert F['topday_share_crawford'] > .5 and F['topday_share_scott'] > .5

# cards 3 and 4: the last of Anthropic's third-quarter 2026 reports, by its posting date in the Senate's listings (saved Oct. 22, 2026)
LQ = []
for rel in ('P:C181-lda-q3/B_ANTHROPIC-PBC-751ebb87__p01.json', 'P:C181-lda-q3/B_ANTHROPIC-458c30bd__p01.json', 'P:C181-lda-q3/B_AQUIA-GROUP-ON-BEHALF-OF-ANTHROPIC-PBC-70a491d9__p01.json'):
    name, _ = page(rel)
    for it in json.load(open(PG / name))['results']:
        if it['filing_year'] == 2026 and it['filing_period'] == 'third_quarter' and 'ANTHROPIC' in it['client']['name'].upper():
            LQ.append([it['filing_uuid'], it['registrant']['name'], it['client']['name'], it['filing_type'], it['dt_posted'], it['dt_posted'][:10], name])
LQ = sorted({r[0]: r for r in LQ}.values(), key=lambda r: r[4])
wr('lda_q3_2026.tsv', ['uuid', 'registrant', 'client', 'type', 'posted_ts', 'posted', 'page'], LQ)
F['q3_last_posted'] = LQ[-1][5]; F['q3_reports_n'] = len(LQ)
assert F['q3_last_posted'] == '2026-10-21' and LQ[-1][0] not in rep_rows      # Navigators Global's report names none of these bills (bills.tsv uuids)

# lines filed under a counted giver's name with another employer, on any report of the eight's committees (not counted)
gnames = {}
for r in grows: gnames[r[0]] = r[0]
other_emp = {}
for k, cs in CMTES.items():
    for c in cs:
        for f in sorted((M / 'filings' / c).glob('*.fec')):
            for l in f.read_text(errors='replace').split('\n'):
                q = [x.strip('"') for x in l.split('\x1c')]
                if not q[0].startswith('SA11A') or len(q) < 44 or q[42] == 'X': continue
                pk = re.sub(r'[^A-Z]', '', q[7].upper()) + ',' + q[8].upper().split(' ')[0] if q[7] else ''
                if pk in gnames and not ANTH.search(q[23] + ' ' + q[24]):
                    other_emp.setdefault((c, q[2]), [k, CNAME[c], c, f.stem, q[2], q[19][:4] + '-' + q[19][4:6] + '-' + q[19][6:], f'{float(q[20]):.2f}', q[17], f'{q[8].title()} {q[7].title()}', q[23], q[24]])
OE = sorted(other_emp.values(), key=lambda r: (r[5], r[4]))
wr('other_employer_lines.tsv', ['member', 'committee', 'committee_id', 'filing', 'tran', 'date', 'usd', 'election', 'name_as_filed', 'employer_as_filed', 'occupation_as_filed'], OE)
TL = [r for r in OE if r[8] == 'Tao Lin']; TB = [r for r in OE if r[8] != 'Tao Lin']
# Tao Lin's two lines to Crawford's campaign (employer METR); four small lines to Warren under the name Thomas Brown, filed as not employed (a name only: not joined to
# the counted giver of that name, who filed with Anthropic); nothing else
assert len(TL) == 2 and {r[0] for r in TL} == {'crawford'} and {r[9] for r in TL} == {'METR'}, TL
assert len(TB) == 4 and {r[8] for r in TB} == {'Thomas Brown'} and {r[0] for r in TB} == {'warren'} and {r[10] for r in TB} == {'Not Employed'}, TB
F['oe_lines'] = len(TL); F['oe_usd'] = sum(float(r[6]) for r in TL); F['oe_date'] = TL[0][5]; F['oe_employer'] = TL[0][9]; F['oe_occupation'] = TL[0][10].lower()
F['oe_a_usd'] = float(TL[0][6]); F['oe_b_usd'] = float(TL[1][6]); F['oe_filing'] = TL[0][3]
F['tb_lines'] = len(TB); F['tb_usd'] = sum(float(r[6]) for r in TB)
page(f'M:filings/{TL[0][2]}/{TL[0][3]}.fec')

# ---------------------------------------------------------------- v8: Nvidia's side, counted the same way (folder N = ../nvidia-side-20261130, read-only)
# N counted gifts from people who list Nvidia as their employer to the eight by the Anthropic rule (its control reproduces every Anthropic figure, N/CHECKS.txt);
# this set copies the rows it uses, with their filing pointers, and confirms the largest lines on the filings themselves.
NV = HH / 'nvidia-side-20261130'
for rel in ('READ_SUMMARY.txt', 'CHECKS.txt', 'tables/by_member.tsv', 'tables/gifts_nvidia.tsv', 'tables/by_giver.tsv', 'tables/pac_gifts.tsv', 'tables/pac_reports_read.tsv',
            'tables/committees_read.tsv', 'tables/control_anthropic.tsv', 'nvpac/2009877.fec', 'nvpac/2022059.fec'):
    page('nvidia-side-20261130/' + rel)
assert (NV / 'CHECKS.txt').read_text().strip().endswith('checks: 0 FAIL'), 'N checks not clean'
NBM = {r['member']: r for r in rd(NV / 'tables' / 'by_member.tsv')}; assert list(NBM) == KEYS
# the control: N's Anthropic figures equal this set's, member by member (same code, employer word swapped)
for k in KEYS:
    r = NBM[k]
    assert abs(float(r['anthropic_counted_usd']) - float(MEM[k]['counted_usd'])) < .01 and int(r['anthropic_people']) == int(MEM[k]['people']) and int(r['anthropic_gifts']) == int(MEM[k]['gifts']), (k, 'N control')
NG = [r for r in rd(NV / 'tables' / 'gifts_nvidia.tsv') if r['kind'].startswith('counted')]
# v11 (B2): N's spelling-and-refund measurement v2 (N/spelling-v2, its checks 0 FAIL). Two of Warren's 2026 lines were first filed with employer 'Nvidia' (report
# 2024347) and amended to the misspelling 'Nuidiacarp' (2043267, 2048590): they count by the first-filed rule (R11). Its 2020-2024 lines filed 'NUIDIA CORP' count,
# and the one refund it finds ($675, July 2, 2024, file 1812571) is netted. Mellanox lines are not counted. Every figure below is re-summed from rows and asserted
# equal to by_member_v2.tsv.
NV2 = NV / 'spelling-v2'
def page_as(src, name, note):
    dst = PG / name
    if not dst.exists() or sha(dst) != sha(src): shutil.copyfile(src, dst)
    if name not in {s[0] for s in SRC}: SRC.append((name, sha(dst), dst.stat().st_size, f'{src} ({note})'))
    return dst
for rel in ('READ_SUMMARY.txt', 'CHECKS.txt', 'by_member_v2.tsv', 'by_giver_v2.tsv', 'new_lines.tsv', 'refunds.tsv', 'first_filed.tsv', 'cards_affected.tsv', 'raw/2024347.tsv'):
    page_as(NV2 / rel, 'nvidia-spelling-v2--' + rel.replace('/', '_'), 'N spelling-and-refund measurement v2, read-only')
assert (NV2 / 'CHECKS.txt').read_text().strip().endswith('checks: 0 FAIL'), 'N v2 checks not clean'
V2 = {r['member']: r for r in rd(NV2 / 'by_member_v2.tsv')}
NL = rd(NV2 / 'new_lines.tsv'); assert {r['member'] for r in NL} == {'warren'}
ffl = {l.split('|')[2]: l.split('|') for l in (NV2 / 'raw' / '2024347.tsv').read_text(errors='replace').split('\n') if l.startswith('SA11')}
latest = (M / 'filings' / 'C00500843' / '2048590.fec').read_bytes().decode('latin-1').split('\n'); page('M:filings/C00500843/2048590.fec')
wname = [r['committee'] for r in NG if r['committee_id'] == 'C00500843'][0]
for r in [x for x in NL if x['period'] == '2025-26']:
    q = ffl[r['tran']]; assert q[23] == 'Nvidia' and q[19] == r['date'].replace('-', '') and q[20] == r['amount'] and q[7] == 'McIntyre', q[:25]        # first filed: Nvidia
    z = [x.strip() for x in latest[int(r['line_no']) - 1].split('\x1c')]; assert z[2] == r['tran'] and z[23] == 'Nuidiacarp', z[:25]                       # latest: Nuidiacarp
    NG.append(dict(member='warren', committee_id='C00500843', committee=wname, committee_kind='campaign committee', giver=r['giver'], employer='Nvidia', occupation=r['occupation'],
                   city=r['city'], state=r['state'], date=r['date'], amount=r['amount'], filing='2024347', line_no='', tran=r['tran'], kind='counted',
                   source=f"committee report: first filed 2024347 with employer Nvidia; amended 2043267 and 2048590 (latest, line {r['line_no']}) to Nuidiacarp; counted by the first-filed rule (R11)"))
F['nv_firstfiled_lines'] = sum(1 for r in NL if r['period'] == '2025-26'); F['nv_firstfiled_usd'] = sum(float(r['amount']) for r in NL if r['period'] == '2025-26')
assert (F['nv_firstfiled_lines'], F['nv_firstfiled_usd']) == (2, 1250.0)
NBM = {k: dict(v) for k, v in NBM.items()}
for k in KEYS:
    v = V2[k]
    NBM[k].update(nvidia_counted_usd=v['p2526_corrected'], nvidia_people=v['p2526_people'], nvidia_gifts=v['p2526_gifts'], nvidia_from_committee_reports_usd=v['p2526_from_committee_reports'],
                  nvidia_conduit_only_usd=v['p2526_conduit_only'], givers_in_member_state=v['p2526_givers_in_member_state'], nvidia_2020_2024_usd=v['p2020_24_corrected'], nvidia_2020_2024_people=v['p2020_24_people'])
    rep_ = [r for r in NG if r['member'] == k and r['kind'] == 'counted']
    NBM[k]['nvidia_from_committee_reports_people'] = str(len({r['giver'].split(',')[0].strip().upper() + ',' + r['giver'].split(',')[1].strip().upper().split(' ')[0] for r in rep_}))
    assert abs(sum(float(r['amount']) for r in rep_) - float(v['p2526_from_committee_reports'])) < .01, (k, 'committee-report part')
assert NBM['warren']['nvidia_from_committee_reports_people'] == '3' and NBM['khanna']['nvidia_from_committee_reports_people'] == '9'
wr('nvidia_gifts.tsv', ['member', 'committee_id', 'committee', 'giver', 'employer', 'occupation', 'city', 'state', 'date', 'usd', 'filing', 'line_no', 'tran', 'kind', 'source'],
   [[r[c] for c in ('member', 'committee_id', 'committee', 'giver', 'employer', 'occupation', 'city', 'state', 'date', 'amount', 'filing', 'line_no', 'tran', 'kind', 'source')]
    for r in sorted(NG, key=lambda r: (KEYS.index(r['member']), r['date'], r['filing'], r['tran']))])
nvb = []
for k in KEYS:
    rows = [r for r in NG if r['member'] == k]; usd = sum(float(r['amount']) for r in rows)
    ppl = {re.sub(r'[^A-Z]', '', r['giver'].split(',')[0].upper()) + ',' + r['giver'].split(',')[1].strip().upper().split(' ')[0] for r in rows}
    assert abs(usd - float(NBM[k]['nvidia_counted_usd'])) < .01 and len(rows) == int(NBM[k]['nvidia_gifts']) and len(ppl) == int(NBM[k]['nvidia_people']), (k, usd, len(rows), len(ppl))
    assert all(r['committee'] and r['filing'] for r in rows)
    nvb.append([k, f'{usd:.2f}', len(ppl), len(rows), NBM[k]['nvidia_from_committee_reports_usd'], NBM[k]['nvidia_conduit_only_usd'], NBM[k]['nvidia_notice_only_usd'],
                NBM[k]['givers_in_member_state'], NBM[k]['nvidia_2020_2024_usd'], NBM[k]['nvidia_2020_2024_people'], MEM[k]['counted_usd'], MEM[k]['people'],
                ';'.join(sorted({r['committee_kind'] if 'committee_kind' in r else '' for r in rows}))])
    F[f'nv_{k}_usd'] = round(usd, 2); F[f'nv_{k}_people'] = len(ppl); F[f'nv_{k}_gifts'] = len(rows)
    F[f'nv_{k}_early_usd'] = float(NBM[k]['nvidia_2020_2024_usd'])
wr('nvidia_by_member.tsv', ['member', 'nvidia_usd', 'nvidia_people', 'nvidia_gifts', 'from_committee_reports_usd', 'conduit_only_usd', 'notice_only_usd', 'givers_in_member_state',
                            'nvidia_2020_2024_usd', 'nvidia_2020_2024_people', 'anthropic_usd', 'anthropic_people', 'committee_kinds'], nvb)
NGV = [r for r in rd(NV2 / 'by_giver_v2.tsv') if float(r['usd_2025_26']) > 0]      # v11: N v2 (the giver with the first-filed lines added)
F['nv_all_usd'] = round(sum(F[f'nv_{k}_usd'] for k in KEYS), 2); F['nv_people_n'] = len(NGV)
assert abs(F['nv_all_usd'] - float(V2['the eight']['p2526_corrected'])) < .01 and abs(F['nv_all_usd'] - 24802.45) < .01
assert F['nv_people_n'] == sum(F[f'nv_{k}_people'] for k in KEYS) == int(V2['the eight']['p2526_people']) == 30
assert sum(F[f'nv_{k}_gifts'] for k in KEYS) == int(V2['the eight']['p2526_gifts']) == 136
F['nv_multi_n'] = sum(1 for r in NGV if ';' in r['members'] or ',' in r['members']); assert F['nv_multi_n'] == 0      # no one who lists Nvidia gave to two of the eight
F['nv_with_money_n'] = sum(1 for k in KEYS if F[f'nv_{k}_usd'] > 0); F['nv_zero_n'] = len(KEYS) - F['nv_with_money_n']
assert [k for k in KEYS if F[f'nv_{k}_usd'] > 0] == ['khanna', 'scott', 'warren']
F['nv_khanna_share'] = F['nv_khanna_usd'] / F['nv_all_usd']
F['nv_campaign_only'] = int(all(r['committee_kind'] == 'campaign committee' for r in NG)); assert F['nv_campaign_only'] == 1
F['nv_conduit_usd_khanna'] = float(NBM['khanna']['nvidia_conduit_only_usd']); F['nv_notice_usd_khanna'] = float(NBM['khanna']['nvidia_notice_only_usd'])
F['nv_itemised_usd_khanna'] = float(NBM['khanna']['nvidia_from_committee_reports_usd'])
ca = [r for r in NG if r['member'] == 'khanna']; assert all(r['state'] == 'CA' for r in ca)
F['nv_khanna_ca_n'] = int(NBM['khanna']['givers_in_member_state'].split(' of ')[0]); assert F['nv_khanna_ca_n'] == F['nv_khanna_people'] == 22
F['nv_last_date'] = max(r['date'] for r in NG); F['nv_first_date'] = min(r['date'] for r in NG)
F['nv_scott_largest'] = max(float(r['amount']) for r in NG if r['member'] == 'scott')
# the largest lines, confirmed on the filings themselves (committee reports in M/filings, the 48-hour notice from the e-filing archive)
conf = []
top = sorted(NG, key=lambda r: (-float(r['amount']), r['date']))[:4]
for r in top:
    rel = f"M:filings/{r['committee_id']}/{r['filing']}.fec" if (M / 'filings' / r['committee_id'] / f"{r['filing']}.fec").exists() else f"E:{r['filing']}"
    name, _ = page(rel); raw = (PG / name).read_bytes().decode('latin-1')
    ln = [l for l in raw.split('\n') if r['tran'] in l.split('\x1c')]
    assert len(ln) == 1, (r['filing'], r['tran'], len(ln)); q = [x.strip() for x in ln[0].rstrip('\r').split('\x1c')]
    last = r['giver'].split(',')[0].strip(); amt = f"{float(r['amount']):.2f}"; d8 = r['date'].replace('-', '')
    ok = last in q and amt in q and d8 in q and any(re.fullmatch(r'nvidia', x, re.I) for x in q)
    assert ok, (r['filing'], r['tran'], q[:25])
    conf.append([r['member'], r['giver'], r['date'], amt, r['filing'], r['tran'], q[0], name, sha(PG / name), 'name, date, amount and employer NVIDIA on the line'])
wr('nvidia_confirmed.tsv', ['member', 'giver', 'date', 'usd', 'filing', 'tran', 'line_type', 'page', 'sha256', 'confirmed'], conf)
F['nv_confirmed_n'] = len(conf)
# Nvidia's PAC: its statement of organization (filed Aug. 27, 2026) and its one report on file (Aug. 17 to Sept. 30, 2026): no gift to any candidate or committee
f1 = (NV / 'nvpac' / '2009877.fec').read_bytes().decode('latin-1').split('\n'); h1 = [x.strip() for x in f1[1].split('\x1c')]
assert h1[0] == 'F1N' and h1[1] == 'C00960070' and 'NVIDIA Corporation' in h1 and h1[3].startswith('NVIDIA Corporation Employees Federal Political Action Committee')
F['nvpac_registered'] = '2026-08-27'; assert '20260827' in h1
q3 = (NV / 'nvpac' / '2022059.fec').read_bytes().decode('latin-1').split('\n'); h3 = [x.strip() for x in q3[1].split('\x1c')]
assert h3[0] == 'F3XN' and h3[9] == 'Q3' and h3[13] == '20260817' and h3[14] == '20260930', h3[:16]
F['nvpac_from'] = '2026-08-17'; F['nvpac_to'] = '2026-09-30'
sb = [l.split('\x1c')[0] for l in q3 if l.startswith('SB')]
F['nvpac_sb_lines'] = len(sb); F['nvpac_gift_lines'] = sum(1 for t in sb if t.upper().startswith(('SB23', 'SB22', 'SB21A', 'SB24', 'SB25', 'SB26', 'SB27', 'SB28')))
assert F['nvpac_sb_lines'] == 15 and F['nvpac_gift_lines'] == 0 and set(t.upper() for t in sb) == {'SB21B'}      # control: the read sees the 15 operating-expense lines
nvf = [r for r in rd(M / 'fec-efile-bulk' / 'index.tsv') if r['filer_id'] == 'C00960070']
assert sorted(r['file_number'] for r in nvf) == ['2009877', '2022059'], nvf      # no later report in the archives on file
F['efile_index_last_day'] = max(r['day'] for r in rd(M / 'fec-efile-bulk' / 'index.tsv'))
page('R:data/money/raw/fec/bulk/cm26_selected.txt')
assert 'C00960070|NVIDIA CORPORATION EMPLOYEES FEDERAL POLITICAL ACTION COMMITTEE (NVPAC)' in (PG / 'repo--cm26_selected.txt').read_text() and '|NVIDIA CORPORATION|' in (PG / 'repo--cm26_selected.txt').read_text()
# trade groups whose members include Nvidia: their PACs' gifts to the eight (N/tables/pac_gifts.tsv), confirmed on each PAC's own report
TP = []
for r in rd(NV / 'tables' / 'pac_gifts.tsv'):
    name, _ = page('E:' + r['filing']); raw = (PG / name).read_bytes().decode('latin-1')
    ln = [l for l in raw.split('\n') if l.split('\x1c')[2:3] == [r['tran']]]; assert len(ln) == 1, r
    q = [x.strip() for x in ln[0].split('\x1c')]
    assert q[0] == r['line'] and r['to_committee_id'] in q and f"{float(r['usd']):.2f}" in q and r['date'].replace('-', '') in q, q[:30]
    TP.append([r['pac_id'], r['pac'], r['member'], r['to_committee'], r['date'], r['usd'], r['filing'], r['tran'], name, sha(PG / name)])
wr('trade_pac_gifts.tsv', ['pac_id', 'pac', 'member', 'to_committee', 'date', 'usd', 'filing', 'tran', 'page', 'sha256'], TP)
for m in ('mast', 'meeks'):
    for code in ('SIA', 'ITI'):
        F[f'tp_{code.lower()}_{m}_usd'] = sum(float(r[5]) for r in TP if r[2] == m and f'({code})' in r[1])
        F[f'tp_{code.lower()}_{m}_n'] = sum(1 for r in TP if r[2] == m and f'({code})' in r[1])
assert (F['tp_sia_mast_usd'], F['tp_sia_meeks_usd'], F['tp_iti_mast_usd'], F['tp_iti_meeks_usd']) == (3500, 2500, 1000, 0)
assert not any(r[2] not in ('mast', 'meeks') for r in TP) and not any('TechNet' in r[1] for r in TP)
F['tp_usd'] = sum(float(r[5]) for r in TP); F['tp_mast_usd'] = F['tp_sia_mast_usd'] + F['tp_iti_mast_usd']
F['tp_sia_meeks_date'] = [r[4] for r in TP if r[2] == 'meeks'][0]
PR = rd(NV / 'tables' / 'pac_reports_read.tsv')
F['tp_technet_reports'] = sum(1 for r in PR if r['pac_id'] == 'C00328369'); F['tp_reports_to'] = max(r['cov_through'] for r in PR if r['pac_id'] != 'C00960070')
F['tp_reports_to'] = F['tp_reports_to'][:4] + '-' + F['tp_reports_to'][4:6] + '-' + F['tp_reports_to'][6:]
for pid, code in (('C00613521', 'sia'), ('C00419036', 'iti'), ('C00328369', 'technet')):
    x = max(r['cov_through'] for r in PR if r['pac_id'] == pid); F[f'tp_{code}_to'] = x[:4] + '-' + x[4:6] + '-' + x[6:]
    x = min(r['cov_from'] for r in PR if r['pac_id'] == pid); F[f'tp_{code}_from'] = x[:4] + '-' + x[4:6] + '-' + x[6:]
assert F['tp_sia_to'] == F['tp_iti_to'] == '2026-10-14' and F['tp_technet_to'] == '2026-11-23'
# the trade groups' member lists, as saved Nov. 14, 2026 (three-chairmen repository sources/trade-groups; the list does not say who was a member when a gift was made)
TG = []
for code, f_ in (('SIA', 'sia-members.txt'), ('ITI', 'iti-members.txt'), ('TechNet', 'technet-members.txt')):
    name, _ = page('R:sources/trade-groups/' + f_); t = (PG / name).read_text()
    names = [l.strip() for l in t.split('\n')]
    nv = any(re.fullmatch(r'nvidia', x, re.I) for x in names); an = any(re.fullmatch(r'anthropic', x, re.I) for x in names)
    fetched = re.search(r'FETCHED: (\d{4}-\d\d-\d\d)', t).group(1)
    TG.append([code, name, fetched, int(nv), int(an), sha(PG / name)])
wr('trade_group_members.tsv', ['group', 'page', 'saved', 'lists_nvidia', 'lists_anthropic', 'sha256'], TG)
assert [(r[0], r[3], r[4]) for r in TG] == [('SIA', 1, 0), ('ITI', 1, 0), ('TechNet', 1, 1)]
F['tg_saved'] = TG[0][2]
# Khanna: all 22 givers who list Nvidia filed California addresses; his district (California 17) takes in part of Santa Clara County (Census Bureau's district-to-county
# file, 119th Congress); Nvidia's principal executive offices are in Santa Clara, Calif. (its Form 8-K cover page)
CEN = PG / 'census--tab20_cd11920_county20_natl.txt'      # fetched by this round (v8) 2026-11-30 from the URL below; read as data
SRC.append((CEN.name, sha(CEN), CEN.stat().st_size, 'https://www2.census.gov/geo/docs/maps-data/data/rel2020/cd-sld/tab20_cd11920_county20_natl.txt (fetched 2026-11-30T20:10:51Z by round v8)'))
ros = [r for r in csv.reader(open(ROOT / 'research' / 'roster_serving.csv', encoding='utf-8')) if len(r) > 6 and r[5] == 'K000389']
assert len(ros) == 1 and ros[0][2] == 'CA' and ros[0][3] == '17', ros
cen = [l.split('|') for l in CEN.read_text(encoding='utf-8-sig').split('\n') if l.startswith('2') or l.startswith('O')]
cd17 = [r for r in cen if len(r) > 9 and r[1] == '0617']
assert sorted(r[9] for r in cd17) == ['Alameda County', 'Santa Clara County'], cd17
F['khanna_cd'] = '17'; F['khanna_cd_counties'] = '; '.join(sorted(r[9] for r in cd17))
F['khanna_cd_sc_land_share'] = int([r for r in cd17 if r[9] == 'Santa Clara County'][0][15]) / int(cd17[0][3])
eight_k = norm((TX / 'repo--nvda-20261111-8k.htm.txt').read_text(errors='replace'))
assert re.search(r'2788 San Tomas Expressway , Santa Clara , CA 95051 \(Address of principal executive offices\)', eight_k), 'Nvidia HQ line'
F['nv_hq_city'] = 'Santa Clara'
wr('khanna_place.tsv', ['fact', 'value', 'record'], [['district', 'California 17', 'research/roster_serving.csv (K000389, CA-17)'],
   ['counties of the district', F['khanna_cd_counties'], CEN.name + ' rows GEOID_CD119_20 = 0617'],
   ['Santa Clara County share of the district land area', f"{F['khanna_cd_sc_land_share']:.3f}", CEN.name],
   ['Nvidia principal executive offices', '2788 San Tomas Expressway, Santa Clara, CA 95051', 'repo--nvda-20261111-8k.htm (Form 8-K cover page)'],
   ['Khanna givers who list Nvidia, filing a California address', f"{F['nv_khanna_ca_n']} of {F['nv_khanna_people']}", 'nvidia_gifts.tsv state column']])
# Nvidia's lobbying reports naming the same bills, by the same rule (the bill or its version in the other chamber; latest version of each report), counted here from
# the Senate's lists for Nvidia saved by the Intelligence set (hpsci/pages/lda-api-nvidia-2024..2026.json) and checked against the four pair sets' own tables
NVL = []
for y in (2024, 2025, 2026):
    name, _ = page(f'hpsci/pages/lda-api-nvidia-{y}.json'); d = json.load(open(PG / name)); assert d['count'] == len(d['results']) and not d['next']
    NVL += d['results']
lat = {}
for x in NVL:
    k_ = (x['registrant']['id'], x['filing_year'], x['filing_period'])
    if k_ not in lat or x['dt_posted'] > lat[k_]['dt_posted']: lat[k_] = x
def brx(b):
    ch, n = b.split(' '); pre = r'H\.?\s?R\.?' if ch == 'H.R.' else r'S\.?'
    return re.compile(r'(?<![A-Za-z.])' + pre + r'\s?' + n + r'(?!\d)')
def nv_reports(nums, pool):
    return sorted(x['filing_uuid'] for x in pool if any(brx(n).search(' '.join(a['description'] or '' for a in x['lobbying_activities'])) for n in nums))
SIB = {}
for r in rd(HH / 'china' / 'tables' / 'bills.tsv'): SIB.setdefault(r['bill'], {})['china'] = r['nvidia_reports_either']
for r in rd(HH / 'hfac' / 'tables' / 'bill_reports.tsv'):
    if r['side'] == 'nvidia': SIB.setdefault(r['bill'], {})['hfac'] = r['reports']
for r in rd(HH / 'hpsci' / 'tables' / 'chairmen_four_both_sides.tsv'): SIB.setdefault(r['bill'], {})['hpsci'] = r['nvidia_reports']
for r in rd(HH / 'banking' / 'tables' / 'nvidia_reports_bills.tsv'): SIB.setdefault(r['house_version'] or r['bill'], {})['banking (Oct. 2025 to Sept. 2026 only)'] = r['nvidia_reports_either']
nbr = []
for b in rd(T / 'bills.tsv'):
    nums = [x for x in (b['house'], b['senate']) if x]
    u = nv_reports(nums, lat.values()); ua = nv_reports(nums, NVL)
    sib = SIB.get(b['house'] or b['senate'], {})
    for setname, v in sib.items():
        if not setname.startswith('banking'): assert int(v) == len(u), (b['family'], setname, v, len(u))
    inh = sum(1 for x in lat.values() if x['filing_uuid'] in u and 'NVIDIA' in x['registrant']['name'].upper())
    nbr.append([b['family'], b['house'], b['senate'], b['anthropic_reports'], len(u), len(ua), ' '.join(x[:8] for x in u), '; '.join(f'{a}={v}' for a, v in sorted(sib.items())) or 'no sibling table', inh, len(u) - inh])
    F['nvrep_' + re.sub(r'[^a-z]', '', b['family'].lower()) + '_inhouse'] = inh; F['nvrep_' + re.sub(r'[^a-z]', '', b['family'].lower()) + '_outside'] = len(u) - inh
    F['nvrep_' + re.sub(r'[^a-z]', '', b['family'].lower())] = len(u)
# the SAFE Chips Act (S. 3374, Warren cosponsors; named in no Anthropic report): Nvidia's reports too
u = nv_reports(['S. 3374'], lat.values()); assert len(u) == int([r for r in rd(HH / 'banking' / 'tables' / 'nvidia_reports_bills.tsv') if r['bill'] == 'S. 3374'][0]['nvidia_reports_either'])
F['nvrep_safechips'] = len(u)
nbr.append(['SAFE Chips Act (named in no Anthropic report)', '', 'S. 3374', '0', len(u), len(nv_reports(['S. 3374'], NVL)), ' '.join(x[:8] for x in u), 'banking (Oct. 2025 to Sept. 2026 only)=' + str(len(u)), 0, 0])
# control on the in-house split: hfac's own Nvidia split (bill_reports.tsv in_house/outside)
for r in rd(HH / 'hfac' / 'tables' / 'bill_reports.tsv'):
    if r['side'] == 'nvidia' and int(r['reports']):
        mine = [x for x in nbr if x[1] == r['bill']][0]; assert (mine[8], mine[9]) == (int(r['in_house']), int(r['outside'])), (r['bill'], mine[8:], r)
wr('nvidia_bill_reports.tsv', ['family', 'house', 'senate', 'anthropic_reports', 'nvidia_reports', 'nvidia_filings_any_version', 'nvidia_uuids', 'sibling_tables', 'nvidia_in_house', 'nvidia_outside'], nbr)
F['nvidia_lda_reports_n'] = len(lat); F['nvidia_lda_filings_n'] = len(NVL)
# control: the count reproduces the pair sets' Nvidia counts for the five bills they carry (asserted above) and sees a hit (Chip Security Act 11)
assert F['nvrep_chipsecurityact'] == 11 and F['nvrep_aioverwatchact'] == 6 and F['nvrep_remoteaccesssecurityact'] == 5 and F['nvrep_matchact'] == 0 and F['nvrep_gainaiact'] == 1
assert F['nvrep_kidsonlinesafetyact'] == 0 and F['nvrep_ratepayerprotectionact'] == 0 and F['nvrep_bladeact'] == 0
BF = {b['family']: b for b in rd(T / 'bills.tsv')}
nov12 = [r for r in nbr if r[0] in BF and BF[r[0]]['in_nov12_list'] == 'yes']
F['nv_nov12_named_n'] = sum(1 for r in nov12 if r[4] > 0); F['nov12_both_named_n'] = sum(1 for r in nov12 if r[4] > 0 and int(r[3]) > 0)
seven = [r for r in nbr if r[0] in BF and int(r[3]) > 0]; F['nv_of_seven_n'] = sum(1 for r in seven if r[4] > 0)
assert (F['nv_nov12_named_n'], F['nov12_both_named_n'], F['nv_of_seven_n']) == (3, 2, 3)
# the leaders who back at least one of the four bills the chairs named, and at least one of Nvidia's three
B4 = [b for b in rd(T / 'bills.tsv') if b['in_nov12_list'] == 'yes']
F['nov12_backers_any_n'] = sum(1 for k in KEYS if any(b['role_' + k] for b in B4))
F['nv_nov12_backers_n'] = sum(1 for k in KEYS if any(b['role_' + k] for b in B4 if F['nvrep_' + re.sub(r'[^a-z]', '', b['family'].lower())] > 0))
# the GAIN AI Act without a bill number on Nvidia's side (china/tables/gain_no_number.tsv: two Nvidia reports name Senate amendment 3505 without the act's name)
GNN = [r for r in rd(HH / 'china' / 'tables' / 'gain_no_number.tsv') if r['side'] == 'nvidia']
assert len(GNN) == 2 and all(r['uuid'][:8] in {x['filing_uuid'][:8] for x in lat.values()} for r in GNN)
F['nv_gain_nonum_n'] = len(GNN)
wr('nvidia_gain_nonum.tsv', list(GNN[0].keys()), [list(r.values()) for r in GNN])
# card 12 detail (N/by_member.tsv parts) and the NRSC's lines filed with employer Nvidia (banking/tables/nvidia_employer_gifts.tsv, read only)
for k in ('khanna', 'warren', 'scott'):
    F[f'nv_{k}_rep_usd'] = float(NBM[k]['nvidia_from_committee_reports_usd']); F[f'nv_{k}_rep_people'] = int(NBM[k]['nvidia_from_committee_reports_people'])
    F[f'nv_{k}_cond_usd'] = float(NBM[k]['nvidia_conduit_only_usd']); F[f'nv_{k}_cond_new_people'] = int(NBM[k]['nvidia_conduit_only_new_people']); F[f'nv_{k}_cond_gifts'] = int(NBM[k]['nvidia_conduit_only_gifts'])
    F[f'nv_{k}_note_usd'] = float(NBM[k]['nvidia_notice_only_usd']); F[f'nv_{k}_note_new_people'] = int(NBM[k]['nvidia_notice_only_new_people'])
    assert abs(F[f'nv_{k}_rep_usd'] + F[f'nv_{k}_cond_usd'] + F[f'nv_{k}_note_usd'] - F[f'nv_{k}_usd']) < .01
nt = [r for r in NG if r['kind'] == 'counted (notice)']; assert len(nt) == 1 and nt[0]['member'] == 'khanna'
F['nv_notice_date'] = nt[0]['date']; F['nv_notice_filing'] = nt[0]['filing']
assert all('WinRed' in r['source'] for r in NG if r['member'] == 'scott') and F['nv_scott_rep_usd'] == 0
assert all('ActBlue' in r['source'] for r in NG if r['member'] in ('khanna', 'warren') and r['kind'] == 'counted (conduit)')
F['nv_early_from'] = '2020'; F['nv_early_to'] = '2024'
assert F['first_year'] == '2025' or F['first_year'] == 2025
NR = [r for r in rd(HH / 'banking' / 'tables' / 'nvidia_employer_gifts.tsv') if r['recipient'] == 'nrsc' and r['memo'] == 'no']
sg = {(r['giver'].split(',')[0].strip().upper()) for r in NG if r['member'] == 'scott'}
wr('nrsc_nvidia.tsv', list(NR[0].keys()) + ['one_of_scotts_nvidia_givers'], [list(r.values()) + ['yes' if r['surname'].upper() in sg else 'no'] for r in NR])
F['nrsc_nv_people'] = len({(r['surname'], r['first']) for r in NR}); F['nrsc_nv_usd'] = round(sum(float(r['usd']) for r in NR), 2)
F['nrsc_nv_scott_overlap'] = sum(1 for r in NR if r['surname'].upper() in sg)
assert (F['nrsc_nv_people'], F['nrsc_nv_usd'], F['nrsc_nv_scott_overlap']) == (1, 226.82, 0)
# what the pair sets print for Nvidia's side, beside this set's like-for-like figure (read only; recorded, never edited)
pcn = []
cs = {r['key']: r for r in rd(HH / 'china' / 'tables' / 'pair_summary.tsv')}
for k in ('moolenaar', 'khanna'):
    v = cs[k].get('nvidia_employees_usd', '')
    pcn.append([k, 'china', 'nvidia_employees_usd', f"{F['nv_' + k + '_usd']:.2f}", v, 'same' if v and abs(float(v) - F['nv_' + k + '_usd']) < .01 else
                ('DIFFERENT (basis: the pair set counts lines its committees itemise; this set adds conduit earmarks and 48-hour-notice lines, as for Anthropic; '
                 f"the pair figure equals this set's committee-report part {NBM[k]['nvidia_from_committee_reports_usd']})" if v and abs(float(v) - float(NBM[k]['nvidia_from_committee_reports_usd'])) < .01 else 'DIFFERENT')])
bf = {r['key']: r for r in rd(HH / 'banking' / 'tables' / 'facts.tsv')}
for k in ('scott', 'warren'):
    v = bf.get(f'nv_{k}_usd', {}).get('value', '')
    pcn.append([k, 'banking', f'nv_{k}_usd', f"{F['nv_' + k + '_usd']:.2f}", v, 'same' if v and abs(float(v) - F['nv_' + k + '_usd']) < .01 else
                ('DIFFERENT (basis: the pair set counts lines its committees itemise; this set adds conduit earmarks, as for Anthropic; '
                 f"the pair figure equals this set's committee-report part {NBM[k]['nvidia_from_committee_reports_usd']})" if v and abs(float(v) - float(NBM[k]['nvidia_from_committee_reports_usd'])) < .01 else 'DIFFERENT')])
hg = rd(HH / 'hfac' / 'tables' / 'nvidia_gifts_check.tsv')
for k in ('mast', 'meeks'):
    v = sum(int(r['lines_naming_nvidia']) for r in hg if r['member'] == k)
    pcn.append([k, 'hfac', 'lines_naming_nvidia (count of lines)', str(F['nv_' + k + '_gifts']), str(v), 'same' if v == F['nv_' + k + '_gifts'] else 'DIFFERENT'])
for r in nbr:
    for a, v in ([x.split('=') for x in r[7].split('; ')] if r[7] != 'no sibling table' else []):
        pcn.append([r[0], a, 'nvidia lobbying reports naming the bill', str(r[4]), v, 'same' if int(v) == r[4] else ('DIFFERENT (basis: Oct. 2025 to Sept. 2026 only)' if a.startswith('banking') else 'DIFFERENT')])
wr('pair_compare_nvidia.tsv', ['member_or_bill', 'pair', 'field', 'this_set', 'pair_set', 'result'], pcn)

# ---------------------------------------------------------------- v9 (round 10): reader round 4 points, both companies' lobbyists, the small-gift sentence
# (a) Nvidia's PAC: why its one report starts Aug. 17 while its statement of organization is dated Aug. 27: the report's first transaction is a bank fee of Aug. 17
q3t = [[x.strip() for x in l.split('\x1c')] for l in q3[2:] if l[:2] in ('SA', 'SB')]
d_all = sorted(x for q in q3t for x in q if re.fullmatch(r'2026\d{4}', x))
first = [q for q in q3t if '20260817' in q]
assert d_all[0] == '20260817' and len(first) == 1 and first[0][0].upper() == 'SB21B' and 'Bank Fee' in first[0], first
F['nvpac_first_txn'] = '2026-08-17'; F['nvpac_first_txn_kind'] = 'bank fee'
assert min(x for q in q3t if q[0].upper().startswith('SA11') for x in q if re.fullmatch(r'2026\d{4}', x)) == '20260827'   # its first gifts received are dated the day it registered
F['nvpac_first_receipt'] = '2026-08-27'
# (b) earlier years: the FEC's bulk files by election cycle; Khanna's $8,250 includes one $500 gift dated Dec. 3, 2019 (2020-cycle file)
NE = [r for r in rd(NV / 'tables' / 'gifts_nvidia_2020_2024.tsv') if r['kind'].startswith('counted')]
page('nvidia-side-20261130/tables/gifts_nvidia_2020_2024.tsv')
# v11 (B2): N v2 adds Warren's 2020-2021 lines filed 'NUIDIA CORP' and nets the one refund ($675 of July 2, 2024, file 1812571, to the May 8, 2024 gift)
NE_new = [r for r in NL if r['period'].startswith('2020-24')]
RF = [r for r in rd(NV2 / 'refunds.tsv') if r['company'] == 'nvidia']
assert len(RF) == 1 and RF[0]['member'] == 'warren' and float(RF[0]['refund_amount']) == 675 and RF[0]['filing'] == '1812571'
assert any(r['member'] == 'warren' and r['date'] == RF[0]['gift_date'] and float(r['amount']) == float(RF[0]['gift_amount']) for r in NE)   # the refunded gift is on N's list
for k in ('khanna', 'warren', 'scott'):
    s_ = sum(float(r['amount']) for r in NE if r['member'] == k) + sum(float(r['amount']) for r in NE_new if r['member'] == k) - sum(float(r['refund_amount']) for r in RF if r['member'] == k)
    assert abs(s_ - F[f'nv_{k}_early_usd']) < .01 and abs(s_ - float(V2[k]['p2020_24_corrected'])) < .01, (k, s_)
F['nv_warren_early_refund_usd'] = float(RF[0]['refund_amount']); F['nv_warren_early_refund_date'] = RF[0]['refund_date']
F['nv_early_all_usd'] = round(sum(F[f'nv_{k}_early_usd'] for k in KEYS), 2); assert abs(F['nv_early_all_usd'] - float(V2['the eight']['p2020_24_corrected'])) < .01 and F['nv_early_all_usd'] == 16328.0
NE = NE + [dict(r, cycle_table=r['period'].split('table ')[1].rstrip(')')) for r in NE_new]
# v12 (B2): every committee of the eight in the 2020-2024 cycles (N/spelling-v2/committees-v3): Warren for President, Inc. adds $23,784 (190 lines, 37 people,
# March 2019 to March 2020); no other member and no Anthropic figure changes. Re-summed from added_lines.tsv and asserted equal to by_member_v3.tsv.
NV3 = NV2 / 'committees-v3'
for rel in ('READ_SUMMARY.txt', 'CHECKS.txt', 'by_member_v3.tsv', 'added_lines.tsv', 'committees.tsv', 'shared_context.tsv', 'cards_affected.tsv'):
    page_as(NV3 / rel, 'nvidia-committees-v3--' + rel, 'N committees measurement (round 3), read-only')
assert (NV3 / 'CHECKS.txt').read_text().strip().endswith('checks: 0 FAIL')
V3 = {(r['company'], r['member']): r for r in rd(NV3 / 'by_member_v3.tsv')}
AL = [r for r in rd(NV3 / 'added_lines.tsv') if r['kind'].startswith('counted')]
assert {(r['member'], r['committee_id']) for r in AL} == {('warren', 'C00693234')}
F['nv_warren_pres_usd'] = round(sum(float(r['amount']) for r in AL), 2); F['nv_warren_pres_gifts'] = len(AL)
F['nv_warren_pres_people'] = len({r['giver'].split(',')[0].strip().upper() + ',' + r['giver'].split(',')[1].strip().upper().split(' ')[0] for r in AL})
F['nv_warren_pres_first'] = min(r['date'] for r in AL); F['nv_warren_pres_last'] = max(r['date'] for r in AL)
assert (F['nv_warren_pres_usd'], F['nv_warren_pres_gifts'], F['nv_warren_pres_people']) == (23784.0, 190, 37) and F['nv_warren_pres_first'][:7] == '2019-03' and F['nv_warren_pres_last'][:7] == '2020-03'
F['nv_warren_early_senate_usd'] = F['nv_warren_early_usd']
F['nv_warren_early_all_usd'] = round(F['nv_warren_early_senate_usd'] + F['nv_warren_pres_usd'], 2)
assert abs(F['nv_warren_early_all_usd'] - float(V3[('nvidia', 'warren')]['p2020_24_with_added'])) < .01 and F['nv_warren_early_all_usd'] == 31812.0
F['nv_early_all_v3_usd'] = float(V3[('nvidia', 'the eight')]['p2020_24_with_added']); F['nv_early_all_v3_people'] = int(V3[('nvidia', 'the eight')]['p2020_24_people_with_added'])
assert (F['nv_early_all_v3_usd'], F['nv_early_all_v3_people']) == (40112.0, 49)
assert all(float(V3[('anthropic', k)]['p2020_24_with_added']) == 0 for k in KEYS) and all(float(V3[('nvidia', k)]['p2020_24_added_committees']) == 0 for k in KEYS if k != 'warren')
# $2,143 of her Senate figure is on lines filed with the misspelling 'NUIDIA CORP' (N v2 new_lines.tsv, 2020-2021)
F['nv_warren_early_misspelt_usd'] = round(sum(float(r['amount']) for r in NE_new if r['member'] == 'warren'), 2); assert F['nv_warren_early_misspelt_usd'] == 2143.0
assert {r['employer_as_filed'] for r in NE_new} == {'NUIDIA CORP'}
# one line confirmed in the FEC bulk table itself (lake, read-only; cached here so a rebuild reads no database)
cache_ = T / 'warren_pres_lake_check.tsv'
if not cache_.exists():
    out_ = subprocess.run(['lake-psql', '-X', '-At', '-F', '\t', '-c', "select sub_id, name, employer, transaction_dt, transaction_amt, cmte_id from lake.fec_individual_contributions where sub_id='4091120191672511424'"],
                          capture_output=True, text=True, check=True).stdout
    cache_.write_text('sub_id\tname\temployer\tdate\tamount\tcmte_id\n' + out_)
lk_ = rd(cache_); assert len(lk_) == 1 and lk_[0]['cmte_id'] == 'C00693234' and lk_[0]['employer'] == 'NVIDIA INC.' and lk_[0]['amount'] == '500'
assert sorted({r['cycle_table'] for r in NE}) == ['2020', '2022', '2024']
pre = [r for r in NE if r['date'] < '2020-01-01']; assert [(r['member'], r['date'], r['amount']) for r in pre] == [('khanna', '2019-12-03', '500')]
F['nv_early_cycles'] = '2020–2024'; F['nv_khanna_early_pre2020_usd'] = 500.0; F['nv_khanna_early_pre2020_date'] = '2019-12-03'
F['nv_early_first_date'] = min(r['date'] for r in NE); F['nv_early_last_date'] = max(r['date'] for r in NE)
# (c) the Banking transcript names Scott as the one who led with the Alibaba / distillation question (a witness, at 1:01:36); exact line on the saved page
tr = (PG / 'banking--ai_hearing_transcript.html').read_text(errors='replace')
ln = [l for l in tr.split('\n') if 'the question that Chairman Scott also led with' in l]
assert len(ln) == 1 and ln[0].startswith('[1:01:36] Alibaba, it speaks to the question that Chairman Scott also led with, with respect to Alibaba and the'), ln
nxt = tr.split('\n')[tr.split('\n').index(ln[0]) + 1]; assert nxt.startswith('[1:01:42] anthropic distillation,'), nxt
F['scott_led_ts'] = '1:01:36'
# (d) the FEC's own pages for the small-gift limit (fetched this round; read as data)
FECP = {}
for n_, url, must in (('fecgov--help-candidates-and-committees_filing-reports_individual-contributions.html', 'https://www.fec.gov/help-candidates-and-committees/filing-reports/individual-contributions/',
                       ['Aggregates over $200 when added to other contributions received from the same source during the election cycle', 'Employer (if from an individual)']),
                      ('fecgov--help-candidates-and-committees_filing-reports_contributions-received-through-conduits.html', 'https://www.fec.gov/help-candidates-and-committees/filing-reports/contributions-received-through-conduits/',
                       ['Committees report information about both the original contributor and the conduit that handled the contribution']),
                      ('fecgov--help-candidates-and-committees_filing-pac-reports_earmarked-contributions.html', 'https://www.fec.gov/help-candidates-and-committees/filing-pac-reports/earmarked-contributions/',
                       ['The name and mailing address of each person making an earmarked contribution, including earmarked contributions of $200 or less', 'The occupation and employer of each individual making an earmarked contribution exceeding $200']),
                      ('ecfr--title-11-section-104.3.xml', 'https://www.ecfr.gov/api/versioner/v1/full/2026-11-01/title-11.xml?part=104&section=104.3 (11 CFR 104.3, the FEC regulation)',
                       ['whose contribution or contributions aggregate in excess of $200 per calendar year (or per election cycle in the case of an authorized committee)'])):
    p_ = PG / 'fetch-v9' / n_; raw = p_.read_text(errors='replace'); raw = re.sub(r'(?s)<(script|style)[^>]*>.*?</\1>', ' ', raw); t_ = norm(re.sub(r'<[^>]+>', ' ', raw))
    for m_ in must: assert norm(m_) in t_, (n_, m_)
    (TX / ('fetch-v9--' + n_ + '.txt')).write_text(t_)
    SRC.append(('fetch-v9/' + n_, sha(p_), p_.stat().st_size, url + ' (fetched 2026-11-30T21:11-21:12Z by round v9)')); FECP[n_] = must
wr('small_gift_rule.tsv', ['page', 'passage', 'sha256'], [[n_, m_, sha(PG / 'fetch-v9' / n_)] for n_, ms in FECP.items() for m_ in ms])
F['small_gift_sentence'] = ('A committee must list a giver by name only once that person’s gifts to it pass $200; smaller givers that neither the committee nor an online giving platform '
                            '(ActBlue, WinRed) lists carry no employer in the record and are counted for neither company.')
# (e) both companies' lobbyists, one rule (L = ../lobbyists-both-20261130, read-only). v10: the corrected measurement (L round 2, "v2": tables/gifts.tsv
# counted yes/no with reason and pac_report_date; by_member.tsv with the lobbyists'-own-reports basis, the committees'-reports basis and from-2024 columns;
# coverage.tsv; its checks2.py 0 FAIL). Every figure below is summed from L's rows and asserted equal to its per-member cells; nothing is taken from prose.
LB = HH / 'lobbyists-both-20261130'
for rel in ('READ_SUMMARY.txt', 'CHANGES_v2.tsv', 'tables/by_member.tsv', 'tables/gifts.tsv', 'tables/coverage.tsv', 'tables/roster.tsv', 'tools/checks2.py', 'raw/MANIFEST.tsv', 'work/checks2_run3.out',
            # v12: L v3 (name-matching correction): CHANGES_v3, in_doubt.tsv, cards_affected.tsv, its controls (0 FAIL)
            'CHANGES_v3.tsv', 'tables/in_doubt.tsv', 'cards_affected.tsv', 'work/controls3_final.out'):
    page('lobbyists-both-20261130/' + rel)
assert (LB / 'work' / 'checks2_run3.out').read_text().strip().endswith('0 FAIL') and (LB / 'work' / 'controls3_final.out').read_text().strip().endswith('FAIL 0')
LBM = {r['member']: r for r in rd(LB / 'tables' / 'by_member.tsv')}; assert list(LBM) == KEYS
LGA = rd(LB / 'tables' / 'gifts.tsv'); LG = [r for r in LGA if r['counted'] == 'yes']
assert all(r['bucket'] in ('named', 'other', 'firmpac') and r['client_side'] in ('anthropic', 'nvidia') for r in LG)
# "firm PAC" only for a registered PAC's gift: every counted firm-PAC row is a PAC's contribution (no item reported by a firm itself is counted)
assert all(r['item_class'] == 'firm PAC contribution' for r in LG if r['bucket'] == 'firmpac'), [r['giver'] for r in LG if r['bucket'] == 'firmpac' and r['item_class'] != 'firm PAC contribution']
assert not any(r['item_class'].startswith("item on the firm's own") for r in LG)
def basis_own(r): return r['on_lobbyist_report'] == 'yes'
lobrows = []
for side in ('anthropic', 'nvidia'):
    for k in KEYS:
        rows = [r for r in LG if r['member'] == k and r['client_side'] == side]
        for part_ in ('named', 'other', 'firmpac'):
            v = round(sum(float(r['amount']) for r in rows if r['bucket'] == part_), 2); n = sum(1 for r in rows if r['bucket'] == part_)
            assert abs(v - float(LBM[k][f'{side}_{part_}_usd'])) < .01 and n == int(LBM[k][f'{side}_{part_}_gifts']), (side, k, part_, v, n)   # the gift rows re-sum to L's table
            F[f'lob_{side}_{k}_{part_}_usd'] = v
        tot = round(sum(float(r['amount']) for r in rows), 2); assert abs(tot - float(LBM[k][f'{side}_total_usd'])) < .01 and len(rows) == int(LBM[k][f'{side}_total_gifts'])
        own = round(sum(float(r['amount']) for r in rows if basis_own(r)), 2); assert abs(own - float(LBM[k][f'{side}_lobbyist_reports_basis_usd'])) < .01, (side, k, own)
        f24 = round(sum(float(r['amount']) for r in rows if r['from_2024'] == 'yes'), 2); assert abs(f24 - float(LBM[k][f'{side}_from2024_total_usd'])) < .01, (side, k, f24)
        f24o = round(sum(float(r['amount']) for r in rows if r['from_2024'] == 'yes' and basis_own(r)), 2); assert abs(f24o - float(LBM[k][f'{side}_from2024_lobbyist_reports_basis_usd'])) < .01
        assert abs(tot - float(LBM[k][f'{side}_with_committee_reports_usd'])) < .01 and abs(tot - own - float(LBM[k][f'{side}_committee_reports_only_usd'])) < .01
        F[f'lob_{side}_{k}_usd'] = tot; F[f'lob_{side}_{k}_gifts'] = len(rows); F[f'lob_{side}_{k}_own_usd'] = own; F[f'lob_{side}_{k}_cmte_only_usd'] = round(tot - own, 2)
        F[f'lob_{side}_{k}_from2024_usd'] = f24; F[f'lob_{side}_{k}_from2024_own_usd'] = f24o
        for r in rows:
            lobrows.append([k, side, r['bucket'], r['giver'], r['firm'], r['committee'], r['item_class'], r['gift_date'], r['gift_date_basis'], r['ld203_date'], r['committee_date'], r['pac_report_date'],
                            r['amount'], 'yes' if basis_own(r) else 'no', r['from_2024'], r['ld203_filing_uuid'], r['ld203_report'], r['fec_filing_and_line']])
    for suf in ('named_usd', 'other_usd', 'firmpac_usd', 'usd', 'gifts', 'own_usd', 'cmte_only_usd', 'from2024_usd', 'from2024_own_usd'):
        F[f'lob_{side}_all_{suf}'] = round(sum(F[f'lob_{side}_{k}_{suf}'] for k in KEYS), 2)
    F[f'lob_{side}_n'] = sum(1 for k in KEYS if F[f'lob_{side}_{k}_usd'] > 0)
    F[f'lob_{side}_own_n'] = sum(1 for k in KEYS if F[f'lob_{side}_{k}_own_usd'] > 0)
    F[f'lob_{side}_from2024_n'] = sum(1 for k in KEYS if F[f'lob_{side}_{k}_from2024_usd'] > 0)
    F[f'lob_{side}_notnamed_share'] = 1 - F[f'lob_{side}_all_named_usd'] / F[f'lob_{side}_all_usd']
F['lob_anthropic_all_gifts'] = int(F['lob_anthropic_all_gifts']); F['lob_nvidia_all_gifts'] = int(F['lob_nvidia_all_gifts'])
for k_, v_ in (('lob_anthropic_all_usd', 9500.0), ('lob_anthropic_all_named_usd', 3500.0), ('lob_anthropic_all_own_usd', 7000.0),
               ('lob_nvidia_all_usd', 63400.0), ('lob_nvidia_all_named_usd', 6625.0), ('lob_nvidia_all_other_usd', 47775.0), ('lob_nvidia_all_firmpac_usd', 9000.0), ('lob_nvidia_all_own_usd', 37150.0),
               ('lob_nvidia_all_from2024_usd', 61900.0), ('lob_nvidia_all_from2024_own_usd', 35650.0), ('lob_nvidia_all_gifts', 53)):   # v12: L v3 (one $250 Mast line added)
    assert abs(F[k_] - v_) < .005, (k_, F[k_], v_)   # the coordinator's v2 figures, re-derived here from the rows
assert (F['lob_anthropic_n'], F['lob_nvidia_n'], F['lob_anthropic_own_n'], F['lob_nvidia_own_n']) == (4, 6, 3, 6) and F['lob_anthropic_notnamed_share'] > .5 and F['lob_nvidia_notnamed_share'] > .5
assert F['lob_anthropic_khanna_usd'] == F['lob_nvidia_khanna_usd'] == F['lob_anthropic_warren_usd'] == F['lob_nvidia_warren_usd'] == 0
assert (F['lob_nvidia_mast_usd'], F['lob_nvidia_mast_own_usd'], F['lob_nvidia_meeks_usd'], F['lob_nvidia_meeks_own_usd'], F['lob_nvidia_meeks_firmpac_usd']) == (14375.0, 12625.0, 14650.0, 13150.0, 1000.0)
assert F['lob_nvidia_mast_gifts'] == 19
# v12 (L v3): the $250 line added (Mast for Congress, Sept. 29, 2025; the committee filed the double surname without its hyphen), read on the filing itself
name, _ = page('M:filings/C00632257/1920222.fec'); q = [x.strip().strip('"') for x in (PG / name).read_bytes().decode('latin-1').split('\n')[1376].split('\x1c')]
assert q[0] == 'SA11AI' and q[7] == 'CARLYODER' and q[19] == '20250929' and q[20] == '250.00', q[:25]
# lines in doubt inside a registration, not counted (in_doubt.tsv status 'in doubt'): stated on the sources card in one sentence, amounts only
IDT = [r for r in rd(LB / 'tables' / 'in_doubt.tsv') if r['decision'] == 'in doubt' and r['member'] in KEYS]
assert len(IDT) == 4 and abs(sum(float(r['amount']) for r in IDT) - 4255) < .01, [(r['member'], r['amount']) for r in IDT]
wr('lobbyists_in_doubt.tsv', ['member', 'side', 'date', 'usd', 'firm', 'employer_as_filed', 'fec'], [[r['member'], r['company'], r['date'], r['amount'], r['firm'], r['employer_as_filed'], r['fec']] for r in IDT])
F['lob_doubt_n'] = len(IDT); F['lob_doubt_usd'] = 4255.0
for i, (m_, s_, a_) in enumerate(sorted(((r['member'], r['company'], float(r['amount'])) for r in IDT), key=lambda x: (x[1] != 'nvidia', KEYS.index(x[0]), -x[2]))):
    F[f'lob_doubt_{i}_member'] = m_; F[f'lob_doubt_{i}_side'] = s_; F[f'lob_doubt_{i}_usd'] = a_
assert (F['lob_nvidia_scott_cmte_only_usd'], F['lob_nvidia_scott_own_usd'], F['lob_anthropic_meeks_cmte_only_usd']) == (23000.0, 5000.0, 1500.0)
lobrows.sort(key=lambda x: (x[1], KEYS.index(x[0]), -float(x[12]), x[3]))
wr('lobbyists.tsv', ['member', 'side', 'part', 'giver', 'firm', 'committee', 'item_class', 'gift_date', 'gift_date_basis', 'lobbyist_report_date', 'committee_date', 'pac_report_date', 'usd',
                     'on_lobbyists_own_reports', 'from_2024', 'lobbyist_report_uuid', 'lobbyist_report', 'fec_filing_and_line'], lobrows)
SUFS = ('named_usd', 'other_usd', 'firmpac_usd', 'usd', 'gifts', 'own_usd', 'cmte_only_usd', 'from2024_usd', 'from2024_own_usd')
wr('lobbyists_by_member.tsv', ['member'] + [f'{s}_{p}' for s in ('anthropic', 'nvidia') for p in SUFS], [[k] + [F[f'lob_{s}_{k}_{p}'] for s in ('anthropic', 'nvidia') for p in SUFS] for k in KEYS])
# not counted by the rule, stated in one plain line (no name): one $1,000 gift dated, by the receiving committee, before the firm's registration took effect
bef = [r for r in LGA if r['counted'] == 'no' and r['shown_apart_as'] == 'before registration (date by the committee)' and r['member'] in KEYS]
assert len(bef) == 1 and bef[0]['member'] == 'mast' and float(bef[0]['amount']) == 1000 and bef[0]['committee_date'] == '2025-08-04'
F['lob_before_reg_n'] = 1; F['lob_before_reg_usd'] = 1000.0
name, _ = page('M:filings/C00632257/1920222.fec'); q = [x.strip().strip('"') for x in (PG / name).read_bytes().decode('latin-1').split('\n')[1208].split('\x1c')]
assert q[0] == 'SA11AI' and q[7] == 'KEELEN' and q[19] == '20250804' and q[20] == '1000.00', q[:22]      # Mast's committee dates it Aug. 4, 2025
vg = [r for r in rd(LB / 'tables' / 'roster.tsv') if r['side'] == 'nvidia' and r['registrant'] == 'THE VOGEL GROUP']; assert {r['registered_from'] for r in vg} == {'2025-08-05'}
# Meeks's Anthropic side: two Thorn Run Partners lobbyists, Sept. 2026, on his committee's report only
mk = [r for r in LG if r['member'] == 'meeks' and r['client_side'] == 'anthropic']
assert len(mk) == 2 and {r['firm'] for r in mk} == {'THORN RUN PARTNERS'} and all(r['gift_date'][:7] == '2026-09' and r['on_lobbyist_report'] == 'no' for r in mk)
F['lob_meeks_anthropic_firm'] = 'Thorn Run Partners'
# Meeks's Nvidia side: the Brownstein firm's PAC, dated by the PAC's own report (Sept. 24, 2026); his 48-hour notice (Oct. 26)
mp = [r for r in LG if r['member'] == 'meeks' and r['client_side'] == 'nvidia' and r['bucket'] == 'firmpac']
assert len(mp) == 1 and mp[0]['pac_report_date'] == '2026-09-24' and mp[0]['gift_date'] == '2026-09-24' and float(mp[0]['amount']) == 1000
# Scott: the Nvidia side's gifts on his committees' reports only (not yet on the lobbyists' own reports), dated by the rule (a PAC's by its own report)
sc = [r for r in LG if r['member'] == 'scott' and r['client_side'] == 'nvidia' and not basis_own(r)]
assert abs(sum(float(r['amount']) for r in sc) - 23000) < .01 and all('2026-08' <= r['gift_date'][:7] <= '2026-09' for r in sc)
F['lob_scott_cmte_from'] = min(r['gift_date'] for r in sc); F['lob_scott_cmte_to'] = max(r['gift_date'] for r in sc)
# coverage, one rule for all: every report and 48-hour notice on file on Nov. 30, 2026, per committee (L/tables/coverage.tsv); both companies read on the same lines
CV = rd(LB / 'tables' / 'coverage.tsv'); assert len(CV) == 22 and {r['member'] for r in CV} == set(KEYS) and len({r['committee_id'] for r in CV}) == 22
F['lob_cov_min'] = min(r['coverage_end'] for r in CV); F['lob_cov_max'] = max(r['coverage_end'] for r in CV)
for k in KEYS:
    F[f'lob_cov_{k}_min'] = min(r['coverage_end'] for r in CV if r['member'] == k); F[f'lob_cov_{k}_max'] = max(r['coverage_end'] for r in CV if r['member'] == k)
F['lob_cov_banking_min'] = min(F['lob_cov_scott_min'], F['lob_cov_warren_min']); F['lob_cov_banking_max'] = max(F['lob_cov_scott_max'], F['lob_cov_warren_max'])
assert (F['lob_cov_min'], F['lob_cov_max'], F['lob_cov_warren_min'], F['lob_cov_warren_max'], F['lob_cov_khanna_max']) == ('2026-09-30', '2026-10-31', '2026-09-30', '2026-10-14', '2026-10-27')
F['lob_cov_asof'] = '2026-11-30'
# the largest lines read on the saved committee reports themselves (the project's filings on file)
lconf = []
big = sorted([r for r in LG if r['fec_filing_and_line'].startswith('file ')], key=lambda r: (-float(r['amount']), r['giver']))
pick = big[:4] + [r for r in big if r['client_side'] == 'anthropic'][:3]
seen_ = set()
for r in pick:
    if id(r) in seen_: continue
    seen_.add(id(r))
    cm = re.search(r'\b(C\d{8})\b', r['fec_filing_and_line']).group(1); tot = 0.0
    words = {w for w in re.findall(r'[A-Z]{4,}', (r['giver'] + ' ' + r['contributor_as_filed']).upper()) if w not in ('REPORT', 'ORGANIZATION', 'POLITICAL', 'ACTION', 'COMMITTEE')}
    for fn, lno in re.findall(r'file (\d+) line (\d+)', r['fec_filing_and_line']):
        name, _ = page(f'M:filings/{cm}/{fn}.fec'); raw = (PG / name).read_bytes().decode('latin-1').split('\n')
        q = [x.strip().strip('"') for x in raw[int(lno) - 1].split('\x1c')]
        assert q[0].upper().startswith('SA11') and any(w in ' '.join(q[5:9]).upper() for w in words) and r['committee_date'].replace('-', '') in q, (fn, lno, q[:12], words)
        amt = [x for x in q if re.fullmatch(r'\d+\.\d\d', x)][0]; tot += float(amt)
        lconf.append([r['member'], r['client_side'], r['giver'], r['committee_date'], amt, fn, lno, q[0], name, sha(PG / name)])
    assert abs(tot - float(r['amount'])) < .01, (r['giver'], tot, r['amount'])
wr('lobbyists_confirmed.tsv', ['member', 'side', 'giver', 'committee_date', 'usd_on_line', 'filing', 'line', 'line_type', 'page', 'sha256'], lconf)
F['lob_confirmed_n'] = len({(x[2], x[3]) for x in lconf})
assert min(r['gift_date'] for r in LG) >= '2023-01-01'
F['lob_reports_from'] = '2023-01'; F['lob_from_year'] = 2023; F['lob_ld203_to'] = '2026-06-30'; F['lob_ld203_next_due'] = '2027-01-30'
# v10 (brief r5 part C): the employer each source files for the same gift, both companies (tools/employer_sources.py -> tables/employer_sources.tsv)
ES = rd(T / 'employer_sources.tsv'); assert ES and not any('CHECK' in r['result'] for r in ES)
assert (T / 'employer_sources.tsv').stat().st_mtime >= (HERE / 'tools' / 'employer_sources.py').stat().st_mtime, 'run tools/employer_sources.py first'
DF = [r for r in ES if r['result'].startswith('differ')]
for side_ in ('anthropic', 'nvidia', 'nvidia (2020-2024)'):
    rows_ = [r for r in DF if r['side'] == side_]
    key = {'anthropic': 'es_anthropic', 'nvidia': 'es_nvidia', 'nvidia (2020-2024)': 'es_nvidia_early'}[side_]
    gifts_ = {(r['member'], r['giver_as_filed'], r['date']) for r in rows_}
    F[key + '_gifts'] = len(gifts_); F[key + '_usd'] = round(sum(float(r['usd']) for r in rows_), 2)
    F[key + '_checked'] = sum(1 for r in ES if r['side'] == side_ and not r['counted_from'].startswith('platform, not'))
assert (F['es_anthropic_gifts'], F['es_anthropic_usd'], F['es_nvidia_gifts'], F['es_nvidia_usd'], F['es_nvidia_early_gifts'], F['es_nvidia_early_usd']) == (1, 7000.0, 2, 270.0, 1, 500.0), {k: v for k, v in F.items() if k.startswith('es_')}
mk_ = [r for r in DF if r['side'] == 'anthropic']; assert {r['giver_as_filed'] for r in mk_} == {'MARKOV,TODOR'} and all(r['member'] == 'meeks' and 'OPENAI' in r['employer_on_other_source'] for r in mk_)
F['es_anthropic_giver'] = 'Todor Markov'; F['es_anthropic_member'] = 'meeks'; F['es_anthropic_other'] = 'OpenAI'; F['es_anthropic_date'] = mk_[0]['date']
assert all(r['member'] == 'khanna' for r in DF if r['side'].startswith('nvidia'))
SRC.append(('fetch-v10/platform_lines_targeted.tsv', sha(PG / 'fetch-v10' / 'platform_lines_targeted.tsv'), (PG / 'fetch-v10' / 'platform_lines_targeted.tsv').stat().st_size,
    'three platform earmark lines extracted byte for byte from M/fec-efile-bulk (20250731.zip::1909062.fec, 20261021.zip::2034267.fec, 20260315.zip::1953256.fec) by round v10'))
# v10 (r5 n6): the 48-hour notice behind Khanna's Oct. 19 gift was filed Oct. 21 (the FEC's e-filing index and the notice's own header)
ix_ = [r for r in rd(M / 'fec-efile-bulk' / 'index.tsv') if r['file_number'] == '2034953']; assert len(ix_) == 1 and ix_[0]['day'] == '20261021' and ix_[0]['date_signed'] == '20261021', ix_
F['nv_notice_filed'] = '2026-10-21'

# v9 (launch point 3): the pair sets' lobbyist and Nvidia-employer columns beside this set's (read only; a field the pair table does not carry yet is listed, not failed)
PCL = []
ALIAS = {}   # v10: the v2 fields, under every column name the pair sets use (read only; a field a pair table lacks is listed, not failed)
for side in ('anthropic', 'nvidia'):
    ALIAS[(side, 'usd')] = (f'{side}_lobbyists_usd', f'lobbyists_{side}_firms_usd', f'lobbyists_{side}_usd')
    ALIAS[(side, 'named_usd')] = (f'{side}_lobbyists_named_usd', f'lobbyists_{side}_firms_named_usd', f'lobbyists_{side}_named_usd')
    ALIAS[(side, 'firmpac_usd')] = (f'{side}_lobbyists_firmpac_usd', f'lobbyists_{side}_firms_firmpac_usd', f'lobbyists_{side}_firm_pac_usd')
    ALIAS[(side, 'own_usd')] = (f'{side}_lobbyists_lobbyist_reports_basis_usd', f'{side}_lobbyists_ld203_usd', f'lobbyists_{side}_firms_ld203_usd', f'lobbyists_{side}_firms_usd_lobbyist_reports_only')
    ALIAS[(side, 'from2024_usd')] = (f'{side}_lobbyists_from2024_total_usd', f'{side}_lobbyists_from2024_usd', f'lobbyists_{side}_firms_usd_from_2024')
    ALIAS[(side, 'from2024_own_usd')] = (f'{side}_lobbyists_from2024_lobbyist_reports_basis_usd', f'{side}_lobbyists_from2024_ld203_usd', f'lobbyists_{side}_firms_usd_from_2024_lobbyist_reports_only')
for k in KEYS:
    p = CMTE[k][2]; row = {r['key']: r for r in rd(HH / p / 'tables' / 'pair_summary.tsv')}.get(k, {})
    for (side, fld), names in ALIAS.items():
        mine = F[f'lob_{side}_{k}_{fld}']; col = next((c for c in names if c in row), None)
        if col is None:
            res = 'not in the pair table yet' + (f" (it carries lobbyist_usd = {row['lobbyist_usd']})" if 'lobbyist_usd' in row else '')
            PCL.append([k, p, f'lobbyists {side} {fld}', f'{mine:.2f}', '', res]); continue
        v = row[col]; PCL.append([k, p, f'lobbyists {side} {fld} ({col})', f'{mine:.2f}', v, 'same' if v and abs(float(v) - mine) < .01 else 'DIFFERENT'])
    col = next((c for c in ('nvidia_employer_usd', 'nvidia_employees_usd') if c in row), None)
    PCL.append([k, p, f'nvidia employer usd ({col or "-"})', f"{F['nv_' + k + '_usd']:.2f}", row.get(col, '') if col else '',
                ('same' if abs(float(row[col]) - F['nv_' + k + '_usd']) < .01 else 'DIFFERENT') if col and row.get(col) else 'not in the pair table yet'])
wr('pair_compare_v10.tsv', ['member', 'pair', 'field', 'this_set', 'pair_set', 'result'], PCL)
F['pcl_same'] = sum(1 for r in PCL if r[5] == 'same'); F['pcl_missing'] = sum(1 for r in PCL if r[5].startswith('not in')); F['pcl_diff'] = sum(1 for r in PCL if r[5] == 'DIFFERENT')

# ---------------------------------------------------------------- v12 (section C): a joint committee Scott shares with other senators, context only, with its rule
# One Team Senate Majority (C00897918): its statement of organization (latest amendment, Sept. 4, 2026) lists the participants; its Q3 2026 report lists the gifts;
# Scott's campaign and leadership PAC reports (every version on file, through Sept. 30, 2026) list the shares they received from it, by giver.
OT = 'C00897918'; name_, _ = page(f'M:filings/{OT}/2024256.fec'); raw_ = (PG / name_).read_bytes().decode('latin-1').split('\n')
hd_ = [x.strip() for x in raw_[1].split('\x1c')]; assert hd_[0] == 'F3XN' and hd_[1] == OT and hd_[13:15] == ['20260701', '20260930']
otl = []
for i, l in enumerate(raw_, 1):
    q = [x.strip().strip('"') for x in l.split('\x1c')]
    if q[0].startswith('SA11') and len(q) > 24 and q[5] == 'IND' and re.search(r'\b(ANTHROPIC|ANTRHOPIC)', (q[23] + ' ' + q[24]).upper()):
        otl.append([q[7] + ', ' + q[8], q[19][:4] + '-' + q[19][4:6] + '-' + q[19][6:], q[20], q[23], i])
F['ot_lines'] = len(otl); F['ot_usd'] = round(sum(float(r[2]) for r in otl), 2); F['ot_people'] = len({r[0].upper() for r in otl})
F['ot_first'] = min(r[1] for r in otl); F['ot_last'] = max(r[1] for r in otl)
assert (F['ot_lines'], F['ot_usd'], F['ot_people'], F['ot_first'], F['ot_last']) == (26, 487392.55, 18, '2026-07-13', '2026-08-06')
name_, _ = page('E:2010870'); f1 = [[x.strip() for x in l.split('\x1c')] for l in (PG / name_).read_bytes().decode('latin-1').split('\n')]
assert f1[1][0] == 'F1A' and f1[1][1] == OT
parts = [q for q in f1 if q[0] == 'F1S']; F['ot_participants'] = len(parts)
sc_ = [q[2] for q in parts if q[3] in ('C00540302', 'C00495887')]; assert sorted(sc_) == ['TIM SCOTT FOR AMERICA', 'TOMORROW IS MEANINGFUL PAC'] and F['ot_participants'] == 64
# Scott's committees: every share line from One Team on every report version on file (memo lines itemise the givers behind each share)
shr, seen18 = 0, []
g18 = {r[0].split(',')[0].upper() for r in otl}
for cid in ('C00540302', 'C00495887'):
    for f_ in sorted((M / 'filings' / cid).glob('*.fec')):
        for l in f_.read_bytes().decode('latin-1').split('\n'):
            if OT in l or 'ONE TEAM' in l.upper():
                q = [x.strip().strip('"') for x in l.split('\x1c')]; shr += 1
                if q[5] == 'IND' and q[7].upper() in g18: seen18.append((cid, f_.stem, q[7], q[19], q[20]))
F['ot_scott_share_lines'] = shr; F['ot_scott_share_18'] = len(seen18)
assert shr == 56 and not seen18      # control: the share lines itemise individuals (IND rows present), so a share from one of the 18 would be seen
scott9 = [re.sub(r'[^A-Z ]', '', r['name'].upper()).split() for r in rd(T / 'givers.tsv') if float(r['to_scott']) > 0]; assert len(scott9) == 9
F['ot_among_scott9'] = sum(1 for sn in {re.sub(r'[^A-Z ]', '', r[0].split(',')[0].upper()).strip() for r in otl} if any(sn in nm for nm in scott9))
if SJ_EXISTS := (HH / 'banking' / 'tables' / 'shared_jfc_context.tsv').exists():   # the Banking set's table, read only: same lines, same overlap
    bj = rd(HH / 'banking' / 'tables' / 'shared_jfc_context.tsv'); assert len(bj) == F['ot_lines'] and abs(sum(float(r['usd']) for r in bj) - F['ot_usd']) < .01
    assert len({r['name_as_filed'] for r in bj if r['among_the_nine'] == 'yes'}) == F['ot_among_scott9'] == 7, F['ot_among_scott9']
    page_as(HH / 'banking' / 'tables' / 'shared_jfc_context.tsv', 'banking--shared_jfc_context.tsv', 'Banking set table, read only')
F['ot_scott_reports_to'] = '2026-09-30'
SJ = HH / 'banking' / 'tables' / 'shared_jfc_context.tsv'
F['ot_banking_table'] = 'yes' if SJ.exists() else 'no'
wr('shared_jfc_context.tsv', ['committee_id', 'committee', 'giver', 'date', 'usd', 'employer_as_filed', 'report', 'line', 'counted', 'rule'],
   [[OT, 'ONE TEAM SENATE MAJORITY', r[0], r[1], r[2], r[3], '2024256', r[4], 'no',
     'a joint committee shared with other candidates counts for a member only by the share the member’s own committees report; Scott’s reports through Sept. 30, 2026 show no share from these givers'] for r in otl])
# ---------------------------------------------------------------- v11 (reader round 6; B1): chip-export bills the eight back (chip-bills-gap-20261130, read-only)
CB = M / 'special' / 'chip-bills-gap-20261130'
for rel in ('READ_SUMMARY.txt', 'leaders.tsv', 'bills.tsv', 'contradictions.tsv', 'report_hits.tsv'):
    page_as(CB / rel, 'chip-bills-gap--' + rel, 'chip-export bill measurement, read-only')
LD = rd(CB / 'leaders.tsv'); assert {r['leader'] for r in LD} <= set(KEYS)
BIO_BY_KEY = BIO
# every leader-bill row confirmed on the govinfo record the measurement fetched again on Nov. 30 (sponsor or cosponsor, by bioguide id)
for r in LD:
    code = r['bill'].lower().replace('.', '').replace(' ', '')
    src = CB / 'pages' / f'BILLSTATUS-119{code}.xml'; dst = page_as(src, 'chip-bills-gap--' + src.name, 'govinfo BILLSTATUS, fetched by the chip-bill measurement Nov. 30, 2026')
    root = ET.parse(dst).getroot(); bill = root.find('bill')
    sp = {x.findtext('bioguideId') for x in bill.findall('./sponsors/item')}; co = {x.findtext('bioguideId') for x in bill.findall('./cosponsors/item') if not x.findtext('sponsorshipWithdrawnDate')}
    who_ = BIO_BY_KEY[r['leader']]
    assert (who_ in sp) if r['role'].startswith('sponsor') else (who_ in co), (r['leader'], r['bill'], r['role'])
BF2 = {b['family']: b for b in rd(T / 'bills.tsv')}
# card 3: the four the chairs named; six of the eight back at least one (also over every chip-export bill)
nov12_f = {b['family'] for b in BF2.values() if b['in_nov12_list'] == 'yes'}
F['chip_backers_nov12_n'] = len({r['leader'] for r in LD if r['family'] in nov12_f}); F['chip_backers_any_n'] = len({r['leader'] for r in LD})
assert F['chip_backers_nov12_n'] == F['chip_backers_any_n'] == F['nov12_backers_any_n'] == 6
# card 4: every chip-export bill a report names is in the table with the same backers and roles; added bills are named in no Anthropic or Nvidia report except as stated
for r in LD:
    if int(r['anthropic_reports_naming_family']) > 0:
        b = BF2[r['family']]; assert b['role_' + r['leader']].startswith(r['role'].split(' ')[0]), (r['family'], r['leader'], b['role_' + r['leader']], r['role'])
        # this set counts by number and lists apart the reports naming a bill by name only (GAIN AI Act: 2 by number + 2 by name = the measurement's 4)
        assert int(b['anthropic_reports']) + int(b['reports_without_number']) == int(r['anthropic_reports_naming_family']), (r['family'], b['anthropic_reports'], r['anthropic_reports_naming_family'])
for fam, b in BF2.items():
    for k in KEYS:
        if b['role_' + k] and fam in {r['family'] for r in LD}: assert any(r['leader'] == k and r['family'] == fam for r in LD), (fam, k)
UN_ORDER = ['Remote Access Security Act', 'SAFE Chips Act', 'Stop Stealing our Chips Act', 'RESTRICT Act', 'Semiconductor Controls Effectiveness Act', 'SCALE Act', 'Cloud Security Act', 'S.Res. 598 (UAE chip exports)']
un = [r for r in LD if int(r['anthropic_reports_naming_family']) == 0]
assert sorted({r['family'] for r in un}) == sorted(UN_ORDER), sorted({r['family'] for r in un})
NVREP = {r['family']: int(r['nvidia_reports_naming_family']) for r in LD}
assert [f for f in UN_ORDER if NVREP[f]] == ['Remote Access Security Act'] and NVREP['Remote Access Security Act'] == F['nvrep_remoteaccesssecurityact']
crows = []
for fam in UN_ORDER:
    rs = sorted([r for r in un if r['family'] == fam], key=lambda r: KEYS.index(r['leader']))
    sp_ = [r['leader'] for r in rs if r['role'].startswith('sponsor')]; co_ = [r['leader'] for r in rs if r['role'].startswith('cosponsor')]
    crows.append([fam, ' / '.join(sorted({r['bill'] for r in rs})), ','.join(sp_), ','.join(co_), NVREP[fam], 0, ' '.join(sorted({r['date'] for r in rs}))])
wr('chip_bills_unnamed.tsv', ['family', 'bills', 'sponsors', 'cosponsors', 'nvidia_reports', 'anthropic_reports', 'dates'], crows)
F['chip_unnamed_n'] = len(crows)
# the measurement's corrected wording for this set's card 4 note (contradictions.tsv), kept as the reference the check compares with
CX = [r for r in rd(CB / 'contradictions.tsv') if r['set'] == 'all' and r['card'] == '4 (note)']; assert len(CX) == 1
F['chip_note_reference'] = CX[0]['corrected']
# ---------------------------------------------------------------- v11 (reader round 6): the records behind two readers' questions
# n8: Sarah Heck's title (Anthropic's head of public policy): the Aspen Institute trip disclosure filed with the House (Intelligence set's saved page)
name, t_ = page('hpsci/pages/aspen-agenda-heck-title.txt'); assert 'Sarah Heck, Head of Public Policy, Anthropic' in t_
F['heck_title_record'] = name
# n5: the Stanford event of April 9, 2026 took place: the Stanford Daily's report of April 10 (China set's saved page); the event page gives the date
name, t_ = page('china/pages/stanforddaily-20260410.txt')
assert 'NVIDIA Founder Jensen Huang and Congressman Ro Khanna examine role of AI in the U.S.' in t_ and 'The event brought together key voices in technology and national policy, including NVIDIA founder and CEO Jensen Huang' in t_
assert 'Congressman Ro Khanna (D-Calif.)' in t_
F['stanford_event_date'] = '2026-04-09'; F['stanford_report_date'] = '2026-04-10'; F['stanford_report_page'] = name
# B3: ruling R201 (both directions, both companies; the card says what each filing shows)
r201 = [r for r in rd(M / 'rulings.tsv') if r['id'] == 'R201']; assert len(r201) == 1 and 'BOTH directions' in r201[0]['rule']
cs_ = [r for r in rd(M / 'special' / 'employer-conflicts-reverse-20261130' / 'card_sentences.tsv') if r['member_key'] in KEYS]
assert [(r['member_key'], r['person_key'], r['date'], r['usd']) for r in cs_] == [('meeks', 'MARKOV,TODOR', '2025-10-25', '3500.00')] * 2, cs_
page_as(M / 'special' / 'employer-conflicts-reverse-20261130' / 'card_sentences.tsv', 'employer-conflicts-reverse--card_sentences.tsv', 'reverse employer-conflict scan, read-only')
F['es_anthropic_lines'] = 2; F['es_anthropic_line_usd'] = 3500.0
EN = [r for r in ES if r['side'] == 'nvidia' and r['result'].startswith('differ')]
assert sorted((r['date'], r['usd'], r['employer_on_counted_source'].split(' /')[0], r['employer_on_other_source'].split(' (')[0]) for r in EN) == [
    ('2025-04-22', '20.00', 'Nvidia', 'NOT EMPLOYED'), ('2026-07-16', '250.00', 'Nvidia', 'SEELOZ')]
F['es_nv_a_date'] = '2025-04-22'; F['es_nv_a_usd'] = 20.0; F['es_nv_b_date'] = '2026-07-16'; F['es_nv_b_usd'] = 250.0; F['es_nv_b_other'] = 'Seeloz'
EE = [r for r in ES if r['side'] == 'nvidia (2020-2024)' and r['result'].startswith('differ')]
assert [(r['date'], r['usd'], r['employer_on_counted_source'].split(' /')[0], r['employer_on_other_source'].split(' (')[0]) for r in EE] == [('2024-09-11', '500.00', 'UCI & NVIDIA', 'UC IRVINE')]
F['es_nv_early_date'] = '2024-09-11'

with open(T / 'facts.tsv', 'w', newline='') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(['key', 'value'])
    for k, v in F.items(): w.writerow([k, v])
with open(PG / 'SOURCES.tsv', 'w', newline='') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(['file', 'sha256', 'bytes', 'copied_from'])
    w.writerows(sorted(SRC))
# the pair summary for this set
wr('all_summary.tsv', ['key', 'name', 'party', 'state', 'committee', 'post', 'hearing_date', 'counted_usd', 'rank', 'rank_of', 'people', 'gifts', 'first_date', 'last_date',
                       'posts_huang_nvidia', 'posts_huang_nvidia_own', 'bills_named_by_anthropic_reports',
                       # v9 (launch point D): the like-for-like Nvidia figures and both companies' lobbyists, so a set reading this table sees no false difference
                       'nvidia_employer_usd', 'nvidia_employer_people', 'nvidia_employer_gifts', 'nvidia_employer_basis',
                       # v10: L's corrected measurement (v2): with the committees' reports (the card's figures), by the lobbyists' own reports alone, and from 2024
                       ] + [f'lobbyists_{s_}_{p_}' for s_ in ('anthropic', 'nvidia') for p_ in ('usd', 'named_usd', 'other_usd', 'firmpac_usd', 'gifts', 'lobbyist_reports_basis_usd', 'committee_reports_only_usd', 'from2024_usd', 'from2024_lobbyist_reports_basis_usd')]
                       + ['lobbyists_outside_registration_dates_not_counted_usd', 'lobbyists_coverage_end_by_committee', 'lobbyists_basis', 'lobbyists_measurement_version',
                          # v11: N's spelling-and-refund measurement v2 (first-filed rule; misspelt employers; refunds netted), the earlier years apart
                          'nvidia_employer_measurement_version', 'nvidia_employer_2020_2024_usd_net', 'nvidia_employer_2020_2024_refunds_usd', 'nvidia_employer_first_filed_rule_lines'],
   [[k, MEM[k]['name'], MEM[k]['party'], MEM[k]['state'], MEM[k]['committee'], MEM[k]['post'], MEM[k]['hearing_date'], MEM[k]['counted_usd'], MEM[k]['rank'],
     MEM[k]['rank_of'], MEM[k]['people'], MEM[k]['gifts'], MEM[k]['first_date'], MEM[k]['last_date'], F[f'posts_{k}'], F[f'posts_own_{k}'],
     '; '.join(b[0] for b in brows if int(b[5]) > 0 and b[12 + KEYS.index(k)]),
     f"{F['nv_' + k + '_usd']:.2f}", F['nv_' + k + '_people'], F['nv_' + k + '_gifts'], 'same rule as counted_usd: campaign, leadership PAC, joint fundraising committee; committee reports, ActBlue/WinRed earmarks, 48-hour notices; first-filed employer (R11); either filing (R201); Jan. 2025 on (nvidia-side-20261130 spelling-v2)',
     ] + [(f"{F[f'lob_{s_}_{k}_{p_}']:.2f}" if p_ != 'gifts' else str(int(F[f'lob_{s_}_{k}_{p_}']))) for s_ in ('anthropic', 'nvidia') for p_ in ('usd', 'named_usd', 'other_usd', 'firmpac_usd', 'gifts', 'own_usd', 'cmte_only_usd', 'from2024_usd', 'from2024_own_usd')]
    + [f"{float(LBM[k]['before_registration_by_rule_usd']):.2f}", LBM[k]['coverage_end_by_committee'],
       'lobbyists at, or PACs of, firms registered for the company on the gift date, to the member own committees; every report and 48-hour notice on file Nov. 30, 2026 (per committee), lobbyists own reports Jan. 2023 to June 2026; a PAC gift dated by the PAC own report; never added to counted_usd',
       'lobbyists-both-20261130 v2 (round 2)',
       'nvidia-side-20261130 spelling-v2 + committees-v3 (2020-2024: every committee of the member)', f"{float(V3[('nvidia', k)]['p2020_24_with_added']):.2f}", f"{float(V2[k]['p2020_24_refunds_netted']):.2f}", str(sum(1 for r in NL if r['member'] == k and r['period'] == '2025-26'))]
    for k in KEYS])
print(json.dumps({k: F[k] for k in ('all_usd', 'with_money_n', 'gifts_n', 'people_n', 'bills_n', 'reports_n', 'multi_givers_n', 'top3_usd', 'contacts_members_n', 'posts_n')}))
print('pair_compare DIFFERENT:', sum(1 for r in cmp_rows if r[5] != 'same'))
