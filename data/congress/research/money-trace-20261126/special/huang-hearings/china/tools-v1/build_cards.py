"""Build the China-committee pair set (Moolenaar, chair; Khanna, ranking member) as HTML from tables/ only; numbers by script.
Run: python3 -I tools/build_cards.py [--out DIR]   -> DIR/china-<n>.html, DIR/cards_text.tsv, DIR/timeline_marks.tsv, DIR/jobs.json
PNG: /home/kevin/.venvs/memes/bin/python /mnt/data/projects/anthropic/congress/scripts/alt_member_dossier_x_capture.py DIR/jobs.json
Style: tools/card_style.css (copied from the project's card files). Marker shapes: scripts/dot_timeline.py shape()/icon(), imported read-only."""
import csv, datetime as dt, html, json, math, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[4]
M = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
from dot_timeline import shape, icon  # noqa: E402  (read-only import of the shared marker shapes)

T = HERE / 'tables'
OUT = HERE / 'build'
if '--out' in sys.argv:
    OUT = Path(sys.argv[sys.argv.index('--out') + 1]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
CSS = (HERE / 'tools/card_style.css').read_text()
ACC, ACCD, INK, MUT, MUT2, RULE, NAVY, CARD = '#C96442', '#9A3E20', '#141413', '#4A4843', '#77736A', '#E1DCD0', '#3D4F6B', '#FFFFFF'
MON = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
KEYS = ['moolenaar', 'khanna']
SUR = {'moolenaar': 'Moolenaar', 'khanna': 'Khanna'}
FAIR = 'A person’s gift is that person’s own money. A record shows a date, not a motive.'
EXTRA = """
.duo{display:grid;grid-template-columns:1fr 1fr;gap:0 14px;margin-top:16px}
.duo .c{padding-left:11px;border-left:3px solid #C96442}
.duo .who2{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:19px;line-height:1.15}
.duo .rl{font-size:10.2px;color:#4A4843;margin-top:3px;line-height:1.3;font-weight:500}
.duo .n{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:38px;letter-spacing:-1px;line-height:1.05;margin-top:8px}
.duo .l{font-size:11.6px;font-weight:600;margin-top:3px;line-height:1.3}
.duo .l em{font-style:normal;color:#9A3E20}
.duo .s{font-size:10.2px;color:#4A4843;margin-top:4px;line-height:1.38}
.big2{margin-top:14px;font-size:12.4px;line-height:1.45;color:#141413;border-top:1px solid #E1DCD0;padding-top:9px}
.q{font-size:12.2px;line-height:1.45;padding:7px 0 7px 11px;border-left:2px solid #E1DCD0;margin-top:9px}
.q.a{border-left-color:#C96442}
.q .w{display:block;font-size:9.6px;color:#77736A;margin-top:3px;line-height:1.35}
.q .sp{display:block;font-size:9.2px;letter-spacing:1px;text-transform:uppercase;font-weight:700;color:#4A4843;margin-bottom:2px}
.lgd{display:flex;flex-wrap:wrap;gap:2px 10px;font-size:9.2px;color:#4A4843;margin:6px 13px 2px}
.lgd span{display:inline-flex;align-items:center;gap:4px}
.dl{display:grid;grid-template-columns:76px 14px 1fr;gap:0 5px;align-items:baseline;font-size:10.8px;line-height:1.38;padding:3.5px 0;border-top:1px solid #EEEBE2}
.dl .dd{font-weight:700;color:#4A4843;font-size:10.2px}
.dl svg{vertical-align:-1px}
.bk{padding:8px 0 8px;border-top:1px solid #EEEBE2}
.bk:first-of-type{border-top:0}
.bk .h{display:grid;grid-template-columns:1fr 54px 50px;gap:0 6px;align-items:baseline}
.bk .bn{font-weight:700;font-size:12.8px}
.bk .bt{font-size:11.6px;font-weight:600}
.bk .of{display:block;font-size:9.6px;color:#77736A;line-height:1.35;margin-top:2px}
.bk .na,.bk .nn{text-align:right;font-weight:700;font-size:15px}
.bk .na{color:#9A3E20} .bk .nn{color:#6F7B62} .bk .z{color:#77736A;font-weight:400}
.bk .roles{margin-top:4px;font-size:10.2px;color:#4A4843;line-height:1.5}
.bk .tag{display:inline-block;font-size:7.6px;letter-spacing:0.6px;font-weight:700;text-transform:uppercase;padding:1.2px 4px;border-radius:3px;border:1px solid #3D4F6B;color:#3D4F6B;margin-left:4px;vertical-align:1.5px}
.bk .cnt{font-size:9.4px;color:#77736A;margin-top:2px;line-height:1.3}
.colh{display:grid;grid-template-columns:1fr 54px 50px;gap:0 6px;font-size:8.2px;letter-spacing:0.7px;text-transform:uppercase;color:#77736A;font-weight:700;padding-bottom:5px;border-bottom:1px solid #E1DCD0;line-height:1.25}
.colh span+span{text-align:right}
.gt{display:grid;grid-template-columns:1fr 58px 58px 34px;gap:0 6px;align-items:baseline;font-size:11.2px;padding:4.2px 0;border-top:1px solid #EEEBE2;line-height:1.3}
.gt.hd{font-size:8.2px;letter-spacing:0.7px;text-transform:uppercase;color:#77736A;font-weight:700;border-top:0;padding-bottom:5px;border-bottom:1px solid #E1DCD0}
.gt .r{text-align:right;font-weight:700}
.gt .z{color:#B5B0A5;font-weight:400}
.gt .o{display:block;font-size:9.2px;color:#77736A;font-weight:400}
.gt .nm{font-weight:600}
.gt.top .nm:before{content:"▲ ";font-size:8px;color:#9A3E20}
.gt.sum{border-top:1.5px solid #E1DCD0;font-weight:700}
.src{font-size:10.2px;line-height:1.45;color:#4A4843;padding:5px 0;border-top:1px solid #EEEBE2}
.src b{color:#141413}
.ic{display:inline-block}
"""
_TEXT = []   # (card, kind, text) for cards_text.tsv


def rd(n):
    return list(csv.DictReader(open(T / n, newline='', encoding='utf-8'), delimiter='\t'))


def tsv(p):
    return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))


