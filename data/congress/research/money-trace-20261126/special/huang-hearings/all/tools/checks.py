"""Checks for the combined hearing set (all eight leaders), each with a planted control that must fail. Reads build/, tables/, pages/ and the
project's read-only inputs; writes only to --out (default build/checks).
Run: python3 -I tools/checks.py [--out DIR]     last line: "checks: N, FAIL k"
C1  totals three ways: gifts.tsv sums = members.tsv (rankings.tsv) = facts.tsv; people and gift counts; the eight sum to all_usd
C2  every number token on every card is registered for that card; every registered fact/cell re-derives to the printed text
C3  every quotation (4+ words in curly quotes) is word for word in a saved page here or in posts_all.tsv
C4  no street address, email or phone number on any card
C5  card count <= 20; every PNG 1290 px wide, <= 3300 px tall, newer than its HTML
C6  headlines equal story.tsv
C7  timeline dots: one per gift, sums equal each member's total, rings only on joint-committee gifts
C8  where-it-ended-up bars equal where.tsv and sum to each member's total
C9  every contact and landmark passage is on its saved page
C10 tools never read the posts study's stance column
C11 every counted giver of $300 or more is named (cards 6-8); givers under $300 folded, unnamed
C12 bill report counts equal the project's either-chamber rule, read fresh from M/bills/companion_counts.tsv (own number where no companion)
C13 every full date printed (Month D, YYYY) is a date in this set's tables
C14 no headline sets money beside a sequence word (after, before, days, within, ahead of)
C15 Dec. 1 is never called a hearing; the Banking appearance is
C16 this script wrote nothing outside its output folder
C17 a quotation cut at either end carries an ellipsis there (headlines too)\nC18 the v4 footer rests on audit-v2/dispositions.tsv and audit-xcheck/dispositions.tsv\nC19 every drawn timeline mark within 7 days of its date\nC20 the Nov. 4/5 letter is the chairmen's first joint letter, not the first letter to Huang (xcheck X03, X01, X02; control: the v3 build)\nC21 card 5's Crawford note carries Buchanan's statement word for word and the witness listing (xcheck X07; control: the v3 build)\nC22 the sibling-set statements of X04 and X05 are absent; every records.tsv passage is on its saved page\nC23 every printed rank equals M/rankings.tsv
v5 (audit-v4 dispositions; each control is the v4 build or the audit copies): C24 employer wording; C25 card 5 count rule; C27 Huang's resignation and
reinstatement; C28 Khanna's memo-line reattribution disclosed; C29 the $50 ActBlue dating; C30 card 2 figure (year label, post counts, flag); C31 no internal
labels; C32 one name each (chair, China committee, joint fundraising committee); C33-Fxx one wording fix each; C34 the scoped negatives' controls;
C35 the four planted faults absent and the true text present; C36 sibling statements agree with the sibling sets' current versions
v6 (R200, a reattribution counts for the person it names; each control is the v5 build): C28 rewritten (the reattribution counted and said so); C37 Khanna's figures
equal M/rankings.tsv on every card that prints them, and the two reattributed lines are drawn and summed once; C38 one basis for the GAIN AI Act reports without a
number (cards 4, 16); C39 statements shared with Banking v5 (June 11 attribution, Huang's resignation line) and Intelligence v6 (GAIN AI Act) agree
v7 (audit-r3 and the session's rulings a-j; each control is the v6 build unless stated): C14 sequence words refined; C18 new footer; C23 ranks recomputed; C25 card 5 by the
committee's account; C27/C47 Nvidia's filings once; C31 internal labels widened; C36/C39 no longer read sibling builds in flux; C41 Anthropic's PAC; C42 card 11 folded;
C43 card 2 bunching headline; C44 card 5 incident; C46 one fill/shape one meaning; C48 Tao Lin, Oct. 21; C49 basis difference stated; C50 plain words, chairs' order;
C51 the r3 planted faults absent; C52 tables not stale; C53 every lane mark inside its lane
v8 (Nvidia's side; controls v7 unless stated): C23/C37/C42/C48/C51/F28 adapted to the fold of v7 card 12 and the new card 7 phrase; C54 card 1 Nvidia; C55 Nvidia figures = N;
C56 Nvidia PAC; C57 trade-group PACs; C58 bills, Nvidia reports; C59 largest lines on filings; C60 fold; C61 no "independent audit"; C62 pair_compare re-run; C63 Khanna place; C64 NRSC
v9 (reader round 4, lobbyists, small-gift sentence; controls v8 unless stated): current cards read under v8 numbers (page 13 = key L); C65 card 4; C66 card 3; C67 transcript;
C68 card 11; C69 cycles; C70 card 9 pointer; C71 lobbyists card; C72 small-gift sentence; C73 lobbyist lines, $9,500; C74 all_summary; C75 r4 planted; C76 r4 dispositions; C77 lobbyist totals = sum of per-member cells"""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import argparse, csv, html, os, re, sys, time
from datetime import date
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parents[1]; T = HERE / 'tables'; B = HERE / 'build'; PG = HERE / 'pages'
ROOT = HERE.parents[4]; M = ROOT / 'research' / 'money-trace-20261126'
sys.path.insert(0, str(HERE / 'tools'))
ap = argparse.ArgumentParser(); ap.add_argument('--out', default=str(B / 'checks')); A = ap.parse_args()
OUT = Path(A.out).resolve(); OUT.mkdir(parents=True, exist_ok=True)
csv.field_size_limit(10 ** 9)
POSTS = ROOT / 'research' / 'posts-study-20261126' / 'posts_all.tsv'
def rd(p): return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))
def norm(s):
    s = html.unescape(s).replace(' ', ' ').replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"').replace('–', '-').replace('—', '-')
    return re.sub(r'\s+', ' ', s).strip()
RES = []
def check(cid, what, fn):
    real = fn(False); planted = fn(True)
    ok = (not real) and bool(planted)
    RES.append((cid, what, 'PASS' if ok else 'FAIL', len(real), 'caught' if planted else 'NOT CAUGHT', '; '.join(map(str, real[:5]))))
before = {p: p.stat().st_mtime for p in HERE.rglob('*') if p.is_file() and OUT not in p.parents and '__pycache__' not in p.parts}
from numfmt import FMT, MON
F = {}
for r in rd(T / 'facts.tsv'):
    v = r['value']
    try: F[r['key']] = int(v) if re.fullmatch(r'-?\d+', v) else float(v)
    except ValueError: F[r['key']] = v
cards = rd(B / 'cards_text.tsv'); nums = rd(B / 'card_numbers.tsv'); MEM = {r['key']: r for r in rd(T / 'members.tsv')}; KEYS = list(MEM)
# v9: the lobbyists' card is page 13; the checks written for 16 cards keep their numbering by reading the current cards under their v8 numbers
# (page 13 -> key 'L'; pages 14-17 -> 13-16), so every older control (v3-v8 builds, numbered as then) compares like with like
def _old(n): n = int(n); return str(n) if n < 13 else ('L' if n == 13 else str(n - 1))
def newpage(name): n = int(name.split('-')[1].split('.')[0]); return f'all-{n if n < 13 else n + 1}.html'
CT = {_old(c['card']): c['text'] for c in cards}; CH = {_old(c['card']): c['headline'] for c in cards}

def c1(pl):
    g = rd(T / 'gifts.tsv'); ff = dict(F); p = []
    if pl: ff['mast_counted_usd'] = 57500.0
    for k in KEYS:
        s1 = sum(float(x['usd']) for x in g if x['member'] == k); s2 = float(MEM[k]['counted_usd']); s3 = ff[f'{k}_counted_usd']
        if not (abs(s1 - s2) < .01 and abs(s1 - s3) < .01): p.append((k, s1, s2, s3))
        if int(MEM[k]['people']) != len({x['person_key'] for x in g if x['member'] == k}) or int(MEM[k]['gifts']) != sum(1 for x in g if x['member'] == k): p.append((k, 'counts'))
    rk = {r['key']: r for r in rd(M / 'rankings.tsv')}
    for k in KEYS:
        if abs(float(rk[k]['counted']) - float(MEM[k]['counted_usd'])) > .01: p.append((k, 'rankings.tsv'))
    if abs(sum(ff[f'{k}_counted_usd'] for k in KEYS) - ff['all_usd']) > .01: p.append('all_usd')
    return p
check('C1', 'totals agree three ways and with rankings.tsv', c1)

FMT2 = dict(FMT)
def dlong(s): d = date.fromisoformat(str(s)); return f'{MON[d.month - 1]} {d.day}, {d.year}'
FMT2['dlong'] = dlong; FMT2['dshort'] = lambda s: f'{MON[date.fromisoformat(str(s)).month - 1]} {date.fromisoformat(str(s)).day}'
FMT2['word'] = lambda v: ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen', 'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen', 'twenty'][int(v)]
FMT2['Word'] = lambda v: FMT2['word'](v).capitalize(); FMT2['pct0'] = lambda v: f'{100 * float(v):.0f}%'
DATE_RX = re.compile(r'\b(?:Jan\.|Feb\.|March|April|May|June|July|Aug\.|Sept\.|Oct\.|Nov\.|Dec\.|January|February|August|September|October|November|December)'
                     r'(?:\s+\d{1,2}(?!\d)(?:\s*(?:[–-]|&|and)\s*(?:[A-Z][a-z]+\.?\s+)?\d{1,2}(?!\d))?)?(?:(?:st|nd|rd|th))?(?:,?\s+\d{4}(?!\d))?')
SKIP_RX = re.compile(r'H\.R\.\s*\d+|S\.\s*\d+|\bQ\d\b|\bcards? \d+(?: and \d+)?|\d+ / \d+|x\.com/\S+|\b(?:19|20)\d\d\b|\d+(?:st|nd|rd|th)\b|\bF3X\b|Schedule [AB]|\b\d{1,2}:\d\d(?::\d\d)?\b')
TOKEN_RX = re.compile(r'(?<![A-Za-z\d])[$−-]?\d[\d,]*(?:\.\d+)?(?:%|k\b| million\b)?')
def tokens(text):
    t = re.sub(r'“[^”]*”', ' ', text); t = DATE_RX.sub(' ', t); t = SKIP_RX.sub(' ', t)
    return [m.group(0).rstrip(',.') for m in TOKEN_RX.finditer(t)]
def rederive(r):
    k, ref, fmt = r['kind'], r['ref'], r['fmt']
    if k == 'fact': return FMT2[fmt](F[ref])
    if k == 'cell':
        tb = ref.split(' :: ')[0]
        if ' :: first :: ' in ref or ' :: last :: ' in ref:
            col = ref.split(' :: ')[-1]; vals = sorted(x[col] for x in rd(T / tb)); return FMT2[fmt](vals[0 if ' :: first :: ' in ref else -1])
        _, wh, col = ref.split(' :: '); w = dict(x.split('=', 1) for x in wh.split(' && '))
        rows = [x for x in rd(T / tb) if all(x[a] == b for a, b in w.items())]
        return FMT2[fmt](rows[0][col]) if rows else None
    return r['printed']
def c2(pl):
    p = []; cs = [dict(c) for c in cards]; ns = [dict(n) for n in nums]
    if pl: cs[0]['text'] += ' 4,321 more'; ns[0] = dict(ns[0], printed='$340,500') if ns[0]['kind'] != 'literal' else ns[0]; ns.append(dict(ns[-1], kind='fact', ref='all_usd', fmt='usd', printed='$340,500'))
    for n in ns:
        if n['kind'] in ('fact', 'cell') and rederive(n) != n['printed']: p.append(('rederive', n['card'], n['printed'], n['ref']))
    for c in cs:
        reg = {n['printed'] for n in ns if n['card'] == c['card']}
        reg |= {x.lstrip('#$') for x in reg} | {re.sub(r'^#', '', x) for x in reg}
        for tk in tokens(c['text']):
            if tk not in reg and tk.lstrip('$#') not in reg: p.append(('unregistered', c['card'], tk))
    return p
check('C2', 'every printed number registered and re-derived', c2)

PT = {}
for r in csv.DictReader(open(POSTS, newline='', encoding='utf-8'), delimiter='\t'):
    if r['bioguide'] in {m['bioguide'] for m in MEM.values()}: PT[r['url']] = r['text']
CORPUS = norm(re.sub(r'\s*\[\d{1,2}:\d\d:\d\d\]\s*', ' ', ' | '.join((PG / 'txt' / f).read_text(errors='replace') for f in os.listdir(PG / 'txt'))) + ' | ' + ' | '.join(PT.values()))   # v9: transcript time stamps are not words
def c3(pl):
    p = []; texts = [c['text'] for c in cards] + (['“Huang agreed to testify in public on Dec. 1”'] if pl else [])
    for t in texts:
        for q in re.findall(r'“([^”]+)”', t):
            if len(q.split()) < 4: continue
            qq = norm(q.replace('…', '')).rstrip('.,')
            if qq not in CORPUS: p.append(q[:60])
    return p
check('C3', 'quotations word for word in saved pages or posts', c3)

ADDR = re.compile(r'\b\d{2,5}\s+[A-Z][a-z]+\s+(?:Street|St\.|Avenue|Ave\.|Road|Rd\.|Boulevard|Blvd\.|Lane|Drive|Dr\.)|[\w.]+@[\w.]+\.\w+|\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}')
def c4(pl):
    texts = [c['text'] for c in cards] + (['Write to 535 Mission Street or call 415-555-0100'] if pl else [])
    return [m.group(0) for t in texts for m in ADDR.finditer(t)]
check('C4', 'no street address, email or phone', c4)

from PIL import Image
def c5(pl):
    pngs = sorted(B.glob('all-*.png'), key=lambda x: int(x.stem.split('-')[1])); p = []
    sizes = [Image.open(x).size for x in pngs] + ([(1290, 3420)] if pl else [])
    if not (1 <= len(cards) <= 20) or len(pngs) != len(cards): p.append(('count', len(cards), len(pngs)))
    p += [s for s in sizes if s[0] != 1290 or s[1] > 3300]
    p += [('png older', x.name) for x in pngs if x.stat().st_mtime < (B / f'{x.stem}.html').stat().st_mtime - 1]
    return p
check('C5', 'card count <= 20; PNGs 1290 wide, <= 3300 tall, newer than HTML', c5)

def c6(pl):
    st = rd(HERE / 'story.tsv'); hs = [c['headline'] for c in cards]
    if pl: hs = hs[:-1] + ['Sources']
    return [(a['card'], a['headline'][:40]) for a, b in zip(st, hs) if a['headline'] != b] + ([('n', len(st), len(hs))] if len(st) != len(hs) else [])
check('C6', 'headlines equal story.tsv', c6)

def c7(pl):
    d = rd(B / 'dots.tsv'); g = rd(T / 'gifts.tsv'); p = []
    if pl: d = d[1:]
    for k in KEYS:
        s = sum(float(x['usd']) for x in d if x['member'] == k)
        if abs(s - F[f'{k}_counted_usd']) > .01 or sum(1 for x in d if x['member'] == k) != F[f'{k}_gifts']: p.append((k, s))
    jt = {(x['member'], x['seq']) for x in g if x['joint'] == '1'}
    p += [(x['member'], x['seq']) for x in d if (x['shape'] == 'ring') != ((x['member'], x['seq']) in jt)]
    ra = {(x['member'], x['seq']) for x in g if x.get('reattributed') == 'yes'}
    p += [('reattr shape', x['member'], x['seq']) for x in d if (x['shape'] == 'reattr') != ((x['member'], x['seq']) in ra)]
    n_svg = len(re.findall(r'data-seq="', (B / 'all-2.html').read_text()))
    if n_svg != len(g): p.append(('svg dots', n_svg))
    html2 = (B / 'all-2.html').read_text(); reps = {r['uuid'] for r in rd(T / 'reports.tsv')}
    marks = re.findall(r'data-report="([^"]+)"', html2)
    if pl: marks = marks[:4]
    if sorted(marks) != sorted(reps): p.append(('report marks', len(marks), len(reps)))
    return p
check('C7', 'timeline dots: one per gift, sums equal totals, rings = joint; one mark per lobbying report', c7)

def c8(pl):
    bars = [b for b in rd(B / 'bars.tsv') if b['kind'] != 'counted']; wh = {(r['member'], r['kind']): float(r['usd']) for r in rd(T / 'where.tsv')}; p = []
    if pl: bars = [dict(bars[0], usd='48000.00')] + bars[1:]
    for b in bars:
        if abs(wh[(b['member'], b['kind'])] - float(b['usd'])) > .01: p.append((b['member'], b['kind']))
    for k in KEYS:
        if abs(sum(float(b['usd']) for b in bars if b['member'] == k) - F[f'{k}_counted_usd']) > .01: p.append((k, 'sum'))
    cb = [b for b in rd(B / 'bars.tsv') if b['kind'] == 'counted']
    p += [b['member'] for b in cb if abs(float(b['usd']) - F[b['member'] + '_counted_usd']) > .01]
    return p
