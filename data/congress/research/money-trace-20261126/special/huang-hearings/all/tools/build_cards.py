"""Build the combined hearing set (all eight leaders; Huang before three House committees Dec. 1, Senate Banking Dec. 3) from tables/.
Run: python3 -I tools/build_tables.py && python3 -I tools/build_cards.py
     then <owner's machine>/python /mnt/data/projects/anthropic/congress/scripts/alt_member_dossier_x_capture.py build/jobs.json
Writes build/all-<n>.html, build/cards_text.tsv, build/card_numbers.tsv, build/dots.tsv, build/bars.tsv, build/jobs.json.
Every number printed goes through fv() (facts.tsv), cell() (one table cell) or lit() (a literal with its reason) and is registered in card_numbers.tsv.
Style: the project's card style (card_style.css copied from the hfac pair set); identity never by colour alone (shape, pattern and label)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, html, json, math, re, sys
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from numfmt import FMT, MON
HERE = Path(__file__).resolve().parents[1]; T = HERE / 'tables'; OUT = HERE / 'build'; OUT.mkdir(exist_ok=True)
CSS = (HERE / 'tools' / 'card_style.css').read_text()
ACC, ACCD, INK, MUT, MUT2, RULE, NAVY = '#C96442', '#9A3E20', '#141413', '#4A4843', '#77736A', '#E1DCD0', '#3D4F6B'
BUILT = 'Nov. 30, 2026'
def rd(n): return list(csv.DictReader(open(T / n, newline='', encoding='utf-8'), delimiter='\t'))
F = {}
for r in rd('facts.tsv'):
    v = r['value']
    try: F[r['key']] = int(v) if re.fullmatch(r'-?\d+', v) else float(v)
    except ValueError: F[r['key']] = v
MEM = {r['key']: r for r in rd('members.tsv')}
KEYS = list(MEM)
EXTRA = """
h1.hd{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:21px;line-height:1.18;letter-spacing:-0.3px;margin-top:6px}
.kk{font-size:9.2px;letter-spacing:1.2px;text-transform:uppercase;font-weight:700;color:#9A3E20;margin-top:13px}
.grp{font-size:8.6px;letter-spacing:1.1px;text-transform:uppercase;font-weight:700;color:#77736A;margin:12px 0 4px;padding-bottom:3px;border-bottom:1px solid #E1DCD0}
.cm{display:grid;grid-template-columns:62px 1fr 1fr;gap:0 8px;padding:6px 0;border-bottom:1px solid #EEEBE2;align-items:start}
.cm .c{font-size:9.6px;font-weight:700;color:#4A4843;line-height:1.25;padding-top:2px}
.cm .p .nm{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:13px;line-height:1.15}
.cm .p .po{font-size:8.8px;color:#77736A;margin-top:1px}
.cm .p .v{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:20px;letter-spacing:-0.5px;margin-top:3px;line-height:1}
.cm .p .r{font-size:9px;color:#4A4843;margin-top:2px;line-height:1.3}
.cm .p.z .v{color:#77736A}
.callout{margin-top:12px;border:1px solid #141413;border-radius:8px;padding:9px 11px;background:#FFFFFF}
.callout .t{font-size:8.6px;letter-spacing:1.1px;text-transform:uppercase;font-weight:700;color:#141413}
.callout .x{font-size:11px;line-height:1.42;margin-top:3px}
.key{list-style:none;margin:4px 13px 2px;padding:0}
.key li{display:grid;grid-template-columns:0 74px 1fr;gap:0 6px;align-items:baseline;font-size:9.6px;line-height:1.2;padding:1px 0;border-top:1px solid #EEEBE2}
.key .no{font-weight:700;font-size:9px}
.key .dt{font-weight:700;color:#4A4843;font-size:9.2px}
.q{font-size:11.4px;line-height:1.42;padding:6px 0 6px 11px;border-left:3px solid #141413;margin-top:6px}
.q.d{border-left-style:double;border-left-width:4px}
.q .w{display:block;font-size:9.2px;color:#77736A;margin-top:3px;line-height:1.3}
.qh{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:14.5px;margin-top:11px;display:flex;justify-content:space-between;align-items:baseline}
.qh span{font-family:'Inter',sans-serif;font-size:9.2px;font-weight:600;color:#77736A}
table.t{width:100%;border-collapse:collapse}
table.t.fx{table-layout:fixed}
table.t.fx th.mk{width:23px;font-size:6.6px;letter-spacing:0;text-transform:none;font-weight:700;color:#4A4843}
table.t th{font-size:7.8px;letter-spacing:0.6px;text-transform:uppercase;color:#77736A;font-weight:700;text-align:left;padding:0 2px 4px;border-bottom:1px solid #E1DCD0;vertical-align:bottom}
table.t td{font-size:10px;padding:5px 2px;border-bottom:1px solid #EEEBE2;vertical-align:top;line-height:1.3}
table.t td.n{text-align:right;font-weight:700;white-space:nowrap}
table.t td.mk{text-align:center;padding:5px 0}
table.t th.mk{text-align:center;padding:0 0 4px;font-size:7.2px;letter-spacing:0.2px}
table.t tr.tot td{font-weight:700;border-top:1.5px solid #E1DCD0}
table.t .bn{font-weight:700}
table.t .sub{display:block;white-space:normal;font-size:8.8px;color:#77736A;margin-top:1px}
.feed{list-style:none;margin:0;padding:0}
.feed:before,.feed:after,.feed li:before,.feed li:after{display:none!important;content:none!important}
.feed li{display:grid;grid-template-columns:74px 1fr;gap:0 8px;padding:6px 0;border-bottom:1px solid #EEEBE2;font-size:10.6px;line-height:1.38}
.feed .d{font-weight:700;color:#4A4843;font-size:9.6px}
.feed .tg{display:inline-block;font-size:7.6px;letter-spacing:0.8px;font-weight:700;color:#77736A;text-transform:uppercase;margin-right:5px}
.src{font-size:9.8px;line-height:1.42;color:#4A4843;padding:5px 0;border-top:1px solid #EEEBE2}
.src b{color:#141413}
.rgk{display:flex;flex-wrap:wrap;gap:2px 10px;margin:4px 13px 0;font-size:9.2px;color:#4A4843}
.note{font-size:9.8px;line-height:1.42;color:#4A4843;margin-top:8px}
.note.in{margin:6px 13px 0}
"""
# ---------------------------------------------------------------- number registry
NUMS = []; CUR = {'card': 0, 'part': 'body'}
def _reg(printed, kind, ref, fmt): NUMS.append((CUR['card'], CUR['part'], printed, kind, ref, fmt)); return printed
FMT2 = dict(FMT)
def dlong(s): d = date.fromisoformat(str(s)); return f'{MON[d.month - 1]} {d.day}, {d.year}'
def dshort(s): d = date.fromisoformat(str(s)); return f'{MON[d.month - 1]} {d.day}'
FMT2['dlong'] = dlong; FMT2['dshort'] = dshort
FMT2['word'] = lambda v: ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen', 'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen', 'twenty'][int(v)]
FMT2['Word'] = lambda v: FMT2['word'](v).capitalize()
FMT2['pct0'] = lambda v: f'{100 * float(v):.0f}%'
def fv(key, fmt): return _reg(FMT2[fmt](F[key]), 'fact', key, fmt)
def cell(table, where, col, fmt):
    rows = [r for r in rd(table) if all(r[k] == v for k, v in where.items())]
    assert len(rows) == 1, (table, where, len(rows))
    ref = f'{table} :: ' + ' && '.join(f'{k}={v}' for k, v in where.items()) + f' :: {col}'
    return _reg(FMT2[fmt](rows[0][col]), 'cell', ref, fmt)
def lit(printed, why): return _reg(printed, 'literal', why, '')
def start(c): CUR['card'] = CUR['idx']; CUR['part'] = 'head'
def part(p): CUR['part'] = p
def esc(s): return html.escape(s, quote=False)
DOTS = []; BARS = []
def audit_v4_complete():
    """True only when every non-confirmed finding of both independent reads of v4 (audit-v4/read_s, keyed F01..; audit-v4/read_n, by its row number
    in findings.tsv) has exactly one disposition row in audit-v4/dispositions.tsv."""
    try:
        s_ = [r['key'] for r in csv.DictReader(open(HERE / 'audit-v4' / 'read_s' / 'findings.tsv', newline=''), delimiter='\t') if r['verdict'] != 'confirmed']
        n_ = [i + 2 for i, r in enumerate(csv.DictReader(open(HERE / 'audit-v4' / 'read_n' / 'findings.tsv', newline=''), delimiter='\t')) if r['verdict'] != 'confirmed' and r['key'] != 'key']
        d = list(csv.DictReader(open(HERE / 'audit-v4' / 'dispositions.tsv', newline=''), delimiter='\t'))
    except FileNotFoundError: return False
    ds = [x['finding'] for x in d if x['reader'] == 's']; dn = [int(x['reader_row']) for x in d if x['reader'] == 'n']
    return bool(s_) and bool(n_) and sorted(ds) == sorted(s_) and sorted(dn) == sorted(n_)
def r200_complete():
    """v6: the R200 rule change applied by script, every changed element dispositioned (audit-r200/dispositions.tsv, each row done with a check)."""
    try: d = list(csv.DictReader(open(HERE / 'audit-r200' / 'dispositions.tsv', newline=''), delimiter='\t'))
    except FileNotFoundError: return False
    return bool(d) and all(x['done'] == 'yes' and x['check'] for x in d)
def _audit_line(): return 'Independently audited; v6.' if audit_v4_complete() and r200_complete() else 'Draft, not independently audited.'
AUDIT_LINE = _audit_line()
N = 16
def qtext(qid):
    """A quotation as printed: its words, closed with an ellipsis where the source sentence goes on (quotes.tsv cut = yes)."""
    q = {r['qid']: r for r in rd('quotes.tsv')}[qid]; t = q['text'].rstrip(',')
    t = t.rstrip('.') + ' …' if q['cut'] == 'yes' else t
    return esc(('… ' + t) if q.get('cut_before') == 'yes' else t)
def foot():
    return ('<b>A person’s gift is that person’s own money; employer as filed. A record shows dates, not a motive. A gift is not a vote. '
            'A lobbying report names a bill, not a position.</b><br>'
            'Sources: FEC filings on file Nov. 26, 2026 (the project’s checked record); Senate lobbying filings; bill records; the committees’ letters, '
            f'releases and notices; members’ posts on X. Built {BUILT}. {AUDIT_LINE}')
def pagehtml(i, kicker, head, body):
    part('body'); i = CUR['idx']; pg = f'{lit(str(i), "page number")} / {lit(str(N), "page count")}'
    h = f'<div class="kk">{esc(kicker)}</div><h1 class="hd">{head}</h1>'
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{EXTRA}</style></head><body class="card">'
            f'<div class="mast"><span>Anthropic &amp; Congress · Huang before Congress</span><span class="pg">{pg}</span></div>'
            f'{h}{body}<div class="sp"></div><div class="foot">{foot()}</div></body></html>')
def mark(kind, x, y, r, col, hollow=False):
    fill = '#FFFFFF' if hollow else col
    if kind == 'circle': return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{col}" stroke-width="1"/>'
    if kind == 'ring': return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#FFFFFF" stroke="{col}" stroke-width="1.5"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{max(r - 2.6, 0.9):.1f}" fill="{col}"/>'
    if kind == 'tri': return f'<path d="M{x:.1f},{y - r:.1f} L{x + r:.1f},{y + r * 0.8:.1f} L{x - r:.1f},{y + r * 0.8:.1f} Z" fill="{fill}" stroke="{col}" stroke-width="1.1"/>'
    if kind == 'down': return f'<path d="M{x:.1f},{y + r:.1f} L{x + r:.1f},{y - r * 0.8:.1f} L{x - r:.1f},{y - r * 0.8:.1f} Z" fill="{fill}" stroke="{col}" stroke-width="1"/>'
    if kind == 'plus': return f'<path d="M{x - r:.1f},{y:.1f} H{x + r:.1f} M{x:.1f},{y - r:.1f} V{y + r:.1f}" stroke="{col}" stroke-width="2"/>'
    if kind == 'doc': return f'<rect x="{x - r * 0.75:.1f}" y="{y - r:.1f}" width="{1.5 * r:.1f}" height="{2 * r:.1f}" fill="#FFFFFF" stroke="{col}" stroke-width="1.2"/><path d="M{x - r * 0.4:.1f},{y - r * 0.3:.1f} H{x + r * 0.4:.1f} M{x - r * 0.4:.1f},{y + r * 0.3:.1f} H{x + r * 0.4:.1f}" stroke="{col}" stroke-width="0.8"/>'
    if kind == 'star':
        pts = ' '.join(f'{x + (r if k % 2 == 0 else r * 0.45) * math.cos(-math.pi / 2 + k * math.pi / 5):.1f},{y + (r if k % 2 == 0 else r * 0.45) * math.sin(-math.pi / 2 + k * math.pi / 5):.1f}' for k in range(10))
        return f'<polygon points="{pts}" fill="{fill}" stroke="{col}" stroke-width="0.6"/>'
    if kind == 'flag': return f'<path d="M{x:.1f},{y + r:.1f} L{x:.1f},{y - r:.1f} L{x - r * 1.3:.1f},{y - r * 0.5:.1f} L{x:.1f},{y:.1f}" fill="{col}" stroke="{col}" stroke-width="1"/>'
    if kind == 'diamond': return f'<path d="M{x:.1f},{y - r:.1f} L{x + r:.1f},{y:.1f} L{x:.1f},{y + r:.1f} L{x - r:.1f},{y:.1f} Z" fill="#FFFFFF" stroke="{col}" stroke-width="1.4"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{max(r * 0.35, 0.8):.1f}" fill="{col}"/>'
    if kind == 'tick': return f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{y - r:.1f}" y2="{y + r:.1f}" stroke="{col}" stroke-width="1.3"/>'
    raise ValueError(kind)
def icon(kind, col, r=4.4, hollow=False): return f'<svg width="13" height="13" viewBox="0 0 13 13" style="display:inline-block;vertical-align:-2px">{mark(kind, 6.5, 6.5, r, col, hollow)}</svg>'
SOLID, HATCH, DOTF, LIGHT, OPEN = (f'background:{INK}', f'background:repeating-linear-gradient(135deg,{INK} 0 2px,#E8E4DA 2px 4px)',
                                   'background:radial-gradient(#141413 1.2px,#ECE9E1 1.4px) 0 0/4px 4px', 'background:#B9B3A6',
                                   'background:#FFFFFF;box-shadow:inset 0 0 0 1.3px #141413')
def sw(sty, w=10): return f'<span style="display:inline-block;width:{w}px;height:9px;border-radius:2px;vertical-align:-1px;{sty}"></span>'
def who(k): m = MEM[k]; return f'{m["name"]} ({lit(m["party"], "party, members.tsv")}-{m["state"]})'
def postw(k): return 'chair' if MEM[k]['post'] == 'chair' else 'ranking member'
CM = [('Foreign Affairs', 'mast', 'meeks'), ('Intelligence', 'crawford', 'himes'), ('China', 'moolenaar', 'khanna'), ('Banking', 'scott', 'warren')]
CMFULL = {'Foreign Affairs': 'House Foreign Affairs', 'Intelligence': 'House Intelligence', 'China': 'House China committee', 'Banking': 'Senate Banking'}
CMLAB = {'Foreign Affairs': 'Foreign Affairs', 'Intelligence': 'Intelligence', 'China': 'China committee', 'Banking': 'Banking'}
EMP = 'people who list Anthropic as their employer'
ORD = {6: 'sixth', 7: 'seventh', 8: 'eighth'}

# 1 ------------------------------------------------------------------ lead
def card1():
    start(1)
    head = (f'{fv("with_money_n", "Word")} of the {fv("leaders_n", "word")} leaders of the committees Huang faces on Dec. 1 and 3 have received '
            f'{fv("all_usd", "usd")} since {fv("first_year", "str")} from {EMP}; Warren none')
    part('body')
    def person(k):
        m = MEM[k]
        if float(m['counted_usd']) == 0:
            r = f'one of {fv("senate_zero", "int")} senators with none'; z = ' z'
        else:
            r = f'#{cell("members.tsv", {"key": k}, "rank", "int")}{" (tied)" if m["rank_tied"] else ""} of {cell("members.tsv", {"key": k}, "rank_of", "int")} {"House members" if m["chamber"] == "H" else "senators"} · {fv(k + "_people", "int")} people'
            z = ''
        return (f'<div class="p{z}"><div class="nm">{esc(m["name"])}</div><div class="po">{esc(postw(k).capitalize())} · {lit(m["party"], "party")}-{esc(m["state"])}</div>'
                f'<div class="v">{fv(k + "_counted_usd", "usd")}</div><div class="r">{r}</div></div>')
    rows = '<div class="grp">Dec. 1 · closed-door transcribed interview · House</div>'
    for c, a, b in CM:
        if c == 'Banking': rows += '<div class="grp">Dec. 3 · Senate Banking Committee hearing · open session</div>'
        rows += f'<div class="cm"><div class="c">{esc(CMFULL[c])}</div>{person(a)}{person(b)}</div>'
    q = {r['qid']: r for r in rd('quotes.tsv')}
    call = ('<div class="callout"><div class="t">What Huang faces</div>'
            f'<div class="x"><b>Dec. 1:</b> the chairs of the three House committees asked him on Nov. 12 to appear for “{qtext("L1")}.” On Nov. 23 they said he had confirmed. '
            f'Meeks’s office says “{qtext("L5")}.” No saved page says whether the Intelligence and China committees’ ranking members take part. '
            f'<b>Dec. 3:</b> the Senate Banking Committee’s notice says it “{qtext("L2")}”; “{qtext("L3")}”, the only witness it lists.</div></div>')
    assert F['occ_only_members'] == 'mast' and F['givers_emp_field_n'] == F['people_n']
    pts = (f'<ul class="pts" style="margin-top:8px"><li>{fv("gifts_n", "int")} gifts from {fv("people_n", "int")} people, counted as the project counts them in its ranking of every member of Congress.</li>'
           f'<li>Lobbying reports filed for Anthropic name {fv("bills_n", "word")} bills that {fv("bills_members_n", "word")} of the eight sponsor or cosponsor, Warren among them (cards 3 and 4).</li></ul>'
           f'<p class="note">As filed: on {fv("occ_only_lines", "word")} lines, all to Mast, his committee filed Anthropic in the occupation field. Chair: the committee’s leader, from the majority party. '
           f'Ranking member: the senior member of the minority party. The China committee is the House Select Committee on the CCP.</p>')
    return pagehtml(1, 'Huang before Congress, Dec. 1 and 3 · four committees', head, rows + call + pts), head

# 2 ------------------------------------------------------------------ dot timeline, eight lanes
def card2():
    start(2)
    head = (f'{fv("gifts_n", "int")} gifts in {fv("months_span", "int")} months, with the bills of theirs that Anthropic’s lobbying reports name, those reports and the letters to Huang')
    part('body')
    g = rd('gifts.tsv'); lm = rd('landmarks.tsv'); reps = rd('reports.tsv'); roles = rd('bill_roles.tsv'); posts = rd('posts_huang.tsv'); bills = rd('bills.tsv')
    named = {b['family'] for b in bills if int(b['anthropic_reports']) > 0}
    d0, d1 = date(2025, 2, 15), date(2026, 12, 20)
    W, Lm, R = 404, 60, 8; pw = W - Lm - R
    def X(ds): d = date.fromisoformat(ds) if isinstance(ds, str) else ds; return Lm + pw * (d - d0).days / (d1 - d0).days
    svg = []; y0 = 22
    order = ['mast', 'meeks', 'crawford', 'himes', 'moolenaar', 'khanna', 'scott', 'warren']
    mxs = 6.9 * pw / (d1 - d0).days         # under 7 days sideways (audit ALL2-28); crowded days stack up and down instead
    def plan(k, LH):
        placed, out = [], []
        for r in sorted([r for r in g if r['member'] == k], key=lambda r: -float(r['usd'])):
            rad = (1.0 + 2.7 * math.sqrt(float(r['usd']) / 20000)) * (1.2533 if r['reattributed'] == 'yes' else 1); x0 = X(r['date']); up, down = LH / 2 - 1.5 - rad, LH / 2 - 8 - rad   # a diamond of half-diagonal 1.2533 r has the area of a dot of radius r (2 x 1.2533^2 = pi)
            cands = sorted(((dx * mxs / 6, dy * 0.9) for dx in range(-6, 7) for dy in range(-20, 21) if -up <= dy * 0.9 - 2 and dy * 0.9 - 2 <= down),
                           key=lambda c: (abs(c[0]) * 3 + abs(c[1]), c))
            for dx, dy in cands:
                x, yy = x0 + dx, dy - 2
                if not any((x - px) ** 2 + (yy - py) ** 2 < (rad + pr + 0.2) ** 2 for px, py, pr in placed): break
            else:
                return None
            placed.append((x, yy, rad)); out.append((r, x, yy, rad))
        return out
    LHS, PLAN = {}, {}  # each lane as tall as its dots need, from 25 px
    for k in order:
        LH = 25
        while (pl := plan(k, LH)) is None: LH += 1
        LHS[k], PLAN[k] = LH, pl
    lane_y = {}; y = y0
    for i, k in enumerate(order):
        if i in (0, 6): y += 12
        lane_y[k] = y + LHS[k] / 2; y += LHS[k]
    yH = y + 14; yA = yH + 24; yB = yA + 16
    # grid
    mo = date(2025, 3, 1)
    while mo <= d1:
        x = X(mo); strong = mo.month == 1
        svg.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{y0}" y2="{yB}" stroke="{"#D9D4C7" if strong else "#F1EEE6"}" stroke-width="{1 if strong else 0.8}"/>')
        if mo.month in (1, 4, 7, 10):
            lab = lit(str(mo.year), 'axis year') if mo.month == 1 else ['', '', '', 'Apr', '', '', 'Jul', '', '', 'Oct'][mo.month - 1]
            if mo == date(2025, 4, 1): lab = f'Apr <tspan font-weight="700" fill="{INK}">{lit("2025", "axis year, first labelled tick")}</tspan>'   # the first year on the axis (audit F12)
            svg.append(f'<text x="{x + 2:.1f}" y="{yB + 11}" font-size="8.4" fill="{INK if mo.month == 1 else MUT2}" font-weight="{700 if mo.month == 1 else 400}">{lab}</text>')
        mo = date(mo.year + (mo.month == 12), mo.month % 12 + 1, 1)
    svg.append(f'<text x="{Lm}" y="{y0 + 4}" font-size="8" font-weight="700" fill="{MUT2}" letter-spacing="0.8">DEC. {lit("1", "Dec. 1, the interview date (landmarks.tsv H5)")} · THREE HOUSE COMMITTEES</text>')
    svg.append(f'<text x="{Lm}" y="{lane_y["scott"] - LHS["scott"] / 2 - 3:.1f}" font-size="8" font-weight="700" fill="{MUT2}" letter-spacing="0.8">DEC. {lit("3", "Dec. 3, the hearing date (landmarks.tsv H6)")} · SENATE BANKING</text>')
    for k in order:
        yc = lane_y[k]; m = MEM[k]
        svg.append(f'<text x="{Lm - 5}" y="{yc + 1:.1f}" font-size="9.4" font-weight="700" text-anchor="end" fill="{INK}">{esc(m["short"])}</text>')
        svg.append(f'<text x="{Lm - 5}" y="{yc + 10:.1f}" font-size="7.4" text-anchor="end" fill="{MUT}">{fv(k + "_counted_usd", "usd")}</text>')
        svg.append(f'<line x1="{Lm}" x2="{W - R}" y1="{yc + LH / 2:.1f}" y2="{yc + LH / 2:.1f}" stroke="#EEEBE2"/>')
        LH = LHS[k]
        for r, x, dy, rad in PLAN[k]:
            yy = yc + dy; joint = r['joint'] == '1'; reat = r['reattributed'] == 'yes'
            shp = 'reattr' if reat else ('ring' if joint else 'dot')
            svg.append(f'<g data-member="{k}" data-usd="{r["usd"]}" data-seq="{r["seq"]}" data-date="{r["date"]}" data-x="{x:.2f}" data-axis="main"'
                       + (f' data-reattr="{r["filing_file"]}:{r["filing_tran"]}"' if reat else '') + f'>{mark({"reattr": "diamond", "ring": "ring", "dot": "circle"}[shp], x, yy, rad, ACC)}</g>')
            DOTS.append((k, r['seq'], r['date'], r['usd'], shp))
        for b in roles:
            if b['member'] == k and b['family'] in named:
                svg.append(f'<g data-date="{b["date"]}" data-x="{X(b["date"]):.2f}" data-axis="main">' + mark('tri', X(b['date']), yc + LH / 2 - 5, 3.3, NAVY, hollow=b['role'] == 'cosponsor') + '</g>')
        for p in posts:
            if p['member'] == k:
                svg.append(f'<g data-date="{p["date"]}" data-x="{X(p["date"]):.2f}" data-axis="main">' + mark('tick', X(p['date']), yc - LH / 2 + 7, 5 if p['is_repost'] == 'no' else 3, INK if p['is_repost'] == 'no' else MUT2, ) + '</g>')
        own, rep = F['posts_own_' + k], F['posts_' + k] - F['posts_own_' + k]
        if own or rep:   # the count beside the post ticks (audit F12: the ticks alone crowd on a phone)
            svg.append(f'<text data-posts="{k}" x="{X("2026-11-27") + 2:.1f}" y="{yc - LH / 2 + 10:.1f}" font-size="7.4" font-weight="700" fill="{INK}">{lit(str(own), "posts_huang.tsv own count") if own else ""}'
                       + (f'<tspan font-weight="400" fill="{MUT2}">+{lit(str(rep), "posts_huang.tsv repost count")}</tspan>' if rep else '') + '</text>')
    if not any(r['member'] == 'warren' for r in g):
        svg.append(f'<text x="{X("2025-09-01"):.1f}" y="{lane_y["warren"] + 2:.1f}" font-size="8.4" fill="{MUT}">no gifts counted</text>')
    # shared rows: the Huang row's November marks drawn in a detail strip below the axis (they fall within five weeks)
    D0, D1 = date(2026, 10, 27), date(2026, 12, 6)
    svg.append(f'<line x1="{Lm}" x2="{W - R}" y1="{yH - 9}" y2="{yH - 9}" stroke="#C9C3B5"/>')
    svg.append(f'<text x="{Lm - 5}" y="{yH + 3}" font-size="8.4" text-anchor="end" fill="{MUT}">Huang</text>')
    svg.append(f'<text x="{Lm - 5}" y="{yA + 3}" font-size="8.4" text-anchor="end" fill="{MUT}">Anthropic</text>')
    xa, xb = X(D0), X(D1)
    svg.append(f'<rect x="{xa:.1f}" y="{yH - 6}" width="{xb - xa:.1f}" height="12" fill="none" stroke="{NAVY}" stroke-width="0.8" stroke-dasharray="2 1.5"/>')
    svg.append(f'<text x="{xa - 3:.1f}" y="{yH + 3}" font-size="7.4" text-anchor="end" fill="{NAVY}">detail below</text>')
    key = []; n = 0
    yI = yB + 34; WI0, WI1 = Lm, W - R
    def XI(ds): d = date.fromisoformat(ds); return WI0 + (WI1 - WI0) * (d - D0).days / (D1 - D0).days
    for r in lm:
        sh = {'letter': 'plus', 'hearing': 'down', 'interview': 'down', 'election': 'flag', 'contact': 'star'}[r['kind']]
        if r['row'] == 'huang':
            xx = XI(r['date'])   # the election flag points left, away from the Nov. 4 letter (audit F12)
            svg.append(f'<g data-lid="{r["lid"]}" data-date="{r["date"]}" data-x="{xx:.2f}" data-axis="detail">{mark(sh, xx, yI - (6 if sh == "flag" else 0), 4.4, NAVY)}</g>')
        else:
            svg.append(f'<g data-lid="{r["lid"]}" data-date="{r["date"]}" data-x="{X(r["date"]):.2f}" data-axis="main">{mark(sh, X(r["date"]), yA, 4.2, ACCD)}</g>')
        n += 1; key.append((str(n), r, sh))
    # one mark per lobbying report: reports filed within four days of each other are stacked
    groups = []
    for rp in sorted(reps, key=lambda r: r['posted']):
        if groups and (date.fromisoformat(rp['posted']) - date.fromisoformat(groups[-1][0]['posted'])).days <= 4: groups[-1].append(rp)
        else: groups.append([rp])
    for gr in groups:
        for j, rp in enumerate(gr):
            svg.append(f'<g data-report="{rp["uuid"]}" data-date="{rp["posted"]}" data-x="{X(gr[0]["posted"]):.2f}" data-axis="main">{mark("doc", X(gr[0]["posted"]), yA + 1 - j * 9.5 + (len(gr) - 1) * 4.75, 3.4, ACCD)}</g>')
    # detail strip
    svg.append(f'<text x="{Lm - 5}" y="{yI + 3}" font-size="8.4" text-anchor="end" fill="{MUT}">Huang</text>')
    svg.append(f'<text x="{WI0}" y="{yI - 13}" font-size="7.8" font-weight="700" fill="{NAVY}" letter-spacing="0.6">DETAIL · OCT. {lit("27", "detail strip start, Oct. 27, 2026")} TO DEC. {lit("6", "detail strip end, Dec. 6, 2026")}, 2026</text>')
    svg.append(f'<line x1="{WI0}" x2="{WI1}" y1="{yI + 9}" y2="{yI + 9}" stroke="#C9C3B5"/>')
    for dd in ('2026-11-01', '2026-11-08', '2026-11-15', '2026-11-22', '2026-11-29', '2026-12-06'):
        xx = XI(dd); svg.append(f'<line x1="{xx:.1f}" x2="{xx:.1f}" y1="{yI + 7}" y2="{yI + 11}" stroke="#9A958A"/>')
        svg.append(f'<text x="{xx:.1f}" y="{yI + 20}" font-size="7.6" text-anchor="{"end" if dd == "2026-12-06" else "middle"}" fill="{MUT2}">{dshort(dd)}</text>')
    yB = yI + 8
    (OUT / 'axis.json').write_text(json.dumps({'main': [d0.isoformat(), d1.isoformat(), Lm, Lm + pw], 'detail': [D0.isoformat(), D1.isoformat(), WI0, WI1]}))
    fig = f'<svg width="{W}" height="{yB + 18}" viewBox="0 0 {W} {yB + 18}" font-family="Inter">{"".join(svg)}</svg>'
    legend = (f'<div class="rgk"><span>{icon("circle", ACC)} gift, sized by dollars</span><span>{icon("ring", ACC)} gift to a joint fundraising committee</span><span>{icon("diamond", ACC, 3.6)} gift reattributed from a spouse’s earlier gift</span>'
              f'<span>{icon("tri", NAVY)} sponsors / {icon("tri", NAVY, hollow=True)} cosponsors a bill an Anthropic report names</span>'
              f'<span>{icon("tick", INK)} post on Huang or Nvidia (short grey: repost), with counts (own +reposts)</span>'
              f'<span>{icon("doc", ACCD)} Anthropic lobbying report naming one of their bills</span>'
              f'<span>{icon("star", ACCD)} Anthropic before the committees</span><span>{icon("plus", NAVY)} letter or statement</span>'
              f'<span>{icon("down", NAVY)} Huang’s appearances</span><span>{icon("flag", NAVY)} election</span></div>')
    kl = '<ul class="key">'
    for no, r, sh in sorted(key, key=lambda x: x[1]['date']):
        kl += (f'<li><span class="no"></span><span class="dt">{cell("landmarks.tsv", {"lid": r["lid"]}, "date", "dlong")}</span>'
               f'<span>{icon(sh, NAVY if r["row"] == "huang" else ACCD, 4)} {esc(r["label"])}</span></li>')
    kl += '</ul>'
    first = min(r['posted'] for r in reps); last = max(r['posted'] for r in reps)
    note = (f'<p class="note in">{fv("reports_n", "int")} lobbying reports filed for Anthropic name a bill one of the eight backs, '
            f'{_reg(dlong(first), "cell", "reports.tsv :: first :: posted", "dlong")} to {_reg(dlong(last), "cell", "reports.tsv :: last :: posted", "dlong")}; one mark each. '
            f'Posts collected Oct. 27 to Nov. 26, 2026. Gifts are dated as the receiving committee reported them; one {fv("conduit_usd", "usd")} gift is dated by ActBlue’s report, because the campaign did not itemise it. '
            f'Crowded days are spread up and down; a dot may sit less than a week from its date; dates show order, not cause.</p>')
    return pagehtml(2, 'The record on one axis', head, f'<div class="box chart">{fig}{legend}{kl}{note}</div>'), head

# 3 ------------------------------------------------------------------ the four bills the chairmen named
def rolecell(b, keys=None):
    sp = [esc(MEM[k]['short']) for k in (keys or KEYS) if b[f'role_{k}'].startswith('sponsor')]
    co = [esc(MEM[k]['short']) for k in (keys or KEYS) if b[f'role_{k}'].startswith('cosponsor')]
    out = []
    if sp: out.append('<b>Sponsor:</b> ' + ', '.join(sp))
    if co: out.append('<b>Cosponsor' + ('s' if len(co) > 1 else '') + ':</b> ' + ', '.join(co))
    return '<br>'.join(out) or '—'
def card3():
    start(3)
    head = (f'On Nov. 12 the House chairs named {fv("nov12_n", "word")} chip bills Congress “must immediately pass”; Anthropic’s lobbying reports name '
            f'{fv("nov12_named_n", "word")}, which {fv("nov12_named_backers_n", "word")} of the eight leaders back')
    part('body')
    q = {r['qid']: r for r in rd('quotes.tsv')}
    rows = ''
    for b in rd('bills.tsv'):
        if b['in_nov12_list'] != 'yes': continue
        w = {'family': b['family']}
        nums = ' / '.join(x for x in (b['house'], b['senate']) if x)
        a = cell('bills.tsv', w, 'anthropic_reports', 'int')
        sub = (f'{cell("bills.tsv", w, "in_house", "int")} Anthropic’s own, {cell("bills.tsv", w, "outside", "int")} by firms it hired' if int(b['anthropic_reports']) else 'none on file')
        rows += (f'<tr><td><span class="bn">{esc(b["family"])}</span><span class="sub">{esc(nums)} · {esc(b["plain"])}</span></td>'
                 f'<td style="text-align:left;font-weight:400">{rolecell(b)}</td><td class="n">{a}<span class="sub" style="font-weight:400">{sub}</span></td></tr>')
    table = (f'<div class="box"><div class="sec">The four bills, who among the eight backs each, and the reports that name it</div>'
             f'<table class="t"><tr><th style="width:126px">Bill</th><th style="text-align:left">Of the eight</th><th style="width:84px;text-align:right">Anthropic reports</th></tr>{rows}</table>'
             f'<p class="note">A report is counted when it names either chamber’s version of the bill (the project’s rule). Reports filed through Oct. 20, 2026, the third quarter.</p></div>')
    qq = (f'<div class="box"><div class="q">“{qtext("B1")}.”<span class="w">Mast, Moolenaar and Crawford, {cell("quotes.tsv", {"qid": "B1"}, "date", "dlong")}, release on their second request to Huang</span></div>'
          f'<div class="q d">“{qtext("B2")}”<span class="w">Sarah Heck of Anthropic, on X, {cell("quotes.tsv", {"qid": "B2"}, "date", "dlong")}: three of the four the chairs named</span></div>'
          f'<p class="note">A lobbying report names a bill. It does not say which office was contacted or what position was taken. Himes and Scott back none of the four.</p></div>')
    return pagehtml(3, 'The chip bills', head, table + qq), head

def gain_apart():
    """The one basis for reports naming the GAIN AI Act without a bill number (tables/gain_nonum.tsv), worded the same wherever it appears."""
    g = rd('gain_nonum.tsv'); assert len(g) == int([b for b in rd('bills.tsv') if b['family'] == 'GAIN AI Act'][0]['reports_without_number']) == 2
    a = [r for r in g if r['class'] == 'in-house'][0]; b = [r for r in g if r['class'] == 'outside'][0]
    def per(r): return f'{MON[int(r["period_from"][5:7]) - 1]}–{MON[int(r["period_to"][5:7]) - 1]} {lit(r["year"], "gain_nonum.tsv year")}'
    return (f'Counted by number only. Listed apart, not counted: {cell("bills.tsv", {"family": "GAIN AI Act"}, "reports_without_number", "word")} reports '
            f'name the GAIN AI Act without a bill number: Anthropic’s own report for {per(a)}, which names it as Senate amendment {lit("3505", "S.Amdt. 3505, gain_nonum.tsv words_as_filed")} to S. 2296, '
            f'and Aquia Group’s for {per(b)}, by name.')
# 4 ------------------------------------------------------------------ every bill the reports name, by member
SHORT = {'mast': 'Mast', 'meeks': 'Meeks', 'crawford': 'Craw-ford', 'himes': 'Himes', 'moolenaar': 'Moo-lenaar', 'khanna': 'Khan-na', 'scott': 'Scott', 'warren': 'War-ren'}
def card4():
    start(4)
    head = (f'Anthropic’s lobbying reports name {fv("bills_n", "word")} bills these leaders sponsor or cosponsor. Moolenaar and Warren are on {fv("bills_max", "word")} each; '
            f'Warren received nothing from {EMP}')
    assert sorted(k for k in KEYS if F['bills_' + k] == F['bills_max']) == ['moolenaar', 'warren'] and F['warren_counted_usd'] == 0
    part('body')
    ths = ''.join(f'<th class="mk">{SHORT[k].replace("-", "-<br>")}</th>' for k in KEYS)
    rows = ''
    for b in rd('bills.tsv'):
        if int(b['anthropic_reports']) == 0: continue
        w = {'family': b['family']}
        nums = ' / '.join(x for x in (b['house'], b['senate']) if x)
        mk = ''
        for k in KEYS:
            v = b[f'role_{k}']
            mk += f'<td class="mk">{icon("circle", INK, 4) if v.startswith("sponsor") else (icon("circle", INK, 4, hollow=True) if v else "")}</td>'
        rows += (f'<tr><td><span class="bn">{esc(b["family"])}</span><span class="sub">{esc(nums)}</span></td>'
                 f'<td class="n">{cell("bills.tsv", w, "anthropic_reports", "int")}</td>{mk}</tr>')
    tot = ''.join(f'<td class="mk">{fv("bills_" + k, "int")}</td>' for k in KEYS)
    rows += f'<tr class="tot"><td>Bills, of the {fv("bills_n", "int")}</td><td></td>{tot}</tr>'
    money = ''.join(f'<td class="mk" style="font-size:7px;font-weight:600;color:#4A4843">{_reg(FMT2["klab"](F[k + "_counted_usd"]) if F[k + "_counted_usd"] else "$0", "fact", k + "_counted_usd", "klab" if F[k + "_counted_usd"] else "usd")}</td>' for k in KEYS)
    rows += f'<tr><td style="font-size:8.8px;color:#77736A">From people listing Anthropic as employer</td><td></td>{money}</tr>'
    gain = [b for b in rd('bills.tsv') if b['family'] == 'GAIN AI Act'][0]
    table = (f'<div class="box"><table class="t fx"><tr><th>Bill</th><th style="text-align:right;width:44px">Reports</th>{ths}</tr>{rows}</table>'
             f'<div class="rgk" style="margin:6px 0 0"><span>{icon("circle", INK, 4)} sponsor</span><span>{icon("circle", INK, 4, hollow=True)} cosponsor</span>'
             f'<span>$k: dollars from {EMP}, nearest thousand</span></div>'
             f'<p class="note">Reports: lobbying reports filed for Anthropic, itself or a firm it hired, that name the bill or its version in the other chamber, through Oct. 20, 2026. '
             f'{gain_apart()} '
             f'Also on file, named in no Anthropic report: the Remote Access Security Act (Moolenaar cosponsors) and the SAFE Chips Act (Warren cosponsors). '
             f'Plain words: the Ratepayer Protection Act concerns the costs of grid upgrades for large-load customers; the BLADE Act, introduced Aug. 5, 2026 by four senators of both parties, '
             f'concerns foreign adversaries extracting features of U.S. AI models.</p>'
             f'<p class="note"><b>A lobbying report names a bill, not a position.</b> The money row and the bills are shown side by side; nothing here says that one explains the other.</p></div>')
    return pagehtml(4, 'Every bill the reports name', head, table), head

# 5 ------------------------------------------------------------------ Anthropic before them
def card5():
    start(5)
    assert F['acts_context_member'] == 'scott' and F['acts_context_n'] == 1 and F['written_to_warren'] == 1
    head = (f'Before Huang, Anthropic itself: {fv("acts_firm_n", "word")} of the eight have met, questioned, written to or spoken about the company, and by context a '
            f'{lit(ORD[F["acts_firm_n"] + F["acts_context_n"]], "ordinal of acts_firm_n + acts_context_n")}; Warren {fv("acts_warren", "word")} times, and Anthropic wrote to her once')
    part('body')
    ev = {}
    for r in rd('contacts.tsv'): ev.setdefault(r['eid'], r)
    items = ''
    for eid, r in sorted(ev.items(), key=lambda x: x[1]['date']):
        lab = esc(r['label']).replace('{letter_others}', fv('letter_others', 'int'))
        mem = sorted({x['member'] for x in rd('contacts.tsv') if x['eid'] == eid}, key=KEYS.index)
        tag = ', '.join(esc(MEM[k]['short']) for k in mem) + f' ({esc(CMLAB[MEM[mem[0]]["committee"]])})'   # the member, not the committee (audit F33)
        items += (f'<li><span class="d">{_reg(dlong(r["date"]), "cell", f"contacts.tsv :: eid={eid} :: date", "dlong")}</span>'
                  f'<span><span class="tg">{tag}</span>{lab}</span></li>')
    body = (f'<div class="box"><ul class="feed">{items}</ul>'
            '<p class="note">Each line rests on a saved page (card 16). A meeting or a letter is a record of contact, not of what was said or agreed; '
            'Meeks’s Sept. 18 letter, to the administration, cites Anthropic’s researchers: a mention, not a contact, which the headline’s “spoken about” covers. '
            f'Scott is counted only by context: the machine-made transcript of June 11 names no speaker; the committee’s release says he led the hearing. '
            'Crawford: no record of contact with Anthropic is among the pages saved for the project’s cards on the four committees. (Not counted: a '
            f'{cell("records.tsv", {"rid": "R4"}, "date", "dlong")} Intelligence Committee witness who describes himself as an outside advisor to AI and cybersecurity companies, '
            'Anthropic among them; the committee lists him under Johns Hopkins.)</p></div>')
    return pagehtml(5, 'Anthropic and the committees', head, body), head

# 6 ------------------------------------------------------------------ givers across the eight
GSHOWN = []
def giver_cell(r):
    w = {'person_key': r['person_key']}
    emp = cell('givers.tsv', w, 'employers_as_filed', 'str'); occ = cell('givers.tsv', w, 'occupations_as_filed', 'str')
    sw_ = ' (fields swapped on some lines)' if r['fields_swapped_on_some_lines'] else ''
    GSHOWN.append((CUR['card'], r['person_key'], r['name']))
    return f'<b>{esc(r["name"])}</b><span class="sub">{esc(occ)} · {esc(emp)}{sw_}</span>'
def card6():
    start(6)
    head = (f'{fv("multi_givers_n", "Word")} of the {fv("people_n", "int")} givers gave to more than one of the eight; the three largest givers gave '
            f'{fv("top3_usd", "usd")} of the {fv("all_usd", "usd")} to these eight, {fv("top3_share", "pct")}')
    part('body')
    gv = rd('givers.tsv')
    ths = ''.join(f'<th class="mk">{SHORT[k].replace("-", "-<br>")}</th>' for k in KEYS)
    rows = ''
    for r in [r for r in gv if int(r['members_n']) > 1]:
        w = {'person_key': r['person_key']}
        mk = ''.join(f'<td class="mk">{icon("circle", ACC, 4) if float(r["to_" + k]) else ""}</td>' for k in KEYS)
        rows += f'<tr><td style="text-align:left;font-weight:400">{giver_cell(r)}</td><td class="n">{cell("givers.tsv", w, "usd", "usd")}</td>{mk}</tr>'
    one = [r for r in gv if int(r['members_n']) == 1]
    rows += (f'<tr class="tot"><td>{fv("singles_n", "int")} others<span class="sub" style="font-weight:400">each to one of the eight (cards 7 and 8)</span></td>'
             f'<td class="n">{lit(FMT2["usd"](sum(float(r["usd"]) for r in one)), "sum of givers.tsv usd where members_n=1")}</td><td colspan="8"></td></tr>')
    table = (f'<div class="box"><table class="t fx"><tr><th>Giver · occupation · employer, as filed</th><th style="text-align:right;width:52px">To the eight</th>{ths}</tr>{rows}</table>'
             f'<p class="note">Names, occupations and employers as the committees filed them with the FEC; one person is one name, joined across committees by the project’s record. '
             f'Rows ordered by dollars to the eight. Warren received from none of them.</p></div>')
    return pagehtml(6, 'Who gave', head, table), head

def single_rows(rows, member_col=True):
    out = ''
    for r in rows:
        w = {'person_key': r['person_key']}
        to = [k for k in KEYS if float(r['to_' + k])]
        who_ = (esc(MEM[to[0]]['short']) if member_col else ', '.join(esc(MEM[k]['short']) for k in to if k != 'khanna') or '—')
        out += (f'<tr><td style="text-align:left;font-weight:400">{giver_cell(r)}</td><td style="text-align:left;font-weight:400;font-size:9.6px">{who_}</td>'
                f'<td class="n">{cell("givers.tsv", w, "usd" if member_col else "to_khanna", "usd")}</td></tr>')
    return out
def reat_name(): return [r for r in rd('givers.tsv') if r['person_key'] == F['reattr_person_key']][0]['name']
def card7():
    start(7)
    assert F['khanna_givers_n'] > F['max_givers_other']
    head = (f'More people gave to Khanna, {fv("khanna_givers_n", "word")}, than to any other of the eight; {fv("khanna_only_n", "word")} of them gave to none of the others')
    part('body')
    gv = [r for r in rd('givers.tsv') if float(r['to_khanna']) > 0]
    big = [r for r in gv if float(r['to_khanna']) >= 300]; small = [r for r in gv if float(r['to_khanna']) < 300]
    rows = single_rows(big, member_col=False)
    rows += (f'<tr class="tot"><td>{lit(str(len(small)), "givers to Khanna under $300 (folded)")} more, each under {lit("$300", "fold threshold")}</td><td></td>'
             f'<td class="n">{lit(FMT2["usd"](sum(float(r["to_khanna"]) for r in small)), "sum of to_khanna under $300")}</td></tr>')
    rows += f'<tr class="tot"><td>All to Khanna</td><td></td><td class="n">{fv("khanna_counted_usd", "usd")}</td></tr>'
    table = (f'<div class="box"><table class="t fx"><tr><th>Giver · occupation · employer, as filed</th><th style="width:84px">Also gave to</th><th style="text-align:right;width:56px">To Khanna</th></tr>{rows}</table>'
             f'<p class="note">All to his campaign committee, Ro for Congress. Givers under {lit("$300", "fold threshold")} are folded into one line. Names, occupations and employers as filed. '
             f'Abdul Rahman Jandali’s $7,000 is two lines of {lit("$3,500", "each Jandali line, filing 2025567")} on Aug. 19, 2026; the second carries the memo “{qtext("J1")}”. It is counted as filed: no refund or '
             f'reattribution of his is on file through Khanna’s pre-general report (Oct. 1 to {lit("14", "pre-general report period end, filing 2036910 header")}, 2026); his next report, public from Dec. {lit("3", "post-general report public from Dec. 3-4, 2026")}–{lit("4", "post-general report public from Dec. 3-4, 2026")}, 2026, may change it.</p>'
             f'<p class="note"><b>A reattributed gift.</b> {esc(reat_name())}’s {fv("reattr_usd", "usd")} is two lines of {fv("reattr_half_usd", "usd")} (primary and general) dated {fv("reattr_date", "dlong")} on Khanna’s report for '
             f'{fv("reattr_period_from", "dlong")} to {fv("reattr_period_to", "dlong")} (FEC filing {fv("reattr_filing", "str")}): her spouse’s gift of {fv("reattr_from_date", "dlong")}, filed with another employer, '
             f'was reattributed to her, filed with employer Anthropic. A reattributed gift is counted for the person the committee’s report names (FEC rules treat it as that person’s contribution); '
             f'the spouse’s original line is not counted. The two lines are the diamonds on card 2. '
             f'One {fv("conduit_usd", "usd")} gift is dated by ActBlue’s report, because the campaign did not itemise it.</p></div>')
    return pagehtml(7, 'Who gave · Khanna', head, table), head
def card8():
    start(8)
    gv = rd('givers.tsv')
    so = [r for r in gv if int(r['members_n']) == 1 and float(r['to_khanna']) == 0]
    top = max(so, key=lambda r: float(r['usd'])); assert float(top['to_mast']) == F['singles_other_max_usd']
    head = (f'{fv("singles_other_n", "Word")} more people each gave to one of the other leaders only, {fv("singles_other_usd", "usd")} in all; the largest, '
            f'{fv("singles_other_max_usd", "usd")}, went to Mast')
    part('body')
    big = sorted([r for r in so if float(r['usd']) >= 300], key=lambda r: (KEYS.index(next(k for k in KEYS if float(r['to_' + k]))), -float(r['usd'])))
    small = [r for r in so if float(r['usd']) < 300]
    rows = single_rows(big)
    rows += (f'<tr class="tot"><td>{lit(str(len(small)), "single givers under $300 (folded)")} more, under {lit("$300", "fold threshold")}</td><td style="text-align:left;font-weight:400;font-size:9.6px">'
             f'{", ".join(esc(MEM[next(k for k in KEYS if float(r["to_" + k]))]["short"]) for r in small)}</td>'
             f'<td class="n">{lit(FMT2["usd"](sum(float(r["usd"]) for r in small)), "sum under $300")}</td></tr>')
    table = (f'<div class="box"><table class="t fx"><tr><th>Giver · occupation · employer, as filed</th><th style="width:72px">Gave to</th><th style="text-align:right;width:56px">Dollars</th></tr>{rows}</table>'
             f'<p class="note">Each gave to no other of the eight. Givers under {lit("$300", "fold threshold")} are folded into one line. Names, occupations and employers as filed; a filing’s spelling is kept '
             f'(“ANTRHOPIC”). Two lines filed with another employer (METR) are not counted and not shown.</p></div>')
    return pagehtml(8, 'Who gave · one leader each', head, table), head

# 7 ------------------------------------------------------------------ where it ended up
WSTY = {'own_campaign': SOLID, 'own_lpac': HATCH, 'own_share_unplaced': DOTF, 'party_doc': LIGHT, 'other_doc': LIGHT, 'in_no_report': OPEN}
WLAB = {'own_campaign': 'own campaign', 'own_lpac': 'own leadership PAC', 'own_share_unplaced': 'own committees, through his joint fundraising committee (the ranking does not split it between campaign and PAC)',
        'party_doc': 'a party committee, derived from his joint fundraising committee’s shares (Mast)', 'other_doc': 'other committees',
        'in_no_report': 'a joint fundraising committee whose reports on file do not yet show where it went'}
def card9():
    start(9)
    head = (f'{fv("where_in_no_report", "usd")} of the {fv("all_usd", "usd")} went to two joint fundraising committees whose reports on file do not yet show where it went')
    part('body')
    wh = rd('where.tsv'); mx = max(F[k + '_counted_usd'] for k in KEYS)
    rows = ''
    for k in KEYS:
        tot = F[k + '_counted_usd']; bar = ''
        for r in wh:
            if r['member'] != k or float(r['usd']) == 0: continue
            bar += f'<i style="display:block;height:100%;width:{100 * float(r["usd"]) / mx:.2f}%;{WSTY[r["kind"]]}"></i>'
            BARS.append((k, r['kind'], r['usd']))
        lab = fv(k + '_counted_usd', 'usd')
        rows += (f'<div style="display:grid;grid-template-columns:70px 1fr 54px;gap:0 6px;align-items:center;padding:4px 0;border-bottom:1px solid #EEEBE2">'
                 f'<span style="font-size:10.4px;font-weight:700">{esc(MEM[k]["short"])}</span>'
                 f'<span style="display:flex;height:12px;background:#F4F2EC;border-radius:2px;overflow:hidden">{bar}</span>'
                 f'<span style="font-size:10.4px;font-weight:700;text-align:right">{lab}</span></div>')
    leg = ''.join(f'<div style="display:grid;grid-template-columns:14px 1fr auto;gap:0 6px;font-size:9.8px;line-height:1.5;color:#4A4843">{sw(WSTY[a])}<span>{esc(WLAB[a])}</span>'
                  f'<b style="color:#141413">{fv("where_" + a, "usd")}</b></div>' for a in WLAB if F['where_' + a])
    jt = [k for k in KEYS if float(MEM[k]['in_no_report']) > 0]
    note = (f'<p class="note">A joint fundraising committee raises money for several committees at once and passes on each one’s share; a leadership PAC is a member’s second political committee. '
            f'The two here: Crawford’s joint fundraising committee ({cell("members.tsv", {"key": "crawford"}, "in_no_report", "usd")}) and Scott’s '
            f'({cell("members.tsv", {"key": "scott"}, "in_no_report", "usd")}). The basis is the project’s ranking of every member, which follows each gift to the committees that received it, '
            f'from their own reports on file Nov. 26, 2026; it leaves a joint fundraising committee’s shares to his own committees unsplit. Post-general reports, due Dec. 3, may show more. Anthropic’s PAC is not in these totals.</p>'
            f'<p class="note"><b>Traced further.</b> The project’s Foreign Affairs cards follow the joint fundraising committees’ shares one step on, by the payments their tables match to the '
            f'shares: Mast’s campaign {cell("hfac_where_ended.tsv", {"member": "mast", "recipient_kind": "his campaign"}, "usd", "usd")}, his leadership PAC (Valor PAC) '
            f'{cell("hfac_where_ended.tsv", {"member": "mast", "recipient_kind": "his leadership PAC"}, "usd", "usd")}, the National Republican Congressional Committee '
            f'{cell("hfac_where_ended.tsv", {"member": "mast", "recipient_kind": "party committee"}, "usd", "usd")} (derived, not a filing line); Meeks’s campaign '
            f'{cell("hfac_where_ended.tsv", {"member": "meeks", "recipient_kind": "his campaign"}, "usd", "usd")}, his leadership PAC (Build America PAC) '
            f'{cell("hfac_where_ended.tsv", {"member": "meeks", "recipient_kind": "his leadership PAC"}, "usd", "usd")}. Same totals, a finer split; the bars above keep the ranking’s basis.</p>')
    return pagehtml(9, 'Where it ended up', head, f'<div class="box">{rows}<div style="margin-top:8px">{leg}</div>{note}</div>'), head

# NRSC -------------------------------------------------------------- Scott's givers and the party committee he chairs (Banking set v4)
def card_nrsc():
    start(0)
    head = (f'Separately, {fv("nrsc_nine_direct_n", "word")} people who gave to Scott also gave the National Republican Senatorial Committee, which he chairs, {fv("nrsc_nine_direct_usd", "usd")} '
            f'directly or through WinRed (a Republican fundraising platform); Anthropic’s PAC gave it {fv("nrsc_pac_usd", "usd")}')
    part('body')
    rows = ''
    for r in rd('nrsc_direct.tsv'):
        w = {'tran_id': r['tran_id']}
        who_ = (esc(r['giver']) + ' <span class="sub">one of the nine people who gave to Scott; ' + esc(r['how_filed']) + '</span>' if r['one_of_the_nine'] == 'yes' else
                esc(F['nrsc_pac_name_as_filed']) + ' <span class="sub">Anthropic’s PAC, name as the NRSC filed it; dated by the day the PAC’s own report says it sent the gift (the project’s rule for dating a PAC’s gift); the NRSC dates receipt ' + cell('nrsc_direct.tsv', w, 'nrsc_date', 'dlong') + '</span>')
        rows += (f'<tr><td style="font-weight:700;white-space:nowrap">{cell("nrsc_direct.tsv", w, "date_used", "dlong")}</td><td style="text-align:left;font-weight:400">{who_}</td>'
                 f'<td class="n">{cell("nrsc_direct.tsv", w, "usd", "usd")}</td></tr>')
    q = {r['qid']: r for r in rd('quotes.tsv')}
    assert F['nrsc_memo_via_scott'] == 0
    table = (f'<div class="box"><table class="t"><tr><th style="width:82px">Date</th><th style="width:auto;text-align:left;padding-left:6px">Giver</th><th style="text-align:right;width:62px">Dollars</th></tr>{rows}</table>'
             f'<p class="note">The NRSC is the party’s committee, not Scott’s campaign committee. Scott is its chair '
             f'(“{qtext("N1")}”, Senate Republican leadership release, Nov. 13, 2024). None of this is part of the {fv("scott_counted_usd", "usd")} counted for him, and none went through his joint fundraising committee.</p>'
             f'<p class="note">Also, the NRSC lists {fv("nrsc_memo_usd", "usd2")} from {fv("nrsc_memo_people", "word")} of the nine as passed on through {fv("nrsc_memo_parents", "int")} other joint fundraising committees '
             f'({fv("nrsc_memo_lines", "int")} memo lines, as filed); {"none" if F["nrsc_memo_via_scott"] == 0 else fv("nrsc_memo_via_scott", "word")} through Scott’s.</p>'
             f'<p class="note">From the project’s Banking cards, which read the NRSC’s ten 2026 reports, Jan. 1 to Oct. 14, 2026. A person’s gift to a party committee is not a gift to Scott.</p></div>')
    return pagehtml(0, 'Scott and the party committee he chairs', head, table), head

# 8 ------------------------------------------------------------------ the four committees compared
def card10():
    start(10)
    assert F['house_both_n'] == F['house_cmte_n'] == 3 and F['chairs_party'] == 'R' and F['ranking_party'] == 'D'
    head = (f'On all {fv("house_both_n", "word")} House committees Huang faces on Dec. 1, both the chair, a Republican, and the ranking member, a Democrat, received money from {EMP}')
    part('body')
    mx = max(F[k + '_counted_usd'] for k in KEYS); rows = ''
    for c, a, b in CM:
        rows += f'<div class="grp">{esc(CMFULL[c])}</div>'
        for k, sty in ((a, SOLID), (b, HATCH)):
            v = F[k + '_counted_usd']
            rows += (f'<div style="display:grid;grid-template-columns:118px 1fr 52px;gap:0 6px;align-items:center;padding:3px 0">'
                     f'<span style="font-size:10.2px"><b>{esc(MEM[k]["short"])}</b> <span style="color:#77736A">{esc(postw(k))}, {lit(MEM[k]["party"], "party")}</span></span>'
                     f'<span style="display:flex;height:12px;background:#F4F2EC;border-radius:2px;overflow:hidden"><i style="display:block;height:100%;width:{100 * v / mx:.2f}%;{sty}"></i></span>'
                     f'<span style="font-size:10.2px;font-weight:700;text-align:right">{fv(k + "_counted_usd", "usd")}</span></div>')
            BARS.append((k, 'counted', f'{v:.2f}'))
    leg = (f'<div class="rgk" style="margin:8px 0 0"><span>{sw(SOLID)} chair</span><span>{sw(HATCH)} ranking member</span></div>')
    assert F['party_R'] == F['chairs_usd'] and F['party_D'] == F['ranking_usd']
    sums = (f'<ul class="pts" style="margin-top:10px"><li>The four chairs, all Republicans: {fv("chairs_usd", "usd")}. The four ranking members, all Democrats: {fv("ranking_usd", "usd")}.</li></ul>')
    return pagehtml(10, 'The four committees', head, f'<div class="box">{rows}{leg}</div>{sums}'), head

# 9 ------------------------------------------------------------------ scale against all members
def card11():
    start(11)
    head = (f'Of {fv("house_n", "int")} House members, {fv("house_zero", "int")} received nothing from {EMP}; {fv("house_top25_n", "word")} of the {fv("house_leaders_n", "word")} House leaders '
            f'are in the top {lit("25", "threshold of facts key house_top25_n (rank <= 25)")}')
    part('body')
    cc = rd('chamber_counted.tsv')
    def strip(ch, n, W=362, H=96):
        rows = [r for r in cc if r['chamber'] == ch]; mx = max(float(r['counted']) for r in rows); bw = W / len(rows); svg = []; j = 0
        for i, r in enumerate(rows):
            h = (H - 14) * float(r['counted']) / mx; hl = r['key'] in KEYS
            svg.append(f'<rect x="{i * bw:.2f}" y="{H - h:.2f}" width="{max(bw - 0.15, 0.5):.2f}" height="{h:.2f}" fill="{ACC if hl else "#CFC9BC"}"/>')
        for i, r in enumerate(rows):
            if r['key'] in KEYS and float(r['counted']) > 0:
                h = (H - 14) * float(r['counted']) / mx; xc = i * bw + bw / 2; ly = 10 + 11 * j if ch == 'H' else H - h - 4; lx = xc + 70 if ch == 'H' else xc + 6
                if ch == 'H': svg.append(f'<path d="M{xc:.1f},{H - h - 1:.1f} L{xc:.1f},{ly - 3:.1f} L{lx - 2:.1f},{ly - 3:.1f}" fill="none" stroke="{MUT2}" stroke-width="0.6"/>')
                svg.append(f'<text x="{lx:.1f}" y="{ly:.1f}" font-size="8" font-weight="700" fill="{INK}">{esc(MEM[r["key"]]["short"])} <tspan font-weight="400" fill="{MUT}">#{cell("chamber_counted.tsv", {"key": r["key"]}, "rank", "int")}</tspan></text>')
                j += 1
        zero = sum(1 for r in rows if float(r['counted']) == 0)
        svg.append(f'<line x1="0" x2="{W}" y1="{H + 0.5}" y2="{H + 0.5}" stroke="#77736A" stroke-width="0.6"/>')
        svg.append(f'<rect x="{(len(rows) - zero) * bw:.1f}" y="{H + 3}" width="{zero * bw:.1f}" height="3" fill="#77736A"/>')
        return f'<svg width="{W}" height="{H + 10}" viewBox="0 0 {W} {H + 10}" font-family="Inter">{"".join(svg)}</svg>', zero
    hs, hz = strip('H', F['house_n']); ss, sz = strip('S', F['senate_n'])
    assert hz == F['house_zero'] and sz == F['senate_zero']
    rk = ''.join(f'<div style="display:grid;grid-template-columns:1fr auto;font-size:10.2px;padding:3px 0;border-bottom:1px solid #EEEBE2"><span><b>{esc(MEM[k]["short"])}</b> '
                 f'<span style="color:#77736A">{esc(CMLAB[MEM[k]["committee"]])}, {esc(postw(k))}</span></span><span>'
                 + (f'#{cell("members.tsv", {"key": k}, "rank", "int")}{" (tied)" if MEM[k]["rank_tied"] else ""} of {cell("members.tsv", {"key": k}, "rank_of", "int")}' if float(MEM[k]['counted_usd']) else f'none; one of {fv("senate_zero", "int")}')
                 + '</span></div>' for k in sorted(KEYS, key=lambda k: (MEM[k]['chamber'] != 'H', int(MEM[k]['rank']) if float(MEM[k]['counted_usd']) else 999)))
    body = (f'<div class="box"><div class="sec">All {fv("house_n", "int")} House members, by dollars from {EMP}</div>{hs}'
            f'<p class="note" style="margin-top:3px">Dark rule under the axis: the {fv("house_zero", "int")} with none.</p>'
            f'<div class="sec" style="margin-top:12px">All {fv("senate_n", "int")} senators</div>{ss}'
            f'<p class="note" style="margin-top:3px">Dark rule under the axis: the {fv("senate_zero", "int")} with none, Warren among them.</p></div>'
            f'<div class="box">{rk}<p class="note">Ranks as the project’s ranking of every member prints them, from the filings on file Nov. 26, 2026; ties share a rank. '
            f'Highlighted bars: the eight leaders.</p></div>')
    return pagehtml(11, 'Against all of Congress', head, body), head

# 10-12 ------------------------------------------------------------- their words
def qblock(qid, who_, cls=''):
    q = {r['qid']: r for r in rd('quotes.tsv')}[qid]
    where = esc(q['venue']) + (f', {esc(q["url"].replace("https://", ""))}' if q['url'] else '')
    return (f'<div class="q {cls}">“{qtext(qid)}”<span class="w">{esc(who_)} · {cell("quotes.tsv", {"qid": qid}, "date", "dlong")} · {where}</span></div>')
def pcount(k):
    own, rep = F['posts_own_' + k], F['posts_' + k] - F['posts_own_' + k]
    return f'{esc(MEM[k]["short"])} {lit(str(own), "posts_huang.tsv own count")} own, {lit(str(rep), "posts_huang.tsv repost count")} reposted'
def nvidia_line():
    """What 'reinstatement' and 'return' refer to (audit F09), from Nvidia's own 8-K filings (records.tsv R7, R8)."""
    return (f'<p class="note" style="margin-top:0"><b>Huang at Nvidia.</b> Nvidia’s Form {lit("8", "SEC form name 8-K")}-K filings: its board accepted his resignation as president, chief executive and director on '
            f'{cell("records.tsv", {"rid": "R7"}, "date", "dlong")}, and reinstated him on {cell("records.tsv", {"rid": "R8"}, "date", "dlong")}.</p>')
def card12():
    start(12)
    assert qtext('CH3').startswith('The American people need answers on Mr. Huang and Nvidia’s role ')   # the headline cuts CH3 after these words
    head = 'The three House chairs who called Huang in: “The American people need answers on Mr. Huang and Nvidia’s role …”'
    part('body')
    body = (f'<div class="box"><div class="qh" style="margin-top:0">Together <span>Mast, Crawford, Moolenaar</span></div>{qblock("CH3", "Mast, Crawford and Moolenaar")}'
            f'<div class="qh">Mast <span>Foreign Affairs, chair</span></div>{qblock("CH1", "Mast")}{qblock("CH2", "Mast")}'
            f'<div class="qh">Crawford <span>Intelligence, chair</span></div>{qblock("CH4", "Crawford")}'
            f'<div class="qh">Moolenaar <span>China committee, chair</span></div>{qblock("CH6", "Moolenaar")}{qblock("CH5", "Moolenaar")}'
            f'<p class="note">Posts naming Huang, Jensen or Nvidia in the project’s collection (Oct. 27 to Nov. 26, 2026): {pcount("mast")}; {pcount("crawford")}; {pcount("moolenaar")}. '
            f'Words quoted exactly from saved pages and posts; the collection’s topic and stance tags are not used.</p></div>')
    return pagehtml(12, 'Before Dec. 1 · in the chairs’ words', head, body), head
def card13():
    start(13)
    head = 'Before Dec. 1, two ranking members: Meeks says the closed-door interview “should not replace a public hearing”; Khanna calls Huang “a symbol of elite impunity”'
    part('body')
    body = (f'<div class="box">{nvidia_line()}<div class="qh">Meeks <span>Foreign Affairs, ranking member</span></div>{qblock("RM1", "Meeks", "d")}'
            f'<div class="qh">Himes <span>Intelligence, ranking member</span></div>{qblock("RM2", "Himes, on Huang", "d")}{qblock("RM3", "Himes", "d")}'
            f'<div class="qh">Khanna <span>China committee, ranking member</span></div>{qblock("RM4", "Khanna", "d")}{qblock("RM5", "Khanna", "d")}'
            f'<p class="note">The Nov. 4 and Nov. 12 letters to Huang were the three chairs’; Moolenaar had written to Huang before, on {cell("records.tsv", {"rid": "R3"}, "date", "dlong")}, '
            f'with Raja Krishnamoorthi, then the China committee’s ranking member. Also on the record: Khanna shared a Stanford stage with Huang in April 2026 (“{qtext("RM6")}”, the event page). '
            f'Posts naming Huang, Jensen or Nvidia (Oct. 27 to Nov. 26, 2026): {pcount("meeks")}; {pcount("himes")}; {pcount("khanna")}.</p></div>')
    return pagehtml(13, 'Before Dec. 1 · in the ranking members’ words', head, body), head
def card14():
    start(14)
    head = 'Before the open Dec. 3 hearing, in their posts: Scott on Nov. 12, “The American people deserve answers.” Warren on Nov. 23: “make sure NVIDIA does not lobby to kill” the export-control bills'
    part('body')
    body = (f'<div class="box">{nvidia_line()}<div class="qh">Scott <span>Banking, chair</span></div>{qblock("SB1", "Scott")}{qblock("SB2", "Scott, same post")}{qblock("SB3", "Scott")}'
            f'<div class="qh">Warren <span>Banking, ranking member</span></div>{qblock("SB4", "Warren", "d")}{qblock("SB5", "Warren", "d")}'
            f'<p class="note">Posts naming Huang, Jensen or Nvidia (Oct. 27 to Nov. 26, 2026): {pcount("scott")}; {pcount("warren")}. Warren cosponsors the Senate versions of three of the '
            f'chip bills the House chairs named (card 3). The hearing is “Protecting America’s AI Advantage: Oversight of U.S. Export Controls”, per the committee’s notice.</p></div>')
    return pagehtml(14, 'Dec. 3 · in the Banking leaders’ words', head, body), head

# 13 ------------------------------------------------------------------ sources
def card15():
    assert F['repo_same_n'] == 3   # tables/repo_v4_check.tsv: the repository v4 README's totals and people equal this set's
    start(15); head = 'Sources and method'; part('body')
    s = [('Money', f'Gifts by {EMP} (on {fv("occ_only_lines", "word")} lines, all to Mast, his committee filed Anthropic in the occupation field), to each member’s campaign, leadership PAC and joint fundraising committee, net of refunds, in the FEC filings on file '
          f'Nov. 26, 2026, as the project counts them in its ranking of every member ({fv("gifts_n", "int")} gift lines). Each gift is dated as the receiving committee reported it, except one {fv("conduit_usd", "usd")} gift dated by ActBlue’s report, because the campaign did not itemise it; '
          f'a PAC’s gift (card 10) by the day the PAC’s own report says it sent it (the project’s rule for dating a PAC’s gift). A reattributed gift counts for the person the committee’s report names (FEC rules treat it as that person’s contribution): on Khanna’s report for {fv("reattr_period_from", "dlong")} to {fv("reattr_period_to", "dlong")}, '
          f'{fv("reattr_usd", "usd")} of a spouse’s earlier gift, reattributed on {fv("reattr_date", "dlong")} to a person filed with employer Anthropic, is counted for her (cards 2 and 7). Other memo lines are not counted. Anthropic’s PAC and lobbyists are not added to the totals. '
          f'Where it ended up: the same ranking, which follows each gift to the committees that received it. A separate draft study of the three chairs (fourth version, per its README) gives the same totals and the same numbers of people for Mast, Crawford and Moolenaar.'),
         ('The appearances', 'Dec. 1: the three chairs’ first joint letter, dated Nov. 4 and released Nov. 5, asked Huang for a closed-door briefing on Nov. 18; their second, of Nov. 12, '
          'asks for a “closed-door, transcribed interview” on Dec. 1, or a subpoena (card 2). Moolenaar had written to Huang before, on '
          + cell("records.tsv", {"rid": "R3"}, "date", "dlong") + ', with the China committee’s then ranking member (card 14). The Intelligence Committee’s releases of Nov. 17 '
          'and Nov. 23. It is an interview, not a hearing. Dec. 3: the Senate Banking Committee’s hearing notice, open session, Huang the only witness listed. '
          f'Nvidia’s Form {lit("8", "SEC form name 8-K")}-K filings for his resignation and reinstatement (cards 14 and 15).'),
         ('Party committee (card 10)', f'The NRSC’s FEC reports and AnthroPAC’s report, filing {lit("2013792", "FEC filing id, banking set v4")}, as read by the project’s Banking cards; the NRSC’s monthly report covering August 2026, filing {lit("2014360", "FEC filing id of the NRSC report holding SA11C.30984703")}, for the PAC’s name as filed; the Senate Republican leadership release of Nov. 13, 2024 for Scott’s chair.'),
         ('Bills', 'Bill records from govinfo.gov for sponsors and cosponsors. Lobbying reports filed for Anthropic, by itself or firms it hired, through the third quarter of 2026: '
          'a report counts when it names the bill or its version in the other chamber (the project’s table of each bill’s versions). ' + gain_apart()),
         ('Words and contacts', 'Quotations and card 5’s contacts from saved pages (committee releases and letters, the House Majority Leader’s weekly recap, NPR, Fox News, MeriTalk, Axios, the hearing transcripts, the Stanford event page; for card 5’s note, Buchanan’s written statement and the Intelligence Committee’s witness listing, saved by the separate draft study and copied here with sha256) and '
          'from the posts on X in the project’s collection (Oct. 27 to Nov. 26, 2026), read by text match for Huang, Jensen or Nvidia; reposts are labelled; the collection’s stance tags are not used.'),
         ('Givers', f'Every counted giver is named as filed, with occupation and employer as filed (public record); one person is one name, joined across committees by the project’s record. Givers under ' + lit('$300', 'fold threshold') + ' are folded into one line. Lines filed with another employer are not counted and not shown.'),
         ('Not shown', 'Why anyone gave or acted; what was said at any meeting or at the interview. A gift is not a vote; a joint fundraising committee shares what it receives; '
          'a lobbying report names a bill, not a position. These cards draw on the project’s cards for each of the four committees, built the same day, read but not changed.')]
    body = '<div class="box">' + ''.join(f'<div class="src"><b>{esc(a)}.</b> {b}</div>' for a, b in s) + '</div>'
    return pagehtml(15, 'Sources', head, body), head

def main():
    fns = (card1, card2, card3, card4, card5, card6, card7, card8, card9, card_nrsc, card10, card11, card12, card13, card14, card15)
    assert len(fns) == N
    jobs, text = [], []
    for i, fn in enumerate(fns, 1):
        CUR['idx'] = i; h, head = fn()
        p = OUT / f'all-{i}.html'; p.write_text(h)
        vis = re.sub(r'<style>.*?</style>', '', h, flags=re.S); vis = re.sub(r'<[^>]+>', ' ', vis); vis = html.unescape(re.sub(r'\s+', ' ', vis)).strip()
        hd = html.unescape(re.sub(r'<[^>]+>', '', head))
        text.append((i, hd, vis)); jobs.append({'html': str(p), 'png': str(OUT / f'all-{i}.png'), 'width': 430, 'height': None, 'scale': 3})
    (OUT / 'jobs.json').write_text(json.dumps(jobs, indent=1))
    for name, hdr, rows in (('cards_text.tsv', ['card', 'headline', 'text'], text), ('card_numbers.tsv', ['card', 'part', 'printed', 'kind', 'ref', 'fmt'], NUMS),
                            ('dots.tsv', ['member', 'seq', 'date', 'usd', 'shape'], DOTS), ('givers_shown.tsv', ['card', 'person_key', 'name'], GSHOWN), ('bars.tsv', ['member', 'kind', 'usd'], BARS)):
        with open(OUT / name, 'w', newline='') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(hdr); w.writerows(rows)
    for i, head, _ in text: print(i, head)
if __name__ == '__main__':
    main()
