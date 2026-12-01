"""Build the hfac pair's card set (Mast and Meeks, House Foreign Affairs; Huang's Dec. 1 interview) from tables/ and facts.
Run: python3 -I tools/build_tables.py && python3 -I tools/landmarks.py && python3 -I tools/facts.py && python3 -I tools/build_cards.py
     then <owner's machine>/python /mnt/data/projects/anthropic/congress/scripts/alt_member_dossier_x_capture.py build/jobs.json
Writes build/hfac-<n>.html, build/cards_text.tsv, build/card_numbers.tsv, build/bar_labels.tsv, build/dots.tsv, build/jobs.json.
Every number printed goes through fv() (facts), cell() (one table cell) or lit() (a literal with its reason) and is registered in card_numbers.tsv;
dates through fd() (a table cell). Style copied from special/becerra/tools (card_style.css, the project's card style); identity never by colour alone."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, html, json, math, re, sys
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import facts as FX
from numfmt import FMT, usd, klab, MON
HERE = Path(__file__).resolve().parents[1]; T = HERE / 'tables'; OUT = HERE / 'build'; OUT.mkdir(exist_ok=True)
CSS = (HERE / 'tools' / 'card_style.css').read_text()
ACC, ACCD, INK, MUT, MUT2, RULE, NAVY, OLIVE = '#C96442', '#9A3E20', '#141413', '#4A4843', '#77736A', '#E1DCD0', '#3D4F6B', '#6F6648'
F, HOW = FX.compute()
BUILT = 'Nov. 30, 2026'
N = 9
# v9: card numbers named in the text, from the order in main() (one place)
CARD_LOBBY, CARD_BILLS, CARD_SOURCES = 5, 6, 9
EXTRA = """
h1.hd{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:22px;line-height:1.17;letter-spacing:-0.3px;margin-top:6px}
.kk{font-size:9.2px;letter-spacing:1.2px;text-transform:uppercase;font-weight:700;color:#9A3E20;margin-top:13px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:0 12px;margin-top:12px}
.pm{border-top:3px solid #141413;padding-top:7px}
.pm.d{border-top-style:double;border-top-width:4px}
.pm .nm{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:17px;line-height:1.15}
.pm .po{font-size:10.4px;color:#4A4843;margin-top:2px;line-height:1.3}
.pm .hv{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:36px;letter-spacing:-1px;line-height:1;margin-top:8px}
.pm .hl{font-size:11.2px;font-weight:600;margin-top:4px;line-height:1.3}
.pm .hl em{font-style:normal;color:#9A3E20}
.pm .hs{font-size:10.2px;color:#4A4843;margin-top:3px;line-height:1.35}
.wb{margin-top:8px}
.wb .t{font-size:8.4px;letter-spacing:1px;text-transform:uppercase;font-weight:700;color:#77736A;margin-bottom:3px}
.wb .bar{display:flex;height:11px;border-radius:2px;overflow:hidden;background:#EEEBE2}
.wb .bar i{display:block;height:100%}
.wb .r{display:grid;grid-template-columns:12px 1fr auto;gap:0 5px;font-size:9.8px;line-height:1.5;color:#4A4843;align-items:center}
.wb .r b{color:#141413}
.sw{display:inline-block;width:10px;height:9px;border-radius:2px;vertical-align:-1px}
.callout{margin-top:12px;border:1px solid #141413;border-radius:8px;padding:9px 11px;background:#FFFFFF}
.callout .t{font-size:8.6px;letter-spacing:1.1px;text-transform:uppercase;font-weight:700;color:#141413}
.callout .x{font-size:11.6px;line-height:1.42;margin-top:3px}
.key{list-style:none;margin:4px 13px 2px;padding:0}
.key li{display:grid;grid-template-columns:14px 108px 1fr;gap:0 6px;align-items:baseline;font-size:9.8px;line-height:1.25;padding:1px 0;border-top:1px solid #EEEBE2}
.key .no{font-weight:700;font-size:9.4px;color:#141413}
.key .dt{font-weight:700;color:#4A4843;font-size:9.6px}
.gl2{display:grid;grid-template-columns:1fr 1fr;gap:0 14px;margin:6px 13px 0}
.gl2 .h{font-size:8.4px;letter-spacing:1px;text-transform:uppercase;font-weight:700;color:#77736A;padding-bottom:2px;border-bottom:1px solid #E1DCD0}
.gl2 .g{display:grid;grid-template-columns:54px 1fr auto;gap:0 4px;font-size:9.8px;line-height:1.55;border-bottom:1px solid #F1EEE6}
.gl2 .g .a{font-weight:700;text-align:right}
.q{font-size:11.8px;line-height:1.44;padding:7px 0 7px 11px;border-left:3px solid #141413;margin-top:7px}
.q.d{border-left-style:double;border-left-width:4px}
.q .w{display:block;font-size:9.4px;color:#77736A;margin-top:3px;line-height:1.3}
.qh{font-family:'Noto Serif',Georgia,serif;font-weight:700;font-size:15px;margin-top:12px;display:flex;justify-content:space-between;align-items:baseline}
.qh span{font-family:'Inter',sans-serif;font-size:9.4px;font-weight:600;color:#77736A}
table.gv td{font-size:10.6px;padding:5px 0 5px 5px;font-weight:600}
table.gv td:first-child{font-weight:600}
table.gv td .oc{display:block;font-size:8.8px;color:#77736A;font-weight:400;margin-top:1px}
table.gv td.ol{text-align:left;font-weight:400;font-size:9.8px;line-height:1.3}
table.gv th{font-size:8px}
table.bl td{font-size:11px;padding:5px 0 5px 6px}
table.bl td .bn{font-size:11.8px;white-space:nowrap}
table.bl td .nm{font-size:10.2px}
.src{font-size:10.2px;line-height:1.42;color:#4A4843;padding:3px 0;border-top:1px solid #EEEBE2}
.src b{color:#141413}
.g3{display:grid;grid-template-columns:96px 1fr auto;gap:0 6px;font-size:11px;line-height:1.3;padding:1px 0;border-top:1px solid #EEEBE2;align-items:baseline}
.g3 .dt{font-weight:700;color:#4A4843;font-size:10.4px}
.g3 .a{font-weight:700;text-align:right}
"""
# ---------------------------------------------------------------- number registry
NUMS = []; CUR = {'card': 0, 'part': 'body'}
def _reg(printed, kind, ref, fmt): NUMS.append((CUR['card'], CUR['part'], printed, kind, ref, fmt)); return printed
FMT2 = dict(FMT); FMT2['dlong'] = lambda s: dlong(s); FMT2['dshort'] = lambda s: dshort2(s); FMT2['vote'] = lambda v: str(v); FMT2['my'] = lambda s: f'{MON[date.fromisoformat(str(s)).month - 1]} {date.fromisoformat(str(s)).year}'; FMT2['word'] = lambda v: ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine'][int(v)]
def dshort2(s): d = date.fromisoformat(str(s)); return f'{MON[d.month - 1]} {d.day}'
def dlong(s): d = date.fromisoformat(str(s)); return f'{MON[d.month - 1]} {d.day}, {d.year}'
def fv(key, fmt): return _reg(FMT2[fmt](F[key]), 'fact', key, fmt)
def rd(n): return list(csv.DictReader(open(T / n, newline=''), delimiter='\t'))
def cell(table, where, col, fmt):
    rows = [r for r in rd(table) if all(r[k] == v for k, v in where.items())]
    assert len(rows) == 1, (table, where, len(rows))
    ref = f'{table} :: ' + ' && '.join(f'{k}={v}' for k, v in where.items()) + f' :: {col}'
    return _reg(FMT2[fmt](rows[0][col]), 'cell', ref, fmt)
def lit(printed, why): return _reg(printed, 'literal', why, '')
def start(c, p='body'): CUR['card'] = c; CUR['part'] = p
def part(p): CUR['part'] = p
def esc(s): return html.escape(s, quote=False)
BAR_LABELS = []; DOTS = []

def foot():
    return ('<b>A person’s gift is that person’s own money; employer or occupation as filed. A record shows dates, not a motive. A gift is not a vote. '
            'A lobbying report names a bill, not a position.</b><br>'
            f'Built {BUILT}. Records, checks and every correction: github.com/kevinnbass/huang-hearings-eight-leaders')
def page(i, kicker, head, body):
    part('body'); pg = f'{lit(str(i), "page number")} / {lit(str(N), "page count")}'; ft = foot()
    hh = esc(head).replace('Dec. 1;', 'Dec.\u00a01;') if i == 1 else esc(head)   # v11 (r6 read_s 3): "Dec. 1" never breaks across lines on card 1
    h = f'<div class="kk">{esc(kicker)}</div><h1 class="hd">{hh}</h1>' if head else ''
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{EXTRA}</style></head><body class="card">'
            f'<div class="mast"><span>Anthropic &amp; Congress · the public record</span><span class="pg">{pg}</span></div>'
            f'{h}{body}<div class="sp"></div><div class="foot">{ft}</div></body></html>')

# shapes (identity by shape and label, never by colour alone)
def mark(kind, x, y, r, col, hollow=False):
    fill = '#FFFFFF' if hollow else col
    if kind == 'circle': return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{col}" stroke-width="1"/>'
    if kind == 'ring': return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#FFFFFF" stroke="{col}" stroke-width="1.6"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{max(r - 3, 1):.1f}" fill="{col}"/>'
    if kind == 'square': return f'<rect x="{x - r:.1f}" y="{y - r:.1f}" width="{2 * r:.1f}" height="{2 * r:.1f}" fill="{fill}" stroke="{col}" stroke-width="1"/>'
    if kind == 'tri': return f'<path d="M{x:.1f},{y - r:.1f} L{x + r:.1f},{y + r * 0.8:.1f} L{x - r:.1f},{y + r * 0.8:.1f} Z" fill="{fill}" stroke="{col}" stroke-width="1"/>'
    if kind == 'down': return f'<path d="M{x:.1f},{y + r:.1f} L{x + r:.1f},{y - r * 0.8:.1f} L{x - r:.1f},{y - r * 0.8:.1f} Z" fill="{fill}" stroke="{col}" stroke-width="1"/>'
    if kind == 'plus': return f'<path d="M{x - r:.1f},{y:.1f} H{x + r:.1f} M{x:.1f},{y - r:.1f} V{y + r:.1f}" stroke="{col}" stroke-width="2.2"/>'
    if kind == 'doc': return f'<rect x="{x - r * 0.75:.1f}" y="{y - r:.1f}" width="{1.5 * r:.1f}" height="{2 * r:.1f}" fill="#FFFFFF" stroke="{col}" stroke-width="1.3"/><path d="M{x - r * 0.4:.1f},{y - r * 0.3:.1f} H{x + r * 0.4:.1f} M{x - r * 0.4:.1f},{y + r * 0.3:.1f} H{x + r * 0.4:.1f}" stroke="{col}" stroke-width="0.8"/>'
    if kind == 'pent':
        pts = ' '.join(f'{x + r * math.cos(-math.pi / 2 + k * 2 * math.pi / 5):.1f},{y + r * math.sin(-math.pi / 2 + k * 2 * math.pi / 5):.1f}' for k in range(5))
        return f'<polygon points="{pts}" fill="{fill}" stroke="{col}" stroke-width="1"/>'
    if kind == 'star':
        pts = ' '.join(f'{x + (r if k % 2 == 0 else r * 0.45) * math.cos(-math.pi / 2 + k * math.pi / 5):.1f},{y + (r if k % 2 == 0 else r * 0.45) * math.sin(-math.pi / 2 + k * math.pi / 5):.1f}' for k in range(10))
        return f'<polygon points="{pts}" fill="{fill}" stroke="{col}" stroke-width="0.6"/>'
    if kind == 'flag': return f'<path d="M{x:.1f},{y + r:.1f} L{x:.1f},{y - r:.1f} L{x + r * 1.3:.1f},{y - r * 0.5:.1f} L{x:.1f},{y:.1f}" fill="{col}" stroke="{col}" stroke-width="1"/>'
    raise ValueError(kind)
def icon(kind, col, r=4.6, hollow=False): return f'<svg width="13" height="13" viewBox="0 0 13 13" style="display:inline-block;vertical-align:-2px">{mark(kind, 6.5, 6.5, r, col, hollow)}</svg>'
KSHAPE = {'bill': 'tri', 'contact': 'plus', 'lobbying': 'doc', 'ads': 'pent', 'company': 'star', 'election': 'flag', 'hearing': 'down'}
KWORD = {'bill': 'bill introduced or approved', 'contact': 'meeting, letter or statement', 'lobbying': 'Anthropic lobbying report naming H.R. 6875 (Mast’s AI OVERWATCH Act, on chip exports)',
         'ads': 'ads by a group Anthropic funds', 'company': 'Anthropic’s own step', 'election': 'election', 'hearing': 'Huang’s interview'}
SOLID, HATCH, DOTF = (f'background:{INK}', f'background:repeating-linear-gradient(135deg,{INK} 0 2px,#E8E4DA 2px 4px)',
                      'background:radial-gradient(#141413 1.2px,#ECE9E1 1.4px) 0 0/4px 4px')

# 1 ------------------------------------------------------------------ lead
def card1():
    start(1, 'head')
    assert F['nvidia_lines'] == 0
    head = (f'People who list Anthropic as their employer gave {fv("pair_usd", "usd")} to the committees of the two House Foreign Affairs leaders, '
            f'whose committee Jensen Huang faces Dec. 1; those who list Nvidia gave none')   # v10 (r5 read_s): the record shows the committee's interview, not that Meeks questions him
    part('body')
    def member(m, name, post, cls):
        segs = [('campaign', SOLID, 'his campaign'), ('lpac', HATCH, 'his leadership PAC'), ('party', DOTF, 'to the NRCC, by its own report')]
        bar, rows = '', ''
        for k, sty, word in segs:
            key = f'{m}_to_{k}'
            if key not in F: continue
            wv = 100 * F[key] / F[f'{m}_usd']
            bar += f'<i style="width:{wv:.2f}%;{sty}"></i>'
            BAR_LABELS.append((1, f'{m} {k}', f'{F[key]:.2f}', fv(key, 'usd')))
            rows += f'<div class="r"><span class="sw" style="{sty}"></span><span>{esc(word)}</span><b>{NUMS[-1][2]}</b></div>'
        rk = cell('ranks.tsv', {'member': m}, 'rank_counted', 'int')
        return (f'<div class="pm {cls}"><div class="nm">{esc(name)}</div><div class="po">{esc(post)}</div>'
                f'<div class="hv">{fv(m + "_usd", "usd")}</div>'
                f'<div class="hl">from {fv(m + "_people", "int")} <em>people who list Anthropic as their employer</em></div>'
                f'<div class="hs">{fv(m + "_gifts", "int")} gifts, {fv(m + "_first", "dlong")} to {fv(m + "_last", "dlong")} · #{rk} of all {fv("house_n", "int")} House members</div>'
                f'<div class="wb"><div class="t">Where it ended up</div><div class="bar">{bar}</div>{rows}</div>'
                f'<div class="hs" style="margin-top:6px">Anthropic’s PAC: {fv(m + "_pac", "usd")}, reported sent {fv(m + "_pac_date", "dlong")}.</div></div>')
    pm = cell('committee_posts.tsv', {'member': 'mast'}, 'title', 'str'); pk = cell('committee_posts.tsv', {'member': 'meeks'}, 'title', 'str')
    two = (f'<div class="two">{member("mast", "Rep. Brian Mast", f"R-Fla. · {pm}, House Foreign Affairs Committee", "")}'
           f'{member("meeks", "Rep. Gregory Meeks", f"D-N.Y. · {pk}, House Foreign Affairs Committee", "d")}</div>')
    call = ('<div class="callout"><div class="t">Dec. 1, 2026 · behind closed doors</div>'
            '<div class="x">On Nov. 12 Mast and the chairmen of the House Select Committee on the Chinese Communist Party (CCP; the China committee) and the House Intelligence Committee asked Jensen Huang to '
            '“appear for a closed-door, transcribed interview on December 1, 2026,” and to confirm by Nov. 13 “or a subpoena will be issued.” '
            # v11: the 8-K resignation/reinstatement line is on cards 8 and 9 (card 1 quotes neither the Nov. 23 nor the Nov. 24 statement; C31); cut for height (Dec. 1 on one line)
            'On Nov. 23 the three chairmen said Huang had confirmed.</div></div>')
    assert F['both_people'] == 1
    assert F['nv_mast_usd'] == F['nv_meeks_usd'] == 0 and F['nvpac_gifts'] == 0
    # v8: the lobbying bullet (card 5's headline, word for word in substance) gives way to Nvidia's side; card 1 is at the height limit
    pts = (f'<ul class="pts" style="margin-top:6px;padding-top:2px"><li style="font-size:11.8px;line-height:1.36;padding:5px 0 3px 15px">People who list Nvidia as their employer: no gift to either man’s committees in their reports '
           f'or among the gifts ActBlue and WinRed report passing on, through {fv("conduit_through", "dlong")}. '
           f'Nvidia’s PAC, registered {fv("nvpac_form1", "dshort")}, reported none through {fv("nvpac_through", "dshort")}. Gifts from lobbyists at firms registered for either company: card {lit(str(CARD_LOBBY), "card number")}.</li></ul>'
           f'<p class="note" style="margin-top:4px">People who list Anthropic as their employer: Anthropic in the employer field of the FEC filing or, on {fv("swap_lines", "word")} of Mast’s lines ({fv("swap_usd", "usd")}), in the occupation field; '
           f'on {fv("empdiff_lines", "word")} of Meeks’s ({fv("empdiff_usd", "usd")}), in the campaign’s filing, not ActBlue’s, which names another employer (card {lit("3", "card number")}). '
           'Joint fundraising committee (it splits gifts among committees). NRCC: the National Republican Congressional Committee. '
           'Ranking member: the minority party’s senior member on a committee. Leadership PAC: a member’s own political committee, apart from his campaign. '
           'Anthropic’s PAC (AnthroPAC): the company’s political action committee. '
           f'{small_gift()}</p>')
    return page(1, 'The Huang inquiry · House Foreign Affairs', head, two + call + pts), head

# 2 ------------------------------------------------------------------ dot timeline, both members on one axis
def card2():
    start(2, 'head')
    head = (f'{fv("mast_win_usd", "usd")} of Mast’s {fv("mast_usd", "usd")} is dated within {fv("mast_win_days", "int")} days, April 29 to May 11, 2026: in those days no other House member’s '
            f'committees got over {fv("win_house_next_usd", "usd")} from people who list Anthropic as their employer')
    part('body')
    g = rd('gifts.tsv'); lm = rd('landmarks.tsv'); pac = rd('anthropac.tsv'); rdts = rd('hr6875_report_dates.tsv')
    d0, d1 = date(2025, 2, 1), date(2026, 12, 20)
    W, Lm, R = 404, 48, 8; pw = W - Lm - R
    def X(ds): d = date.fromisoformat(ds) if isinstance(ds, str) else ds; return Lm + pw * (d - d0).days / (d1 - d0).days
    svg = []
    # month grid and year labels
    yT, yB = 14, 0
    lanes = [('mast', 'Mast', 24, 116), ('meeks', 'Meeks', 120, 172)]
    yPAC = 184         # Anthropic's PAC row
    yL0 = 204          # landmarks band
    rows_y = {'mast': yL0 + 8, 'both': yL0 + 23, 'meeks': yL0 + 38, 'committee': yL0 + 53, 'anthropic': yL0 + 68}
    yB = yL0 + 80
    mo = date(2025, 2, 1)
    while mo <= d1:
        x = X(mo); strong = mo.month == 1 or mo == d0
        svg.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{yT}" y2="{yB}" stroke="{"#D9D4C7" if strong else "#F1EEE6"}" stroke-width="{1 if strong else 0.8}"/>')
        if mo.month in (1, 4, 7, 10) or mo == d0:
            # v7: every year on the axis is labelled (the axis opens in Feb. 2025, so 2025 is written at its start)
            lab = lit(str(mo.year), 'axis year') if (mo.month == 1 or mo == d0) else ['', '', '', 'Apr', '', '', 'Jul', '', '', 'Oct'][mo.month - 1]
            svg.append(f'<text x="{x + 2:.1f}" y="{yB + 11}" font-size="8.6" fill="{MUT2 if not strong else INK}" font-weight="{700 if strong else 400}">{lab}</text>')
        mo = date(mo.year + (mo.month == 12), mo.month % 12 + 1, 1)
    # Mast's window
    xa, xb = X('2026-04-29'), X('2026-05-11')
    # v7: the band covers Mast's gift lane only, not the landmark rows (no figure placement sets the gifts beside an act)
    svg.append(f'<rect data-band="mast" x="{xa - 1:.1f}" y="{yT}" width="{xb - xa + 2:.1f}" height="{lanes[0][3] + 4 - yT}" fill="{ACC}" fill-opacity="0.13"/>')
    svg.append(f'<text x="{xa - 4:.1f}" y="{yT + 9}" font-size="9" font-weight="700" text-anchor="end" fill="{ACCD}">{fv("mast_win_usd", "usd")} in {fv("mast_win_days", "int")} days</text>')
    # gifts: one dot per gift sized by dollars, ring = to his joint fundraising committee; PAC = square
    for m, name, ya, yb in lanes:
        yc = (ya + yb) / 2
        svg.append(f'<text x="{Lm - 5}" y="{yc + 3:.1f}" font-size="10" font-weight="700" text-anchor="end" fill="{INK}">{name}</text>')
        svg.append(f'<line x1="{Lm}" x2="{W - R}" y1="{yb + 4:.1f}" y2="{yb + 4:.1f}" stroke="#E1DCD0"/>')
        placed = []
        for r in sorted([r for r in g if r['member'] == m], key=lambda r: -float(r['usd'])):
            rad = 1.8 + 4.4 * math.sqrt(float(r['usd']) / 15000); x = X(r['date']); y = yc; k = 0
            while any((x - px) ** 2 + (y - py) ** 2 < (rad + pr + 0.6) ** 2 for px, py, pr in placed):
                k += 1; y = yc + (1 if k % 2 else -1) * ((k + 1) // 2) * 1.6
            placed.append((x, y, rad)); joint = r['joint'] == '1'
            svg.append(f'<g data-member="{m}" data-usd="{r["usd"]}" data-tran="{r["filing_tran"]}">{mark("ring" if joint else "circle", x, y, rad, ACC)}</g>')
            DOTS.append((m, r['date'], r['usd'], r['filing_tran'], 'ring' if joint else 'dot'))
        for p in pac:
            if p['member'] == m:
                x = X(p['date']); y = yPAC + (-5 if m == 'meeks' else 5)   # the two markers are 8 days apart: offset so they do not merge
                svg.append(f'<g data-member="{m}" data-pac="{p["usd"]}">{mark("square", x, y, 3.4, INK)}</g>'
                           f'<text x="{x + (6 if m == "mast" else -6):.1f}" y="{y + 3:.1f}" font-size="8" text-anchor="{"start" if m == "mast" else "end"}" fill="{MUT}">{name}</text>')
        if m == 'meeks':
            svg.append(f'<text x="{Lm - 5}" y="{yPAC + 3}" font-size="8.6" text-anchor="end" fill="{MUT}">PAC</text>')
    # landmarks
    for lab, key in (('Mast', 'mast'), ('both', 'both'), ('Meeks', 'meeks'), ('committee', 'committee'), ('Anthropic', 'anthropic')):
        svg.append(f'<text x="{Lm - 5}" y="{rows_y[key] + 3:.1f}" font-size="8.6" text-anchor="end" fill="{MUT}">{lab}</text>')
    svg.append(f'<line x1="{Lm}" x2="{W - R}" y1="{yL0 - 4}" y2="{yL0 - 4}" stroke="#C9C3B5"/>')
    # v5: two landmarks on one lane closer than 12 days (the joint letters of Nov. 4 and Nov. 12) share one number label, "11, 12", at the first mark
    near = {}
    for a, b in zip(lm, lm[1:]):
        if a['lane'] == b['lane'] and b['kind'] != 'lobbying' and (date.fromisoformat(b['date']) - date.fromisoformat(a['date'])).days < 12:
            near[a['n']] = b['n']; near[b['n']] = None
    for r in lm:
        y = rows_y[r['lane']]; sh = KSHAPE[r['kind']]; col = NAVY if r['lane'] != 'anthropic' else ACCD
        if r['kind'] == 'lobbying':
            for d in sorted({x['posted'] for x in rdts}):
                svg.append(mark('doc', X(d), y, 4.2, col))
            xs = X(rdts[0]['posted']) - 16   # v7: number set left of the first report mark, clear of landmark 6 above it
        else:
            xs = X(r['date']); svg.append(mark(sh, xs, y, 4.6, col))
            if r['date_to']: svg.append(mark(sh, X(r['date_to']), y, 4.6, col))
        if r['n'] in near and near[r['n']] is None: continue
        num = lit(r['n'], 'landmark number, landmarks.tsv n') + (', ' + lit(near[r['n']], 'landmark number, landmarks.tsv n') if near.get(r['n']) else '')
        svg.append(f'<text x="{xs + 6:.1f}" y="{y - 3:.1f}" font-size="7.6" font-weight="700" fill="{INK}">{num}</text>')
    fig = f'<svg width="{W}" height="{yB + 18}" viewBox="0 0 {W} {yB + 18}" font-family="Inter">{"".join(svg)}</svg>'
    legend = (f'<div class="rgk" style="margin:4px 13px 0;font-size:9.4px;gap:2px 10px">'
              f'<span>{icon("circle", ACC)} gift, sized by dollars</span><span>{icon("ring", ACC)} gift to his joint fundraising committee</span>'
              f'<span>{icon("square", INK, 3.6)} Anthropic’s PAC (AnthroPAC)</span>'
              + ''.join(f'<span>{icon(KSHAPE[k], NAVY if k not in ("lobbying", "ads", "company") else ACCD)} {esc(KWORD[k])}</span>' for k in ('bill', 'contact', 'hearing', 'lobbying', 'ads', 'company', 'election'))
              + '</div>')
    key = '<ul class="key">'
    for r in lm:
        dd = fd(r['date'], r['date_to'], r['kind'] == 'lobbying', rdts)
        key += (f'<li><span class="no">{lit(r["n"], "landmark number")}</span><span class="dt">{dd}</span>'
                f'<span>{icon(KSHAPE[r["kind"]], NAVY if r["lane"] != "anthropic" else ACCD, 4.2)} {esc(label_text(r))}</span></li>')
    key += '</ul>'
    note = (f'<p class="note in" style="font-size:10px">Compared over all {fv("house_n", "int")} House members, gifts counted as on card 1, dated the day the receiving committee reported them: '
            f'{fv("win_house_n", "int")} had such gifts in those days; next to Mast’s {fv("mast_win_usd", "usd")}, {esc(F["win_house_next_name"])}’s {fv("win_house_next_usd", "usd")}. PAC gifts: the day it reported sending them.</p>')
    return page(2, 'The record on one axis', head, f'<div class="box chart">{fig}{legend}{key}{note}</div>'), head

# 3 ------------------------------------------------------------------ every gift, date by date (the figure's text version)
def card_gifts():
    start(4, 'head')
    assert F['meeks_pac_date'] == '2026-06-29' and F['meeks_last'] == '2026-06-29'
    head = (f'Meeks’s gifts came in two waves: {fv("meeks_oct_usd", "usd")} in October 2025, then {fv("meeks_jun_usd", "usd")} on June 29, 2026, '
            f'the day Anthropic’s PAC gave him {fv("meeks_pac", "usd")}')
    part('body')
    g = rd('gifts.tsv')
    def glist(m):
        out = ''
        for r in sorted([r for r in g if r['member'] == m], key=lambda r: (r['date'], int(r['seq']))):
            w = {'member': m, 'seq': r['seq']}
            last, first = r['person_key'].split(',')
            j = '<span class="pill" style="margin:0 0 0 4px;font-size:7px">joint</span>' if r['joint'] == '1' else ''
            out += (f'<div class="g3"><span class="dt">{cell("gifts.tsv", w, "date", "dlong")}</span><span>{esc(first.title() + " " + last.title())}{j}</span>'
                    f'<span class="a">{cell("gifts.tsv", w, "usd", "usd")}</span></div>')
        return out
    mast = (f'<div class="qh" style="margin-top:2px">Mast <span>{fv("mast_gifts", "int")} gifts · {fv("mast_usd", "usd")}</span></div>{glist("mast")}')
    meeks = (f'<div class="qh">Meeks <span>{fv("meeks_gifts", "int")} gifts · {fv("meeks_usd", "usd")}</span></div>{glist("meeks")}'
             f'<div class="g3" style="border-top:1.5px solid #E1DCD0"><span class="dt">{fv("meeks_pac_date", "dlong")}</span><span>Anthropic’s PAC, the day it reported sending it; his campaign reports receiving it on {_reg(dlong(rd('anthropac.tsv')[1]['receipt_date']), 'cell', 'anthropac.tsv :: member=meeks :: receipt_date', 'dlong')}</span><span class="a">{fv("meeks_pac", "usd")}</span></div>')
    note = (f'<p class="note">“Joint”: given to his joint fundraising committee, which passed the shares to his campaign and leadership PAC'
            f'; of one of Mast’s, {fv("nrcc_memo_usd", "usd")} went on to the NRCC, whose own report names it as its share (card 1). '
            f'Anthropic’s PAC reported sending Mast {fv("mast_pac", "usd")} on {fv("mast_pac_date", "dlong")}. '
            f'PAC gifts are dated the day the PAC reported sending them; individuals’ gifts the day the committee reported receiving them. '
            f'{fv("pac_first_date", "dlong")} is the first date Anthropic’s PAC reported sending any gift. Its own report lists {fv("pac_jun29_n", "int")} gifts that day: '
            f'{fv("pac_jun29_members", "word")} to members ({esc(F["pac_first_names"])}; Moore’s to Expect More Leadership PAC) and {fv("pac_jun29_other", "word")} to other committees ({esc(other_names())}).</p>'
            f'<p class="note"><b>Nvidia’s side.</b> Nvidia’s PAC, registered {fv("nvpac_form1", "dlong")}, reported no gifts to candidates or committees through {fv("nvpac_through", "dshort")}. '
            f'PACs of trade groups that list Nvidia as a member: the Semiconductor Industry Association’s gave Mast {fv("sia_mast_usd", "usd")} ({fv("sia_mast_n", "word")} gifts) and Meeks {fv("sia_meeks_usd", "usd")} ({fv("sia_meeks_date", "dlong")}); '
            f'ITI’s gave Mast {fv("iti_mast_usd", "usd")} (Anthropic left ITI in Sept. 2026); TechNet’s, which lists both companies, gave neither.</p>')
    return page(4, 'Every gift', head, f'<div class="box">{mast}{meeks}{note}</div>'), head

def small_gift():
    # v9 (round 4, item C): one sentence for all five sets; each part found on the FEC's pages (tables/fec_rule.tsv)
    assert all(r['found'] == 'yes' for r in rd('fec_rule.tsv'))
    return (f'A committee must list a giver by name only once that person’s gifts to it pass {lit("$200", "FEC itemizing threshold, tables/fec_rule.tsv")}; smaller givers that neither the committee '
            'nor an online giving platform (ActBlue, WinRed) lists carry no employer in the record and are counted for neither company.')
def other_names():
    o = [r['recipient_as_filed'] for r in rd('anthropac_jun29.tsv') if r['kind'] != 'member']
    return ', '.join(o[:-1]) + ' and ' + o[-1]
def label_text(r):
    return r['label']
def fd(d, d2, lob, rdts):
    """A landmark's date as printed: from landmarks.tsv (registered as a cell)."""
    w = {'n': ''}
    if lob:
        return f'{_reg(dshort2(rdts[0]["posted"]), "cell", "hr6875_report_dates.tsv :: first :: posted", "dshort")}–{_reg(dshort2(rdts[-1]["posted"]), "cell", "hr6875_report_dates.tsv :: last :: posted", "dshort")}, 2026'
    s = _reg(dshort2(d), 'date', f'landmarks.tsv :: date={d}', 'dshort') + (', ' + str(date.fromisoformat(d).year))
    if d2: s = _reg(dshort2(d), 'date', f'landmarks.tsv :: date={d}', 'dshort') + ' & ' + _reg(dshort2(d2), 'date', f'landmarks.tsv :: date_to={d2}', 'dshort') + ', ' + str(date.fromisoformat(d2).year)
    return s

# 5 ------------------------------------------------------------------ both companies' lobbyists, one rule (v9)
FIRM = {'BROWNSTEIN HYATT FARBER SCHRECK, LLP': 'Brownstein Hyatt Farber Schreck', 'BGR GOVERNMENT AFFAIRS': 'BGR Government Affairs',
        'THE VOGEL GROUP': 'The Vogel Group', 'THORN RUN PARTNERS': 'Thorn Run Partners'}
DOUBT = 'background:#FFFFFF;box-shadow:inset 0 0 0 1.4px #141413'
def card_lobby():
    start(CARD_LOBBY, 'head')
    assert F['lob_mast_a_total'] == 0 and F['lob_meeks_a_named'] == 0 and F['lob_meeks_n_named'] == 0
    # v10: the floor holds on every basis the card prints (facts lob_nv_floor < each member's smallest basis); Meeks's Anthropic-side $1,500 is on his committee's report only (basis named)
    assert F['lob_meeks_a_total'] == F['lob_meeks_a_committee'] and F['lob_meeks_a_ld203'] == 0 and F['lob_mast_a_min'] == F['lob_mast_a_total'] == 0
    head = (f'Lobbyists at firms registered to lobby for Nvidia, and the firms’ PACs, gave Mast and Meeks over {fv("lob_nv_floor", "usd")} each; '
            f'at Anthropic’s firms, nothing to Mast and, by his committee’s report, {fv("lob_meeks_a_total", "usd")} to Meeks')
    part('body')
    top = max(F['lob_mast_n_total'], F['lob_meeks_n_total'])
    def bar(m, s2, word):
        segs = [('named', SOLID), ('other', HATCH), ('firmpac', DOTF)]
        b = ''
        for k, sty in segs:
            v = F[f'lob_{m}_{s2}_{k}']
            if v > 0: b += f'<i data-seg="{m}-{s2}-{k}" data-usd="{v:.2f}" style="width:{100 * v / top:.2f}%;{sty}"></i>'
        tot = F[f'lob_{m}_{s2}_total']
        lab = fv(f'lob_{m}_{s2}_total', 'usd2' if tot != int(tot) else 'usd') if tot else lit('$0', f'lob_{m}_{s2}_total is 0 (lobbyists.tsv)')
        BAR_LABELS.append((CARD_LOBBY, f'{m} {s2}', f'{tot:.2f}', lab))
        return (f'<div class="r" style="grid-template-columns:118px 1fr 62px;margin-top:3px"><span>{esc(word)}</span>'
                f'<span class="bar" style="display:flex;height:11px;border-radius:2px;overflow:hidden;background:#EEEBE2">{b}</span><b style="text-align:right">{lab}</b></div>')
    fig = ''
    for m, name in (('mast', 'Rep. Brian Mast'), ('meeks', 'Rep. Gregory Meeks')):
        fig += (f'<div class="wb" style="margin-top:10px"><div class="t" style="font-size:10px;color:#141413">{esc(name)}</div>'
                f'{bar(m, "n", "Nvidia’s firms")}{bar(m, "a", "Anthropic’s firms")}</div>')
    legend = (f'<div class="rgk" style="margin-top:8px;font-size:9.4px;gap:2px 10px">'
              f'<span><span class="sw" style="{SOLID}"></span> lobbyist named for that company</span>'
              f'<span><span class="sw" style="{HATCH}"></span> another lobbyist at the firm</span>'
              f'<span><span class="sw" style="{DOTF}"></span> the firm’s PAC</span></div>')
    fr = rd('lobbyists_firms.tsv')
    def frow(r):
        w = {'member': r['member'], 'side': r['side'], 'firm': r['firm']}
        co = 'Nvidia' if r['side'] == 'nvidia' else 'Anthropic'
        n = int(r['lobbyists']); parts = []
        if n:   # v10: a firm whose only counted gift is its PAC's has no lobbyist clause
            ppl = f'{cell("lobbyists_firms.tsv", w, "lobbyists", "int")} lobbyist{"s" if n > 1 else ""}'
            if float(r['named_usd']): ppl += f' ({fv(f"lob_{r["member"]}_n_named_people", "int")} named for {co}, {cell("lobbyists_firms.tsv", w, "named_usd", "usd")})'
            elif n > 1: ppl += f' (none named for {co})'
            else: ppl += f', not named for {co}'
            parts.append(ppl)
        if float(r['firm_pac_usd']):
            parts.append(f'{"and " if n else ""}the firm’s PAC ({cell("lobbyists_firms.tsv", w, "firm_pac_usd", "usd2" if float(r["firm_pac_usd"]) != int(float(r["firm_pac_usd"])) else "usd")})')
        assert not float(r['doubt_usd'])   # v10: no gift in doubt (L v2)
        when = cell('lobbyists_firms.tsv', w, 'first', 'my') + ('' if r['first'][:7] == r['last'][:7] else '–' + cell('lobbyists_firms.tsv', w, 'last', 'my'))
        u = float(r['usd'])
        return (f'<div class="g3" style="grid-template-columns:1fr auto"><span><b>{esc(FIRM[r["firm"]])}</b> · for {co}<br><span style="color:#4A4843;font-size:10.2px">{" ".join(parts) if len(parts) > 1 else parts[0]}; {when}</span></span>'
                f'<span class="a">{cell("lobbyists_firms.tsv", w, "usd", "usd2" if u != int(u) else "usd")}</span></div>')
    rows = ''
    for m, name in (('mast', 'Mast'), ('meeks', 'Meeks')):
        mine = sorted([r for r in fr if r['member'] == m], key=lambda r: (r['side'] != 'nvidia', -float(r['usd'])))
        rows += f'<div class="qh" style="margin-top:9px">{name}</div>' + ''.join(frow(r) for r in mine)
        if not any(r['side'] == 'anthropic' for r in mine):
            rows += f'<div class="g3" style="grid-template-columns:1fr auto"><span><b>Firms registered for Anthropic</b> · no lobbyist or firm PAC gave</span><span class="a">{lit("$0", f"lob_{m}_a_total is 0 (lobbyists.tsv)")}</span></div>'
    notes = (f'<p class="note" style="margin-top:9px"><b>One rule for both companies.</b> Counted: a gift to the member’s own committees from a lobbyist at a firm registered to lobby for that company '
             f'on the gift’s date, or from that firm’s PAC. “Named”: the firm’s filings for that company list the lobbyist in that quarter; '
             f'{fv("lob_named_all", "int")} of the {fv("lob_people_all", "int")} lobbyists here were. Firms lobby for many clients.</p>'
             f'<p class="note">Read from the lobbyists’ own reports of their gifts (Jan. 2023 to June 2026) and, where those list no such gift, from every report and {lit('48', '48-hour notices (FEC Form 6)')}-hour notice of '
             f'the members’ committees on file Nov. 30, 2026: Mast’s reports through {fv("cov_mast_rep_max", "dshort")}, notices through {fv("cov_mast_notice", "dshort")}; '
             f'Meeks’s reports through {fv("cov_meeks_rep_min", "dshort")} or {fv("cov_meeks_rep_max", "dshort")}, notices through {fv("cov_meeks_notice", "dshort")}, 2026. '
             f'By the lobbyists’ own reports alone: Mast {fv("lob_mast_n_ld203", "usd")}, Meeks {fv("lob_meeks_n_ld203", "usd")} on Nvidia’s side; '
             f'none on Anthropic’s. Their reports for July–Dec. 2026 are not due until Jan. 30, 2027. '
             f'One {fv("lob_before_reg_usd", "usd")} gift to Mast, dated before its firm’s registration for Nvidia took effect, is not counted.</p>'
             f'<p class="note">A lobbyist’s gift is the lobbyist’s own money; the reports do not show whether a client asked for it. These sums are not added to the gifts from people who list either company '
             f'as their employer (card 1); neither company’s own PAC (card 4) is counted here.</p>')
    return page(CARD_LOBBY, 'Lobbyists at both companies’ firms', head, f'<div class="box">{fig}{legend}{rows}{notes}</div>'), head

# 3 ------------------------------------------------------------------ the bills
def card3():
    start(CARD_BILLS, 'head')
    head = (f'Anthropic’s lobbying reports name {fv("approved_named_n", "word")} bills the committee approved, '
            f'led by Mast’s own, which Meeks cosponsors; Nvidia’s name {fv("nv_approved_named_n", "word")}, {fv("both_approved_named_n", "word")} the same')
    part('body')
    names = {'H.R. 6875': 'AI OVERWATCH Act', 'H.R. 3447': 'Chip Security Act', 'H.R. 8170': 'MATCH Act', 'H.R. 2683': 'Remote Access Security Act',
             'H.R. 6879': 'RESTRICT Act'}
    what = {'H.R. 6875': 'a license for exports of certain advanced chips',          # plain words for each bill's official title (pages/BILLSTATUS-119<code>.xml)
            'H.R. 3447': 'standards for security mechanisms in chips',
            'H.R. 8170': 'export limits on chipmaking equipment',
            'H.R. 2683': 'export control of remote access to controlled items',
            'H.R. 6879': 'bars sales of top AI chips to countries of concern'}
    pill = {('H.R. 6875', 'mast'): 'Mast: sponsor', ('H.R. 6875', 'meeks'): 'Meeks: cosponsor', ('H.R. 6879', 'meeks'): 'Meeks: sponsor'}
    rows = ''
    for b in ('H.R. 6875', 'H.R. 3447', 'H.R. 8170', 'H.R. 2683', 'H.R. 6879'):
        c = b.replace('H.R. ', 'hr')
        ps = ''.join(f'<span class="pill{" s" if k[1] == "mast" else ""}">{esc(v)}</span>' for k, v in pill.items() if k[0] == b)
        if c in ('hr6879',):
            act = f'introduced {_reg(dlong("2025-12-18"), "date", "landmarks.tsv :: n=3 :: date", "dlong")}'
        else:
            act = f'approved {fv(c + "_vote", "vote")}, {fv(c + "_date", "dlong")}'
        a = fv(c + '_a_either', 'int'); nv = fv(c + '_n_either', 'int')
        co = rd('bill_reports_companion.tsv'); comp = next(x['companion'] for x in co if x['bill'] == b)
        sen = f' · Senate version: {comp.replace(" ", "\u00a0")}' if comp else ' · no Senate version'
        sub = ''
        if F[c + '_a_either']:
            only = f'; {fv(c + "_a_componly", "int")} name only {comp.replace(" ", "\u00a0")}' if F[c + '_a_componly'] else ''
            sub = f'<span class="hw">Anthropic: {fv(c + "_a_inhouse", "int")} its own, {fv(c + "_a_outside", "int")} by firms it hired{only}</span>'
        rows += (f'<tr><td>{ps}<span class="bn">{esc(b)}</span> <span class="nm">{esc(names[b])} · {esc(what[b])} · {act}{sen}</span>{sub}</td>'
                 f'<td class="{"a" if F[c + "_a_either"] else "z"}" data-side="anthropic">{a}</td><td class="{"a" if F[c + "_n_either"] else "z"}" data-side="nvidia">{nv}</td></tr>')
    # v11 (B1, chip-bills-gap-20261130): the committee approved seven chip-export bills; the three added (one date) are named in no report of either company
    cab = rd('committee_approved_chip_bills.tsv'); add = cab[4:]
    assert all(F[r['bill'].replace('H.R. ', 'hr') + '_a_either'] == 0 and F[r['bill'].replace('H.R. ', 'hr') + '_n_either'] == 0 for r in add) and not any(r['mast_role'] for r in add)
    def _rl(r): return f' (Meeks: {esc(r["meeks_role"])})' if r['meeks_role'] else ''
    lst = '; '.join(f'{esc(r["bill"]).replace(" ", "\u00a0")} {esc(r["name"])}, {fv(r["bill"].replace("H.R. ", "hr") + "_vote", "vote")}{_rl(r)}' for r in add)
    # one full-width row (height): the text says the reports are none for both companies
    rows += (f'<tr data-added="b1"><td colspan="3"><span class="nm">Also approved {fv("approved_added_date", "dlong")}, named in no report of either company: {lst}</span></td></tr>')
    rows += (f'<tr class="tot"><td>First three, each report counted once</td><td class="a" data-side="anthropic">{fv("three_a_either", "int")}</td><td class="a" data-side="nvidia">{fv("three_n_either", "int")}</td></tr>')
    table = (f'<div class="box"><div class="sec">Chip bills the committee approved, and Meeks’s own</div>'
             f'<table class="bl"><tr><th>Bill</th><th style="width:62px">Anthropic reports</th><th style="width:52px">Nvidia reports</th></tr>{rows}</table></div>')
    ax = ('<div class="box"><div class="sec">What Anthropic said it supported</div>'
          '<div class="q" style="border-left-color:#9A3E20">“Anthropic supports all three bills and is ending its membership in ITI over the group\'s efforts to block them from passing.”'
          '<span class="w">Axios, Sept. 8, 2026 (via Yahoo Finance): H.R. 6875, H.R. 3447 and H.R. 8170. ITI: the Information Technology Industry Council, a trade group.</span></div>'
          '<p class="note">Counts: each company’s reports (its own or its firms’) naming the bill or its Senate version, '
          'through the third quarter of 2026. '   # v11: cut for height; card 9 gives the companion rule in full
          'The counts were made twice, separately; both readings find the same reports.</p></div>')
    return page(CARD_BILLS, 'The bills', head, table + ax), head

# 4 ------------------------------------------------------------------ closed door or public
def card4():
    start(8, 'head')
    head = 'Huang’s Dec. 1 interview is behind closed doors; Meeks says it “should not replace a public hearing”'
    part('body')
    Q = rd('quotes.tsv')
    def q(i, cls):
        r = Q[i]
        return (f'<div class="q {cls}">“{esc(r["text"].rstrip(","))}”<span class="w">{_reg(dlong(r["date"]), "date", f"quotes.tsv :: row {i} :: date", "dlong")} · {esc(r["kind"])}, {esc(r["where"] if not r["where"].startswith("http") else r["where"].replace("https://", ""))}</span></div>')
    mast = (f'<div class="qh">Mast <span>Chair</span></div>{q(2, "")}{q(0, "")}{q(3, "")}{q(4, "")}')
    meeks = (f'<div class="qh">Meeks <span>Ranking member</span></div>{q(5, "d")}{q(6, "d")}{q(7, "d")}')
    note = (f'<p class="note">Nvidia’s filings: its board accepted Huang’s resignation as president, chief executive and director on Nov. 11, 2026, and reinstated him on Nov. 22; '
            f'the Nov. 23 and Nov. 24 statements above came after the reinstatement. '
            f'Their X posts collected for this record, {fv("posts_first", "dshort")} to {fv("posts_last", "dlong")}, '
            f'naming Huang, Nvidia or chips: Mast {fv("mast_posts_huang", "int")} (the Nov. 23 post above and a week-in-review on Nov. 21); Meeks {fv("meeks_posts_huang", "int")}, all reposts of committee accounts, one the call for a public hearing. '
            f'Meeks’s letter is dated {fv("meeks_letter_date", "dlong")}; the first gift to either man from people who list Anthropic as their employer, {fv("pair_first", "dlong")}.</p>')
    return page(8, 'In their words', head, f'<div class="box">{mast}{meeks}{note}</div>'), head

# 5 ------------------------------------------------------------------ Anthropic and the committee
def card5():
    start(7, 'head')
    head = 'Anthropic’s Dario Amodei and Nvidia’s Jensen Huang each met Mast’s committee behind closed doors in 2025'
    part('body')
    Q = rd('quotes.tsv'); lm = {r['n']: r for r in rd('landmarks.tsv')}
    def d(n): return _reg(dlong(lm[n]['date']), 'date', f'landmarks.tsv :: n={n} :: date', 'dlong')
    items = [
        (d('1'), 'MEETING', 'Mast “hosted a full-committee, closed door roundtable with Anthropic CEO and Co-Founder Dario Amodei” on DeepSeek and export controls.', ''),
        ('Reported ' + _reg(dlong(Q[13]['date']), 'date', 'quotes.tsv :: row 13 :: date', 'dlong'), 'MEETING',   # v11 (r6 read_s 5): the date of the reports, not of the meeting
         f'Fortune: Huang “{esc(Q[13]["text"][Q[13]["text"].index("addressed"):].rstrip("."))}”; '
         f'Reuters calls it “{esc(Q[14]["text"][Q[14]["text"].index("a closed-door"):Q[14]["text"].index(" on Thursday")])}”. Neither gives the date.', ''),
        (d('6'), 'TRIP', 'Axios, May 1: members head to Silicon Valley; a source lists Google, Anthropic, Meta, Tesla, Intel, Applied Materials and Nvidia; '
         'the invitation sets a gathering for May 4; a staffer says Mast and Meeks will go. Who attended is not shown.', ''),
        (_reg(dlong(Q[8]['date']), 'date', 'quotes.tsv :: row 8 :: date', 'dlong'), 'EVENT', f'At the Hudson Institute, Mast called the AI race endless, citing Mythos, an Anthropic AI model that finds security flaws in software. '
         f'He put one view of it this way: “…{esc(Q[8]["text"].replace(", and they alerted the United States of America ahead of time,", " …"))}” His answer: “{esc(Q[10]["text"])}”', ''),
        (d('7'), 'ADS', f'Public First Action, a group to which Anthropic announced {lit("$20 million", "page:anthropic-publicfirst-20260721.html")} in February and {lit("$20 million", "page:anthropic-publicfirst-20260721.html")} more on July 21, named Mast among {fv("pfa_stated_n", "int")} Republican members whose “strong records” its July 17 release said its ads would highlight. Its ads ran in his area '
         f'{fv("ad_start", "dshort")} to {fv("ad_end", "dlong")}: a Google video aimed at {fv("ad_zips", "int")} zip codes, each wholly or partly in his district ({fv("ad_min", "usd")} to {fv("ad_max", "usd")}), '
         f'and {fv("tv_aired_n", "int")} local TV spots ({fv("tv_aired_usd", "usd")} as invoiced). Anthropic says its gifts “{esc(Q[11]["text"])}.”', 'anth'),
        # v12 (height rule): the Sept. 8 Axios row moved to card 6, which carries the same report and its quotation ("What Anthropic said it supported")
        (d('9'), 'LETTER', 'Meeks and colleagues urge U.S.–China AI talks: “…researchers from Anthropic and Open AI — America’s top two AI labs — warned the world …”', ''),
    ]
    feed = '<ul class="feed">' + ''.join(f'<li class="{c}"><span class="d">{a}</span><span class="x"><span class="tg">{t}</span>{b}</span></li>' for a, t, b, c in items) + '</ul>'
    note = (f'<p class="note">Sources: card {lit(str(CARD_SOURCES), "card number")}. A meeting, trip or letter records contact, not what was said or agreed. The ads are not in the totals.</p>')
    return page(7, 'Anthropic and the committee', head, f'<div class="box">{feed}{note}</div>'), head

# 6 ------------------------------------------------------------------ the givers
def card6():
    start(3, 'head')
    assert F['empdiff_giver'] == 'MARKOV,TODOR' and F['empdiff_member'] == 'meeks' and F['empdiff_conduit_emp'] == 'OPENAI'
    head = f'{fv("givers_other_n", "int")} of the {fv("pair_people", "int")} givers also gave to leaders of the other committees Huang faces'
    part('body')
    NM = {'crawford': 'Crawford', 'himes': 'Himes', 'moolenaar': 'Moolenaar', 'khanna': 'Khanna', 'scott': 'Tim Scott', 'warren': 'Warren'}
    gv = sorted(rd('givers.tsv'), key=lambda r: (-int(r['other_leaders_n']), -(float(r['to_mast']) + float(r['to_meeks'])), r['person_key']))
    rows = ''
    for r in gv:
        w = {'person_key': r['person_key']}
        last, first = r['person_key'].split(','); nm = f'{first.title()} {last.title()}'
        oth = ', '.join(NM[x] for x in r['other_leaders'].split(';') if x) or '—'
        tm = cell('givers.tsv', w, 'to_mast', 'usd') if float(r['to_mast']) else '—'
        tk = cell('givers.tsv', w, 'to_meeks', 'usd') if float(r['to_meeks']) else '—'
        rows += (f'<tr><td>{esc(nm)}<span class="oc">{esc(r["occupation_as_filed"].split(" / ")[0])}</span></td><td>{tm}</td><td>{tk}</td><td class="ol">{esc(oth)}</td></tr>')
    table = (f'<div class="box"><table class="gv"><tr><th style="width:118px">Giver, job title as filed</th><th style="width:54px">To Mast</th><th style="width:54px">To Meeks</th><th>Also gave to</th></tr>{rows}</table>'
             f'<p class="note">Counted: Anthropic in the employer or occupation field, as filed. On {fv("swap_lines", "word")} of Mast’s lines ({fv("swap_usd", "usd")}; Daniel Ziegler, Scott Johnston) his campaign committee filed Anthropic in the occupation field and the job title in the employer field. '
             # v10 (item C): the one counted gift whose two filings differ on employer (employer_sources.tsv), stated under rules R10/R36, which apply to both companies
             f'On Todor Markov’s {fv("empdiff_lines", "word")} gift lines to Meeks ({fv("empdiff_line_usd", "usd")} each, {fv("empdiff_date", "dlong")}) Meeks’s campaign filed Anthropic as his employer; ActBlue, which passed the gift on, filed OpenAI. '
             f'It is counted by the rule used for both companies: a gift counts when either filing lists the company. '
             f'The other leaders: Crawford and Himes (Intelligence), Moolenaar and Khanna (China committee), Tim Scott and Warren (Senate Banking, whose notice sets '
             f'a hearing with Huang for Dec. 3). Daniel Ziegler gave to {fv("ziegler_leaders", "int")} of the eight leaders. One person is one name as filed, matched by name across the committees’ filings; “also gave to” counts only gifts filed with Anthropic as employer; '
             f'names are as the filings give them; no other detail is shown. Totals per person are that person’s gifts to each member’s committees.</p></div>')
    return page(3, 'Who gave', head, table), head

# 7 ------------------------------------------------------------------ sources
def card7():
    start(CARD_SOURCES, 'head'); head = 'Sources and method'; part('body')
    s = [('Money', f'Gifts with Anthropic in the employer or occupation field, to each member’s campaign committee and joint fundraising committee, net of refunds, in the FEC filings on file Nov. 26, 2026, counted the same way for every member '
          f'(the ranking of all {fv("house_n", "int")} House members uses this basis). Where it ended up: the recipients’ own memo lines for the joint committees’ shares (Mast Victory Committee, Meeks Victory). '
          f'Of one gift to Mast’s joint committee, {fv("mast_to_party", "usd")} is reported by none of his committees; the NRCC’s own report lists it as its share of that gift (a memo line, FEC file {lit("2000696", "FEC file number, nrcc_memo_mast.tsv")}). '
          f'PAC gifts are dated the day the PAC reported sending them; individuals’ gifts the day the committee reported receiving them. '
          f'On {fv("swap_lines", "word")} of Mast’s lines ({fv("swap_usd", "usd")}; card 3) his campaign committee filed “Anthropic” in the occupation field and the job title in the employer field; they are counted. '
          f'Nvidia, by the same rule and code (which reproduce every Anthropic figure here): no gift from a person who lists Nvidia as employer in the {fv("six_committees_n", "word")} committees’ reports on file, their {lit("48", "48-hour notices (FEC Form 6)")}-hour notices, or the gifts ActBlue and WinRed report passing on, through {fv("conduit_through", "dlong")}. '
          f'Nvidia’s PAC: its statement of organization and its one report, through {fv("nvpac_through", "dshort")} (FEC files {lit("2009877", "FEC file number, nvpac.tsv")} and {lit("2022059", "FEC file number, nvpac.tsv")}). '
          f'Trade groups’ PACs: their own reports and the campaigns’ receipts; member lists as saved {fv("lists_saved", "dlong")}, which do not say when a company joined.'),
         ('The interview', 'The joint letters of Mast, Moolenaar and Crawford to Jensen Huang: the first, dated Nov. 4 and released Nov. 5, asked for a closed-door briefing on Nov. 18; the second, of Nov. 12, '
          f'asked for the Dec. 1 interview or a subpoena. The chairmen’s statement of Nov. 23 and Meeks’s release of Nov. 24, from the committees’ sites; Nvidia’s reports to the Securities and Exchange Commission (Form {lit("8", "SEC form number, 8-K")}-K) for Huang’s resignation (Nov. 11, 2026) and reinstatement (Nov. 22). The Nov. 12 letter is a scan; the words quoted were read against the scanned letter’s image. Senate Banking’s notice gives its Dec. 3 hearing with Huang.'),
         ('Bills and votes', f'Congress’s bill status records (govinfo.gov) for the bills on card {lit(str(CARD_BILLS), "card number")}: sponsors, cosponsors, the committee’s recorded votes. Lobbying reports: Senate filings '
          f'for Anthropic and for Nvidia that name each bill or its Senate companion (a report naming only the companion counts), read twice, separately (card {lit(str(CARD_BILLS), "card number")}).'),
         ('Words and contacts', 'Quotations word for word from saved pages (committee releases, Roll Call, Fox News, the Hudson Institute, Axios via its reader and Yahoo Finance, the Majority Leader’s recap, '
          'Fortune, Reuters as republished by Dunya News, the Sept. 18 letter) and from the posts on X collected for this record.'),
         ('Ads', f'Public First Action’s July 17 release says it will run ads on the records of {fv("pfa_stated_n", "int")} Republicans and lists {fv("pfa_listed_n", "int")}, Mast among them. '
          f'Anthropic announced {lit("$20 million", "page:anthropic-publicfirst-20260721.html")} for the group on Feb. 12, 2026 and {lit("$20 million", "page:anthropic-publicfirst-20260721.html")} more on July 21. '
          f'Google’s political ads report: the group’s video, {fv("ad_start", "dshort")} to {fv("ad_end", "dlong")}, {fv("ad_min", "usd")} to {fv("ad_max", "usd")} spent, aimed at {fv("ad_zips", "int")} zip codes; by the Census Bureau’s district-by-zip table all are wholly or partly in his district ({fv("ad_zips_whole", "int")} wholly). '
          f'The stations’ public files at the FCC (West Palm Beach market): {fv("tv_ordered_n", "int")} TV spots ordered ({fv("tv_ordered_usd", "usd")} gross); invoices show {fv("tv_aired_n", "int")} aired ({fv("tv_aired_usd", "usd")}), {fv("tv_first_air", "dshort")}–{_reg(str(date.fromisoformat(F["tv_last_air"]).day), "literal", "day of fact tv_last_air", "")}; one station’s invoice is not on file.'),
         ('Lobbyists', f'Their own gift reports to Congress (lda.gov, Jan. 2023 to June 2026), the firms’ registrations and quarterly reports naming lobbyists per client, '
          f'and the committees’ FEC reports; all {fv("lob_confirm_n", "int")} counted gifts re-read. '
          # v12 (L v3 in_doubt.tsv): the lines in doubt, by amount and side, no names
          f'{fv("doubt_n", "word").capitalize()} lines to Mast carry a name matching a lobbyist at a firm registered for Nvidia ({fv("doubt_nvidia_usd", "usd")}) or for Anthropic ({fv("doubt_anthropic_usd", "usd")}) but no employer; neither is counted.'),
         ('Not shown', 'Why anyone gave or acted; what was said at the roundtable, the trip or the interview; who attended on May 4. Givers appear only as their filings show them.')]
    body = '<div class="box">' + ''.join(f'<div class="src"><b>{esc(a)}.</b> {b}</div>' for a, b in s) + '</div>'
    return page(CARD_SOURCES, 'Sources', head, body), head

def main():
    cards = [fn() for fn in (card1, card2, card6, card_gifts, card_lobby, card3, card5, card4, card7)]   # v9 order: lead, timeline, givers, every gift, lobbyists, bills, contacts, words, sources
    assert len(cards) == N
    jobs, text = [], []
    for i, (h, head) in enumerate(cards, 1):
        p = OUT / f'hfac-{i}.html'; p.write_text(h)
        vis = re.sub(r'<style>.*?</style>', '', h, flags=re.S); vis = re.sub(r'<[^>]+>', ' ', vis); vis = html.unescape(re.sub(r'\s+', ' ', vis)).strip()
        text.append((i, head, vis)); jobs.append({'html': str(p), 'png': str(OUT / f'hfac-{i}.png'), 'width': 430, 'height': None, 'scale': 3})
    (OUT / 'jobs.json').write_text(json.dumps(jobs, indent=1))
    for name, hdr, rows in (('bar_labels.tsv', ['card', 'bar', 'value_usd', 'label'], BAR_LABELS),
                            ('cards_text.tsv', ['card', 'headline', 'text'], text),
                            ('card_numbers.tsv', ['card', 'part', 'printed', 'kind', 'ref', 'fmt'], NUMS),
                            ('dots.tsv', ['member', 'date', 'usd', 'filing_tran', 'shape'], DOTS)):
        with open(OUT / name, 'w', newline='') as f:
            w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(hdr); w.writerows(rows)
    for i, head, _ in text: print(i, head)
if __name__ == '__main__':
    main()