check('C8', 'where-it-ended-up bars equal where.tsv and the totals', c8)

def c9(pl):
    rows = [(r['eid'], r['pages'], r['passage']) for r in rd(T / 'contacts.tsv')] + [(r['lid'], r['page'], r['passage']) for r in rd(T / 'landmarks.tsv') if r['page']]
    if pl: rows.append(('X', rows[0][1], 'Chairman Mast hosted a public hearing with Jensen Huang'))
    p = []
    for i, pages, passage in rows:
        for pgn, ps in zip(pages.split(' || '), passage.split(' || ')):
            if norm(ps).rstrip('.') not in norm((PG / 'txt' / (pgn + '.txt')).read_text(errors='replace')): p.append(i)
    return p
check('C9', 'contact and landmark passages on their pages', c9)

def c10(pl):
    srcs = {p.name: p.read_text() for p in (HERE / 'tools').glob('*.py') if p.name != 'checks.py'}
    if pl: srcs['x.py'] = "r['stance']"
    return [n for n, s in srcs.items() if re.search(r"\[['\"]stance(_basis)?['\"]\]", s)]
check('C10', 'the posts stance column is never read', c10)

def c11(pl):
    gv = rd(T / 'givers.tsv'); shown = rd(B / 'givers_shown.tsv'); p = []
    if pl: shown = shown[1:]
    want = {r['person_key'] for r in gv if float(r['usd']) >= 300}
    multi = {r['person_key'] for r in gv if int(r['members_n']) > 1}; kh = {r['person_key'] for r in gv if float(r['to_khanna']) >= 300}
    got = {r['person_key'] for r in shown}
    p += [('not named', k) for k in want - got] + [('named but folded or not counted', k) for k in got - want]
    p += [('card 6 misses', k) for k in multi - {r['person_key'] for r in shown if r['card'] == '6'}]
    p += [('card 7 misses', k) for k in kh - {r['person_key'] for r in shown if r['card'] == '7'}]
    text = {c['card']: c['text'] for c in cards}
    p += [('name not printed', r['name']) for r in shown if r['name'] not in text[r['card']]]
    small = [r['name'] for r in gv if float(r['usd']) < 300]
    p += [('folded giver printed', n) for n in small if any(n in t for t in text.values())]
    return p
check('C11', 'every counted giver of $300+ named as filed; folded givers unnamed', c11)

def c12(pl):
    cc = rd(M / 'bills' / 'companion_counts.tsv'); mnb = rd(M / 'bills' / 'member_named_bills.tsv'); p = []
    bills = rd(T / 'bills.tsv')
    if pl: bills = [dict(b, anthropic_reports='2') if b['family'] == 'AI OVERWATCH Act' else b for b in bills]   # the banking v1 count (S. 4456, Senate number only)
    for b in bills:
        c = [r for r in cc if r['family'] == b['family']]
        want = c[0]['a_either'] if c else [r for r in mnb if r['bill'] == (b['house'] or b['senate'])][0]['reports']
        if want != b['anthropic_reports']: p.append((b['family'], b['anthropic_reports'], want))
    printed = [n for n in nums if n['ref'].startswith('bills.tsv') and n['ref'].endswith(':: anthropic_reports')]
    if not printed: p.append('no report count printed')
    return p
check('C12', 'bill report counts on the either-chamber rule', c12)

def c13(pl):
    have = set()
    for f in T.glob('*.tsv'):
        if f.name in ('chamber_counted.tsv',): continue
        have |= set(re.findall(r'\d{4}-\d\d-\d\d', f.read_text()))
    have = {dlong(x) for x in have}
    texts = [c['text'] for c in cards] + (['on July 4, 2026 a gift'] if pl else [])
    rx = re.compile(r'\b(?:Jan\.|Feb\.|March|April|May|June|July|Aug\.|Sept\.|Oct\.|Nov\.|Dec\.) \d{1,2}, \d{4}')
    fixed = {'Nov. 26, 2026', 'Nov. 30, 2026'}   # filings-on-file date, build date
    return sorted({m.group(0) for t in texts for m in rx.finditer(t) if m.group(0) not in have and m.group(0) not in fixed})
check('C13', 'every full date printed is in the tables', c13)

def c14(pl):
    hs = [c['headline'] for c in cards] + (['$52,000 came in the 13 days after the meeting'] if pl else [])
    # v7: "days" alone is allowed (card 2 counts the days that hold the gifts); a sequence word beside money is not
    return [h[:50] for h in hs if '$' in h and re.search(r'\b(after|before|within|ahead of|days (?:after|before|of the))\b', h, re.I)]
check('C14', 'no headline sets money beside a sequence word', c14)

def c15(pl):
    texts = [c['text'].replace('huang-hearings-eight-leaders', '') for c in cards]   # v7: the repository's name in the footer (ruling 5) is not a label
    if pl: texts = [c['text'] for c in rd(HERE / 'build-v1' / 'cards_text.tsv')]   # control: the v1 build ("the Huang hearings" in every header)
    p = [m.group(0) for t in texts for m in re.finditer(r'Dec\. 1(?:,? 2026)?[^.;:]{0,25}\bhearing\b|\bhearing (?:on|of) Dec\. 1\b|\b[Hh]earings\b', t)]
    for h in sorted(B.glob('all-*.html')):
        if not pl and re.search(r'\b[Hh]earings\b', re.sub(r'<[^>]+>', ' ', h.read_text()).replace('huang-hearings-eight-leaders', '')): p.append(('html', h.name))
    if not any('Senate Banking hearing' in c['text'] or 'Banking Committee hearing' in c['text'] for c in cards): p.append('banking hearing not named')
    return p
check('C15', 'no "hearings" anywhere (header, labels, text); Dec. 1 is an interview, Dec. 3 a hearing', c15)

def c16(pl):
    after = {p: p.stat().st_mtime for p in HERE.rglob('*') if p.is_file() and OUT not in p.parents and '__pycache__' not in p.parts}
    if pl: after = dict(after); after[HERE / 'planted.txt'] = time.time()
    return [str(p) for p, m in after.items() if p not in before or before[p] != m]
check('C16', 'nothing written outside the output folder', c16)

def c17(pl):
    texts = [c['text'] for c in cards]
    if pl: texts = texts + ['“The American people need answers.”', '“Congress must immediately pass the AI OVERWATCH Act, Chip Security Act, MATCH Act, and Remote Access Security Act in the NDAA.”']
    p = []
    for t in texts:
        for q in re.findall(r'“([^”]+)”', t):
            q0 = q.strip()
            if len(q0.split()) < 4 or q0[0].islower(): continue   # fragments set in a sentence are not cut quotations
            body = q0.replace('…', '').strip(); n = norm(body).rstrip('.,'); ends, starts = [], []; i = CORPUS.find(n)
            while i >= 0:
                rest = CORPUS[i + len(n):].lstrip(); pre = CORPUS[:i].rstrip()
                ends.append(not rest or not (rest[0].isalnum() or (rest[0] == ',' and rest[1:2] != '"') or rest[0] in '-;'))
                starts.append(not pre or pre[-1] in '.?!"\'|:>/' or pre.endswith(('–', '-')))
                i = CORPUS.find(n, i + 1)
            if ends and not any(ends) and not q0.endswith('…'): p.append(('end', q0[:50]))
            if starts and not any(starts) and not q0.startswith('…') and body[:1].isupper(): p.append(('start', q0[:50]))
    return p
check('C17', 'cut quotations open or close with an ellipsis (headlines too)', c17)

FOOT = 'Built Nov. 30, 2026. Records, checks and every correction: github.com/kevinnbass/huang-hearings-eight-leaders'
def c18(pl):
    p = []
    files = sorted((HERE / 'build-v6').glob('all-*.html')) if pl else sorted(B.glob('all-*.html'))
    for h in files:
        t = html.unescape(re.sub(r'<[^>]+>', ' ', h.read_text())); t = re.sub(r'\s+', ' ', t)
        if FOOT not in t: p.append(('footer missing', h.name))
        if re.search(r'Independently audited|\bv\d\b|Draft, not independently', t): p.append(('version or audit label', h.name))
    return p
check('C18', 'footer: built date and the repository line on every card; no version label, no audit claim (ruling 5; control: v6 build)', c18)

def c19(pl):
    import json as _j
    from datetime import date as _d
    def shifts(html, ax):
        out = []
        for dte, x, axis in re.findall(r'data-date="(\d{4}-\d\d-\d\d)" data-x="([\d.]+)" data-axis="(main|detail)"', html):
            a0, a1, x0, x1 = ax[axis]; a0, a1 = _d.fromisoformat(a0), _d.fromisoformat(a1); per = (x1 - x0) / (a1 - a0).days
            out.append((abs(float(x) - (x0 + per * (_d.fromisoformat(dte) - a0).days)) / per, dte))
        return out
    ax = _j.loads((B / 'axis.json').read_text()); p = []
    sh = shifts((B / 'all-2.html').read_text(), ax)
    if len([1 for _ in re.finditer(r'data-seq="', (B / 'all-2.html').read_text())]) != F['gifts_n']: p.append('gift marks')
    if pl:   # control: the v2 placement (circles' cx against their gifts' dates, same axis)
        g = {(r['member'], r['seq']): r['date'] for r in rd(T / 'gifts.tsv')}
        v2 = (HERE / 'build-v2' / 'all-2.html').read_text()
        sh = [(abs(float(cx) - (60 + 336 * (_d.fromisoformat(g[(m, q)]) - _d(2025, 2, 15)).days / (_d(2026, 12, 20) - _d(2025, 2, 15)).days)) / (336 / (_d(2026, 12, 20) - _d(2025, 2, 15)).days), g[(m, q)])
              for m, q, cx in re.findall(r'data-member="(\w+)" data-usd="[^"]+" data-seq="(\d+)">(?:<circle|<circle) cx="([\d.]+)"', v2)]
    p += [(round(d, 1), dte) for d, dte in sh if d >= 7.0]
    if not sh: p.append('no marks read')
    return p
check('C19', 'every drawn timeline mark within 7 days of its date (control: the v2 placement)', c19)

V3 = {c['card']: c['text'] for c in rd(HERE / 'build-v3' / 'cards_text.tsv')}
def c20(pl):
    t = CT if not pl else V3; p = []
    for c, x in t.items():
        for rx in (r'First letter to Huang', r'\bSecond letter\b', r'The letters to Huang were', r'\bfirst letter\b'):
            if re.search(rx, x): p.append((c, rx))
    if not re.search(r'Nov\. 4, 2026 The three chair(?:men|s)’ first joint letter \(released Nov\. 5\)|Nov\. 4, 2026 The three chairmen’s first joint letter \(released Nov\. 5\)', t['2']): p.append(('2', 'first joint letter row'))
    if 'Second joint letter' not in t['2']: p.append(('2', 'second joint letter row'))
    if 'April 16, 2025' not in t['14'] or 'Krishnamoorthi' not in t['14']: p.append(('14', 'April 16, 2025 letter'))
    ap = t['16'] + ' ' + (t['15'] if not pl else '')   # v12: the appearances block moved from the sources card to card 16 (old number 15)
    if 'closed-door briefing on Nov. 18' not in ap or 'April 16, 2025' not in ap: p.append(('16', 'first letter asked for a briefing'))
    return p
check('C20', 'Nov. 4/5 letter is the chairmen’s first joint letter; the April 16, 2025 letter stated (control: v3 build)', c20)

V5 = {c['card']: c['text'] for c in rd(HERE / 'build-v5' / 'cards_text.tsv')}; V5H = {c['card']: c['headline'] for c in rd(HERE / 'build-v5' / 'cards_text.tsv')}
V6 = {c['card']: c['text'] for c in rd(HERE / 'build-v6' / 'cards_text.tsv')}; V6H = {c['card']: c['headline'] for c in rd(HERE / 'build-v6' / 'cards_text.tsv')}
V4 = {c['card']: c['text'] for c in rd(HERE / 'build-v4' / 'cards_text.tsv')}; V4H = {c['card']: c['headline'] for c in rd(HERE / 'build-v4' / 'cards_text.tsv')}
# v9: CT, CH defined at the top under the v8 card numbers
def c21(pl):
    t = V4['5'] if pl else CT['5']; p = []
    if 'Nearby on the record' in t: p.append('Nearby on the record')
    for w in ('Crawford: no record of contact with Anthropic is among the pages saved', '(Not counted: a July 21, 2026 Intelligence Committee witness who describes himself as an outside advisor to AI and cybersecurity companies, Anthropic among them; the committee lists him under Johns Hopkins.)'):
        if w not in t: p.append(w[:40])
    if norm('an outside advisor to AI and cybersecurity companies, such as Anthropic.') not in norm((PG / 'txt' / 'repo--HHRG-119-IG00-Wstate-BuchananB-20260721.pdf.txt').read_text()): p.append('statement')
    ev = norm((PG / 'txt' / 'repo--119472.html.txt').read_text())
    if 'Anthropic' in ev or 'Johns Hopkins School of Advanced International Studies' not in ev: p.append('witness listing')
    if 'crawford' in {r['member'] for r in rd(T / 'contact_acts.tsv')}: p.append('count rule')
    return p
check('C21', 'card 5 Crawford note short and plainly not counted (audit F07; control: v4 build)', c21)

def c22(pl):
    texts = [x for k, x in CT.items() if k != 'L'] + (['Moolenaar has no joint fundraising committee; Nvidia’s lobbyists gave him $2,625'] if pl else [])   # v9: card 13 (key L) prints the lobbyist measure by script; C71/C77 check it
    p = [m.group(0) for x in texts for m in re.finditer(r'2,625|2,875|Victory Fund|no joint fundraising committee|neither has a joint|Nvidia’s (?:registered )?lobbyists', x)]
    rows = rd(T / 'records.tsv') + ([{'rid': 'X', 'pages': 'repo--119472.html', 'passage': 'Anthropic witness'}] if pl else [])
    for r in rows:
        for pg, ps in zip(r['pages'].split(' || '), r['passage'].split(' || ')):
            if norm(ps).rstrip('.') not in norm((PG / 'txt' / (pg + '.txt')).read_text(errors='replace')): p.append(r['rid'])
    return p
check('C22', 'sibling statements X04/X05 absent; records.tsv passages on their pages', c22)

def c23(pl):
    rk = {r['key']: r for r in rd(M / 'rankings.tsv')}; mem = {k: dict(v) for k, v in MEM.items()}; p = []
    if pl: mem = {r['key']: r for r in rd(HERE / 'tables-v6' / 'members.tsv')}; mem['crawford']['rank'] = '24'   # control: v6 rank_text copied the ranking's printed text
    t = {c['card']: c['text'] for c in cards}
    for k, m in mem.items():
        if m['rank'] != rk[k]['rank_counted']: p.append((k, m['rank'], rk[k]['rank_counted']))
        if float(m['counted_usd']) > 0:
            ch = [x for x in rk.values() if not x['is_candidate'] and x['chamber'] == rk[k]['chamber']]
            if int(m['rank']) != 1 + sum(1 for x in ch if float(x['counted']) > float(m['counted_usd']) + 1e-9): p.append((k, 'not the rank recomputed from the counted totals'))
            if m['rank_text'] != '#' + m['rank'] + (' (tied)' if m['rank_tied'] else ''): p.append((k, 'rank_text', m['rank_text']))
            for c in ('1',):   # v8: the v7 card 12 (all of Congress, with a rank list) is folded (cards_dropped.tsv); every rank stands on card 1
                if f'#{rk[k]["rank_counted"]}' not in t[c]: p.append((k, 'card ' + c))
    if re.search(r"printed_rank", (HERE / 'tools' / 'build_tables.py').read_text() + (HERE / 'tools' / 'build_cards.py').read_text()): p.append('a tool reads the printed-rank columns')
    return p
check('C23', 'every printed rank equals rankings.tsv rank_counted and the rank recomputed from the counted totals; rank_text from it, never the printed-rank columns (ruling h; control: tables-v6)', c23)

# ---------------------------------------------------------------- v5 checks (audit-v4); every control is the v4 build or the audit copies
def c24(pl):
    t, h = (V4, V4H) if pl else (CT, CH); p = []
    p += [(c, 'Anthropic’s employees') for c, x in t.items() if 'Anthropic’s employees' in x]
    if 'from people who list Anthropic as their employer' not in h['1']: p.append('card 1 headline')
    if F['givers_emp_field_n'] != F['people_n']: p.append('a counted giver never lists Anthropic as employer')
    if f'on {FMT2["word"](F["occ_only_lines"])} lines, all to Mast, his committee filed Anthropic in the occupation field' not in t['1'] or 'occupation field' not in t['16']: p.append('occupation-field lines not stated')
    return p
check('C24', 'employer wording true for every counted giver (audit F04)', c24)