def usd(v):
    return f'${v:,.0f}'


def dlong(s):
    d = dt.date.fromisoformat(s)
    return f'{MON[d.month - 1]} {d.day}, {d.year}'


def dshort(s):
    d = dt.date.fromisoformat(s)
    return f'{MON[d.month - 1]} {d.day}'


def esc(s):
    return html.escape(s, quote=False)


def num_word(n):
    return ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten'][n] if n <= 10 else str(n)


SUM = {r['key']: r for r in rd('pair_summary.tsv')}
G = rd('gifts.tsv')
GV = rd('givers.tsv')
BL = rd('bills.tsv')
REP = rd('anthropic_reports.tsv')
OTH = rd('other_subject_bills.tsv')
POSTS = rd('posts.tsv')
NV = {r['key']: r for r in rd('nvidia.tsv')}
LM = tsv(HERE / 'tools/landmarks_manual.tsv')
Q = {r['id']: r for r in tsv(HERE / 'tools/quotes.tsv')}
STORY = {r['card']: r for r in tsv(HERE / 'story.tsv')}
BUILT = dt.date.today().isoformat()   # local calendar day (America/Chicago), as the project's cards print it
FILED = max(dt.datetime.fromtimestamp((M / g['filing_path'].replace('research/money-trace-20261126/', '')).stat().st_mtime).date()
            for g in G if g['filing_path'].startswith('research/money-trace-20261126/filings/')).isoformat()
TOT = {k: float(SUM[k]['counted_usd']) for k in KEYS}
PAIR = sum(TOT.values())
N = 9
SOURCES_LINE = (f'Sources: FEC filings on file {dlong(FILED)}; Senate lobbying filings; the committees’ letters and releases; '
                f'the hearing transcript; posts on X. Built {dlong(BUILT)}. Draft, not independently audited.')


def q(i):
    return esc(Q[i]['quote'])


def page(i, kicker, headline, body, lead=False):
    assert STORY[str(i)]['headline'] == headline, (i, headline, STORY[str(i)]['headline'])
    _TEXT.append((i, 'headline', headline))
    h = (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{EXTRA}</style></head><body class="card">'
         f'<div class="mast"><span>{"ANTHROPIC &amp; CONGRESS · THE HUANG INTERVIEWS" if lead else "CHINA COMMITTEE · ANTHROPIC &amp; CONGRESS"}</span>'
         f'<span class="pg">{i} / {N}</span></div>')
    if not lead:
        h += f'<div class="ph"><div class="k">{esc(kicker)}</div><h2>{esc(headline)}</h2></div>'
    h += body
    h += f'<div class="sp"></div><div class="foot"><b>{FAIR}</b><br>{esc(SOURCES_LINE)}</div></body></html>'
    (OUT / f'china-{i}.html').write_text(h, encoding='utf-8')


