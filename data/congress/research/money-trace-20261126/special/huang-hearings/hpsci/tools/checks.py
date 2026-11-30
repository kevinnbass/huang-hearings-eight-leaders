"""Checks for the hpsci pair set. Run: python3 -I -B tools/checks.py   (writes only build/checks/; ends "checks: N, FAIL k").
Every check recomputes from tables/ (or the project tables they come from), never from build/facts.tsv, and has a planted control
that must fail (a check whose control passes is itself a FAIL)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, re, html, struct, json, subprocess
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP

HERE = Path(__file__).resolve().parents[1]
M = HERE.parents[2]
T, B, P = HERE / 'tables', HERE / 'build', HERE / 'pages'
OUTD = B / 'checks'
OUTD.mkdir(exist_ok=True)
csv.field_size_limit(10 ** 9)
RES = []


def rd(p):
    return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))


def norm(s):
    s = s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"').replace(' ', ' ')
    return re.sub(r'\s+', ' ', s).strip()


def page_text(p):
    p = Path(p)
    if p.suffix == '.pdf':
        return subprocess.run(['pdftotext', '-layout', str(p), '-'], capture_output=True, text=True).stdout
    t = p.read_bytes().decode('utf-8', 'replace')
    if p.suffix in ('.html', '.xml'):
        t = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', t, flags=re.S)
        t = re.sub(r'<[^>]+>', ' ', t)
    return html.unescape(t)


def check(cid, what, fn, real, planted):
    ok_real, det = fn(real)
    ok_ctrl, _ = fn(planted)
    status = 'PASS' if ok_real and not ok_ctrl else 'FAIL'
    if ok_ctrl:
        det += ' | CONTROL PASSED (check cannot fail)'
    RES.append((cid, status, what, det))


CT = {int(r['card']): r for r in rd(B / 'cards_text.tsv')}
# v6: who gave moved to card 2; the v5 cards renumbered (old -> new) for controls built from earlier builds
OLD2NEW = {1: 1, 2: 3, 3: 4, 4: 5, 5: 6, 6: 2, 7: 7}
def prev_build(v):
    return {OLD2NEW[int(r['card'])]: r['text'] for r in rd(HERE / f'build-{v}/cards_text.tsv')}
PREV5 = prev_build('v5'); PREV4 = prev_build('v4')
TEXT = {i: r['text'] for i, r in CT.items()}
ALLT = ' '.join(TEXT.values())
G = rd(T / 'gifts.tsv')
OTH = rd(T / 'other_money.tsv')
NC = rd(T / 'not_counted.tsv')
COM = rd(T / 'committee_members.tsv')
BL = rd(T / 'bills.tsv')
REPS = rd(T / 'reports.tsv')
RCN = rd(T / 'reconcile_chairmen_repo.tsv')
Q = rd(T / 'quotes.tsv')
RANK = {r['key']: r for r in rd(M / 'rankings.tsv')}

# ---- allowed dollar values, recomputed
def money_set():
    s = set()
    tot = {}
    for g in G:
        v = float(g['usd']); s.add(v)
        tot[g['member']] = tot.get(g['member'], 0) + v
        for key in [(g['member'], g['to']), (g['giver_as_filed'], g['member']), ('day', g['giver_as_filed'], g['date'])]:
            tot[key] = tot.get(key, 0) + v
    s |= set(tot.values())
    s.add(sum(float(g['usd']) for g in G))
    s.add(sum(float(g['usd']) for g in G if '2026-07-01' <= g['date'] <= '2026-10-31'))
    for mm in ('crawford', 'himes'):
        s.add(sum(float(g['usd']) for g in G if g['member'] == mm and '2026-07-01' <= g['date'] <= '2026-10-31'))
    s |= {float(o['usd']) for o in OTH}
    s.add(sum(float(r['usd']) for r in NC))
    s |= {round(float(c['counted'])) for c in COM if c['counted']}
    s |= {float(r['repository_usd']) for r in RCN}
    s.add(tot['crawford'] - sum(float(r['repository_usd']) for r in RCN if r['item'].startswith('employees')))
    s.add(0.0)
    return {round(x) for x in s}


ALLOWED = money_set()


def c_money(text):
    bad = []
    for m in re.finditer(r'\$([0-9][0-9,]*)(?:\.\d+)?(?!\s*(?:million|billion))', text):
        v = int(m.group(1).replace(',', ''))
        if v not in ALLOWED:
            bad.append(m.group(0))
    return (not bad, f'{len(re.findall(r"[$][0-9]", text))} dollar figures; not derivable: {bad[:5]}')


check('C1', 'every printed dollar figure is recomputed from the tables', c_money, ALLT, ALLT + ' $12,345 ')

# ---- percentages
pair = sum(float(g['usd']) for g in G)
def r0(x):
    return int(Decimal(str(100 * x)).quantize(Decimal(1), rounding=ROUND_HALF_UP))
PCT = {r0(sum(float(g['usd']) for g in G if '2026-07-01' <= g['date'] <= '2026-10-31') / pair),
       r0(sum(float(g['usd']) for g in G if g['giver_as_filed'].startswith('LOFGREN')) / pair)}
def c_pct(text):
    got = {int(x) for x in re.findall(r'(\d+)%', text)}
    return (got <= PCT and PCT <= got, f'printed {sorted(got)}; recomputed {sorted(PCT)}')
check('C2', 'every percentage is recomputed (81% window, 47% Lofgren)', c_pct, ALLT, ALLT + ' 82% ')

# ---- counts and ranks
voting = [c for c in COM if c['key']]
vals = sorted([float(c['counted']) for c in voting], reverse=True)
def comrank(k):
    v = float(next(c['counted'] for c in voting if c['key'] == k))
    return 1 + sum(1 for x in vals if x > v)
house = [r for r in RANK.values() if r['chamber'] == 'H' and not r['is_candidate']]
cb = [b for b in BL if b['member'] == 'crawford']
uu = set()
for b in cb:
    uu |= set(b['report_uuids'].split())
cen = rd(T / 'ld2_census.tsv')
ps = {r['member']: r for r in rd(T / 'posts_span.tsv')}
pm = rd(T / 'posts_matched.tsv')
from datetime import date
win = [g for g in G if '2026-07-01' <= g['date'] <= '2026-10-31']
letter = next(q for q in Q if q['qid'] == 'D3')['date']
days = (date.fromisoformat(letter) - date.fromisoformat(max(g['date'] for g in win))).days
EXP = [
    (1, f'from {len({g["giver_as_filed"] for g in G})} Anthropic employees'),
    (1, f'from {len({g["giver_as_filed"] for g in G if g["member"] == "crawford"})} people, #{RANK["crawford"]["rank_counted"]} of all {len(house)} House members'),
    (1, f'#{RANK["himes"]["rank_counted"]} (tied)'),
    (1, f'The committee’s {len(voting)} voting members'),
    (1, f'The other {sum(1 for c in voting if float(c["counted"]) == 0)} got none'),
    (1, 'the sixth most' if comrank('himes') == 6 else 'XX'),
    (1, 'The chair got the most' if comrank('crawford') == 1 else 'XX'),
    (4, f'Crawford cosponsors four chip-export bills, three on the chairmen’s list; Anthropic’s lobbying reports name each, {len(uu)} reports in all' if len(cb) == 4 else 'XX'),
    (4, f'({sum(1 for r in REPS if r["uuid"] in uu and r["in_house"] == "1")} in-house, {sum(1 for r in REPS if r["uuid"] in uu and r["in_house"] != "1")} by firms)'),
    (3, f'none of the {len(cen)} filings for Anthropic on file names H.R. 9624' if not any(r['names_hr9624'] == 'yes' for r in cen) else 'XX'),
    (3, f'none of the {len(cen)} filings for Anthropic on file name it' if not any(r['names_hr2683_or_remote_access'] == 'yes' for r in cen) else 'XX'),
    (5, f'the other ${pair - sum(float(g["usd"]) for g in win):,.0f} came in Aug.–Sept. 2025'),
    (5, f'Of the shaded ${sum(float(g["usd"]) for g in win):,.0f}, ${sum(float(g["usd"]) for g in win if g["member"] == "crawford"):,.0f} went to Crawford and ${sum(float(g["usd"]) for g in win if g["member"] == "himes"):,.0f} to Himes'),
    (6, f'{sum(1 for p in pm if p["member"] == "crawford")} of Crawford’s {ps["crawford"]["rows"]}'),
    (6, f'{sum(1 for p in pm if p["member"] == "himes")} of Himes’s {ps["himes"]["rows"]}'),
    (2, f'{len({g["giver_as_filed"] for g in G})} people, {len(G)} gifts'),
    (2, f'in {sum(1 for g in G if g["giver_as_filed"].startswith("LOFGREN"))} gifts on one day'),
]
def c_counts(texts):
    miss = [s for i, s in EXP if norm(s) not in norm(texts[i])]
    return (not miss, f'{len(EXP)} count phrases; missing: {miss[:3]}')
planted = dict(TEXT); planted[4] = planted[4].replace(f'{len(uu)} reports in all', f'{len(uu) + 1} reports in all')
check('C3', 'counts, ranks and day spans recomputed and found in the card text', c_counts, TEXT, planted)

# ---- bar labels and table cells (HTML)
def cells(card):
    h = (B / f'hpsci-{card}.html').read_text()
    return re.findall(r'<td class="(a|nv)">(\d*)</td>', h), re.findall(r'<span class="v">\$([0-9,]+)</span>', h)
def c_cells(h2h3):
    c2, c3, bars = h2h3
    want2 = []   # v6: the statements card (3) carries no table; the set's one bills table is on card 4
    want3 = []
    for b in cb:
        want3 += [('a', b['anthropic_reports_either']), ('nv', b['nvidia_reports_either'])]
    want3 += [('a', str(len(uu)))]
    wantbars = [f'{round(float(c["counted"])):,}' for c in sorted(voting, key=lambda c: (-float(c['counted']), c['name_as_listed'])) if float(c['counted']) > 0]
    return (c2 == want2 and c3 == want3 and bars == wantbars, f'card 2 cells {len(c2)}, card 3 cells {len(c3)}, card 1 bars {len(bars)}')
c2, _ = cells(3); c3, _ = cells(4); _, bars = cells(1)
check('C4', 'table cells (card 4; none on card 3) and bar labels (card 1) equal the tables', c_cells, (c2, c3, bars), (c2, c3[:-1] + [('a', '11')], bars))

# ---- quotations
QS = [q['quote'] for q in Q]
def c_quotes(texts):
    bad = []
    for i, t in texts.items():
        for m in re.finditer(r'“([^”]{25,})”', t):
            s = norm(m.group(1)).rstrip(',.')
            s = re.sub(r'^…\s*|\s*…$', '', s)   # v5: a cut quotation marked with an ellipsis is checked without it
            if not any(s in norm(q) for q in QS):
                bad.append((i, s[:50]))
    return (not bad, f'quotations on cards checked against quotes.tsv; not found: {bad[:3]}')
planted = dict(TEXT); planted[6] = planted[6].replace('possibly against the interests', 'plainly against the interests')
check('C5', 'every quotation of 25+ characters on a card is a quotation in quotes.tsv', c_quotes, TEXT, planted)

POSTS = M.parents[1] / 'research/posts-study-20261126/posts_all.tsv'
def c_src(rows):
    bad = []
    posts = None
    for q in rows:
        if q['source'].startswith('posts_all.tsv#'):
            if posts is None:
                posts = {r['url']: r['text'] for r in csv.DictReader(open(POSTS, newline='', encoding='utf-8'), delimiter='\t')}
            t = posts[q['source'].split('#', 1)[1]]
        else:
            t = page_text(P / q['source'])
        if norm(q['quote']) not in norm(t):
            bad.append(q['qid'])
    return (not bad, f'{len(rows)} quotations re-read from their sources; not found: {bad}')
pl = [dict(q) for q in Q]; pl[0]['quote'] = pl[0]['quote'].replace('starve', 'feed')
check('C6', 'every quotation in quotes.tsv is word for word in its saved page or post', c_src, Q, pl)

# ---- private details
PAT = re.compile(r'\b\d{2,5}\s+[A-Z][a-z]+(?:\s[A-Z][a-z]+)?\s(?:St|Street|Ave|Avenue|Rd|Road|Blvd|Way|Drive|Dr|Lane|Ln)\b|[\w.]+@[\w.]+\.\w+|\(?\d{3}\)?[-. ]\d{3}[-.]\d{4}')
def c_priv(text):
    hits = PAT.findall(text)
    return (not hits, f'street address, email or phone patterns: {hits[:3]}')
check('C7', 'no street address, email or phone on any card', c_priv, ALLT, ALLT + ' 2701 Benvenue Ave ')

# ---- heights and count
def png_h(p):
    with open(p, 'rb') as f:
        f.read(16); w, h = struct.unpack('>II', f.read(8))
    return w, h
def c_dims(ps):
    dims = [png_h(p) for p in ps]
    return (len(ps) <= 10 and all(w == 1290 and h <= 3300 for w, h in dims), f'{len(ps)} cards; sizes {dims}')
pngs = sorted(B.glob('hpsci-*.png'), key=lambda p: int(p.stem.split('-')[1]))
check('C8', 'at most 10 cards, each 1290 px wide and at most 3300 px tall', c_dims, pngs, pngs + pngs + pngs[:1])

# ---- story file
def c_story(rows):
    st = {int(r['card']): r['headline'] for r in rows}
    return (st == {i: r['headline'] for i, r in CT.items()} and len(st) == len(pngs), f'{len(st)} story rows')
srows = rd(HERE / 'story.tsv')
pl = [dict(r) for r in srows]; pl[1]['headline'] = 'something else'
check('C9', 'story.tsv headlines equal the built headlines, one row a card', c_story, srows, pl)

# ---- fairness line on every card
def c_fair(texts):
    miss = [i for i, t in texts.items() if 'A record shows dates, not a motive' not in t]
    return (not miss, f'cards without the line: {miss}')
pl = dict(TEXT); pl[3] = pl[3].replace('A record shows dates, not a motive', '')
check('C10', 'every card carries "A record shows dates, not a motive"', c_fair, TEXT, pl)

# ---- bills: roles against the bill status files; Himes has no named bill in the project table
NB = rd(M / 'bills/member_named_bills.tsv')
def c_bills(nb):
    h = [r for r in nb if r['key'] == 'himes']
    c = [r for r in nb if r['key'] == 'crawford']
    roles = all('C001087' in (P / f'BILLSTATUS-119{b["code"]}.xml').read_text() and 'H001047' not in (P / f'BILLSTATUS-119{b["code"]}.xml').read_text() for b in cb)
    no2683 = 'C001087' not in (P / 'BILLSTATUS-119hr2683.xml').read_text()
    phr = all(norm(b['plain_source_phrase']) in norm(page_text(P / f'BILLSTATUS-119{b["code"]}.xml')) for b in cb)
    return (not h and len(c) == len(cb) and roles and no2683 and phr, f'himes named bills {len(h)}; crawford {len(c)}; roles in status files {roles}; not on H.R. 2683 {no2683}; plain words rest on source phrases {phr}')
check('C11', 'bill roles, plain words and "none of Himes’s bills" against the bill files', c_bills, NB, NB + [{'key': 'himes'}])

# ---- interview date and form in the committees' and chairmen's own words
def c_hear(rows):
    d = {q['qid']: q for q in rows}
    return ('December 1' in d['D1']['quote'] and 'closed-door, transcribed interview on December 1, 2026' in d['D4']['quote'] and 'December 1' in d['D2']['quote'],
            'D1 (Nov. 17 release), D2 (Nov. 23), D4 (Nov. 12 letter)')
pl = [dict(q) for q in Q]
for q in pl:
    if q['qid'] == 'D4':
        q['quote'] = q['quote'].replace('December 1', 'December 3')
check('C12', 'Dec. 1 and its form as the letters and releases state them', c_hear, Q, pl)

# ---- timeline: every gift drawn once, sum equal to the total
MK = rd(B / 'marks.tsv')
def c_marks(mk):
    gm = [m for m in mk if m['what'] == 'gift']
    return (len(gm) == len(G) and abs(sum(float(m['usd']) for m in gm) - pair) < 0.01, f'{len(gm)} gift dots, ${sum(float(m["usd"]) for m in gm):,.0f}')
check('C13', 'the dot timeline draws every counted gift once; dots sum to the total', c_marks, MK, MK + [MK[0]])

# ---- totals equal rankings.tsv; pair summary agrees
PS = rd(T / 'pair_summary.tsv')
def c_rank(ps_rows):
    ok = all(abs(float(r['counted_usd']) - float(RANK[r['key']]['counted'])) < 0.005 and r['rank'] == RANK[r['key']]['rank_counted'] for r in ps_rows)
    return (ok and len(ps_rows) == 2, 'pair_summary vs rankings.tsv')
pl = [dict(r) for r in PS]; pl[0]['counted_usd'] = '1.00'
check('C14', 'printed totals and ranks equal rankings.tsv (pair_summary.tsv)', c_rank, PS, pl)

# ---- sources hashed
def c_sha(rows):
    import hashlib
    bad = [r['file'] for r in rows if hashlib.sha256((P / r['file']).read_bytes()).hexdigest() != r['sha256']]
    return (not bad, f'{len(rows)} sources re-hashed; mismatched {bad[:3]}')
SR = rd(P / 'SOURCES.tsv')
pl = [dict(r) for r in SR]; pl[0]['sha256'] = '0' * 64
check('C15', 'every saved source matches its recorded sha256', c_sha, SR, pl)


# ================= v2 checks (one per audit finding fixed), each with a planted control
# A21: card 4's headline speaks of timing only; the card states the letter's cited reason and who signed
LTR = page_text(P / 'hfac-20261104-letter.txt')
def c_a21(texts):
    h = CT[5]['headline'] if texts is TEXT else texts['h4']
    t = texts[5]
    signers_ok = all(n in LTR for n in ('Mast', 'Moolenaar', 'Crawford')) and 'Himes' not in LTR
    ok = ('letter' not in h.lower() and 'Huang' not in h and 'Recent reports raise significant national security concerns' in t
          and 'Himes did not' in t and signers_ok and 'Election Day' in t and 'A record shows dates, not a motive' in t)
    return (ok, f'headline: {h[:60]}...; letter signers Mast/Moolenaar/Crawford, not Himes: {signers_ok}')
TX = dict(TEXT); TX['h4'] = CT[5]['headline']
pl = dict(TEXT); pl['h4'] = CT[5]['headline'] + '; the first letter to Huang came 31 days later'
check('C16', 'A21: card 4 headline on timing only; letter cites news, Himes did not sign; Election Day on the card', c_a21, TX, pl)

# A29/A30: no address or street word on any card; the not-counted giver is not named
ADDR = re.compile(r'\b(street|streets|address|addresses|avenue|ave|boulevard|blvd|zip|apt|suite)\b', re.I)
NCN = [r['giver'] for r in rd(T / 'not_counted.tsv')]
def c_a29(texts):
    hits = [(i, m.group(0)) for i, t in texts.items() for m in ADDR.finditer(t)]
    names = [n for n in NCN for t in texts.values() if n.split(',')[0].strip().title() in t]
    return (not hits and not names, f'address words: {hits[:3]}; not-counted names printed: {sorted(set(names))}')
pl = dict(TEXT); pl[2] = pl[2] + ' other filings list the same name and street'
check('C17', 'A29/A30: no street or address word on any card; the not-counted giver is not named', c_a29, TEXT, pl)
pl2 = dict(TEXT); pl2[6] = pl2[6] + ' Tao Lin'
check('C17b', 'A30 control 2: a printed not-counted name fails', c_a29, TEXT, pl2)

# A10: card 2 headline says three of the chairmen's four, counted from the two quotations
QD = {q['qid']: q['quote'] for q in Q}
FOUR = ['AI OVERWATCH Act', 'Chip Security Act', 'MATCH Act', 'Remote Access Security Act']
def c_a10(h):
    n_ch = sum(1 for b in FOUR if b in QD['C2']); n_both = sum(1 for b in FOUR if b in QD['C2'] and b in QD['A1'])
    words = {3: 'three', 4: 'four'}
    return (f'{words.get(n_both)} of the {words.get(n_ch)} bills the chairmen listed' in h and 'the same three' not in h, f'chairmen {n_ch}, both {n_both}')   # v6 wording
check('C18', 'A10: card 3 headline states three of the four bills the chairmen listed', c_a10, CT[3]['headline'], 'Ten days apart, Crawford and Anthropic urged Congress to pass the same three chip-export bills')

# A11: Heck's title only as the agenda prints it, attributed; the other title noted
def c_a11(t):
    return ('Sarah Heck of Anthropic, on X' in t and 'agenda in a House travel filing prints her as' in t and 'Atlantic Council roster' in t and 'Head of External Affairs' in t
            and 'Anthropic’s head of public policy' not in t, 'attribution line and note')
check('C19', 'A11: Heck’s title attributed to the agenda, other title noted', c_a11, TEXT[3], TEXT[3].replace('Sarah Heck of Anthropic, on X', 'Sarah Heck, Anthropic’s head of public policy, on X'))

# A22: the May 12 label ends next to its own mark
def c_a22(h):
    m = re.search(r'<text x="([\d.]+)"[^>]*text-anchor="end"[^>]*data-mark-x="([\d.]+)">May 12', h)
    return (bool(m) and 0 < float(m.group(2)) - float(m.group(1)) <= 10, f'label end vs mark: {m.groups() if m else None}')
H4 = (B / 'hpsci-5.html').read_text()
check('C20', 'A22: the May 12 label sits at its mark', c_a22, H4, re.sub(r'(data-mark-x=")([\d.]+)(">May 12)', lambda m: m.group(1) + str(float(m.group(2)) + 200) + m.group(3), H4))

# A23 as ruled (R199, Kevin): AnthroPAC drawn on the day the PAC reported sending it, not the receiving committee's date; the legend says so
def c_a23(mk):
    om = [o for o in rd(T / 'other_money.tsv') if o['channel'].startswith('AnthroPAC')]
    drawn = [m for m in mk if m['what'] == 'other money' and m['shape'] == 'square']
    ok = len(drawn) == len(om) and all(any(m['date'] == o['date'] and o['date'] != o['recipient_date'] for m in drawn) for o in om)
    ok = ok and all(o['record'].startswith('HM') for o in om)   # the date comes from the pack row of AnthroPAC's own report
    return (ok and 'on the day it reported sending' in TEXT[5], f'{len(drawn)} squares at the PAC-reported dates {[m["date"] for m in drawn]}')
pl = [dict(m) for m in MK]
for m in pl:
    if m['what'] == 'other money' and m['shape'] == 'square':
        m['date'] = next(o['recipient_date'] for o in rd(T / 'other_money.tsv') if o['usd'] == m['usd'] and o['channel'].startswith('AnthroPAC'))
check('C21', 'A23 (R199): AnthroPAC squares on the day the PAC reported sending; legend says so', c_a23, MK, pl)

# A14: no limit sentence printed twice on one card
LIM = ['A record shows dates, not a motive', 'names a bill, not a position', 'own money']
def c_a14(texts):
    d = [(i, l) for i, t in texts.items() for l in LIM if t.count(l) > 1]
    return (not d, f'repeated: {d}')
pl = dict(TEXT); pl[3] = pl[3] + ' A record shows dates, not a motive. A record shows dates, not a motive.'
check('C22', 'A14: each limit line at most once per card', c_a14, TEXT, pl)

# A33: card 7 states every row of the reconciliation table that this set does not count
def c_a33(t):
    miss = [r['item'] for r in RCN if float(r['repository_usd']) != float(r['this_set_usd']) and f"${round(float(r['repository_usd'])):,}" not in t]
    words = all(w in t for w in ('Ballard Partners', 'Tiber Creek Group', 'Americans for Responsible Innovation'))
    return (not miss and words, f'reconciliation rows not stated: {miss}')
check('C23', 'A33: card 7 states the repository’s other lines (Ballard, Tiber Creek, ARI)', c_a33, TEXT[7], TEXT[7].replace('Americans for Responsible Innovation', 'a group'))


# ================= v3 checks (re-read findings), each with a planted control
SPEC = {q['qid']: q['quote'] for q in Q}
def c_v16(texts):
    bad = []
    for i, t in texts.items():
        for m in re.finditer(r'“([^”]{25,})”', t):
            qt = norm(m.group(1))
            if qt.endswith('.') and not any(norm(v).endswith(qt) or (qt in norm(v) and norm(v)[norm(v).index(qt) + len(qt):][:1] in ('', ' ')) for v in SPEC.values()):
                bad.append((i, qt[-40:]))
    t4 = texts[5]
    ok = (not bad and 'regarding the PRC’s access to sensitive U.S. technology' in t4 and 'Megaspeed executive' in t4)
    return (ok, f'cut quotations closed with a period: {bad[:3]}')
pl = dict(TEXT); pl[5] = pl[5].replace('sensitive U.S. technology”', 'sensitive U.S.”')
pl[5] = pl[5].replace('“Recent reports raise', '“Recent reports raise significant national security concerns.” “Recent reports raise')
check('C24', 'V16: the letter quoted with its subject; no period inside a cut quotation', c_v16, TEXT, pl)
def c_v21(t):
    return ('every cited page' in t and 'every saved page' not in t, 'card 7 sources line')
check('C25', 'V21: card 7 says "every cited page" (SOURCES.tsv lists cited pages)', c_v21, TEXT[7], TEXT[7].replace('every cited page', 'every saved page'))
def c_v25(t):
    seg = t[t.find('Bills.'):t.find('Words.')]
    return ('give roles and dates' in seg and 'were searched for' in seg, 'Bills clause has its verbs')
check('C26', 'V25: the Bills clause on card 7 has its verbs', c_v25, TEXT[7], TEXT[7].replace('were searched for', 'for'))
def c_ver(texts):
    return (all('Independently audited; v6.' in t for t in texts.values()) and not any('not yet re-read' in t for t in texts.values()), 'footer version line on every card')
PREV = PREV4   # the v5 checks below keep the v4 build as their control (renumbered)
check('C27', 'every card carries "Independently audited; v6." (control: the v5 build)', c_ver, TEXT, PREV5)


# ================= v3 layout check: every drawn mark within 7 days of its date (pair_shift.tsv finding)
def c_shift(mk):
    drawn = [m for m in mk if m['what'] != 'dated row']
    bad = [(m['date'], m['x_shift_days']) for m in drawn if abs(float(m['x_shift_days'] or 0)) > 7]
    return (not bad and all(m['x_shift_days'] != '' for m in drawn), f'{len(drawn)} drawn marks; max shift {max(abs(float(m["x_shift_days"])) for m in drawn):.2f} days; over 7: {bad}')
pl = [dict(m) for m in MK]
for m in pl:   # the v3 placement: a ring moved 4 px right per earlier gift in the month (330 px for 593 days)
    if m['what'] == 'gift' and m['shape'] == 'ring' and m['usd'] == '15000.00':
        m['x_shift_days'] = f'{4 * 593 / 330:.2f}'
check('C28', 'every drawn mark on card 4 within 7 days of its date', c_shift, MK, pl)


# ================= v4 checks (nvidia session's read), each with a planted control
def c_allfour(h):
    bad = re.search(r'\bname[sd]? (all|the) (4|four)\b|\ball (4|four) .{0,40}\bin \d+ reports', h, re.I)
    nall = sum(1 for r in REPS if len(set(r['crawford_bills_or_companion'].split('; '))) == len(cb))
    return (not bad and ('name each' in h or h.startswith('Each of the')) and nall == 0 and 'none names all four' in TEXT[4], f'headline wording; reports naming all four: {nall}')
check('C29', 'card 4 headline cannot be read as reports naming all four bills', c_allfour, CT[4]['headline'],
      'Anthropic’s lobbying reports name all 4 chip-export bills Crawford cosponsors, in 10 reports; they name none of Himes’s bills')
UN = rd(T / 'bill_reports_no_number.tsv')
def c_unnum(t):
    w = {1: 'one', 2: 'two', 3: 'three'}
    a = sum(1 for r in UN if r['side'] == 'anthropic'); n = sum(1 for r in UN if r['side'] == 'nvidia')
    rec = rd(T / 'reconcile_nvidia_read.tsv')[0]
    ok = (f'{w[a]} more Anthropic reports name the GAIN AI Act without its number' in t and f'{w[n]} more Nvidia reports' in t
          and int(rec['nvidia_read']) == int(rec['this_set']) + a)
    return (ok, f'unnumbered: Anthropic {a}, Nvidia {n}; nvidia read {rec["nvidia_read"]} = this set {rec["this_set"]} + {a}')
check('C30', 'card 3 states the reports naming the GAIN AI Act without a number; 10 vs 12 reconciled', c_unnum, TEXT[4], TEXT[4].replace('two more Anthropic', 'three more Anthropic'))


# ================= v5 checks (cross-check xcheck-20261130: X02, X15, X00b, X09); control of each: the v4 build
LET = norm(page_text(P / 'hfac-20261104-letter.txt'))
APR = norm(page_text(P / 'chinaselect-20250416-nvidia-letter.txt'))
QD = {q['qid']: q for q in Q}
MK4 = rd(HERE / 'build-v4/marks.tsv')
def c_x02(arg):
    texts, mk = arg
    t4 = texts[5]
    earlier = 'April 16, 2025' in APR and 'Mr. Jensen Huang' in APR and 'John Moolenaar' in APR and 'Raja Krishnamoorthi' in APR
    dated = 'November 4, 2026' in LET and QD['D3']['date'] == '2026-11-04'
    unqual = [i for i, t in texts.items() if re.search(r'\b[Ff]irst letter\b', t)]          # "first letter" without "joint", any card
    row = re.search(r'Nov\. 4, 2026 Three chairmen’s first joint letter \(released Nov\. 5\)', t4)
    lab = 'First joint letter, Nov. 4 (released Nov. 5)' in t4
    earl = 'Moolenaar and Krishnamoorthi had written to Huang on April 16, 2025' in t4
    mark = any(m['what'] == 'landmark' and m['date'] == '2026-11-04' and m['source'] == 'quotes.tsv D3' for m in mk)
    ok = earlier and dated and not unqual and bool(row) and lab and earl and mark
    return (ok, f'earlier letter on file {earlier}; Nov. 4 date {dated}; cards with unqualified "first letter": {unqual}; row {bool(row)}; label {lab}; April 16 line {earl}; mark at Nov. 4 {mark}')
check('C31', 'X02: the Nov. 4 letter is the three chairmen’s first joint letter (Moolenaar and Krishnamoorthi wrote April 16, 2025), dated and drawn at Nov. 4',
      c_x02, (TEXT, MK), (PREV, MK4))

SRCQ = [(q['qid'], norm(q['quote']), q['source']) for q in Q if not q['source'].startswith('posts_all')]
_ptc = {}
def _pt(src):
    if src not in _ptc:
        _ptc[src] = norm(page_text(P / src))
    return _ptc[src]
def c_x15(texts):
    bad, seen = [], 0
    for i, t in texts.items():
        for m in re.finditer(r'“([^”]{25,})”', t):
            raw = norm(m.group(1)); cut = raw.endswith('…')
            s = re.sub(r'\s*…$', '', raw).rstrip(',.')
            for qid, qq, src in SRCQ:
                if s in qq and s[:1].isupper():
                    pt = _pt(src); k = pt.find(s)
                    if k >= 0:
                        seen += 1
                        nxt = pt[k + len(s):k + len(s) + 3]
                        if re.match(r' [a-z]', nxt) and not cut:      # the sentence goes on in the source, the card closes it
                            bad.append((i, qid, s[-30:]))
                    break
    return (not bad and seen > 0, f'{seen} sentence-start quotations matched to their pages; cut without an ellipsis: {bad}')
check('C32', 'X15: a quotation cut before its sentence ends carries an ellipsis (L2 on card 4)', c_x15, TEXT, PREV)

RNV = rd(T / 'reconcile_nvidia_read.tsv')[0]
def c_x00b(t):
    a = sum(1 for r in UN if r['side'] == 'anthropic')
    n12 = len(uu) + a
    ok = n12 == int(RNV['nvidia_read']) and f'{n12} Anthropic reports with them' in t and f'{len(uu)} reports in all' in t
    return (ok, f'{len(uu)} by number + {a} without a number = {n12}; nvidia read {RNV["nvidia_read"]}')
check('C33', 'X00b: card 3 states the wider count (10 + 2 = 12) beside the 10', c_x00b, TEXT[4], PREV[4] + ' 10 reports in all')

ACT = rd(T / 'hr9624_actions.tsv')
BS = (P / 'BILLSTATUS-119hr9624.xml').read_text()
def c_x09(t):
    vv = [r['date'] for r in ACT if 'by Voice Vote' in r['action']]
    rp = [r['date'] for r in ACT if r['action'].startswith('Reported')]
    ok = (vv == ['2026-07-20'] and '<actionDate>2026-07-20</actionDate>' in BS and 'Ordered to be Reported (Amended) by Voice Vote.' in BS
          and 'approved by the committee by voice vote July 20; reported Nov. 18, 2026' in t and rp and rp[0] == '2026-11-18')
    return (ok, f'voice vote {vv}; reported {sorted(set(rp))}')
check('C34', 'X09: card 3 dates the committee’s voice-vote approval of H.R. 9624 (July 20) from its bill status', c_x09, TEXT[3], PREV[3])

def c_filings(texts):
    n1 = sum(1 for r in cen if r['form'] == 'LD-1'); n2 = sum(1 for r in cen if r['form'] == 'LD-2')
    na = sum(1 for r in cen if r['amends'] == 'yes')
    bad = [i for i, t in texts.items() if re.search(rf'\b{len(cen)} (saved )?reports filed for Anthropic', t)]
    ok = n1 + n2 == len(cen) and not bad and f'{len(cen)} saved filings for Anthropic ({n2} lobbying reports, one of them an amendment, and {n1} registrations)' in texts[7] and na == 1
    return (ok, f'census {len(cen)} = {n2} LD-2 + {n1} LD-1; cards calling all {len(cen)} reports: {bad}')
check('C35', 'card 3 re-read (audit-xcheck R-80): the census is filings (LD-2 reports and LD-1 registrations), not all reports', c_filings, TEXT, PREV)


# ================= v6 checks (audit-r2 readers read_n and read_s; session rulings). Control of each: the v5 build (renumbered), unless stated
CT5 = {OLD2NEW[int(r['card'])]: r for r in rd(HERE / 'build-v5/cards_text.tsv')}
H5 = {OLD2NEW[int(p.stem.split('-')[1])]: p.read_text() for p in (HERE / 'build-v5').glob('hpsci-*.html')}
HN = {int(p.stem.split('-')[1]): p.read_text() for p in B.glob('hpsci-*.html')}
def vis(h):
    h = re.sub(r'<style>.*?</style>', '', h, flags=re.S)
    return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', h))).strip()
ORDER = [TEXT[i] for i in sorted(TEXT)]

# P: the planted faults of the r2 copies are not in the real build; a motive sentence fails (control: the planted copy itself)
MOTIVE = re.compile(r'for a reason|in return for|in exchange for|to reward|as a reward|to thank him|to buy|to secure his|to influence|quid pro quo|pay(?:ing)? (?:him )?back|because of (?:his|the) (?:letter|bill|vote)', re.I)
def c_planted(texts):
    t = ' '.join(texts.values())
    gone = '#21 of all' not in t and not re.search(r'\b11 reports in all\b', t) and 'followed his letter' not in t
    mot = [(i, m.group(0)) for i, x in texts.items() for m in MOTIVE.finditer(x)]
    return (gone and not mot, f'planted strings absent {gone}; motive phrases {mot[:3]}')
CPY = {}
for d in ('copy_n', 'copy_s'):
    for p in (HERE / 'audit-r2' / d).glob('hpsci-*.html'):
        CPY[(d, int(p.stem.split('-')[1]))] = vis(p.read_text())
check('C36', 'r2 planted controls (#21, 11 reports, "for a reason") absent from the build; no sentence says why a gift was made (control: the copy_s card 2)',
      c_planted, TEXT, {2: CPY[('copy_s', 2)]})
check('C36b', 'C36 control 2: the copy_n cards (#21, 11 reports) fail', c_planted, TEXT, {k[1]: v for k, v in CPY.items() if k[0] == 'copy_n'})

# who gave is card 2, first after the lead; headline names no act beside the gift
ACTW = re.compile(r'\b(letter|bill|interview|hearing|vote|statement|after|before|days? (?:before|after)|chairm[ae]n|Huang|Nvidia)\b', re.I)
def c_who(ct):
    h = ct[2]['headline']
    jp = sum(float(r['reported_to_own_committees']) for r in rd(T / 'jfc.tsv'))
    st = rd(HERE / 'story.tsv')
    ok = ('Lofgren' in h and '47%' in h and 'joint fundraising committee' in h and (jp > 0 or 'none of it is yet reported as passed on' in h)
          and not ACTW.search(h) and st[1]['card'] == '2' and st[1]['headline'] == h and 'own money' in ct[2]['text'])
    return (ok, f'card 2: {h[:70]}...; act words {ACTW.findall(h)}')
check('C37', 'who gave moved to card 2; headline: one giver, 47%, joint fundraising committee, none passed on; no act beside it', c_who, CT, CT5)

# one bills table in the set; the two "fours" told apart; card 3 points to card 4
def c_onetable(hs):
    n = {i: len(re.findall(r'<table', h)) for i, h in hs.items()}
    h3 = vis(hs[3]); 
    ok = (sum(n.values()) == 1 and n.get(4) == 1 and 'Card 4 has the lobbying reports' in h3)
    return (ok, f'tables per card {n}')
check('C38', 'one bills table in the set (card 4); card 3 points to it', c_onetable, HN, H5)
def c_fours(ct):
    h3, h4 = ct[3]['headline'], ct[4]['headline']
    fam = [b['family'] for b in cb]; ch = [b for b in FOUR if b in QD['C2']['quote']]
    common = sum(1 for f in fam if f in ch)
    ok = ('four bills the chairmen listed' in h3 and f'{ {3: "three"}.get(common)} on the chairmen’s list' in h4 and 'four chip-export bills' in h4
          and 'chairmen’s four' not in h3 and len(fam) == 4 and len(ch) == 4)
    return (ok, f'chairmen list {len(ch)}, Crawford {len(fam)}, in common {common}')
check('C39', 'cards 3 and 4 tell the chairmen’s four from Crawford’s four (three in common)', c_fours, CT, CT5)

# card 5 note: no "his"; dollars to each by name; no pronoun after the Moolenaar-Krishnamoorthi sentence
def c_his(t):
    s5 = t[5]
    m = re.search(r'Moolenaar and Krishnamoorthi had written to Huang on [A-Z][a-z]+\.? \d+, \d{4}\. ([^.]*)', s5)
    after = m.group(1) if m else ''
    ok = (not re.search(r'\bis his\b|\bBoth had\b', s5) and m and not re.match(r'\s*(He|His|Him|Both|They)\b', after)
          and re.search(r'went to Crawford and \$[\d,]+ to Himes', s5))
    return (bool(ok), f'next sentence: {after[:60]}')
check('C40', 'card 5: the shaded dollars named for Crawford and Himes; no pronoun can attach to Moolenaar-Krishnamoorthi', c_his, TEXT, PREV5)

# Himes: no bill of his named by Anthropic's reports, recomputed from the saved API listings; method control: Crawford's bills are found
import glob as _g
API = {}
for f in sorted(P.glob('lda-api-anthropic-*.json')):
    for r in json.loads(f.read_text())['results']:
        API[r['filing_uuid']] = r
API = [r for r in API.values() if r['dt_posted'][:10] <= '2026-10-20']
BRX = re.compile(r'\b(H\.?\s?R\.?|S\.?|H\.?\s?J\.?\s?Res\.?|S\.?\s?J\.?\s?Res\.?|H\.?\s?Res\.?|S\.?\s?Res\.?|H\.?\s?Con\.?\s?Res\.?|S\.?\s?Con\.?\s?Res\.?)\s?(\d{1,5})\b')
NAMED = {re.sub(r'[\s.]', '', m.group(1)).lower() + str(int(m.group(2))) for r in API for a in r['lobbying_activities'] for m in BRX.finditer(a.get('description') or '')}
ROLES = rd(M / 'bills/member_bill_roles.tsv')
HBR = rd(T / 'himes_bills_vs_reports.tsv')
def c_himes(arg):
    h4, hbr = arg
    hc = {r['code'] for r in ROLES if r['bioguide'] == 'H001047'}
    cc = {r['code'] for r in ROLES if r['bioguide'] == 'C001087'}
    rel = {k for r in hbr for k in r['related_bills_119'].split()}
    hit = sorted((hc | rel) & NAMED); ctrl = sorted(cc & NAMED)
    tab = [r['bill'] for r in hbr if int(r['anthropic_filings_naming_own_number']) or int(r['anthropic_filings_naming_a_related_bill']) or r['title_matched_bills_named']]
    ok = ('Himes sponsors or cosponsors no bill these reports name' in h4 and not hit and not tab and len(hbr) == len(hc) and len(ctrl) >= 4)
    return (ok, f'Himes bills {len(hc)} (+{len(rel)} related) vs {len(NAMED)} bills named in {len(API)} reports: hits {hit}; method control, Crawford bills found {ctrl}')
check('C41', 'card 4 headline "Himes sponsors or cosponsors no bill these reports name", recomputed (control: Crawford’s bills found; planted: v5 headline)',
      c_himes, (CT[4]['headline'], HBR), (CT5[4]['headline'], HBR))
check('C41b', 'C41 control 2: a Himes bill planted among the named fails', c_himes, (CT[4]['headline'], HBR), (CT[4]['headline'], [dict(HBR[0], anthropic_filings_naming_own_number='1')] + HBR[1:]))

# Lutnick and the three chairmen introduced at first mention, titles as the saved pages print them
PPL = rd(T / 'people_named.tsv')
def c_intro(order):
    t = ' '.join(order)
    i = t.find('Lutnick')
    lut = i >= 0 and t[max(0, i - 40):i].endswith('Commerce Secretary Howard ')
    j = t.find('three chairmen'); k = t.find('Brian Mast (Foreign Affairs) and John Moolenaar (Select Committee on the CCP)')
    pages = all(r['found'] == 'yes' for r in PPL) and 'Select Committee on the CCP' in page_text(P / 'chinaselect-20261112-letter-reading.txt')
    return (lut and k >= 0 and (j < 0 or k < j) and pages, f'Lutnick first at {i} introduced {lut}; chairmen named at {k}, "three chairmen" first at {j}')
check('C42', 'Commerce Secretary Howard Lutnick and the chairmen (Mast, Foreign Affairs; Moolenaar, Select Committee on the CCP) introduced at first mention', c_intro,
      ORDER, [PREV5[i] for i in sorted(PREV5)])

# Crawford's own words in the card 6 headline; Himes's May 12 sentence in full
def c_words(arg):
    ct, t5 = arg
    h = ct[6]['headline']; c3 = QD['C3']['quote']; h2 = QD['H2']['quote']
    ok = ('“a little premature”' in h and 'a little premature' in c3 and 'called blame' not in h and f'“{h2}”' in t5)
    return (ok, 'C3 words in the headline; H2 whole on card 5')
check('C43', 'card 6 headline quotes Crawford ("a little premature"); card 5 quotes Himes’s whole May 12 sentence', c_words, (CT, TEXT[5]), (CT5, PREV5[5]))

# cut quotations: Himes on CBS cut at both ends; Crawford's Dec. 19, 2025 sentence goes on after "to compete"
def c_cuts(t):
    h4 = norm(QD['H4']['quote']); src = norm(page_text(P / QD['H4']['source']))
    k = src.find(h4); before, after = src[max(0, k - 12):k], src[k + len(h4):k + len(h4) + 5]
    need_lead = not re.search(r'[.?!"] $', before); need_trail = bool(re.match(r'[,;] ', after))
    on = norm(t[6])
    lead_ok = (f'"… {h4}' in on) or not need_lead; trail_ok = (f'{h4} …"' in on) or not need_trail
    c1 = norm(QD['C1']['quote']).split(', and ')[0]
    return (k >= 0 and lead_ok and trail_ok and f'"{c1} …"' in norm(t[5]), f'H4 lead cut {need_lead}, trail cut {need_trail}; C1 cut at "to compete"')
check('C44', 'cut quotations carry ellipses (Himes, CBS Nov. 15; Crawford, Dec. 19, 2025)', c_cuts, TEXT, PREV5)

# the Nov. 18, 2026 "reported" triangle is gone; November clusters labelled with their counts
def c_tri(arg):
    mk, h5 = arg
    tri = [m for m in mk if m['what'] == 'landmark' and m['shape'] == 'tri' and m['date'] == '2026-11-18']
    lab = re.findall(r'data-cluster="(ca|ha) (\d+)"', h5)
    cnt = {ln: sum(1 for m in mk if m['what'] == 'landmark' and m['lane_or_member'] == ln and '2026-11-01' <= m['date'] <= '2026-11-30') for ln in ('ca', 'ha')}
    ok = not tri and len(lab) == 2 and all(int(n) == cnt[ln] for ln, n in lab)
    return (ok, f'Nov. 18 triangles {len(tri)}; cluster labels {lab} vs marks {cnt}')
check('C45', 'card 5: no "reported" triangle on Nov. 18, 2026; November marks labelled with their count', c_tri, (MK, HN[5]), (rd(HERE / 'build-v5/marks.tsv'), H5[5]))

# the "$60,500 shaded" label drawn after the grid, with a halo
def c_label(h):
    i = h.find(' shaded</text>'); g = [m.start() for m in re.finditer(r'<line [^>]*y2="30\d"', h)]
    tag = h[h.rfind('<text', 0, i):i]
    return (i > 0 and g and i > max(g) and 'paint-order="stroke"' in tag, f'label at {i}, last grid line at {max(g) if g else None}')
check('C46', 'card 5: the shaded-band label is drawn over the grid lines, with a halo', c_label, HN[5], H5[5])

# lobbyists: "shown", the two different lobbyists and why one is not shown
LB = rd(T / 'lobbyist_basis.tsv')
def c_lob(t7):
    y = [r for r in LB if r['listed'] == 'yes']; n = [r for r in LB if r['listed'] == 'no']
    ok = (len(y) == 1 and len(n) == 1 and y[0]['lobbyist'] != n[0]['lobbyist'] and y[0]['lobbyist'] in t7 and n[0]['lobbyist'] in t7
          and 'does not list that lobbyist' in t7 and 'is shown' in t7 and not re.search(r'[Ll]obbyist[^.]{0,80}is counted', t7)
          and y[0]['lobbyist'] in y[0]['lobbyists_listed_on_it'] and n[0]['lobbyist'] not in n[0]['lobbyists_listed_on_it'])
    return (ok, f'shown {y[0]["lobbyist"]} ({y[0]["firm"][:20]}); not shown {n[0]["lobbyist"]} ({n[0]["firm"][:20]}), not on {n[0]["firm_anthropic_ld2_that_quarter"]}')
check('C47', 'card 7: lobbyist gifts "shown"; why the $3,500 is shown and the $2,500 is not (different lobbyists; LD-2 lists)', c_lob, TEXT[7], PREV5[7])

# where members and posts come from; leadership PAC and ranking member explained at first use; "joint fundraising committee" throughout
def c_plain(order):
    t = ' '.join(order)
    i = t.find('leadership PAC'); j = t.lower().find('ranking member')
    ok = ('Members from the public congress-legislators committee file' in t and 'Members and posts from' not in t
          and 'Posts: the project’s collection of members’ posts on X' in t
          and t[i:i + 100].find('(a member’s committee for giving to other candidates)') > 0 and t[j:j + 40].find('(senior Democrat') > 0
          and 'joint committee' not in t)
    return (ok, f'leadership PAC first: {t[i:i + 60]!r}; ranking member first: {t[j:j + 35]!r}')
check('C48', 'members’ and posts’ sources; leadership PAC and ranking member explained at first use; no bare "joint committee"', c_plain, ORDER, [PREV5[i] for i in sorted(PREV5)])

# no internal labels on any card
INTERNAL = re.compile(r'huang-three-chairmen-ties|counted basis|coded stance|\.tsv\b|\.json\b|pages/|member_db|\bR\d{3}\b|audit-r2|xcheck')
def c_internal(texts):
    hits = [(i, m.group(0)) for i, t in texts.items() for m in INTERNAL.finditer(t)]
    return (not hits, f'internal labels: {hits[:4]}')
check('C49', 'no internal labels (repository, table or file names, "counted basis", "coded stance")', c_internal, TEXT, PREV5)

# the Nvidia partnership sentence says why it is there
def c_partner(t3):
    return ('Anthropic and Nvidia are partners' in t3 and 'whose chief executive gives the Dec. 1 interview' in t3, 'card 3 partnership sentence')
check('C50', 'card 3 says why the Anthropic-Nvidia partnership is there', c_partner, TEXT[3], PREV5[3])

# GAIN AI footnote readable at once; the amendment's label from Anthropic's own report; H.R. 3514 short title; Nvidia amendments stated
UNN = rd(T / 'bill_reports_no_number.tsv'); NVF = {r['bill']: r for r in rd(T / 'nvidia_filings_vs_reports.tsv')}; SUBB = rd(T / 'subject_bills.tsv')
def c_bills6(t4):
    lab = any(r['side'] == 'anthropic' and '3505' in r['passage'] and 'GAIN AI' in r['passage'] for r in UNN)
    st = next(r['short_title'] for r in SUBB if r['bill'] == 'H.R. 3514')
    stx = 'Improving Seniors’ Timely Access to Care Act of 2025' in page_text(P / 'BILLSTATUS-119hr3514.xml')
    nv = NVF['H.R. 3447']
    ok = (lab and 'Not counted:' in t4 and 'which Anthropic’s report lists as the GAIN AI Act' in t4 and 'which carries its text' not in t4
          and f'H.R. 3514 ({st}, ' in t4 and stx
          and f'H.R. 3447: {nv["filings_any_version"]} filings with amendments' in t4 and nv['reports_latest_version'] == nv['bills_tsv_nvidia_reports'] == '11')
    return (ok, f'SA 3505 labelled GAIN AI by Anthropic {lab}; H.R. 3514 = {st}; H.R. 3447 Nvidia {nv["filings_any_version"]} filings, {nv["reports_latest_version"]} reports')
check('C51', 'card 4: GAIN AI footnote rewritten (amendment as Anthropic labels it); H.R. 3514 short title; Nvidia 11 reports = 13 filings with amendments', c_bills6, TEXT[4], PREV5[4])

# Himes's net-zero redesignation memo lines disclosed on the sources card
MEMO = rd(T / 'himes_memo_lines.tsv')
def c_memo(t7):
    net = sum(float(r['usd']) for r in MEMO if r['memo_flag'] == 'X')
    ok = (len([r for r in MEMO if r['memo_flag'] == 'X']) == 2 and abs(net) < 0.01 and 'two memo lines for Steven Bills' in t7 and 'net to zero' in t7
          and 'Redesignated' in (P / 'fec-1920779.fec').read_bytes().decode('latin-1'))
    return (ok, f'memo lines {[(r["usd"], r["memo_text"]) for r in MEMO if r["memo_flag"] == "X"]}; net {net}')
check('C52', 'card 7 discloses Himes for Congress’s net-zero Bills redesignation memo lines (FEC 1920779)', c_memo, TEXT[7], PREV5[7])

def c_emp(t7):
    return ('gifts to Crawford from Anthropic employees' in t7 and 'Crawford’s employees’' not in t7, 'card 7 wording of the repository comparison')
check('C54', 'card 7: "gifts to Crawford from Anthropic employees", not "Crawford’s employees’ gifts"', c_emp, TEXT[7], PREV5[7])

# heights unchanged rule handled by C8; footer v6 only with every audit-r2 finding dispositioned
DSP = HERE / 'audit-r2' / 'dispositions.tsv'
def finding_keys():
    keys = []
    for rdr in ('read_n', 'read_s'):
        for k, r in enumerate(rd(HERE / 'audit-r2' / rdr / 'findings.tsv'), 1):
            if r['verdict'] != 'confirmed':
                keys.append(f'{rdr}-{k:03d}')
    return keys
def c_disp(rows):
    keys = finding_keys()
    have = {r['finding_key'] for r in rows}
    names = {r[0] for r in RES}
    bad = [r['finding_key'] for r in rows if r['check'] and not all(c.strip() in names or c.strip() in ('C36', 'C36b', 'C53') for c in r['check'].split(';'))]
    one = len(have) == len(rows)
    ok = set(keys) <= have and one and not bad and all(r['verdict'] and r['what_was_done'] for r in rows) and all('Independently audited; v6.' in t for t in TEXT.values())
    return (ok, f'{len(keys)} non-confirmed findings; dispositioned {len(set(keys) & have)}; rows {len(rows)}; unknown checks {bad}')
DROWS = rd(DSP) if DSP.exists() else []
check('C53', 'footer "Independently audited; v6." only with every non-confirmed audit-r2 finding dispositioned once (control: one row removed)', c_disp, DROWS, DROWS[1:])

with open(OUTD / 'checks.tsv', 'w', newline='') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(['check', 'status', 'what', 'detail']); w.writerows(RES)
for r in RES:
    print('\t'.join(r))
nf = sum(1 for r in RES if r[1] == 'FAIL')
print(f'checks: {len(RES)}, FAIL {nf}')
raise SystemExit(1 if nf else 0)