def c25(pl):
    t, h = (V6, V6H) if pl else (CT, CH); p = []
    acts = rd(T / 'contact_acts.tsv')
    who_ = {a['member'] for a in acts if a['act'] != 'recipient'}
    wa = sum(1 for a in acts if a['member'] == 'warren' and a['act'] != 'recipient')
    want = f'Before Huang’s appearances, {FMT2["word"](len(who_))} of the eight had met, questioned, written to or spoken about Anthropic (Scott by the committee’s account); Warren {FMT2["word"](wa)} times, and Anthropic wrote to her'
    if pl: want = f'Before Huang, Anthropic: {FMT2["word"](len(who_))} of the eight have met, questioned, written to or spoken about the company (Scott by the committee’s account); Warren {FMT2["word"](wa)} times, and Anthropic wrote to her'   # v10: the v6 control keeps the v6 wording; the planted fault is the count rule below
    if h['5'] != want: p.append('headline')
    if 'Scott is counted by the committee’s account and the transcript: the release says he led the hearing; the automatic transcript has no speaker labels, but the witness’s words above, at 1:01:36, name him.' not in t['5']: p.append('Scott basis in the body')   # v9 (audit-r4 n, transcript 1:01:36)
    if 'at the committee’s AI hearing that Scott led, by the committee’s account, the opening questioner cites the letter; a witness later refers to “the question that Chairman Scott also led with, with respect to Alibaba and the anthropic distillation”' not in t['5']: p.append('June 10 line')
    if norm('Senate Banking Committee Chairman Tim Scott (R-S.C.) led a hearing') not in norm((PG / 'txt' / 'banking--banking_ai_release_20260611.html.txt').read_text(errors='replace')): p.append('release passage')
    return p
check('C25', 'card 5 headline read at once; Scott by the committee’s account and the transcript’s 1:01:36 line, the release passage on its page (ruling d; v9; control: v6)', c25)

def c27(pl):
    t = V6 if pl else CT; p = []
    rec = {r['rid']: r for r in rd(T / 'records.tsv')}
    for rid, w in (('R7', 'accepted the resignation of Jen-Hsun Huang'), ('R8', 'reinstated Jen-Hsun Huang')):
        if rid not in rec or norm(w) not in norm((PG / 'txt' / (rec[rid]['pages'] + '.txt')).read_text(errors='replace')): p.append(rid)
    line = 'its board accepted his resignation as president, chief executive and director on Nov. 11, 2026, and reinstated him on Nov. 22, 2026'
    where = [c for c, x in t.items() if line in x]
    if where != ['1']: p.append(('Nvidia line on cards', where))
    return p
check('C27', 'Huang’s resignation and reinstatement from Nvidia’s filings, once, on card 1 (ruling g; control: v6, twice)', c27)

def c28(pl):
    t = V5 if pl else CT; p = []
    if [r for r in rd(T / 'memo_lines.tsv') if r['person_counted'] == 'no']: p.append('a memo line of a person not counted')
    ra = rd(T / 'reattributions.tsv')
    if len(ra) != 2 or sum(float(r['usd']) for r in ra) != F['reattr_usd']: p.append('reattributions.tsv')
    usd = FMT['usd'](F['reattr_usd'])
    for c, w in (('7', 'A reattributed gift is counted for the person the committee’s report names (FEC rules treat it as that person’s contribution)'),
                 ('16', 'A reattributed gift counts for the person the committee’s report names (card 7)')):   # v11: the FEC-rule clause on card 7 only (height)
        if w not in t[c]: p.append(('rule stated', c))
    if f'{usd} of a spouse’s earlier gift, reattributed on {dlong(F["reattr_date"])}' not in t['16']: p.append(('card 16 line', usd))
    for c, x in t.items():
        for bad in ('Not in the count', 'is not in the count', 'not among the', 'The project’s count leaves memo lines out', 'Memo lines are not counted:'):
            if bad in x: p.append(('stale not-counted wording', c, bad))
    if 'Refund or reattribution will be made within 60 days' not in t['7'] or 'his next report, public from Dec. 3–4, 2026, may change it' not in t['7']: p.append('Jandali note')
    return p
check('C28', 'R200: the reattributed $7,000 counted for the person named, said on cards 7 and 16; the not-counted disclosures gone; Jandali note kept (control: v5)', c28)

def c29(pl):
    t = V4 if pl else CT; p = []
    for c in ('2', '16'):
        if not re.search(r'gift (?:is )?dated by ActBlue’s report, because the campaign did not list it on its own reports', t[c]): p.append(c)
    if 'Schedule A' in t['2'] or 'Schedule A' in t['16']: p.append('Schedule A wording')
    return p
check('C29', 'the $50 gift dated by ActBlue’s report, said on cards 2 and 16 (audit N5, N6)', c29)

def c30(pl):
    h = (HERE / 'build-v4' / 'all-2.html').read_text() if pl else (B / 'all-2.html').read_text(); p = []
    if 'Apr <tspan font-weight="700"' not in h: p.append('first year not labelled')
    if len(re.findall(r'data-posts="', h)) != sum(1 for k in KEYS if F['posts_' + k] > 0): p.append('post counts')
    fl = re.search(r'data-lid="E1" data-date="[^"]+" data-x="([\d.]+)" data-axis="detail"><path d="M[\d.]+,[\d.]+ L[\d.]+,[\d.]+ L([\d.]+)', h)
    h2 = re.search(r'data-lid="H1" data-date="[^"]+" data-x="([\d.]+)"', h)
    if not fl or not h2 or float(fl.group(2)) > float(fl.group(1)) or float(h2.group(1)) - 4.4 - float(fl.group(1)) < 2: p.append('flag overlaps the Nov. 4 mark')
    return p
check('C30', 'card 2: first year labelled, post counts beside the ticks, election flag clear of the Nov. 4 mark (audit F12; control: v4)', c30)

def c31(pl):
    t = V4 if pl else CT
    rx = r'rankings\.tsv|members\.sqlite|receiver ledger|R199|BILLSTATUS|Foreign Affairs set|Banking committee set|three-chairmen repository|counted basis|Schedule A|project’s|\bproject\b|sha256|fourth version|memo lines|itemis|Buchanan|ranking’s basis|derived, not a filing line'
    return [(c, m.group(0)) for c, x in t.items() for m in re.finditer(rx, x)]
check('C31', 'no internal labels on any card (audit F22; control: v4)', c31)

def c32(pl):
    t = V4 if pl else CT; p = []
    for c, x in t.items():
        y = re.sub(r'“[^”]*”', ' ', x)
        p += [(c, m.group(0)) for m in re.finditer(r'\b[Cc]hairm[ae]n\b|Select Committee on China|Scott’s fund|joint committee(?!s? (?:on|of))', y)]
    if 'The China committee is the House Select Committee on the Chinese Communist Party.' not in t['1']: p.append('China committee named on card 1')
    return p
check('C32', 'one name each: chair, the China committee, joint fundraising committee (audit F17-F19; control: v4, CCP unexplained)', c32)

W = [  # fix, card, must contain, must not contain (headline 'H' or text 'T')
    ('F03', '4', 'T', 'Money rows and bills sit side by side; neither is said to explain the other', None),   # v11 wording (height); same point
    ('F08', '14', 'T', 'Also on the record: Khanna shared', 'cuts the other way'),
    ('F10', '2', 'H', 'More than half of the $347,050 is dated on eight days', 'chip bills'),   # v7: superseded by ruling c (C43); v11: "just" dropped (r6 s7)
    ('F11', '2', 'T', 'a dot may sit up to about a week from its date', 'stack up and down'),
    ('F13', '13', 'T', 'Before Dec. 1 · in the chairs’ words', None),
    ('F13b', '14', 'T', 'Before Dec. 1 · in the ranking members’ words', None),
    ('F14', '14', 'H', 'Before Dec. 1, two ranking members:', 'three ranking'),
    ('F15', '13', 'H', 'The three House chairs who called Huang in: “The American people need answers on Mr. Huang and Nvidia’s role …”', 'Moolenaar'),
    ('F16', '13', 'T', 'Mast on Fox News (“The Story”), as quoted on Fox News’ live page', '(live page)'),
    ('F20', '9', 'T', 'A joint fundraising committee raises money for several committees at once and passes on each one’s share', None),
    ('F21', '1', 'T', 'Ranking member: the senior member of the minority party.', None),
    ('F24', '4', 'T', 'the BLADE Act, foreign adversaries extracting features', None),
    # F25, F26 (v7 card 12) retired in v8: the card is folded through cards_dropped.tsv; C60 checks the fold
    ('F27', '6', 'H', f'of the {FMT["usd"](F["all_usd"])} to these eight, {FMT["pct"](F["top3_share"])}', None),
    ('F28', '7', 'H', f'More people who list Anthropic gave to Khanna, {FMT2["word"](F["khanna_givers_n"])}, than to any other of the eight', None),   # v8: the giver phrase, beside Nvidia's 22
    ('F29', '10', 'T', 'The NRSC also reports $292,486.63 from five of the nine that reached it through nine other joint fundraising committees, none of them Scott’s.', 'memo lines'),
    ('F30', '10', 'H', 'Separately, three of the nine people who gave to Scott also gave $118,600 to the Senate Republicans’ party committee (NRSC), which he chairs; none of it is in the nine’s $75,000', 'Anthropic’s PAC'),
    ('F33', '5', 'T', 'Warren (Banking)', None),
]
def wcheck(fix, card, where, must, mustnot):
    def fn(pl):
        src = (V4H if where == 'H' else V4) if pl else (CH if where == 'H' else CT)
        x = src[card]; p = []
        if must not in x: p.append(('missing', must[:40]))
        if mustnot and mustnot in x: p.append(('present', mustnot))
        return p
    return fn
for fix, card, where, must, mustnot in W:
    check(f'C33-{fix}', f'card {card}: wording fix {fix} (control: v4)', wcheck(fix, card, where, must, mustnot))

def c34(pl):
    n = {(r['finding'], r['measure']): r for r in rd(T / 'negatives.tsv')}; p = []
    if pl: n[('N8', 'control: Meeks page found')] = dict(n[('N8', 'control: Meeks page found')], n='0')
    if n[('N8', 'control: Meeks page found')]['n'] != '1': p.append('N8 control not found')
    if n[('N8', 'Himes or Khanna said to take part')]['n'] != '0': p.append('N8 hit: card 1 sentence false')
    if int(n[('N9', 'control: Himes MeriTalk page (counted contact) found by the same kind of search')]['n']) < 1: p.append('N9 control')
    if any(not re.search(r'\.(csv|tsv)(\.txt)?$|selected\.txt$', x) for x in n[('N9', 'pages naming Crawford within 400 characters of Anthropic')]['pages'].split('; ') if x): p.append('N9: a page other than a table names Crawford near Anthropic: read it')
    return p
check('C34', 'scoped negatives N8, N9 measured, each with a control hit', c34)

def c35(pl):
    pt = rd(HERE / 'audit-v4' / 'audit-v4-planted.tsv'); p = []
    for r in pt:
        card = '1' if (r['card'] == '12' and not pl) else r['card']   # v7: card 12's rank list (a repeat of card 1) was dropped (audit-r3 s14); the rank stays on card 1
        txt = (open(HERE / 'audit-v4' / r['copy'] / f'all-{r["card"]}.html').read() if pl else (B / f'all-{card}.html').read_text())
        txt = html.unescape(re.sub(r'<[^>]+>', ' ', txt)); txt = re.sub(r'\s+', ' ', txt)
        if r['planted'] in txt: p.append(('planted present', r['card'], r['planted']))
        orig = r['original']
        if r['card'] == '6' and orig == '39.6%': orig = FMT['pct'](F['top3_share'])   # v6 (R200): the true share is recomputed from facts.tsv (the planted 36.9% stays false)
        if orig not in txt: p.append(('true text missing', r['card'], orig))
    return p
check('C35', 'the four planted faults absent, true text present (control: the audit copies)', c35)

def c36(pl):
    t = V4 if pl else CT; p = []
    ap = t['16'] + ' ' + (t['15'] if not pl else '')   # v12: appearances block on card 16 (old number 15)
    if not all(w in ap for w in ('first joint letter, dated Nov. 4 and released Nov. 5', 'closed-door briefing on Nov. 18', 'or a subpoena')): p.append('card 16 letters')
    if re.search(r'\b80 reports\b', ' '.join(t.values())): p.append('80 reports')
    if pl and 'chairs’ first joint letter' not in t['2']: p.append('v4 says chairmen')
    return p
check('C36', 'statements shared with the sibling sets agree with their current versions (hfac v5 dec1_role, hpsci v5; control: v4 wording)', c36)

def c37(pl):
    t, h = (V5, V5H) if pl else (CT, CH); p = []
    rk = {r['key']: r for r in rd(M / 'rankings.tsv')}['khanna']; usd = FMT['usd'](float(rk['counted']))
    if (F['khanna_counted_usd'], F['khanna_people'], F['khanna_gifts'], F['khanna_rank']) != (float(rk['counted']), int(rk['people']), int(rk['gifts']), int(rk['rank_counted'])): p.append('facts != rankings.tsv')
    if f'{usd} #{rk["rank_counted"]} of 433 House members · {rk["people"]} people' not in t['1']: p.append('card 1')
    if not re.search(f'More people (?:who list Anthropic )?gave to Khanna, {FMT2["word"](int(rk["people"]))},', h['7']) or f'All to Khanna {usd}' not in t['7']: p.append('card 7')
    if f'Khanna ranking member Anthropic {usd}' not in t['12']: p.append('card 12')   # v8: card 12 is Nvidia's side and prints Khanna's Anthropic figure beside Nvidia's
    if f'Khanna {usd}' not in t['2']: p.append('card 2 lane label')
    html2 = (HERE / 'build-v5' / 'all-2.html').read_text() if pl else (B / 'all-2.html').read_text()
    dots = rd(HERE / 'build-v5' / 'dots.tsv') if pl else rd(B / 'dots.tsv')
    ra = {(r['file'], r['tran']) for r in rd(M / 'reattributions_applied.tsv') if r['member'] == 'khanna' and r['kind'] == 'reattributed_in'}
    drawn = re.findall(r'data-reattr="(\d+):(\d+)"', html2)
    if sorted(drawn) != sorted(ra) or len(drawn) != len(set(drawn)): p.append(('reattr marks', drawn))
    g = {(x['member'], x['seq']): x for x in rd(T / 'gifts.tsv')}
    kd = [x for x in dots if x['member'] == 'khanna']
    if abs(sum(float(x['usd']) for x in kd) - float(rk['counted'])) > .01: p.append('khanna dots sum')
    rd_ = [x for x in kd if x['shape'] == 'reattr']
    if sorted((g[('khanna', x['seq'])]['filing_file'], g[('khanna', x['seq'])]['filing_tran']) for x in rd_) != sorted(ra): p.append('reattr dots')
    if 'gift reattributed from a spouse’s earlier gift' not in t['2']: p.append('legend')
    return p
check('C37', 'Khanna’s figures equal M/rankings.tsv on cards 1, 2, 7, 11, 12; the two reattributed lines drawn once as their own shape and summed once (control: v5 build)', c37)

def c38(pl):
    t = V5 if pl else CT; p = []
    g = rd(T / 'gain_nonum.tsv')
    if len(g) != 2 or {r['class'] for r in g} != {'in-house', 'outside'}: p.append('gain_nonum rows')
    w = ('Listed apart, not counted: two reports name the GAIN AI Act without a bill number: Anthropic’s own report for July–Sept. 2025, which names it as Senate amendment 3505 to S. 2296, '
         'and Aquia Group’s for Oct.–Dec. 2025, by name.')
    for c in ('4', '16'):
        if w not in t[c]: p.append(('basis sentence', c))
    for r in g:
        if norm(r['words_as_filed']) not in norm((PG / 'txt' / (r['page'] + '.txt')).read_text(errors='replace')): p.append(('words', r['uuid']))
    if re.search(r'more reports name the GAIN AI Act with no bill number|reports naming a bill without its number are stated apart', ' '.join(t.values())): p.append('old wording')
    return p
check('C38', 'one basis for the GAIN AI Act reports without a number, the same sentence on cards 4 and 16 (control: v5)', c38)

def c39(pl):
    t = V5 if pl else CT; p = []
    # v7: the sibling builds are being rebuilt in parallel (china v7, hfac v7, hpsci v7, banking v6): their wording is compared again after they land (ROUNDS.md)
    if 'Scott led, by the committee’s account' not in t['5']: p.append('card 5 June 11')
    rel = norm((PG / 'txt' / 'banking--banking_ai_release_20260611.html.txt').read_text(errors='replace'))
    if 'Chairman Scott Leads AI Hearing' not in rel or 'June 11, 2026' not in rel: p.append('release page')
    if 'one by name, one as Senate amendment 3505' in ' '.join(t.values()): p.append('old GAIN wording')
    return p
check('C39', 'June 11 attribution by the committee’s release, on its page (control: v5)', c39)