# ---------------------------------------------------------------- card 1: lead
def card1():
    k_m, k_k = SUM['moolenaar'], SUM['khanna']
    people = len({g['person_key'] for g in G})
    gifts = len(G)
    cols = ''
    for k, role in [('moolenaar', 'R-Mich. · Chair'), ('khanna', 'D-Calif. · Ranking member')]:
        s = SUM[k]
        cols += (f'<div class="c"><div class="who2">Rep. {esc(s["name"])}</div><div class="rl">{role}</div>'
                 f'<div class="n">{usd(TOT[k])}</div><div class="l">from {s["givers"]} <em>Anthropic employees</em></div>'
                 f'<div class="s">{s["gifts"]} gifts, {dlong(s["first_date"])}–{dlong(s["last_date"])} · {esc(s["rank_text"])} in such gifts</div></div>')
    hl = STORY['1']['headline']
    body = (f'<div class="who"><div class="name" style="font-size:25px">{esc(hl)}</div>'
            f'<div class="role">House Select Committee on the Strategic Competition between the United States and the Chinese Communist Party</div></div>'
            f'<div class="duo">{cols}</div>'
            f'<div class="big2">Together {usd(PAIR)} from {people} people in {gifts} gifts, all to their own campaign committees. '
            f'Nothing from Anthropic’s PAC or from its registered lobbyists.</div>'
            '<ul class="pts">'
            f'<li>On Dec. 1, Nvidia’s Jensen Huang sits for a transcribed interview before their committee and the Foreign Affairs and '
            f'Intelligence committees; the chairmen first asked him for “{q("Q02")}.”</li>'
            f'<li>Anthropic’s co-founder testified to the same committee on June 25, 2025. Both men questioned him.</li>'
            f'<li>Anthropic’s lobbying reports name {num_word(n_release_named())} of the {num_word(n_release())} chip bills the chairmen urged Congress '
            f'to pass on Nov. 12, 2026.</li></ul>')
    _TEXT.append((1, 'body', re.sub(r'<[^>]+>', ' ', body)))
    page(1, '', hl, body, lead=True)


def n_release():
    return sum(b['in_nov12_release'] == 'yes' for b in BL)


def n_release_named():
    return sum(b['in_nov12_release'] == 'yes' and int(b['anthropic_reports_either']) > 0 for b in BL)


# ---------------------------------------------------------------- card 2: two-lane dot timeline
MARKS = []


