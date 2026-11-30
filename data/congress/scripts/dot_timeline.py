#!/usr/bin/env python3
"""The dot timeline with landmarks: one general figure for every set's record card (owner, 2026-11-28: "warner is missing the really
beautiful dot timelines that you have had on many other card sets. he should have that one. everyone should. that figure should also be
marked with different kinds of dots showing landmark events, like bills introduced, major statements made, etc. that coincide with
donations"; CLAUDE.md "Every set carries the dot timeline"; rulings.tsv R84).

  figure(key, c, entries, head, labels, B) -> dict(svg, legend, markers, problems, height)

Data: the set's record_card.tsv rows (entries, loaded and re-checked by scripts/record_cards.py) and the builder's counted gifts (c["emp"]).
Nothing is typed here: every marker names its record row (seq, source_table, source_row) in data attributes of the SVG, so the check
(scripts/a8dot_checks.py, D1) can re-read it from the built card.

Bands, on one time axis that runs from the month before the first dated item to the month after the last, with month ticks:
  running total of the employees' gifts (step line, end value); each gift as a dot sized by amount (ring = to a joint fundraising
  committee; a gift given back drawn as a dashed empty circle at the refund's date); Anthropic's PAC (square) and its lobbyists (diamond);
  then the landmarks, in two lanes by who acted (the member and his office; Anthropic), each KIND its own shape (identity never by colour
  alone; colour only repeats the lane): KINDS below. A row dated to the month only is drawn as the empty shape over a bracket spanning
  the month. Posts are a bar from the first to the last post with a tick per post.
Labels: at most four landmarks are labelled on the figure, each with a dashed guide through the gift band: the rows named by
record_card_text.tsv "(label)" rows when the set has them (the session's choice, each naming its record row), else by this rule: the
headline's anchor row first, then the first row of each kind in the order floor/hearing, company event, bill, lobbying report, ads,
contact, election. A label is placed in the first of four rows where it collides with no other label and crosses no guide; one that
fits nowhere is left off and reported. The headline's window (record_card.tsv head row: date < gift date <= date_to) is shaded and
bracketed with its computed sum.
"""
from __future__ import annotations
import csv, datetime as dt, json, math, re
from pathlib import Path

M = Path(__file__).resolve().parents[1] / "research" / "money-trace-20261126"

# kind, legend words, shape, tags (record rows of kind rec/anth); order = legend order
KINDS = [
    ("bill", "Bill introduced or cosponsored", "tri_up", {"BILL", "COSPONSOR", "DRAFT"}),   # COSPONSOR, DRAFT: Warner v12 (the legend adds "or released in draft" when a DRAFT row is drawn)
    ("floor", "Floor statement or hearing", "tri_down", {"FLOOR", "HEARING", "TESTIMONY", "TRANSCRIPT", "QUESTIONS"}),
    ("contact", "Letter, public statement or contact", "plus", {"LETTER", "HE SAYS", "SHE SAYS", "PRESS", "MEETING", "CONTACT", "REPLY", "OP-ED",
                                                            "NEWSLETTER", "RELEASE", "VIDEO", "PLEDGE", "FORUM", "SUMMIT", "VISIT", "TRAVEL",
                                                            "EVENT", "STATEMENT"}),
    ("vote", "Recorded vote", "box", {"VOTE"}),          # A8 Sullivan v1: a roll call the saved Senate page shows (senate-rollcall rows)
    ("lobbying", "Anthropic lobbying report naming the bill", "doc", {"LOBBYING"}),
    ("company", "Anthropic announcement or company event", "star", {"ANTHROPIC", "SHARES", "PILOT", "AMAZON", "PACKAGE", "NETWORK"}),
    ("ads", "Ads by a committee in the network", "pent", {"ADS"}),
    ("outside", "Outside committee in the race: money in", "hex", {"OUTSIDE"}),   # A8 Sullivan v1: a counted gift or memo-line money reaching an outside spender
    ("posts", "Posts on X, first to last", "span", {"POSTS"}),
    ("election", "Election", "flag", {"ELECTION", "ENDORSED"}),
    ("other", "Other dated record", "circle_o", set()),
]
KIND_OF_TAG = {t: k for k, _, _, ts in KINDS for t in ts}
SHAPE = {k: s for k, _, s, _ in KINDS}
LEGEND = {k: w for k, w, _, _ in KINDS}
LABEL_ORDER = ["floor", "company", "bill", "lobbying", "ads", "contact", "election"]
MONEY_SHAPE = {"GIFT": "gift", "GIFTS": "gift", "SHARE": "gift", "SHARES": "gift", "REFUND": "refund", "PAC": "pac", "LOBBYIST": "lob", "LOBBYISTS": "lob"}
GIFT_TAGS = ("GIFT", "GIFTS", "SHARE", "SHARES")   # SHARE(S): a gift row built from the member's committees' share lines of a gift to a shared joint committee (R94)


def is_jfc(g: dict) -> bool:
    """A gift to ANY joint fundraising committee, own or shared, is ringed (audit a7-167 finding 4): a gift to the member's own joint committee
    (joint), or his committees' share of a gift to a joint committee shared with other candidates (extra_kind share)."""
    return bool(g.get("joint")) or g.get("extra_kind") == "share"


def ring_phrase(key: str, rings: list[dict], pronoun: str, B) -> str:
    """The ring's legend entry, true of the joint committees drawn (Rounds v6, audit a7-192 finding 2, G331): the member's own joint committees
    by the recipients their reports show transfers to (jfc_all/jfc_participants.tsv, transferred > 0: only his own committees, or his and
    others, named), and the shares of a gift to a joint committee shared with other candidates. "shared with other committees" was untrue of
    Rounds Victory Committee, whose transfers go only to his campaign and his leadership PAC."""
    pp = [r for r in csv.DictReader(open(M / "jfc_all" / "jfc_participants.tsv", encoding="utf-8"), delimiter="\t") if float(r["transferred"] or 0) > 0]
    joint_ids = set((json.loads((M / "races.json").read_text(encoding="utf-8")).get(key) or {}).get("joint") or [])
    own_names = {g.get("committee", "").upper() for g in rings if g.get("joint") and g.get("extra_kind") != "share"}
    own = {}
    for r in pp:
        if r["jfc_id"] in joint_ids and r["jfc_name"].upper() in own_names:
            own.setdefault(r["jfc_id"], []).append(r)
    assert len(own) == len(own_names), (key, "ring legend: an own joint committee drawn has no transfers in jfc_participants.tsv", own_names, sorted(own))
    his = pronoun
    parts = []
    def mine(rs):
        k = {r["kind"] for r in rs if r["kind"].startswith("member's")}
        return (f"{his} campaign and leadership PAC" if k == {"member's campaign committee", "member's leadership PAC"} else
                f"{his} campaign" if k == {"member's campaign committee"} else f"{his} leadership PAC" if k else f"{his} committees")
    def other_names(rs):
        ns = [("the " + r["recipient_name"]) if r["recipient_name"] in ("NRSC", "DSCC", "NRCC", "DCCC") else B.pretty(r["recipient_name"])
              for r in sorted(rs, key=lambda r: -float(r["transferred"])) if not r["kind"].startswith("member's")]
        return ns
    descs = []
    for j, rs in sorted(own.items()):
        on = other_names(rs)
        if not on:
            descs.append(f"whose reports show transfers only to {mine(rs)}")
        else:
            k = {r["kind"] for r in rs}
            items = ([f"{his} campaign"] if "member's campaign committee" in k else []) + ([f"{his} leadership PAC"] if "member's leadership PAC" in k else []) + on
            descs.append("whose reports show transfers to " + ", ".join(items[:-1]) + " and " + items[-1])
    if descs:
        if len(descs) == 1 and len(joint_ids) <= 1:
            parts.append(f"gift to {his} joint fundraising committee, {descs[0]}")
        elif len(descs) == 1:      # J1 (audit a7-160): a member with several own joint committees: the one drawn is named
            parts.append(f"gift to {B.pretty(next(iter(own.values()))[0]['jfc_name'])}, one of {his} joint fundraising committees, {descs[0]}")
        else:
            nm = [B.pretty(rs[0]["jfc_name"]) for _, rs in sorted(own.items())]
            parts.append("gift to " + " or ".join(f"{n} ({d})" for n, d in zip(nm, descs)))
    if any(g.get("extra_kind") == "share" for g in rings):
        parts.append(f"{his} committees’ share of a gift to a joint fundraising committee shared with other candidates")
    return "dot with a ring: " + "; or ".join(parts)