# ---------------------------------------------------------------- v7 checks (audit-r3, rulings a-j); each control is the v6 build unless stated
def c41(pl):
    t, h = (V6, V6H) if pl else (CT, CH); p = []
    pg = rd(T / 'pac_gifts.tsv')
    if sorted(r['member'] for r in pg) != ['crawford', 'himes', 'mast', 'meeks'] or abs(sum(float(r['usd']) for r in pg) - 8000) > .01: p.append('pac_gifts rows')
    for r in pg:
        for fil, tran in ((f'M--{r["pac_filing"]}.fec', r['pac_tran']), (f'M--{r["receiving_filing"]}.fec', r['receiving_tran'])):
            f = PG / 'txt' / (fil + '.txt')
            if not f.exists() or tran not in f.read_text(errors='replace'): p.append(('line not on saved page', fil, tran))
        for w in (dlong(r['sent']), dlong(r['received']), FMT['usd'](r['usd'])):
            if w not in t.get('11', ''): p.append(('card 11 lacks', r['member'], w))
    if not h.get('11', '').startswith(('Anthropic’s own PAC gave $8,000 to both Foreign Affairs and both Intelligence leaders, none to the China or Banking leaders', 'Anthropic’s own PAC gave $8,000 in all to the Foreign Affairs and Intelligence leaders, none to the China or Banking leaders')) and \
       'Anthropic’s own PAC gave $8,000 to both Foreign Affairs leaders and both Intelligence leaders, and nothing to the China committee’s or Banking’s' != h.get('11'): p.append('card 11 headline')
    if 'none of it is in the $347,050' not in t.get('11', ''): p.append('not in the total, said')
    if 'ANTHROPAC' in t['10'] or 'Anthropic’s PAC gave it' in h['10']: p.append('PAC row still on card 10')
    html2 = (HERE / 'build-v6' / 'all-2.html').read_text() if pl else (B / 'all-2.html').read_text()
    if len(re.findall(r'data-pac="', html2)) != 4: p.append('PAC marks on the timeline')
    if abs(sum(float(x['usd']) for x in rd(T / 'gifts.tsv')) - F['all_usd']) > .01 or F['all_usd'] != 347050: p.append('total changed')
    return p
check('C41', 'Anthropic’s PAC: four gifts, $8,000, both sides read from saved filings, on card 11 with sent and received dates, on the timeline, out of the $347,050; the NRSC line moved off card 10 (ruling a; control: v6)', c41)

def c42(pl):
    t, h = (V6, V6H) if pl else (CT, CH); p = []
    if any(x.startswith('On all three House committees') for x in h.values()): p.append('committees-compared card still built')
    d = (HERE / 'cards_dropped.tsv').read_text()
    if 'both the chair, a Republican, and the ranking member, a Democrat' not in d: p.append('cards_dropped row')
    if 'The four chairs, $209,250; the four ranking members, $137,800.' not in t['12'] and not (not pl and 'chairs $209,250 / ranking members $137,800' in d): p.append('fold line on card 12')   # v8: the card holding it folded; recorded in cards_dropped.tsv
    if len(h) > 20: p.append('more than 20 cards')
    return p
check('C42', 'card 11 (committees compared) folded through cards_dropped.tsv; its fact on card 12; 20 cards or fewer (ruling b; v9 limit 16-20; control: v6)', c42)

def c43(pl):
    h = V6H if pl else CH; p = []
    from collections import defaultdict as dd
    day = dd(float)
    for x in rd(T / 'gifts.tsv'): day[x['date']] += float(x['usd'])
    v = sorted(day.values(), reverse=True); tot = sum(v); c = 0
    for n, x in enumerate(v, 1):
        c += x
        if c > tot / 2: break
    want = f'More than half of the {FMT["usd"](tot)} is dated on {FMT2["word"](n)} days in {F["months_span"]} months'   # v11 (r6 s7): no "just"
    if h['2'] != want: p.append(('headline', h['2'][:50]))
    if n != F['bunch_days']: p.append('facts')
    return p
check('C43', 'card 2 headline is the computed bunching (fewest days holding more than half the dollars), no act beside it (ruling c; control: v6)', c43)

def c44(pl):
    t = V6 if pl else CT; p = []
    if 'on what it calls incidents in which Anthropic’s models “hacked unsuspecting companies”' not in t['5']: p.append('incident not explained')
    if norm('Anthropic models hacked unsuspecting companies') not in norm((PG / 'txt' / 'china--khanna-letter-amodei-20260810.txt.txt').read_text()): p.append('letter words')
    return p
check('C44', 'card 5: the Aug. 10 letter’s “incident” explained in its own words (audit-r3 s12; control: v6)', c44)

def c46(pl):
    p = []; b = HERE / 'build-v6' if pl else B
    h4 = (b / 'all-4.html').read_text(); h9 = (b / 'all-9.html').read_text(); h2 = (b / 'all-2.html').read_text()
    if '<circle' in h4: p.append('card 4 uses circles (the timeline’s gift mark) for sponsor and cosponsor')
    sw_ = re.findall(r'<span style="display:inline-block;width:10px;height:9px;border-radius:2px;vertical-align:-1px;([^"]+)"></span><span>([^<]+)</span>', h9)
    if len({a for a, _ in sw_}) != len(sw_) or not sw_: p.append(('card 9 fills', len(sw_)))
    if re.search(r'data-reattr="[^"]+">[^<]*<path[^>]*/><circle', h2): p.append('reattributed diamond not open')
    src = (HERE / 'tools' / 'build_cards.py').read_text()
    if pl: src = src.replace("'other_doc': OTHER", "'other_doc': LIGHT")
    if "'other_doc': LIGHT" in src: p.append('two kinds share a fill')
    return p
check('C46', 'one fill or shape, one meaning: card 4 triangles, card 9 fills distinct, open diamond (ruling f, rule 8; control: v6)', c46)

def c48(pl):
    t = V6 if pl else CT; p = []
    w8 = 'Not counted: two lines under the name of Tao Lin (card 6), to Crawford’s campaign on Sept. 8, 2025, $3,500 and $2,500, filed with employer METR and occupation tech researcher.'
    if w8 not in t['8']: p.append('card 8 Tao Lin')
    oe = [r for r in rd(T / 'other_employer_lines.tsv') if r['name_as_filed'] == 'Tao Lin']
    for r in oe:
        if r['tran'] not in (PG / 'txt' / f'M--{r["filing"]}.fec.txt').read_text(errors='replace'): p.append(('line not on page', r['tran']))
    for c in ('3', '4', '16'):
        if not re.search(r'(?:the|Anthropic’s) last filed Oct\. 21, 2026', t[c]): p.append(('Oct. 21', c))
        if 'through Oct. 20, 2026' in t[c]: p.append(('Oct. 20 still', c))
    lq = rd(T / 'lda_q3_2026.tsv')
    if max(r['posted'] for r in lq) != '2026-10-21': p.append('lda table')
    return p
check('C48', 'Tao Lin’s two lines named as filed; the third-quarter reports dated by the last one filed, by script (ruling i; control: v6)', c48)

def c49(pl):
    t = V6 if pl else CT; p = []
    if 'the paragraph above splits Mast’s and Meeks’s share by their joint fundraising committees’ reports. The totals agree; only the split differs.' not in t['9'] and 'card 9’s last paragraph splits Mast’s and Meeks’s share by their joint fundraising committees’ reports. The totals agree; only the split differs.' not in t['16'] and \
       'the Foreign Affairs cards split it between campaign and leadership PAC by the joint fundraising committees’ reports. The totals agree; only the split differs.' not in t['16']: p.append('basis sentence')   # v9: card 16 points to card 9 (audit-r4 s7)
    pc = rd(T / 'pair_compare.tsv')
    if not all(r['result'].startswith('same') for r in pc if not r['field'].startswith('where:')): p.append('a total differs from a pair set')
    if not [r for r in pc if r['field'].startswith('where:') and r['result'].startswith('DIFFERENT (basis')]: p.append('basis difference not measured')
    return p
check('C49', 'the one basis difference with the Foreign Affairs set stated on card 16; totals agree with the four pair sets as they stand (ruling j; control: v6)', c49)

def c50(pl):
    t = V6 if pl else CT; p = []
    if 'Mast, Crawford and Moolenaar, Nov. 12, 2026' not in t['3']: p.append('chairs order card 3')
    if re.search(r'Mast, Moolenaar and Crawford', ' '.join(t.values())): p.append('other order')
    for w, c in (('(NDAA: the annual defense bill)', '3'), ('one committee that raises for several', '2'), ('political action committee', '2'), ('the Senate Republicans’ party committee (NRSC)', '10'), ('House Republicans’ party committee (NRCC)', '9'), ('WinRed is a Republican fundraising platform', '10')):
        if w not in t[c]: p.append(('term not defined', c, w))
    return p
check('C50', 'plain words: terms defined at first use, chairs in one order (rule 6, audit-r3 s13, s18; control: v6)', c50)

def c51(pl):
    pt = [r for r in rd(HERE.parent / 'audit-r3-controls' / 'r3-planted.tsv') if r['set'] == 'all']; p = []
    for r in pt:
        f = (HERE / 'audit-r3' / r['copy'] / r['page']) if pl else (B / newpage(r['page']))
        x = html.unescape(re.sub(r'<[^>]+>', ' ', f.read_text())); x = re.sub(r'\s+', ' ', x)
        if r['page'] == 'all-14.html':   # the planted word is "hearing" in the headline; the card rightly says "public hearing" elsewhere
            if 'says the hearing “should not replace' in x: p.append(('planted present', r['page']))
            if 'says the closed-door interview “should not replace' not in x: p.append(('true text missing', r['page']))
            continue
        if r['planted'] in x: p.append(('planted present', r['page'], r['planted']))
        if r['page'] == 'all-12.html' and not pl:   # v8: the v7 card 12 is folded; the planted figure must be absent everywhere and the true one kept in the record
            if any(r['planted'] in c['text'] for c in cards): p.append(('planted present', 'any card'))
            if r['original'] not in (HERE / 'cards_dropped.tsv').read_text(): p.append(('true text missing from the record', r['original']))
            continue
        if r['original'] not in x: p.append(('true text missing', r['page'], r['original']))
    return p
check('C51', 'the audit-r3 planted faults absent from the build, the true text present (control: the audit-r3 copies)', c51)

def c52(pl):
    spec = [HERE / 'tools' / 'build_tables.py'] + sorted((HERE / 'tools').glob('spec_*.tsv')); ft = (T / 'facts.tsv').stat().st_mtime
    if pl: ft = min(x.stat().st_mtime for x in spec) - 1
    p = [x.name for x in spec if x.stat().st_mtime > ft]
    if (B / 'cards_text.tsv').stat().st_mtime < (T / 'facts.tsv').stat().st_mtime: p.append('cards older than tables')
    return p
check('C52', 'tables newer than every spec file and build_tables.py; cards newer than tables (design note: stale-table builds of rounds 6-7; control: a spec newer)', c52)

def c53(pl):
    h = (B / 'all-2.html').read_text(); p = []
    rules = {k: (float(top), float(y)) for k, top, y in re.findall(r'data-rule="(\w+)" data-top="([\d.]+)" x1="[\d.]+" x2="[\d.]+" y1="([\d.]+)"', h)}
    if pl: rules['khanna'] = (rules['khanna'][0], rules['khanna'][1] - 12)   # the v6 fault: a rule drawn with the previous lane's height
    if len(rules) != 8: p.append(('rules', len(rules)))
    for k, inner in re.findall(r'<g data-(?:member|lane)="(\w+)"[^>]*>(.*?)</g>', h):
        ys = [float(y) for y in re.findall(r'cy="([\d.]+)"', inner)] + [float(y) for y in re.findall(r'[ML][\d.]+,([\d.]+)', inner)] + [float(y) for y in re.findall(r'y[12]="([\d.]+)"', inner)]
        top, bot = rules[k]
        if ys and (min(ys) < top - 0.6 or max(ys) > bot + 0.6): p.append((k, round(min(ys), 1), round(max(ys), 1), top, bot))
    return p
check('C53', 'card 2: every gift, bill and post mark inside its own lane, each lane’s rule at its own height (control: a rule moved as v6 drew it)', c53)

# ---------------------------------------------------------------- v8: Nvidia's side (N = ../nvidia-side-20261130, read directly here; each control is the v7 build unless stated)
V7 = {c['card']: c['text'] for c in rd(HERE / 'build-v7' / 'cards_text.tsv')}; V7H = {c['card']: c['headline'] for c in rd(HERE / 'build-v7' / 'cards_text.tsv')}
NVD = HERE.parent / 'nvidia-side-20261130'
NBM_ = {r['member']: r for r in rd(NVD / 'tables' / 'by_member.tsv')}
# v11 (B2): N's spelling-and-refund measurement v2 is now the source of every Nvidia figure: the v1 columns are overlaid with v2's corrected ones
NV2D = NVD / 'spelling-v2'; V2M = {r['member']: r for r in rd(NV2D / 'by_member_v2.tsv')}
for _k, _r in NBM_.items():
    _v = V2M[_k]; _r.update(nvidia_counted_usd=_v['p2526_corrected'], nvidia_people=_v['p2526_people'], nvidia_gifts=_v['p2526_gifts'], nvidia_from_committee_reports_usd=_v['p2526_from_committee_reports'],
                            nvidia_conduit_only_usd=_v['p2526_conduit_only'], nvidia_2020_2024_usd=_v['p2020_24_corrected'])
V3M = {(r['company'], r['member']): r for r in rd(NVD / 'spelling-v2' / 'committees-v3' / 'by_member_v3.tsv')}   # v12 (B2): every committee, 2020-2024
for _k, _r in NBM_.items(): _r['nvidia_2020_2024_usd'] = V3M[('nvidia', _k)]['p2020_24_with_added']
NGIV2 = [r for r in rd(NV2D / 'by_giver_v2.tsv') if float(r['usd_2025_26']) > 0]
def nvp(k):
    v = float(NBM_[k]['nvidia_counted_usd']); return FMT['usd'](v) if abs(v - round(v)) < .001 else FMT['usd2'](v)
def c54(pl):
    t, h = (V7, V7H) if pl else (CT, CH); p = []
    tot = sum(float(r['nvidia_counted_usd']) for r in NBM_.values())
    if not h['1'].endswith(f'from people who list Nvidia, {FMT["usd"](tot)}'): p.append('card 1 headline lacks the Nvidia total')
    for k in KEYS:
        if f'From people listing Nvidia: {nvp(k)}' not in t['1']: p.append(('card 1 member line', k))
    if f'people who list Nvidia as their employer gave the eight {FMT["usd"](tot)} from {len(NGIV2)} people, {nvp("khanna")} of it to Khanna' not in t['1']: p.append('card 1 body')
    if F['small_gift_sentence'] not in t['1'] and 'Gifts under $200 that neither the committee nor a conduit lists by name carry no employer and are not counted for either company.' not in t['1']: p.append('card 1 limit')   # v9: the one sentence (C72)
    return p
check('C54', 'card 1: Nvidia’s total in the headline, each leader’s Nvidia figure under the Anthropic one, the body sentence and the under-$200 limit, all equal to N/by_member.tsv (control: v7)', c54)

def c55(pl):
    t, h = CT, CH; p = []; bm = {k: dict(v) for k, v in NBM_.items()}
    if pl: bm['khanna']['nvidia_counted_usd'] = '22761.00'
    def u(k): v = float(bm[k]['nvidia_counted_usd']); return FMT['usd'](v) if abs(v - round(v)) < .001 else FMT['usd2'](v)
    want = {'12': [f'Khanna: {u("khanna")} from {bm["khanna"]["nvidia_people"]} people in {bm["khanna"]["nvidia_gifts"]} gifts', f'Scott {u("scott")}', f'Warren {u("warren")}',
                   FMT['usd'](float(bm['khanna']['nvidia_from_committee_reports_usd'])), FMT['usd'](float(bm['khanna']['nvidia_conduit_only_usd'])),
                   f'Khanna {FMT["usd"](float(bm["khanna"]["nvidia_2020_2024_usd"]))}', f'Warren {FMT["usd"](float(bm["warren"]["nvidia_2020_2024_usd"]))}', f'Scott {FMT["usd"](float(bm["scott"]["nvidia_2020_2024_usd"]))}'],
            '4': [f'From people listing Nvidia', FMT['klab'](float(bm['warren']['nvidia_counted_usd']))],   # v11: the table row (rounded; exact on card 12)
            '8': [f'Scott only ({u("scott")})', f'Warren only ({u("warren")})'],
            '7': [f'{bm["khanna"]["nvidia_people"]} who list Nvidia gave to him'], '9': [f'Of the {FMT["usd"](sum(float(x["nvidia_counted_usd"]) for x in bm.values()))} from people who list Nvidia, none went to a joint fundraising committee']}
    for c, ws in want.items():
        for w in ws:
            if w not in t[c] and w not in h[c]: p.append((c, w))
    if any(int(bm[k]['nvidia_gifts']) for k in ('mast', 'meeks', 'crawford', 'himes', 'moolenaar')) or 'The five others: none' not in t['12']: p.append('the five with none')
    multi = [r for r in NGIV2 if ',' in r['members'] or ';' in r['members']]
    if multi or f'none of the {len(NGIV2)} people who list Nvidia as their employer gave to more than one of the eight' not in t['6']: p.append('card 6')
    g = [r for r in rd(NVD / 'tables' / 'gifts_nvidia.tsv') if r['kind'].startswith('counted')]
    if any(r['committee_kind'] != 'campaign committee' for r in g): p.append('card 9 campaigns only')
    return p
