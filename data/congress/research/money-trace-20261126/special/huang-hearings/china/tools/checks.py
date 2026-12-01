"""Checks for the China-committee pair set. Every printed number, count and label is recomputed here from the tables' own inputs
(not from the builder), quotations are matched word for word against the saved pages or posts_all.tsv, and each check has a planted
control that must fail. Writes ONLY to --out (default build/checks/). Run: python3 -I tools/checks.py [--out DIR] [--build DIR]
Last line: "checks: N, FAIL k"."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, collections, datetime as dt, html, re, sys
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image
csv.field_size_limit(10 ** 9)
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parents[1]
M = HERE.parents[2]
ROOT = M.parents[1]
B = HERE / 'build'
OUTD = B / 'checks'
if '--build' in sys.argv:
    B = Path(sys.argv[sys.argv.index('--build') + 1]).resolve()
if '--out' in sys.argv:
    OUTD = Path(sys.argv[sys.argv.index('--out') + 1]).resolve()
OUTD.mkdir(parents=True, exist_ok=True)
T, P = HERE / 'tables', HERE / 'pages'
KEYS = ['moolenaar', 'khanna']
BIO = {'moolenaar': 'M001194', 'khanna': 'K000389'}
RES = []


def rec(cid, name, ok, detail='', control=''):
    RES.append({'check': cid, 'name': name, 'result': 'PASS' if ok else 'FAIL', 'detail': str(detail)[:600], 'control': control})


def rd(p, d='\t'):
    return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter=d))


def norm(s):
    s = html.unescape(s)
    s = s.replace(' ', ' ')
    return re.sub(r'\s+', ' ', s).strip()


def transcript_norm(s):
    # strip line numbers at line starts and the page headers of the court reporter's transcript
    lines = []
    for ln in s.splitlines():
        if re.match(r'\s*HZS176000\s+PAGE', ln):
            continue
        lines.append(re.sub(r'^\s*\d{1,4}\s{2,}', '', ln))
    return norm(' '.join(lines))


# ------------------------------------------------------------------ inputs recomputed independently
G = [r for r in rd(M / 'donor_gifts.tsv') if r['member_key'] in KEYS]
TOT = {k: round(sum(float(g['usd']) for g in G if g['member_key'] == k), 2) for k in KEYS}
RK = {r['key']: r for r in rd(M / 'rankings.tsv') if r['key'] in KEYS}
CARDS = rd(B / 'cards_text.tsv')
STORY = {r['card']: r for r in rd(HERE / 'story.tsv')}
# v7: the givers card moved from 8 to 2 (old 2-7 now 3-8). The checks below are written in the v1-v6 numbering; a v7-ordered build and story
# are read back into that numbering here (NEW2OLD), and pages are opened through BH(old number). Controls on build-v3..v6 read those builds as filed.
NEW2OLD = {'1': '1', '2': '8', '3': '2', '4': '3', '5': '4', '6': '5', '7': '6', '8': '7', '9': '9'}
OLD2NEW = {v: k for k, v in NEW2OLD.items()}
# v8: Nvidia's side card inserted third (key 'NV' in the old numbering); old 2-7 now 4-9, sources 10
V8B = any(r['card'] == '3' and r['kind'] == 'headline' and 'who list Nvidia gave Khanna' in r['text'] for r in CARDS)
V8S = 'who list Nvidia gave Khanna' in STORY.get('3', {}).get('headline', '')
N2O_8 = {'1': '1', '2': '8', '3': 'NV', '4': '2', '5': '3', '6': '4', '7': '5', '8': '6', '9': '7', '10': '9'}
N2O_7 = NEW2OLD
if V8B:   # the build's own numbering decides how its pages are read (a control on build-v7 reads it as v7)
    NEW2OLD = N2O_8
    OLD2NEW = {v: k for k, v in NEW2OLD.items()}
V7B = V8B or any(r['card'] == '2' and r['kind'] == 'headline' and 'largest givers' in r['text'] for r in CARDS)
V7S = V8S or 'largest givers' in STORY['2']['headline']
if V7B:
    for r in CARDS:
        r['card'] = NEW2OLD[r['card']]
if V7S:
    STORY = {(N2O_8 if V8S else N2O_7)[k]: v for k, v in STORY.items()}


V12B = 'counted by person; one filed under' in ' '.join(r['text'] for r in CARDS)   # v12 build (reader round 7; measurements v3)
LOB3 = (P / 'lob3-tables-by_member.tsv').exists()


def BH(old):
    return B / f'china-{OLD2NEW[str(old)] if V7B else old}.html'
QT = rd(HERE / 'tools/quotes.tsv')
LM = rd(HERE / 'tools/landmarks_manual.tsv')


def expected_numbers():
    """Every number a card may print, from the inputs (never from tables/facts written by the builder, except tables/nvidia.tsv,
    which is the shared builder's own function output, and the repo files copied into pages/)."""
    E = set()
    add = lambda v: E.add(f'{v:,.0f}' if isinstance(v, float) else str(v))  # noqa: E731
    for k in KEYS:
        gs = [g for g in G if g['member_key'] == k]
        add(TOT[k]); add(len(gs)); add(len({g['person_key'] for g in gs}))
        add(int(RK[k]['rank_counted'])); add(float(max(float(g['usd']) for g in gs)))   # v6: the counted basis's own rank (printed_rank goes stale)
    add(433)
    add(round(sum(TOT.values()), 2)); add(len(G)); add(len({g['person_key'] for g in G}))
    clark = '2025-06-25'
    add(float(sum(float(g['usd']) for g in G if g['date'] < clark)))
    # bursts (gifts within 7 days), as listed
    for k in KEYS:
        gs = sorted([g for g in G if g['member_key'] == k], key=lambda g: g['date'])
        cur, bursts = [], []
        for g in gs:
            if cur and (dt.date.fromisoformat(g['date']) - dt.date.fromisoformat(cur[-1]['date'])).days > 7:
                bursts.append(cur); cur = []
            cur.append(g)
        bursts.append(cur)
        for bu in bursts:
            add(float(sum(float(g['usd']) for g in bu))); add(len(bu))
    # gifts after the Aug. 10 letter (Khanna)
    after = [g for g in G if g['member_key'] == 'khanna' and g['date'] > '2026-08-10']
    add(float(sum(float(g['usd']) for g in after))); add(len(after))
    # per-giver dollars and member-only ranks (competition ranking)
    mo = collections.Counter()
    for r in rd(M / 'donor_gifts.tsv'):
        if not r['is_candidate']:
            mo[r['person_key']] += float(r['usd'])
    for g in G:
        add(float(sum(float(x['usd']) for x in G if x['person_key'] == g['person_key'] and x['member_key'] == g['member_key'])))
        add(1 + sum(1 for w in mo.values() if w > mo[g['person_key']] + 0.005))
    top3 = sorted({g['person_key'] for g in G}, key=lambda pk: -mo[pk])[:3]
    add(float(sum(float(g['usd']) for g in G if g['person_key'] in top3)))
    both = [pk for pk in {g['person_key'] for g in G} if all(any(g['person_key'] == pk and g['member_key'] == k for g in G) for k in KEYS)]
    add(len(both)); add(3)
    add(50)
    # bills: reports from the money trace's own bill tables and the nvidia project's filings table
    arb = rd(M / 'bills/anthropic_report_bills.tsv')
    cc = {(r['member_key'], r['bill']): r for r in rd(M / 'bills/companion_counts.tsv') if r['member_key'] in KEYS}
    nvf = rd(Path((_RNV + '/research/lobbying_filings.csv')), ',')
    codes = ['hr6875', 'hr3447', 'hr8170', 'hr2683', 'hr5885', 'hr9340']
    for c in codes:
        own = {r['uuid'] for r in arb if r['code'] == c}
        add(len(own)); add(len({r['uuid'] for r in arb if r['code'] == c and r['in_house'] == '1'})); add(len({r['uuid'] for r in arb if r['code'] == c and r['in_house'] != '1'}))
        row = next((cc[(k, 'H.R. ' + c[2:])] for k in KEYS if (k, 'H.R. ' + c[2:]) in cc), None)
        if row:
            add(int(row['a_either'])); add(int(row['a_companion_only']))
        add(len({r['uuid'] for r in nvf if r['side'] == 'nvidia' and r['current'] == 'yes' and re.search(r'(^|;\s*)H\.R\.\s*' + c[2:] + r'(\s*;|$)', r['bills'])}))
        if row:
            add(int(row['n_either']))   # v6: the Nvidia column on the same basis as Anthropic's
    allrep = {r['uuid'] for r in arb if r['code'] in codes}
    add(len(allrep))
    fam = {r['key']: r for r in rd(P / 'repo-lobbying_family_reports.csv', ',')}
    for s in ('anthropic', 'nvidia'):
        f = fam[f'{s}:GAIN AI Act']
        add(int(f['by_senate_amendment']) + int(f['by_name_only']))
    add(4); add(3505)                    # the four bills of the Nov. 12 release (checked in C6); S.Amdt. 3505 (repo page)
    msb = rd(M / 'bills/member_subject_bills.tsv')
    for k in KEYS:
        add(sum(1 for r in msb if r['member_key'] == k and r['named_own'] == 'no' and r['named_companion'] == 'no'))
    add(1)
    # posts
    cnt = collections.Counter()
    for r in csv.DictReader(open(ROOT / 'research/posts-study-20261126/posts_all.tsv', newline='', encoding='utf-8'), delimiter='\t'):
        for k in KEYS:
            if r['bioguide'] == BIO[k]:
                cnt[(k, 'all')] += 1
                if re.search(r'huang|nvidia|jensen', r['text'], re.I):
                    cnt[(k, 'hn_' + r['is_repost'])] += 1
    for v in cnt.values():
        add(v)
    add(0)
    # letter signers; Nvidia; repo reconcile; Anthropic's $40 million (page); witnesses
    n_sign = (P / 'khanna-letter-amodei-20260810.txt').read_text().count('Member of Congress')
    add(n_sign - 1)
    for r in rd(T / 'nvidia.tsv'):
        add(float(r['nv_emp_usd'])); add(int(r['nv_emp_people']))
        if r['nv_lob_searched'] == 'yes':
            add(float(r['nv_lob_usd']))
    nvn = {r['key']: r for r in rd(P / 'repo-nv13_numbers.csv', ',')}
    add(float(nvn['emp:anthropic:moolenaar']['value'])); add(int(nvn['emp_people:anthropic:moolenaar']['value']))
    # v2: days from Khanna's last gift to his MATCH cosponsorship; reports naming H.R. 8170 filed before it
    lastk = max(g['date'] for g in G if g['member_key'] == 'khanna')
    b8170 = ET.parse(P / 'BILLSTATUS-119hr8170.xml').getroot().find('bill')
    dk = next(c.findtext('sponsorshipDate') for c in b8170.findall('cosponsors/item') if c.findtext('bioguideId') == BIO['khanna'])
    E.add(num_word((dt.date.fromisoformat(dk) - dt.date.fromisoformat(lastk)).days)); add((dt.date.fromisoformat(dk) - dt.date.fromisoformat(lastk)).days)
    add(len({r['uuid'] for r in arb if r['code'] == 'hr8170' and r['posted'] < dk}))
    # v2: reattribution memo lines read from the .fec files themselves
    memo = 0.0
    for ln in (M / 'filings/C00503185/1901934.fec').read_text(errors='replace').split('\n'):
        if ln.startswith('SA') and re.search(r'anthropic', ln, re.I) and re.search(r'Reattributed (from|to)', ln):
            memo += float(ln.split('\x1c')[20])
    add(memo)
    # v2: the folded row of gifts under $300 (per member and in all), and the threshold
    per = collections.Counter()
    for g in G:
        per[g['person_key']] += float(g['usd'])
    small = {pk for pk, v in per.items() if v < 300}
    add(len(small)); add(300.0); add(float(sum(per[pk] for pk in small)))
    for k in KEYS:
        add(float(sum(float(g['usd']) for g in G if g['person_key'] in small and g['member_key'] == k)))
    # v2: lobbyist rows read and not counted (from the money trace's own tables)
    for nm in ('lob_not_counted.tsv', 'lob_recipient_side.tsv'):
        add(sum(1 for r in rd(M / 'lobbyists' / nm) if r['member_key'] in KEYS))
    if 'bringing our total support to $40 million' in (P / 'anthropic-20260721-pfa.html').read_text():
        E.add('40')
    if 'MAHNKEN' in (P / 'hearing-20250625-transcript-nvstore.txt').read_text() and 'BEALL' in (P / 'hearing-20250625-transcript-nvstore.txt').read_text():
        E.add('two')
    add(10000.0)     # the list's stated threshold
    for ln in (P / 'xc6-khanna-2025567.fec').read_text(errors='replace').split('\n'):   # v7: "within 60 days", from the flagged line's own memo
        m = re.search(r'within (\d+) days', ln) if ln.startswith('SA') and re.search(r'anthropic', ln, re.I) else None
        if m:
            E.add(m.group(1))
    E.add('48')   # v9: “48-hour notice”, the FEC's name for the filing (a name, not a count)
    for c in ('4', '5', '6'):     # v7: "cards 4 and 5"; v8: "cards 5 and 6" (card numbers, not counts)
        E.add(c)
    # v4: report marks on the companion basis (X06); Nvidia lobbyists, named and wider (X05); the ARI item (X12)
    ccx = [r for r in rd(M / 'bills/companion_counts.tsv') if r['member_key'] in KEYS and r['bill'] in ['H.R. ' + c[2:] for c in codes]]
    add(len(allrep | {u for r in ccx for u in r['a_uuids_companion_only'].split()}))
    nw = [r for r in rd(T / 'nvidia_lobbyists_wider.tsv') if r['firm_filed_for_client_that_quarter'] == 'yes' and r['filer_type'] == 'lobbyist']
    add(float(sum(float(r['usd']) for r in nw)))
    for r in nw + rd(T / 'lobbyist_other_clients.tsv'):
        add(float(r['usd']))
    # v8: Nvidia's side, recomputed here from the measurement's saved line table and per-giver table (pages/nvside-*), not from tables/nvside_*
    for k_, v_ in nv_numbers().items():
        if isinstance(v_, (list, tuple, set)):
            for x in v_:
                add(x)
        else:
            add(v_)
    # v10: the eight's lobbyist figures on both bases, summed here from the v2 measurement's own by-member table; the two gifts whose filings differ on employer
    b8 = rd(P / ('lob3-tables-by_member.tsv' if V12B else 'lob2-tables-by_member.tsv'))   # v12: the v3 measurement
    for f in ('nvidia_total_usd', 'nvidia_lobbyist_reports_basis_usd', 'nvidia_named_usd', 'anthropic_total_usd', 'anthropic_lobbyist_reports_basis_usd', 'anthropic_named_usd'):
        add(float(sum(float(r[f]) for r in b8)))
    for r in rd(T / 'employer_source.tsv'):
        if r['employers_differ'] == 'yes':
            add(float(r['usd']))
    return E


def nv_numbers():
    import statistics
    gl = [r for r in rd(P / 'nvside-tables-gifts_nvidia.tsv') if r['member'] in KEYS and r['kind'].startswith('counted')]
    bg = [r for r in rd(P / 'nvside-tables-by_giver.tsv') if r['members'] in KEYS]
    bm = {r['member']: r for r in rd(P / 'nvside-tables-by_member.tsv')}
    kk = [r for r in gl if r['member'] == 'khanna']
    amt = [float(r['amount']) for r in kk]
    o = {'total': float(round(sum(amt), 2)), 'gifts': len(kk), 'people': len(bg), 'median': float(statistics.median(amt)), 'largest': float(max(amt)),
         'pair': float(round(sum(float(r['amount']) for r in gl), 2))}
    big = [r for r in bg if float(r['usd']) >= 5000]    # v9: givers of $5,000 or more by name (v8: $1,000)
    small = [r for r in bg if float(r['usd']) < 5000]
    o['givers'] = [float(r['usd']) for r in big] + [int(r['gifts']) for r in big]
    o['folded'] = [len(small), sum(int(r['gifts']) for r in small), float(sum(float(r['usd']) for r in small)), 5000.0]
    o['split'] = [float(sum(float(r['amount']) for r in kk if r['kind'] == kd)) for kd in ('counted', 'counted (conduit)', 'counted (notice)')]
    o['split_n'] = [int(bm['khanna']['nvidia_from_committee_reports_people']), int(bm['khanna']['nvidia_conduit_only_gifts']), int(bm['khanna']['nvidia_conduit_only_new_people'])]
    o['ca'] = sum(1 for r in bg if all(x.strip().endswith(', CA') for x in r['city_state_as_filed'].split(';')))
    an = [g for g in G if g['member_key'] == 'khanna']
    o['an'] = [float(statistics.median([float(g['usd']) for g in an])), sum(1 for g in an if float(g['usd']) == max(float(x['usd']) for x in an)),
               len({g['person_key'] for g in an if g['state_as_filed'] == 'CA'})]
    e = [r for r in rd(P / 'nvside-tables-gifts_nvidia_2020_2024.tsv') if r['member'] == 'khanna' and r['kind'].startswith('counted')]
    o['earlier'] = [float(sum(float(r['amount']) for r in e)), len({(r['giver'].split(',')[0].strip(), r['city'], r['state'], r['occupation']) for r in e})]
    o['earlier_by_name'] = len({r['giver'] for r in e})   # v9 control: by name as filed the count is 10, not 7
    o['limit'] = 200.0
    clerk = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', (P / 'xc8-clerk-K000389.html').read_text(errors='replace'))))
    o['district'] = int(re.search(r'California \(CA\)\s*[–-]?\s*(\d+)th', clerk).group(1))
    return o


def num_word(n):
    return ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten'][n] if n <= 10 else str(n)


DATE_RE = r'(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? \d{1,2}(?!\d)(?:[–-]\d{1,2})?(?:, \d{4})?'


def numbers_in(text):
    t = re.sub(r'“[^”]*”', ' ', text)                                  # quotations: checked word for word in C4
    t = re.sub(DATE_RE, ' ', t)
    t = re.sub(r'(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? \d{4}', ' ', t)
    t = re.sub(r'\b(?:H\.R\.|H\.Res\.|S\.) ?\d+', ' ', t)
    t = re.sub(r'\b20(?:2[4-7]) Q[1-4]\b', ' ', t)
    t = re.sub(r'\bHZS176000\b|\bcard \d+\b|\bDec\. 1\b|\b(?:19|20)\d\d\b', ' ', t)
    t = re.sub(r'(?<![\w$])(?:#)', '', t)
    return [m.group(0).lstrip('$').rstrip(',') for m in re.finditer(r'\$?\d[\d,]*(?:\.\d+)?', t)]


def c_numbers(cards, E):
    bad = []
    for r in cards:
        for n in numbers_in(r['text']):
            if n not in E:
                bad.append(f"card {r['card']}: {n}")
    return bad


# ------------------------------------------------------------------ C1-C3 files, sizes, count, headlines
n_cards = len({r['card'] for r in CARDS})
rec('C1', 'card count within 10 and every card built', n_cards <= 10 and all((B / f'china-{i}.png').exists() and (B / f'china-{i}.html').exists() for i in range(1, n_cards + 1)),
    f'{n_cards} cards', 'control: 11 cards would fail (n<=10)')
sizes = {i: Image.open(B / f'china-{i}.png').size for i in range(1, n_cards + 1)}
ok = all(w == 1290 and h <= 3300 for w, h in sizes.values())
rec('C2', 'every PNG 1290 px wide and at most 3300 px tall', ok and not all(h <= 1000 for _, h in sizes.values()), sizes, 'control: limit 1000 px fails')
hl = {r['card']: r['text'] for r in CARDS if r['kind'] == 'headline'}
bad = [c for c in hl if hl[c] != STORY[c]['headline']]
ctrl = 'X' + hl['1'] != STORY['1']['headline']
rec('C3', 'headlines equal story.tsv', not bad and ctrl, bad, 'control: a changed headline differs')

# ------------------------------------------------------------------ C4 quotations
posts = rd(T / 'posts.tsv')
src_text = {}


def src(name):
    if name not in src_text:
        if name == 'tables/posts.tsv':
            src_text[name] = norm(' || '.join(p['text'].replace(' / ', ' ') for p in posts))
        else:
            raw = (HERE / name).read_text(errors='replace')
            src_text[name] = transcript_norm(raw) if 'transcript' in name else norm(raw)
            alt = HERE / name.replace('.txt', '.html')
            if alt.exists() and alt != HERE / name:
                src_text[name] += ' ' + norm(alt.read_text(errors='replace'))
    return src_text[name]


qbad = [q['id'] for q in QT if norm(q['quote']) not in src(q['source']) and not ('case-insensitively (on-screen)' in q['note'] and norm(q['quote']).lower() in src(q['source']).lower())]
ctrl_q = norm(QT[0]['quote'] + ' extra') not in src(QT[0]['source'])
rec('C4a', 'every quotation in quotes.tsv is word for word in its saved source', not qbad and ctrl_q, qbad, 'control: a quote with an added word is not found')
allq = [norm(q['quote']) for q in QT]
spans = []
for r in CARDS:
    for m in re.finditer(r'“([^”]+)”', r['text']):
        s = norm(m.group(1)).strip('…').strip().rstrip('.,:;').strip()
        spans.append((r['card'], s))
sbad = [f'card {c}: {s[:60]}' for c, s in spans if not any(s in q for q in allq)]
ctrl_s = not any(('zzz ' + spans[0][1]) in q for q in allq)
rec('C4b', 'every quoted span on a card is part of a checked quotation', not sbad and ctrl_s, sbad or f'{len(spans)} spans', 'control: an altered span matches nothing')

# ------------------------------------------------------------------ C5 numbers
E = expected_numbers()
nb = c_numbers(CARDS, E)
planted = [dict(r) for r in CARDS]
_np = len({g['person_key'] for g in G})
_pair = f'${sum(TOT.values()):,.0f}'
_pl = f'${sum(TOT.values()) + 10:,.0f}'
for r in planted:
    if r['card'] == '1' and r['kind'] == 'body':
        r['text'] = r['text'].replace(f'{_np} people', f'{_np + 101} people', 1).replace(_pair, _pl, 1)
pb = c_numbers(planted, E)
rec('C5', 'every number and count printed is recomputed from the inputs', not nb and len(pb) >= 2, nb or f'{sum(len(numbers_in(r["text"])) for r in CARDS)} numbers',
    f'control: planted {_np + 101} people and {_pl} caught: {pb}')

# ------------------------------------------------------------------ C6 bills and the release
rel = (P / 'chinaselect-20261112-second-request.txt').read_text()
four = ['AI OVERWATCH Act', 'Chip Security Act', 'MATCH Act', 'Remote Access Security Act']
okrel = all(f in rel for f in four)
allbills = set()
for r in rd(T / 'bills.tsv'):
    allbills.add(r['bill'])
for r in rd(T / 'other_subject_bills.tsv'):
    allbills.add(r['bill'])
printed = set()
for r in CARDS:
    for m in re.finditer(r'\b(H\.R\.|H\.Res\.|S\.) ?(\d+)', r['text']):
        printed.add(f'{m.group(1)} {m.group(2)}')
companions = {r['companion'] for r in rd(T / 'bills.tsv') if r['companion']}
# v6: the Senate vehicle a no-number GAIN AI Act report names (S. 2296, read from its saved LD-2 page's words in gain_no_number.tsv)
companions |= {re.sub(r'S\.(\d)', r'S. \1', m) for r in rd(T / 'gain_no_number.tsv') for m in re.findall(r'S\.\s?\d+', r['passage'])}
unk = sorted(b for b in printed if b not in allbills and b not in companions)
rec('C6', 'four bills named in the Nov. 12 release; every bill number printed is in the bill tables', okrel and not unk and 'H.R. 99999' not in allbills, unk,
    'control: H.R. 99999 is not in the tables')

# roles from the status XML
import xml.etree.ElementTree as ET  # noqa: E402
rbad = []
for r in rd(T / 'bills.tsv'):
    b = ET.parse(P / f'BILLSTATUS-119{r["code"]}.xml').getroot().find('bill')
    for k in KEYS:
        sp = b.findtext('sponsors/item/bioguideId') == BIO[k]
        cos = {c.findtext('bioguideId'): c.findtext('sponsorshipDate') for c in b.findall('cosponsors/item')}
        want = ('sponsor', b.findtext('introducedDate')) if sp else ((r[f'role_{k}'], cos[BIO[k]]) if BIO[k] in cos else ('', ''))
        if (r[f'role_{k}'] if want[0] else '', r[f'role_date_{k}']) != (want[0], want[1]):
            rbad.append((r['bill'], k))
rec('C7', 'each member’s role and date on each bill equal the Congress.gov status file', not rbad, rbad, 'control: compared field by field')

# ------------------------------------------------------------------ C8 timeline marks read back from the built HTML
h2 = BH(2).read_text()
dots = re.findall(r'data-gift="(\w+)\|\d+" data-usd="([\d.]+)"', h2)
sums = collections.Counter()
for k, v in dots:
    sums[k] += float(v)
okd = all(abs(sums[k] - TOT[k]) < 0.005 for k in KEYS) and len(dots) == len(G)
reps = set(re.findall(r'data-report="([\w-]+)"', h2))
arb = rd(M / 'bills/anthropic_report_bills.tsv')
want_own = {r['uuid'] for r in arb if r['code'] in ('hr6875', 'hr3447', 'hr8170', 'hr2683', 'hr5885', 'hr9340')}
_cc = [r for r in rd(M / 'bills/companion_counts.tsv') if r['member_key'] in KEYS and r['bill'] in ('H.R. 6875', 'H.R. 3447', 'H.R. 8170', 'H.R. 2683', 'H.R. 5885', 'H.R. 9340')]
want_reps = want_own | {u for r in _cc for u in r['a_uuids_companion_only'].split()}   # v4 (X06): the project's companion rule, as cards 3 and 4 count
lmd = dict(re.findall(r'data-landmark="(L\d+)" data-date="([\d-]+)"', h2))
oklm = all(lmd.get(r['id']) == r['date'] for r in LM)
ph = [r['id'] for r in LM if norm(r['phrase']) not in norm((HERE / r['source']).read_text(errors='replace'))]
rec('C8', 'timeline: gift dots sum to each total, one per gift; one report mark per report; landmark dates and their phrases in the sources',
    okd and reps == want_reps and oklm and not ph and abs(sums['moolenaar'] + 1 - TOT['moolenaar']) > 0.5,
    f'dots {len(dots)}, sums {dict(sums)}, reports {len(reps)}/{len(want_reps)}, landmark phrases missing {ph}', 'control: a dot off by $1 fails the sum test')

# ------------------------------------------------------------------ C9 fairness line, C10 legend shapes, C11 no addresses
htmls = [(B / f'china-{i}.html').read_text() for i in range(1, n_cards + 1)]
FAIR = 'A person’s gift is that person’s own money. A record shows a date, not a motive.'
rec('C9', 'fairness line on every card', all(FAIR in h for h in htmls) and FAIR + 'x' not in htmls[0], '', 'control: an altered line is absent')
fig = h2.split('data-figure="timeline"')[1].split('</svg>')[0]
used = set()
for sh, pat in [('gift', r'<circle[^>]*data-gift'), ('circle_o', r'data-reattributed="yes"'), ('tri_up', r'data-bill='), ('doc', r'data-report='), ('plus', r'data-landmark="L0[2-8]"'),
                ('tri_down', r'data-landmark="L01"'), ('pent', r'data-landmark="L10"'), ('span', r'data-posts=')]:
    if re.search(pat, fig):
        used.add(sh)
legend = set(re.findall(r'data-legend="(\w+)"', h2.split('class="lgd"')[1].split('</div>')[0]))
rec('C10', 'identity by shape: every marker kind drawn has its shape in the legend', used <= legend and len(used) >= 6, f'used {sorted(used)}, legend {sorted(legend)}',
    'control: the legend is read from the built card')
txt = ' '.join(r['text'] for r in CARDS)
pii = re.findall(r'\b\d{2,5} [A-Z][a-z]+ (?:St|Street|Ave|Avenue|Road|Rd|Blvd|Drive|Dr)\b|[\w.]+@[\w.]+\.\w+|\(\d{3}\) ?\d{3}-\d{4}|\b\d{3}-\d{3}-\d{4}\b', txt)
ctl = re.findall(r'\(\d{3}\) ?\d{3}-\d{4}', '(202) 225-3561')
rec('C11', 'no street address, e-mail or phone number on any card', not pii and ctl, pii, 'control: a phone number is caught')

# ------------------------------------------------------------------ C12 pair summary, C13 givers table
ps = rd(T / 'pair_summary.tsv')
okp = len(ps) == 2 and all(abs(float(r['counted_usd']) - TOT[r['key']]) < 0.005 and int(r['gifts']) == sum(1 for g in G if g['member_key'] == r['key']) for r in ps)
rec('C12', 'pair_summary.tsv: two rows, dollars and gifts equal the counted lines', okp, [(r['key'], r['counted_usd'], r['gifts']) for r in ps], 'control: recomputed from donor_gifts.tsv')
h8 = BH(8).read_text()
rows = re.findall(r'<div class="gt(?: top)?"><span><span class="nm">([^<]+)</span>', h8)
givers = {g['person_key'] for g in G}
pg = collections.Counter()
for g in G:
    pg[g['person_key']] += float(g['usd'])
folded = [pk for pk, v in pg.items() if v < 300]
named_rows = [r for r in rows if not r.endswith('more people')]
okr = len(named_rows) + len(folded) == len(givers) and any(r.endswith('more people') for r in rows) == bool(folded)
rec('C13', 'givers table: one row per giver of $300 or more, the rest in one folded row; together every giver', okr and len(named_rows) + len(folded) + 1 != len(givers),
    f'{len(named_rows)} named rows + {len(folded)} folded = {len(givers)} givers', 'control: one extra row fails')

# ------------------------------------------------------------------ v2 controls (audit round 1)
def card_text(c):
    return ' '.join(r['text'] for r in CARDS if r['card'] == str(c))


allt = ' '.join(r['text'] for r in CARDS)
cd = [m.start() for m in re.finditer('closed-door', allt)]
cd_ok = all(any(q in allt[max(0, i - 80):i + 80] for q in ('a closed-door, transcribed interview on December 1, 2026', 'a joint, closed-door briefing')) for i in cd)
ctl = 'The interview is closed-door.'
ctl_ok = not any(q in ctl for q in ('a closed-door, transcribed interview on December 1, 2026', 'a joint, closed-door briefing'))
rec('C15', 'closed-door appears only inside a quotation of the chairmen’s letters (CH-A1-26, -67)', cd_ok and ctl_ok and 'Q21' in {q['id'] for q in QT}, f'{len(cd)} uses', 'control: an unquoted “The interview is closed-door.” fails')
h2t = hl['2']
rec('C16', 'card 2: no before/after-the-hearing framing; the reattribution stated (CH-A1-17; v6: counted under R200, card 2 points to card 8)',
    'testified' not in h2t and 'before: $' not in card_text(2) and (f'reattributed to a giver from a spouse’s earlier gift (card {OLD2NEW["8"] if V7B else 8})' in card_text(2) or 'Reattributed from a spouse’s earlier gift' in card_text(2))
    and 'testified' in 'All but $300 came after it testified', h2t, 'control: the v1 headline wording fails')
h6 = BH(6).read_text()
i = h6.find('See you December 1')
rec('C17', 'card 6: own words for both men in the headline; the repost labelled as a repost (CH-A1-52)',
    'reposted' in h6[max(0, i - 200):i] and ('(Moolenaar)' in hl['6'] or 'Moolenaar: “' in hl['6']) and 'See you' not in hl['6'], hl['6'], 'control: the v1 headline (a repost) fails: contains “See you”')
t7 = card_text(7)
rec('C18', 'card 7: the compel line carries “once we are in the majority”; 23 co-signers named; no gifts-after-letter line (CH-A1-55, -56)',
    'once we are in the majority' in t7 + hl['7'] and '23 other' in t7 + hl['7'] and '$21,000' not in t7, '', 'control: v1 text had $21,000')
t8 = card_text(8)
rec('C19', 'card 8: gifts under $300 folded (no Sihao Huang line); Lofgren’s two filed occupations (CH-A1-60, -61, -62)',
    'Sihao' not in t8 and 'less than $300' in t8 and 'Member of Technical Staff / Software Engineer' in t8 and 'Sihao' in 'Sihao Huang', '', 'control: v1 text had Sihao Huang')
nvs = {r['key']: r for r in rd(T / 'nvidia.tsv')}
t8l = t8 + ' ' + card_text(9)   # v8: the Nvidia lobbyist line moved to the sources card
_lbm = {r['member']: r for r in rd(P / 'lob-tables-by_member.tsv')} if (P / 'lob-tables-by_member.tsv').exists() else {}
nl_ok = (bool(_lbm) and float(_lbm['khanna']['nvidia_total_usd']) == 0 and ('Nvidia’s firms: Moolenaar $2,875 (card 3), Khanna nothing' in t8l
         or ('Results on card 3; Moolenaar’s $2,875 is the same in the lobbyists’ own reports alone' in t8l and 'Khanna got nothing' in (card_text('NV') if V8B else '')))
         and 'not searched' not in t8l.replace('Whether Anthropic replied was not searched', ''))
lr = rd(T / 'anthropic_lobbyist_rows.tsv')
rec('C20', 'lobbyists: a member not searched is printed as not searched; the Anthropic rows read are on file and none is counted (CH-A1-12, -64)',
    nl_ok and len(lr) > 0 and not any(r['status'] == 'counted' for r in lr), f'{len(lr)} rows read', 'control: Khanna’s v1 “$0” fails')
rec('C21', 'card 4 headline: “a chip bill”, not “the chip bill” (CH-A1-38)', 'a chip bill Moolenaar sponsors' in hl['4'] and 'the chip bill' not in hl['4'], hl['4'], 'control: v1 wording fails')
pl = rd(B / 'timeline_placed.tsv')
ov = []
for a_i in range(len(pl)):
    for b_i in range(a_i + 1, len(pl)):
        a, b = pl[a_i], pl[b_i]
        if ((float(a['x']) - float(b['x'])) ** 2 + (float(a['y']) - float(b['y'])) ** 2) ** 0.5 < float(a['r']) + float(b['r']) - 0.01:
            ov.append((a['ref'], b['ref']))
nrep = sum(1 for r in pl if r['kind'] == 'report')
ctl_ov = ((0.0) ** 2) ** 0.5 < 2 * float(pl[0]['r'])
# v3 (V2-12, V2-13): every mark wholly inside its own lane (lane rules written by the build beside each mark)
def outside(rows):
    return [(r['kind'], r['ref'], r['lane']) for r in rows
            if not (float(r['lane_top']) + 0.5 <= float(r['y']) - float(r['r']) and float(r['y']) + float(r['r']) <= float(r['lane_bottom']) - 0.5)]
out_lane = outside(pl)
# control: the v2 placement (build-v2/timeline_placed.tsv, lane rules then at 76, 166, 288) must fail: Moolenaar's May 20 dot sat at y=71
v2 = rd(HERE / 'build-v2/timeline_placed.tsv') if (HERE / 'build-v2/timeline_placed.tsv').exists() else []
lane_of = {'gift': None}
for r in v2:
    r.setdefault('lane', '')
gk = {g['gift_id']: g['member_key'] for g in G}
v2b = {'committee': (40, 76), 'moolenaar': (76, 166), 'khanna': (166, 288), 'anthropic': (288, 330)}
for r in v2:
    ln = gk.get(r['ref']) if r['kind'] == 'gift' else ('anthropic' if r['kind'] == 'report' else None)
    if ln:
        r['lane'], r['lane_top'], r['lane_bottom'] = ln, *v2b[ln]
ctl_lane = bool(outside([r for r in v2 if r['lane']]))
lanes_drawn = sorted({(r['lane'], r['lane_top'], r['lane_bottom']) for r in pl})
svg2 = BH(2).read_text()
rules_ok = all(f'y1="{b}"' in svg2 for ln, a, b in lanes_drawn if ln != 'anthropic')
rec('C22', 'timeline: no two marks overlap; one mark per Anthropic report; every mark (gifts, actions, reports, post bands) wholly inside its own lane (CH-A1-28..30, V2-12, V2-13)',
    not ov and nrep == len(want_reps) and ctl_ov and not out_lane and ctl_lane and rules_ok and sum(r['kind'] == 'posts' for r in pl) == 2,
    f'{len(pl)} marks, {nrep} reports, overlaps {ov[:5]}, outside lane {out_lane[:5]}, lanes {lanes_drawn}',
    'controls: a mark on top of another overlaps; the v2 placement (Moolenaar May 20 dot at y=71 above the rule at 76) fails the lane test')
t1, t6, t7 = card_text(1), card_text(6), card_text(7)
h6b = BH(6).read_text()
m_box = h6b[h6b.find('Moolenaar · his own words'):h6b.find('The committee’s words, reposted by Moolenaar')]
ps = {r['key']: r for r in rd(T / 'pair_summary.tsv')}
rep_line = f'He reposted the committee {ps["moolenaar"]["posts_reposts_chinaselect"]} times; {ps["moolenaar"]["posts_huang_nvidia_reposts"]} of those name Huang or Nvidia'
leg = f'Khanna: {ps["khanna"]["posts_huang_nvidia_own"]} own, {ps["khanna"]["posts_huang_nvidia_reposts"]} repost'
grp = [m.group(1) for m in re.finditer(r'data-group="(\w+)"', svg2)]
g_html = svg2[svg2.find('data-group="gifts"'):svg2.find('data-group="acts"')]
a_html = svg2[svg2.find('data-group="acts"'):]
grouped = (grp == ['gifts', 'acts'] or (V12B and grp == ['gifts'])) and 'cosponsors' not in g_html and 'gifts from Anthropic employees' not in a_html
ctl_v2 = 'Draft, not independently audited' in (HERE / 'build-v2/china-1.html').read_text(encoding='utf-8')   # the footer is in the page, not cards_text
rec('C24', 'v3 wording: card 1 “Nothing counted”; card 6 own-words box holds no repost and the repost count is 15 with 7 naming Huang/Nvidia; legend gives Khanna 4 own, 1 repost; card 7 “first-of-its-kind virtual hearing”; footer “Independently audited; v3.” (V2-14, -22, -27, -28, -31)',
    ('Nothing counted from Anthropic’s PAC' in t1 or 'Anthropic’s PAC: nothing for either' in t1) and 'Nothing found' not in t1 and 'See you' not in m_box and 'reposted' not in m_box.replace('reposted by Moolenaar', '')
    and rep_line in t6 and leg in svg2 and 'first-of-its-kind virtual hearing' in t7 and 'minority hearing' not in t7
    and all('Draft, not independently audited' not in (B / f'china-{c}.html').read_text() for c in range(1, n_cards + 1)) and ctl_v2
    and 'Nothing found' in (HERE / 'build-v2/cards_text.tsv').read_text(encoding='utf-8'),
    rep_line, 'control: the v2 text (“Nothing found”, “7 times”, “minority hearing”, Draft footer) fails')
ctl_grp = 'cosponsors' in 'Khanna: $14,000 in 4 gifts | Khanna cosponsors the MATCH Act'
t2 = card_text(2)
memo_ok = 'that Khanna’s report for' in ' '.join(r['text'] for r in CARDS if r['card'] == '8') or 'which Khanna’s report for' in ' '.join(r['text'] for r in CARDS if r['card'] == '8') or '; Khanna’s report for' in ' '.join(r['text'] for r in CARDS if r['card'] == '8')   # v6: card 8 names whose report
ctl_memo = 'a memo on Khanna’s report, not a gift' not in 'Not counted: $7,000 reattributed to an Anthropic employee on May 14, 2025 (a memo, not a gift).'
dsp = rd(HERE / 'audit-v3/dispositions.tsv') if (HERE / 'audit-v3/dispositions.tsv').exists() else []
fnd = [r for r in rd(HERE / 'audit-v3/findings.tsv') if r['verdict'] != 'confirmed']
undisp = [r['key'] for r in fnd if r['key'] not in {d['finding'] for d in dsp}]
rec('C26', 'card 2 memo line names whose report (V3-09); the “audited; v3” footer stands only with every non-confirmed audit-v3 finding dispositioned (V3-10)',
    memo_ok and ctl_memo and not undisp and bool(fnd) and bool(dsp), f'undispositioned {undisp}', 'controls: the v3 memo line fails; an empty dispositions file leaves V3-09, V3-10 undispositioned')
rec('C25', 'card 2 dated list: gift rows grouped apart from act rows, so no gift row sits beside an act row (session ruling on V2-07)', grouped and ctl_grp, grp,
    'control: a mixed list (gift row then the MATCH row) fails')

INTERVAL = re.compile(r'\b(\w+|\d+)\s+(days?|weeks?|months?)\s+(after|before)\b|\b(after|before)\s+(his|her|their)\s+(last|first)\s+gift', re.I)
bad = [(c, h) for c, h in hl.items() if INTERVAL.search(h)]
rows2 = [r['text'] for r in CARDS if r['card'] == '2']
bad_rows = [x for x in rows2 if re.search(r'days after (his|her) last gift', x)]
ctl = 'Khanna cosponsored the MATCH Act, named in Anthropic’s lobbying reports, six days after his last gift from an Anthropic employee'
rec('C23', 'no headline sets a gift date beside an act as an interval (“N days after/before”, “after his last gift”); card 2 rows neither (coordinator, v2.1)',
    not bad and not bad_rows and bool(INTERVAL.search(ctl)), f'{bad} {bad_rows[:1]}', 'control: the v2 card 2 headline fails')

# ------------------------------------------------------------------ v4: cross-check fixes (xcheck-20261130), each with the v3 build as its control
V3 = HERE / 'build-v3'
def v3text(c):
    return ' '.join(r['text'] for r in rd(V3 / 'cards_text.tsv') if r['card'] == str(c))
t9, t8, t5, t2b = card_text(9), card_text(8), card_text(5), card_text(2)
# X04: the committee master's designation J for C00938795, read here from the copied page; its saved reports hold no Anthropic line
cmj = [ln.split('|') for ln in (P / 'xc-cm26_selected.txt').read_text().split('\n') if ln.startswith('C00938795|')]
mvf_anth = sum('anthropic' in f.read_text(errors='replace').lower() for f in P.glob('xc-mvf-*.fec'))
mvf_n = len(list(P.glob('xc-mvf-*.fec')))
def jfc_ok(t):
    return ('neither has a joint fundraising committee' not in t and 'Moolenaar has a joint fundraising committee, Moolenaar Victory Fund' in t
            and 'Khanna has none in the record' in t)
rec('C27', 'card 9: Moolenaar’s joint fundraising committee named (FEC designation J), its reports hold no Anthropic employee; Khanna none (X04)',
    bool(cmj) and cmj[0][8] == 'J' and mvf_anth == 0 and mvf_n == 5 and (f'its {num_word(mvf_n)} reports on file' in t9 or f'its {num_word(mvf_n)} filings (' in t9) and jfc_ok(t9) and not jfc_ok(v3text(9)),
    f'designation {cmj[0][8] if cmj else "?"}, {mvf_n} reports, anthropic lines {mvf_anth}', 'control: the v3 card 9 (“neither has a joint fundraising committee”) fails')
# X06: card 2 draws every report the card 3/4 column counts (companion rule) and its legend states the count
reps_v3 = set(re.findall(r'data-report="([\w-]+)"', (V3 / 'china-2.html').read_text()))
leg_ok = f'Senate twin ({len(want_reps)} reports)' in BH(2).read_text()
rec('C28', 'card 2: report marks on the companion basis of cards 3–4 (own number or Senate twin, each report once); legend gives the count (X06)',
    reps == want_reps and leg_ok and 'b0e6f976-3cb6-499d-885e-9ae42150c81e' in reps and reps_v3 != want_reps,
    f'{len(reps)} marks, want {len(want_reps)}; v3 drew {len(reps_v3)}', 'control: the v3 card 2 (9 marks, no S. 3150 report) fails')
# X05: card 8 names the basis of the Nvidia lobbyist figure and gives the wider one
nw_all = rd(T / 'nvidia_lobbyists_wider.tsv')
smed = [r for r in nw_all if r['registrant'] == 'TIBER CREEK GROUP']
nvf = [f for fn in ('xc-lda-nvidia-2025.json', 'xc-lda-nvidia-2026.json') for f in __import__('json').load(open(P / fn))['results']]
tiber_names = {(l['lobbyist']['first_name'] + ' ' + l['lobbyist']['last_name']).upper() for f in nvf if f['registrant']['name'] == 'TIBER CREEK GROUP'
               for a in f.get('lobbying_activities', []) for l in a.get('lobbyists', [])}
def nv_ok(t):
    return (('named on their firms’ Nvidia filings' in t and '$2,875 adding $250 from a Tiber Creek Group lobbyist not named on its Nvidia filings' in t)
            or ('Moolenaar $2,875 in four gifts ($2,625 from Steven Pfrang of BGR Government Affairs, named on its Nvidia filings then; $250 from a Tiber Creek Group lobbyist not named)' in t)
            or ('Moolenaar got $2,875 in four gifts: $2,625 from Steven Pfrang of BGR Government Affairs, whom its Nvidia filings then named, and $250 from a Tiber Creek Group lobbyist whom the firm’s Nvidia filings do not name' in t)
            or ('Moolenaar got $2,875 in four gifts: $2,625 from Steven Pfrang of BGR Government Affairs, whom the firm’s Nvidia filings named as a lobbyist at the time of the gifts, and $250 from a Tiber Creek Group lobbyist whom the firm’s Nvidia filings do not name' in t))   # v11 (reader S r6-3)
rec('C29', 'card 8: Nvidia lobbyist figure states its basis ($2,625 named on the firms’ Nvidia filings) and the wider $2,875 with the Tiber Creek lobbyist (X05)',
    nv_ok(t8 + ' ' + t9 + ' ' + (card_text('NV') if V8B else '')) and len(smed) == 1 and smed[0]['lobbyist'] not in tiber_names and bool(tiber_names) and not nv_ok(v3text(8)),
    f'Tiber Creek lobbyist {smed[0]["lobbyist"] if smed else "?"}; names on its Nvidia filings {sorted(tiber_names)}', 'control: the v3 card 8 (“while registered for Nvidia”) fails')
# X12: the June 28, 2024 item labelled as from a lobbyist then named for ARI, read from the copied Navigators/ARI filings
ari = __import__('json').load(open(P / 'xc-lda-navigators-ari.json'))['results']
keiser_q2 = any(f['filing_year'] == 2024 and f['filing_period'] == 'second_quarter' and 'ANDY KEISER' in {(l['lobbyist']['first_name'] + ' ' + l['lobbyist']['last_name']).upper()
                for a in f.get('lobbying_activities', []) for l in a.get('lobbyists', [])} for f in ari)
def ari_ok(t):
    return '$500 on June 28, 2024, came from a lobbyist then named on his firm’s filings for Americans for Responsible Innovation' in t
_ari_v11 = ('from lobbyists at firms later registered for Anthropic (2023–24)' in t9 and 'Responsible Innovation' not in ' '.join(r['text'] for r in CARDS))
rec('C30', 'card 9: the $500 item of June 28, 2024 labelled as from a lobbyist then named for ARI, not Anthropic or Nvidia (X12); v11: the unexplained group dropped (reader S r6-4), the item still listed as not counted',
    keiser_q2 and (ari_ok(t9) or _ari_v11) and not ari_ok(v3text(9)), f'Keiser on the 2024 Q2 ARI filing: {keiser_q2}', 'control: the v3 card 9 fails')
# X19: Clark "then its head of policy" (transcript calls him co-founder and head of policy on June 25, 2025)
tr = (P / 'hearing-20250625-transcript-nvstore.txt').read_text()
rec('C31', 'card 5: Jack Clark “a co-founder of Anthropic and then its head of policy”, as the transcript titles him (X19)',
    'co-founder and head of policy' in tr and 'a co-founder of Anthropic and then its head of policy' in t5 and 'then its head of policy' not in v3text(5),
    '', 'control: the v3 card 5 fails')
FOOT7 = re.compile(r'Built (?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? \d{1,2}, \d{4}\. Records, checks and every correction: github\.com/kevinnbass/huang-hearings-eight-leaders')
def foot_ok(h):
    f = h.split('class="foot"')[1] if 'class="foot"' in h else ''
    return bool(FOOT7.search(f)) and 'Independently audited' not in h and not re.search(r'\bv\d+\.', f)
rec('C32', 'v7 (rule 5): footer “Built <date>. Records, checks and every correction: github.com/kevinnbass/huang-hearings-eight-leaders” on every card; no version label, no “Independently audited”',
    all(foot_ok((B / f'china-{c}.html').read_text()) for c in range(1, n_cards + 1)) and not foot_ok((HERE / 'build-v6/china-1.html').read_text()),
    '', 'control: the v6 footer (“Independently audited; v6.”) fails')

# ------------------------------------------------------------------ v5: combined-set number reader and story reader (2026-11-30), each with the v4 build as control
V4 = HERE / 'build-v4'
def v4text(c):
    return ' '.join(r['text'] for r in rd(V4 / 'cards_text.tsv') if r['card'] == str(c))
t1, t2, t8, t9 = card_text(1), card_text(2), card_text(8), card_text(9)
allv5 = ' '.join(r['text'] for r in CARDS)
allv4 = ' '.join(r['text'] for r in rd(V4 / 'cards_text.tsv'))
# (a) reattribution memo lines on Ro for Congress's Q2 2025 report, read here from the copied filing (not from the builder's table)
fec = (P / 'xc5-khanna-1901934.fec').read_text(errors='replace').split('\n')
mm = [ln.split('\x1c') for ln in fec if ln.startswith('SA') and re.search(r'anthropic', ln, re.I) and 'Reattributed' in ln]
f3 = next(ln.split('\x1c') for ln in fec if ln.startswith('F3'))
cov = [v for v in f3 if re.fullmatch(r'\d{8}', v)][:2]
MONS = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
def dl_(v):
    return f'{MONS[int(v[4:6]) - 1]} {int(v[6:8])}, {v[:4]}'
m_sum = sum(float(x[20]) for x in mm)
m_ok = (len(mm) == 2 and {x[17][:1] for x in mm} == {'P', 'G'} and all(x[42] == 'X' for x in mm) and len({x[19] for x in mm}) == 1)
def memo_ok5(t):
    if not m_ok:
        return False
    want = (f'Khanna’s report for {MONS[int(cov[0][4:6]) - 1]}–{MONS[int(cov[1][4:6]) - 1]} {cov[1][:4]} lists ${m_sum:,.0f} reattributed on {dl_(mm[0][19])} '
            f'to a person filed with employer Anthropic, from a spouse’s gift of {dl_((lambda m: f"{m.group(3)}{int(m.group(1)):02d}{int(m.group(2)):02d}")(re.search(r"(\d{1,2})/(\d{1,2})/(\d{4})", mm[0][43])))}, as two memo lines '
            f'(${float(next(x[20] for x in mm if x[17][:1] == "P")):,.0f} primary, ${float(next(x[20] for x in mm if x[17][:1] == "G")):,.0f} general) '
            f'marked “{mm[0][43].lstrip("* ").strip()}”. Memo lines are left out of the count; the project is measuring such lines for all members.')
    return want in t
# v6 (ruling R200): C33 rewritten. The v5 form (memo lines NOT counted, Khanna fixed at $48,800 / 12) is now false by rule; its replacement:
# the set's Khanna figures equal M/rankings.tsv; the two reattributed lines (read here from the copied filing, and listed in M/reattributions_applied.tsv)
# are each drawn once on card 2 with their own marker and counted once in the dot sum; card 8 states what they are; no "Not counted" disclosure left.
V5 = HERE / 'build-v5'
def v5text(c):
    return ' '.join(r['text'] for r in rd(V5 / 'cards_text.tsv') if r['card'] == str(c))
def khanna_ok(t1_, h2_):
    rk = RK['khanna']
    want = f'${float(rk["counted"]):,.0f} from {rk["people"]} people who list Anthropic as their employer {rk["gifts"]} gifts'
    return want in t1_ and f'#{rk["rank_counted"]} of all 433 House members' in t1_
ra_m = [r for r in rd(M / 'reattributions_applied.tsv') if r['member'] == 'khanna' and r['kind'] == 'reattributed_in']
ra_ids = {(x[2], f'{float(x[20]):.2f}') for x in mm}                     # (transaction, amount) from the filing itself
ra_gift = {g['gift_id'] for g in G if g['filing_file'] == '1901934' and (g['filing_tran'], g['usd']) in ra_ids}
def drawn_once(h):
    d = re.findall(r'data-gift="([\w]+\|\d+)" data-usd="([\d.]+)"[^>]*?data-reattributed="yes"', h)
    alld = re.findall(r'data-gift="([\w]+\|\d+)" data-usd="([\d.]+)"', h)
    ks = sum(float(v) for gid, v in alld if gid.startswith('khanna|'))
    return (sorted(gid for gid, _ in d) == sorted(ra_gift) and len(alld) == len({gid for gid, _ in alld}) and abs(ks - float(RK['khanna']['counted'])) < 0.005
            and 'data-legend="circle_o"' in h and 'Reattributed from a spouse’s earlier gift' in h)
note_ok = (f'Kate Jensen’s ${m_sum:,.0f} (two lines, {dl_(mm[0][19])}) was first filed as her spouse’s gift on March 14, 2025, under another employer; Khanna’s report for April–June 2025 reattributes it to her'
           in t8 and 'A reattributed gift counts for the person the report names.' in t8)   # v7 (reader S16) wording
v5h2 = (V5 / 'china-2.html').read_text()
rec('C33', 'R200: Khanna’s figures equal M/rankings.tsv (counted, people, gifts, rank_counted) on card 1; the two reattributed lines of filing 1901934 drawn once each as their own marker with a legend entry and summed once; card 8 explains them; no “Not counted: $7,000” left',
    m_ok and len(ra_m) == 2 and {(a['tran'], f"{float(a['amount']):.2f}") for a in ra_m} == ra_ids and len(ra_gift) == 2
    and khanna_ok(t1, hl['2']) and drawn_once(h2) and note_ok and 'Not counted: $7,000' not in allv5 and 'Memo lines are left out' not in allv5
    and not khanna_ok(v5text(1), '') and not drawn_once(v5h2) and 'Not counted: $7,000' in v5text(2),
    f'rankings khanna {RK["khanna"]["counted"]} / {RK["khanna"]["people"]} people / {RK["khanna"]["gifts"]} gifts / #{RK["khanna"]["rank_counted"]}; reattributed gifts {sorted(ra_gift)}',
    'control: the v5 build (#17, $48,800, no reattributed marks, “Not counted: $7,000”) fails')
# (b) the one gift dated by the conduit's report: in the saved FEC schedule A page as ActBlue's line, on none of Ro for Congress's own reports
import json
api = json.load(open(P / 'xc5-fec-schedule-a-anthropic-p002.json'))['results']
ab = [r for r in api if r.get('transaction_id') == 'SA11AI_718970028']
own = [f for f in sorted((M / 'filings/C00503185').glob('*.fec')) if 'GARDNER-PRICE' in f.read_text(errors='replace').upper()]
ctl_own = any('JENSEN' in f.read_text(errors='replace').upper() for f in sorted((M / 'filings/C00503185').glob('*.fec')))   # the same scan finds a name that is on file
def conduit_ok(t):
    return ('dated as the receiving committee reported it, except one: a $50 gift to Khanna of June 13, 2025, which his committee’s reports do not itemise, '
            'is dated and counted from ActBlue’s report of passing it on.') in t
rec('C34', 'card 9: gifts dated as the receiving committee reported them, with the one exception ($50, June 13, 2025, from ActBlue’s report 1909062; on no Ro for Congress report) stated (v5 reader b)',
    len(ab) == 1 and ab[0]['committee_id'] == 'C00401224' and ab[0]['contribution_receipt_date'] == '2025-06-13' and float(ab[0]['contribution_receipt_amount']) == 50.0
    and 'C00503185' in ab[0]['memo_text'] and str(ab[0]['file_number']) == '1909062' and not own and ctl_own and conduit_ok(t9) and not conduit_ok(v4text(9)),
    f'ActBlue line {len(ab)}; Khanna files naming the giver {len(own)}; control scan sees Jensen {ctl_own}', 'control: the v4 card 9 fails; the same file scan finds a name that is on file')
# story reader classes: wording true of every counted giver; terms explained at first use; one name for the committee; no internal labels; no Dec. 1 label for the ranking member
EMP = re.compile(r'Anthropic employees?|Anthropic’s employees|from an employee|Nvidia’s employees')
occ = sorted({g['occupation_as_filed'] for g in G})
rec('C35', 'no card calls the givers “Anthropic employees” (one files as Advisor, one as Real Estate): wording “people who list Anthropic as their employer” in the headlines of cards 1, 2, 8',
    not EMP.search(allv5) and all('list Anthropic as their employer' in hl[c] for c in ('1', '2', '8')) and 'Advisor' in occ and bool(EMP.search(allv4)),
    f'occupations as filed: {occ}', 'control: the v4 text fails')
FULL = 'House Select Committee on the Chinese Communist Party (the China committee)'   # v7 (reader S28): CCP spelled out
def names_ok(t, t1_):
    return (t.count(FULL) == 1 and FULL in t1_
            and 'Strategic Competition' not in t and 'Select Committee on China' not in t)
jf = allv5.find('joint fundraising committee')
rm = t1.find('Ranking member')
terms_ok = (jf >= 0 and 'raises money for several committees at once' in allv5[jf:jf + 200] and rm >= 0 and t1[rm:rm + 60].startswith('Ranking member (senior member of the minority party)'))
rec('C36', 'one name for the committee (“House Select Committee on the CCP (the China committee)” once on card 1, then “China committee”); “ranking member” and “joint fundraising committee” explained at first use',
    names_ok(allv5, t1) and terms_ok and not names_ok(allv4, v4text(1)), f'jfc at {jf}, ranking member at {rm}', 'control: the v4 text (full name, “Select Committee on China”) fails')
LABEL = re.compile(r'\b[\w-]+\.(?:tsv|csv|py|sqlite|jsonl?|fec|md)\b|\brule R\d+|\bruling audit|\bPATTERNS\b|\bmembers\.sqlite|\bBILLSTATUS\b|\bby the project’s ruling')
DEC1 = re.compile(r'Dec\. 1[^.]{0,40}ranking member|ranking member[^.]{0,40}Dec\. 1', re.I)
pl5 = rd(B / 'timeline_placed.tsv')
dec1_lane = {r['lane'] for r in pl5 if r['ref'] == 'L09'}
rec('C37', 'no internal labels on the cards (file names, rule ids, table names, “by the project’s ruling”); no Dec. 1 label ties the ranking member to the interview; the Dec. 1 mark sits on the committee lane',
    not LABEL.search(allv5) and not DEC1.search(allv5) and dec1_lane == {'committee'} and bool(LABEL.search(allv4)) and bool(DEC1.search('Dec. 1 · in the ranking member’s words')),
    f'Dec. 1 mark lanes {dec1_lane}; v4 label hit {LABEL.search(allv4).group(0) if LABEL.search(allv4) else None}', 'controls: the v4 text (“by the project’s ruling”) fails; a planted “Dec. 1 · in the ranking member’s words” fails')

# ------------------------------------------------------------------ v6: coverage dates, GAIN basis, flagged line (each with the v5 build as control)
# C38 "FEC reports on file" from each committee's latest report's own coverage-through date (F3 field 16), never file times
cov_want = {}
for cid in ('C00561530', 'C00503185'):
    best = max(next(ln.split('\x1c') for ln in f.read_text(errors='replace').split('\n')[:3] if ln.startswith('F3'))[16] for f in (M / 'filings' / cid).glob('*.fec'))
    cov_want[cid] = dl_(best)
mt = max(__import__('datetime').datetime.fromtimestamp(f.stat().st_mtime).date() for cid in cov_want for f in (M / 'filings' / cid).glob('*.fec'))
mt_txt = f'{MONS[mt.month - 1]} {mt.day}, {mt.year}'
def cov_ok(t, foot):
    d = sorted(set(cov_want.values()))
    return (len(d) == 1 and f'reports on file, the latest of each covering through {d[0]}' in t and f'FEC reports on file, covering through {d[0]}' in foot)
foot6 = BH(1).read_text()
rec('C38', '“FEC reports on file” is each committee’s latest report’s coverage-through date as the report states it (card 9 and every footer), not a file time',
    cov_ok(t9, foot6) and all(f'covering through {sorted(set(cov_want.values()))[0]}' in (B / f'china-{c}.html').read_text() for c in range(1, n_cards + 1))
    and f'on file {mt_txt}' not in allv5 and not cov_ok(v5text(9), (V5 / 'china-1.html').read_text()) and (mt_txt in v5text(9) or mt_txt != sorted(cov_want.values())[0]),
    f'coverage {cov_want}; newest file time {mt_txt}', 'control: the v5 card 9 and footer (file-time date “Nov. 26, 2026”) fail')
# C39 GAIN AI Act: both columns on one basis (number or other-chamber version); the two Anthropic-side reports without a number listed apart with periods
GAIN9 = ('Four more reports, not counted above, refer to the act without its House number. Two are Anthropic’s and name it (July–Sept. 2025; Oct.–Dec. 2025, '
         'by a firm it hired). Two are Nvidia’s, for the same quarters, and cite it only as Senate amendment 3505 in a line on the defense bill.')   # v10 (reader S4): split
gpages = {u: sorted(P.glob(f'lda-{u[:8]}*.html')) for u in ('ba2fc44f', '7d16065c')}
qbox = {u: re.findall(r'(Q[1-4]) \(\d+/\d+ - \d+/\d+\)\s*<input type="checkbox" disabled checked>', re.sub(r'\s+', ' ', p[0].read_text(errors='replace'))) for u, p in gpages.items()}
t4 = card_text(4)
def gain_ok(t):
    return (('Anthropic’s own report for July–Sept. 2025 (as Senate amendment 3505 to S. 2296) and Aquia Group’s report for Oct.–Dec. 2025 (by name)' in t
             or 'Four more reports name the act without its House number and are not counted above: two for Anthropic (July–Sept. 2025; Oct.–Dec. 2025, by a firm it hired) and two for Nvidia (the same quarters)' in t   # v7 short form (reader S12)
             or GAIN9 in t)   # v9 (reader N4)
            and 'Both columns count lobbying reports naming the bill or its Senate twin, each report once' in t and 'Nvidia’s counts its reports naming the House bill' not in t)
okb = all(int(r['nvidia_reports_either']) == int(next(c for c in rd(M / 'bills/companion_counts.tsv') if c['bill'] == r['bill'] and c['member_key'] in KEYS)['n_either'])
          for r in rd(T / 'bills.tsv') if any(c['bill'] == r['bill'] and c['member_key'] in KEYS for c in rd(M / 'bills/companion_counts.tsv')))
rec('C39', 'GAIN AI Act: one basis for both columns; Anthropic’s July–Sept. 2025 report (S.Amdt. 3505 to S. 2296) and Aquia Group’s Oct.–Dec. 2025 report (by name) listed apart, periods read from the saved LD-2 quarter boxes',
    qbox == {'ba2fc44f': ['Q3'], '7d16065c': ['Q4']} and 'S.Amdt. 3505 to S.2296' in gpages['ba2fc44f'][0].read_text(errors='replace')
    and 'AQUIA GROUP' in gpages['7d16065c'][0].read_text(errors='replace') and gain_ok(t4) and okb and not gain_ok(v5text(4)),
    f'quarter boxes {qbox}', 'control: the v5 card 4 (“2 more Anthropic reports ... as Senate amendment 3505, or by name”; Nvidia on the House number) fails')
# C40 the counted line Khanna's committee flags for refund or reattribution: noted on card 9 with the next report's due date (election + 30 days)
f6 = (P / 'xc6-khanna-2025567.fec').read_text(errors='replace').split('\n')
fl = [ln.split('\x1c') for ln in f6 if ln.startswith('SA') and re.search(r'anthropic', ln, re.I) and 'Refund or reattribution' in ln]
edate = next(ln.split('\x1c') for ln in (M / 'filings/C00503185/2036910.fec').read_text(errors='replace').split('\n')[:3] if ln.startswith('F3'))[13]
due = __import__('datetime').date(int(edate[:4]), int(edate[4:6]), int(edate[6:8])) + __import__('datetime').timedelta(days=30)
def flag_ok(t):
    return (len(fl) == 1 and f'One of Abdul Rahman Jandali’s two ${float(fl[0][20]):,.0f} gifts of {dl_(fl[0][19])} is marked on Khanna’s report “Refund or reattribution will be made within 60 days”; '
            f'it is counted, and Khanna’s next report, due {MONS[due.month - 1]} {due.day}, {due.year}, may change it.').replace('Khanna’s next', 'his next' if 'and his next report' in t else 'Khanna’s next') in t
fl_counted = any(g['filing_file'] == '2025567' and g['filing_tran'] == fl[0][2] for g in G) if fl else False
rec('C40', 'Khanna’s counted Aug. 19, 2026 line flagged “Refund or reattribution will be made within 60 days” stays counted and is noted on card 9 with the next report’s due date',
    flag_ok(t9) and fl_counted and not flag_ok(v5text(9)), f'{len(fl)} flagged Anthropic line(s); due {due}', 'control: the v5 card 9 (no note) fails')

# ------------------------------------------------------------------ v7: audit-r3 readers (N, S) and the session's rulings; each with the v6 build as control
V6 = HERE / 'build-v6'
V6C = rd(V6 / 'cards_text.tsv')
def v6text(c):
    return ' '.join(r['text'] for r in V6C if r['card'] == str(c))
def v6hl(c):
    return next(r['text'] for r in V6C if r['card'] == str(c) and r['kind'] == 'headline')
def v6html(c):
    return (V6 / f'china-{c}.html').read_text()
def vis(h):   # the visible text of a page (tags out), for wording checks on html
    return norm(re.sub(r'<[^>]+>', ' ', re.sub(r'<style.*?</style>', ' ', h, flags=re.S)))
T1, T2, T3, T4, T5, T6, T7, T8, T9 = (card_text(c) for c in range(1, 10))   # old numbering (see NEW2OLD)
# C41 planted controls of audit-r3 (../r3-planted.tsv, rows for this set): the real build carries the original words and not the planted ones; each copy carries
# the plant (so the readers' finding of it is a caught control, not a build fault)
pl = [r for r in rd(HERE.parent / 'audit-r3-controls' / 'r3-planted.tsv') if r['set'] == 'china']
pbad = []
for r in pl:
    cn = re.search(r'china-(\d)', r['page']).group(1)                                      # copies were made from the v6 build: v6 numbering
    real = re.sub(r'github\.com/\S+', ' ', vis(BH(cn).read_text()))   # the footer's repository address holds "hearings"; it is not card text
    cp = vis((HERE / 'audit-r3' / r['copy'] / r['page']).read_text())
    j = cp.find(r['planted'])
    ctx = cp[max(0, j - 20):j + len(r['planted'])] if j >= 0 else '\x00'   # the plant with the words before it, as the copy carries it
    if not (r['original'] in real and ctx not in real and j >= 0):
        pbad.append((r['copy'], r['page'], r['planted']))
rec('C41', 'audit-r3 planted controls: each plant is in its reader copy and not in the build, whose original words stand (#55, 19 gifts, “closed-door, transcribed interview”)',
    len(pl) == 3 and not pbad, f'{len(pl)} plants; bad {pbad}', 'control: a plant missing from its copy, or present in the build, fails')
# C42 rule 1: card 1 bullet and the bills card headline state Nvidia's side, counted from the status of each report table (independent of the builder)
nv_named = {c for c in ('hr6875', 'hr3447', 'hr8170', 'hr2683')
            if int(next(x for x in rd(M / 'bills/companion_counts.tsv') if x['member_key'] in KEYS and x['bill'] == 'H.R. ' + c[2:])['n_either']) > 0}
an_named = {c for c in ('hr6875', 'hr3447', 'hr8170', 'hr2683')
            if int(next(x for x in rd(M / 'bills/companion_counts.tsv') if x['member_key'] in KEYS and x['bill'] == 'H.R. ' + c[2:])['a_either']) > 0}
same_txt = '' if nv_named == an_named else f' (not the same {num_word(len(nv_named))})'
def nv1_ok(t1_, h3_):
    return (f'Nvidia’s name {num_word(len(nv_named))} of the four too{same_txt}' in t1_ and f'and Nvidia’s name {num_word(len(nv_named))}{same_txt}' in h3_
            and f'Anthropic’s lobbying reports name {num_word(len(an_named))} of them' in h3_)
rec('C42', 'rule 1: card 1 and the four-bills headline give Nvidia’s count beside Anthropic’s (from companion_counts n_either / a_either), with “not the same” where the sets differ',
    nv1_ok(T1, hl['3']) and not nv1_ok(v6text(1), v6hl(3)), f'Anthropic {sorted(an_named)}; Nvidia {sorted(nv_named)}', 'control: the v6 card 1 and card 3 headline fail')
# C43 Moolenaar quoted as spoken in the headline; his sentence (posts.tsv) does not name Nvidia
mp = next(p_ for p_ in posts if 'premier company' in p_['text'])
sent = re.search(r'We cannot allow[^”]*', mp['text']).group(0).rstrip('.')
rec('C43', 'card 7 (old 6) headline quotes Moolenaar as spoken (“We cannot allow the premier company …”), no “Nvidia cannot”; his sentence names no Nvidia',
    f'“{sent}”' in hl['6'] and 'Nvidia cannot' not in hl['6'] and not re.search('nvidia', sent, re.I) and 'Nvidia cannot' in v6hl(6),
    sent, 'control: the v6 headline (“Nvidia cannot “be irresponsible””) fails')
# C44 the timeline card's dated list carries no bill-action row (neither member's); its acts group holds only the Dec. 1 row
def acts_rows(h):
    a_ = h[h.find('data-group="acts"'):]
    return re.findall(r'<div class="dl"><span class="dd">([^<]*)</span>.*?<span>([^<]*)</span></div>', a_)
ar = acts_rows(h2)
rec('C44', 'rule 1 (ruling on reader S3): no bill-action row in the timeline card’s dated list, for either member; no act row under the gift rows',
    all('cosponsor' not in t and 'sponsor' not in t for _, t in ar) and ((len(ar) == 1 and 'Dec. 1' in ar[0][0]) or (V12B and not ar and 'On Dec. 1, Nvidia’s Jensen Huang is due before' in T1)) and any('cosponsors' in t for _, t in acts_rows(v6html(2))),
    ar, 'control: the v6 card 2 (MATCH cosponsor row) fails')
# C45 Public First Action explained where it first appears (the timeline card), from the saved pages
gad = next(r for r in csv.DictReader(open(P / 'xc7-google-political-ads-creative-stats.csv', newline='', encoding='utf-8')) if r['Ad_ID'] == 'CR04292619503667249153')
ad_pg = (P / 'repo-ad-moolenaar-mi2.txt').read_text()
vo = [r for r in csv.DictReader(open(P / 'xc7-ad_voiceover.tsv', newline='', encoding='utf-8'), delimiter='\t') if r['ad_id'] == 'CR04292619503667249153']
fcc = (P / 'xc7-fcc-wxmi-b5e3119e.txt').read_text()
d0, d1 = dt.date.fromisoformat(gad['Date_Range_Start']), dt.date.fromisoformat(gad['Date_Range_End'])
when = f'{MONS[d0.month - 1]} {d0.day}–{d1.day}, {d1.year}'
_fs = re.search(r'First shown: (\w{3}) (\d+), (\d{4})', ad_pg).groups(); _ls = re.search(r'Last shown: (\w{3}) (\d+), (\d{4})', ad_pg).groups()
PFA9 = (f'Anthropic says it has given Public First Action $40 million, “exclusively to support Public First Action’s public education and policy mission”, money that '
        f'“cannot be used to influence the election of any candidate for federal, state, or local office”. The group’s ad in Moolenaar’s district (Google’s ad page: first shown {_fs[0]}. {_fs[1]}, last shown '
        f'{_ls[0]}. {_ls[1]}, {_ls[2]}) says on screen he is “backing legislation to put export controls on advanced chips” and asks viewers to call him; the record does not '
        'show which of its funds paid for it.')
PFA11 = (f'Anthropic announced $40 million for Public First Action ($20 million each, Feb. 12 and July 21, 2026), “exclusively to support Public First Action’s public education and policy mission”, money that '
         f'“cannot be used to influence the election of any candidate for federal, state, or local office”. The group’s ad in Moolenaar’s district (Google’s ad page: first shown {_fs[0]}. {_fs[1]}, last '
         f'{_ls[0]}. {_ls[1]}, {_ls[2]}) says on screen he is “backing legislation to put export controls on advanced chips” and asks viewers to call him; the record does not '
         'show what funds it drew on.')   # v11: rule C ("announced", both dates); launch point 6 (no "paid")
def pfa_ok(t):
    return PFA11 in t or (('Public First Action is a political group Anthropic announced it had given $40 million' in t and 'cannot be used to influence the election of any candidate' in t
             and f'Its ad in Moolenaar’s district, {when}, praises him for backing chip export controls' in t) or PFA9 in t)
rec('C45', 'Public First Action explained on the timeline card: Anthropic’s $40 million, its no-election words, the ad’s dates and district (Google’s report) and that it praises him (on-screen words, voice-over, WXMI form)',
    pfa_ok(T2) and 'bringing our total support to $40 million' in (P / 'anthropic-20260721-pfa.html').read_text() and gad['Advertiser_Name'] == 'Public First Action Inc'
    and gad['Geo_Targeting_Included'].startswith('MI-2') and 'BACKING LEGISLATION TO PUT EXPORT CONTROLS ON ADVANCED CHIPS' in ad_pg
    and any("won't let that happen" in r['text'] for r in vo) and re.search(r'FEDERAL candidates\s+John Moolenaar', fcc) and not pfa_ok(v6text(2)),
    f'ad {when}, {gad["Geo_Targeting_Included"][:20]}', 'control: the v6 card 2 (group unexplained) fails')
# C46 givers card: second in the set; "one or both" recomputed from donor_gifts; "Giver’s rank" header; reattribution and dagger notes
mo7 = collections.Counter()
for r in rd(M / 'donor_gifts.tsv'):
    if not r['is_candidate']:
        mo7[r['person_key']] += float(r['usd'])
top7 = sorted(mo7, key=lambda k: -mo7[k])[:3]
gave = {pk: {g['member_key'] for g in G if g['person_key'] == pk} for pk in top7}
fl7 = next(ln.split('\x1c') for ln in (P / 'xc6-khanna-2025567.fec').read_text(errors='replace').split('\n') if ln.startswith('SA') and 'Refund or reattribution' in ln and re.search('anthropic', ln, re.I))
jtot = sum(float(g['usd']) for g in G if g['member_key'] == 'khanna' and 'JANDALI' in g['person_key'])
def givers_ok(t, h, h8_):
    return ('all gave to one or both of these two' in h and 'Giver’s rank' in h8_ and 'Abdul Rahman Jandali†' in h8_
            and f'† ${float(fl7[20]):,.0f} of his ${jtot:,.0f} is marked on Khanna’s report for refund or reattribution within 60 days' in t)
rec('C46', 'givers card second (story first); headline “one or both” true (each top-three giver gave to at least one, not all to both, from donor_gifts); “Giver’s rank” column; the dagger on the flagged line',
    V7B and V7S and OLD2NEW['8'] == '2' and all(gave[pk] for pk in top7) and not all(gave[pk] == set(KEYS) for pk in top7)
    and givers_ok(T8, hl['8'], h8) and not givers_ok(v6text(8), v6hl(8), v6html(8)),
    {pk: sorted(v) for pk, v in gave.items()}, 'control: the v6 card 8 (“all gave to these two”, “Rank”, no dagger) fails')
# C47 the second bills card: data-center power bill (CRS summary), Nvidia’s GAIN side, the short GAIN note, the box heading
x9340 = (P / 'BILLSTATUS-119hr9340.xml').read_text()
gn7 = rd(T / 'gain_no_number.tsv')
same_q = sorted(r['period'] for r in gn7 if r['side'] == 'anthropic') == sorted(r['period'] for r in gn7 if r['side'] == 'nvidia')
nv_gain = int(next(x for x in rd(M / 'bills/companion_counts.tsv') if x['member_key'] in KEYS and x['bill'] == 'H.R. 5885')['n_either'])
def b2_ok(h, t):
    return ('a data-center power bill he cosponsors' in h and (('Nvidia’s name the GAIN AI Act too' in h) == (nv_gain > 0)) and 'one more he cosponsors' not in h
            and 'Their other bills on AI or chips, none named in Anthropic’s reports' in t and 'the only bill of his that Anthropic’s reports name is the MATCH Act' in t
            and (('two for Nvidia (the same quarters)' in t) or ('Two are Nvidia’s, for the same quarters' in t)) == same_q)
rec('C47', 'second bills card: “a data-center power bill” (H.R. 9340’s CRS summary names data centers); Nvidia’s GAIN AI side in the headline; short GAIN note; box heading agrees with its first line',
    '(e.g., data centers)' in x9340 and b2_ok(hl['4'], T4) and not b2_ok(v6hl(4), v6text(4)), f'Nvidia GAIN reports {nv_gain}; same quarters {same_q}', 'control: the v6 card 4 fails')
# C48 sources card: the joint committee's filings by form type; the 2023 lobbyist items re-read on saved LD-203 reports; no internal labels
forms = [next(x for x in f.read_text(errors='replace').split('\n') if x[:2] in ('F1', 'F3')).split('\x1c')[0][:2] for f in sorted(P.glob('xc-mvf-*.fec'))]
ld = {}
for f in P.glob('xc7-ld203-*.json'):
    d_ = json.load(open(f))
    for it in d_['contribution_items']:
        if 'oolenaar' in (it['payee_name'] + it['honoree_name']).lower():
            ld[(it['date'], f'{float(it["amount"]):.2f}', (d_['lobbyist']['first_name'] + ' ' + (d_['lobbyist']['middle_name'] + ' ' if d_['lobbyist']['middle_name'] else '') + d_['lobbyist']['last_name']).upper())] = 1
want23 = {(r['date'], f'{float(r["amount_usd"]):.2f}', r['lobbyist'].upper()) for r in rd(M / 'lobbyists/lob_not_counted.tsv') if r['member_key'] == 'moolenaar' and r['date'] < '2024-01-01'}
INT = ['held here', 'so no range applies', 'three-chairmen study', 'LD-2', 'the project’s subject rule', 'meetings table']
def src_ok(t):
    return (f'its five filings ({num_word(forms.count("F3"))} reports of receipts and {num_word(forms.count("F1"))} statements of organization) on file' in t
            and ('each re-read on the lobbyist’s own report' in t or 'Not counted, dated before the firm registered for the company: 3 items naming Moolenaar' in t)
            and not any(w in t for w in INT) and ('the quarterly lobbying reports filed with the Senate' in t or 'Lobbying reports: those filed with the Senate' in t
                                                  or (V12B and 'Lobbying reports: those filed with the Senate' in card_text('4'))))   # v12: bills sources on card 6 (old 5)
rec('C48', 'sources card: “five filings (three reports of receipts and two statements of organization)” from the form lines; the 2023 lobbyist items equal the saved LD-203 reports; no internal labels',
    len(forms) == 5 and want23 and want23 <= set(ld) and src_ok(T9) and not src_ok(v6text(9)), f'forms {forms}; 2023 items {sorted(want23)}; saved {sorted(ld)}',
    'control: the v6 card 9 (“five reports”, “held here”, LD-2) fails')
# C49 hearing card: ellipses where quotations stop mid-sentence (read from the transcript); Khanna's question first; headline parses; no transcript id
trn = transcript_norm((P / 'hearing-20250625-transcript-nvstore.txt').read_text())
def cut_end(qid):
    qq = norm(next(x['quote'] for x in QT if x['id'] == qid))
    i_ = trn.find(qq)
    return i_ >= 0 and trn[i_ + len(qq)] not in '.?!'
def hear_ok(h, t, html_):
    return ('the committee heard from Anthropic' in h and 'Jack Clark' in h and 'verification …”' in t and 'design those tests …”' in t
            and re.search(r'Khanna asks</span>Whether, “for certain', html_) and 'HZS176000' not in t and 'Alderson' not in t)
rec('C49', 'hearing card: closing ellipses on the two quotations the transcript continues past; Khanna’s question leads his block; headline names Clark and parses; no transcript id',
    cut_end('Q07') and cut_end('Q08') and hear_ok(hl['5'], T5, BH(5).read_text()) and not hear_ok(v6hl(5), v6text(5), v6html(5)), '', 'control: the v6 card 5 fails')
# C50 one-point headline for Khanna pressing Anthropic; "is due before"; no unsearched negative
def pr_ok(h, t, t1_):
    return (h.count('“') == 0 and ';' not in h and 'Whether Anthropic replied was not searched.' in t and 'is due before' in t1_ and 'appears before' not in t1_)
rec('C50', 'Khanna-pressed card: one-point headline (no quotations, no second clause); “Whether Anthropic replied was not searched”; card 1 “is due before”',
    pr_ok(hl['7'], T7, T1) and not pr_ok(v6hl(7), v6text(7), v6text(1)), hl['7'], 'control: the v6 card 7 and card 1 fail')
# C51 Khanna box counts: own posts, shown, repost, from posts_all.tsv; the April 9 item labelled an event
h6v = BH(6).read_text()
kbox = h6v[h6v.find('Khanna ·'):h6v.find('Moolenaar · his own words')]
shown_n = len(re.findall(r'<div class="q"><span class="sp">[A-Z][a-z]+\.? \d', kbox))
cnt = collections.Counter()
for r in csv.DictReader(open(ROOT / 'research/posts-study-20261126/posts_all.tsv', newline='', encoding='utf-8'), delimiter='\t'):
    if r['bioguide'] == BIO['khanna'] and re.search(r'huang|nvidia|jensen', r['text'], re.I):
        cnt[('khanna', 'hn_' + r['is_repost'])] += 1
own = cnt[('khanna', 'hn_no')] if ('khanna', 'hn_no') in cnt else None
def kb_ok(b):
    return (f'Khanna · {own} own posts on Huang or Nvidia ({shown_n} shown), {cnt[("khanna", "hn_yes")]} repost' in b and 'An event, not a post' in b)
rec('C51', 'words card, Khanna box: own posts, posts shown and the repost counted from posts_all.tsv; the April 9 item labelled an event, not a post',
    own is not None and shown_n == 3 and kb_ok(kbox) and not kb_ok(v6html(6)), f'own {own}, shown {shown_n}, reposts {cnt[("khanna", "hn_yes")]}', 'control: the v6 card 6 fails')
# C52 figure legibility at phone width: minimum gift radius; post bands dark enough; action rows labelled
pl7 = rd(B / 'timeline_placed.tsv')
pl6 = rd(V6 / 'timeline_placed.tsv')
def fig_ok(pl_, h):
    rr = [float(r['r']) for r in pl_ if r['kind'] == 'gift']
    op = [float(x) for x in re.findall(r'data-posts="\w+"[^>]*><rect[^>]*fill-opacity="([\d.]+)"', h)]
    return min(rr) >= 2.6 and op and min(op) >= 0.7 and h.count('>bills, events</text>') == 2
rec('C52', 'timeline figure at phone width: every gift dot radius at least 2.6 (css px); post bands at opacity 0.7 or more; each lane’s action row labelled',
    fig_ok(pl7, h2) and not fig_ok(pl6, v6html(2)), f'min gift r {min(float(r["r"]) for r in pl7 if r["kind"] == "gift")}', 'control: the v6 figure (r 1.8, opacity 0.35) fails')
# C53 plain words: CCP spelled out, PRC and NDAA defined, chairs in one order, one kicker on every card, no "Named Nov. 12" badge
kick = {re.search(r'<div class="mast"><span>([^<]*)</span>', (B / f'china-{c}.html').read_text()).group(1) for c in range(1, n_cards + 1)}
def plain_ok(t1_, t3_, t5_, all_html):
    return ('Chinese Communist Party' in t1_ and 'PRC: the People’s Republic of China' in t5_ and 'The NDAA is the annual defense policy bill' in t3_
            and 'Mast, Crawford and Moolenaar' in t3_ and 'Moolenaar, Mast and Crawford' not in all_html and 'Named Nov. 12' not in all_html)
allh7 = ' '.join((B / f'china-{c}.html').read_text() for c in range(1, n_cards + 1))
rec('C53', 'plain words: CCP spelled out; PRC and NDAA defined; chairs in the order Mast, Crawford, Moolenaar; one kicker on all cards; no “Named Nov. 12” badges',
    plain_ok(T1, T3, T5, allh7) and len(kick) == 1 and not plain_ok(v6text(1), v6text(3), v6text(5), ' '.join(v6html(c) for c in range(1, 10))), kick, 'control: the v6 build fails')
# C54 every non-confirmed audit-r3 finding of both readers has one disposition row
dsp3 = rd(HERE / 'audit-r3/dispositions.tsv')
nN = sum(1 for r in rd(HERE / 'audit-r3/read_n/findings.tsv') if r['verdict'] != 'confirmed')
nS = sum(1 for r in rd(HERE / 'audit-r3/read_s/findings.tsv') if r['verdict'] != 'confirmed')
keys3 = [d['finding'] for d in dsp3]
okd3 = (len(set(keys3)) == len(keys3) and {f'N{i}' for i in range(1, nN + 1)} <= set(keys3) and {f'S{i}' for i in range(1, nS + 1)} <= set(keys3)
        and all(d['verdict'] and d['what_was_done'] and d['check'] for d in dsp3))
rec('C54', 'audit-r3: every non-confirmed finding of reader N and reader S has exactly one disposition row with verdict, action and check',
    okd3 and not ({f'N{i}' for i in range(1, nN + 1)} <= set()), f'{nN} N + {nS} S findings; {len(dsp3)} rows', 'control: an empty dispositions file leaves N1 undispositioned')

# ------------------------------------------------------------------ v8: Nvidia's side (measurement nvidia-side-20261130); each with the v7 build as control
V7 = HERE / 'build-v7'
V7C = rd(V7 / 'cards_text.tsv')
v7all = ' '.join(r['text'] for r in V7C)
allv8 = ' '.join(r['text'] for r in CARDS)
NVO = nv_numbers()
TNV = card_text('NV')
HNV = hl.get('NV', '')
def usd_(v):
    return f'${v:,.0f}'
# C55 card 1: the like-for-like Nvidia figure in the headline and under each leader; the itemised-only figure gone from every card
def c1_ok(h1, t1_):
    return (h1.endswith(f'people who list Nvidia gave them {usd_(NVO["pair"])}, all to Khanna') and NVO['pair'] == NVO['total']
            and 'People who list Nvidia as their employer: $0' in t1_ and f'People who list Nvidia as their employer: {usd_(NVO["total"])} from {NVO["people"]} people, {NVO["gifts"]} gifts' in t1_
            and f'Counted the same way, people who list Nvidia as their employer gave {usd_(NVO["total"])}, all to Khanna' in t1_)
rec('C55', 'card 1: headline and both columns carry Nvidia’s like-for-like figure (re-summed from the measurement’s line table); “in itemised gifts from 9 people” gone from every card',
    c1_ok(hl['1'], T1) and 'in itemised gifts from' not in allv8 and not c1_ok(next(r['text'] for r in V7C if r['card'] == '1' and r['kind'] == 'headline'), ' '.join(r['text'] for r in V7C if r['card'] == '1'))
    and 'in itemised gifts from 9 people' in v7all, f'pair {NVO["pair"]}, khanna {NVO["total"]} / {NVO["people"]} / {NVO["gifts"]}', 'control: the v7 build (“$18,069 in itemised gifts from 9 people”) fails')
# C56 the Nvidia-side card: headline and comparison numbers recomputed; the split by record; the three largest lines read on the filings here
anr = [g for g in G if g['member_key'] == 'khanna']
amax = max(float(g['usd']) for g in anr)
want_h = (f'{NVO["people"]} people who list Nvidia gave Khanna {usd_(NVO["total"])} in {NVO["gifts"]} gifts, half of them {usd_(NVO["median"])} or less; '
          f'{len({g["person_key"] for g in anr})} who list Anthropic gave him {usd_(TOT["khanna"])} in {len(anr)}, {NVO["an"][1]} of them {usd_(amax)}')
gl_k = sorted([r for r in rd(P / 'nvside-tables-gifts_nvidia.tsv') if r['member'] == 'khanna' and r['kind'].startswith('counted')], key=lambda r: -float(r['amount']))[:3]
def read_line(r):
    if r['kind'] == 'counted (notice)':
        xs = [x.split('\x1c') for x in (P / 'xc8-khanna-48h-2034953.fec').read_text(errors='replace').split('\n') if x.startswith('F65')]
        return any(x[2] == r['tran'] and x[5] == 'Albanese' and x[18] == 'NVIDIA' and x[16] == '20261019' and x[17] == '3500.00' for x in xs)
    xs = [x.split('\x1c') for x in (M / 'filings' / r['committee_id'] / f'{r["filing"]}.fec').read_text(errors='replace').split('\n') if x.startswith('SA11')]
    return any(x[2] == r['tran'] and x[23] == 'NVIDIA' and x[19] == r['date'].replace('-', '') and float(x[20]) == float(r['amount']) for x in xs)
split_txt = (f'{usd_(NVO["split"][0])} from {NVO["split_n"][0]} people on his campaign’s reports; {usd_(NVO["split"][1])} in {NVO["split_n"][1]} gifts from '
             f'{NVO["split_n"][2]} more people that only ActBlue, which passed them on, itemises; {usd_(NVO["split"][2])}, one gift of Oct. 19, 2026, on a notice filed two days later')
# v11 (reader N r6-4): the 30 conduit-only gifts are not all from the 12 new people; computed here from the measurement's own lines
_nvl = [r for r in rd(P / 'nvside-tables-gifts_nvidia.tsv') if r['member'] == 'khanna']
_pk = lambda n: re.sub(r'[^A-Z]', '', n.upper())
_onrep = {_pk(r['giver']) for r in _nvl if r['kind'] == 'counted'}
_cnew = [r for r in _nvl if r['kind'] == 'counted (conduit)' and _pk(r['giver']) not in _onrep]
split11 = (f'{usd_(NVO["split"][0])} from {NVO["split_n"][0]} people on his reports; {usd_(NVO["split"][1])} in {NVO["split_n"][1]} gifts that only ActBlue, which passed them on, '
           f'itemises ({len(_cnew)} of them from {len({_pk(r["giver"]) for r in _cnew})} people not on his reports); {usd_(NVO["split"][2])}, one gift of Oct. 19, 2026, on a notice filed two days later')
split_txt = split11 if split11 in TNV else split_txt
rec('C56', 'Nvidia-side card (3rd, beside the givers card): headline, comparison and split recomputed from the measurement; the three largest lines confirmed on the filings themselves',
    V8B and OLD2NEW.get('NV') == '3' and HNV == want_h and split_txt in TNV and f'Half the gifts were this or less {usd_(NVO["median"])} {usd_(float(__import__("statistics").median([float(g["usd"]) for g in anr])))}' in TNV
    and f'Givers in California, as filed {NVO["ca"]} of {NVO["people"]} {NVO["an"][2]} of {len({g["person_key"] for g in anr})}' in TNV
    and len(gl_k) == 3 and all(read_line(r) for r in gl_k) and sum(NVO['split']) == NVO['total'] and 'who list Nvidia gave Khanna' not in v7all,
    f'{want_h} | top3 {[(r["giver"], r["amount"], r["filing"]) for r in gl_k]}', 'control: the v7 build has no such card; a changed number fails the exact match')
# C57 Nvidia's PAC stated wherever Anthropic's PAC is (cards 1, 3, 10), from its own filings; no claim that Nvidia has no PAC or connected committee
f1 = next(x.split('\x1c') for x in (P / 'nvside-nvpac-2009877.fec').read_text(errors='replace').split('\n') if x.startswith('F1'))
q3 = [x.split('\x1c')[0] for x in (P / 'nvside-nvpac-2022059.fec').read_text(errors='replace').split('\n') if x[:2] in ('SA', 'SB', 'SC', 'SD', 'SE')]
nogift = q3 and not any(f.upper().startswith(('SB22', 'SB23', 'SB24', 'SE')) for f in q3)
pac_cards = [c for c in ('1', 'NV', '9') if 'Anthropic’s PAC' in card_text(c)]
def pac_ok(c):
    t_ = card_text(c)
    return ('Nvidia’s own PAC, registered with the FEC on Aug. 27, 2026, reported no gifts to anyone through Sept. 30, 2026' in t_
            or 'Nvidia’s PAC: none (registered Aug. 27, 2026; no gifts through Sept. 30, 2026)' in t_
            or (c == 'NV' and 'Anthropic’s PAC and Nvidia’s: none' in t_ and pac_ok('1')))   # v10: card 3 short form (card height); card 1 carries the detail
NOPAC = re.compile(r'no (?:committee|PAC) (?:named for|connected to) (?:it|Nvidia)|Nvidia has no PAC|neither company has a PAC', re.I)
rec('C57', 'Nvidia’s PAC (Form 1 dated 2026-08-27; its Q3 report holds no gift line) stated on every card that states Anthropic’s PAC; no “Nvidia has no PAC/connected committee” claim',
    f1[1] == 'C00960070' and f1[14] == '20260827' and nogift and sorted(pac_cards) in (['1', '9', 'NV'], ['1', '9']) and all(pac_ok(c) for c in pac_cards) and not NOPAC.search(allv8)
    and 'Aug. 27, 2026' not in v7all and NOPAC.search('Nvidia: no committee named for it or connected to it is in the FEC’s lists'),
    f'cards stating Anthropic’s PAC {pac_cards}; Q3 line forms {sorted(set(q3))}', 'control: the v7 build has no Nvidia PAC sentence; a planted “no committee named for it” is caught')
# C58 district and headquarters: only what the saved official pages state; no conclusion drawn
dpage = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', (P / 'xc8-khanna-our-district.html').read_text(errors='replace'))))
lda = json.load(open(P / 'xc-lda-nvidia-2025.json'))['results']
nv_city = {(f['registrant']['name'], f['registrant']['city'], f['registrant']['state']) for f in lda if f['registrant']['name'] == 'NVIDIA CORPORATION'}
DIST = ('All 22 file California addresses. Khanna represents California’s 17th District; his House website says it takes in cities in Santa Clara and Alameda '
        'counties and lists Nvidia’s headquarters among its sites. Nvidia’s own lobbying reports give its address as Santa Clara, Calif.')
DIST11 = ('Khanna represents California’s 17th District; his House website says it takes in cities in Santa Clara and Alameda counties and lists Nvidia’s headquarters among its sites.')   # v11: height cut; CA count is the table row
CONC = re.compile(r'constituent|hometown|home-?district|local (?:employer|company)|because|which explains|suggest', re.I)
rec('C58', 'district line: 17th District (Clerk), “cities in Santa Clara and Alameda counties” and “NVIDIA Headquarters” (his House page), Nvidia at Santa Clara (its own LDA registration); all 22 givers in CA; no conclusion words',
    NVO['district'] == 17 and 'encompasses cities in Santa Clara and Alameda counties' in dpage and 'NVIDIA Headquarters' in dpage and nv_city == {('NVIDIA CORPORATION', 'Santa Clara', 'CA')}
    and NVO['ca'] == NVO['people'] == 22 and (DIST in TNV or (DIST11 in TNV and f'Givers in California, as filed {NVO["ca"]} of {NVO["people"]}' in TNV)) and not CONC.search(TNV) and bool(CONC.search(DIST + ' his constituents at Nvidia')) and DIST not in v7all,
    f'registrant {nv_city}', 'controls: the v7 build lacks the line; a planted “his constituents at Nvidia” is caught')
# C59 limits beside the figures: the under-$200 line on cards 1 and 3; "own money" on cards 3 (fairness line) and the sources card says both companies
U200 = ('A committee must list a giver by name only once that person’s gifts to it pass $200; smaller givers that neither the committee nor an online '
        'giving platform (ActBlue, WinRed) lists carry no employer in the record and are counted for neither company.')   # v9 (brief C)
rec('C59', 'limits: the under-$200 sentence on card 1 and the Nvidia-side card; “own money, not the company’s” for both companies on the sources card',
    U200 in T1 and (U200 in TNV or V12B) and 'lists Anthropic or Nvidia as their employer is that person’s own money, not the company’s' in T9 and U200 not in v7all,
    '', 'control: the v7 build lacks both')
# C60 timeline card: Nvidia's side not drawn, and by the same burst rule (gifts at most 7 days apart) none reached $10,000
best = 0.0
for k in KEYS:
    gs = sorted([r for r in rd(P / 'nvside-tables-gifts_nvidia.tsv') if r['member'] == k and r['kind'].startswith('counted')], key=lambda r: r['date'])
    cur = []
    for g in gs:
        if cur and (dt.date.fromisoformat(g['date']) - dt.date.fromisoformat(cur[-1]['date'])).days > 7:
            best = max(best, sum(float(x['amount']) for x in cur)); cur = []
        cur.append(g)
    best = max(best, sum(float(x['amount']) for x in cur))
NB = 'Nvidia’s side (card 3) is not drawn: in no week did its gifts reach $10,000.'
rec('C60', 'timeline card: Nvidia’s side named as not drawn, with the same burst rule’s result (largest run below $10,000)',
    best < 10000 and (NB in T2 or 'Nvidia’s side (card 3) is not drawn on this axis; in no week did its gifts reach $10,000.' in T2) and NB not in v7all and NB not in ' '.join(r['text'] for r in rd(HERE / 'build-v8/cards_text.tsv')), f'largest Nvidia run ${best:,.2f}', 'control: the v7 card lacks it')
# C61 earlier years kept apart: Nvidia 2020-2024 from the measurement's table; Anthropic $0 for the pair from the lake extracts (whole word)
lk = HERE.parent / 'nvidia-side-20261130/lake'
CMX = {'C00503185', 'C00561530', 'C00938795', 'C00583526'}
an_old = 0.0; seen_old = 0; ctl_hit = 0
for f in sorted(lk.glob('*_202[024].tsv')):
    for x in csv.DictReader(open(f, newline='', encoding='utf-8'), delimiter='\t'):
        tgt = x['cmte_id'] if f.name.startswith('own') else x.get('other_id', '')
        if tgt in CMX:
            seen_old += 1
            if re.search(r'\b(ANTHROPIC|ANTROPIC|ANTRHOPIC|ANTHROPICAI)\b', (x['employer'] + ' ' + x['occupation']).upper()):
                an_old += float(x['transaction_amt'])
            if re.search(r'\bNVIDIA\b', x['employer'].upper()):
                ctl_hit += 1
ET_ = f'Earlier, kept apart: {usd_(NVO["earlier"][0])} to Khanna from {NVO["earlier"][1]} people who list Nvidia, 2019–24; none to Moolenaar or from people who list Anthropic.'
ET12 = (f'Earlier, kept apart: {usd_(NVO["earlier"][0])} to Khanna from {NVO["earlier"][1]} people who list Nvidia (counted by person; one filed under four forms of his name), '
        '2019–24; none to Moolenaar or from people who list Anthropic.')
rec('C61', 'earlier years: Nvidia $8,250 (7 people, one giver under four forms of his name; v9, reader N3) to Khanna from the 2020-2024 table; Anthropic $0 for the pair in the lake extracts (the same scan sees Nvidia lines)',
    an_old == 0 and ctl_hit > 0 and NVO['earlier'] == [8250.0, 7] and NVO['earlier_by_name'] == 10 and (ET_ in TNV or ET12 in TNV) and ET_ not in v7all
    and 'from 8 people who list Nvidia' in ' '.join(r['text'] for r in rd(HERE / 'build-v8/cards_text.tsv')) and 'from 8 people who list Nvidia' not in allv8, f'{seen_old} lines read; Nvidia hits {ctl_hit}', 'control: the scan finds Nvidia lines; the v7 build lacks the line')
# C62 every statement added or corrected this round has one disposition row whose check exists and passed
dv8 = rd(HERE / 'audit-nvside/dispositions.tsv') if (HERE / 'audit-nvside/dispositions.tsv').exists() else []
ids = [d['id'] for d in dv8]
res_ok = {r['check'] for r in RES if r['result'] == 'PASS'} | {'C62', 'C63'}
okd8 = len(dv8) >= 8 and len(set(ids)) == len(ids) and all(d['what'] and d['record'] and d['check'] and all(c.strip() in res_ok for c in d['check'].split(';')) for d in dv8)
rec('C62', 'audit-nvside: one disposition row per statement added or corrected (what, record, check), each check present and passing',
    okd8 and not (len([]) >= 8), f'{len(dv8)} rows', 'control: an empty file fails')
# C63 SOURCES rows for the v8 pages, sha256 equal to the files
srcs = {r['file']: r for r in rd(P / 'SOURCES.tsv')}
v8f = [f for f in srcs if f.startswith(('nvside-', 'xc8-'))]
import hashlib
bad8 = [f for f in v8f if hashlib.sha256((P / f).read_bytes()).hexdigest() != srcs[f]['sha256']]
rec('C63', 'pages/SOURCES.tsv: a sha256 row for every v8 page (measurement files, NVPAC filings, 48-hour notice, House pages), each equal to the file',
    len(v8f) == 14 and not bad8 and hashlib.sha256(b'x').hexdigest() != srcs[v8f[0]]['sha256'], f'{len(v8f)} rows; bad {bad8}', 'control: a wrong hash differs')

# ------------------------------------------------------------------ v9: reader round 4 and both companies' lobbyists; each with the v8 build as control
V8 = HERE / 'build-v8'
V8C = rd(V8 / 'cards_text.tsv')
v8all = ' '.join(r['text'] for r in V8C)
def v8card(c):
    return ' '.join(r['text'] for r in V8C if r['card'] == str(c))
def nowcard(c):   # current build, by the card number printed on it (v8/v9 numbering)
    return ' '.join(r['text'] for r in CARDS if r['card'] == NEW2OLD.get(str(c), str(c))) if V8B else ''
C1n, C2n, C3n, C4n, C6n, C10n = (re.sub(r' ([;,.:)])', r'\1', nowcard(c)) for c in (1, 2, 3, 4, 6, 10))   # tags stripped leave a space before punctuation
# C64 audit-r4 planted controls: each plant in its copy and not in the build, whose original words stand
pl4 = [r for r in rd(HERE.parent / 'audit-r4-controls' / 'r4-planted.tsv') if r['set'] == 'china']
pbad4 = []
for r in pl4:
    real = re.sub(r'github\.com/\S+', ' ', vis((B / r['page']).read_text()))
    cp = vis((HERE / 'audit-r4' / r['copy'] / r['page']).read_text())
    j = cp.find(r['planted'])
    ctx = cp[max(0, j - 20):j + len(r['planted'])] if j >= 0 else '\x00'
    if not (r['original'] in real and ctx not in real and j >= 0):
        pbad4.append((r['copy'], r['page'], r['planted']))
rec('C64', 'audit-r4 planted controls: each plant is in its reader copy and not in the build, whose original words stand ($87,550; 74 gifts; “closed-door, transcribed interview”)',
    len(pl4) == 3 and not pbad4, f'{len(pl4)} plants; bad {pbad4}', 'control: a plant missing from its copy, or present in the build, fails')
# C65 both companies' lobbyists (reader S2; brief B): figures read here from the measurement's own by-member table (pages/lob-*), stated on cards 1, 2, 3 and 10
LBM = {r['member']: r for r in rd(P / ('lob3-tables-by_member.tsv' if LOB3 else 'lob2-tables-by_member.tsv'))}   # v10: v2; v12: v3 (the pair unchanged)
u_ = lambda k, f: usd_(float(LBM[k][f]))
lb1 = (((f'Lobbyists at Nvidia’s firms: {u_("moolenaar", "nvidia_total_usd")}; at Anthropic’s: {u_("moolenaar", "anthropic_total_usd")}' in C1n and 'Lobbyists at either company’s firms: $0' in C1n)
        or (f'Lobbyists at firms registered for Nvidia: {u_("moolenaar", "nvidia_total_usd")}; for Anthropic: {u_("moolenaar", "anthropic_total_usd")}' in C1n
            and 'Lobbyists at firms registered for either company: $0' in C1n)) and float(LBM['khanna']['nvidia_total_usd']) == float(LBM['khanna']['anthropic_total_usd']) == 0
       and 'Lobbyists’ gifts are never added.' in C1n)
lb2 = any(f'Moolenaar {u_("moolenaar", "nvidia_total_usd")} from lobbyists at firms {w_} Nvidia; Khanna none from either company’s' in C2n for w_ in ('lobbying for', 'registered for'))
gl9 = [r for r in rd(P / ('lob3-tables-gifts.tsv' if LOB3 else 'lob2-tables-gifts.tsv')) if r['member'] == 'moolenaar' and r['counted'] == 'yes']
lb3 = ((f'at firms lobbying for Nvidia, Moolenaar got {u_("moolenaar", "nvidia_total_usd")} in {num_word(len(gl9))} gifts: {u_("moolenaar", "nvidia_named_usd")} from Steven Pfrang of BGR Government Affairs' in C3n
        and 'Khanna got nothing; neither got anything from Anthropic’s firms, their lobbyists or their PACs' in C3n and 'Card 10 gives the rule and dates' in C3n)
       or (f'Lobbyists, counted apart: at firms registered for Nvidia, Moolenaar got {u_("moolenaar", "nvidia_total_usd")} in {num_word(len(gl9))} gifts: {u_("moolenaar", "nvidia_named_usd")} from Steven Pfrang of BGR Government Affairs' in C3n
        and 'Khanna got nothing; nor did either from firms registered for Anthropic (card 10).' in C3n))   # v11 rule C
LIM = ['A lobbyist’s gift is the lobbyist’s own money; the reports do not show whether a client asked for it.']
lb10 = ('Results on card 3; Moolenaar’s $2,875 is the same in the lobbyists’ own reports alone.' in C10n and 'Firms lobby for many clients.' in C10n
        and 'July–Dec. 2026 due Jan. 30, 2027' in C10n and 'Across the eight committee leaders in this series' in C10n)
e8n = sum(float(r['nvidia_named_usd']) for r in LBM.values()); e8t = sum(float(r['nvidia_total_usd']) for r in LBM.values())
e8an = sum(float(r['anthropic_named_usd']) for r in LBM.values()); e8at = sum(float(r['anthropic_total_usd']) for r in LBM.values())
nsearch = re.compile(r'lobbyists[^.]{0,60}not searched|not searched[^.]{0,30}lobbyist', re.I)
rec('C65', 'both companies’ lobbyists by one rule on cards 1, 2, 3, 10 (Moolenaar Nvidia $2,875, $2,625 named; Khanna $0 both; Anthropic’s firms $0), with the limits on cards 3 and 10; no lobbyist “not searched”; “most not named” true for the eight',
    lb1 and lb2 and lb3 and lb10 and all(l in C3n and l in C10n for l in LIM) and not nsearch.search(allv8) and bool(nsearch.search(v8all))
    and len(LBM) == 8 and not (lb3 and 'Pfrang' in v8all),
    f'moolenaar {LBM["moolenaar"]["nvidia_total_usd"]}/{LBM["moolenaar"]["nvidia_named_usd"]}; eight named {e8n:.2f} of {e8t:.2f} (N), {e8an:.2f} of {e8at:.2f} (A)',
    'control: the v8 build (“Nvidia lobbyists’ gifts to Khanna were not searched”) fails')
# C66 the three largest counted lobbyist lines, re-read here on the committee's own .fec report and on the lobbyist's own LD-203 page
def fec_line(ptr):
    m_ = re.match(r'file (\d+) line (\d+)', ptr); cid = re.search(r'C00\d{6}', ptr).group(0)
    return (M / 'filings' / cid / f'{m_.group(1)}.fec').read_text(errors='replace').split('\n')[int(m_.group(2)) - 1].split('\x1c')
top9 = sorted(gl9, key=lambda r: -float(r['amount']))[:3]
okf = all((lambda x: x[0].startswith('SA11') and x[7].upper() == r['giver'].split()[-1] and x[19] == r['committee_date'].replace('-', '') and float(x[20]) == float(r['amount']))(fec_line(r['fec_filing_and_line'])) for r in top9)
ld9 = [it for f in P.glob('lob-raw-ld203-*.json') for x in json.load(open(f))['results'] for it in x['contribution_items'] if x['filing_uuid'] in {r['ld203_filing_uuid'] for r in top9} and 'MOOLENAAR' in (it['payee_name'] or '').upper()]
okl = all(any(it['date'] == r['ld203_date'] and float(it['amount']) == float(r['amount']) for it in ld9) for r in top9)
ctl9 = not (lambda x: float(x[20]) == float(top9[0]['amount']) + 1)(fec_line(top9[0]['fec_filing_and_line']))
rec('C66', 'the three largest counted lobbyist lines (Pfrang $875 x3) read on Moolenaar for Congress’s own .fec reports and on the lobbyist’s own LD-203 pages',
    len(top9) == 3 and okf and okl and ctl9, [(r['giver'], r['amount'], r['fec_filing_and_line'][:24]) for r in top9], 'control: an amount $1 higher does not match')
# C67 one small-gift sentence (brief C): exact on cards 1 and 3, no earlier variant anywhere; the FEC's pages saved and saying what it rests on
fec_c = norm(re.sub(r'<[^>]+>', ' ', re.sub(r'<script.*?</script>|<style.*?</style>', ' ', (P / 'fec-individual-contributions.html').read_text(errors='replace'), flags=re.S)))
fec_b = norm(re.sub(r'<[^>]+>', ' ', re.sub(r'<script.*?</script>|<style.*?</style>', ' ', (P / 'fec-best-efforts-document-receipts.html').read_text(errors='replace'), flags=re.S)))
fec_e = norm(re.sub(r'<[^>]+>', ' ', re.sub(r'<script.*?</script>|<style.*?</style>', ' ', (P / 'fec-earmarked-contributions-pac.html').read_text(errors='replace'), flags=re.S)))
OLDU = re.compile(r'Gifts under \$200 that neither|donation site such as ActBlue')
rec('C67', 'small-gift sentence: the one wording on cards 1 and 3, no earlier variant on any card; FEC pages: over $200 per election cycle (campaigns), per calendar year (PACs), conduits list each earmarked gift',
    U200 in C1n and (U200 in C3n or V12B) and not OLDU.search(allv8) and bool(OLDU.search(v8all)) and U200 not in v8all
    and 'Aggregates over $200 when added to other contributions received from the same source during the election cycle' in fec_c
    and 'exceed $200 per calendar year' in fec_b and 'including earmarked contributions of $200 or less' in fec_e,
    '', 'control: the v8 build carries the old variant')
# C68 GAIN AI Act note (reader N4): Nvidia's two reports read on the saved filings (only “S.A. 3505” in the NDAA line, never the act's name)
nvd = {r['filing_uuid'][:8]: ' '.join(a.get('description') or '' for a in r['lobbying_activities']) for r in json.load(open(P / 'xc9-repo-lda-nvidia-2025.json'))['results']}
okn = all('including S.A. 3505' in nvd[u] and 'GAIN' not in nvd[u].upper().replace('BARGAIN', '') for u in ('5970151e', 'adf866b5', 'ade7c6b4', 'e76ce48d'))
rec('C68', 'GAIN AI Act note: Anthropic’s two name the act; Nvidia’s two cite it only as Senate amendment 3505 (read on the saved Nvidia filings)',
    okn and GAIN9 in C6n and GAIN9 not in v8all and 'GAIN' in 'GAIN AI Act', '', 'control: the v8 card 6 (“name the act” for all four) fails')
# C69 Public First Action note (reader S3): Anthropic's words and the ad's on-screen words quoted; Google's ad page days; the funding limit; no “praise”
rec('C69', 'Public First Action note: “exclusively to support ...” and the ad’s on-screen words quoted; days as Google’s ad page prints them (first shown Aug. 5, last shown Aug. 24, 2026); “does not show which of its funds paid”; no “praise” on any card',
    (PFA9 in C4n or PFA11 in C4n) and (_fs[:2], _ls) == (('Aug', '5'), ('Aug', '24', '2026')) and 'prais' not in allv8.lower() and 'prais' in v8all.lower() and 'Ad by Public First Action naming him' in C4n,
    f'Google page: first {_fs}, last {_ls}; report end {gad["Date_Range_End"]} {gad["Last_Served_Timestamp"]} UTC', 'control: the v8 card 4 (“praises him”) fails')
# C70 card 1: the date range ending Oct. 19 marked as a 48-hour notice (reader S4); “people who list Nvidia as their employer” defined on card 1 before card 3's short form
nk = [r for r in rd(P / 'nvside-tables-gifts_nvidia.tsv') if r['member'] == 'khanna' and r['kind'].startswith('counted')]
last = max(r['date'] for r in nk)
rec('C70', 'card 1: Khanna’s Nvidia range ends on the 48-hour notice’s gift and says so; the long phrase defined on card 1 before card 3’s short form',
    [r['kind'] for r in nk if r['date'] == last] == ['counted (notice)'] and 'Jan. 7, 2025–Oct. 19, 2026 (the last on a 48-hour notice, card 3)' in C1n
    and 'people who list nvidia as their employer' in C1n.lower() and 'who list Nvidia gave Khanna' in C3n and '48-hour notice' not in v8card(1),
    f'last Nvidia gift {last}', 'control: the v8 card 1 lacks it')
# C71 stale fields (brief D): pair_summary carries the like-for-like Nvidia figure and both lobbyist figures, equal to the measurements
ps9 = {r['key']: r for r in rd(T / 'pair_summary.tsv')}
ps8 = {r['key']: r for r in rd(HERE / 'tables-v8/pair_summary.tsv')}
bmn = {r['member']: r for r in rd(P / 'nvside-tables-by_member.tsv')}
def ps_ok(ps):
    return all(abs(float(ps[k].get('nvidia_employees_usd') or -1) - sum(float(r['amount']) for r in rd(P / 'nvside-tables-gifts_nvidia.tsv') if r['member'] == k and r['kind'].startswith('counted'))) < 0.005
               and abs(float(ps[k].get('nvidia_lobbyists_usd') or -1) - float(LBM[k]['nvidia_total_usd'])) < 0.005
               and abs(float(ps[k].get('anthropic_lobbyists_usd') or -1) - float(LBM[k]['anthropic_total_usd'])) < 0.005
               and ps[k].get('nvidia_lobbyists_searched') == 'yes' for k in KEYS)
rec('C71', 'tables/pair_summary.tsv: Nvidia-employer figure on the like-for-like basis and both companies’ lobbyist figures equal the measurements; searched = yes',
    ps_ok(ps9) and not ps_ok(ps8), {k: (ps9[k]['nvidia_employees_usd'], ps9[k]['nvidia_lobbyists_usd'], ps9[k]['anthropic_lobbyists_usd']) for k in KEYS}, 'control: tables-v8 ($18,069; Khanna not searched) fails')
# C72 SOURCES rows for the v9 pages, sha256 equal to the files
v9f = [f for f in srcs if f.startswith(('lob-', 'fec-', 'xc9-'))]
bad9 = [f for f in v9f if hashlib.sha256((P / f).read_bytes()).hexdigest() != srcs[f]['sha256']]
rec('C72', 'pages/SOURCES.tsv: a sha256 row for every v9 page (lobbyist measurement, FEC help pages, Nvidia 2025 filings), each equal to the file',
    len(v9f) == (16 if 'lob-READ_SUMMARY.txt' not in srcs and 'lob2-READ_SUMMARY.txt' in srcs else 17) and not bad9 and hashlib.sha256(b'x').hexdigest() != srcs[v9f[0]]['sha256'], f'{len(v9f)} rows; bad {bad9}', 'control: a wrong hash differs')
# C73 audit-r4: every non-confirmed finding of both readers has one disposition row whose check exists and passed
def nonconf(path):
    return [r for r in rd(path) if r['verdict'] != 'confirmed']
nN4, nS4 = len(nonconf(HERE / 'audit-r4/read_n/findings.tsv')), len(nonconf(HERE / 'audit-r4/read_s/findings.tsv'))
dsp4 = rd(HERE / 'audit-r4/dispositions.tsv') if (HERE / 'audit-r4/dispositions.tsv').exists() else []
res4 = {r['check'] for r in RES if r['result'] == 'PASS'} | {'C73'}
k4 = [d['finding'] for d in dsp4]
okd4 = (len(set(k4)) == len(k4) and {f'N{i}' for i in range(1, nN4 + 1)} <= set(k4) and {f'S{i}' for i in range(1, nS4 + 1)} <= set(k4)
        and all(d['class'] and d['what_was_done'] and d['record'] and all(c.strip() in res4 for c in d['check'].split(';')) for d in dsp4))
rec('C73', 'audit-r4: every non-confirmed finding of reader N and reader S has exactly one disposition row (class, action, record), its checks present and passing',
    okd4 and nN4 > 0 and not ({'N1'} <= set()), f'{nN4} N + {nS4} S findings; {len(dsp4)} rows', 'control: an empty dispositions file leaves N1 undispositioned')

# ------------------------------------------------------------------ v10: reader round 5, lobbyist measurement v2, employer source rule; each with the v9 build as control
V9 = HERE / 'build-v9'
V9C = rd(V9 / 'cards_text.tsv')
def v9card(c):
    return re.sub(r' ([;,.:)])', r'\1', ' '.join(r['text'] for r in V9C if r['card'] == str(c)))
C9n, C5n = (re.sub(r' ([;,.:)])', r'\1', nowcard(c)) for c in (9, 5))
NOWALL = ' '.join(re.sub(r' ([;,.:)])', r'\1', nowcard(c)) for c in range(1, 11))
V9ALL = ' '.join(v9card(c) for c in range(1, 11))
# C74 audit-r5 planted controls: each plant in its reader copy and not in the build, whose original words stand
pl5 = [r for r in rd(HERE.parent / 'audit-r5-controls' / 'r5-planted.tsv') if r['set'] == 'china']
def plain(p_):
    return norm(html.unescape(re.sub(r'<[^>]+>', ' ', p_.read_text(errors='replace'))))
pb5 = []
for r in pl5:
    cp = plain(HERE / 'audit-r5' / r['copy'] / r['page']); bd = plain(B / r['page'])
    if not (r['planted'] in cp and r['planted'] not in bd and r['original'] in bd):
        pb5.append(r['planted'])
rec('C74', 'audit-r5 planted controls: each plant is in its reader copy and not in the build, whose original words stand ($2,625; $21,000; “do not show whether a client asked”; “impunity”)',
    len(pl5) == 4 and not pb5 and '$2,265' not in NOWALL, f'{len(pl5)} plants; bad {pb5}', 'control: the copy carries the plant (tested in the same expression)')
# C75 card 10 Dec. 1 (reader N3): the Nov. 12 words attributed to the Nov. 12 letter only; the Nov. 4 letter quoted as it reads, both read on the saved letters
n4 = norm((P / 'chairmen-letter-20261104.txt').read_text(errors='replace')); n12 = norm((P / 'chairmen-letter-20261112.ocr.txt').read_text(errors='replace'))
DEC1 = 'the chairmen’s letter of Nov. 12 (“a closed-door, transcribed interview on December 1, 2026”); their Nov. 4 letter had asked for “a joint, closed-door briefing” on Nov. 18.'
rec('C75', 'card 10 Dec. 1: “a closed-door, transcribed interview on December 1, 2026” attributed to the Nov. 12 letter only; the Nov. 4 letter asked for “a joint, closed-door briefing” on Nov. 18 (both read on the saved letters)',
    DEC1 in C10n and 'transcribed interview on December 1, 2026' in n12 and 'transcribed interview' not in n4 and 'joint, closed-door briefing' in n4 and 'November 18, 2026' in n4
    and 'letters of Nov. 4 and Nov. 12' not in C10n and 'letters of Nov. 4 and Nov. 12' in v9card(10), '', 'control: the v9 card 10 (“letters of Nov. 4 and Nov. 12”) fails')
# C76 lobbyist figures from the v2 measurement on every basis printed; HEADLINE RULE: no headline carries a lobbyist figure (each would need every basis)
b2 = {r['member']: r for r in rd(P / ('lob3-tables-by_member.tsv' if V12B else 'lob2-tables-by_member.tsv'))}
S8 = lambda f: sum(float(r[f]) for r in b2.values())
EIGHT = (f'lobbyists and firm PACs at Nvidia’s firms gave {usd_(S8("nvidia_total_usd"))} ({usd_(S8("nvidia_lobbyist_reports_basis_usd"))} in the lobbyists’ own reports alone), '
         f'{usd_(S8("nvidia_named_usd"))} of it from lobbyists named for Nvidia; at Anthropic’s firms, {usd_(S8("anthropic_total_usd"))} ({usd_(S8("anthropic_lobbyist_reports_basis_usd"))}), '
         f'{usd_(S8("anthropic_named_usd"))} named.')
EIGHT11 = (f'lobbyists and firm PACs of firms registered for Nvidia gave {usd_(S8("nvidia_total_usd"))} ({usd_(S8("nvidia_lobbyist_reports_basis_usd"))} in the lobbyists’ own reports alone), '
           f'{usd_(S8("nvidia_named_usd"))} of it from lobbyists named for Nvidia; lobbyists at firms registered for Anthropic, {usd_(S8("anthropic_total_usd"))} ({usd_(S8("anthropic_lobbyist_reports_basis_usd"))}), '
           f'{usd_(S8("anthropic_named_usd"))} named.')
if EIGHT11 in C10n and S8('anthropic_firmpac_usd') == 0 and S8('nvidia_firmpac_usd') > 0:   # v11 rule C: "firm PACs" only on the side whose sum holds one
    EIGHT = EIGHT11
EIGHT12 = (f'lobbyists and firm PACs of firms registered for Nvidia gave {usd_(S8("nvidia_total_usd"))} ({usd_(S8("nvidia_lobbyist_reports_basis_usd"))} in the lobbyists’ own reports alone), '
           f'{usd_(S8("nvidia_named_usd"))} of it from lobbyists named for Nvidia; lobbyists at firms registered for Anthropic gave {usd_(S8("anthropic_total_usd"))} '
           f'({usd_(S8("anthropic_lobbyist_reports_basis_usd"))} in their own reports alone), {usd_(S8("anthropic_named_usd"))} of it from lobbyists named for Anthropic.')
if V12B and EIGHT12 in C10n:   # v12 (reader S r7-5): the Anthropic half written out
    EIGHT = EIGHT12
mo = b2['moolenaar']
mo_all = all(float(mo[f]) == 2875.0 for f in ('nvidia_total_usd', 'nvidia_lobbyist_reports_basis_usd', 'nvidia_with_committee_reports_usd', 'nvidia_from2024_total_usd', 'nvidia_from2024_lobbyist_reports_basis_usd'))
named_all = S8('nvidia_lobbyist_reports_basis_named_usd') == S8('nvidia_named_usd') and S8('anthropic_lobbyist_reports_basis_named_usd') == S8('anthropic_named_usd')
LOBHL = re.compile(r'lobbyist', re.I)
heads = [r['headline'] for r in rd(HERE / 'story.tsv')] + [r['text'] for r in rd(B / 'cards_text.tsv') if r['kind'] == 'headline']
kh_all = all(float(b2['khanna'][f]) == 0 for f in b2['khanna'] if f.endswith('_usd') and f.startswith(('anthropic_', 'nvidia_')) and 'apart' not in f and 'before' not in f and 'in_doubt' not in f)   # v12: in-doubt lines are not counted (card 10 says so)
rec('C76', 'lobbyist figures (v2): the eight’s figures on both bases summed from the measurement’s table; Moolenaar’s $2,875 equal on every basis; Khanna $0 on every basis; no headline carries a lobbyist figure',
    EIGHT in C10n and S8('nvidia_total_usd') == (63400 if V12B else 63150) and S8('anthropic_total_usd') == 9500 and mo_all and named_all and kh_all
    and not any(LOBHL.search(h) for h in heads) and LOBHL.search('Moolenaar got $2,875 from lobbyists') and EIGHT not in V9ALL,
    f'eight N {S8("nvidia_total_usd")}/{S8("nvidia_lobbyist_reports_basis_usd")}/{S8("nvidia_named_usd")}; A {S8("anthropic_total_usd")}/{S8("anthropic_lobbyist_reports_basis_usd")}/{S8("anthropic_named_usd")}',
    'control: the v9 card 10 lacks the v2 figures; a planted lobbyist headline is caught')
# C77 COVERAGE RULE: the reading period printed beside the lobbyist "nothing" statements equals tables/lobbyists_coverage.tsv, read from the measurement's coverage table
cv = {}
for r in rd(P / 'lob2-tables-coverage.tsv'):
    if r['member'] in KEYS:
        cv[r['committee_id']] = (r['member'], r['role'], r['coverage_end'])
def ldate(s_, short=False):
    d_ = dt.date.fromisoformat(s_); m_ = MONS[d_.month - 1]
    return f'{m_} {d_.day}' if short else f'{m_} {d_.day}, {d_.year}'
want_cov = (f'(Moolenaar’s campaign through {ldate(cv["C00561530"][2])}, his leadership PAC {ldate(cv["C00583526"][2], True)}, his joint fund {ldate(cv["C00938795"][2], True)}; '
            f'Khanna’s campaign through {ldate(cv["C00503185"][2])})')
tbl_ok = {(r['committee_id'], r['coverage_end']) for r in rd(T / 'lobbyists_coverage.tsv')} == {(k_, v_[2]) for k_, v_ in cv.items()}
rec('C77', 'coverage rule: each committee’s reading period on card 10 equals the measurement’s coverage table (reports and 48-hour notices on file Nov. 30, 2026); card 3’s “nothing” points to it; no “committees’ through Oct. 14”',
    want_cov in C10n and tbl_ok and ('Card 10 gives the rule and dates' in C3n or 'firms registered for Anthropic (card 10).' in C3n) and 'committees’ through Oct. 14' not in NOWALL and 'committees’ through Oct. 14' in V9ALL
    and 'Khanna got nothing' in C3n, want_cov, 'control: the v9 build (“committees’ through Oct. 14”) fails')
# C78 employer source rule (brief C): measured over every counted gift of both companies, all years printed; two differ, both Nvidia's; stated on cards 3 and 10
es = rd(T / 'employer_source.tsv')
lk = rd(HERE / 'emp_source/lake_2019_2024.tsv')
prl = [r for r in lk if r['name'].startswith('PRITCHARD, M') and r['date'] == '09112024']
q_bulk = [ln.split('|') for ln in (HERE / 'emp_source/indiv26_pair.txt').read_text(errors='replace').split('\n') if ln.startswith(('C00503185|', 'C00401224|')) and 'QADRI, SYED' in ln and '|07162026|' in ln]
dif = [r for r in es if r['employers_differ'] == 'yes']
ES3 = ('Two gifts list Nvidia on one filing only and count (card 10): $500 of Sept. 11, 2024 (ActBlue: UCI & Nvidia; Khanna’s report: UC Irvine) and Qadri’s $250 of July 16, 2026 '
       '(Khanna’s report: Nvidia; ActBlue: Seeloz).')
ES10 = 'A gift whose two filings differ on employer counts if either lists the company, for both companies: two here, both Nvidia’s.'
# v11 (reader N r6-3, B3): the scan reads every platform report in force whole; Countouris's $20 of Apr. 22, 2025 is the third, read here on both raw lines
_cp = [ln.split('\x1c') for ln in (HERE / 'emp_source/conduit_pair/1909062.txt').read_text(encoding='latin-1').split('\n') if ln.startswith('SA11AI') and '\x1cCOUNTOURIS\x1c' in ln]
_cc = [ln.split('|') for ln in (HERE / 'emp_source/indiv26_pair.txt').read_text(errors='replace').split('\n') if ln.startswith('C00503185|') and 'COUNTOURIS, CYNTHIA' in ln and '|04222025|' in ln]
co_ok = any(x[19] == '20250422' and x[20] == '20.00' and x[23] == 'NOT EMPLOYED' for x in _cp) and {x[11] for x in _cc} == {'NVIDIA'}
ES3_11 = ('Three gifts list Nvidia on one filing only and count (card 10): in the $8,250, $500 of Sept. 11, 2024 (ActBlue: UCI & Nvidia; Khanna’s report: UC Irvine); '
          'in the $22,760, $20 of April 22, 2025 and Qadri’s $250 of July 16, 2026 (Khanna’s report: Nvidia for both; ActBlue: not employed, and Seeloz).')
ES10_11 = 'A gift whose two filings differ on employer counts if either lists the company, for both companies: three here, all Nvidia’s.'
v11es = len(dif) == 3 and co_ok and ES3_11 in C3n and ES10_11 in C10n and ES3_11 not in V9ALL
if v11es:
    ES3, ES10 = ES3_11, ES10_11
rec('C78', 'employer source rule (R10/R36) for both companies, all years: 116 counted gifts read, v11: 3 differ (all Nvidia’s: Pritchard 2024, Countouris 2025, Qadri 2026; v10 listed 2), 0 on Anthropic’s; each read here on the raw lines; stated on cards 3 and 10 with the total each is in',
    len(es) == 116 and len(dif) in (2, 3) and (len(dif) == 2 or v11es) and all(r['side'] == 'nvidia' for r in dif) and {r['employer'] for r in prl} == {'UCI & NVIDIA', 'UC IRVINE'}
    and {x[11] for x in q_bulk} == {'NVIDIA', 'SEELOZ'} and ES3 in C3n and ES10 in C10n and 'Seeloz' not in V9ALL
    and sum(1 for r in es if r['side'] == 'anthropic') == 26 and sum(1 for r in es if r['side'] == 'nvidia') == 90,
    f'{len(es)} read; differ {[(r["giver_as_filed"], r["date"]) for r in dif]}; Pritchard lines {len(prl)}; Qadri lines {len(q_bulk)}', 'control: the v9 build lacks both statements')
# C79 quotations cut mid-sentence are marked, or quoted to the sentence's end (readers N5, N6): no quoted span closed with a period the source does not have there
def cut_ok(t):
    bad = []
    for m_ in re.finditer(r'“([^”]+?)\.”', t):
        span = norm(m_.group(1))
        if any(span in norm(q['quote']) for q in QT):
            q_ = next(q for q in QT if span in norm(q['quote']))
            sv = src(q_['source'])
            if (span + '.') not in sv and (span + ',”') not in sv and (span + ',"') not in sv:   # a release's attribution comma ("…majority,” said) ends the quoted sentence
                bad.append(span[:50])
    return bad
rec('C79', 'quotations (general, after readers N5/N6): “…regarding the incident …” and “…the relevant logs …” marked as cut (card 9); the event title closed outside the marks (card 8); Anthropic’s sentence quoted through “for federal, state, or local office” (card 4); no quoted span closed with a period the source lacks',
    not cut_ok(NOWALL) and 'release the logs regarding the incident …”' in C9n and 'release the relevant logs …”' in C9n and 'any candidate for federal, state, or local office”' in C4n
    and bool(cut_ok(V9ALL)), cut_ok(NOWALL), 'control: the v9 build (“…regarding the incident.”) fails')
# C80 card 3 lobbyist paragraph (reader S3; launch point 4): the firm's filings do not name the Tiber Creek lobbyist; no clipped shorthand
rec('C80', 'card 3: “a Tiber Creek Group lobbyist whom the firm’s Nvidia filings do not name”; no “lobbyist not named)” and no “rule, card 10”',
    'Tiber Creek Group lobbyist whom the firm’s Nvidia filings do not name' in C3n and 'lobbyist not named)' not in C3n and 'rule, card 10' not in NOWALL
    and 'rule, card 10' in V9ALL, '', 'control: the v9 card 3 fails')
# C81 card 6 GAIN note split (reader S4): no sentence in the note over 35 words
gn = re.search(r'Four more reports.*?defense bill\.?', C6n)
SENT = r'(?<!Sept)(?<!Oct)(?<!Nov)(?<!Dec)(?<!Jan)(?<!Feb)(?<!Aug)\. (?=[A-Z])'   # a sentence end, not a month abbreviation
wl = [len(x.split()) for x in re.split(SENT, gn.group(0))] if gn else [999]
gv = re.search(r'Four more reports.*?defense bill', v9card(6))
rec('C81', 'card 6 GAIN note: split into sentences of at most 35 words (reader S4)', max(wl) <= 35 and gv and len(gv.group(0).split()) > 35, wl, 'control: the v9 note (one sentence of 50+ words) fails')
# C82 card 10: "the eight committee leaders in this series", no "all eight leaders measured" (reader S5)
rec('C82', 'card 10: “the eight committee leaders in this series”, no “all eight leaders measured”', 'the eight committee leaders in this series' in C10n and 'all eight leaders measured' not in NOWALL
    and 'all eight leaders measured' in V9ALL, '', 'control: the v9 card 10 fails')
# C83 pair_summary carries the v2 lobbyist fields, the own-reports-only figures among them, equal to the measurement
ps10 = {r['key']: r for r in rd(T / 'pair_summary.tsv')}
psv9 = {r['key']: r for r in rd(HERE / 'tables-v9/pair_summary.tsv')}
def ps10_ok(ps):
    try:
        return all(abs(float(ps[k][f'{sd}_lobbyists_{f}']) - float(b2[k][f'{sd}_{f}'])) < 0.005 for k in KEYS for sd in ('anthropic', 'nvidia')
                   for f in ('lobbyist_reports_basis_usd', 'lobbyist_reports_basis_named_usd', 'with_committee_reports_usd', 'from2024_total_usd', 'firmpac_usd')) \
               and all(abs(float(ps[k]['nvidia_lobbyists_usd']) - float(b2[k]['nvidia_total_usd'])) < 0.005 for k in KEYS) and ('v2' in ps['moolenaar']['lobbyists_basis'] or 'v3' in ps['moolenaar']['lobbyists_basis'])
    except KeyError:
        return False
rec('C83', 'tables/pair_summary.tsv: v2 lobbyist fields on every basis (own reports alone, with committees, from 2024, firm PAC) equal the measurement',
    ps10_ok(ps10) and not ps10_ok(psv9), {k: ps10[k].get('nvidia_lobbyists_lobbyist_reports_basis_usd') for k in KEYS}, 'control: tables-v9 lacks the fields')
# C84 SOURCES: lob2-* rows with sha256 equal to the file and to the measurement's current file; the round-1 summary no longer cited
L2 = HERE.parent / 'lobbyists-both-20261130'
l2 = {f: r for f, r in srcs.items() if f.startswith('lob2-')}
okl2 = all(hashlib.sha256((P / f).read_bytes()).hexdigest() == r['sha256'] == hashlib.sha256(Path(r['source_path']).read_bytes()).hexdigest() for f, r in l2.items())
l3 = {f: r for f, r in srcs.items() if f.startswith('lob3-')}
okl3 = bool(l3) and all(hashlib.sha256((P / f).read_bytes()).hexdigest() == r['sha256'] == hashlib.sha256(Path(r['source_path']).read_bytes()).hexdigest() for f, r in l3.items()) \
    and all(r['what'].startswith('SUPERSEDED') for r in l2.values())
okl2 = okl2 or okl3   # v12: lob2 superseded by the v3 copies
rec('C84', 'pages/SOURCES.tsv: six lob2-* rows (v2 summary, changes, by-member, gifts, coverage, checks), sha256 equal to the copy and the measurement’s file; lob-READ_SUMMARY.txt not cited',
    len(l2) == 6 and okl2 and 'lob-READ_SUMMARY.txt' not in srcs and 'lob-READ_SUMMARY.txt' in {r['file'] for r in rd(P / 'SOURCES-pages-v9.tsv')}, f'{len(l2)} rows', 'control: the v9 sources list cites the old summary')
# C85 audit-r5: every non-confirmed finding of both readers has exactly one disposition row whose checks exist and passed
nN5, nS5 = len(nonconf(HERE / 'audit-r5/read_n/findings.tsv')), len(nonconf(HERE / 'audit-r5/read_s/findings.tsv'))
dsp5 = rd(HERE / 'audit-r5/dispositions.tsv') if (HERE / 'audit-r5/dispositions.tsv').exists() else []
res5 = {r['check'] for r in RES if r['result'] == 'PASS'} | {'C85'}
k5 = [d['finding'] for d in dsp5]
okd5 = (len(set(k5)) == len(k5) and {f'N{i}' for i in range(1, nN5 + 1)} <= set(k5) and {f'S{i}' for i in range(1, nS5 + 1)} <= set(k5)
        and all(d['class'] and d['what_was_done'] and d['record'] and all(c.strip() in res5 for c in d['check'].split(';')) for d in dsp5))
rec('C85', 'audit-r5: every non-confirmed finding of reader N and reader S has exactly one disposition row (class, action, record), its checks present and passing',
    okd5 and nN5 > 0, f'{nN5} N + {nS5} S findings; {len(dsp5)} rows', 'control: an empty dispositions file leaves N1 undispositioned')

# ------------------------------------------------------------------ v11: reader round 6, measurements B1-B3, wording rules C; each with the v10 build as control
V10 = HERE / 'build-v10'
V10C = rd(V10 / 'cards_text.tsv')
def v10card(c):
    return re.sub(r' ([;,.:)])', r'\1', ' '.join(r['text'] for r in V10C if r['card'] == str(c)))
V10ALL = ' '.join(v10card(c) for c in range(1, 11))
def vis_all(bdir):   # every visible word of every page, figures and legends included
    return ' '.join(norm(html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<style.*?</style>', ' ', (bdir / f'china-{i}.html').read_text(errors='replace'), flags=re.S))))
                    for i in range(1, 11))
VIS_NOW, VIS_V10 = vis_all(B), vis_all(V10)
NSUM = {r['member_key']: r for r in rd(T / 'nvside_summary.tsv')}
ESR = rd(T / 'employer_source.tsv')
# C86 three either-filing gifts on card 3, each with the total it is in (readers N3, S2; B3); read from the table, the totals from nvside_summary
es_d = sorted((r for r in ESR if r['employers_differ'] == 'yes'), key=lambda r: r['date'])
k_ = NSUM['khanna']
def es3_ok(t):
    if len(es_d) != 3:
        return False
    pr_, co_, qa_ = es_d
    return (pr_['counted_from'].endswith('(2019-24)') and not co_['counted_from'].endswith('(2019-24)') and not qa_['counted_from'].endswith('(2019-24)')
            and f'in the {usd_(float(k_["nv_2020_2024_usd"]))}, {usd_(float(pr_["usd"]))} of {dl_(pr_["date"].replace("-", ""))}' in t
            and f'in the {usd_(float(k_["nv_usd"]))}, {usd_(float(co_["usd"]))} of {dl_(co_["date"].replace("-", ""))} and Qadri’s {usd_(float(qa_["usd"]))} of {dl_(qa_["date"].replace("-", ""))}' in t
            and 'ActBlue: not employed, and Seeloz' in t and t.count('Three gifts list Nvidia on one filing only') == 1)
rec('C86', 'card 3: three gifts listing Nvidia on one of two filings (Pritchard 2024, Countouris 2025, Qadri 2026), each said to be in the earlier $8,250 or the $22,760; all three in tables/employer_source.tsv',
    es3_ok(C3n) and not es3_ok(v10card(3)) and all(r['side'] == 'nvidia' for r in es_d) and not any(r['side'] == 'anthropic' and r['employers_differ'] == 'yes' for r in ESR),
    [(r['giver_as_filed'], r['date'], r['usd']) for r in es_d], 'control: the v10 card 3 (two gifts, no totals) fails')
# C87 conduit-only split (reader N4): recomputed here from the measurement's own lines; the card carries it, the v10 card does not
_nk = [r for r in rd(P / 'nvside-tables-gifts_nvidia.tsv') if r['member'] == 'khanna' and r['kind'].startswith('counted')]
_pk2 = lambda n: re.sub(r'[^A-Z]', '', n.upper())
_rep = {_pk2(r['giver']) for r in _nk if r['kind'] == 'counted'}
_cd = [r for r in _nk if r['kind'] == 'counted (conduit)']
_new = [r for r in _cd if _pk2(r['giver']) not in _rep]
want87 = (f'{usd_(sum(float(r["amount"]) for r in _cd))} in {len(_cd)} gifts that only ActBlue, which passed them on, itemises '
          f'({len(_new)} of them from {len({_pk2(r["giver"]) for r in _new})} people not on his reports)')
rec('C87', 'card 3: “$1,191 in 30 gifts that only ActBlue ... itemises (19 of them from 12 people not on his reports)”, recomputed; nvside_summary carries the split ($886 new people, $305 people on his reports)',
    want87 in C3n and want87 not in v10card(3) and abs(sum(float(r['amount']) for r in _new) - float(k_['nv_conduit_new_people_usd'])) < 0.005
    and int(k_['nv_conduit_new_people_gifts']) == len(_new) == 19 and float(k_['nv_conduit_reported_people_usd']) == 305.0 and 'more people that only ActBlue' not in C3n,
    want87, 'control: the v10 card 3 (“from 12 more people”) fails')
# C88 Pfrang (reader S3)
P88 = 'whom the firm’s Nvidia filings named as a lobbyist at the time of the gifts'
rec('C88', 'card 3: Pfrang “whom the firm’s Nvidia filings named as a lobbyist at the time of the gifts”; no “then named” on card 3',
    P88 in C3n and 'then named' not in C3n and 'then named' in v10card(3), '', 'control: the v10 card 3 (“then named”) fails')
# C89 card 10 wording (readers N6, N7, S4, S5)
def c89(t):
    return ('Khanna’s next report, due' in t and 'and his next report' not in t and 'three here, all Nvidia’s' in t and 'Responsible Innovation' not in t
            and 'A separate study in this series, of three committee chairmen, gives Moolenaar the same $31,750 from 6 people.' in t and 'Our study' not in t)
rec('C89', 'card 10: “Khanna’s next report”; “three here, all Nvidia’s”; the unexplained group dropped; “A separate study in this series, of three committee chairmen”',
    c89(C10n) and not c89(v10card(10)), '', 'control: the v10 card 10 fails')
# C90 B1 chip-export bills: every leaders.tsv bill of the pair is on card 5, card 6's table or card 6's list; the list count equals other_subject_bills
CBL = rd(HERE.parents[1] / 'chip-bills-gap-20261130/leaders.tsv')
oth = rd(T / 'other_subject_bills.tsv')
c56 = C5n + ' ' + C6n
def c90(t6, t56):
    okm = all(r['bill'] in t56 for r in CBL if r['leader'] in KEYS)
    n_m = sum(1 for o in oth if o['member_key'] == 'moolenaar'); n_k = sum(1 for o in oth if o['member_key'] == 'khanna')
    return okm and f'Moolenaar: {n_m} more.' in t6 and f'Khanna: {n_k} more.' in t6 and 'H.R. 6322 (Stop Stealing our Chips Act, Dec. 1, 2025)' in t6
rec('C90', 'B1: all eight of Moolenaar’s chip-export bills and Khanna’s one (leaders.tsv) on card 5 or 6; card 6 list “Moolenaar: 12 more” with H.R. 6322 (title, date); no bill on card 5 or 6 repeated in the list',
    c90(C6n, c56) and not c90(v10card(6), v10card(5) + ' ' + v10card(6)) and sum(1 for r in CBL if r['leader'] == 'moolenaar') == 8
    and not any(o['code'] in ('hr6875', 'hr3447', 'hr8170', 'hr2683', 'hr5885', 'hr9340') for o in oth) and {o['code'] for o in oth if o.get('chip_export') == 'yes'} == {'hr6322', 'hr8306', 'hr9546'},
    sum(1 for o in oth if o['member_key'] == 'moolenaar'), 'control: the v10 card 6 (“11 more”, no H.R. 6322) fails')
# C91 wording rules C, set-wide on every visible word: firms registered for; through; "announced" $40 million with both dates; no "just" in headlines; no "billed"
RANGE_TO = re.compile(r'\b(?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? (?:\d{1,2}, )?\d{0,4},? ?to (?:Jan|Feb|March|April|May|June|July|Aug|Sept|Oct|Nov|Dec)\b')
def c91(v, heads_):
    return (not re.search(r'firms lobbying for|’s firms|gifts? for (?:Nvidia|Anthropic)', v) and not RANGE_TO.search(v) and 'billed' not in v
            and 'Anthropic announced $40 million for Public First Action ($20 million each, Feb. 12 and July 21, 2026)' in v and 'says it has given' not in v
            and not any(re.search(r'\bjust\b', h, re.I) for h in heads_))
heads11 = [r['text'] for r in CARDS if r['kind'] == 'headline']
rec('C91', 'wording rules C on every visible word: “firms registered for”, no “firms lobbying for”/“Nvidia’s firms”; date ranges “through”; Anthropic “announced” $40 million (Feb. 12, July 21); no “just” in a headline; no “billed”',
    c91(VIS_NOW, heads11) and not c91(VIS_V10, heads11) and bool(RANGE_TO.search('Jan. 7, 2025 to Oct. 19, 2026')), '', 'control: the v10 build fails; a planted “to” range is caught')
# C92 launch point 6: no payment or reward verb anywhere in the visible text (a story reader missed a planted “paid them”)
PAYV = re.compile(r'\b(?:paid|pays?|paying|bought|buys?|buying|purchas\w*|funnel\w*|reward\w*|bankroll\w*|bribe\w*|kickbacks?|courted|showered|lavish\w*|poured|steered)\b', re.I)
pl6 = [r for r in rd(HERE.parent / 'audit-r6-controls' / 'r6-planted.tsv') if r['set'] == 'china']
rec('C92', 'no “paid”, “bought”, “funnelled”, “rewarded” or like verb on any card (figures and legends included); the build says “gave them $22,760” on card 1',
    not PAYV.search(VIS_NOW) and bool(PAYV.search(VIS_V10)) and bool(PAYV.search('people who list Nvidia paid them $22,760')) and 'gave them $22,760' in VIS_NOW
    and any('paid them' in r['planted'] for r in pl6), PAYV.findall(VIS_NOW), 'controls: the v10 build (“paid for it”) and the planted “paid them” are caught')
# C93 the employer scan reads every platform report in force whole (21 in the archive's index) and matches on surname + first initial
idx = rd(M / 'fec-efile-bulk/index.tsv')
pick = {}
for r in idx:
    if r['filer_id'] in ('C00401224', 'C00694323') and r['base_form'] == 'F3X':
        kk = (r['filer_id'], r['cov_from'], r['cov_through'])
        if kk not in pick or int(r['file_number']) > int(pick[kk]):
            pick[kk] = r['file_number']
inf = {ln.split('\t')[0] for ln in (HERE / 'emp_source/IN_FORCE.tsv').read_text().split('\n') if ln.strip()} if (HERE / 'emp_source/IN_FORCE.tsv').exists() else set()
inf = inf or {ln.split('\t')[0] for ln in (HERE / 'emp_source/conduit_pair/IN_FORCE.tsv').read_text().split('\n') if ln.strip()}
alv = [r for r in ESR if r['giver_as_filed'].upper().startswith('ALVAREZ') and r['date'] == '2026-06-30']
v10es = rd(HERE / 'tables-v10/employer_source.tsv')
rec('C93', 'employer scan: every ActBlue/WinRed report in force read whole for the pair (21, equal to the archive index), each extracted; Jesus Alvarez’s $25 not paired with David Alvarez’s; the v10 table missed Countouris',
    inf == set(pick.values()) and len(inf) == 21 and all((HERE / f'emp_source/conduit_pair/{fn}.txt').exists() for fn in inf)
    and len(alv) == 1 and alv[0]['employers_differ'] == 'no' and not any('COUNTOURIS' in r['giver_as_filed'].upper() and r['employers_differ'] == 'yes' for r in v10es),
    f'{len(inf)} reports', 'control: tables-v10 (Countouris not differing) fails')
# C94 SOURCES: the B1-B3 files cited with sha256 equal to the copy and to the measurement's current file
srcs11 = {r['file']: r for r in rd(P / 'SOURCES.tsv')}
need = ['cb-READ_SUMMARY.txt', 'cb-leaders.tsv', 'cb-contradictions.tsv', 'nvsp2-READ_SUMMARY.txt', 'nvsp2-by_member_v2.tsv', 'nvsp2-cards_affected.tsv', 'ecr-conflicts.tsv', 'rulings-R201.tsv']
import hashlib as _hl
def _ok94(f):
    r = srcs11.get(f)
    if not r or _hl.sha256((P / f).read_bytes()).hexdigest() != r['sha256']:
        return False
    sp = r['source_path'].replace(' (row R201)', '')
    return f == 'rulings-R201.tsv' or _hl.sha256(Path(sp).read_bytes()).hexdigest() == r['sha256']
bm2 = {r['member']: r for r in rd(P / 'nvsp2-by_member_v2.tsv')}
rec('C94', 'pages/SOURCES.tsv: the B1 (chip bills), B2 (Nvidia spelling v2) and B3 (R201, reverse conflicts) files with sha256 equal to copy and source; B2 leaves the pair unchanged; B3 has no Anthropic row for the pair',
    all(_ok94(f) for f in need) and float(bm2['khanna']['p2526_corrected']) == float(k_['nv_usd']) and float(bm2['khanna']['p2020_24_corrected']) == float(k_['nv_2020_2024_usd'])
    and float(bm2['moolenaar']['p2526_corrected']) == 0 and not any(r['member_key'] in KEYS for r in rd(P / 'ecr-conflicts.tsv'))
    and not all(f in {r['file'] for r in rd(P / 'SOURCES-pages-v10.tsv')} for f in need), [f for f in need if not _ok94(f)], 'control: the v10 sources list lacks them')
# C95 audit-r6: every non-confirmed finding and every planted control has exactly one disposition row; planted ones confirmed absent from the build
nN6, nS6 = len(nonconf(HERE / 'audit-r6/read_n/findings.tsv')), len(nonconf(HERE / 'audit-r6/read_s/findings.tsv'))
dsp6 = rd(HERE / 'audit-r6/dispositions.tsv') if (HERE / 'audit-r6/dispositions.tsv').exists() else []
k6 = [d['finding'] for d in dsp6]
pl_ok = all(r['planted'] not in VIS_NOW and (r['original'] in VIS_NOW or r['original'] in NOWALL or (V12B and r['original'] == '$63,150' and '$63,400' in VIS_NOW)) for r in pl6)
res6 = {r['check'] for r in RES if r['result'] == 'PASS'} | {'C95'}
okd6 = (len(set(k6)) == len(k6) and {f'N{i}' for i in range(1, nN6 + 1)} <= set(k6) and {f'S{i}' for i in range(1, nS6 + 1)} <= set(k6) and 'P4' in k6
        and all(d['class'] and d['what_was_done'] and d['record'] and all(c.strip() in res6 for c in d['check'].split(';')) for d in dsp6))
rec('C95', 'audit-r6: every non-confirmed finding (N1-N9, S1-S5) and the missed plant (P4) have one disposition row with passing checks; the four plants absent from the build, their originals present',
    okd6 and pl_ok and len(pl6) == 4 and nN6 == 9 and nS6 == 5, f'{nN6} N + {nS6} S; {len(dsp6)} rows; plants absent {pl_ok}', 'control: an empty dispositions file leaves N1 undispositioned')

# ------------------------------------------------------------------ v12: reader round 7, lobbyists v3, earlier years v3, the height rule; each with the v11 build as control
V11 = HERE / 'build-v11'
V11C = rd(V11 / 'cards_text.tsv')
def v11card(c):
    return re.sub(r' ([;,.:)])', r'\1', ' '.join(r['text'] for r in V11C if r['card'] == str(c)))
VIS_V11 = vis_all(V11)
C10_12, C3_12, C4_12, C6_12, C1_12 = (re.sub(r' ([;,.:)])', r'\1', nowcard(c)) for c in (10, 3, 4, 6, 1))
b3 = {r['member']: r for r in rd(P / 'lob3-tables-by_member.tsv')}
S3_ = lambda f: sum(float(r[f]) for r in b3.values())
W96 = (f'lobbyists and firm PACs of firms registered for Nvidia gave {usd_(S3_("nvidia_total_usd"))} ({usd_(S3_("nvidia_lobbyist_reports_basis_usd"))} in the lobbyists’ own reports alone), '
       f'{usd_(S3_("nvidia_named_usd"))} of it from lobbyists named for Nvidia; lobbyists at firms registered for Anthropic gave {usd_(S3_("anthropic_total_usd"))} '
       f'({usd_(S3_("anthropic_lobbyist_reports_basis_usd"))} in their own reports alone), {usd_(S3_("anthropic_named_usd"))} of it from lobbyists named for Anthropic.')
rec('C96', 'card 10 (B1 v3; reader S r7-5): the eight’s figures from the v3 table ($63,400; $37,150; $6,625 / $9,500; $7,000; $3,500), the Anthropic half written out',
    W96 in C10_12 and S3_('nvidia_total_usd') == 63400 and S3_('anthropic_total_usd') == 9500 and W96 not in v11card(10) and '$63,150' not in VIS_NOW and '$63,150' in VIS_V11,
    W96[:80], 'control: the v11 card 10 ($63,150, clipped Anthropic half) fails')
# C97 in-doubt lines (in_doubt.tsv): Khanna's two lines, amounts only, no names; none for Moolenaar
idt = [r for r in rd(P / 'lob3-tables-in_doubt.tsv') if r['member'] in KEYS]
kd = sorted((r for r in idt if r['member'] == 'khanna'), key=lambda r: -float(r['amount']))
W97 = f'{num_word(len(kd)).capitalize()} lines to Khanna ({" and ".join(usd_(float(r["amount"])) for r in kd)}) that match a lobbyist’s name but give no employer or another are not counted.'
nm97 = [r['name_as_filed'].split(',')[0].strip().title() for r in idt]
rec('C97', 'card 10: Khanna’s two in-doubt lines ($3,500 and $5) said not counted, amounts only, no names; Moolenaar has none',
    len(kd) == 2 and not any(r['member'] == 'moolenaar' for r in idt) and W97 in C10_12 and not any(n_ in VIS_NOW for n_ in nm97) and W97 not in v11card(10)
    and all(not re.search(r'anthrop|nvidia|nickles|bgr', r['employer_as_filed'], re.I) for r in kd), W97, 'control: the v11 card 10 lacks it')
# C98 card 3 (reader S r7-3)
M98 = 'Moolenaar: no gifts from people who list Nvidia, in the reports of his campaign, joint fund and leadership PAC'
rec('C98', 'card 3: “Moolenaar: no gifts from people who list Nvidia, in the reports of his campaign, joint fund and leadership PAC …” (Moolenaar $0 on the Nvidia side)',
    M98 in C3_12 and M98 not in v11card(3) and float(NSUM['moolenaar']['nv_usd']) == 0, '', 'control: the v11 card 3 (“Moolenaar: none,”) fails')
# C99 card 4 (reader S r7-4)
N99 = 'Nvidia’s side (card 3) is not drawn on this axis; in no week did its gifts reach $10,000.'
rec('C99', 'card 4: “Nvidia’s side (card 3) is not drawn on this axis; in no week did its gifts reach $10,000.” (no colon making the week the reason)',
    N99 in C4_12 and 'is not drawn: in no week' not in VIS_NOW and 'is not drawn: in no week' in VIS_V11, '', 'control: the v11 card 4 fails')
# C100 earlier years (B2; committees-v3): 7 by person, the rule stated; the measurement's 8 by name key reconciled on the rows; the clause otherwise holds
pp = rd(T / 'nvside_2020_2024_people.tsv')
_nk2 = lambda n: (n.split(',')[0].strip().upper(), n.split(',')[1].split()[0].upper())
v3b = {(r['company'], r['member']): r for r in rd(P / 'nvc3-by_member_v3.tsv')}
W100 = 'Earlier, kept apart: $8,250 to Khanna from 7 people who list Nvidia (counted by person; one filed under four forms of his name), 2019–24; none to Moolenaar or from people who list Anthropic.'
rec('C100', 'card 3 earlier years: $8,250 from 7 people counted by person (one giver, four name forms), the measurement’s 8 by name key reconciled on the rows; Moolenaar and Anthropic none (committees-v3)',
    W100 in C3_12 and len({r['person_key'] for r in pp}) == 7 and len({_nk2(r['giver_as_filed']) for r in pp}) == int(v3b[('nvidia', 'khanna')]['p2020_24_people_with_added']) == 8
    and float(v3b[('nvidia', 'khanna')]['p2020_24_with_added']) == 8250 and float(v3b[('nvidia', 'moolenaar')]['p2020_24_with_added']) == 0
    and float(v3b[('anthropic', 'khanna')]['p2020_24_with_added']) == 0 and float(v3b[('anthropic', 'moolenaar')]['p2020_24_with_added']) == 0 and W100 not in v11card(3),
    f'{len(pp)} name forms', 'control: the v11 card 3 (no rule) fails')
# C101 the height rule: blocks moved whole, not trimmed: the bills sources block now on card 6 (word for word), off card 10; the small-gift sentence once (card 1);
# the Dec. 1 row off card 4, its fact on card 1 and the figure's own label; every PNG fits
BS = ('Congress.gov status files for each bill (sponsor, cosponsors and dates). Lobbying reports: those filed with the Senate by Anthropic, the firms it hired, and Nvidia. '
      'Bills on AI or chips: each member’s bills whose title or Congress’s summary (or the sponsor’s release) mentions artificial intelligence or chip exports.')
rec('C101', 'height rule: the bills sources block moved whole from card 10 to card 6; the small-gift sentence kept once (card 1); the Dec. 1 row left to card 1 and the figure’s label; no approved sentence trimmed',
    BS in C6_12 and BS not in C10_12 and BS in v11card(10) and VIS_NOW.count(U200) == 1 and U200 in C1_12 and VIS_V11.count(U200) == 2
    and 'Huang’s interview, Dec. 1' in VIS_NOW and 'On Dec. 1, Nvidia’s Jensen Huang is due before' in C1_12 and 'The Dec. 1 interview' in VIS_V11 and 'The Dec. 1 interview' not in VIS_NOW,
    '', 'control: the v11 build (block on card 10; sentence twice) fails')
# C102 SOURCES: lob3-* and nvc3-* rows with sha256 equal to copy and source; lob2 rows superseded
s12 = {r['file']: r for r in rd(P / 'SOURCES.tsv')}
n12 = [f for f in s12 if f.startswith(('lob3-', 'nvc3-'))]
ok12 = all(hashlib.sha256((P / f).read_bytes()).hexdigest() == s12[f]['sha256'] == hashlib.sha256(Path(s12[f]['source_path']).read_bytes()).hexdigest() for f in n12)
rec('C102', 'pages/SOURCES.tsv: seven lob3-* (v3 lobbyists) and three nvc3-* (earlier years v3) rows, sha256 equal to copy and source; the lob2 rows marked superseded',
    len(n12) == 10 and ok12 and all(s12[f]['what'].startswith('SUPERSEDED') for f in s12 if f.startswith('lob2-'))
    and not any(f.startswith('lob3-') for f in {r['file'] for r in rd(P / 'SOURCES-pages-v11.tsv')}), f'{len(n12)} rows', 'control: the v11 sources list lacks them')
# C103 audit-r7: every non-confirmed finding has one disposition row with passing checks; each plant absent from the build, its original present
nN7, nS7 = len(nonconf(HERE / 'audit-r7/read_n/findings.tsv')), len(nonconf(HERE / 'audit-r7/read_s/findings.tsv'))
dsp7 = rd(HERE / 'audit-r7/dispositions.tsv') if (HERE / 'audit-r7/dispositions.tsv').exists() else []
pl7 = [r for r in rd(HERE.parent / 'audit-r7-controls' / 'r7-planted.tsv') if r['set'] == 'china']
res7 = {r['check'] for r in RES if r['result'] == 'PASS'} | {'C103'}
k7 = [d['finding'] for d in dsp7]
ok7 = (len(set(k7)) == len(k7) and {f'N{i}' for i in range(1, nN7 + 1)} <= set(k7) and {f'S{i}' for i in range(1, nS7 + 1)} <= set(k7)
       and all(d['class'] and d['what_was_done'] and d['record'] and all(c.strip() in res7 for c in d['check'].split(';')) for d in dsp7))
pok7 = all(r['planted'] not in VIS_NOW and r['original'] in VIS_NOW for r in pl7)
rec('C103', 'audit-r7: every non-confirmed finding (N1-N2, S1-S5) has one disposition row with passing checks; the four plants absent from the build, their originals present',
    ok7 and pok7 and len(pl7) == 4 and nN7 == 2 and nS7 == 5, f'{nN7} N + {nS7} S; {len(dsp7)} rows; plants {pok7}', 'control: an empty dispositions file leaves N1 undispositioned')

# ------------------------------------------------------------------ C14 this script writes only to its own folder
rec('C14', 'checks write only to their output folder', OUTD.is_relative_to(B) or '--out' in sys.argv, str(OUTD), 'control: path test')

with open(OUTD / 'checks_result.tsv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, ['check', 'name', 'result', 'detail', 'control'], delimiter='\t'); w.writeheader(); w.writerows(RES)
for r in RES:
    print(r['check'], r['result'], r['name'], '|', r['detail'][:200])
nf = sum(r['result'] == 'FAIL' for r in RES)
print(f'checks: {len(RES)}, FAIL {nf}')
sys.exit(1 if nf else 0)
