"""Chip-export bill gap: bills.tsv, leaders.tsv, members_affected.tsv from the scan (bulk zips, overlaid with the fresh govinfo files), the
classification (tools/classes.tsv), the project's tables (read-only) and the saved LD-2 JSONs.
Usage: python3 -I analyze.py <bulk.jsonl> <fresh.jsonl> <cand.tsv> <out_dir>"""
import sys, json, csv, re, collections
from pathlib import Path
ROOT = Path("/mnt/data/projects/anthropic/congress"); M = ROOT / "research/money-trace-20261126"; HH = M / "special/huang-hearings"
O = Path(sys.argv[4]); T = Path(__file__).resolve().parent
def rd(p, d="\t"): return list(csv.DictReader(open(p, encoding="utf-8"), delimiter=d))
def wr(name, cols, rows):
    with open(O / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n"); w.writerow(cols); w.writerows(rows)
B = {}
for l in open(sys.argv[1]): r = json.loads(l); B[r["code"]] = r
for l in open(sys.argv[2]): r = json.loads(l); B[r["code"]] = r          # fresh govinfo copy wins
CL = {r["code"]: r for r in rd(T / "classes.tsv")}
cand = {r["code"]: r for r in rd(sys.argv[3])}
def num(c):
    m = re.match(r"([a-z]+)(\d+)", c); t, n = m.groups()
    return {"hr": "H.R.", "s": "S.", "hres": "H.Res.", "sres": "S.Res.", "hjres": "H.J.Res.", "sjres": "S.J.Res.", "hconres": "H.Con.Res.", "sconres": "S.Con.Res."}[t] + " " + n
def short(r):
    st = [t for tt, t in r["titles"] if tt.startswith("Short Title(s) as Introduced")]
    return st[0] if st else r["title"]
races = json.load(open(M / "races.json")); BIO2K = {v.get("bioguide"): k for k, v in races.items() if isinstance(v, dict) and v.get("bioguide")}
roster = [r for r in csv.reader(open(ROOT / "research/roster_serving.csv")) if r and not r[0].startswith("#")]
SERV = {r[5] for r in roster[1:] if r[5] != "VACANT"}
LEAD = [("mast", "M001199"), ("meeks", "M001137"), ("crawford", "C001087"), ("himes", "H001047"), ("moolenaar", "M001194"), ("khanna", "K000389"), ("scott", "S001184"), ("warren", "W000817")]
# --- project table
MSB = rd(M / "bills/member_subject_bills.tsv")
ce_rows = collections.defaultdict(set); any_rows = collections.defaultdict(set)
for x in MSB:
    any_rows[x["code"]].add(x["bioguide"])
    if "chip exports" in (x["rules"] or "").split("; "): ce_rows[x["code"]].add(x["bioguide"])
# --- sets
def col(p, c): return {r[c] for r in rd(p) if r.get(c)}
fam_all = col(HH / "all/tables/bills.tsv", "house") | col(HH / "all/tables/bills.tsv", "senate")
SETS = {"all": fam_all, "china": col(HH / "china/tables/bills.tsv", "bill"), "hfac": col(HH / "hfac/tables/bills.tsv", "bill"),
        "hpsci": col(HH / "hpsci/tables/bills.tsv", "bill"), "banking": col(HH / "banking/tables/bills.tsv", "bill")}
# --- roles
def holders(r):
    h = {r["sponsor"]: ("sponsor", r["introduced"], "")}
    for c in r["cosponsors"]:
        if not c["wd"]: h.setdefault(c["bio"], ("cosponsor", c["date"], "original" if c["orig"] == "True" else ""))
    return h
# --- lobbying reports (saved LD-2 JSONs; latest version per registrant, year, period)
LDA = Path("/home/kevin/nvidia/research/nv13_v4_20261130/lobbying/raw/lda")
def reports(side):
    allr = []
    for f in sorted(LDA.glob(f"{side}-20*.json")):
        d = json.load(open(f)); allr += d["results"] if isinstance(d, dict) else d
    allr = [r for r in allr if side.upper() in (r["client"]["name"] or "").upper()]
    best = {}
    for r in allr:
        k = (r["registrant"]["id"], r["filing_year"], r["filing_period"])
        if r["filing_type"].endswith("A") or k not in best or r["dt_posted"] > best[k]["dt_posted"]:
            if k not in best or r["dt_posted"] >= best[k]["dt_posted"]: best[k] = r
    out = []
    for r in best.values():
        txt = " | ".join((a.get("description") or "") for a in r["lobbying_activities"])
        out.append(dict(uuid=r["filing_uuid"], reg=r["registrant"]["name"], year=r["filing_year"], period=r["filing_period"], posted=r["dt_posted"][:10], text=txt))
    return out
REP = {"anthropic": reports("anthropic"), "nvidia": reports("nvidia")}
def numrx(c):
    m = re.match(r"([a-z]+)(\d+)", c); t, n = m.groups()
    pre = {"hr": r"H\.?\s?R\.?", "s": r"S\.?", "hres": r"H\.?\s?Res\.?", "sres": r"S\.?\s?Res\.?", "sjres": r"S\.?\s?J\.?\s?Res\.?"}[t]
    return re.compile(r"(?<![A-Za-z.])" + pre + r"\s?" + n + r"(?!\d)")
TITLE_RX = {"AI OVERWATCH Act": r"OVERWATCH", "Chip Security Act": r"Chip Security Act", "MATCH Act": r"MATCH Act|Multilateral Alignment of Technology Controls",
            "Remote Access Security Act": r"Remote Access Security", "GAIN AI Act": r"GAIN AI|Guaranteeing Access and Innovation", "Stop Stealing our Chips Act": r"Stop Stealing",
            "SAFE Chips Act": r"SAFE Chips|Secure and Feasible Exports", "RESTRICT Act": r"RESTRICT Act|Restoring Export and Security Trade", "No Advanced Chips for the CCP Act": r"No Advanced Chips",
            "America-Israel AI Cooperation Act": r"Israel AI Cooperation", "SCALE Act": r"SCALE Act|Semiconductor Controls Adjusted", "STRIDE Act": r"STRIDE|Semiconductor Technology Resilience",
            "Semiconductor Controls Effectiveness Act": r"Semiconductor Controls Effectiveness", "Cloud Security Act": r"Cloud Security Act", "S.Res. 598 (UAE chip exports)": r"S\.?\s?Res\.?\s?598",
            "AI Data Center Moratorium Act": r"Data Center Moratorium", "Full AI Stack Export Promotion Act": r"Full AI Stack|full-stack AI export|American AI Exports", "Chip EQUIP Act": r"Chip EQUIP"}
FAMS = collections.defaultdict(list)
for c, x in CL.items():
    if x["class"] in ("in", "borderline"): FAMS[x["family"]].append(c)
def fam_reports(fam, side):
    codes = FAMS[fam]; rxs = [numrx(c) for c in codes]; trx = re.compile(TITLE_RX[fam], re.I) if fam in TITLE_RX else None
    hits = []
    for r in REP[side]:
        by = []
        for c, rx in zip(codes, rxs):
            if rx.search(r["text"]): by.append(num(c))
        if trx and trx.search(r["text"]): by.append("title")
        if by: hits.append((r, by))
    return hits
# --- bills.tsv
rows = []; fam_rep = {}
for c in sorted(set(CL) | set(cand), key=lambda z: (B[z]["introduced"] if z in B else "", z)):
    r = B.get(c)
    if not r: continue
    x = CL.get(c) or dict(class_="out", family=short(r), reason="")
    klass = CL[c]["class"] if c in CL else "out"
    reason = CL[c]["reason"] if c in CL else f"candidate by the broad filter ({cand[c]['why']}); read: chips, semiconductors, export or smuggling terms used for another subject (CHIPS manufacturing or tax credits, workforce, supply chains, appropriations or omnibus, Arms Export Control Act or defense articles, drug or human smuggling, diversion programs, other)"
    h = holders(r); hs = {b for b in h if b in SERV}
    pt = ce_rows.get(c, set()) & hs
    in_proj = "no" if not pt else ("yes" if pt == hs else f"partial ({len(pt)} of {len(hs)} serving sponsors/cosponsors)")
    sets = [s for s, v in SETS.items() if num(c) in v]
    fam = CL[c]["family"] if c in CL else ""
    a = n = ""
    if klass in ("in", "borderline") and fam in TITLE_RX or klass == "in":
        if fam not in fam_rep: fam_rep[fam] = (fam_reports(fam, "anthropic"), fam_reports(fam, "nvidia"))
        a, n = len(fam_rep[fam][0]), len(fam_rep[fam][1])
    rows.append([num(c), c, short(r), r["sponsor_name"], r["introduced"], klass, fam, reason, in_proj, len(hs), ",".join(sets) or "none",
                 a, n, (r["latest"].get("date") or "") + " " + (r["latest"].get("text") or "")[:90], r["update"], r["src"].replace(str(ROOT) + "/", "")])
wr("bills.tsv", ["bill", "code", "title", "sponsor", "introduced", "class", "family", "reason", "in_project_table_chip_exports", "serving_sponsors_cosponsors",
                 "in_sets", "anthropic_reports_family", "nvidia_reports_family", "latest_action", "status_updateDate", "status_source"], rows)
# report detail
rr = []
for fam, (ah, nh) in sorted(fam_rep.items()):
    for side, hh in (("anthropic", ah), ("nvidia", nh)):
        for r, by in hh: rr.append([fam, side, r["uuid"], r["reg"], r["year"], r["period"], r["posted"], "; ".join(by)])
wr("report_hits.tsv", ["family", "side", "uuid", "registrant", "year", "period", "posted", "named_by"], rr)
# --- leaders.tsv
lrows = []
INC = [c for c, x in CL.items() if x["class"] == "in"]
for k, bio in LEAD:
    for c in sorted(INC, key=lambda z: B[z]["introduced"]):
        h = holders(B[c])
        if bio in h:
            fam = CL[c]["family"]; ah, nh = fam_rep[fam]
            lrows.append([k, num(c), short(B[c]), fam, h[bio][0] + (" (original)" if h[bio][2] else ""), h[bio][1], len(ah),
                          " ".join(sorted({r["uuid"][:8] + "(" + "/".join(by) + ")" for r, by in ah})), len(nh),
                          "yes" if bio in ce_rows.get(c, set()) else "no", ",".join(s for s, v in SETS.items() if num(c) in v) or "none"])
wr("leaders.tsv", ["leader", "bill", "title", "family", "role", "date", "anthropic_reports_naming_family", "anthropic_report_ids", "nvidia_reports_naming_family",
                   "in_project_table_chip_exports", "in_hearing_set_lists"], lrows)
# --- members_affected.tsv (serving members)
mrows = []; per = collections.defaultdict(lambda: dict(inb=set(), miss=set(), wrong=set()))
for c in INC:
    for bio, v in holders(B[c]).items():
        if bio not in SERV: continue
        per[bio]["inb"].add(num(c))
        if bio not in ce_rows.get(c, set()): per[bio]["miss"].add(num(c))
for c, bios in ce_rows.items():
    if CL.get(c, {}).get("class") != "in":
        for bio in bios:
            if bio in SERV: per[bio]["wrong"].add(num(c) + f" [{CL.get(c, {}).get('class', 'out')}]")
proj_n = collections.Counter()
for c, bios in ce_rows.items():
    for b in bios: proj_n[b] += 1
for bio, d in sorted(per.items(), key=lambda z: BIO2K.get(z[0], z[0])):
    if not d["miss"] and not d["wrong"]: continue
    mrows.append([BIO2K.get(bio, ""), bio, proj_n[bio], len(d["inb"]), len(d["miss"]), "; ".join(sorted(d["miss"])), len(d["wrong"]), "; ".join(sorted(d["wrong"])), "; ".join(sorted(d["inb"]))])
wr("members_affected.tsv", ["member_key", "bioguide", "project_chip_export_rows", "in_class_bills_held", "missed_n", "missed", "wrongly_in_n", "wrongly_in", "in_class_bills"], mrows)
print("bills", len(rows), "in", sum(1 for x in rows if x[5] == "in"), "borderline", sum(1 for x in rows if x[5] == "borderline"), "| leaders rows", len(lrows),
      "| members with a missed in-class bill", sum(1 for x in mrows if x[4]), "| with a wrongly-in bill", sum(1 for x in mrows if x[6]), "| rows", len(mrows))
for side in REP: print(side, "reports (latest versions)", len(REP[side]), "posted through", max(r["posted"] for r in REP[side]))