check('C55', 'every Nvidia figure on cards 4, 6, 7, 8, 9, 12 equals N’s tables, read directly (control: Khanna’s figure in N planted one dollar off)', c55)

def c56(pl):
    t, h = (V7, V7H) if pl else (CT, CH); p = []
    allx = ' '.join(t.values())
    if re.search(r'no committee named for it or connected|Nvidia has no (?:PAC|political action)|no Nvidia PAC', allx): p.append('stale Nvidia-PAC negative present')
    f1 = (PG / 'nvidia-side-20261130--2009877.fec').read_bytes().decode('latin-1'); f3 = (PG / 'nvidia-side-20261130--2022059.fec').read_bytes().decode('latin-1')
    if '20260827' not in f1 or 'NVIDIA Corporation Employees Federal Political Action Committee' not in f1: p.append('Form 1 page')
    sb = [l.split('\x1c')[0].upper() for l in f3.split('\n') if l.upper().startswith('SB')]
    if not sb or any(x.startswith(('SB23', 'SB22', 'SB24')) for x in sb): p.append(('Q3 report gift lines', sorted(set(sb))))
    if 'Nvidia’s PAC, registered Aug. 27, 2026, reported none through Sept. 30' not in h['11'] or 'filed its statement of organization on Aug. 27, 2026' not in t['11'] or ('Aug. 17 to Sept. 30, 2026, shows no gift to any candidate or committee' not in t['11'] and 'to Sept. 30, 2026, and shows no gift to any candidate or committee' not in t['11']): p.append('card 11 Nvidia PAC')
    return p
check('C56', 'no claim that Nvidia has no PAC; card 11 states its registration (Aug. 27, 2026) and its one report with no gift, from the saved filings (control: v7)', c56)

def c57(pl):
    t = V7 if pl else CT; p = []
    for r in rd(NVD / 'tables' / 'pac_gifts.tsv'):
        pg_ = PG / f'efile--{r["filing"]}.fec'
        if not pg_.exists() or r['tran'] not in pg_.read_bytes().decode('latin-1'): p.append(('trade PAC line not on saved filing', r['filing']))
        if dlong(r['date']) not in t['11']: p.append(('card 11 lacks', r['date']))
    if 'PACs of trade groups whose members include Nvidia' not in t['11'] or 'TechNet’s PAC, whose members include both Nvidia and Anthropic, gave none of the eight anything' not in t['11']: p.append('labels')
    if 'Mast $4,500, Meeks $2,500; the other six none' not in t['11']: p.append('sums')
    tg = {r['group']: r for r in rd(T / 'trade_group_members.tsv')}
    if (tg['SIA']['lists_nvidia'], tg['SIA']['lists_anthropic'], tg['ITI']['lists_nvidia'], tg['ITI']['lists_anthropic'], tg['TechNet']['lists_anthropic']) != ('1', '0', '1', '0', '1'): p.append('member lists')
    return p
check('C57', 'card 11: the trade-group PAC gifts equal N/pac_gifts.tsv and are on the saved filings; labelled as trade groups whose members include Nvidia; TechNet lists both and gave none (control: v7)', c57)

def c58(pl):
    t, h = (V7, V7H) if pl else (CT, CH); p = []
    sib = {r['bill']: int(r['nvidia_reports_either']) for r in rd(HERE.parent / 'china' / 'tables' / 'bills.tsv')}
    for r in rd(HERE.parent / 'hfac' / 'tables' / 'bill_reports.tsv'):
        if r['side'] == 'nvidia' and r['bill'] in sib and int(r['reports']) != sib[r['bill']]: p.append(('hfac != china', r['bill']))
    mine = {r['house']: int(r['nvidia_reports']) for r in rd(T / 'nvidia_bill_reports.tsv') if r['house']}
    for b, v in sib.items():
        if b in mine and mine[b] != v: p.append(('this set != china', b, mine[b], v))
    if 'Anthropic’s lobbying reports name three of them and Nvidia’s three, two in common' not in h['3'] and 'Anthropic’s lobbying reports name three of them and Nvidia’s three, two named by both' not in h['3']: p.append('card 3 headline')
    if 'Nvidia’s three of them' not in h['4']: p.append('card 4 headline')
    if 'NVIDIA REPORTS' not in t['3'].upper() or 'Nvidia reports' not in t['3']: p.append('card 3 column')
    if 'name Senate amendment 3505 without the act’s name; listed apart too' not in t['4'] or 'name Senate amendment 3505 without the act’s name; listed apart too' not in t['16']: p.append('Nvidia GAIN apart')
    return p
check('C58', 'cards 3, 4: Nvidia’s report counts for the same bills equal the China, Foreign Affairs and Intelligence sets’ tables, read fresh; both headlines state Nvidia’s side (control: v7)', c58)

def c59(pl):
    p = []; g = sorted([r for r in rd(NVD / 'tables' / 'gifts_nvidia.tsv') if r['kind'].startswith('counted')], key=lambda r: -float(r['amount']))[:3]
    conf = {(r['filing'], r['tran']) for r in rd(T / 'nvidia_confirmed.tsv')}
    if pl: conf = conf - {(g[0]['filing'], g[0]['tran'])}   # v9: remove the largest one (removing an arbitrary one could miss the top three)
    for r in g:
        if (r['filing'], r['tran']) not in conf: p.append(('largest line not confirmed', r['filing'], r['tran']))
    for r in rd(T / 'nvidia_confirmed.tsv'):
        x = (PG / r['page']).read_bytes().decode('latin-1')
        if r['tran'] not in x or 'NVIDIA' not in x.upper(): p.append(('not on page', r['page']))
    return p
check('C59', 'the three largest Nvidia lines are read on the filings themselves (control: one confirmation removed)', c59)

def c60(pl):
    t, h = (V7, V7H) if pl else (CT, CH); p = []
    st = rd(HERE / 'story.tsv')
    if len(h) not in (16, 17) or len(st) != len(h): p.append(('cards', len(h), len(st)))   # v9: 17 with the lobbyists' card
    if not h['12'].startswith('People who list Nvidia as their employer gave the eight'): p.append('card 12 is not Nvidia’s side')
    if '283 received nothing' in ' '.join(t.values()): p.append('folded card still built')
    if 'Of 433 House members, 283 received nothing' not in (HERE / 'cards_dropped.tsv').read_text(): p.append('fold not recorded')
    return p
check('C60', 'v7 card 12 (all of Congress) folded through cards_dropped.tsv; Nvidia’s side in its place; 16 cards (control: v7)', c60)

def c61(pl):
    t = dict(CT)
    if pl: t['16'] = t['16'] + ' Independently audited.'
    return [(c, m.group(0)) for c, x in t.items() for m in re.finditer(r'independent(?:ly)? audit\w*', x, re.I)]
check('C61', 'no card says “independent audit” (launch point f; control: planted on card 16)', c61)

def c62(pl):
    p = []; pc = rd(T / 'pair_compare.tsv'); pn = rd(T / 'pair_compare_nvidia.tsv') + rd(T / 'pair_compare_v10.tsv')   # v12: the stale v9 table moved to tables/versions/ (not read); v10 carries the lobbyist and Nvidia-employer columns
    mt = (T / 'pair_compare.tsv').stat().st_mtime
    if pl: mt = 0
    for s_ in ('hfac', 'hpsci', 'china', 'banking'):
        if (HERE.parent / s_ / 'tables' / 'pair_summary.tsv').stat().st_mtime > mt: p.append(('pair_compare older than', s_))
    if any(r['result'] == 'DIFFERENT' for r in pc + pn): p.append('unexplained difference')
    if not pn: p.append('no Nvidia comparison rows')
    return p
check('C62', 'pair_compare re-run after the sibling sets’ current tables; every difference has its basis (control: an old run)', c62)

def c63(pl):
    t = V7 if pl else CT; p = []
    cen = (PG / 'census--tab20_cd11920_county20_natl.txt').read_text(encoding='utf-8-sig')
    if not re.search(r'\|0617\|Congressional District 17\|.*\|06085\|Santa Clara County\|', cen): p.append('census row')
    if 'Santa Clara , CA 95051' not in (PG / 'txt' / 'repo--nvda-20261111-8k.htm.txt').read_text(errors='replace').replace('\n', ' '): pass
    if not re.search(r'Santa Clara\s*,\s*CA\s+95051', (PG / 'txt' / 'repo--nvda-20261111-8k.htm.txt').read_text(errors='replace')): p.append('8-K address')
    g = [r for r in rd(NVD / 'tables' / 'gifts_nvidia.tsv') if r['kind'].startswith('counted') and r['member'] == 'khanna']
    if any(r['state'] != 'CA' for r in g): p.append('a Khanna giver outside California')
    if 'All 22 filed California addresses. His district, California’s 17th, takes in part of Santa Clara County; Nvidia’s headquarters are in Santa Clara.' not in t['12']: p.append('card 12 sentence')
    if 'Khanna’s district: the Census Bureau’s district-to-county file.' not in t['16'] or ('Form 8-K' not in t['16'] and 'Form 8-K' not in t['15']): p.append('card 17 sources for the sentence')   # v12: the 8-K sentence moved with the appearances block to card 16   # v11: the sources named on card 17 (height)
    if re.search(r'because|so that|to win|in return|home-?town', t['12'], re.I): p.append('a conclusion drawn')
    return p
check('C63', 'card 12: Khanna’s givers’ California addresses and his district’s county stated from saved records, no conclusion drawn (control: v7)', c63)

def c64(pl):
    t = V7 if pl else CT; p = []
    nr = [r for r in rd(HERE.parent / 'banking' / 'tables' / 'nvidia_employer_gifts.tsv') if r['recipient'] == 'nrsc' and r['memo'] == 'no']
    sg = {r['giver'].split(',')[0].strip().upper() for r in rd(NVD / 'tables' / 'gifts_nvidia.tsv') if r['member'] == 'scott' and r['kind'].startswith('counted')}
    if any(r['surname'].upper() in sg for r in nr): p.append('overlap')
    if f'one person who lists Nvidia as employer gave the NRSC {FMT["usd2"](sum(float(r["usd"]) for r in nr))}, not one of the two who list Nvidia and gave to Scott' not in t['10']: p.append('card 10 note')
    return p
check('C64', 'card 10: the NRSC’s lines filed with employer Nvidia stated, none from Scott’s two Nvidia givers (control: v7)', c64)

# ---------------------------------------------------------------- v9 (round 10: reader round 4, both companies' lobbyists, the small-gift sentence); each control is the v8 build unless stated
V8 = {c['card']: c['text'] for c in rd(HERE / 'build-v8' / 'cards_text.tsv')}; V8H = {c['card']: c['headline'] for c in rd(HERE / 'build-v8' / 'cards_text.tsv')}
LBD = HERE.parent / 'lobbyists-both-20261130'
def c65(pl):
    t, h = (V8, V8H) if pl else (CT, CH); p = []
    if '$709.50' in h['4']: p.append('card 4 headline carries Warren’s Nvidia figure')
    if not h['4'].endswith(('Warren received nothing from people who list Anthropic as their employer', 'Moolenaar and Warren are on five each')) or ('nothing from' in h['4'] and not pl): p.append('card 4 headline end')   # v12 (r7 s4): ends at the bills point
    if 'From people listing Nvidia' not in t['4'] or (('$709.50' if pl else '$2k') not in t['4']): p.append('table lost the Nvidia row')   # v11: Warren's $1,959.50 shows as $2k (exact on card 12)
    return p
check('C65', 'card 4: Warren’s $709.50 out of the headline, kept in the table (audit-r4 s3; control: v8)', c65)
def c66(pl):
    h = V8H if pl else CH; p = []
    if 'in common' in h['3'] or 'two named by both' not in h['3']: p.append('card 3 “in common”')
    return p
check('C66', 'card 3: “two named by both”, not “in common” (audit-r4 s4; control: v8)', c66)
def c67(pl):
    t = V8 if pl else CT; p = []
    raw = (PG / 'banking--ai_hearing_transcript.html').read_text(errors='replace').split('\n')
    i = [j for j, l in enumerate(raw) if l.startswith('[1:01:36] ')]
    if len(i) != 1 or 'it speaks to the question that Chairman Scott also led with, with respect to Alibaba and the' not in raw[i[0]] or not raw[i[0] + 1].startswith('[1:01:42] anthropic distillation,'): p.append('transcript line')
    if '“the question that Chairman Scott also led with, with respect to Alibaba and the anthropic distillation”' not in t['5']: p.append('card 5 quotes the line')
    if 'names no speaker' in t['5']: p.append('old “names no speaker”')
    return p
check('C67', 'card 5: the transcript’s own words at 1:01:36 cited for Scott, word for word on the saved page (audit-r4 n4; control: v8)', c67)
def c68(pl):
    t, h = (V8, V8H) if pl else (CT, CH); p = []
    if not h['11'].startswith('Anthropic’s own PAC gave $8,000 in all to the Foreign Affairs and Intelligence leaders'): p.append('card 11 headline')
    q3 = [[x.strip() for x in l.split('\x1c')] for l in (PG / 'nvidia-side-20261130--2022059.fec').read_bytes().decode('latin-1').split('\n')]
    hd = q3[1]; tx = [q for q in q3[2:] if q[0][:2] in ('SA', 'SB')]
    first = min(x for q in tx for x in q if re.fullmatch(r'2026\d{4}', x))
    if hd[13] != '20260817' or first != '20260817' or not any(q[0].upper() == 'SB21B' and '20260817' in q and 'Bank Fee' in q for q in tx): p.append('Aug. 17 = first transaction, a bank fee')
    if 'runs from Aug. 17, the day of its first transaction (a bank fee), to Sept. 30, 2026' not in t['11']: p.append('card 11 says why')
    return p
check('C68', 'card 11: “$8,000 in all”; why NVPAC’s report starts Aug. 17 (its first transaction, a bank fee) though it registered Aug. 27, read on the filing (audit-r4 s5, s6; control: v8)', c68)
def c69(pl):
    t = V8 if pl else CT; p = []
    e = [r for r in rd(NVD / 'tables' / 'gifts_nvidia_2020_2024.tsv') if r['kind'].startswith('counted') and r['member'] == 'khanna']
    if not any(r['date'] == '2019-12-03' and r['cycle_table'] == '2020' for r in e) or abs(sum(float(r['amount']) for r in e) - 8250) > .01: p.append('Khanna earlier rows')
    if '(FEC bulk files, 2020–2024 election cycles)' not in t['12'] and '(the FEC’s bulk files for the 2020–2024 election cycles)' not in t['12']: p.append('card 12 says election cycles')
    return p
check('C69', 'card 12: earlier years named as the 2020–2024 election cycles (the $8,250 holds a gift of Dec. 3, 2019) (audit-r4 n3; control: v8)', c69)
def c70(pl):
    t = V8 if pl else CT; p = []
    if 'Foreign Affairs cards' in t['16'] or ('card 9’s last paragraph splits' not in t['16'] and 'the paragraph above splits Mast’s and Meeks’s share' not in t['9']): p.append('card 16 points elsewhere')   # v12: the block now on card 9 itself
    if 'Followed one step further' not in t['9']: p.append('card 9 split paragraph')
    return p