# Rounds v7 (audit a7-196 finding 1, G338): a VIDEO row in the lane of groups Anthropic funds (record kind "net") is a video by a committee in the
# network, drawn as the ads kind; before, every VIDEO row was drawn as "Letter, public statement or contact" (Moody's July 13: Public First Action's
# unlisted upload). A VIDEO row of the member's own (kind "rec") stays a public statement. The ads legend names what is drawn (ads_legend_word).
NET_VIDEO_TAGS = {"VIDEO"}


def kind_of(r: dict) -> str:
    if r["kind"] == "money":
        return MONEY_SHAPE.get(r["tag"], "other")
    if r.get("kind") == "net" and r["tag"].upper() in NET_VIDEO_TAGS:
        return "ads"
    return KIND_OF_TAG.get(r["tag"].upper(), "other")


def ads_legend_word(tags: set) -> str:
    """The ads kind's legend words, true of the rows drawn with it: ads (ADS: a spending record or an ad-library entry), videos (VIDEO: an upload
    not shown to have run as an ad), or both."""
    t = {x.upper() for x in tags}
    v, a = bool(t & NET_VIDEO_TAGS), bool(t - NET_VIDEO_TAGS)
    return ("Ads or videos by a committee in the network" if v and a else "Videos by a committee in the network" if v else LEGEND["ads"])


def _d(s: str, end: bool = False) -> dt.date:
    if len(s) == 7:
        d = dt.date.fromisoformat(s + "-01")
        return (dt.date(d.year + (d.month == 12), d.month % 12 + 1, 1) - dt.timedelta(days=1)) if end else d
    return dt.date.fromisoformat(s)