def card2():
    W, LX, RX = 388, 70, 380
    d0, d1 = dt.date(2025, 1, 1), dt.date(2026, 12, 31)
    span = (d1 - d0).days

    def X(s):
        return LX + (RX - LX) * (dt.date.fromisoformat(s) - d0).days / span
    clark = next(r for r in LM if r['id'] == 'L01')['date']
    before = sum(float(g['usd']) for g in G if g['date'] < clark)
    after = PAIR - before
    rows = {'labels': 4, 'committee': 74, 'moolenaar_g': 112, 'moolenaar_a': 140, 'khanna_g': 182, 'khanna_a': 210, 'anth': 248, 'axis': 268}
    H = 286
    svg = [f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" data-figure="timeline">']
    # month grid and year ticks
    m = dt.date(2025, 1, 1)
    while m <= d1:
        x = X(m.isoformat())
        if m.month in (1, 4, 7, 10):
            svg.append(f'<line x1="{x:.1f}" y1="58" x2="{x:.1f}" y2="{rows["axis"] - 6}" stroke="#EEEBE2" stroke-width="{1.2 if m.month == 1 else 0.8}"/>')
            lab = str(m.year) if m.month == 1 else ['', 'Jan', '', '', 'Apr', '', '', 'Jul', '', '', 'Oct'][m.month]
            svg.append(f'<text x="{x:.1f}" y="{rows["axis"] + 8}" font-size="8.6" text-anchor="middle" fill="{MUT}" font-weight="{700 if m.month == 1 else 400}">{lab}</text>')
        m = dt.date(m.year + (m.month == 12), m.month % 12 + 1, 1)
    svg.append(f'<line x1="{LX}" y1="{rows["axis"] - 6}" x2="{RX}" y2="{rows["axis"] - 6}" stroke="{RULE}" stroke-width="1"/>')
    # the Clark window: shaded before the hearing (drawn first, under the marks)
    svg.append(f'<rect x="{LX}" y="58" width="{X(clark) - LX:.1f}" height="{rows["axis"] - 64}" fill="#F3F1EA"/>')
    # lane labels and lane rules
    for y, t1, t2 in [(rows['committee'], 'Their', 'committee'), (rows['moolenaar_g'] + 14, 'Moolenaar', ''), (rows['khanna_g'] + 14, 'Khanna', ''),
                      (rows['anth'], 'Anthropic', 'reports')]:
        svg.append(f'<text x="2" y="{y - (3 if t2 else -3):.1f}" font-size="9.4" font-weight="700" fill="{INK}">{t1}</text>')
        if t2:
            svg.append(f'<text x="2" y="{y + 8:.1f}" font-size="9" fill="{MUT}">{t2}</text>')
    for y in (rows['moolenaar_g'] - 18, rows['khanna_g'] - 18, rows['anth'] - 16):
        svg.append(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="#EEEBE2" stroke-width="0.8"/>')
    # gifts: one dot per gift, area by dollars; same-day gifts stacked
    rmax = 7.5
    for k in KEYS:
        gs = sorted([g for g in G if g['member_key'] == k], key=lambda g: (g['date'], g['gift_id']))
        seen = {}
        for g in gs:
            v = float(g['usd'])
            r = max(1.6, rmax * math.sqrt(v / 7000))
            n = seen.get(g['date'], 0)
            seen[g['date']] = n + 1
            y = rows[f'{k}_g'] + (-1) ** n * math.ceil(n / 2) * 9.5
            extra = f'data-gift="{g["gift_id"]}" data-usd="{v:.2f}" data-date="{g["date"]}"'
            svg.append(shape('gift', X(g['date']), y, r, ACC, CARD, False, extra))
            MARKS.append({'kind': 'gift', 'lane': k, 'date': g['date'], 'usd': f'{v:.2f}', 'ref': g['gift_id']})
        svg.append(f'<text x="2" y="{rows[f"{k}_g"] + 28:.1f}" font-size="9.2" font-weight="700" fill="{ACCD}">{usd(TOT[k])}</text>')
    # member actions: bills (tri_up), statements/letters/events (plus), posts (span)
    for b in BL:
        for k in KEYS:
            role = b[f'role_{k}']
            if role:
                d = b[f'role_date_{k}']
                svg.append(shape('tri_up', X(d), rows[f'{k}_a'], 4.2, NAVY, CARD, False, f'data-bill="{b["code"]}" data-date="{d}"'))
                MARKS.append({'kind': 'bill', 'lane': k, 'date': d, 'usd': '', 'ref': f'{b["bill"]} {role}'})
    for r in LM:
        sh = {'hearing': 'tri_down', 'ads': 'pent'}.get(r['kind'], 'plus')
        y = rows['committee'] if r['lane'] == 'committee' else rows[f'{r["lane"]}_a']
        col = INK if r['lane'] == 'committee' else (ACCD if r['kind'] == 'ads' else NAVY)
        svg.append(shape(sh, X(r['date']), y, 4.4, col, CARD, r['id'] == 'L09', f'data-landmark="{r["id"]}" data-date="{r["date"]}"'))
        MARKS.append({'kind': r['kind'], 'lane': r['lane'], 'date': r['date'], 'usd': '', 'ref': r['id']})
    for k in KEYS:
        ps = [p for p in POSTS if p['member_key'] == k and 'huang_nvidia' in p['kinds']]
        a, b = min(p['date'] for p in ps), max(p['date'] for p in ps)
        xa, xb = X(a), X(b)
        y = rows[f'{k}_a'] + 12
        svg.append(f'<g data-posts="{k}" data-from="{a}" data-to="{b}"><rect x="{xa - 1:.1f}" y="{y - 2.2:.1f}" width="{xb - xa + 2:.1f}" height="4.4" rx="2.2" fill="{NAVY}" fill-opacity="0.35"/>'
                   f'<line x1="{xa - 1:.1f}" y1="{y - 3.6:.1f}" x2="{xa - 1:.1f}" y2="{y + 3.6:.1f}" stroke="{NAVY}" stroke-width="1.3"/>'
                   f'<line x1="{xb + 1:.1f}" y1="{y - 3.6:.1f}" x2="{xb + 1:.1f}" y2="{y + 3.6:.1f}" stroke="{NAVY}" stroke-width="1.3"/></g>')
        MARKS.append({'kind': 'posts', 'lane': k, 'date': f'{a}..{b}', 'usd': '', 'ref': f'{len(ps)} posts naming Huang or Nvidia'})
    # Anthropic's lobbying reports naming the pair's bills (doc), by posting date; same-day reports side by side
    seen = {}
    for r in REP:
        n = seen.get(r['posted'], 0)
        seen[r['posted']] = n + 1
        svg.append(shape('doc', X(r['posted']) + (n - 0.5 * (sum(1 for x in REP if x['posted'] == r['posted']) - 1)) * 6.4, rows['anth'], 3.4, ACCD, CARD, False,
                         f'data-report="{r["uuid"]}" data-date="{r["posted"]}"'))
        MARKS.append({'kind': 'report', 'lane': 'anthropic', 'date': r['posted'], 'usd': '', 'ref': r['uuid']})
    xc = X(clark)
    # labels (four at most), each with a dashed guide
    labs = [('L01', 'June 25, 2025: Anthropic’s co-founder testifies', 0), ('MATCH', 'Khanna cosponsors the MATCH Act', 1),
            ('L09', 'Huang’s interview, Dec. 1', 2)]
    match_d = next(b for b in BL if b['code'] == 'hr8170')['role_date_khanna']
    for lid, text, row in labs:
        d = match_d if lid == 'MATCH' else next(r for r in LM if r['id'] == lid)['date']
        x = X(d)
        ty = rows['labels'] + 12 * row + 4
        anchor = 'start' if x < 200 else 'end'
        tx = x + (3 if anchor == 'start' else -3)
        svg.append(f'<text x="{tx:.1f}" y="{ty}" font-size="9.2" font-weight="600" fill="{INK}" text-anchor="{anchor}">{esc(text)}</text>')
        svg.append(f'<line x1="{x:.1f}" y1="{ty + 3}" x2="{x:.1f}" y2="{rows["anth"] + 8}" stroke="{MUT2}" stroke-width="0.8" stroke-dasharray="2 2"/>')
    svg.append(f'<text x="{(LX + xc) / 2:.1f}" y="{rows["committee"] + 22}" font-size="8.6" fill="{MUT}" text-anchor="middle">before: {usd(before)}</text>')
    svg.append('</svg>')
    lg = ''.join(f'<span>{icon(sh, col, CARD, hol)} {esc(t)}</span>' for sh, col, hol, t in [
        ('gift', ACC, False, 'A gift, area by dollars'), ('tri_up', NAVY, False, 'He sponsors or cosponsors a bill'),
        ('plus', NAVY, False, 'Letter, statement or event'), ('span', NAVY, False, 'His posts naming Huang or Nvidia'),
        ('tri_down', INK, False, 'Hearing'), ('tri_down', INK, True, 'Dec. 1 interview (to come)'),
        ('pent', ACCD, False, 'Ad by Public First Action naming him'),
        ('doc', ACCD, False, 'Anthropic lobbying report naming one of their bills')])
    # dated list (the figure's text version)
    items = []
    for r in LM:
        if r['id'] in ('L01', 'L04', 'L06', 'L09', 'L10'):
            sh = {'hearing': 'tri_down', 'ads': 'pent'}.get(r['kind'], 'plus')
            col = INK if r['lane'] == 'committee' else (ACCD if r['kind'] == 'ads' else NAVY)
            items.append((r['date'], dlong(r['date']), sh, col, r['id'] == 'L09', r['list_text']))
    for k in KEYS:
        gs = [g for g in G if g['member_key'] == k]
        # bursts: gifts within 7 days of the previous one form one line
        gs.sort(key=lambda g: g['date'])
        bursts, cur = [], []
        for g in gs:
            if cur and (dt.date.fromisoformat(g['date']) - dt.date.fromisoformat(cur[-1]['date'])).days > 7:
                bursts.append(cur); cur = []
            cur.append(g)
        bursts.append(cur)
        for bu in bursts:
            s = sum(float(g['usd']) for g in bu)
            if s >= 10000:
                a, b = bu[0]['date'], bu[-1]['date']
                when = dlong(a) if a == b else (f'{dshort(a)}–{dt.date.fromisoformat(b).day}, {b[:4]}' if a[:7] == b[:7] else f'{dshort(a)}–{dlong(b)}')
                items.append((a, when, 'gift', ACC, False, f'{SUR[k]}: {usd(s)} in {len(bu)} gifts from Anthropic employees'))
    mb = next(b for b in BL if b['code'] == 'hr8170')
    items.append((mb['role_date_khanna'], dlong(mb['role_date_khanna']), 'tri_up', NAVY, False, f'Khanna cosponsors the MATCH Act ({mb["bill"]}), named in {mb["anthropic_reports_either"]} Anthropic lobbying reports'))
    items.sort(key=lambda t: t[0])
    dl = ''.join(f'<div class="dl"><span class="dd">{esc(w)}</span>{icon(sh, col, CARD, hol)}<span>{esc(t)}</span></div>'
                 for d, w, sh, col, hol, t in items)
    hl = STORY['2']['headline']
    body = (f'<div class="box chart"><div class="sec in">Gifts, actions and reports, Jan. 2025 to Dec. 2026</div>{"".join(svg)}'
            f'<div class="lgd">{lg}</div></div>'
            f'<div class="box"><div class="sec">The dates</div>{dl}'
            f'<div class="note">Listed: $10,000 or more in gifts within a week, and the main dates; all are drawn above. Shaded: before June 25, 2025.</div></div>')
    _TEXT.append((2, 'body', re.sub(r'<[^>]+>', ' ', re.sub(r'<svg.*?</svg>', ' ', body, flags=re.S))))
    _TEXT.append((2, 'figure', ' | '.join(re.findall(r'<text[^>]*>([^<]*)</text>', ''.join(svg)))))
    page(2, 'On one time axis', hl, body)


# ---------------------------------------------------------------- cards 3 and 4: the bills
def bill_block(b):
    roles = []
    for k in KEYS:
        if b[f'role_{k}']:
            roles.append(f'<b>{SUR[k]}</b>: {b[f"role_{k}"]}, {dlong(b[f"role_date_{k}"])}')
    a_c, a_e = int(b['anthropic_reports_companion_only']), int(b['anthropic_reports_either'])
    cnt = ''
    if a_e:
        cnt = (f'Anthropic: {b["anthropic_in_house_own"]} in-house, {b["anthropic_outside_own"]} by firms it hired, filed {dlong(b["anthropic_first_posted"])}'
               + (f' to {dlong(b["anthropic_last_posted"])}' if b['anthropic_last_posted'] != b['anthropic_first_posted'] else '')
               + (f'; {a_c} more name only its Senate twin, {b["companion"]}' if a_c else ''))
    fa, fn = int(b['anthropic_family_extra']), int(b['nvidia_family_extra'])
    if fa or fn:
        cnt += (f'. Not in the columns: {fa} more Anthropic reports and {fn} more Nvidia reports name the act without a bill number '
                '(as Senate amendment 3505, or by name)')
    tag = '<span class="tag">Named Nov. 12</span>' if b['in_nov12_release'] == 'yes' else ''
    return (f'<div class="bk"><div class="h"><span><span class="bn">{b["bill"]}</span> <span class="bt">{esc(b["short_title"])}</span>{tag}'
            f'<span class="of">{esc(b["official_title"])}</span></span>'
            f'<span class="na{" z" if not a_e else ""}">{a_e}</span><span class="nn{" z" if not int(b["nvidia_reports_own"]) else ""}">{b["nvidia_reports_own"]}</span></div>'
            f'<div class="roles">{" · ".join(roles)}</div>' + (f'<div class="cnt">{esc(cnt)}</div>' if cnt else '') + '</div>')


def bills_note():
    last_q = max(f'{r["year"]} {r["quarter"]}' for r in REP)
    last_posted = max(r['posted'] for r in REP)
    return (f'<div class="note">Anthropic’s column counts its lobbying reports naming the bill or its Senate twin, each report once '
            f'(reports filed through {dlong(last_posted)}, for quarters through {last_q}). Nvidia’s counts its reports naming the House bill. '
            f'A lobbying report names a bill, not a position or the office contacted.</div>')


COLH = '<div class="colh"><span>Bill · who backs it</span><span>Anthropic reports</span><span>Nvidia reports</span></div>'


def card3():
    blocks = ''.join(bill_block(b) for b in BL if b['in_nov12_release'] == 'yes')
    hl = STORY['3']['headline']
    body = (f'<div class="q a">“{q("Q03")}.”<span class="w">Moolenaar, Mast and Crawford, Select Committee on China release of Nov. 12, 2026, '
            f'as they asked Huang a second time to appear</span></div>'
            f'<div class="box">{COLH}{blocks}{bills_note()}</div>')
    _TEXT.append((3, 'body', re.sub(r'<[^>]+>', ' ', body)))
    page(3, 'The business before them', hl, body)


def card4():
    blocks = ''.join(bill_block(b) for b in BL if b['in_nov12_release'] != 'yes')
    oth = ''
    for k in KEYS:
        os_ = [o for o in OTH if o['member_key'] == k]
        sp = [o for o in os_ if o['role'] == 'sponsor']
        co = [o for o in os_ if o['role'] != 'sponsor']
        oth += (f'<div class="src"><b>{SUR[k]}</b>: {len(os_)} more. Sponsor: '
                + '; '.join((f'{o["bill"]} {esc(o["title"])}' if len(o['title']) < 60 else o['bill']) for o in sp)
                + '. Cosponsor: ' + ', '.join(o['bill'] for o in co) + '.</div>')
    named_k = [b for b in BL if b['role_khanna'] and int(b['anthropic_reports_either']) > 0]
    hl = STORY['4']['headline']
    body = (f'<div class="box">{COLH}{blocks}{bills_note()}</div>'
            f'<div class="box"><div class="sec">Their other bills on AI or chips: no Anthropic report on file names them</div>'
            f'<div class="note" style="margin-top:0">Khanna: Anthropic’s reports name {num_word(len(named_k))} bill he backs, the MATCH Act (card 3).</div>{oth}</div>')
    _TEXT.append((4, 'body', re.sub(r'<[^>]+>', ' ', body)))
    page(4, 'His own bill', hl, body)


# ---------------------------------------------------------------- card 5: Clark hearing
def card5():
    hl = STORY['5']['headline']
    body = ('<div class="box"><div class="sec">Algorithms and Authoritarians: Why U.S. AI Must Lead · June 25, 2025</div>'
            '<div class="note" style="margin-top:0">Jack Clark, Anthropic’s co-founder and head of policy, testified with two other witnesses. '
            'Moolenaar chaired; Khanna sat as a member (he became ranking member on Jan. 7, 2026).</div>'
            f'<div class="q"><span class="sp">Moolenaar asks</span>“{q("Q04")}”</div>'
            f'<div class="q a"><span class="sp">Clark answers</span>“{q("Q05")}”</div>'
            f'<div class="q"><span class="sp">Khanna asks</span>“{q("Q06")}” He then asked whether, “{q("Q07")}”.</div>'
            f'<div class="q a"><span class="sp">Clark answers</span>“…{q("Q08")}”</div>'
            '<div class="note">Quoted from the committee’s transcript (Alderson Court Reporting, HZS176000). Each exchange is a short excerpt of longer questioning.</div></div>')
    _TEXT.append((5, 'body', re.sub(r'<[^>]+>', ' ', body)))
    page(5, 'Before Huang', hl, body)


# ---------------------------------------------------------------- card 6: what they said about Huang / Nvidia
def card6():
    s_m, s_k = SUM['moolenaar'], SUM['khanna']
    hl = STORY['6']['headline']
    win = f'{dlong(min(s_m["posts_window_first"], s_k["posts_window_first"]))} to {dlong(max(s_m["posts_window_last"], s_k["posts_window_last"]))}'
    body = (f'<div class="box"><div class="sec">Khanna · {s_k["posts_huang_nvidia_own"]} posts of his own naming Huang or Nvidia</div>'
            f'<div class="q"><span class="sp">{dlong(Q["Q09"]["date"])}</span>“{q("Q09")}”</div>'
            f'<div class="q"><span class="sp">{dlong(Q["Q10"]["date"])}</span>“{q("Q10")}”</div>'
            f'<div class="q"><span class="sp">{dlong(Q["Q11"]["date"])}</span>“{q("Q11")}”</div>'
            f'<div class="q a"><span class="sp">Also on the record · {dlong(Q["Q15"]["date"])}</span>He shared a Stanford stage with Huang: “{q("Q15")}.”</div></div>'
            f'<div class="box"><div class="sec">Moolenaar · {s_m["posts_huang_nvidia_reposts"]} reposts of the committee naming Huang or Nvidia, {s_m["posts_huang_nvidia_own"]} posts of his own</div>'
            f'<div class="q"><span class="sp">{dlong(Q["Q12"]["date"])} · @ChinaSelect, reposted</span>“{q("Q12")}”</div>'
            f'<div class="q"><span class="sp">{dlong(Q["Q13"]["date"])} · his words, quoted by @ChinaSelect</span>“{q("Q13")}”</div>'
            f'<div class="q a"><span class="sp">{dlong(Q["Q14"]["date"])} · his statement</span>“{q("Q14")}”</div></div>'
            f'<div class="note">Posts on X collected for {win}: {s_k["posts_all"]} on Khanna’s two accounts, {s_m["posts_all"]} on Moolenaar’s. '
            'A post is counted when its text names Huang, Jensen or Nvidia.</div>')
    _TEXT.append((6, 'body', re.sub(r'<[^>]+>', ' ', body)))
    page(6, 'In their words', hl, body)


# ---------------------------------------------------------------- card 7: Khanna pressed Anthropic
def card7():
    letter = next(r for r in LM if r['id'] == 'L04')['date']
    gk = [g for g in G if g['member_key'] == 'khanna']
    after = [g for g in gk if g['date'] > letter]
    s_after = sum(float(g['usd']) for g in after)
    signers = (HERE / 'pages/khanna-letter-amodei-20260810.txt').read_text().count('Member of Congress')
    sept = next(r for r in LM if r['id'] == 'L05')['date']
    hl = STORY['7']['headline']
    body = ('<div class="box">'
            f'<div class="q"><span class="sp">{dlong(letter)} · letter to Dario Amodei, signed by Khanna and {signers - 1} other members</span>'
            f'On three incidents in which, the letter says, “{q("Q19")}”: “{q("Q16")}.” And: “{q("Q17")}.”</div>'
            f'<div class="q"><span class="sp">{dlong(sept)} · Khanna, announcing a minority hearing on a U.S.–China AI agreement</span>“{q("Q18")}.”</div></div>'
            f'<div class="box"><div class="sec">The record also shows</div>'
            f'<div class="note" style="margin-top:0">{usd(s_after)} of his {usd(TOT["khanna"])} from Anthropic employees is dated after the Aug. 10 letter: '
            f'{len(after)} gifts, {dlong(min(g["date"] for g in after))} to {dlong(max(g["date"] for g in after))}. '
            'Anthropic’s reply, if any, is not in the record held here.</div></div>')
    _TEXT.append((7, 'body', re.sub(r'<[^>]+>', ' ', body)))
    page(7, 'The other direction', hl, body)


# ---------------------------------------------------------------- card 8: givers
def card8():
    rows = ''
    top = sorted(GV, key=lambda r: int(r['donor_rank_members_only']))[:3]
    topk = {r['person_key'] for r in top}
    for r in GV:
        nm = r['names_as_filed'].split(' | ')[0]
        last, first = [x.strip() for x in nm.split(',', 1)]
        nm = f'{first.title() if first.isupper() else first} {last.title() if last.isupper() else last}'
        occ = r['occupations_as_filed'].split(' | ')[0]
        cells = ''.join(f'<span class="r{" z" if float(r[f"usd_{k}"]) == 0 else ""}">{usd(float(r[f"usd_{k}"])) if float(r[f"usd_{k}"]) else "–"}</span>' for k in KEYS)
        rows += (f'<div class="gt{" top" if r["person_key"] in topk else ""}"><span><span class="nm">{esc(nm)}</span><span class="o">{esc(occ)}</span></span>'
                 f'{cells}<span class="r">#{r["donor_rank_members_only"]}</span></div>')
    rows += (f'<div class="gt sum"><span>{len(GV)} people</span>' + ''.join(f'<span class="r">{usd(TOT[k])}</span>' for k in KEYS) + '<span></span></div>')
    both = [r for r in GV if r['both'] == 'yes']
    s_top = sum(float(r['usd_pair']) for r in top)
    nv_m, nv_k = NV['moolenaar'], NV['khanna']
    hl = STORY['8']['headline']
    body = (f'<div class="box"><div class="gt hd"><span>Giver · occupation as filed</span><span style="text-align:right">To Moolenaar</span>'
            f'<span style="text-align:right">To Khanna</span><span style="text-align:right">Rank</span></div>{rows}'
            f'<div class="note">Rank: among everyone who filed Anthropic as employer, by dollars to all serving members of Congress (ties share a rank). '
            f'▲ The top three; they gave these two {usd(s_top)}. {num_word(len(both)).capitalize()} people gave to both: '
            + ', '.join(r['names_as_filed'].split(', ')[1] + ' ' + r['names_as_filed'].split(', ')[0] for r in both) + '.</div></div>'
            f'<div class="box"><div class="sec">Nvidia’s side, counted the same way</div>'
            f'<div class="note" style="margin-top:0">Nvidia’s employees: Moolenaar {usd(float(nv_m["nv_emp_usd"]))}; Khanna {usd(float(nv_k["nv_emp_usd"]))} '
            f'in itemised gifts from {nv_k["nv_emp_people"]} people. Nvidia’s registered lobbyists, while registered for Nvidia: '
            f'Moolenaar {usd(float(nv_m["nv_lob_usd"]))}; Khanna {usd(float(nv_k["nv_lob_usd"]))}.</div></div>')
    _TEXT.append((8, 'body', re.sub(r'<[^>]+>', ' ', body)))
    page(8, 'Who gave', hl, body)


# ---------------------------------------------------------------- card 9: sources and method
def card9():
    hl = STORY['9']['headline']
    s_m, s_k = SUM['moolenaar'], SUM['khanna']
    rec = rd('repo_reconcile.tsv')[0]
    lake = {r[0]: r[1] for r in csv.reader(open(T / 'lake_meeting_check.tsv'), delimiter='\t')}
    win = f'{dlong(min(s_m["posts_window_first"], s_k["posts_window_first"]))} to {dlong(max(s_m["posts_window_last"], s_k["posts_window_last"]))}'
    src = [
        ('The money', f'Gifts filed with Anthropic as the employer, from the committees’ own FEC reports on file {dlong(FILED)} (and one $50 gift '
                      'ActBlue reports passing on to Khanna’s committee), each gift counted once. Rank: among all 433 House members, on the same basis. '
                      'All of it went to their campaign committees; neither has a joint fundraising committee in the record, so no range applies. '
                      'Anthropic’s PAC and its registered lobbyists: nothing found for either.'),
        ('An earlier count', f'The published three-chairmen study gives Moolenaar {usd(float(rec["repo_figure_usd"]))} from {rec["repo_people"]} people; '
                             f'the {usd(float(rec["difference_usd"]))} difference is two gifts dated in October 2026, after the Sept. 30, 2026 cutoff of the pack table that figure uses.'),
        ('Dec. 1', 'The Intelligence Committee’s release of Nov. 17, 2026 and the chairmen’s letters of Nov. 4 and Nov. 12. The interview is closed-door; '
                   f'the congressional meetings table held here runs to {dlong(lake["max_date"][:10])} and lists no meeting for it.'),
        ('The bills', 'Congress.gov status files for each bill (sponsor, cosponsors and dates). Lobbying reports: the Senate’s LD-2 filings by '
                      'Anthropic and the firms it hired, and by Nvidia. Bills on AI or chips: the project’s subject rule over each member’s bills.'),
        ('The hearing and the posts', f'Transcript of the June 25, 2025 hearing, as published by the House. Posts on X for {win}, read in full; '
                                      'reposts are marked as such.'),
        ('Not shown', 'A gift from an employee is that person’s own money, not the company’s. A lobbying report names a bill, not a position. '
                      'A contribution is not a vote. Nothing here shows why anyone gave, wrote or acted. Committees report on different schedules, '
                      'so the latest weeks are incomplete.'),
    ]
    rows = ''.join(f'<div class="src"><b>{esc(a)}.</b> {esc(b)}</div>' for a, b in src)
    body = f'<div class="box">{rows}</div>'
    _TEXT.append((9, 'body', re.sub(r'<[^>]+>', ' ', body)))
    page(9, 'How this was made', hl, body)


def main():
    card1(); card2(); card3(); card4(); card5(); card6(); card7(); card8(); card9()
    with open(OUT / 'cards_text.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t')
        w.writerow(['card', 'kind', 'text'])
        for c, kd, t in _TEXT:
            w.writerow([c, kd, html.unescape(re.sub(r'\s+', ' ', t)).strip()])
    with open(OUT / 'timeline_marks.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, ['kind', 'lane', 'date', 'usd', 'ref'], delimiter='\t'); w.writeheader(); w.writerows(MARKS)
    jobs = [{'html': str(OUT / f'china-{i}.html'), 'png': str(OUT / f'china-{i}.png'), 'width': 430, 'height': None, 'scale': 3} for i in range(1, N + 1)]
    (OUT / 'jobs.json').write_text(json.dumps(jobs, indent=1))
    print('built', N, 'cards to', OUT, 'built', BUILT, 'filed', FILED)


if __name__ == '__main__':
    main()