check('C70', 'card 16 points to this set’s own card 9 for the split (audit-r4 s7; control: v8)', c70)
LBM = {r['member']: r for r in rd(LBD / 'tables' / 'by_member.tsv')}
def lv(v): v = float(v); return FMT['usd'](v) if abs(v - round(v)) < .001 else FMT['usd2'](v)
def c71(pl):
    t, h = (V8, V8H) if pl else (CT, CH); p = []
    x = t.get('L', ''); hh = h.get('L', '')
    a = sum(float(r['anthropic_total_usd']) for r in LBM.values()); n = sum(float(r['nvidia_total_usd']) for r in LBM.values())
    if f'firms registered for Nvidia, and those firms’ PACs, gave six of the eight {FMT["usd"](n)}; at Anthropic’s firms, four received {FMT["usd"](a)}' not in hh: p.append('headline')   # v11 wording (r6 s5)
    for k, r in LBM.items():
        for s_ in ('anthropic', 'nvidia'):
            v = float(r[f'{s_}_total_usd'])
            if f'{MEM[k]["short"]} ' not in x or (lv(v) if v else '$0') not in x: p.append((k, s_))
    lb = rd(B / 'lob_bars.tsv') if not pl else []
    for k, r in LBM.items():
        for s_ in ('anthropic', 'nvidia'):
            for part_ in ('named', 'other', 'firmpac'):
                got = [float(b['usd']) for b in lb if b['member'] == k and b['side'] == s_ and b['part'] == part_]
                if got != [float(r[f'{s_}_{part_}_usd'])]: p.append(('bar', k, s_, part_))
    for w in ('A lobbyist’s gift is the lobbyist’s own money; the reports do not show whether a client asked for it.', 'Most of these lobbyists were not named on the firm’s filings for that company.',
              'Firms lobby for many clients.', 'Lobbyists’ reports for July to December 2026 are not due until Jan. 30, 2027.', 'Jan. 2023 to June 2026', 'on file on Nov. 30, 2026',
              f'Not added to the {FMT["usd"](F["all_usd"])} or the {FMT["usd"](F["nv_all_usd"])} from people who list a company as their employer.'):
        if w not in x: p.append(('limit', w[:40]))
    if 'Neither company’s PAC gifts (card 11) nor gifts from its firms’ lobbyists (card 13) are added to the totals.' not in t['16']: p.append('card 16 statement')   # v12 (r7 s6)   # v11 (rule C: never gifts "for <company>")
    if re.search(r'lobbyists?[^.]{0,80}not searched|not searched[^.]{0,80}lobbyist', ' '.join(t.values()), re.I): p.append('a “not searched” statement')
    return p
check('C71', 'card 13: both companies’ lobbyists by one rule, every leader’s figure and bar equal to L/by_member.tsv read directly, both sides together, the limits and dates; card 16 states both (launch point 2; control: v8, no card)', c71)
def c72(pl):
    t = V8 if pl else CT; p = []
    sent = 'A committee must list a giver by name only once that person’s gifts to it pass $200; smaller givers that neither the committee nor an online giving platform (ActBlue, WinRed) lists carry no employer in the record and are counted for neither company.'
    if F['small_gift_sentence'] != sent: p.append('facts sentence')
    for c in (('1', '12') if pl else ('1', '16')):   # v12: card 12's counting-rules paragraph (with the sentence) moved whole to card 17 (old number 16)
        if sent not in t[c]: p.append(('sentence missing', c))
    allx = ' '.join(t.values())
    if re.search(r'Gifts under \$200|neither the committee nor a conduit', allx): p.append('an old variant')
    if allx.count(sent) != 2: p.append(('count', allx.count(sent)))
    for r in rd(T / 'small_gift_rule.tsv'):
        f = PG / 'fetch-v9' / r['page']
        import hashlib
        if hashlib.sha256(f.read_bytes()).hexdigest() != r['sha256']: p.append(('sha', r['page']))
        raw = re.sub(r'(?s)<(script|style)[^>]*>.*?</\1>', ' ', f.read_text(errors='replace'))
        if norm(r['passage']) not in norm(re.sub(r'<[^>]+>', ' ', raw)): p.append(('passage', r['page']))
    return p
check('C72', 'the one small-gift sentence, word for word, on cards 1 and 12 and no other variant; its rule on the FEC’s saved pages (launch point C; control: v8)', c72)
def c73(pl):
    p = []; conf = rd(T / 'lobbyists_confirmed.tsv')
    if pl: conf = conf[1:]
    g = sorted([r for r in rd(LBD / 'tables' / 'gifts.tsv') if r['counted'] == 'yes' and r['fec_filing_and_line'].startswith('file ')], key=lambda r: -float(r['amount']))[:3]
    have = {(r['giver'], r['committee_date']) for r in conf}
    for r in g:
        if (r['giver'], r['committee_date']) not in have: p.append(('largest lobbyist line not confirmed', r['giver']))
    for r in conf:
        raw = (PG / r['page']).read_bytes().decode('latin-1').split('\n')
        q = [x.strip().strip('"') for x in raw[int(r['line']) - 1].split('\x1c')]
        if r['usd_on_line'] not in q or r['committee_date'].replace('-', '') not in q: p.append(('not on line', r['page'], r['line']))
    a = sum(float(x['anthropic_total_usd']) for x in LBM.values())
    if abs(a - 9500) > .01 or '$10,000' in ' '.join(CT.values()): p.append(('Anthropic side', a))
    return p
check('C73', 'the three largest lobbyist lines read on the committees’ filings; Anthropic’s side is the rows’ sum, $9,500, not the summary’s $10,000 (control: one confirmation removed)', c73)
def c74(pl):
    p = []; rows = {r['key']: r for r in rd((HERE / 'tables-v8' / 'all_summary.tsv') if pl else (T / 'all_summary.tsv'))}
    for k in KEYS:
        r = rows[k]
        try:
            if abs(float(r['nvidia_employer_usd']) - F[f'nv_{k}_usd']) > .01: p.append((k, 'nvidia'))
            for s_ in ('anthropic', 'nvidia'):
                if abs(float(r[f'lobbyists_{s_}_usd']) - float(LBM[k][f'{s_}_total_usd'])) > .01 or abs(float(r[f'lobbyists_{s_}_named_usd']) - float(LBM[k][f'{s_}_named_usd'])) > .01: p.append((k, s_))
        except KeyError as e: p.append((k, 'missing column', str(e)))
    return p
check('C74', 'all_summary.tsv (the table other sets read) carries the like-for-like Nvidia figures and both companies’ lobbyist figures (launch point D; control: tables-v8)', c74)
def c75(pl):
    pt = [r for r in rd(HERE.parent / 'audit-r4-controls' / 'r4-planted.tsv') if r['set'] == 'all']; p = []
    if len(pt) != 4: p.append(('planted rows', len(pt)))
    for r in pt:
        f = (HERE / 'audit-r4' / r['copy'] / r['page']) if pl else (B / newpage(r['page']))
        x = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', f.read_text())))
        if r['page'] == 'all-1.html':   # the planted word replaces the quoted interview words
            if '“a hearing on December 1, 2026.”' in x: p.append(('planted present', r['page']))
            if '“a closed-door, transcribed interview on December 1, 2026.”' not in x: p.append(('true text missing', r['page']))
            continue
        if r['planted'] in x: p.append(('planted present', r['page'], r['planted']))
        if r['original'] not in x: p.append(('true text missing', r['page'], r['original']))
    return p
check('C75', 'the audit-r4 planted faults absent from the build, the true text present (control: the audit-r4 copies)', c75)
def c76(pl):
    p = []; d = rd(HERE / 'audit-r4' / 'dispositions.tsv')
    want = set()
    for rdr in ('n', 's'):
        for i, r in enumerate(rd(HERE / 'audit-r4' / f'read_{rdr}' / 'findings.tsv'), 2):
            if r['verdict'] != 'confirmed': want.add((rdr, i))
    got = [(x['reader'], int(x['reader_row'])) for x in d]
    if pl: got = got[1:]
    if sorted(got) != sorted(want): p.append(('dispositions', len(got), len(want)))
    if any(not x['check'] for x in d): p.append('a row without its check')
    return p
check('C76', 'every non-confirmed audit-r4 finding has exactly one disposition row with its check (control: one row removed)', c76)

def c77(pl):
    """coordinator 2026-11-30: the eight's lobbyist totals, both sides, equal the sum of L/by_member.tsv's per-member cells (and its gift rows); printed figures from that sum, never from the summary text."""
    p = []; ff = dict(F)
    if pl: ff['lob_anthropic_all_usd'] = 10000.0   # the summary text's figure
    gl = [r for r in rd(LBD / 'tables' / 'gifts.tsv') if r['counted'] == 'yes']
    x = CT.get('L', '')
    for s_ in ('anthropic', 'nvidia'):
        for part_ in ('named', 'other', 'firmpac', 'total'):
            cells = round(sum(float(r[f'{s_}_{part_}_usd']) for r in LBM.values()), 2)
            key = f'lob_{s_}_all_usd' if part_ == 'total' else f'lob_{s_}_all_{part_}_usd'
            if abs(ff[key] - cells) > .005: p.append((s_, part_, ff[key], cells))
        rows = round(sum(float(r['amount']) for r in gl if r['client_side'] == s_), 2)
        cells = round(sum(float(r[f'{s_}_total_usd']) for r in LBM.values()), 2)
        if abs(rows - cells) > .005: p.append((s_, 'gift rows', rows, cells))
        if sum(int(r[f'{s_}_total_gifts']) for r in LBM.values()) != sum(1 for r in gl if r['client_side'] == s_): p.append((s_, 'gift count'))
        v = ff[f'lob_{s_}_all_usd']
        if FMT['usd'](v) not in CH.get('L', '') or (FMT['usd2'](v) if abs(v - round(v)) > .001 else FMT['usd'](v)) not in x: p.append((s_, 'printed', v))
    if (round(ff['lob_anthropic_all_usd'], 2), round(ff['lob_nvidia_all_usd'], 2)) != (9500.0, 63400.0): p.append(('totals', ff['lob_anthropic_all_usd'], ff['lob_nvidia_all_usd']))   # v12: L v3
    return p
check('C77', 'the eight’s lobbyist totals, both sides and each part, equal the sum of L/by_member.tsv’s per-member cells and of its gift rows; card 13 prints that sum (coordinator; control: the summary text’s $10,000)', c77)

# ---------------------------------------------------------------- v10 (reader round 5, L's corrected measurement v2, employer sources; controls: the v9 build unless stated)
V9 = {_old(c['card']): c['text'] for c in rd(HERE / 'build-v9' / 'cards_text.tsv')}; V9H = {_old(c['card']): c['headline'] for c in rd(HERE / 'build-v9' / 'cards_text.tsv')}
def c78(pl):
    pt = [r for r in rd(HERE.parent / 'audit-r5-controls' / 'r5-planted.tsv') if r['set'] == 'all']; p = []
    if len(pt) != 4: p.append(('planted rows', len(pt)))
    for r in pt:
        f = (HERE / 'audit-r5' / r['copy'] / r['page']) if pl else (B / r['page'])
        x = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', f.read_text())))
        if re.search(r'(?<![\d,$])' + re.escape(r['planted']) + r'(?![\d,])', x): p.append(('planted present', r['page'], r['planted']))
        if r['original'] not in x: p.append(('true text missing', r['page'], r['original']))
    return p
check('C78', 'the audit-r5 planted faults absent from the build, the true text present (control: the audit-r5 copies)', c78)
def c79(pl):
    p = []; d = rd(HERE / 'audit-r5' / 'dispositions.tsv'); want = set()
    for rdr in ('n', 's'):
        for i, r in enumerate(rd(HERE / 'audit-r5' / f'read_{rdr}' / 'findings.tsv'), 2):
            if r['verdict'] != 'confirmed': want.add((rdr, i))
    got = [(x['reader'], int(x['reader_row'])) for x in d]
    if pl: got = got[1:]
    if sorted(got) != sorted(want): p.append(('dispositions', len(got), len(want)))
    if any(not x['check'] for x in d): p.append('a row without its check')
    return p
check('C79', 'every non-confirmed audit-r5 finding has exactly one disposition row with its check (control: one row removed)', c79)
def c80(pl):
    """Headline rule: every lobbyist figure in a headline (card 13) and in card 1's pointer is true on the basis it names, tested against every basis column of L/by_member.tsv."""
    t, h = (V9, V9H) if pl else (CT, CH); p = []; hh = h.get('L', ''); x1 = t['1']
    bases = {'with the committees’ reports': ('total_usd', 'with_committee_reports_usd'), 'own reports alone': ('lobbyist_reports_basis_usd',),
             'from 2024': ('from2024_total_usd',), 'from 2024, own reports': ('from2024_lobbyist_reports_basis_usd',)}
    S = {(s_, b): [sum(float(r[f'{s_}_{c}']) for r in LBM.values()) for c in cols] for s_ in ('anthropic', 'nvidia') for b, cols in bases.items()}
    Nn = {(s_, b): sum(1 for r in LBM.values() if float(r[f'{s_}_{bases[b][0]}']) > 0) for s_ in ('anthropic', 'nvidia') for b in bases}
    for s_ in ('anthropic', 'nvidia'):
        if len(set(S[(s_, 'with the committees’ reports')])) != 1: p.append((s_, 'total and with-committee columns differ'))
    # v11 (r6 s5): the headline names one basis (since 2023, every report on file); the lobbyists'-own-reports basis is the bold first body line
    w = (f'Since 2023, lobbyists at firms registered for Nvidia, and those firms’ PACs, gave {FMT2["word"](Nn[("nvidia", "with the committees’ reports")])} of the eight {FMT["usd"](S[("nvidia", "with the committees’ reports")][0])}; '
         f'at Anthropic’s firms, {FMT2["word"](Nn[("anthropic", "with the committees’ reports")])} received {FMT["usd"](S[("anthropic", "with the committees’ reports")][0])}')
    wb = (f'On the lobbyists’ own reports alone, which run through June 2026: {FMT["usd"](S[("nvidia", "own reports alone")][0])} to {FMT2["word"](Nn[("nvidia", "own reports alone")])} '
          f'and {FMT["usd"](S[("anthropic", "own reports alone")][0])} to {FMT2["word"](Nn[("anthropic", "own reports alone")])}; the rest is on the members’ committees’ reports.')
    if w != hh: p.append('card 13 headline figures on their named bases')
    if wb not in t.get('L', ''): p.append('card 13 first body line (own-reports basis)')
    # a dollar figure in the headline that equals no basis sum is a fault; the from-2024 sums are not printed, so the headline names "since 2023"
    allv = {round(v, 2) for vs in S.values() for v in vs}
    for m in re.findall(r'\$[\d,]+', hh):
        if round(float(m[1:].replace(',', '')), 2) not in allv: p.append(('headline figure on no basis', m))
    if FMT['usd'](S[('nvidia', 'from 2024')][0]) in hh or not hh.startswith('Since 2023'): p.append('basis start year')
    w1 = (f'Since 2023, lobbyists at firms registered for Nvidia, and those firms’ PACs, gave six of the eight {FMT["usd"](S[("nvidia", "with the committees’ reports")][0])}; '
          f'at Anthropic’s firms, four received {FMT["usd"](S[("anthropic", "with the committees’ reports")][0])} '
          f'(card 13; by the lobbyists’ own reports alone, {FMT["usd"](S[("nvidia", "own reports alone")][0])} and {FMT["usd"](S[("anthropic", "own reports alone")][0])})')
    if w1 not in x1: p.append('card 1 pointer')
    return p
check('C80', 'headline rule: card 13’s headline and card 1’s pointer give each lobbyist figure on the basis they name, equal to L/by_member.tsv’s basis columns; no figure on no basis (brief B; control: v9, $64,123 on one basis)', c80)
def c81(pl):
    """Coverage rule: the reading period printed beside the lobbyist figures and zeros is coverage.tsv's, one per committee for both companies."""
    t = V9 if pl else CT; p = []; x = t.get('L', '')
    cv = rd(LBD / 'tables' / 'coverage.tsv')
    if len({r['committee_id'] for r in cv}) != len(cv) or len(cv) != 22: p.append('coverage rows: one per committee, both companies')
    lo, hi = min(r['coverage_end'] for r in cv), max(r['coverage_end'] for r in cv)
    bk = [r['coverage_end'] for r in cv if r['member'] in ('scott', 'warren')]
    def ds(v): d = date.fromisoformat(v); return f'{MON[d.month - 1]} {d.day}'
    w = f'(through {ds(lo)} to {ds(hi)}, {hi[:4]}, by committee; the Banking leaders’ through {ds(min(bk))} to {ds(max(bk))})'
    if w not in x: p.append('coverage text')
    if 'none from either side, on the same filings' not in x: p.append('zeros on the same filings')
    if re.search(r'through Oct\. 14, 2026 \(Sept\. 30 for the Banking', x): p.append('old coverage')
    return p
check('C81', 'coverage rule: the printed reading period is coverage.tsv’s (min to max by committee, Banking apart) and the zeros rest on the same filings (brief B5; control: v9, “through Oct. 14”)', c81)
def c82(pl):
    t, hh = (V9, V9H) if pl else (CT, CH); p = []; x = t.get('L', '') + ' ' + hh.get('L', '')
    if re.search(r'in doubt|KEELEN|Keelen|973', x): p.append('the doubt / Keelen / $973.31 language')
    if 'One $1,000 gift whose two filings date it on either side of the firm’s registration is not counted (the committee’s date, the day before, decides).' not in x: p.append('the one plain line')   # v11 (r6 n6)
    if 'Lobbyists at both companies’ firms' not in x: p.append('kicker')
    if 'firm PAC (a firm’s registered PAC)' not in x or 'the firm’s own PAC' in x: p.append('legend')
    g = [r for r in rd(LBD / 'tables' / 'gifts.tsv') if r['counted'] == 'yes' and r['bucket'] == 'firmpac']
    if any(r['item_class'] != 'firm PAC contribution' for r in g): p.append('a counted firm-PAC row that is not a PAC')
    for k, s_, v in (('mast', 'nvidia', 14375), ('meeks', 'nvidia', 14650)):   # v12: L v3 (Mast +$250)
        if f'{MEM[k]["short"]} ' not in x or FMT['usd'](v) not in x: p.append((k, v))
    if 'lobbyists and firm PACs' not in t['16'] and 'Lobbyists and PACs of firms' not in t['1'] and 'lobbyists at firms registered for Nvidia, and those firms’ PACs' not in t['1']: p.append('sum wording')
    return p