def shape(sh: str, x: float, y: float, s: float, col: str, card: str, hollow: bool = False, extra: str = "") -> str:
    """One marker. s = half size. Filled unless hollow (month-only rows); the empty shapes (doc, circle_o, refund) keep a white fill."""
    f = card if hollow else col
    st = f'stroke="{col}" stroke-width="1.3" stroke-linejoin="round"' if hollow else f'stroke="{card}" stroke-width="0.9" stroke-linejoin="round"'
    P = lambda pts: f'<path d="M{" L".join(f"{a:.1f},{b:.1f}" for a, b in pts)} Z" fill="{f}" {st} {extra}/>'  # noqa: E731
    if sh == "tri_up":
        return P([(x, y - s * 1.15), (x + s * 1.05, y + s * 0.8), (x - s * 1.05, y + s * 0.8)])
    if sh == "tri_down":
        return P([(x, y + s * 1.15), (x + s * 1.05, y - s * 0.8), (x - s * 1.05, y - s * 0.8)])
    if sh == "plus":
        a, b = s * 0.38, s * 1.05
        return P([(x - a, y - b), (x + a, y - b), (x + a, y - a), (x + b, y - a), (x + b, y + a), (x + a, y + a), (x + a, y + b),
                  (x - a, y + b), (x - a, y + a), (x - b, y + a), (x - b, y - a), (x - a, y - a)])
    if sh == "star":
        pts = [(x + (s * 1.3 if i % 2 == 0 else s * 0.55) * math.sin(i * math.pi / 5), y - (s * 1.3 if i % 2 == 0 else s * 0.55) * math.cos(i * math.pi / 5)) for i in range(10)]
        return P(pts)
    if sh == "pent":
        return P([(x + s * 1.12 * math.sin(i * 2 * math.pi / 5), y - s * 1.12 * math.cos(i * 2 * math.pi / 5)) for i in range(5)])
    if sh == "doc":   # a report: an upright sheet with two text lines
        w, h = s * 1.5, s * 2.0
        dash = ' stroke-dasharray="1.6 1.2"' if hollow else ""
        return (f'<g {extra}><rect x="{x - w / 2:.1f}" y="{y - h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="0.8" fill="{card}" stroke="{col}" stroke-width="1.3"{dash}/>'
                f'<line x1="{x - w / 2 + 1.6:.1f}" y1="{y - 0.9:.1f}" x2="{x + w / 2 - 1.6:.1f}" y2="{y - 0.9:.1f}" stroke="{col}" stroke-width="0.9"/>'
                f'<line x1="{x - w / 2 + 1.6:.1f}" y1="{y + 1.6:.1f}" x2="{x + w / 2 - 1.6:.1f}" y2="{y + 1.6:.1f}" stroke="{col}" stroke-width="0.9"/></g>')
    if sh == "flag":
        return (f'<g {extra}><line x1="{x:.1f}" y1="{y + s * 1.1:.1f}" x2="{x:.1f}" y2="{y - s * 1.3:.1f}" stroke="{col}" stroke-width="1.3"/>'
                f'<path d="M{x:.1f},{y - s * 1.3:.1f} L{x + s * 1.35:.1f},{y - s * 0.8:.1f} L{x:.1f},{y - s * 0.3:.1f} Z" fill="{f}" stroke="{col}" stroke-width="1"/></g>')
    if sh == "box":   # a ballot: a square with a tick (A8 Sullivan v1)
        return (f'<g {extra}><rect x="{x - s:.1f}" y="{y - s:.1f}" width="{2 * s:.1f}" height="{2 * s:.1f}" rx="0.8" fill="{f}" stroke="{col if hollow else card}" stroke-width="{1.3 if hollow else 0.9}"/>'
                f'<path d="M{x - s * 0.55:.1f},{y:.1f} L{x - s * 0.1:.1f},{y + s * 0.5:.1f} L{x + s * 0.6:.1f},{y - s * 0.55:.1f}" fill="none" stroke="{col if hollow else card}" stroke-width="1.2"/></g>')
    if sh == "hex":   # an outside committee (A8 Sullivan v1)
        return P([(x + s * 1.1 * math.cos(math.pi / 6 + i * math.pi / 3), y + s * 1.1 * math.sin(math.pi / 6 + i * math.pi / 3)) for i in range(6)])
    if sh == "circle_o":
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{s:.1f}" fill="{card}" stroke="{col}" stroke-width="1.4" {extra}/>'
    if sh == "gift":
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{s:.2f}" fill="{col}" stroke="{card}" stroke-width="1" {extra}/>'
    if sh == "ring":
        return (f'<g {extra}><circle cx="{x:.1f}" cy="{y:.1f}" r="{s:.2f}" fill="{card}" stroke="{col}" stroke-width="1.7"/>'
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{max(1.2, s - 2.6):.2f}" fill="{col}"/></g>')
    if sh == "refund":
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{s:.2f}" fill="{card}" stroke="{col}" stroke-width="1.3" stroke-dasharray="2 1.6" {extra}/>'
    if sh == "pac":
        return f'<rect x="{x - s:.1f}" y="{y - s:.1f}" width="{2 * s:.1f}" height="{2 * s:.1f}" rx="1.2" fill="{col}" stroke="{card}" stroke-width="1" {extra}/>'
    if sh == "lob":
        return f'<path d="M{x:.1f},{y - s:.1f} L{x + s:.1f},{y:.1f} L{x:.1f},{y + s:.1f} L{x - s:.1f},{y:.1f} z" fill="{col}" stroke="{card}" stroke-width="1" {extra}/>'
    if sh == "span":
        return (f'<g {extra}><rect x="{x - s * 1.6:.1f}" y="{y - 2.2:.1f}" width="{s * 3.2:.1f}" height="4.4" rx="2.2" fill="{col}" fill-opacity="0.35"/>'
                f'<line x1="{x - s:.1f}" y1="{y - 3.6:.1f}" x2="{x - s:.1f}" y2="{y + 3.6:.1f}" stroke="{col}" stroke-width="1.3"/>'
                f'<line x1="{x + s:.1f}" y1="{y - 3.6:.1f}" x2="{x + s:.1f}" y2="{y + 3.6:.1f}" stroke="{col}" stroke-width="1.3"/></g>')
    raise ValueError(sh)


def icon(sh: str, col: str, card: str, hollow: bool = False, w: int = 12) -> str:
    """The same shape as a small inline SVG, for the legend and the dated rows' bullets."""
    s = {"gift": 4.2, "ring": 4.6, "refund": 4.2, "pac": 3.6, "lob": 4.4, "span": 3.2, "doc": 3.6}.get(sh, 3.9)
    return f'<svg class="ic" width="{w}" height="12" viewBox="0 0 {w} 12" data-legend="{sh}">{shape(sh, w / 2, 6, s, col, card, hollow)}</svg>'


def _months(d0: dt.date, d1: dt.date) -> list[dt.date]:
    out, m = [], dt.date(d0.year, d0.month, 1)
    while m <= d1:
        out.append(m)
        m = dt.date(m.year + (m.month == 12), m.month % 12 + 1, 1)
    return out


def _floor_dates(r: dict) -> list[dt.date]:
    ids = r["source_row"].split(";")
    p = M / "ties_cards_extra.tsv"
    ds = [dt.date.fromisoformat(x["date"]) for x in csv.DictReader((l for l in open(p, encoding="utf-8") if not l.startswith("#")), delimiter="\t")
          if x["key"] == r["key"] and x["row_id"] in ids and x["date"]]
    return sorted(ds)


def _lda_dates(r: dict) -> list[dt.date]:
    ids = r["source_row"].split(": ", 1)[1].split(";")
    res = {x["filing_uuid"]: x for f in sorted((M / "bills" / "pages").glob("lda-anthropic-2026-p*.json")) for x in json.load(open(f, encoding="utf-8"))["results"]}
    return sorted(dt.date.fromisoformat(res[u]["dt_posted"][:10]) for u in ids if u in res)


def points(r: dict, key: str) -> list[dt.date]:
    """The dates a landmark row stands for: one, or each date of a merged row (floor lines, lobbying reports, posts)."""
    d0, d1 = _d(r["date"]), _d(r["date_to"]) if r["date_to"] else _d(r["date"])
    if r["tag"] == "POSTS":
        try:
            import posts_cards
            po = posts_cards.load(key)
            ds = sorted(e["date"] for e in po["entries"]) if po else []
            if ds and ds[0] == d0 and ds[-1] == d1:
                return ds
        except Exception:
            pass
        return [d0, d1]
    if r["date_to"] and d1 != d0:
        if r["source_table"] == "ties_cards_extra.tsv":
            ds = _floor_dates(r)
            if ds:
                return ds
        if r["source_table"].startswith("bills/pages/lda-anthropic"):
            ds = _lda_dates(r)
            if ds:
                return ds
        return [d0, d1]
    return [d0]


GUIDE_GAP = 2.5     # clear space kept between a guide and a text box it would otherwise cross (px, each side)
_RXTXT = re.compile(r'<text x="(-?[\d.]+)" y="(-?[\d.]+)" font-family="([^"]*)" font-size="([\d.]+)" font-weight="(\d+)" [^>]*?text-anchor="(\w+)"[^>]*>(.*?)</text>', re.S)


def text_boxes(svg: str) -> list[tuple[float, float, float, float, str]]:
    """Every <text> of a figure as a box (x0, y0, x1, y1, text): width measured in the card's typefaces (alt_member_dossier_dark.tw), height
    from the font size (ascent 0.80, descent 0.24 of the size)."""
    import html as _h
    import alt_member_dossier_dark as dk
    out = []
    for x, y, fam, size, wt, anc, s in _RXTXT.findall(svg):
        x, y, size, wt = float(x), float(y), float(size), int(wt)
        s = _h.unescape(re.sub(r"<[^>]+>", "", s))
        f = "serif" if "Serif" in fam else "sans"
        w = dk.tw(s, size, wt if (f, wt) in dk.FONT_PATHS else (700 if wt >= 600 and f == "serif" else 400), f)
        x0 = x - w if anc == "end" else x - w / 2 if anc == "middle" else x
        out.append((x0, y - 0.80 * size, x0 + w, y + 0.24 * size, s))
    return out


def guide_segments(x: float, ya: float, yb: float, boxes, gap: float = GUIDE_GAP) -> list[tuple[float, float]]:
    """The pieces of a vertical guide at x from ya down to yb that cross no text box (each box widened by gap)."""
    cuts = sorted((b[1] - gap, b[3] + gap) for b in boxes if b[0] - gap <= x <= b[2] + gap and b[3] > ya and b[1] < yb)   # a box wholly above the start (the guide's own label) is not cut
    segs, y = [], ya
    for a, b in cuts:
        if a > y:
            segs.append((y, a))
        y = max(y, b)
    if yb > y:
        segs.append((y, yb))
    return [(a, b) for a, b in segs if b - a >= 3.0]


def figure(key: str, c: dict, entries: list[dict], head: dict | None, labels: list[tuple[dict, str]] | None, B) -> dict:
    CARD, ACC, ACC_D, INK, INK2, INK3, SLATE, GRID, LINE = B.CARD, B.ACC, B.ACC_D, B.INK, B.INK2, B.INK3, B.SLATE, B.GRID, B.LINE
    t, tw, usd, HALO = B.t, B.tw, B.usd, B.HALO
    PX0, PX1, W = B.PX0, B.PX1, B.BOXW
    problems: list[str] = []
    markers: list[dict] = []
    gifts = B.by_gift(c["emp"])
    grows = [r for r in entries if r["kind"] == "money" and r["tag"] in GIFT_TAGS]    # kind money: Anthropic's SHARES event row is a landmark (Warner v12)
    lmk = [r for r in entries if r["kind"] != "money"]
    money_other = [r for r in entries if r["kind"] == "money" and r["tag"] not in GIFT_TAGS]

    # the gift each dot stands for, and the record row that holds it
    def grow_of(g):
        hit = [r for r in grows if _d(r["date"]) <= g["date"] <= _d(r["date_to"] or r["date"])]
        return hit[0] if len(hit) == 1 else None
    for r in grows:
        gs = [g for g in gifts if _d(r["date"]) <= g["date"] <= _d(r["date_to"] or r["date"])]
        if abs(sum(g["usd"] for g in gs) - float(r["usd"])) >= 0.005 or len(gs) != int(r["gifts"] or 0):
            problems.append(f"gift row {r['seq']} differs from its dots: {len(gs)} dots ${sum(g['usd'] for g in gs):,.2f} vs {r['gifts']} gifts ${float(r['usd']):,.2f}")

    # time axis: the month before the first dated item to the month after the last
    ds = [g["date"] for g in gifts] + [_d(r["date"]) for r in entries] + [_d(r["date_to"] or r["date"], True) for r in entries]
    lo, hi = min(ds), max(ds)
    TA = dt.date(lo.year, lo.month, 1) if lo.day > 1 else (dt.date(lo.year - (lo.month == 1), (lo.month - 2) % 12 + 1, 1))
    TB = dt.date(hi.year + (hi.month == 12), hi.month % 12 + 1, 1)
    span_days = (TB - TA).days
    sx = lambda d: PX0 + (PX1 - PX0) * (d - TA).days / span_days  # noqa: E731
    mons = _months(TA, TB - dt.timedelta(days=1))
    pxm = (PX1 - PX0) / max(1, len(mons))
    step = 1 if pxm >= 19 else 2 if pxm * 2 >= 19 else 3 if pxm * 3 >= 19 else 12     # 2: Ricketts v12 (20 months)

    # --- labels (top rows): the headline window's bracket first, then the labelled landmarks
    LBL = 9.2
    lab_items = []        # dict(text, xs (guide xs), xm, col, kind)
    win = None
    if head and head.get("usd") and head.get("date") and head.get("date_to"):
        a0, a1 = _d(head["date"]), _d(head["date_to"])
        _burst = head.get("source_row", "").startswith("headline-burst ")   # A8 Sullivan v1: the burst is counted on the builder's gifts (by_gift, R94)
        _wg = gifts if _burst else c["emp"]
        after = sum(g["usd"] for g in _wg if a0 < g["date"] <= a1)
        if abs(after - float(head["usd"])) >= 0.005:
            problems.append(f"headline window sum {after} differs from the head row {head['usd']}")
        _gw = sorted(g["date"] for g in _wg if a0 < g["date"] <= a1)   # the label names the months of the first and last gift in the window, not the window's edges (Ricketts v9)
        m0, m1 = (_gw[0], _gw[-1]) if _gw else (a0 + dt.timedelta(days=1), a1)
        mw = B.AP[m0.month - 1] if (m0.year, m0.month) == (m1.year, m1.month) else f"{B.AP[m0.month - 1]}–{B.AP[m1.month - 1]}"
        wtext = f"{usd(after)} in {mw}"
        if head.get("source_row", "").startswith("headline-by "):     # Warner v12: the money given by the headline's date ("$129,500 by June 30")
            wtext = f"{usd(after)} by {B.md(a1, False)}"
        if _burst:                                                  # A8 Sullivan v1: "$99,000 in nine days"
            _nd = (a1 - a0).days
            wtext = f"{usd(after)} in {({7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten'}).get(_nd, str(_nd))} days"
        if head.get("source_row", "").startswith("headline-window "):   # R195 (owner, 2026-11-29): the band is the headline's window, labelled by its dates
            wtext = f"{usd(after)}, {B.md(a0 + dt.timedelta(days=1), False)}–{B.md(a1, False)}"
        _about = (head.get("source_row", "").split(" ")[0] in ("headline-window", "headline-burst", "headline-by")) or usd(after) in (head.get("text") or "")
        if _about:              # R195 (a): drawn only for the headline's own window, exactly that window
            win = dict(xa=sx(a0 + dt.timedelta(days=1)), xb=sx(a1 + dt.timedelta(days=1)), text=wtext, usd=after)
    if win is None and gifts:   # R195 (b): no headline window: the one span of at most 31 days holding at least half of the counted dollars
        _tot = sum(g["usd"] for g in gifts)
        _best = None
        for g0 in gifts:
            _in = [g for g in gifts if g0["date"] <= g["date"] <= g0["date"] + dt.timedelta(days=31)]
            _u = sum(g["usd"] for g in _in)
            if _best is None or _u > _best[0] + 0.005:
                _best = (_u, g0["date"], max(g["date"] for g in _in))
        if _best and _tot > 0 and _best[0] >= 0.5 * _tot:
            _u, b0, b1 = _best
            win = dict(xa=sx(b0), xb=sx(b1 + dt.timedelta(days=1)), usd=_u,
                       text=f"{usd(_u)}, {B.md(b0, False) if b0 == b1 else B.md(b0, False) + '–' + B.md(b1, False)} ({round(100 * _u / _tot)}% of it)")
    chosen = labels
    if chosen is None:                      # the stated rule (module doc)
        chosen = []
        anc = None
        if head and head.get("source_row", "").startswith("headline "):
            _, tab, rid, _m = head["source_row"].split()
            anc = next((r for r in lmk if r["source_table"] == tab and r["source_row"] == rid), None)
        if anc:
            chosen.append((anc, None))
        for k in LABEL_ORDER:
            if len(chosen) >= 4:
                break
            r = next((r for r in sorted(lmk, key=lambda r: r["date"]) if kind_of(r) == k and all(r is not x for x, _ in chosen)), None)
            if r:
                chosen.append((r, None))

    def default_label(r):
        ps = points(r, key)
        k = kind_of(r)
        what = {"bill": "bill", "floor": "on the floor" if r["tag"] == "FLOOR" else "hearing", "company": r["tag"].lower().replace("anthropic", "announcement"),
                "lobbying": "lobbying report names the bill", "ads": "ads", "contact": r["tag"].lower(), "election": "election", "posts": "posts", "other": r["tag"].lower()}[k]
        when = B.md(ps[0], False) if len(r["date"]) == 10 else B.my(ps[0])
        return f"{when}: {what}" + (f" ({len(ps)} days)" if len(ps) > 1 and k != "posts" else "")
    for r, txt in chosen:
        # colour repeats what the label points at: a gift row's label and guide in the gifts' accent (as its dots; Ricketts v10), Anthropic's
        # landmarks in its dark accent, the member's in slate
        _gift = r["kind"] == "money" and r["tag"] in GIFT_TAGS
        lab_items.append(dict(row=r, text=txt or default_label(r), col=ACC if _gift else ACC_D if r["kind"] == "anth" else SLATE))

    # --- lanes of landmarks: placement (x, sub-row) before the vertical layout
    lanes = [("rec", f"{c['short']} and {c['pronoun']} office", SLATE), ("anth", "Anthropic", ACC_D),
             ("net", "Groups Anthropic funds", INK2),                 # "net": Moody v1 (Public First Action's own acts; drawn only where such rows exist)
             ("out", "Outside committees in the race", INK2)]           # "out": A8 Sullivan v1 (drawn only where such rows exist)
    lanes = [ln for ln in lanes if any(r["kind"] == ln[0] for r in lmk)]
    S = 4.3
    SUBH = 11.5                                                     # sub-row spacing inside a lane
    placed_l = {}           # seq -> list of (x, sub)
    lane_rows = {}
    for lk, _, _ in lanes:
        occ: list[tuple[float, float, int]] = []
        rs = [r for r in lmk if r["kind"] == lk]
        rs.sort(key=lambda r: (r["tag"] != "POSTS", r["date"]))       # spans first
        for r in rs:
            ps = points(r, key)
            if r["tag"] == "POSTS":
                segs = [(sx(ps[0]) - 3, sx(ps[-1]) + 3)]
            elif len(r["date"]) == 7:
                segs = [(sx(_d(r["date"])), sx(_d(r["date"], True)))]
            else:
                segs = [(sx(p) - S - 1, sx(p) + S + 1) for p in ps]
            subs_r = []
            for a, b in segs:                                          # each point of a merged row finds its own sub-row
                for sub in (0, 1, -1, 2, -2, 3):
                    if all(not (a < ob and b > oa) for oa, ob, osub in occ if osub == sub):
                        break
                occ.append((a, b, sub))
                subs_r.append(sub)
            if len(subs_r) < len(ps):
                subs_r = subs_r * len(ps) if len(subs_r) == 1 else subs_r + [subs_r[-1]] * (len(ps) - len(subs_r))
            placed_l[r["seq"]] = (ps, subs_r)
        subs = sorted({s for _, _, s in occ}) or [0]
        lane_rows[lk] = (min(subs), max(subs))

    # --- vertical layout
    ROWH = 12.5
    # place label texts: rightmost guide first; each label ends at its guide (or starts at it, or is centred on it), in the first of six rows
    # where it overlaps no label of its row, covers no guide coming down from a row above, and its own guides cross no label below
    lrows: list[list[tuple[float, float]]] = [[] for _ in range(6)]
    guides_by_row: list[list[float]] = [[] for _ in range(6)]
    draw_labels = []
    pend = []
    for it in lab_items:
        ps, _sub = placed_l.get(it["row"]["seq"], ([_d(it["row"]["date"])], [0]))
        gx = [sx(p) if len(it["row"]["date"]) == 10 else sx(p) + pxm / 2 for p in ps]
        if it["row"]["tag"] == "POSTS":
            gx = [sx(ps[0])]
        pend.append((it, gx))
    for it, gx in sorted(pend, key=lambda z: -max(z[1])):
        got = None
        full = tw(it["text"], LBL, 600) + 2
        forms = [[it["text"]]]
        if full > 0.42 * (PX1 - PX0):                 # a long label may break into two lines (its guide leaves the lower line)
            ws_ = it["text"].split()
            cut = min(range(1, len(ws_)), key=lambda k: abs(tw(" ".join(ws_[:k]), LBL, 600) - tw(" ".join(ws_[k:]), LBL, 600)))
            forms.append([" ".join(ws_[:cut]), " ".join(ws_[cut:])])
        for lines in forms:
            w = max(tw(l, LBL, 600) for l in lines) + 2
            opts = [max(gx) + 3 - w, min(gx) - 3, (min(gx) + max(gx)) / 2 - w / 2]
            opts = [x for x in opts if 4.0 <= x <= W - 4 - w] or [max(4.0, min((min(gx) + max(gx)) / 2 - w / 2, W - 4 - w))]
            k = len(lines)
            for row in range(6 - k + 1):
                last = row + k - 1
                for x0 in opts:
                    hit = any(not (x0 + w + 6 < a or x0 - 6 > b) for rr in range(row, last + 1) for a, b in lrows[rr])
                    crosses = any(x0 - 3 <= g <= x0 + w + 3 for rr in range(last) for g in guides_by_row[rr])
                    blocks = any(a - 3 <= g <= b + 3 for rr in range(last + 1, 6) for a, b in lrows[rr] for g in gx)
                    if not hit and not crosses and not blocks:
                        got = (row, x0, w, lines); break
                if got:
                    break
            if got:
                break
        if got is None:
            problems.append(f"label left off (no room): {it['text']}")
            continue
        row, x0, w, lines = got
        for rr in range(row, row + len(lines)):
            lrows[rr].append((x0, x0 + w))
        guides_by_row[row + len(lines) - 1] += gx
        draw_labels.append((dict(it, lines=lines), x0, w, row + len(lines) - 1, gx))
    if draw_labels:                                   # drop empty rows at the top
        r0 = min(r - len(it["lines"]) + 1 for it, x0, w, r, gx in draw_labels)
        draw_labels = [(it, x0, w, r - r0, gx) for it, x0, w, r, gx in draw_labels]
    nrow = 1 + max([r for *_, r, _ in draw_labels] + [-1])
    y_lab0 = 11.0
    y_top = y_lab0 + ROWH * nrow + (16 if nrow else 6)            # baseline of the running-total title
    ch = 74
    y_c0 = y_top + 8                                               # top of the running-total area
    y0 = y_c0 + ch                                                 # its base line
    # the headline window's bracket: on the title line when it fits between the title and the end value, else its own line above
    title_w = tw("Running total of employees’ gifts", 9.5, 600)
    end_w = tw(usd(c["emp_usd"]), 14.5, 700, "serif")
    if win:
        ww = tw(win["text"], LBL, 700) + 2
        wx = max(PX0 + title_w + 8, min((win["xa"] + win["xb"]) / 2 - ww / 2, PX1 - end_w - 8 - ww))
        if wx + ww > PX1 - end_w - 6 or wx < PX0 + title_w + 6:
            y_top += 14; y_c0 += 14; y0 += 14
            wx = max(PX0, min((win["xa"] + win["xb"]) / 2 - ww / 2, PX1 - ww))
            win["y"] = y_top - 21
        else:
            win["y"] = y_top
        win["x"], win["w"] = wx, ww
    dense = len(gifts) > 30
    scale = 0.060 if dense else 0.074
    refunds_all = [r for r in money_other if r["tag"] == "REFUND"]
    # a refund of part of a counted gift is already netted from that gift's dot: drawing it again as a dashed dot let a reader subtract it
    # twice (audit a7-163, Warner Aug. 6 / Oct. 5). Only a refund of a gift that is not counted (row "... it is not counted") is drawn.
    refunds = [r for r in refunds_all if "it is not counted" in r["text"]]
    netted = [r for r in refunds_all if r not in refunds]
    conventions = []
    for r in netted:
        rd = _d(r["date"])
        gr = [x for x in grows if "(net of the refund of " in x["text"] and _d(x["date"]) <= rd]
        gr = gr[-1] if gr else None
        if gr and int(gr["gifts"] or 0) == 1:
            conventions.append(f"The {B.md(_d(gr['date']), False)} gift is drawn net, at {usd(float(gr['usd']))}: {usd(-float(r['usd']))} of it was given back on {B.md(rd, False)}.")
        elif gr:
            conventions.append(f"The gifts of {B.rng(_d(gr['date']), _d(gr['date_to'] or gr['date']))} are drawn net of {usd(-float(r['usd']))} given back on {B.md(rd, False)}.")
        else:
            problems.append(f"a netted refund row {r['seq']} has no gift row that says it is net of it")
    items = [dict(g, _ref=False) for g in gifts] + [dict(date=_d(r["date"]), usd=-float(r["usd"]), _ref=True, _row=r) for r in refunds]

    # Rounds v6 (audit a7-192 finding 1, G330): a dot stands at its gift's date (the middle of that day); gifts that would overlap are
    # stacked above and below the strip's line, never moved sideways (the dense sets' sideways offsets of up to 9 px put May 12 left of
    # April 29 and June 1 near June 15 on Rounds' axis). Checked by a7_text_checks G330a (band) and G330b (date order).
    half_day = (PX1 - PX0) / span_days / 2

    def swarm(y):
        out = []
        for it in sorted(items, key=lambda i: (i["date"], -i["usd"])):
            r = max(2.6, min(10.5, scale * math.sqrt(it["usd"])))
            cx = max(PX0 + r, min(PX1 - r, sx(it["date"]) + half_day))
            cy = y
            for k in range(400):
                cy = y + (0 if k == 0 else ((k + 1) // 2) * 1.2 * (1 if k % 2 else -1))
                if all(math.hypot(cx - px, cy - py) >= r + pr + 1.0 for px, py, pr, _ in out):
                    break
            out.append((cx, cy, r, it))
        return out
    probe = swarm(0)
    dlo = min([py - pr for _, py, pr, _ in probe] + [-6]); dhi = max([py + pr for _, py, pr, _ in probe] + [6])
    y_dots = y0 + 24 + max(8, -dlo)
    y_after = y_dots + max(8, dhi) + 4
    sw = swarm(y_dots)                                             # the dots' places, once: the gift guides end at them (Ricketts v10)
    pacs = [r for r in money_other if r["tag"] == "PAC"]
    lobs = [r for r in money_other if r["tag"] in ("LOBBYIST", "LOBBYISTS")]
    has_m = bool(pacs or lobs)
    # Rounds v6 (audit a7-192 finding 3, G332): one marker per dated gift on the PAC and lobbyist line, at its own date; a row of several
    # gifts (lobbyists of one month) draws each one (the June 11 diamond stood for gifts of June 11 and June 30). Markers that would overlap
    # are stacked above and below the line, never moved sideways.
    pm_items = []           # (row, shape, date, usd)
    for r in lobs + pacs:
        sh = "pac" if r["tag"] == "PAC" else "lob"
        a_, b_ = _d(r["date"]), _d(r["date_to"] or r["date"])
        src = c.get("pac") if sh == "pac" else c.get("lob")
        gs_ = sorted((g for g in (src or []) if a_ <= g["date"] <= b_), key=lambda g: g["date"])
        n_items = 1 if sh == "pac" else len([x for x in r["source_row"].split(";") if x])
        if sh == "lob" and len(gs_) == n_items and abs(sum(g["usd"] for g in gs_) - float(r["usd"])) < 0.005:
            pm_items += [(r, sh, g["date"], g["usd"]) for g in gs_]
        else:
            if sh == "lob" and n_items > 1:
                problems.append(f"lobbyist row {r['seq']}: {len(gs_)} gifts in the builder's lobbyist gifts for {n_items} items; drawn as one marker")
            pm_items.append((r, sh, _d(r["date"]), float(r["usd"])))
    pm_pos = []             # (row, shape, date, usd, x, dy, rad)
    for r, sh, d_, v in sorted(pm_items, key=lambda z: z[2]):
        rad = max(3.2, min(7.0 if sh == "pac" else 7.5, 0.085 * math.sqrt(v)))
        gx = sx(d_) + half_day
        dy = 0.0
        for k in range(200):
            dy = 0.0 if k == 0 else ((k + 1) // 2) * 1.2 * (1 if k % 2 else -1)
            if all(math.hypot(gx - ux, dy - uy) >= rad + ur + 1.0 for _, _, _, _, ux, uy, ur in pm_pos):
                break
        pm_pos.append((r, sh, d_, v, gx, dy, rad))
    pm_up = max([0.0] + [-(dy - rad) - 7 for *_, dy, rad in pm_pos])       # room above the line beyond the usual
    pm_dn = max([0.0] + [dy + rad - 7 for *_, dy, rad in pm_pos])
    y_m = y_after + 26 + pm_up if has_m else y_after
    y_lane = {}
    yy = (y_m + 12 + pm_dn) if has_m else y_after
    for lk, _, _ in lanes:
        a, b = lane_rows[lk]
        yy += 15                                                  # lane title baseline
        y_lane[lk] = (yy, yy + 9 + (-a) * SUBH)                     # (title baseline, centre line of sub-row 0)
        yy = y_lane[lk][1] + b * SUBH + 9
    y_axis = yy + 4
    H = y_axis + 26

    el: list[str] = []
    # headline window: shading through the running total and the gift band, and its bracket
    if win:
        el.append(f'<rect x="{win["xa"]:.1f}" y="{y_c0 - 4:.1f}" width="{win["xb"] - win["xa"]:.1f}" height="{y_after - y_c0 + 4:.1f}" fill="{ACC}" fill-opacity="0.075" data-window="1"/>')
        by = y_c0 - 4
        el.append(f'<path d="M{win["xa"]:.1f},{by + 3:.1f} L{win["xa"]:.1f},{by:.1f} L{win["xb"]:.1f},{by:.1f} L{win["xb"]:.1f},{by + 3:.1f}" fill="none" stroke="{ACC_D}" stroke-width="1.1"/>')
        if win["y"] != y_top:      # text on its own line: a short leader down to the bracket
            el.append(f'<line x1="{(win["xa"] + win["xb"]) / 2:.1f}" y1="{win["y"] + 3:.1f}" x2="{(win["xa"] + win["xb"]) / 2:.1f}" y2="{by:.1f}" stroke="{ACC_D}" stroke-width="0.8"/>')
        el.append(t(win["x"], win["y"], win["text"], LBL, ACC_D, 700, extra=HALO + ' data-window-label="1"'))
    # month grid and axis
    for i, m in enumerate(mons + [TB]):
        gx = sx(m)
        major = m.month == 1
        el.append(f'<line x1="{gx:.1f}" y1="{y_c0:.1f}" x2="{gx:.1f}" y2="{y_axis:.1f}" stroke="{LINE if major else GRID}" stroke-width="{0.9 if major else 0.6}"/>')
    el.append(f'<line x1="{PX0}" y1="{y_axis:.1f}" x2="{PX1}" y2="{y_axis:.1f}" stroke="{LINE}" stroke-width="1"/>')
    first_lab = True
    for i, m in enumerate(mons):
        if (m.month - 1) % step and (i or step > 1):
            continue
        # a month's label stands over its own month (Ricketts v12: with step 3 the label was centred over three months, so "Jan" stood
        # over February and the Feb. 12 guide read as January); step 1 is unchanged
        cx = sx(m) + pxm / 2 if step < 12 else sx(m) + 2
        if step < 12:
            el.append(t(cx, y_axis + 11, B.MON[m.month - 1], 8.4, INK3, 400, "middle"))
        if m.month == 1 or i == 0 or (step > 1 and first_lab):
            el.append(t(cx if step < 12 else sx(m) + 2, y_axis + 21 if step < 12 else y_axis + 11, str(m.year), 8.6, INK2, 700, "middle" if step < 12 else "start"))
        first_lab = False
    # guides of labelled landmarks (behind the marks). A landmark's guide runs to its marker in its lane; a GIFT row has no lane, so its
    # guide ends at the top of that gift's dot (Ricketts v10: the Oct. 5 guide ran on to the axis, through the end value and past the lobbying
    # icons it seemed to point at). The guides are drawn last into a slot here, broken wherever they would cross a text box (GUIDE_GAP).
    guide_specs = []        # (seq, x, y_from, y_to, col)
    guide_end = {}
    for it, x0, w, row, gx in draw_labels:
        lk = it["row"]["kind"]
        ps, subs_r = placed_l.get(it["row"]["seq"], ([], [0]))
        ly = y_lab0 + ROWH * row
        gx_drawn, yl = [], None
        for gi, g in enumerate(gx):
            if lk == "money" and it["row"]["tag"] in GIFT_TAGS:
                a_, b_ = _d(it["row"]["date"]), _d(it["row"]["date_to"] or it["row"]["date"])
                dots_ = [(cx, cy, rr) for cx, cy, rr, x in sw if not x["_ref"] and a_ <= x["date"] <= b_]
                if not dots_:
                    problems.append(f"a gift label has no dot: {it['text']}")
                    continue
                hit_ = [z for z in dots_ if abs(z[0] - g) <= z[2]] or [min(dots_, key=lambda z: abs(z[0] - g))]
                g = min(hit_, key=lambda z: z[1] - z[2])[0]
                yl = min(z[1] - z[2] for z in hit_ if abs(z[0] - g) <= z[2]) - 1.5
            elif lk == "money":
                yl = y_m - 9
            else:
                yl = y_lane.get(lk, (0, y_axis))[1] + (subs_r[gi] if gi < len(subs_r) else subs_r[0]) * SUBH - 6
            guide_specs.append((it["row"]["seq"], g, ly + 3, yl, it["col"]))
            gx_drawn.append(g)
        if len(gx_drawn) > 1:
            el.append(f'<line x1="{min(gx_drawn):.1f}" y1="{ly + 3:.1f}" x2="{max(gx_drawn):.1f}" y2="{ly + 3:.1f}" stroke="{it["col"]}" stroke-width="0.9" stroke-opacity="0.7"/>')
        guide_end[it["row"]["seq"]] = yl
    el.append("\x00GUIDES\x00")
    # running total
    total = c["emp_usd"]
    pre = float(c.get("emp_pre") or 0)
    if total > 0:
        Y = lambda v: y0 - ch * (v / total)  # noqa: E731
        for frac in (0.5, 1.0):
            el.append(f'<line x1="{PX0}" y1="{Y(total * frac):.1f}" x2="{PX1}" y2="{Y(total * frac):.1f}" stroke="{GRID}" stroke-width="0.8"/>')
            el.append(t(PX0 - 4, Y(total * frac) + 3, B.axis_usd(total * frac), 8.5, INK3, 400, "end"))
        el.append(t(PX0 - 4, y0 + 3, "$0", 8.5, INK3, 400, "end"))
        run = pre
        pts = [(sx(TA), Y(run))]
        for g in sorted(gifts, key=lambda g: g["date"]):
            gx = sx(g["date"]); pts.append((gx, Y(run))); run += g["usd"]; pts.append((gx, Y(run)))
        end_x = sx(max(g["date"] for g in gifts)) if gifts else sx(TA)
        end_x = min(PX1, end_x + 6)
        pts.append((end_x, Y(run)))
        p = " ".join(f"{'M' if i == 0 else 'L'}{x:.1f},{y:.1f}" for i, (x, y) in enumerate(pts))
        el.append(f'<path d="{p} L{end_x:.1f},{y0:.1f} L{pts[0][0]:.1f},{y0:.1f} Z" fill="url(#dtarea)"/>')
        el.append(f'<path d="{p}" fill="none" stroke="{ACC}" stroke-width="2" stroke-linejoin="round"/>')
        # Sullivan v7 (audit a7-193 W1, G330c): the line ends without a mark; a filled circle in the gift colour there read as one more gift
        el.append(t(PX1, y_top, usd(run), 14.5, INK, 700, "end", "Noto Serif", extra=HALO + ' data-end-value="1"'))   # above the guides, haloed
        if abs(run - total) >= 0.005:
            problems.append(f"running total ends at {run} not {total}")
    el.append(t(PX0, y_top, "Running total of employees’ gifts", 9.5, INK2, 600))
    el.append(f'<line x1="{PX0}" y1="{y0:.1f}" x2="{PX1}" y2="{y0:.1f}" stroke="{LINE}" stroke-width="1"/>')
    # each gift
    el.append(t(PX0, y0 + 14, "Each gift, sized by amount", 9.5, INK2, 600, extra=HALO + ' data-legend="gift"'))
    # R196: the ring is explained in the legend under the figure (the grey top-right note was missed)
    el.append(f'<line x1="{PX0}" y1="{y_dots:.1f}" x2="{PX1}" y2="{y_dots:.1f}" stroke="{GRID}" stroke-width="1"/>')
    for cx, cy, r, it in sw:
        if it["_ref"]:
            rr = it["_row"]
            mk = f'data-mk="1" data-kind="refund" data-shape="refund" data-seq="{rr["seq"]}" data-table="{B.esc(rr["source_table"])}" data-row="{B.esc(rr["source_row"])}" data-usd="{-it["usd"]:.2f}" data-date="{it["date"]}" data-x="{cx:.1f}"'
            el.append(shape("refund", cx, cy, r, ACC, CARD, extra=mk))
            markers.append(dict(kind="refund", shape="refund", date=str(it["date"]), usd=f"{-it['usd']:.2f}", x=f"{cx:.1f}", y=f"{cy:.1f}", seq=rr["seq"], source_table=rr["source_table"], source_row=rr["source_row"], label=""))
            continue
        gr = grow_of(it)
        if not gr:
            problems.append(f"a dot has no gift row: {it['date']} {it['usd']}")
        sh = "ring" if is_jfc(it) else "gift"
        mk = (f'data-mk="1" data-kind="gift" data-shape="{sh}" data-seq="{gr["seq"] if gr else ""}" data-table="{B.esc(gr["source_table"]) if gr else ""}" '
              f'data-row="{B.esc(gr["source_row"]) if gr else ""}" data-usd="{it["usd"]:.2f}" data-date="{it["date"]}" data-x="{cx:.1f}"')
        el.append(shape(sh, cx, cy, r, ACC, CARD, extra=mk))
        markers.append(dict(kind="gift", shape=sh, date=str(it["date"]), usd=f"{it['usd']:.2f}", x=f"{cx:.1f}", y=f"{cy:.1f}", seq=gr["seq"] if gr else "",
                            source_table=gr["source_table"] if gr else "", source_row=gr["source_row"] if gr else "", label=""))
    if refunds:
        el.append(t(PX1, y_after + (0 if has_m else 8), "dashed = given back", 8.8, INK3, 400, "end", extra=HALO + ' data-legend="refund"'))
    if pre:
        el.append(t(PX0 + 2, y_dots - 12, f"{usd(pre)} given in {c.get('emp_pre_year', 'earlier years')} is in the total, not drawn", 8.6, INK3, 400, extra=HALO))
    # PAC and lobbyists
    if has_m:
        _lg = ("Anthropic’s PAC (square) and its registered lobbyists (diamond)" if pacs and lobs else "Anthropic’s PAC (square)" if pacs
               else "Lobbyists registered for Anthropic (diamond)")
        el.append(t(PX0, y_after + 11, _lg, 9.5, INK2, 600, extra=HALO + f' data-legend="{"pac lob" if pacs and lobs else "pac" if pacs else "lob"}"'))
        el.append(f'<line x1="{PX0}" y1="{y_m:.1f}" x2="{PX1}" y2="{y_m:.1f}" stroke="{GRID}" stroke-width="1"/>')
        for r, sh, d_, v, gx, dy, rad in pm_pos:
            mk = f'data-mk="1" data-kind="{sh}" data-shape="{sh}" data-seq="{r["seq"]}" data-table="{B.esc(r["source_table"])}" data-row="{B.esc(r["source_row"])}" data-usd="{v:.2f}" data-date="{d_.isoformat()}" data-x="{gx:.1f}"'
            el.append(shape(sh, gx, y_m + dy, rad, INK if sh == "pac" else ACC_D, CARD, extra=mk))
            markers.append(dict(kind=sh, shape=sh, date=d_.isoformat(), usd=f"{v:.2f}", x=f"{gx:.1f}", y=f"{y_m + dy:.1f}", seq=r["seq"], source_table=r["source_table"], source_row=r["source_row"], label=""))
    # landmark lanes
    labelled = {it["row"]["seq"]: it["text"] for it, *_ in draw_labels}
    for lk, title, col in lanes:
        ty, yc = y_lane[lk]
        el.append(t(PX0, ty, title, 9.5, INK2, 600, extra=HALO))
        el.append(f'<line x1="{PX0}" y1="{yc:.1f}" x2="{PX1}" y2="{yc:.1f}" stroke="{GRID}" stroke-width="1"/>')
        for r in [r for r in lmk if r["kind"] == lk]:
            ps, subs_r = placed_l[r["seq"]]
            y = yc + subs_r[0] * SUBH
            k = kind_of(r)
            sh = SHAPE[k]
            mo = len(r["date"]) == 7
            # the marker table first: one row per drawn point, with the point's own date and position (audit a7-163: a merged floor row's
            # three points were all tabled under its first date while the drawing placed them right); the shapes are drawn from these rows only
            if sh == "span":
                mrow = [dict(kind=k, shape=sh, date=f"{ps[0]}..{ps[-1]}", px=f"{sx(ps[0]):.1f}-{sx(ps[-1]):.1f}", py=f"{y:.1f}", pts=[(p, sx(p)) for p in ps])]
            elif mo:
                p = _d(r["date"]) + dt.timedelta(days=14)
                mrow = [dict(kind=k, shape=sh, date=r["date"], px=f"{sx(p):.1f}", py=f"{yc + subs_r[0] * SUBH:.1f}", xa=sx(_d(r["date"])), xb=sx(_d(r["date"], True) + dt.timedelta(days=1)))]
            else:
                mrow = [dict(kind=k, shape=sh, date=p.isoformat(), px=f"{sx(p):.1f}", py=f"{yc + subs_r[min(pi, len(subs_r) - 1)] * SUBH:.1f}") for pi, p in enumerate(ps)]
            base = f'data-mk="1" data-kind="{k}" data-shape="{sh}" data-seq="{r["seq"]}" data-table="{B.esc(r["source_table"])}" data-row="{B.esc(r["source_row"])}"' + (' data-month-only="1"' if mo else "")
            for m in mrow:
                at = base + f' data-date="{m["date"]}" data-x="{m["px"]}"'
                if sh == "span":
                    xa, xb = (float(v) for v in m["px"].split("-"))
                    yy = float(m["py"])
                    g = [f'<rect x="{xa - 2.4:.1f}" y="{yy - 2.4:.1f}" width="{xb - xa + 4.8:.1f}" height="4.8" rx="2.4" fill="{col}" fill-opacity="0.3"/>']
                    g += [f'<line x1="{x_:.1f}" y1="{yy - 4.2:.1f}" x2="{x_:.1f}" y2="{yy + 4.2:.1f}" stroke="{col}" stroke-width="1.2" data-pt="{p_}"/>' for p_, x_ in m["pts"]]
                    el.append(f'<g {at}>{"".join(g)}</g>')
                else:
                    if mo:
                        el.append(f'<path d="M{m["xa"] + 0.8:.1f},{float(m["py"]) + 3.5:.1f} L{m["xa"] + 0.8:.1f},{float(m["py"]) + 6.5:.1f} L{m["xb"] - 0.8:.1f},{float(m["py"]) + 6.5:.1f} L{m["xb"] - 0.8:.1f},{float(m["py"]) + 3.5:.1f}" fill="none" stroke="{col}" stroke-width="0.9"/>')
                    el.append(shape(sh, float(m["px"]), float(m["py"]), S, col, CARD, hollow=mo, extra=at))
                markers.append(dict(kind=k, shape=sh, date=m["date"], usd="", x=m["px"], y=m["py"], seq=r["seq"], source_table=r["source_table"], source_row=r["source_row"],
                                    label=labelled.get(r["seq"], "") + (" [month only]" if mo else "")))
    # label texts last (over the guides)
    for it, x0, w, row, gx in draw_labels:
        for j, ln in enumerate(it["lines"]):
            el.append(t(x0, y_lab0 + ROWH * (row - len(it["lines"]) + 1 + j), ln, LBL, it["col"], 600, extra=HALO + f' data-label-seq="{it["row"]["seq"]}"'))
    boxes = text_boxes("".join(el))
    gl = []
    for seq_, g, ya, yb, col in guide_specs:
        for a_, b_ in guide_segments(g, ya, yb, boxes):
            gl.append(f'<line x1="{g:.1f}" y1="{a_:.1f}" x2="{g:.1f}" y2="{b_:.1f}" stroke="{col}" stroke-width="0.9" stroke-dasharray="2 2.6" stroke-opacity="0.7" data-guide="{seq_}"/>')
    el = ["".join(gl) if e == "\x00GUIDES\x00" else e for e in el]
    defs = (f'<defs><linearGradient id="dtarea" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="{ACC}" stop-opacity="0.20"/>'
            f'<stop offset="100%" stop-color="{ACC}" stop-opacity="0.02"/></linearGradient></defs>')
    svg = (f'<svg width="{W}" height="{H:.0f}" viewBox="0 0 {W} {H:.0f}" xmlns="http://www.w3.org/2000/svg" data-dt="1" data-key="{key}" '
           f'data-pre="{pre:.2f}" data-ta="{TA}" data-tb="{TB}" data-px0="{PX0}" data-px1="{PX1}">{defs}{"".join(el)}</svg>')
    # the legend: every landmark shape drawn, the month-only convention, and the refund convention
    kinds_drawn = [k for k, *_ in KINDS if any(m["kind"] == k for m in markers)]
    leg = []
    # R196 (owner, 2026-11-29: "what is the difference between a dot and a dot with a circle"): both gift marks first, with swatches
    _pr = c.get("pronoun") or "his"
    if any(m["kind"] == "gift" and m["shape"] == "gift" for m in markers):
        leg.append(f'<span class="li" data-legend-item="gift">{icon("gift", ACC, CARD)}gift to {B.esc(_pr)} own campaign or leadership PAC</span>')
    if any(m["kind"] == "gift" and m["shape"] == "ring" for m in markers):
        leg.append(f'<span class="li" data-legend-item="ring">{icon("ring", ACC, CARD)}{B.esc(ring_phrase(key, [g for g in gifts if is_jfc(g)], _pr, B))}</span>')
    for k in kinds_drawn:
        word = LEGEND[k]
        if k == "posts":
            word = f"{c['pronoun'].capitalize()} posts on X, first to last"
        if k == "ads":          # Rounds v7 (G338): "Ads by ..." only where every row drawn so is an ad
            word = ads_legend_word({r["tag"] for r in lmk if kind_of(r) == "ads" and any(m["seq"] == r["seq"] for m in markers)})
        if k == "bill" and any(r["tag"] == "DRAFT" for r in lmk):
            word = "Bill introduced, cosponsored or released in draft"
        if k == "other":        # R196: the rows by what they are where one kind applies, else "Other dated action (listed below)"
            _or = [r for r in lmk if kind_of(r) == "other" and any(m["seq"] == r["seq"] for m in markers)]
            _tg = {r["tag"].upper() for r in _or}
            word = "Other dated action (listed below)"
            if _tg == {"PASSED"}:
                _ch = {("Senate" if "Senate passes" in r["text"] else "House" if "House passes" in r["text"] else "") for r in _or}
                word = f"{_ch.pop()} passes {_pr} bill" if len(_ch) == 1 and "" not in _ch else "Bill passed"
            elif len(_tg) == 1:
                word = next(iter(_tg)).capitalize()
        leg.append(f'<span class="li">{icon(SHAPE[k], INK2, CARD, w=14 if k == "posts" else 12)}{B.esc(word)}</span>')
    _mo = [m["shape"] for m in markers if m["label"].endswith("[month only]")]
    if _mo:                     # R196: shown only where such a marker is drawn
        _sw = (f'<svg class="ic" width="16" height="12" viewBox="0 0 16 12" data-legend="month">{shape(_mo[0], 8, 4.6, 3.6, INK2, CARD, True)}'
               f'<path d="M1.5,8.6 L1.5,11 L14.5,11 L14.5,8.6" fill="none" stroke="{INK2}" stroke-width="0.9"/></svg>')
        leg.append(f'<span class="li" data-legend-item="month">{_sw}<i>hollow marker with a bracket: the record gives the month but not the day; the bracket spans that month</i></span>')
    legend = f'<div class="dtleg">{"".join(leg)}</div>' if leg else ""
    dsum = sum(float(m["usd"]) for m in markers if m["kind"] == "gift")
    if abs(dsum + pre - total) >= 0.005:
        problems.append(f"gift dots sum {dsum} + {pre} differs from the set total {total}")
    return dict(svg=svg, legend=legend, markers=markers, problems=problems, height=H, labels=[(it["text"], it["row"]["seq"]) for it, *_ in draw_labels],
                window=win, axis=(TA, TB), conventions=conventions)


def marker_tsv(key: str, markers: list[dict], path: Path) -> None:
    cols = ["key", "kind", "shape", "date", "usd", "x", "y", "label", "seq", "source_table", "source_row"]
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, cols, delimiter="\t", lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        for m in markers:
            w.writerow({**m, "key": key})


def markers_from_build(build: str, keys: list[str] | None = None) -> list[dict]:
    """Every marker of the built dot timelines (their data attributes), for dot_markers.tsv and the audit packet."""
    import glob, html as H
    out = []
    for f in sorted(glob.glob(str(Path(build) / "member-*-*.html"))):
        k, n = re.match(r".*/member-(.*)-(\d+)\.html", f).groups()
        if keys and k not in keys:
            continue
        raw = open(f, encoding="utf-8").read()
        if 'data-dt="1"' not in raw:
            continue
        for tag in re.findall(r"<[^>]*data-mk=\"1\"[^>]*>", raw):
            a = {x: H.unescape(v) for x, v in re.findall(r'(data-[a-z-]+)="([^"]*)"', tag)}
            out.append(dict(key=k, card=n, kind=a.get("data-kind", ""), shape=a.get("data-shape", ""), date=a.get("data-date", ""), usd=a.get("data-usd", ""),
                            seq=a.get("data-seq", ""), source_table=a.get("data-table", ""), source_row=a.get("data-row", ""), month_only=a.get("data-month-only", ""),
                            x=a.get("data-x", "")))
    return out


if __name__ == "__main__":
    import sys
    if len(sys.argv) >= 3 and sys.argv[1] == "--markers":     # python3 scripts/dot_timeline.py --markers <build> [key ...]: rewrite dot_markers.tsv for those keys
        ks = sys.argv[3:] or None
        new = markers_from_build(sys.argv[2], ks)
        p = M / "dot_markers.tsv"
        old = [r for r in csv.DictReader(open(p, encoding="utf-8"), delimiter="\t")] if p.exists() else []
        if ks:
            old = [r for r in old if r["key"] not in ks]
        cols = ["key", "card", "kind", "shape", "date", "usd", "seq", "source_table", "source_row", "month_only", "x"]
        with open(p, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, cols, delimiter="\t", lineterminator="\n", restval=""); w.writeheader(); w.writerows(old + new)
        print(f"dot_markers.tsv: {len(new)} markers written for {sorted({r['key'] for r in new})}")
