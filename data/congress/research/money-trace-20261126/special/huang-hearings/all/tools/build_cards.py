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
_spec = [HERE / 'tools' / 'build_tables.py'] + sorted((HERE / 'tools').glob('spec_*.tsv'))
_stale = [x.name for x in _spec if x.stat().st_mtime > (T / 'facts.tsv').stat().st_mtime]
assert not _stale, f'tables older than {_stale}: run tools/build_tables.py first'   # rounds 6 and 7 built cards from stale tables twice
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
.cm{display:grid;grid-template-columns:54px 1fr 1fr;gap:0 5px;padding:4px 0;border-bottom:1px solid #EEEBE2;align-items:start}
.cm .c{font-size:8.4px;font-weight:700;color:#4A4843;line-height:1.25;padding-top:2px}
.cm .p .nm{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:13px;line-height:1.15}
.cm .p .po{font-size:8.8px;color:#77736A;margin-top:1px}
.cm .p .v{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:18px;letter-spacing:-0.5px;margin-top:3px;line-height:1}
.cm .p .r{font-size:8.3px;color:#4A4843;margin-top:2px;line-height:1.3;letter-spacing:-0.25px}
.cm .p.z .v{color:#77736A}
.callout{margin-top:10px;border:1px solid #141413;border-radius:8px;padding:7px 10px;background:#FFFFFF}
.callout .t{font-size:8.6px;letter-spacing:1.1px;text-transform:uppercase;font-weight:700;color:#141413}
.callout .x{font-size:10.4px;line-height:1.32;margin-top:3px}
.key{list-style:none;margin:4px 13px 2px;padding:0}
.key li{display:grid;grid-template-columns:0 74px 1fr;gap:0 6px;align-items:baseline;font-size:9.4px;line-height:1.15;padding:0;border-top:1px solid #EEEBE2}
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
.feed.t5 li{padding:4px 0}
.feed .d{font-weight:700;color:#4A4843;font-size:9.6px}
.feed .tg{display:inline-block;font-size:7.6px;letter-spacing:0.8px;font-weight:700;color:#77736A;text-transform:uppercase;margin-right:5px}
.src{font-size:9.8px;line-height:1.42;color:#4A4843;padding:5px 0;border-top:1px solid #EEEBE2}
.src b{color:#141413}
.rgk{display:flex;flex-wrap:wrap;gap:2px 10px;margin:4px 13px 0;font-size:9.2px;color:#4A4843}
.note{font-size:9.8px;line-height:1.42;color:#4A4843;margin-top:6px}
.note.in{margin:6px 13px 0}
.pp p{font-size:10.6px;line-height:1.4;color:#141413;margin:0 0 5px}
table.t.tight td{padding:3px 2px}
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
DOTS = []; BARS = []; PACM = []; NVB = []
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
REPO_LINE = 'Records, checks and every correction: github.com/kevinnbass/huang-hearings-eight-leaders'
N = 17
def qtext(qid):
    """A quotation as printed: its words, closed with an ellipsis where the source sentence goes on (quotes.tsv cut = yes)."""
    q = {r['qid']: r for r in rd('quotes.tsv')}[qid]; t = q['text'].rstrip(',')
    t = t.rstrip('.') + ' …' if q['cut'] == 'yes' else t
    return esc(('… ' + t) if q.get('cut_before') == 'yes' else t)
def foot():
    return ('<b>A person’s gift is that person’s own money; employer as filed. A record shows dates, not a motive. A gift is not a vote. '
            'A lobbying report names a bill, not a position.</b><br>'
            'Sources: FEC filings on file Nov. 26, 2026; lobbying filings; bill records; committee letters, releases, notices; '
            f'members’ posts on X. Built {BUILT}. {REPO_LINE}')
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
    if kind == 'diamond': return f'<path d="M{x:.1f},{y - r:.1f} L{x + r:.1f},{y:.1f} L{x:.1f},{y + r:.1f} L{x - r:.1f},{y:.1f} Z" fill="#FFFFFF" stroke="{col}" stroke-width="1.4"/>'
    if kind == 'square': return f'<rect x="{x - r:.1f}" y="{y - r:.1f}" width="{2 * r:.1f}" height="{2 * r:.1f}" fill="{col}" stroke="{col}" stroke-width="0.6"/>'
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
NVEMP = 'people who list Nvidia as their employer'
def under200():
    """v9: the one wording of the small-gift limit, the same sentence in all five sets (FEC pages saved this round: tables/small_gift_rule.tsv)."""
    t = F['small_gift_sentence']; a, b = t.split('$200', 1); assert t.count('$200') == 1
    return esc(a) + lit('$200', 'FEC itemisation threshold (11 CFR 104.3(a)(4)(i); tables/small_gift_rule.tsv)') + esc(b)
def nvusd(k):
    """v8: a member's Nvidia-employer dollars as printed: whole dollars, cents where the total has them (Scott $82.95, Warren $709.50)."""
    v = F['nv_' + k + '_usd']; return fv('nv_' + k + '_usd', 'usd2' if abs(v - round(v)) > .001 else 'usd')
ORD = {6: 'sixth', 7: 'seventh', 8: 'eighth'}

# 1 ------------------------------------------------------------------ lead
def card1():
    start(1)
    head = (f'{fv("with_money_n", "Word")} of the {fv("leaders_n", "word")} leaders of the committees Huang faces on Dec. 1 and 3 have received '
            f'{fv("all_usd", "usd")} since {fv("first_year", "str")} from {EMP}, Warren none; from people who list Nvidia, {fv("nv_all_usd", "usd")}')
    part('body')
    def person(k):
        m = MEM[k]
        if float(m['counted_usd']) == 0:
            r = f'one of {fv("senate_zero", "int")} senators with none'; z = ' z'
        else:
            r = f'#{cell("members.tsv", {"key": k}, "rank", "int")}{" (tied)" if m["rank_tied"] else ""} of {cell("members.tsv", {"key": k}, "rank_of", "int")} {"House members" if m["chamber"] == "H" else "senators"} · {fv(k + "_people", "int")} people'
            z = ''
        return (f'<div class="p{z}"><div class="nm">{esc(m["name"])}</div><div class="po">{esc(postw(k).capitalize())} · {lit(m["party"], "party")}-{esc(m["state"])}</div>'
                f'<div class="v">{fv(k + "_counted_usd", "usd")}</div><div class="r" style="letter-spacing:-0.35px">{r}</div><div class="r nv">From people listing Nvidia: <b>{nvusd(k)}</b></div></div>')
    rows = '<div class="grp">Dec. 1 · closed-door transcribed interview · House</div>'
    for c, a, b in CM:
        if c == 'Banking': rows += '<div class="grp">Dec. 3 · Senate Banking Committee hearing · open session</div>'
        rows += f'<div class="cm"><div class="c">{esc(CMFULL[c])}</div>{person(a)}{person(b)}</div>'
    q = {r['qid']: r for r in rd('quotes.tsv')}
    call = ('<div class="callout"><div class="t">What Huang faces</div>'
            f'<div class="x"><b>Dec. 1:</b> the three House chairs asked him on Nov. 12 to appear for “{qtext("L1")}.” On Nov. 23 they said he had confirmed. '
            f'Meeks’s office says “{qtext("L5")}.” No saved page says whether the Intelligence and China committees’ ranking members take part. '
            f'<b>Dec. 3:</b> the Senate Banking Committee’s notice says it “{qtext("L2")}”; “{qtext("L3")}”, the only witness it lists.</div>'
            f'<div class="x"><b>Huang at Nvidia:</b> by its Form {lit("8", "SEC form name 8-K")}-K reports to the SEC, its board accepted his resignation as president, chief executive and director on '
            f'{cell("records.tsv", {"rid": "R7"}, "date", "dlong")}, and reinstated him on {cell("records.tsv", {"rid": "R8"}, "date", "dlong")}.</div></div>')
    assert F['occ_only_members'] == 'mast' and F['givers_emp_field_n'] == F['people_n']
    pts = (f'<p class="note" style="font-size:10.2px;line-height:1.38;color:#141413">{fv("gifts_n", "int")} gifts from {fv("people_n", "int")} people, counted as for every member of Congress. '
           f'By the same count, {NVEMP} gave the eight {fv("nv_all_usd", "usd")} from {fv("nv_people_n", "int")} people, {fv("nv_khanna_usd", "usd")} of it to Khanna (card 12). '
           f'Since {fv("lob_from_year", "int")}, lobbyists at firms registered for Nvidia, and those firms’ PACs, gave {fv("lob_nvidia_n", "word")} of the eight {fv("lob_nvidia_all_usd", "usd")}; '
           f'at Anthropic’s firms, {fv("lob_anthropic_n", "word")} received {fv("lob_anthropic_all_usd", "usd")} (card 13; by the lobbyists’ own reports alone, {fv("lob_nvidia_all_own_usd", "usd")} and {fv("lob_anthropic_all_own_usd", "usd")}). '
           f'<span style="font-size:9.4px;color:#4A4843">{under200()} ' 
           f'As filed: on {fv("occ_only_lines", "word")} lines, all to Mast, his committee filed Anthropic in the occupation field. Chair: the leader, from the majority party. '
           f'Ranking member: the senior member of the minority party. The China committee is the House Select Committee on the Chinese Communist Party.</span></p>')
    return pagehtml(1, 'Huang before Congress, Dec. 1 and 3 · four committees', head, rows + call + pts), head

# 2 ------------------------------------------------------------------ dot timeline, eight lanes
def card2():
    start(2)
    head = (f'More than half of the {fv("all_usd", "usd")} is dated on {fv("bunch_days", "word")} days in {fv("months_span", "int")} months')   # v11 (r6 s7): no intensifier
    part('body')
    g = rd('gifts.tsv'); lm = rd('landmarks.tsv'); reps = rd('reports.tsv'); roles = rd('bill_roles.tsv'); posts = rd('posts_huang.tsv'); bills = rd('bills.tsv')
    named = {b['family'] for b in bills if int(b['anthropic_reports']) > 0}
    d0, d1 = date(2025, 2, 15), date(2026, 12, 20)
    W, Lm, R = 404, 60, 8; pw = W - Lm - R
    def X(ds): d = date.fromisoformat(ds) if isinstance(ds, str) else ds; return Lm + pw * (d - d0).days / (d1 - d0).days
    svg = []; y0 = 22
    order = ['mast', 'meeks', 'crawford', 'himes', 'moolenaar', 'khanna', 'scott', 'warren']
    mxs = 6.9 * pw / (d1 - d0).days         # under 7 days from its date by the axis scale; v10 (r5 n5): measured against the month lines two dots read just over 7, so the note says “about a week” (a tighter cap overflowed the card)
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
        LH = 22
        while (pl := plan(k, LH)) is None: LH += 1
        LHS[k], PLAN[k] = LH, pl
    lane_y = {}; y = y0
    for i, k in enumerate(order):
        if i in (0, 6): y += 12
        lane_y[k] = y + LHS[k] / 2; y += LHS[k]
    yH = y + 14; yA = yH + 24; yP = yA + 24; yB = yP + 12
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
        yc = lane_y[k]; m = MEM[k]; LH = LHS[k]   # v7: the lane's own height before its rule is drawn (v6 drew it with the previous lane's)
        svg.append(f'<text x="{Lm - 5}" y="{yc + 1:.1f}" font-size="9.4" font-weight="700" text-anchor="end" fill="{INK}">{esc(m["short"])}</text>')
        svg.append(f'<text x="{Lm - 5}" y="{yc + 10:.1f}" font-size="7.4" text-anchor="end" fill="{MUT}">{fv(k + "_counted_usd", "usd")}</text>')
        svg.append(f'<line data-rule="{k}" data-top="{yc - LH / 2:.1f}" x1="{Lm}" x2="{W - R}" y1="{yc + LH / 2:.1f}" y2="{yc + LH / 2:.1f}" stroke="#EEEBE2"/>')
        LH = LHS[k]
        for r, x, dy, rad in PLAN[k]:
            yy = yc + dy; joint = r['joint'] == '1'; reat = r['reattributed'] == 'yes'
            shp = 'reattr' if reat else ('ring' if joint else 'dot')
            svg.append(f'<g data-member="{k}" data-usd="{r["usd"]}" data-seq="{r["seq"]}" data-date="{r["date"]}" data-x="{x:.2f}" data-axis="main"'
                       + (f' data-reattr="{r["filing_file"]}:{r["filing_tran"]}"' if reat else '') + f'>{mark({"reattr": "diamond", "ring": "ring", "dot": "circle"}[shp], x, yy, rad, ACC)}</g>')
            DOTS.append((k, r['seq'], r['date'], r['usd'], shp))
        for b in roles:
            if b['member'] == k and b['family'] in named:
                svg.append(f'<g data-lane="{k}" data-date="{b["date"]}" data-x="{X(b["date"]):.2f}" data-axis="main">' + mark('tri', X(b['date']), yc + LH / 2 - 5, 3.3, NAVY, hollow=b['role'] == 'cosponsor') + '</g>')
        for p in posts:
            if p['member'] == k:
                svg.append(f'<g data-lane="{k}" data-date="{p["date"]}" data-x="{X(p["date"]):.2f}" data-axis="main">' + mark('tick', X(p['date']), yc - LH / 2 + 7, 5 if p['is_repost'] == 'no' else 3, INK if p['is_repost'] == 'no' else MUT2, ) + '</g>')
        own, rep = F['posts_own_' + k], F['posts_' + k] - F['posts_own_' + k]
        if own or rep:   # the count beside the post ticks (audit F12: the ticks alone crowd on a phone)
            svg.append(f'<text data-posts="{k}" x="{X("2026-11-27") + 2:.1f}" y="{yc - LH / 2 + 10:.1f}" font-size="7.4" font-weight="700" fill="{INK}">{lit(str(own), "posts_huang.tsv own count") if own else ""}'
                       + (f'<tspan font-weight="400" fill="{MUT2}">+{lit(str(rep), "posts_huang.tsv repost count")}</tspan>' if rep else '') + '</text>')
    if not any(r['member'] == 'warren' for r in g):
        svg.append(f'<text x="{X("2025-03-01"):.1f}" y="{lane_y["warren"] + 2:.1f}" font-size="8.4" fill="{MUT}">no gifts counted</text>')
    # shared rows: the Huang row's November marks drawn in a detail strip below the axis (they fall within five weeks)
    D0, D1 = date(2026, 10, 27), date(2026, 12, 6)
    svg.append(f'<line x1="{Lm}" x2="{W - R}" y1="{yH - 9}" y2="{yH - 9}" stroke="#C9C3B5"/>')
    svg.append(f'<text x="{Lm - 5}" y="{yH + 3}" font-size="8.4" text-anchor="end" fill="{MUT}">Huang</text>')
    svg.append(f'<text x="{Lm - 5}" y="{yA + 3}" font-size="8.4" text-anchor="end" fill="{MUT}">Anthropic</text>')
    svg.append(f'<text x="{Lm - 5}" y="{yP + 3}" font-size="8.4" text-anchor="end" fill="{MUT}">its PAC</text>')
    pg = sorted(rd('pac_gifts.tsv'), key=lambda r: (r['sent'], KEYS.index(r['member']))); prev = None; j = 0
    for r in pg:
        j = j + 1 if prev and (date.fromisoformat(r['sent']) - date.fromisoformat(prev)).days <= 10 else 0; prev = r['sent']; side = 1.0 + 2.7 * math.sqrt(float(r['usd']) / 20000); hs_ = side * 0.8862   # a square of half-side 0.8862 r has the area of a dot of radius r
        svg.append(f'<g data-pac="{r["member"]}" data-usd="{r["usd"]}" data-date="{r["sent"]}" data-x="{X(r["sent"]):.2f}" data-axis="main">{mark("square", X(r["sent"]), yP - j * 4.6, hs_, ACC)}</g>')
        PACM.append((r['member'], r['sent'], r['usd']))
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
    legend = (f'<div class="rgk"><span>{icon("circle", ACC)} gift, sized by dollars</span><span>{icon("ring", ACC)} gift to a joint fundraising committee (one committee that raises for several)</span><span>{icon("diamond", ACC, 3.6)} gift reattributed from a spouse’s earlier gift</span>'
              f'<span>{icon("square", ACC, 3.2)} gift from Anthropic’s own PAC (political action committee; card 11)</span>'
              f'<span>{icon("tri", NAVY)} sponsors / {icon("tri", NAVY, hollow=True)} cosponsors a bill an Anthropic report names</span>'
              f'<span>{icon("tick", INK)} post on Huang or Nvidia, Oct. 27 to Nov. 26 (grey: repost; counts own +reposts)</span>'
              f'<span>{icon("doc", ACCD)} Anthropic lobbying report naming one of their bills</span>'
              f'<span>{icon("star", ACCD)} Anthropic before the committees</span><span>{icon("plus", NAVY)} letter or statement</span>'
              f'<span>{icon("down", NAVY)} Huang’s appearances</span><span>{icon("flag", NAVY)} election</span></div>')
    kl = '<ul class="key">'
    for no, r, sh in sorted(key, key=lambda x: x[1]['date']):
        kl += (f'<li><span class="no"></span><span class="dt">{cell("landmarks.tsv", {"lid": r["lid"]}, "date", "dlong")}</span>'
               f'<span>{icon(sh, NAVY if r["row"] == "huang" else ACCD, 4)} {esc(r["label"])}</span></li>')
    pf = sorted(rd('pac_gifts.tsv'), key=lambda r: r['sent'])
    assert [r['member'] for r in pf] == ['meeks', 'mast', 'crawford', 'himes']
    kl += '</ul>'
    first = min(r['posted'] for r in reps); last = max(r['posted'] for r in reps)
    note = (f'<p class="note in">{fv("reports_n", "int")} lobbying reports filed for Anthropic name a bill one of the eight backs, '
            f'{_reg(dlong(first), "cell", "reports.tsv :: first :: posted", "dlong")} to {_reg(dlong(last), "cell", "reports.tsv :: last :: posted", "dlong")}; one mark each. '
            f'Gifts are dated as the receiving committee reported them; one {fv("conduit_usd", "usd")} gift is dated by ActBlue’s report, because the campaign did not list it on its own reports. '
            f'One day holds {fv("topday_share_crawford", "pct0")} of the dollars to Crawford’s committees; one, {fv("topday_share_scott", "pct0")} of those to Scott’s. '
            f'Crowded days are spread up and down; a dot may sit up to about a week from its date; dates show order, not cause.</p>')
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
    NB = {r['family']: int(r['nvidia_reports']) for r in rd('nvidia_bill_reports.tsv')}; AB = {r['family']: int(r['anthropic_reports']) for r in rd('bills.tsv')}
    assert [f for f in ('AI OVERWATCH Act', 'Chip Security Act') if NB[f] and AB[f]] == ['AI OVERWATCH Act', 'Chip Security Act'] and AB['MATCH Act'] and not NB['MATCH Act'] and NB['Remote Access Security Act'] and not AB['Remote Access Security Act']
    head = (f'On Nov. 12 the House chairs named {fv("nov12_n", "word")} chip bills Congress “must immediately pass”; Anthropic’s lobbying reports name '
            f'{fv("nov12_named_n", "word")} of them and Nvidia’s {fv("nv_nov12_named_n", "word")}, {fv("nov12_both_named_n", "word")} named by both; {fv("nov12_backers_any_n", "word")} of the eight leaders back at least one')
    assert F['nov12_backers_any_n'] == F['nov12_backers_n']
    part('body')
    q = {r['qid']: r for r in rd('quotes.tsv')}
    rows = ''
    for b in rd('bills.tsv'):
        if b['in_nov12_list'] != 'yes': continue
        w = {'family': b['family']}
        nums = ' / '.join(x for x in (b['house'], b['senate']) if x)
        a = cell('bills.tsv', w, 'anthropic_reports', 'int')
        sub = (f'{cell("bills.tsv", w, "in_house", "int")} its own, {cell("bills.tsv", w, "outside", "int")} by firms' if int(b['anthropic_reports']) else 'none on file')
        nv = cell('nvidia_bill_reports.tsv', w, 'nvidia_reports', 'int')
        nsub = (f'{cell("nvidia_bill_reports.tsv", w, "nvidia_in_house", "int")} its own, {cell("nvidia_bill_reports.tsv", w, "nvidia_outside", "int")} by firms' if int(nv) else 'none on file')
        rows += (f'<tr><td><span class="bn">{esc(b["family"])}</span><span class="sub">{esc(nums)} · {esc(b["plain"])}</span></td>'
                 f'<td style="text-align:left;font-weight:400">{rolecell(b)}</td><td class="n">{a}<span class="sub" style="font-weight:400">{sub}</span></td>'
                 f'<td class="n">{nv}<span class="sub" style="font-weight:400">{nsub}</span></td></tr>')
    table = (f'<div class="box"><div class="sec">The four bills, who among the eight backs each, and the reports that name it</div>'
             f'<table class="t"><tr><th style="width:112px">Bill</th><th style="text-align:left">Of the eight</th><th style="width:66px;text-align:right">Anthropic reports</th><th style="width:66px;text-align:right">Nvidia reports</th></tr>{rows}</table>'
             f'<p class="note">Lobbying reports filed for each company, by itself or a firm it hired. A report is counted when it names the bill or its version in the other chamber, once, in its latest version. '
             f'Reports through the third quarter of 2026 (Anthropic’s last filed {fv("q3_last_posted", "dlong")}; Nvidia’s from the Senate’s lists saved Nov. 30, 2026).</p></div>')
    qq = (f'<div class="box"><div class="q">“{qtext("B1")}.”<span class="w">Mast, Crawford and Moolenaar, {cell("quotes.tsv", {"qid": "B1"}, "date", "dlong")}, release on their second request to Huang (NDAA: the annual defense bill)</span></div>'
          f'<div class="q d">“{qtext("B2")}”<span class="w">Sarah Heck of Anthropic, on X, {cell("quotes.tsv", {"qid": "B2"}, "date", "dlong")}: three of the four the chairs named</span></div>'
          f'<p class="note">A lobbying report names a bill. It does not say which office was contacted or what position was taken. Himes and Scott back none of the four.</p></div>')
    return pagehtml(3, 'The chip bills', head, table + qq), head

def gain_apart():
    """The one basis for reports naming the GAIN AI Act without a bill number (tables/gain_nonum.tsv), worded the same wherever it appears."""
    g = rd('gain_nonum.tsv'); assert len(g) == int([b for b in rd('bills.tsv') if b['family'] == 'GAIN AI Act'][0]['reports_without_number']) == 2
    assert sorted((r['year'], r['quarter']) for r in rd('nvidia_gain_nonum.tsv')) == [('2025', 'Q3'), ('2025', 'Q4')] and all(r['registrant'] == 'NVIDIA CORPORATION' for r in rd('nvidia_gain_nonum.tsv'))
    a = [r for r in g if r['class'] == 'in-house'][0]; b = [r for r in g if r['class'] == 'outside'][0]
    def per(r): return f'{MON[int(r["period_from"][5:7]) - 1]}–{MON[int(r["period_to"][5:7]) - 1]} {lit(r["year"], "gain_nonum.tsv year")}'
    return (f'Counted by number only. Listed apart, not counted: {cell("bills.tsv", {"family": "GAIN AI Act"}, "reports_without_number", "word")} reports '
            f'name the GAIN AI Act without a bill number: Anthropic’s own report for {per(a)}, which names it as Senate amendment {lit("3505", "S.Amdt. 3505, gain_nonum.tsv words_as_filed")} to S. 2296, '
            f'and Aquia Group’s for {per(b)}, by name. On Nvidia’s side, {fv("nv_gain_nonum_n", "word")} of its own reports, for July–Sept. and Oct.–Dec. 2025, name Senate amendment {lit("3505", "S.Amdt. 3505, nvidia_gain_nonum.tsv how_named")} without the act’s name; listed apart too.')
def chip_unnamed():
    """v11 (B1): the chip-export bills these leaders back that no Anthropic report names, from the chip-bill measurement's leaders.tsv (tables/chip_bills_unnamed.tsv)."""
    # v11: grouped by leader (height); every bill, backer and role from the table, Nvidia's report count where it is not zero
    rows_ = rd('chip_bills_unnamed.tsv'); assert len(rows_) == F['chip_unnamed_n'] == 8
    def nm(r):
        if r['family'].startswith('S.Res.'):
            return 'S.Res. ' + lit('598', 'S.Res. 598, chip_bills_unnamed.tsv bills (chip-bills-gap leaders.tsv)') + ' on chip exports to the UAE'
        nv = f' ({cell("chip_bills_unnamed.tsv", {"family": r["family"]}, "nvidia_reports", "int")} Nvidia reports, the only one Nvidia names)' if int(r['nvidia_reports']) else ''
        return 'the ' + esc(r['family']) + nv
    def lst(xs): return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]
    parts = []
    for k in KEYS:
        sp_ = [r for r in rows_ if k in r['sponsors'].split(',')]; co_ = [r for r in rows_ if k in r['cosponsors'].split(',')]
        if not (sp_ or co_): continue
        def nmw(r, k=k): return nm(r)
        t_ = []
        if sp_: t_.append('sponsors ' + lst([nmw(r) for r in sp_]))
        if co_: t_.append('cosponsors ' + lst([nmw(r) for r in co_]))
        parts.append(esc(MEM[k]['short']) + ' ' + ' and '.join(t_))
    return 'Chip-export bills they back that no Anthropic report names: ' + '; '.join(parts) + '.'
# 4 ------------------------------------------------------------------ every bill the reports name, by member
SHORT = {'mast': 'Mast', 'meeks': 'Meeks', 'crawford': 'Craw-ford', 'himes': 'Himes', 'moolenaar': 'Moo-lenaar', 'khanna': 'Khan-na', 'scott': 'Scott', 'warren': 'War-ren'}
def card4():
    start(4)
    # v12 (r7 s4): the headline makes its bills point only; both members' money is in the table's money rows, Warren's $0 also on card 1's headline
    head = (f'Anthropic’s lobbying reports name {fv("bills_n", "word")} bills these leaders sponsor or cosponsor, Nvidia’s {fv("nv_of_seven_n", "word")} of them; Moolenaar and Warren are on {fv("bills_max", "word")} each')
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
            mk += f'<td class="mk">{icon("tri", NAVY, 4) if v.startswith("sponsor") else (icon("tri", NAVY, 4, hollow=True) if v else "")}</td>'
        nv = cell('nvidia_bill_reports.tsv', w, 'nvidia_reports', 'int')
        rows += (f'<tr><td style="font-size:9.2px;line-height:1.2"><span class="bn">{esc(b["family"])}</span><span class="sub" style="font-size:8.2px">{esc(nums)}</span></td>'
                 f'<td class="n">{cell("bills.tsv", w, "anthropic_reports", "int")}</td><td class="n" style="{"color:#77736A;font-weight:400" if nv == "0" else ""}">{nv}</td>{mk}</tr>')
    tot = ''.join(f'<td class="mk">{fv("bills_" + k, "int")}</td>' for k in KEYS)
    rows += f'<tr class="tot"><td>Bills, of the {fv("bills_n", "int")}</td><td></td><td></td>{tot}</tr>'
    money = ''.join(f'<td class="mk" style="font-size:7px;font-weight:600;color:#4A4843">{_reg(FMT2["klab"](F[k + "_counted_usd"]) if F[k + "_counted_usd"] else "$0", "fact", k + "_counted_usd", "klab" if F[k + "_counted_usd"] else "usd")}</td>' for k in KEYS)
    rows += f'<tr><td style="font-size:8.8px;color:#77736A">From people listing Anthropic</td><td></td><td></td>{money}</tr>'
    def nvk(k):
        v = F['nv_' + k + '_usd']
        return _reg(FMT2['klab'](v), 'fact', 'nv_' + k + '_usd', 'klab') if v >= 1000 else (fv('nv_' + k + '_usd', 'usd') if v else lit('$0', 'nv_' + k + '_usd is 0 (nvidia_by_member.tsv)'))
    nmoney = ''.join(f'<td class="mk" style="font-size:7px;font-weight:600;color:#4A4843">{nvk(k)}</td>' for k in KEYS)
    rows += f'<tr><td style="font-size:8.8px;color:#77736A">From people listing Nvidia</td><td></td><td></td>{nmoney}</tr>'
    gain = [b for b in rd('bills.tsv') if b['family'] == 'GAIN AI Act'][0]
    # v12 (r7 s5): the report-count columns say they are counts of reports
    table = (f'<div class="box"><table class="t fx"><tr><th rowspan="2">Bill</th><th colspan="2" style="text-align:center;width:70px;border-bottom:none;padding-bottom:0">Reports:</th>'
             + ths.replace('<th class="mk">', '<th class="mk" rowspan="2">') + f'</tr><tr><th style="text-align:right">Anthro-<br>pic</th><th style="text-align:right">Nvidia</th></tr>{rows}</table>'
             f'<div class="rgk" style="margin:6px 0 0"><span>{icon("tri", NAVY, 4)} sponsor</span><span>{icon("tri", NAVY, 4, hollow=True)} cosponsor</span>'
             f'<span>$k: thousands, rounded; under {lit("$1,000", "label rule threshold")}, dollars</span></div>'
             f'<p class="note">Anthropic, Nvidia: reports for each company, by itself or a firm it hired, naming the bill or its other-chamber version, through Sept. 2026 (Anthropic’s last filed {fv("q3_last_posted", "dlong")}); each counted once. '
             f'{gain_apart()} '
             f'{chip_unnamed()} '
             f'Plain words: the Ratepayer Protection Act concerns the costs of grid upgrades for large-load customers; the BLADE Act, '
             f'foreign adversaries extracting features of U.S. AI models. Money rows and bills sit side by side; neither is said to explain the other.</p></div>')
    return pagehtml(4, 'Every bill the reports name', head, table), head

# 5 ------------------------------------------------------------------ Anthropic before them
def card5():
    start(5)
    assert F['acts_context_member'] == 'scott' and F['acts_context_n'] == 1 and F['written_to_warren'] == 1
    head = (f'Before Huang’s appearances, {fv("acts_n", "word")} of the eight had met, questioned, written to or spoken about Anthropic (Scott by the committee’s account); '
            f'Warren {fv("acts_warren", "word")} times, and Anthropic wrote to her')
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
    body = (f'<div class="box"><ul class="feed t5">{items}</ul>'
            '<p class="note">A meeting or a letter is a record of contact, not of what was said or agreed; '
            'Meeks’s Sept. 18 letter, to the administration, cites Anthropic’s researchers: a mention, not a contact, which the headline’s “spoken about” covers. '
            f'Scott is counted by the committee’s account and the transcript: the release says he led the hearing; the automatic transcript has no speaker labels, but the witness’s words above, at {fv("scott_led_ts", "str")}, name him. '
            'Crawford: no record of contact with Anthropic is among the pages saved for these cards. (Not counted: a '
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
             f'<p class="note">Names, occupations and employers as the committees filed them with the FEC; one person is one name across committees. '
             f'Rows ordered by dollars to the eight. Warren received from none of them. Counted the same way, none of the {fv("nv_people_n", "int")} {NVEMP} gave to more than one of the eight (card 12). '
             f'{fv("es_anthropic_lines", "Word")} gift lines whose filings differ: Meeks’s campaign files {esc(F["es_anthropic_giver"])}’s {fv("es_anthropic_lines", "word")} {fv("es_anthropic_line_usd", "usd")} lines of {fv("es_anthropic_date", "dlong")} '
             f'with employer Anthropic PBC; ActBlue, the platform the {fv("es_anthropic_usd", "usd")} came through, files it as one line with employer {esc(F["es_anthropic_other"])}. '
             f'Both lines are in Meeks’s {fv("meeks_counted_usd", "usd")}: a gift counts for a company when either filing names it, the rule for every member, and for Nvidia too (card 12).</p></div>')
    assert F['nv_multi_n'] == 0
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
    assert F['nv_khanna_people'] > F['khanna_givers_n']
    head = (f'More people who list Anthropic gave to Khanna, {fv("khanna_givers_n", "word")}, than to any other of the eight; {fv("khanna_only_n", "word")} of them gave to none of the others. '
            f'Counted the same way, {fv("nv_khanna_people", "int")} who list Nvidia gave to him')
    part('body')
    gv = [r for r in rd('givers.tsv') if float(r['to_khanna']) > 0]
    big = [r for r in gv if float(r['to_khanna']) >= 300]; small = [r for r in gv if float(r['to_khanna']) < 300]
    rows = single_rows(big, member_col=False)
    rows += (f'<tr class="tot"><td>{lit(str(len(small)), "givers to Khanna under $300 (folded)")} more, each under {lit("$300", "fold threshold")}</td><td></td>'
             f'<td class="n">{lit(FMT2["usd"](sum(float(r["to_khanna"]) for r in small)), "sum of to_khanna under $300")}</td></tr>')
    rows += f'<tr class="tot"><td>All to Khanna</td><td></td><td class="n">{fv("khanna_counted_usd", "usd")}</td></tr>'
    table = (f'<div class="box"><table class="t fx"><tr><th>Giver · occupation · employer, as filed</th><th style="width:84px">Also gave to</th><th style="text-align:right;width:56px">To Khanna</th></tr>{rows}</table>'
             f'<p class="note">All to his campaign committee, Ro for Congress. Givers under {lit("$300", "fold threshold")} are folded into one line. Names, occupations and employers as filed. '
             f'Nvidia: card 12. '
             f'Abdul Rahman Jandali’s $7,000 is two lines of {lit("$3,500", "each Jandali line, filing 2025567")} on Aug. 19, 2026; the second carries the memo “{qtext("J1")}”. It is counted as filed: no refund or '
             f'reattribution of his is on file through Khanna’s pre-general report (Oct. 1 to {lit("14", "pre-general report period end, filing 2036910 header")}, 2026); his next report, public from Dec. {lit("3", "post-general report public from Dec. 3-4, 2026")}–{lit("4", "post-general report public from Dec. 3-4, 2026")}, 2026, may change it.</p>'
             f'<p class="note"><b>A reattributed gift.</b> {esc(reat_name())}’s {fv("reattr_usd", "usd")} is two lines of {fv("reattr_half_usd", "usd")} (primary and general) dated {fv("reattr_date", "dlong")} on Khanna’s report for '
             f'{fv("reattr_period_from", "dlong")} to {fv("reattr_period_to", "dlong")} (FEC filing {fv("reattr_filing", "str")}): her spouse’s gift of {fv("reattr_from_date", "dlong")}, filed with another employer, '
             f'was reattributed to her, filed with employer Anthropic. A reattributed gift is counted for the person the committee’s report names (FEC rules treat it as that person’s contribution); '
             f'the spouse’s original line is not counted. The two lines are the diamonds on card 2. '
             f'One {fv("conduit_usd", "usd")} gift is dated by ActBlue’s report, because the campaign did not list it on its own reports.</p></div>')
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
             f'(“ANTRHOPIC”). Not counted: two lines under the name of Tao Lin (card 6), to Crawford’s campaign on {fv("oe_date", "dlong")}, {fv("oe_a_usd", "usd")} and {fv("oe_b_usd", "usd")}, '
             f'filed with employer {fv("oe_employer", "str")} and occupation {fv("oe_occupation", "str")}. '
             f'Counted the same way, {fv("nv_scott_people", "word")} people who list Nvidia gave to Scott only ({nvusd("scott")}) and {fv("nv_warren_people", "word")} to Warren only ({nvusd("warren")}) (card 12).</p></div>')
    return pagehtml(8, 'Who gave · one leader each', head, table), head

# 7 ------------------------------------------------------------------ where it ended up
OTHER = 'background:repeating-linear-gradient(45deg,#4A4843 0 1px,#FFFFFF 1px 3px)'
WSTY = {'own_campaign': SOLID, 'own_lpac': HATCH, 'own_share_unplaced': DOTF, 'party_doc': LIGHT, 'other_doc': OTHER, 'in_no_report': OPEN}
assert len(set(WSTY.values())) == len(WSTY)   # one fill, one meaning
WLAB = {'own_campaign': 'the member’s own campaign', 'own_lpac': 'the member’s leadership PAC (a second political committee)', 'own_share_unplaced': 'the member’s own campaign and leadership PAC, through the member’s joint fundraising committee (not split between them)',
        'party_doc': 'a party committee, through Mast’s joint fundraising committee', 'other_doc': 'other committees',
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
    note = (f'<p class="note">A joint fundraising committee raises money for several committees at once and passes on each one’s share. '
            f'The two here: Crawford’s joint fundraising committee ({cell("members.tsv", {"key": "crawford"}, "in_no_report", "usd")}) and Scott’s '
            f'({cell("members.tsv", {"key": "scott"}, "in_no_report", "usd")}). Each gift is followed to the committees that received it, by their own reports on file Nov. 26, 2026; '
            f'what a joint fundraising committee passed on to the member’s own committees is shown as one piece. Reports due Dec. 3 may show more. Anthropic’s PAC is not in these totals (card 11). '
            f'Of the {fv("nv_all_usd", "usd")} from people who list Nvidia, none went to a joint fundraising committee; all went to the members’ campaigns (card 12).</p>'
            f'<p class="note"><b>Followed one step further</b>, by what the reports of Mast’s and Meeks’s joint fundraising committees show they passed on: '
            f'Mast’s campaign {cell("hfac_where_ended.tsv", {"member": "mast", "recipient_kind": "his campaign"}, "usd", "usd")}, his leadership PAC (Valor PAC) '
            f'{cell("hfac_where_ended.tsv", {"member": "mast", "recipient_kind": "his leadership PAC"}, "usd", "usd")}, the House Republicans’ party committee (NRCC) '
            f'{cell("hfac_where_ended.tsv", {"member": "mast", "recipient_kind": "party committee"}, "usd", "usd")} (worked out from the shares; no single report line shows it); Meeks’s campaign '
            f'{cell("hfac_where_ended.tsv", {"member": "meeks", "recipient_kind": "his campaign"}, "usd", "usd")}, his leadership PAC (Build America PAC) '
            f'{cell("hfac_where_ended.tsv", {"member": "meeks", "recipient_kind": "his leadership PAC"}, "usd", "usd")}. The same totals, split more finely.</p>')
    assert F['nv_campaign_only'] == 1
    # v12 (height rule): the sources card's "Where it ended up" block moved here whole, its own card
    basis = ('<p class="note"><b>The basis.</b> Each gift followed to the committees that received it, by their reports. On this basis what a joint fundraising committee passed on to the member’s own committees is left as one piece; '
             'the paragraph above splits Mast’s and Meeks’s share by their joint fundraising committees’ reports. The totals agree; only the split differs.</p>')
    return pagehtml(9, 'Where it ended up', head, f'<div class="box">{rows}<div style="margin-top:8px">{leg}</div>{note}{basis}</div>'), head

def _doubt_ok():
    assert [(F[f'lob_doubt_{i}_member'], F[f'lob_doubt_{i}_side']) for i in range(4)] == [('mast', 'nvidia'), ('khanna', 'nvidia'), ('khanna', 'nvidia'), ('mast', 'anthropic')]
    return ''
def shared_jfc():
    """v12 (section C): a joint committee Scott shares with other senators; context with its rule, not money to Scott (tables/shared_jfc_context.tsv)."""
    assert F['ot_scott_share_18'] == 0 and F['ot_participants'] == 64
    return (f'<p class="note"><b>Not counted, and not money to Scott:</b> One Team Senate Majority (C{lit("00897918", "FEC committee id of One Team Senate Majority")}), a joint fundraising committee whose '
            f'{fv("ot_participants", "int")} participants include Scott’s campaign and his leadership PAC, reports {fv("ot_usd", "usd2")} in {fv("ot_lines", "int")} gifts from {fv("ot_people", "int")} people who list Anthropic, '
            f'{fv("ot_first", "dshort")} to {fv("ot_last", "dlong")}. A joint fundraising committee shared with other candidates counts for a member only by the share the member’s own committees report; '
            f'Scott’s reports through {fv("ot_scott_reports_to", "dlong")} show no share from these givers.</p>')
# NRSC -------------------------------------------------------------- Scott's givers and the party committee he chairs (Banking set v4)
def card_nrsc():
    start(0)
    head = (f'Separately, {fv("nrsc_nine_direct_n", "word")} of the {fv("scott_people", "word")} people who gave to Scott also gave {fv("nrsc_nine_direct_usd", "usd")} to the Senate Republicans’ party committee (NRSC), '
            f'which he chairs; none of it is in the {fv("scott_people", "word")}’s {fv("scott_counted_usd", "usd")}')
    part('body')
    rows = ''
    for r in [x for x in rd('nrsc_direct.tsv') if x['one_of_the_nine'] == 'yes']:
        w = {'tran_id': r['tran_id']}
        who_ = (esc(r['giver']) + ' <span class="sub">one of the nine people who gave to Scott; ' + esc(r['how_filed']) + '</span>' if r['one_of_the_nine'] == 'yes' else
                esc(F['nrsc_pac_name_as_filed']) + ' <span class="sub">Anthropic’s PAC, name as the NRSC filed it; dated by the day the PAC’s own report says it sent the gift (the project’s rule for dating a PAC’s gift); the NRSC dates receipt ' + cell('nrsc_direct.tsv', w, 'nrsc_date', 'dlong') + '</span>')
        rows += (f'<tr><td style="font-weight:700;white-space:nowrap">{cell("nrsc_direct.tsv", w, "date_used", "dlong")}</td><td style="text-align:left;font-weight:400">{who_}</td>'
                 f'<td class="n">{cell("nrsc_direct.tsv", w, "usd", "usd")}</td></tr>')
    q = {r['qid']: r for r in rd('quotes.tsv')}
    assert F['nrsc_memo_via_scott'] == 0
    table = (f'<div class="box"><table class="t"><tr><th style="width:82px">Date</th><th style="width:auto;text-align:left;padding-left:6px">Giver</th><th style="text-align:right;width:62px">Dollars</th></tr>{rows}</table>'
             f'<p class="note">The NRSC is the party’s committee, not Scott’s campaign committee. Scott is its chair '
             f'(“{qtext("N1")}”, Senate Republican leadership release, Nov. 13, 2024). None of this is part of the nine’s {fv("scott_counted_usd", "usd")}, and none went through his joint fundraising committee.</p>'
             f'<p class="note">The NRSC also reports {fv("nrsc_memo_usd", "usd2")} from {fv("nrsc_memo_people", "word")} of the nine that reached it through {fv("nrsc_memo_parents", "word")} other joint fundraising committees, none of them Scott’s. '
             f'WinRed is a Republican fundraising platform that passes gifts on.</p>'
             f'<p class="note">From the NRSC’s ten reports for 2026, Jan. 1 to Oct. 14. A person’s gift to a party committee is not a gift to Scott. Anthropic’s PAC also gave the NRSC {fv("nrsc_pac_usd", "usd")} (card 11). '
             f'Nvidia’s side: in the same reports, {fv("nrsc_nv_people", "word")} person who lists Nvidia as employer gave the NRSC {fv("nrsc_nv_usd", "usd2")}, not one of the {fv("nv_scott_people", "word")} who list Nvidia and gave to Scott (card 12).</p>'
             f'{shared_jfc()}</div>')
    assert F['nrsc_nv_people'] == 1 and F['nrsc_nv_scott_overlap'] == 0
    return pagehtml(0, 'The same givers, another committee', head, table), head


# 11 ----------------------------------------------------------------- Anthropic's own PAC and the eight
def card_pac():
    start(0)
    got = [k for k in KEYS if ('pac_' + k + '_usd') in F]
    assert got == ['mast', 'meeks', 'crawford', 'himes'] and {MEM[k]['committee'] for k in got} == {'Foreign Affairs', 'Intelligence'}
    assert all(not any(('pac_' + k + '_usd') in F for k in KEYS if MEM[k]['committee'] == c) for c in ('China', 'Banking'))
    head = (f'Anthropic’s own PAC gave {fv("pac_usd", "usd")} in all to the Foreign Affairs and Intelligence leaders, none to the China or Banking leaders; '
            f'Nvidia’s PAC, registered {fv("nvpac_registered", "dlong")}, reported none through {fv("nvpac_to", "dshort")}')
    assert F['nvpac_gift_lines'] == 0
    assert F['pac_members_n'] == 4
    part('body')
    rows = ''
    for k in sorted(got, key=lambda k: (F['pac_' + k + '_sent'], KEYS.index(k))):
        w = {'member': k}
        rows += (f'<tr><td style="text-align:left;font-weight:400"><b>{esc(MEM[k]["short"])}</b><span class="sub" style="font-size:7.9px;letter-spacing:-0.1px">{esc(CMLAB[MEM[k]["committee"]])}, {esc(postw(k))}</span></td>'
                 f'<td style="text-align:left;font-weight:700">{cell("pac_gifts.tsv", w, "sent", "dlong")}<span class="sub" style="font-weight:400">to {cell("pac_gifts.tsv", w, "pac_candidate_committees_same_day", "int")} campaigns that day</span></td>'
                 f'<td style="text-align:left;font-weight:400">{cell("pac_gifts.tsv", w, "received", "dlong")}</td>'
                 f'<td class="n">{cell("pac_gifts.tsv", w, "usd", "usd")}</td></tr>')
    none = [k for k in KEYS if k not in got]
    rows += (f'<tr><td colspan="3" style="text-align:left;font-weight:400"><b>{", ".join(esc(MEM[k]["short"]) for k in none)}</b> (China committee and Banking): none</td>'
             f'<td class="n">{lit("$0", "no PAC line to these four (pac_gifts.tsv; asserted in build_tables.py)")}</td></tr>')
    rows += f'<tr class="tot"><td colspan="3">To the eight</td><td class="n">{fv("pac_usd", "usd")}</td></tr>'
    table = (f'<div class="box"><table class="t fx"><tr><th>Leader</th><th style="width:108px">Sent, by the PAC’s report</th><th style="width:76px">Received, by the committee</th>'
             f'<th style="text-align:right;width:46px">Dollars</th></tr>{rows}</table>'
             f'<p class="note">Sent: by the PAC’s own report. Received: by the campaign’s report.</p></div>')
    pp = {r['payee']: r for r in rd('pac_party.tsv')}
    assert set(pp) == {'NRCC', 'NRSC', 'DSCC', 'DCCC'} and len({r['usd'] for r in pp.values()}) == 1
    def pl(code, words): return f'{code} ({words}) {cell("pac_party.tsv", {"payee": code}, "sent", "dshort")}'
    party = (f'<div class="note"><b>To the parties’ committees, {cell("pac_party.tsv", {"payee": "NRSC"}, "usd", "usd")} each, 2026:</b> ')
    party = party + (f'{pl("NRCC", "House Republicans")}; {pl("NRSC", "Senate Republicans; Scott chairs it")}, received {fv("nrsc_pac_received", "dshort")}; '
             f'{pl("DSCC", "Senate Democrats")}; {pl("DCCC", "House Democrats")}. A gift to a party committee is not a gift to its chair.</div>')
    note = (f'<p class="note">Anthropic’s PAC (AnthroPAC, Anthropic PBC Political Action Committee) gives its own money; none of it is in the {fv("all_usd", "usd")}, which counts gifts by {EMP}. '
            f'From the PAC’s {fv("pac_reports_n", "word")} reports on file ({fv("pac_reports_from", "dshort")} to {fv("pac_reports_to", "dlong")}) and every report on file of the eight’s committees: '
            f'the same {fv("pac_lines", "word")} gifts, no other.</p>')
    nvp = (f'<div class="box">'
           f'<p class="note" style="margin-top:0"><b>Nvidia’s own PAC</b> (NVIDIA Corporation Employees Federal PAC) filed its statement of organization on {fv("nvpac_registered", "dlong")}. '
           f'Its one report on file runs from {fv("nvpac_from", "dshort")}, the day of its first transaction (a bank fee), to {fv("nvpac_to", "dlong")}, and shows no gift to any candidate or committee; no later report is on file. '
           f'<b>For comparison: PACs of trade groups whose members include Nvidia</b>, the Semiconductor Industry Association (SIA) and the Information Technology Industry Council (ITI). Each gives its own money.</p>'
           f'<table class="t fx tight" style="margin-top:4px"><tr><th>PAC</th><th style="width:70px">To</th><th style="width:110px">Sent</th><th style="text-align:right;width:46px">Dollars</th></tr>')
    for r in sorted(rd('trade_pac_gifts.tsv'), key=lambda r: r['date']):
        w = {'filing': r['filing'], 'tran': r['tran']}
        lab = 'SIA’s PAC' if '(SIA)' in r['pac'] else 'ITI’s PAC'
        nvp += (f'<tr><td style="text-align:left;font-weight:400">{lab}</td><td style="text-align:left;font-weight:400">{esc(MEM[r["member"]]["short"])}</td>'
                f'<td style="text-align:left;font-weight:400">{cell("trade_pac_gifts.tsv", w, "date", "dlong")}</td><td class="n">{cell("trade_pac_gifts.tsv", w, "usd", "usd")}</td></tr>')
    nvp += (f'<tr class="tot"><td colspan="3">To the eight: Mast {fv("tp_mast_usd", "usd")}, Meeks {fv("tp_sia_meeks_usd", "usd")}; the other six none</td><td class="n">{fv("tp_usd", "usd")}</td></tr></table>'
            f'<p class="note">TechNet’s PAC, whose members include both Nvidia and Anthropic, gave none of the eight anything. Member lists as the groups’ sites showed them on {fv("tg_saved", "dlong")}: '
            f'SIA and ITI list Nvidia, not Anthropic; a list does not say who was a member when a gift was made. '
            f'From the PACs’ own reports through {fv("tp_sia_to", "dlong")} (TechNet’s, {fv("tp_technet_to", "dshort")}).</p></div>')
    return pagehtml(0, 'Anthropic’s own PAC · Nvidia’s side', head, table + party + note + nvp), head

# 8 ------------------------------------------------------------------ the four committees compared (v7: folded into card 12, cards_dropped.tsv)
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
                svg.append(f'<text x="{lx:.1f}" y="{ly:.1f}" font-size="8" font-weight="700" fill="{INK}">{esc(MEM[r["key"]]["short"])} <tspan font-weight="400" fill="{MUT}">#{cell("chamber_counted.tsv", {"key": r["key"]}, "rank", "int")}{" (tied)" if MEM[r["key"]]["rank_tied"] else ""}</tspan></text>')
                j += 1
        zero = sum(1 for r in rows if float(r['counted']) == 0)
        svg.append(f'<line x1="0" x2="{W}" y1="{H + 0.5}" y2="{H + 0.5}" stroke="#77736A" stroke-width="0.6"/>')
        svg.append(f'<rect x="{(len(rows) - zero) * bw:.1f}" y="{H + 3}" width="{zero * bw:.1f}" height="3" fill="#77736A"/>')
        return f'<svg width="{W}" height="{H + 10}" viewBox="0 0 {W} {H + 10}" font-family="Inter">{"".join(svg)}</svg>', zero
    hs, hz = strip('H', F['house_n']); ss, sz = strip('S', F['senate_n'])
    assert hz == F['house_zero'] and sz == F['senate_zero']
    assert F['house_both_n'] == F['house_cmte_n'] == 3 and F['chairs_party'] == 'R' and F['ranking_party'] == 'D' and F['party_R'] == F['chairs_usd']
    rk = ''.join(f'<div style="display:grid;grid-template-columns:1fr auto;font-size:10.2px;padding:3px 0;border-bottom:1px solid #EEEBE2"><span><b>{esc(MEM[k]["short"])}</b> '
                 f'<span style="color:#77736A">{esc(CMLAB[MEM[k]["committee"]])}, {esc(postw(k))}</span></span><span>'
                 + (f'#{cell("members.tsv", {"key": k}, "rank", "int")}{" (tied)" if MEM[k]["rank_tied"] else ""} of {cell("members.tsv", {"key": k}, "rank_of", "int")}' if float(MEM[k]['counted_usd']) else f'none; one of {fv("senate_zero", "int")}')
                 + '</span></div>' for k in sorted(KEYS, key=lambda k: (MEM[k]['chamber'] != 'H', int(MEM[k]['rank']) if float(MEM[k]['counted_usd']) else 999)))
    body = (f'<div class="box"><div class="sec">All {fv("house_n", "int")} House members, by dollars from {EMP}</div>{hs}'
            f'<p class="note" style="margin-top:3px">Dark rule under the axis: the {fv("house_zero", "int")} with none.</p>'
            f'<div class="sec" style="margin-top:12px">All {fv("senate_n", "int")} senators</div>{ss}'
            f'<p class="note" style="margin-top:3px">Dark rule under the axis: the {fv("senate_zero", "int")} with none, Warren among them.</p></div>'
            f'<div class="box"><div class="sec">The eight by post</div><ul class="pts"><li>The four chairs, {fv("chairs_usd", "usd")}; the four ranking members, {fv("ranking_usd", "usd")}.</li>'
            f'<li>On each of the {fv("house_both_n", "word")} House committees, both the chair (a Republican) and the ranking member (a Democrat) received money; on Senate Banking, the chair only.</li></ul>'
            f'<p class="note">Ranks recomputed from the counted totals (ties share a rank), from the filings on file Nov. 26, 2026. Highlighted bars: the eight leaders.</p></div>')
    return pagehtml(11, 'Against all of Congress', head, body), head

# 12 ----------------------------------------------------------------- v8: Nvidia's side, counted the same way (replaces v7 card 12, folded: cards_dropped.tsv)
def nv_method():
    """v12: card 12's counting-rules paragraph, moved whole to card 17 (Nvidia's side)."""
    return (f'The same rules as for Anthropic: the member’s campaign, leadership PAC and joint fundraising committee, net of refunds; gifts sent through ActBlue or WinRed '
            f'and lines on {lit("48", "48-hour notice")}-hour notices (filed within two days for a gift of '
            f'{lit("$1,000", "48-hour notice threshold, 11 CFR 104.5(f)")} or more received in the {lit("20", "48-hour notice window, 11 CFR 104.5(f)")} days before an election) that no report covers yet. '
            f'{under200()}')
def card_nv():
    start(0)
    assert F['nv_khanna_share'] > .9 and F['nv_with_money_n'] == 3   # v11: 91.8% after Warren's first-filed lines (N v2); no card calls it 'nearly all'
    head = (f'People who list Nvidia as their employer gave the eight {fv("nv_all_usd", "usd")}, {fv("nv_khanna_usd", "usd")} of it to Khanna; '
            f'people who list Anthropic, {fv("all_usd", "usd")}')
    part('body')
    mx = max(max(F[k + '_counted_usd'], F['nv_' + k + '_usd']) for k in KEYS); rows = ''
    for c, a, b in CM:
        rows += f'<div class="grp" style="margin-top:6px">{esc(CMFULL[c])}</div>'
        for k in (a, b):
            def bar(v, sty): return (f'<span style="display:flex;height:9px;background:#F4F2EC;border-radius:2px;overflow:hidden">'
                                     f'<i style="display:block;height:100%;width:{max(100 * v / mx, 0.6 if v else 0):.2f}%;{sty}"></i></span>')
            va, vn = F[k + '_counted_usd'], F['nv_' + k + '_usd']
            NVB.append((k, f'{va:.2f}', f'{vn:.2f}'))
            rows += (f'<div style="display:grid;grid-template-columns:66px 52px 1fr 62px;gap:0 6px;align-items:center;padding:2px 0;border-bottom:1px solid #EEEBE2;line-height:1.2">'
                     f'<span style="grid-row:span 2;font-size:10.2px;font-weight:700">{esc(MEM[k]["short"])}<span style="display:block;font-size:8.4px;font-weight:400;color:#77736A">{esc(postw(k))}</span></span>'
                     f'<span style="font-size:8.4px;color:#4A4843">Anthropic</span>{bar(va, SOLID)}<span style="font-size:10px;font-weight:700;text-align:right">{fv(k + "_counted_usd", "usd")}</span>'
                     f'<span style="font-size:8.4px;color:#4A4843">Nvidia</span>{bar(vn, HATCH)}<span style="font-size:10px;font-weight:700;text-align:right">{nvusd(k)}</span></div>')
    leg = (f'<div class="rgk" style="margin:8px 0 0"><span>{sw(SOLID)} from people who list Anthropic as their employer</span><span>{sw(HATCH)} from people who list Nvidia</span></div>')
    pts = (f'<div class="pp" style="margin-top:8px">'
           f'<p><b>Khanna:</b> {fv("nv_khanna_usd", "usd")} from {fv("nv_khanna_people", "int")} people in {fv("nv_khanna_gifts", "int")} gifts: {fv("nv_khanna_rep_usd", "usd")} on his campaign’s own reports '
           f'({fv("nv_khanna_rep_people", "word")} people), {fv("nv_khanna_cond_usd", "usd")} seen only in ActBlue’s earmarks ({fv("nv_khanna_cond_new_people", "int")} more people), and '
           f'{fv("nv_khanna_note_usd", "usd")} from {fv("nv_khanna_note_new_people", "word")} more person, one gift of {fv("nv_notice_date", "dlong")}, on a {lit("48", "48-hour notice")}-hour notice (filed {fv("nv_notice_filed", "dshort")}) that no report covers yet. '
           f'{fv("es_nvidia_gifts", "Word")} gifts’ filings differ, both in the {fv("nv_khanna_usd", "usd")}: {fv("es_nv_a_usd", "usd")} of {fv("es_nv_a_date", "dlong")} and {fv("es_nv_b_usd", "usd")} of {fv("es_nv_b_date", "dlong")}; '
           f'his campaign files Nvidia for both; ActBlue, “not employed” for the first, {esc(F["es_nv_b_other"])} for the second; both count, as for Anthropic (card 6). '
           f'All {fv("nv_khanna_ca_n", "int")} filed California addresses. His district, California’s {lit("17th", "roster_serving.csv CA-17")}, takes in part of Santa Clara County; Nvidia’s headquarters are in Santa Clara.</p>'
           f'<p><b>Scott</b> {nvusd("scott")} from {fv("nv_scott_people", "word")} people, in {fv("nv_scott_gifts", "word")} gifts via WinRed; <b>Warren</b> {nvusd("warren")} from '
           f'{fv("nv_warren_people", "word")} people in {fv("nv_warren_gifts", "int")} gifts ({fv("nv_warren_rep_usd", "usd")} on her campaign’s reports, {fv("nv_warren_cond_usd", "usd2")} in ActBlue’s earmarks); '
           f'{fv("nv_firstfiled_lines", "word")} {lit("2026", "year of the two first-filed lines, new_lines.tsv")} lines count by her campaign’s first report, which filed Nvidia (its later amended reports misspell it). '
           f'The five others: none.</p>'
           f'<p><b>Earlier years, kept apart</b> (FEC bulk files, {fv("nv_early_from", "str")}–{fv("nv_early_to", "str")} election cycles): people who list Nvidia gave Khanna {fv("nv_khanna_early_usd", "usd")}, '
           f'Warren {fv("nv_warren_early_all_usd", "usd")} ({fv("nv_warren_early_senate_usd", "usd")} to her Senate campaign, net of a {fv("nv_warren_early_refund_usd", "usd")} refund, {fv("nv_warren_early_misspelt_usd", "usd")} of it on lines filed as “NUIDIA CORP”, '
           f'and {fv("nv_warren_pres_usd", "usd")} to her 2020 presidential campaign, Warren for President, Inc., March {lit("2019", "nv_warren_pres_first year")} to March {lit("2020", "nv_warren_pres_last year")}) and Scott {fv("nv_scott_early_usd", "usd")}; '
           f'people who list Anthropic gave the eight nothing, counted over every committee of theirs in those cycles. '
           f'In Khanna’s {fv("nv_khanna_early_usd", "usd")}, one {fv("es_nvidia_early_usd", "usd")} gift of {fv("es_nv_early_date", "dlong")} counts the same way: ActBlue files “UCI &amp; NVIDIA”, his campaign UC Irvine.</p></div>')
    # v12 (height rule): the counting-rules paragraph moved whole to card 17 (sources, Nvidia's side), where it belongs; a pointer stays
    note = (f'<p class="note">The counting rules, the same for both companies, are on card 17. A record shows a home address, not a motive. Nvidia’s PAC and the trade groups’ PACs: card 11.</p>')
    assert F['khanna_cd_counties'] == 'Alameda County; Santa Clara County' and F['nv_hq_city'] == 'Santa Clara' and F['nv_scott_rep_usd'] == 0
    return pagehtml(0, 'Nvidia’s side, counted the same way', head, f'<div class="box"><div class="sec">Dollars to each leader since 2025</div>{rows}{leg}</div>{pts}{note}'), head

# 13 ----------------------------------------------------------------- v9: both companies' lobbyists, one rule (L = ../lobbyists-both-20261130)
LOBB = []
VSTR = 'background:repeating-linear-gradient(90deg,#141413 0 1.4px,#E8E4DA 1.4px 3.8px)'   # v10 (r5 s5): "another lobbyist at the firm", a fill no other card uses (card 12's hatch means Nvidia)
def lusd(key):
    v = F[key]; return fv(key, 'usd2' if abs(v - round(v)) > .001 else 'usd')
def card_lob():
    start(0)
    # v10: L's corrected measurement (v2). The headline names its basis (since 2023, the lobbyists' own reports and, where they have no item, the committees' reports and
    # notices) and gives the lobbyists'-own-reports figures beside it, so it is true on every basis the card prints (check C80)
    assert (F['lob_nvidia_n'], F['lob_anthropic_n'], F['lob_nvidia_own_n'], F['lob_anthropic_own_n']) == (6, 4, 6, 3)
    # v11 (r6 s5): one basis and one verb in the headline (since 2023, on every report on file); the lobbyists'-own-reports basis is the first body line, in bold
    head = (f'Since {fv("lob_from_year", "int")}, lobbyists at firms registered for Nvidia, and those firms’ PACs, gave {fv("lob_nvidia_n", "word")} of the eight '
            f'{fv("lob_nvidia_all_usd", "usd")}; at Anthropic’s firms, {fv("lob_anthropic_n", "word")} received {fv("lob_anthropic_all_usd", "usd")}')
    part('body')
    first = (f'<p class="note" style="margin:0 0 6px;color:#141413;font-size:10.4px"><b>On the lobbyists’ own reports alone, which run through June {lit("2026", "lobbyists’ own reports through June 30, 2026 (facts lob_ld203_to)")}: {fv("lob_nvidia_all_own_usd", "usd")} to {fv("lob_nvidia_own_n", "word")} '
             f'and {fv("lob_anthropic_all_own_usd", "usd")} to {fv("lob_anthropic_own_n", "word")}; the rest is on the members’ committees’ reports.</b></p>')
    PST = {'named': SOLID, 'other': VSTR, 'firmpac': DOTF}
    mx = max(F[f'lob_{s_}_{k}_usd'] for s_ in ('anthropic', 'nvidia') for k in KEYS); rows = ''
    for c, a, b in CM:
        rows += f'<div class="grp" style="margin-top:6px">{esc(CMFULL[c])}</div>'
        for k in (a, b):
            line = ''
            for s_, lab in (('anthropic', 'Anthropic’s firms'), ('nvidia', 'Nvidia’s firms')):
                segs = ''.join(f'<i style="display:block;height:100%;width:{100 * F[f"lob_{s_}_{k}_{p_}_usd"] / mx:.3f}%;{PST[p_]}"></i>' for p_ in ('named', 'other', 'firmpac') if F[f'lob_{s_}_{k}_{p_}_usd'])
                for p_ in ('named', 'other', 'firmpac'): LOBB.append((k, s_, p_, f'{F[f"lob_{s_}_{k}_{p_}_usd"]:.2f}'))
                v = F[f'lob_{s_}_{k}_usd']
                val = lusd(f'lob_{s_}_{k}_usd') if v else lit('$0', f'lob_{s_}_{k}_usd is 0 (lobbyists_by_member.tsv)')
                line += (f'<span style="font-size:8.4px;color:#4A4843">{lab}</span><span style="display:flex;height:9px;background:#F4F2EC;border-radius:2px;overflow:hidden">{segs}</span>'
                         f'<span style="font-size:10px;font-weight:700;text-align:right{";color:#77736A" if not v else ""}">{val}</span>')
            rows += (f'<div style="display:grid;grid-template-columns:66px 72px 1fr 62px;gap:0 6px;align-items:center;padding:2px 0;border-bottom:1px solid #EEEBE2;line-height:1.2">'
                     f'<span style="grid-row:span 2;font-size:10.2px;font-weight:700">{esc(MEM[k]["short"])}<span style="display:block;font-size:8.4px;font-weight:400;color:#77736A">{esc(postw(k))}</span></span>{line}</div>')
    leg = (f'<div class="rgk" style="margin:8px 0 0"><span>{sw(SOLID)} a lobbyist the firm’s lobbying report names for that company that quarter</span>'
           f'<span>{sw(VSTR)} another lobbyist at the firm</span><span>{sw(DOTF)} firm PAC (a firm’s registered PAC)</span></div>')
    tot = (f'<p class="note" style="color:#141413"><b>The eight:</b> Nvidia’s firms {lusd("lob_nvidia_all_usd")} ({lusd("lob_nvidia_all_named_usd")} from lobbyists named for Nvidia, '
           f'{lusd("lob_nvidia_all_other_usd")} from other lobbyists at the firms, {lusd("lob_nvidia_all_firmpac_usd")} from firm PACs); '
           f'Anthropic’s firms {lusd("lob_anthropic_all_usd")} ({lusd("lob_anthropic_all_named_usd")} from a lobbyist named for Anthropic, {lusd("lob_anthropic_all_other_usd")} from other lobbyists, none from firm PACs). '
           f'Most of these lobbyists were not named on the firm’s filings for that company. Firms lobby for many clients.</p>')
    assert F['lob_anthropic_all_firmpac_usd'] == 0 and F['lob_nvidia_notnamed_share'] > .5 and F['lob_anthropic_notnamed_share'] > .5
    assert F['lob_anthropic_khanna_usd'] == F['lob_nvidia_khanna_usd'] == F['lob_anthropic_warren_usd'] == F['lob_nvidia_warren_usd'] == 0
    det = (f'<div class="pp" style="margin-top:6px">'
           f'<p><b>Scott:</b> {lusd("lob_nvidia_scott_cmte_only_usd")} of the {lusd("lob_nvidia_scott_usd")} from Nvidia’s firms is on his committees’ reports for '
           f'{fv("lob_scott_cmte_from", "dshort")} to {fv("lob_scott_cmte_to", "dlong")}, not yet on the lobbyists’ own reports, which show {lusd("lob_nvidia_scott_own_usd")}. '
           f'<b>Meeks:</b> Anthropic’s side is two {esc(F["lob_meeks_anthropic_firm"])} lobbyists, Sept. 2026, on his committee’s report. '
           f'<b>Khanna and Warren:</b> none from either side, on the same filings.</p></div>')
    note = (f'<p class="note"><b>A lobbyist’s gift is the lobbyist’s own money; the reports do not show whether a client asked for it.</b> '
            f'Counted for a company: a gift from a lobbyist at a firm registered to lobby for it on the day of the gift, or from that firm’s PAC, to one of the member’s own committees; '
            f'a lobbyist’s gift dated by the committee, a PAC’s by its own report. '
            f'Read from the lobbyists’ own twice-yearly reports of their political gifts, Jan. 2023 to June 2026, and from every report and {lit("48", "48-hour notice")}-hour notice of the '
            f'members’ committees on file on {fv("lob_cov_asof", "dlong")}, the same for both companies (through {fv("lob_cov_min", "dshort")} to {fv("lob_cov_max", "dlong")}, by committee; '
            f'the Banking leaders’ through {fv("lob_cov_banking_min", "dshort")} to {fv("lob_cov_banking_max", "dshort")}). '
            f'One {lusd("lob_before_reg_usd")} gift whose two filings date it on either side of the firm’s registration is not counted (the committee’s date, the day before, decides). '
            f'Lobbyists’ reports for July to December 2026 are not due until {fv("lob_ld203_next_due", "dlong")}. '
            f'Not added to the {fv("all_usd", "usd")} or the {fv("nv_all_usd", "usd")} from people who list a company as their employer.</p>')
    return pagehtml(0, 'Lobbyists at both companies’ firms', head, f'{first}<div class="box"><div class="sec">Dollars to each leader, from each company’s firms</div>{rows}{leg}</div>{tot}{det}{note}'), head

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
            f'<p class="note">Posts naming Huang, Jensen or Nvidia in a collection of the members’ posts on X (Oct. 27 to Nov. 26, 2026): {pcount("mast")}; {pcount("crawford")}; {pcount("moolenaar")}. '
            f'Words quoted exactly from saved pages and posts; the collection’s topic and stance tags are not used.</p></div>')
    return pagehtml(12, 'Before Dec. 1 · in the chairs’ words', head, body), head
def card13():
    start(13)
    head = 'Before Dec. 1, two ranking members: Meeks says the closed-door interview “should not replace a public hearing”; Khanna calls Huang “a symbol of elite impunity”'
    part('body')
    body = (f'<div class="box"><div class="qh" style="margin-top:0">Meeks <span>Foreign Affairs, ranking member</span></div>{qblock("RM1", "Meeks", "d")}'
            f'<div class="qh">Himes <span>Intelligence, ranking member</span></div>{qblock("RM2", "Himes, on Huang", "d")}{qblock("RM3", "Himes", "d")}'
            f'<div class="qh">Khanna <span>China committee, ranking member</span></div>{qblock("RM4", "Khanna", "d")}{qblock("RM5", "Khanna", "d")}'
            f'<p class="note">The Nov. 4 and Nov. 12 letters to Huang were the three chairs’; Moolenaar had written to Huang before, on {cell("records.tsv", {"rid": "R3"}, "date", "dlong")}, '
            f'with Raja Krishnamoorthi, then the China committee’s ranking member. Also on the record: Khanna shared a Stanford stage with Huang on {fv("stanford_event_date", "dlong")} (“{qtext("RM6")}”, the event page; '
            f'the Stanford Daily reported the event on {fv("stanford_report_date", "dshort")}). '
            f'Posts naming Huang, Jensen or Nvidia (Oct. 27 to Nov. 26, 2026): {pcount("meeks")}; {pcount("himes")}; {pcount("khanna")}. Huang’s resignation and reinstatement at Nvidia: card 1.</p></div>')
    return pagehtml(13, 'Before Dec. 1 · in the ranking members’ words', head, body), head
def card14():
    start(14)
    head = 'Before the open Dec. 3 hearing, in their posts: Scott on Nov. 12, “The American people deserve answers.” Warren on Nov. 23: “make sure NVIDIA does not lobby to kill” the export-control bills'
    part('body')
    body = (f'<div class="box"><div class="qh" style="margin-top:0">Scott <span>Banking, chair</span></div>{qblock("SB1", "Scott")}{qblock("SB2", "Scott, same post")}{qblock("SB3", "Scott")}'
            f'<div class="qh">Warren <span>Banking, ranking member</span></div>{qblock("SB4", "Warren", "d")}{qblock("SB5", "Warren", "d")}'
            f'<p class="note">Posts naming Huang, Jensen or Nvidia (Oct. 27 to Nov. 26, 2026): {pcount("scott")}; {pcount("warren")}. Warren cosponsors the Senate versions of three of the '
            f'chip bills the House chairs named (card 3). The hearing is “Protecting America’s AI Advantage: Oversight of U.S. Export Controls”, per the committee’s notice. Huang’s return: card 1.</p>'
            # v12 (height rule): the sources card's "The appearances" block moved here whole (the last card on the appearances; it covers both)
            '<p class="note"><b>The appearances.</b> Dec. 1: the three chairs’ first joint letter, dated Nov. 4 and released Nov. 5, asked Huang for a closed-door briefing on Nov. 18; their second, of Nov. 12, '
            'asks for a “closed-door, transcribed interview” on Dec. 1, or a subpoena. Moolenaar had written to Huang before, on '
            + cell("records.tsv", {"rid": "R3"}, "date", "dlong") + ', with the China committee’s then ranking member. The Intelligence Committee’s releases of Nov. 17 '
            'and Nov. 23. It is an interview, not a hearing. Dec. 3: the Senate Banking Committee’s hearing notice, open session, Huang the only witness listed. '
            f'Nvidia’s reports to the Securities and Exchange Commission (Form {lit("8", "SEC form name 8-K")}-K) for his resignation and reinstatement (card 1).</p></div>')
    return pagehtml(14, 'Dec. 3 · in the Banking leaders’ words', head, body), head

# 13 ------------------------------------------------------------------ sources
def card15():
    assert F['repo_same_n'] == 3   # tables/repo_v4_check.tsv: the repository v4 README's totals and people equal this set's
    start(15); head = 'Sources and method'; part('body')
    pc = [r for r in rd('pair_compare.tsv')]
    assert all(r['result'].startswith('same') for r in pc if not r['field'].startswith('where:')) and all(r['result'].startswith('DIFFERENT (basis') for r in pc if r['field'].startswith('where:'))
    s = [('Money', f'Gifts by {EMP} (on {fv("occ_only_lines", "word")} lines, all to Mast, his committee filed Anthropic in the occupation field), to each member’s campaign, leadership PAC and joint fundraising committee, net of refunds, in the FEC filings on file '
          f'Nov. 26, 2026, counted the same way for every member of Congress ({fv("gifts_n", "int")} gift lines). Each gift is dated as the receiving committee reported it, except one {fv("conduit_usd", "usd")} gift dated by ActBlue’s report, because the campaign did not list it on its own reports. '
          f'A reattributed gift counts for the person the committee’s report names (card 7): on Khanna’s report for {fv("reattr_period_from", "dlong")} to {fv("reattr_period_to", "dlong")}, '
          f'{fv("reattr_usd", "usd")} of a spouse’s earlier gift, reattributed on {fv("reattr_date", "dlong")} to a person filed with employer Anthropic, is counted for her (cards 2 and 7). Memo entries (notes to other lines) other than the reattribution above are not counted. '
          f'Not counted either: Tao Lin’s two lines filed with another employer (card 8), and {fv("tb_lines", "word")} gifts to Warren of {fv("tb_usd", "usd2")} in all under the name Thomas Brown, filed as not employed. '
          f'Neither company’s PAC gifts (card 11) nor gifts from its firms’ lobbyists (card 13) are added to the totals. A separate study of the three chairs gives the same totals and numbers of people for them.'),
         ('Nvidia’s side (card 12, and beside the Anthropic figures)', f'The same count with the word Nvidia in the employer or occupation field, {fv("nv_first_date", "dlong")} to {fv("nv_last_date", "dlong")}; '
          f'with the word Anthropic it gives every Anthropic figure here. The {fv("nv_confirmed_n", "word")} largest lines read on the filings. Nvidia’s PAC: its own filings and the FEC’s committee file. '
          f'Trade groups: their PACs’ reports; member lists saved {fv("tg_saved", "dlong")}. Nvidia’s lobbying reports: the Senate’s lists, saved Nov. 30, 2026, same rule. Khanna’s district: the Census Bureau’s district-to-county file. ' + nv_method()),   # v12: card 12's counting rules moved here
         ('Lobbyists (card 13)', f'Each company’s firms and named lobbyists from the Senate’s lobbying lists (saved Nov. 30, 2026); the lobbyists’ own gift reports; the committees’ reports and {lit("48", "48-hour notice")}-hour notices. '
          f'Largest lines read on the filings. {fv("lob_doubt_n", "Word")} lines that match a lobbyist’s name at a registered firm but give no employer or another are not counted: '
          f'{_doubt_ok()}{fv("lob_doubt_0_usd", "usd")} to Mast and {fv("lob_doubt_1_usd", "usd")} and {fv("lob_doubt_2_usd", "usd")} to Khanna (Nvidia’s firms), {fv("lob_doubt_3_usd", "usd")} to Mast (Anthropic’s).'),
         ('Anthropic’s PAC (card 11)', f'The PAC’s own reports ({fv("pac_reports_from", "dshort")} to {fv("pac_reports_to", "dlong")}) and the receiving committees’; dated as the PAC’s report gives it, the receipt date beside it. '
          f'The NRSC’s reports for 2026 (card 10); the Senate Republican leadership release of Nov. 13, 2024 for Scott’s chair.'),
         ('Bills', 'Bill records from govinfo.gov for sponsors and cosponsors. Lobbying reports filed for Anthropic, by itself or firms it hired, through the third quarter of 2026 '
          f'(the last filed {fv("q3_last_posted", "dlong")}): a report counts when it names the bill or its version in the other chamber. ' + gain_apart()),
         ('Words and contacts', 'Quotations and card 5’s contacts from saved pages (committee releases, letters, transcripts and a witness listing and statement, the Majority Leader’s weekly recap, NPR, Fox News, MeriTalk, Axios, Stanford’s event page, the Stanford Daily) and '
          'from a collection of the members’ posts on X (Oct. 27 to Nov. 26, 2026), read by text match for Huang, Jensen or Nvidia; reposts are labelled; the collection’s stance tags are not used.'),
         ('Givers', f'Every counted giver is named, with occupation and employer, as filed. Givers under ' + lit('$300', 'fold threshold') + ' are folded into one line.'),
         ('Not shown', 'Why anyone gave or acted; what was said at any meeting or at the interview.')]
    body = '<div class="box">' + ''.join(f'<div class="src" style="font-size:9.1px;line-height:1.36;padding:4px 0">{"<b>" + esc(a) + ".</b>"} {b}</div>' for a, b in s) + '</div>'
    return pagehtml(15, 'Sources', head, body), head

def main():
    fns = (card1, card2, card3, card4, card5, card6, card7, card8, card9, card_nrsc, card_pac, card_nv, card_lob, card12, card13, card14, card15)   # v9: card_lob (both companies' lobbyists) at 13   # v8: card11 (against all of Congress) folded; card_nv in its place   # v7: card10 (committees compared) folded into card 12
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
                            ('dots.tsv', ['member', 'seq', 'date', 'usd', 'shape'], DOTS), ('pac_marks.tsv', ['member', 'sent', 'usd'], PACM), ('givers_shown.tsv', ['card', 'person_key', 'name'], GSHOWN), ('bars.tsv', ['member', 'kind', 'usd'], BARS), ('nv_bars.tsv', ['member', 'anthropic_usd', 'nvidia_usd'], NVB), ('lob_bars.tsv', ['member', 'side', 'part', 'usd'], LOBB)):
        with open(OUT / name, 'w', newline='') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(hdr); w.writerows(rows)
    for i, head, _ in text: print(i, head)
if __name__ == '__main__':
    main()