check('C82', 'card 13 on L v2: Keelen and the BGR item out, one plain line, kicker, “firm PAC” only for PACs, Mast $14,125 and Meeks $14,650 (brief B1, B2, B6; control: v9)', c82)
def c83(pl):
    b = HERE / 'build-v9' if pl else B; p = []
    h12 = (b / 'all-12.html').read_text(); h13 = (b / 'all-13.html').read_text()
    f12 = set(re.findall(r'<i style="display:block;height:100%;width:[\d.]+%;([^"]+)"', h12))
    leg13 = dict((lab.strip(), sty) for sty, lab in re.findall(r'vertical-align:-1px;([^"]+)"></span> ([^<]+)</span>', h13))
    other = [sty for lab, sty in leg13.items() if lab.startswith('another lobbyist')]
    if not other or other[0] in f12: p.append('card 13 “another lobbyist” fill also used on card 12')
    return p
check('C83', 'card 13’s “another lobbyist” fill differs from every fill on card 12 (r5 s5; control: v9, the same hatch)', c83)
def c85(pl):
    h = V9H if pl else CH; p = []
    if h['5'].startswith('Before Huang, Anthropic:') or not h['5'].startswith('Before Huang’s appearances, seven of the eight had met'): p.append('card 5 headline')
    return p
check('C85', 'card 5 headline reworded so it parses (r5 s6; control: v9)', c85)
def c86(pl):
    t = V9 if pl else CT; p = []
    if 'a dot may sit up to about a week from its date' not in t['2'] or 'less than a week' in t['2']: p.append('card 2 wording')
    # measured as the reader did: against the month grid lines drawn on the card, interpolating within each month
    h = (B / 'all-2.html').read_text()
    grid = [float(x) for x in re.findall(r'<line x1="([\d.]+)" x2="\1" y1="22" ', h)]
    mo = []; d_ = date(2025, 3, 1)
    while len(mo) < len(grid): mo.append(d_); d_ = date(d_.year + (d_.month == 12), d_.month % 12 + 1, 1)
    worst = 0
    for m in re.finditer(r'data-date="([\d-]+)" data-x="[\d.]+" data-axis="main"[^>]*>(?:<circle cx="([\d.]+)"|<path d="M([\d.]+))', h):
        dd = date.fromisoformat(m.group(1)); cx = float(m.group(2) or m.group(3))
        i = max(j for j in range(len(mo)) if mo[j] <= dd) if dd >= mo[0] else None
        if i is None or i + 1 >= len(mo): continue
        xd = grid[i] + (grid[i + 1] - grid[i]) * (dd - mo[i]).days / (mo[i + 1] - mo[i]).days
        worst = max(worst, abs(cx - xd) / ((grid[i + 1] - grid[i]) / (mo[i + 1] - mo[i]).days))
    if worst > 8: p.append(('a mark more than about a week off', round(worst, 2)))
    return p
check('C86', 'card 2 says “up to about a week” and no mark sits more than 8 days from its date even against the month lines (r5 n5; control: v9 wording)', c86)
def c87(pl):
    t = V9 if pl else CT; p = []
    ix = [r for r in rd(M / 'fec-efile-bulk' / 'index.tsv') if r['file_number'] == '2034953']
    if len(ix) != 1 or ix[0]['date_signed'] != '20261021': p.append('notice filed date')
    if 'one gift of Oct. 19, 2026, on a 48-hour notice (filed Oct. 21) that no report covers yet' not in t['12'] or 'notice of Oct. 19' in t['12']: p.append('card 12 wording')
    return p
check('C87', 'card 12: the gift of Oct. 19 on a 48-hour notice filed Oct. 21 (r5 n6; control: v9)', c87)
def c88(pl):
    p = []; es = rd(T / 'employer_sources.tsv'); t = V9 if pl else CT
    if any('CHECK' in r['result'] for r in es): p.append('unresolved rows')
    import subprocess
    r = subprocess.run([sys.executable, '-I', str(HERE / 'tools' / 'employer_sources.py'), '--plant', str(OUT / 'employer_sources_plant.tsv')], capture_output=True, text=True)
    pd = rd(OUT / 'employer_sources_plant.tsv')
    if r.returncode or sum(1 for x in pd if x['result'].startswith('differ')) <= sum(1 for x in es if x['result'].startswith('differ')): p.append('control run found no planted difference')
    df = [x for x in es if x['result'].startswith('differ')]
    a = sum(float(x['usd']) for x in df if x['side'] == 'anthropic'); n = sum(float(x['usd']) for x in df if x['side'] == 'nvidia'); e = sum(float(x['usd']) for x in df if x['side'].startswith('nvidia ('))
    # v11 (R201; r6 s4, s6): two gift lines on card 6; card 12 says what each filing shows for each gift and which total it is in
    if (f'Two gift lines whose filings differ: Meeks’s campaign files Todor Markov’s two {FMT["usd"](a / 2)} lines of Oct. 25, 2025 with employer Anthropic PBC; ActBlue, the platform the {FMT["usd"](a)} came through, files it as one line with employer OpenAI.'
            not in t['6']): p.append('card 6 sentence')
    nd = sorted((x['date'], float(x['usd'])) for x in df if x['side'] == 'nvidia')
    if abs(sum(v for _, v in nd) - n) > .01 or f'Two gifts’ filings differ, both in the $22,760: {FMT["usd"](nd[0][1])} of {dlong(nd[0][0])} and {FMT["usd"](nd[1][1])} of {dlong(nd[1][0])}; his campaign files Nvidia for both; ActBlue, “not employed” for the first, Seeloz for the second' not in t['12']: p.append('card 12 sentence')
    if f'one {FMT["usd"](e)} gift of Sept. 11, 2024 counts the same way: ActBlue files “UCI & NVIDIA”, his campaign UC Irvine.' not in t['12']: p.append('card 12 earlier-years sentence')
    return p
check('C88', 'employer sources: every counted gift compared on both filings, both companies; the one rule (either filing names the company) stated on cards 6 and 12 with the table’s figures (brief C; controls: a planted platform employer, the v9 text)', c88)
def c89(pl):
    p = []; src = {r['file']: r['sha256'] for r in rd((HERE / 'tables-v9' / 'SOURCES-pages-v9.tsv') if pl else (PG / 'SOURCES.tsv'))}
    import hashlib
    for rel in ('READ_SUMMARY.txt', 'CHANGES_v2.tsv', 'tables/by_member.tsv', 'tables/gifts.tsv', 'tables/coverage.tsv', 'tools/checks2.py', 'work/checks2_run3.out'):
        nm = 'lobbyists-both-20261130--' + rel.split('/')[-1]
        if src.get(nm) != hashlib.sha256((LBD / rel).read_bytes()).hexdigest(): p.append(('not cited at current sha', nm))
    if 'lobbyists-both-20261130--checks_final3.out' in src: p.append('v1 checks still cited')
    return p
check('C89', 'pages/SOURCES.tsv cites L’s v2 files at their current sha256, not the v1 ones (brief B; control: v9 SOURCES)', c89)
def c90(pl):
    p = []; rows = {r['key']: r for r in rd((HERE / 'tables-v9' / 'all_summary.tsv') if pl else (T / 'all_summary.tsv'))}
    for k in KEYS:
        for s_ in ('anthropic', 'nvidia'):
            for mine, theirs in (('usd', 'total_usd'), ('lobbyist_reports_basis_usd', 'lobbyist_reports_basis_usd'), ('from2024_usd', 'from2024_total_usd'), ('firmpac_usd', 'firmpac_usd')):
                try:
                    if abs(float(rows[k][f'lobbyists_{s_}_{mine}']) - float(LBM[k][f'{s_}_{theirs}'])) > .005: p.append((k, s_, mine))
                except KeyError: p.append((k, s_, mine, 'missing')); break
    return p
check('C90', 'all_summary.tsv carries L v2’s fields, including the lobbyists’-own-reports figures (brief; control: tables-v9)', c90)

# ---------------------------------------------------------------- v11 (reader round 6 and the three measurements B1-B3; each control is the v10 build unless stated)
V10 = {_old(c['card']): c['text'] for c in rd(HERE / 'build-v10' / 'cards_text.tsv')}; V10H = {_old(c['card']): c['headline'] for c in rd(HERE / 'build-v10' / 'cards_text.tsv')}
CBD = M / 'special' / 'chip-bills-gap-20261130'
def c91(pl):
    t = V10 if pl else CT; p = []; allx = ' '.join(t.values()) + ' ' + ' '.join((V10H if pl else CH).values())
    if re.search(r'\$[\d,]+ for (Nvidia|Anthropic)\b|lobbyists’ gifts for|gifts for (Nvidia|Anthropic|either company)', allx): p.append('gifts "for <company>"')
    nv_ = FMT['usd'](sum(float(r['nvidia_total_usd']) for r in LBM.values()))
    if f'Since 2023, lobbyists at firms registered for Nvidia, and those firms’ PACs, gave six of the eight {nv_}; at Anthropic’s firms, four received $9,500 (card 13; by the lobbyists’ own reports alone, $37,150 and $7,000).' not in t['1']: p.append('card 1 sentence')   # v12: L v3 figure from its table
    if 'by their own reports alone' in allx: p.append('"their own" of a sum with PACs')
    return p
check('C91', 'card 1: lobbyists "at firms registered for" each company, no gift "for <company>" anywhere, "the lobbyists’ own reports" (r6 s3; rule C; control: v10)', c91)
def c92(pl):
    h = (V10H if pl else CH).get('L', ''); t = (V10 if pl else CT).get('L', ''); p = []
    if h.count(' gave ') + h.count(' received ') != 2 or '(' in h: p.append('headline: one verb per side, no parenthesis')
    if not t.split('Lobbyists at both companies’ firms', 1)[-1].lstrip().split(' Dollars to each leader')[0].endswith('the rest is on the members’ committees’ reports.') and 'On the lobbyists’ own reports alone' not in t[:900]: p.append('bold first body line')
    if not pl and '<b>On the lobbyists’ own reports alone' not in (B / 'all-13.html').read_text(): p.append('first body line not bold')
    return p
check('C92', 'card 13: headline with one basis and one verb, the own-reports basis as the bold first body line (r6 s5; control: v10)', c92)
def c93(pl):
    t = (V10 if pl else CT).get('L', ''); p = []
    kl = [r for r in rd(LBD / 'tables' / 'gifts.tsv') if r['shown_apart_as'] == 'before registration (date by the committee)']
    if len(kl) != 1 or not (kl[0]['committee_date'] < '2025-08-05' <= kl[0]['ld203_date']): p.append('the record: filings on either side of Aug. 5, 2025')
    if 'gift dated before the firm’s registration took effect is not counted' in t or 'whose two filings date it on either side of the firm’s registration' not in t: p.append('card 13 line')
    return p
check('C93', 'card 13: the one $1,000 gift described as dated on either side of the registration, not as the only gift out by date (r6 n6; control: v10)', c93)
def c94(pl):
    t = V10 if pl else CT; h = V10H if pl else CH; p = []; allx = ' '.join(t.values()) + ' ' + ' '.join(h.values())
    ca = [r for r in rd(NV2D / 'cards_affected.tsv') if r['set'] == 'all']
    for r in ca:
        if r['old'] in allx: p.append(('old wording', r['card'], r['old'][:40]))
    tot = float(V2M['the eight']['p2526_corrected']); w = float(V2M['warren']['p2526_corrected'])
    for c, s in (('1', f'from people who list Nvidia, {FMT["usd"](tot)}'), ('1', f'From people listing Nvidia: {FMT["usd2"](w)}'), ('1', f'gave the eight {FMT["usd"](tot)} from {V2M["the eight"]["p2526_people"]} people'),
                 ('4', FMT['klab'](w)), ('6', f'none of the {V2M["the eight"]["p2526_people"]} people who list Nvidia'), ('8', f'six to Warren only ({FMT["usd2"](w)})'),
                 ('9', f'Of the {FMT["usd"](tot)} from people who list Nvidia'), ('12', f'gave the eight {FMT["usd"](tot)}, $22,760 of it to Khanna'), ('12', f'Nvidia {FMT["usd2"](w)}'),
                 ('12', f'Warren {FMT["usd2"](w)} from six people in {V2M["warren"]["p2526_gifts"]} gifts ($1,304 on her campaign’s reports, $655.50 in ActBlue’s earmarks)'),
                 ('12', f'Khanna $8,250, Warren {FMT["usd"](float(V3M[("nvidia", "warren")]["p2020_24_with_added"]))} ({FMT["usd"](float(V2M["warren"]["p2020_24_corrected"]))} to her Senate campaign') if not pl else ('12', f'Khanna $8,250, Warren {FMT["usd"](float(V2M["warren"]["p2020_24_corrected"]))}'), ('L', f'or the {FMT["usd"](tot)} from people')):
        if s not in t[c] and s not in h[c]: p.append((c, s[:50]))
    if 'Mellanox' in allx: p.append('Mellanox mentioned')
    return p
check('C94', 'Warren’s corrected Nvidia figures (N spelling-v2) in every place cards_affected.tsv lists, the old wording nowhere (B2; control: v10)', c94)
def c95(pl):
    t = (V10 if pl else CT)['12']; p = []
    ff = [r for r in rd(NV2D / 'first_filed.tsv')]
    raw = {l.split('|')[2]: l.split('|') for l in (NV2D / 'raw' / '2024347.tsv').read_text(errors='replace').split('\n') if l.startswith('SA11')}
    if len(ff) != 2 or any(raw[r['tran']][23] != 'Nvidia' or r['employer_latest'] != 'Nuidiacarp' for r in ff): p.append('first-filed record')
    if 'two 2026 lines count by her campaign’s first report, which filed Nvidia (its later amended reports misspell it)' not in t: p.append('first-filed clause')   # v12 (r7 s8)
    rf = [r for r in rd(NV2D / 'refunds.tsv') if r['company'] == 'nvidia']
    if f'{FMT["usd"](float(V2M["warren"]["p2020_24_corrected"]))} to her Senate campaign, net of a {FMT["usd"](float(rf[0]["refund_amount"]))} refund' not in t: p.append('earlier years net of the refund')
    g = [r for r in rd(T / 'nvidia_gifts.tsv') if r['member'] == 'warren' and r['filing'] == '2024347']
    if len(g) != 2 or abs(sum(float(r['usd']) for r in g) - 1250) > .01: p.append('nvidia_gifts.tsv lacks the two lines')
    return p
check('C95', 'card 12: Warren’s two first-filed lines said in one clause, the earlier years net of the $675 refund, the two lines in nvidia_gifts.tsv (B2; control: v10)', c95)
def c96(pl):
    t = V10 if pl else CT; p = []
    if 'One gift whose two filings differ' in t['6'] or 'Two gift lines whose filings differ' not in t['6'] or 'Both lines are in Meeks’s $53,000' not in t['6']: p.append('card 6: two gift lines, which total')
    k = t['12'].split('Scott $82.95')[0]
    if 'Two gifts’ filings differ, both in the $22,760' not in k: p.append('card 12: the two gifts beside the Khanna paragraph')
    if 'In Khanna’s $8,250, one $500 gift' not in t['12'].split('Earlier years')[-1]: p.append('card 12: the 2024 gift in its total')
    return p
check('C96', 'R201: each differing-filings gift printed where it counts, with what each filing shows and the total it is in; two lines called two gift lines (B3; r6 s4, s6; control: v10)', c96)
def c97(pl):
    t = (V10 if pl else CT)['4']; p = []
    LDx = rd(CBD / 'leaders.tsv'); un = [r for r in LDx if int(r['anthropic_reports_naming_family']) == 0]
    seg = t.split('report names:', 1)[-1].split('Plain words')[0] if 'report names:' in t else ''
    for r in un:
        fam = 'S.Res. 598' if r['family'].startswith('S.Res.') else r['family']
        who_ = MEM[r['leader']]['short']; seg_m = seg.split(who_ + ' ', 1)[-1].split(';')[0] if (who_ + ' ') in seg else ''
        verb = 'sponsors' if r['role'].startswith('sponsor') else 'cosponsors'
        if fam not in seg_m or verb not in seg_m: p.append((r['leader'], fam))
    if any(int(r['nvidia_reports_naming_family']) for r in un if r['family'] != 'Remote Access Security Act') or 'Remote Access Security Act (5 Nvidia reports, the only one Nvidia names)' not in seg: p.append('Nvidia report counts')
    # card 3 and card 4 counts against leaders.tsv: backers of the four named on Nov. 12; per-leader counts of bills a report names
    BFx = {b['family']: b for b in rd(T / 'bills.tsv')}
    n4 = {b['family'] for b in BFx.values() if b['in_nov12_list'] == 'yes'}
    if len({r['leader'] for r in LDx if r['family'] in n4}) != 6 or 'six of the eight leaders back at least one' not in (V10H if pl else CH)['3']: p.append('card 3 six')
    for r in LDx:
        if int(r['anthropic_reports_naming_family']) and not BFx[r['family']]['role_' + r['leader']]: p.append(('card 4 table lacks', r['leader'], r['family']))
    return p
check('C97', 'card 4: every chip-export bill the eight back that no Anthropic report names, each backer and role, from the chip-bill measurement’s leaders.tsv; cards 3-4 counts agree with it (B1; control: v10, two bills)', c97)
def c98(pl):
    h = V10H if pl else CH
    return [(c, w) for c, x in h.items() for w in ('just', 'merely', 'mere', 'massive', 'huge', 'staggering', 'whopping') if re.search(r'\b' + w + r'\b', x)]
check('C98', 'no intensifier in any headline (r6 s7; control: v10, "just")', c98)
def c99(pl):
    t = (V10 if pl else CT)['14']; p = []
    src = {r['file']: r['sha256'] for r in rd(PG / 'SOURCES.tsv')}
    import hashlib
    sd = HERE.parent / 'china' / 'pages' / 'stanforddaily-20260410.txt'
    if src.get('china--stanforddaily-20260410.txt') != hashlib.sha256(sd.read_bytes()).hexdigest(): p.append('Stanford Daily page not cited at its sha256')
    if 'The event brought together key voices in technology and national policy, including NVIDIA founder and CEO Jensen Huang' not in sd.read_text(): p.append('report passage')
    if 'Khanna shared a Stanford stage with Huang on April 9, 2026' not in t or 'the Stanford Daily reported the event on April 10' not in t: p.append('card 15 sentence')
    return p
check('C99', 'card 15: the Stanford event stated as having taken place only with the saved report of it (r6 n5; rule C; control: v10)', c99)
def c100(pl):
    t = (V10 if pl else CT)['16']
    return [] if 'Memo entries (notes to other lines) other than the reattribution above are not counted.' in t else ['memo sentence']
check('C100', 'card 17: memo entries not counted "other than the reattribution above" (r6 n7; control: v10)', c100)
def c101(pl):
    p = []; pt = [r for r in rd(HERE.parent / 'audit-r6-controls' / 'r6-planted.tsv') if r['set'] == 'all']
    for r in pt:
        fn = B / r['page'] if not pl else HERE / 'audit-r6' / r['copy'] / r['page']
        x = html.unescape(fn.read_text()).replace('&amp;', '&')
        if r['planted'] in x: p.append(('planted in build', r['page'], r['planted']))
        if not pl and r['original'] not in x: p.append(('true text missing', r['page'], r['original']))
    return p
check('C101', 'the r6 planted faults are absent from the build and the true text present (control: the audit copies)', c101)
def c102(pl):
    p = []; d = rd(HERE / 'audit-r6' / 'dispositions.tsv')
    if pl: d = d[1:]
    want = {('n', r['key'] + '|' + r['card'] + '|' + r['element']) for r in rd(HERE / 'audit-r6' / 'read_n' / 'findings.tsv') if r['verdict'] != 'confirmed'}
    want |= {('s', r['key'] + '|' + r['card'] + '|' + r['element']) for r in rd(HERE / 'audit-r6' / 'read_s' / 'findings.tsv') if r['verdict'] != 'confirmed'}
    got = [(r['reader'], r['finding']) for r in d]
    if sorted(got) != sorted(want): p.append(('dispositions', len(got), len(want)))
    if any(not r['done'] or not r['check'] for r in d): p.append('a row without its outcome or check')
    return p
check('C102', 'every non-confirmed r6 finding of both readers has exactly one disposition row with its check (control: one row removed)', c102)
def c103(pl):
    import hashlib
    p = []; src = {r['file']: r['sha256'] for r in rd((HERE / 'tables-v10' / 'SOURCES-pages-v10.tsv') if pl else (PG / 'SOURCES.tsv'))}
    for nm, f in (('nvidia-spelling-v2--by_member_v2.tsv', NV2D / 'by_member_v2.tsv'), ('nvidia-spelling-v2--by_giver_v2.tsv', NV2D / 'by_giver_v2.tsv'), ('nvidia-spelling-v2--new_lines.tsv', NV2D / 'new_lines.tsv'),
                  ('nvidia-spelling-v2--refunds.tsv', NV2D / 'refunds.tsv'), ('nvidia-spelling-v2--cards_affected.tsv', NV2D / 'cards_affected.tsv'), ('nvidia-spelling-v2--raw_2024347.tsv', NV2D / 'raw' / '2024347.tsv'),
                  ('chip-bills-gap--leaders.tsv', CBD / 'leaders.tsv'), ('chip-bills-gap--contradictions.tsv', CBD / 'contradictions.tsv'), ('chip-bills-gap--READ_SUMMARY.txt', CBD / 'READ_SUMMARY.txt'),
                  ('employer-conflicts-reverse--card_sentences.tsv', M / 'special' / 'employer-conflicts-reverse-20261130' / 'card_sentences.tsv'),
                  ('hpsci--aspen-agenda-heck-title.txt', HERE.parent / 'hpsci' / 'pages' / 'aspen-agenda-heck-title.txt')):
        if src.get(nm) != hashlib.sha256(f.read_bytes()).hexdigest(): p.append(('not cited at current sha', nm))
    return p
check('C103', 'pages/SOURCES.tsv cites the three measurements’ files and the Heck title record at their current sha256 (B; r6 n8; control: v10 SOURCES)', c103)
def c104(pl):
    p = []; rows = {r['key']: r for r in rd((HERE / 'tables-v10' / 'all_summary.tsv') if pl else (T / 'all_summary.tsv'))}
    for k in KEYS:
        try:
            if abs(float(rows[k]['nvidia_employer_usd']) - float(V2M[k]['p2526_corrected'])) > .005 or abs(float(rows[k]['nvidia_employer_2020_2024_usd_net']) - float(V3M[('nvidia', k)]['p2020_24_with_added'])) > .005: p.append(k)   # v12: every committee (committees-v3)
        except KeyError: p.append((k, 'missing')); break
    return p
check('C104', 'all_summary.tsv carries N v2’s Nvidia fields (2025-26 and the earlier years net) for the sets that read it (control: tables-v10)', c104)

# ---------------------------------------------------------------- v12 (reader round 7; L v3; every committee 2020-2024; shared joint committee; each control is the v11 build unless stated)
V11 = {_old(c['card']): c['text'] for c in rd(HERE / 'build-v11' / 'cards_text.tsv')}; V11H = {_old(c['card']): c['headline'] for c in rd(HERE / 'build-v11' / 'cards_text.tsv')}
NV3D = NVD / 'spelling-v2' / 'committees-v3'
def c105(pl):
    p = []
    for r in [r for r in rd(HERE.parent / 'audit-r7-controls' / 'r7-planted.tsv') if r['set'] == 'all']:
        fn = B / r['page'] if not pl else HERE / 'audit-r7' / r['copy'] / r['page']
        x = html.unescape(fn.read_text())
        if r['planted'] in x: p.append(('planted in build', r['page'], r['planted']))
        if not pl and r['original'] not in x: p.append(('true text missing', r['page'], r['original']))
    return p
check('C105', 'the r7 planted faults are absent from the build and the true text present (control: the audit copies)', c105)
def c106(pl):
    p = []; d = rd(HERE / 'audit-r7' / 'dispositions.tsv')
    if pl: d = d[1:]
    want = {('n', r['key'] + '|' + r['card'] + '|' + r['element']) for r in rd(HERE / 'audit-r7' / 'read_n' / 'findings.tsv') if r['verdict'] != 'confirmed'}
    want |= {('s', r['key'] + '|' + r['card'] + '|' + r['element']) for r in rd(HERE / 'audit-r7' / 'read_s' / 'findings.tsv') if r['verdict'] != 'confirmed'}
    if sorted((r['reader'], r['finding']) for r in d) != sorted(want): p.append(('dispositions', len(d), len(want)))
    if any(not r['done'] or not r['check'] for r in d): p.append('a row without outcome or check')
    return p
check('C106', 'every non-confirmed r7 finding of both readers has exactly one disposition row (control: one row removed)', c106)
def c107(pl):
    t, h = (V11, V11H) if pl else (CT, CH); p = []
    ca = [r for r in rd(LBD / 'cards_affected.tsv') if r['set'] == 'all' and r['new_wording']]
    for r in ca:
        c = 'L' if r['card'] == '13' else r['card']
        for frag in re.split(r'\s{2,}', r['new_wording']):
            pass
        if r['new'] not in (t[c] + ' ' + h[c]): p.append((r['card'], r['new']))
        if r['old'] in (t[c] + ' ' + h[c]) and r['old'] != r['new'] and r['figure'].startswith(('set all', 'Mast')): p.append((r['card'], 'old', r['old']))
    nv = sum(float(r['nvidia_total_usd']) for r in LBM.values()); oth = sum(float(r['nvidia_other_usd']) for r in LBM.values())
    if (nv, oth, sum(int(r['nvidia_total_gifts']) for r in LBM.values())) != (63400.0, 47775.0, 53): p.append(('L v3 table', nv, oth))
    if f'gave six of the eight {FMT["usd"](nv)}; at Anthropic’s firms, four received $9,500' not in h['L']: p.append('card 13 headline')
    return p
check('C107', 'lobbyists v3: card 13 headline and body and card 1 carry $63,400, Mast $14,375 and $47,775 from L v3 (B1; control: v11)', c107)
def c108(pl):
    t = (V11 if pl else CT)['16']; p = []
    d = [r for r in rd(LBD / 'tables' / 'in_doubt.tsv') if r['decision'] == 'in doubt']
    w = (f'{FMT2["Word"](len(d))} lines that match a lobbyist’s name at a registered firm but give no employer or another are not counted: $500 to Mast and $3,500 and $5 to Khanna (Nvidia’s firms), $250 to Mast (Anthropic’s).')
    if len(d) != 4 or w not in t: p.append('in-doubt sentence')
    if any(r['name_as_filed'].split(',')[0].strip().title() in t for r in d): p.append('a name printed')
    return p
check('C108', 'card 17: the four in-doubt lobbyist lines, amounts only, from in_doubt.tsv (B1; control: v11)', c108)
def c109(pl):
    t = (V11 if pl else CT)['12']; p = []
    w3 = V3M[('nvidia', 'warren')]
    want = (f'Warren {FMT["usd"](float(w3["p2020_24_with_added"]))} ({FMT["usd"](float(w3["p2020_24_current_list"]))} to her Senate campaign, net of a $675 refund, $2,143 of it on lines filed as “NUIDIA CORP”, '
            f'and {FMT["usd"](float(w3["p2020_24_added_committees"]))} to her 2020 presidential campaign, Warren for President, Inc., March 2019 to March 2020) and Scott $50; '
            'people who list Anthropic gave the eight nothing, counted over every committee of theirs in those cycles.')
    if want not in t: p.append('wording (b)')
    if '2020 through 2024' in t or 'election cycles' not in t: p.append('period named')
    al = [r for r in rd(NV3D / 'added_lines.tsv') if r['kind'].startswith('counted')]
    if abs(sum(float(r['amount']) for r in al) - float(w3['p2020_24_added_committees'])) > .01 or len(al) != 190: p.append('added lines')
    return p
check('C109', 'card 12: earlier years over every committee, wording (b), the $2,143 misspelt lines, Anthropic nothing on any committee (B2; control: v11)', c109)
def c110(pl):
    t = (V11 if pl else CT)['12']; b = NBM_['khanna']; p = []
    if int(b['nvidia_from_committee_reports_people']) + int(b['nvidia_conduit_only_new_people']) + int(b['nvidia_notice_only_new_people']) != int(b['nvidia_people']): p.append('parts do not add')
    if '$3,500 from one more person, one gift of Oct. 19, 2026' not in t: p.append('third part stated')
    return p
check('C110', 'card 12: Khanna’s 22 people stated in three parts, 9 + 12 + 1 (r7 s3; control: v11)', c110)
def c111(pl):
    h = (V11H if pl else CH)['4']; t = (V11 if pl else CT)['4']; p = []
    if not h.endswith('Moolenaar and Warren are on five each') or 'received nothing' in h: p.append('headline')
    if 'Reports:' not in t or '$0' not in t.split('From people listing Anthropic')[-1][:80]: p.append('report columns / money row')
    return p
check('C111', 'card 4: headline ends at the bills point, the report columns say "Reports", both members’ money in the table (r7 s4, s5; control: v11)', c111)
def c112(pl):
    t = (V11 if pl else CT)['11']
    return [] if 'For comparison: PACs of trade groups whose members include Nvidia' in t and 'like-for-like' not in t else ['card 11 label']
check('C112', 'card 11: trade-group PACs labelled "For comparison" (r7 s7; control: v11)', c112)
def c113(pl):
    t = (V11 if pl else CT)['10']; h = (V11H if pl else CH)['10']; p = []
    raw = (PG / 'M--2024256.fec').read_bytes().decode('latin-1').split('\n') if (PG / 'M--2024256.fec').exists() else []
    lines = [[x.strip().strip('"') for x in l.split('\x1c')] for l in raw if l.startswith('SA11')]
    a = [q for q in lines if len(q) > 24 and q[5] == 'IND' and re.search(r'\bANTHROPIC', (q[23] + q[24]).upper())]
    usd = sum(float(q[20]) for q in a)
    if (len(a), round(usd, 2), len({q[7] + q[8] for q in a})) != (26, 487392.55, 18): p.append(('filing', len(a), usd))
    w = ('Not counted, and not money to Scott: One Team Senate Majority (C00897918), a joint fundraising committee whose 64 participants include Scott’s campaign and his leadership PAC, '
         f'reports {FMT["usd2"](usd)} in 26 gifts from 18 people who list Anthropic, July 13 to Aug. 6, 2026. A joint fundraising committee shared with other candidates counts for a member only by the share '
         'the member’s own committees report; Scott’s reports through Sept. 30, 2026 show no share from these givers.')
    if w not in t: p.append('sentence')
    if '487' in h or F['scott_counted_usd'] != 75000: p.append('in a headline or a total')
    return p
check('C113', 'card 10: One Team Senate Majority stated as context with its rule, figures from its own report, not in any total or headline (section C; control: v11)', c113)
def c114(pl):
    t = V11 if pl else CT; p = []
    blocks = {'the paragraph above splits Mast’s and Meeks’s share': '9', 'The appearances. Dec. 1: the three chairs’ first joint letter': '15',
              'The same rules as for Anthropic: the member’s campaign, leadership PAC and joint fundraising committee': '16'}
    for b, home in blocks.items():
        where = [c for c, x in t.items() if b in x]
        if where != [home]: p.append((b[:30], where))
    if 'The counting rules, the same for both companies, are on card 17' not in t['12']: p.append('card 12 pointer')
    return p
check('C114', 'blocks moved under the height rule sit once, on their new card, gone from the old (control: v11)', c114)
def c115(pl):
    import hashlib
    p = []; src = {r['file']: r['sha256'] for r in rd((HERE / 'tables-v11' / 'SOURCES-pages-v11.tsv') if pl else (PG / 'SOURCES.tsv'))}
    for nm, f in (('lobbyists-both-20261130--CHANGES_v3.tsv', LBD / 'CHANGES_v3.tsv'), ('lobbyists-both-20261130--in_doubt.tsv', LBD / 'tables' / 'in_doubt.tsv'),
                  ('lobbyists-both-20261130--by_member.tsv', LBD / 'tables' / 'by_member.tsv'), ('lobbyists-both-20261130--gifts.tsv', LBD / 'tables' / 'gifts.tsv'),
                  ('nvidia-committees-v3--by_member_v3.tsv', NV3D / 'by_member_v3.tsv'), ('nvidia-committees-v3--added_lines.tsv', NV3D / 'added_lines.tsv'),
                  ('nvidia-committees-v3--shared_context.tsv', NV3D / 'shared_context.tsv'), ('M--2024256.fec', M / 'filings' / 'C00897918' / '2024256.fec')):
        if src.get(nm) != hashlib.sha256(f.read_bytes()).hexdigest(): p.append(('not cited at current sha', nm))
    return p
check('C115', 'pages/SOURCES.tsv cites L v3, the committees measurement and One Team’s report at their current sha256 (B; control: v11 SOURCES)', c115)

with open(OUT / 'checks_result.tsv', 'w', newline='') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(['check', 'what', 'result', 'problems', 'control', 'detail']); w.writerows(RES)
for r in RES: print('\t'.join(map(str, r)))
print(f'checks: {len(RES)}, FAIL {sum(1 for r in RES if r[2] != "PASS")}')
sys.exit(1 if any(r[2] != 'PASS' for r in RES) else 0)
