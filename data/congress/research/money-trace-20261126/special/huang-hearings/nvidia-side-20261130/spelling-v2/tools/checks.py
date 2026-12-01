#!/usr/bin/env python3
"""Checks with controls.  python3 -I checks.py  -> ../CHECKS.txt (exit 1 on any FAIL)"""
import csv, importlib.util, pickle, sys
from pathlib import Path
SV2 = Path(__file__).resolve().parents[1]
OLD = SV2.parent
M = Path("/mnt/data/projects/anthropic/congress/research/money-trace-20261126")
sys.path.insert(0, "/mnt/data/projects/anthropic/congress/scripts")
sys.path.insert(0, str(SV2 / "tools"))
import patterns as P             # noqa: E402
import fec_dossier as fd         # noqa: E402
csv.field_size_limit(1 << 30)
d = pickle.load(open(SV2 / "work" / "recount.pickle", "rb"))
pl = pickle.load(open(SV2 / "work" / "recount_plant.pickle", "rb"))
out, fails = [], 0
KEYS = ["mast", "meeks", "crawford", "himes", "moolenaar", "khanna", "scott", "warren"]


def say(ok, msg):
    global fails
    fails += 0 if ok else 1
    out.append(("PASS  " if ok else "FAIL  ") + msg)


def eq(a, b):
    return abs(float(a) - float(b)) < 0.005


s1, s2 = d["summ"]["nvidia"], d["summ"]["nvidia_v2"]
want = dict(khanna=22760.00, scott=82.95, warren=709.50)
ok = all(eq(s1[k]["usd"], want.get(k, 0)) for k in KEYS) and eq(sum(s1[k]["usd"] for k in KEYS), 23552.45)
import person_aliases as pa      # noqa: E402
p_old = {pa.key(r["giver"]) for r in d["res"]["nvidia"]["rows"] if r["kind"].startswith("counted") and float(r["amount"]) > 0}
say(ok and len(p_old) == 29, f"C1 old list, this round's fuller raw scan, reproduces the measurement: " + ", ".join(f"{k} {s1[k]['usd']:.2f}" for k in KEYS)
    + f"; the eight {sum(s1[k]['usd'] for k in KEYS):.2f} from {len(p_old)} people (want Khanna 22760, Scott 82.95, Warren 709.50, 23552.45 from 29)")
say(not eq(sum(s2[k]["usd"] for k in KEYS), 23552.45), "C1 control: the new list's total differs from the old (the comparison can fail)")
e1 = d["early_summ"]["v1"]
say(eq(e1["khanna"]["usd_before_refunds"], 8250) and eq(e1["warren"]["usd_before_refunds"], 6560) and eq(e1["scott"]["usd_before_refunds"], 50)
    and all(eq(e1[k]["usd_before_refunds"], 0) for k in KEYS if k not in ("khanna", "warren", "scott")),
    f"C2 2020-24, old list, before refunds, from this round's full lake extracts, reproduces the measurement: Khanna {e1['khanna']['usd_before_refunds']}, "
    f"Warren {e1['warren']['usd_before_refunds']}, Scott {e1['scott']['usd_before_refunds']} (want 8250, 6560, 50)")
rk = {r["key"]: r for r in csv.DictReader(open(M / "rankings.tsv", encoding="utf-8"), delimiter="\t")}
sa = d["summ"]["anthropic"]
res = [(k, sa[k]["usd"], sa[k]["people"], sa[k]["gifts"], rk[k]["counted"], rk[k]["people"], rk[k]["gifts"]) for k in KEYS]
say(all(eq(a, b) and p == int(q) and g == int(h) for k, a, p, g, b, q, h in res), "C3 Anthropic control (same engine, this round's raw folder) = rankings.tsv: "
    + "; ".join(f"{k} {a:.2f}/{p}/{g} vs {float(b):.2f}/{q}/{h}" for k, a, p, g, b, q, h in res))
ps = pl["summ"]
say(eq(ps["nvidia_v2"]["himes"]["usd_before_new_refunds"], 444) and eq(ps["nvidia_v2"]["mast"]["usd_before_new_refunds"], 333)
    and eq(ps["nvidia"]["himes"]["usd"], 0) and eq(ps["nvidia"]["mast"]["usd"], 0),
    f"C4 planted misspelt lines: Himes campaign 'NUIDIA CORP' $444 and a conduit earmark to Mast 'NUIDIACARP' $333 found by the new list "
    f"({ps['nvidia_v2']['himes']['usd_before_new_refunds']}, {ps['nvidia_v2']['mast']['usd_before_new_refunds']}), missed by the old ({ps['nvidia']['himes']['usd']}, {ps['nvidia']['mast']['usd']})")
say(eq(ps["nvidia_v2"]["warren"]["usd_before_new_refunds"] - ps["nvidia_v2"]["warren"]["usd"], 100) and sum(r["new"] for r in pl["refunds"]["nvidia_v2"]) == 1,
    f"C4 planted refund (SB28A $100 to a counted ActBlue-only Warren giver) is netted: {ps['nvidia_v2']['warren']['usd_before_new_refunds']} -> {ps['nvidia_v2']['warren']['usd']}")
pe2, pe1 = pl["early_summ"]["v2"]["crawford"], pl["early_summ"]["v1"]["crawford"]
say(eq(pe2["usd_before_refunds"], 222) and eq(pe2["usd"], 0) and eq(pe1["usd_before_refunds"], 0),
    f"C4 planted 2020-24 line 'NUIDIA CORP' $222 with a 22Y refund: new list sees it ({pe2['usd_before_refunds']}) and nets it ({pe2['usd']}); old list misses it ({pe1['usd_before_refunds']})")
spec = importlib.util.spec_from_file_location("st", SV2 / "tools" / "strings.py"); st = importlib.util.module_from_spec(spec); spec.loader.exec_module(st)
plants = {"NVIOIA CORP": "nvidia", "N VIDIA": "nvidia", "NUIDIACARP": "nvidia", "ANTHORPIC": "anthropic", "ANTHROPIC P.B.C.": "anthropic", "MELANOX": "mellanox"}
got = {s: [x.split(":")[0] for x in st.match(s)] for s in plants}
say(all(plants[s] in got[s] for s in plants) and not st.match("OPENAI") and not st.match("PHILANTHROPIST"),
    f"C5 string scan: planted misspellings are flagged {got}; OPENAI and PHILANTHROPIST are not")
fz = list(csv.DictReader(open(SV2 / "work" / "fuzzy_hits.tsv", encoding="utf-8"), delimiter="\t"))
say({"NUIDIACARP", "NUIDIA CORP"} <= {r["string"] for r in fz}, "C5 the instance's own strings (NUIDIACARP, NUIDIA CORP) are among the scan's hits (positive control on real data)")
cand = list(csv.DictReader(open(SV2 / "candidates.tsv", encoding="utf-8"), delimiter="\t"))
an_new = [r for r in cand if r["target"] == "anthropic" and r["verdict"].startswith("Anthropic") ]
say(not an_new and any(r["string"] == "ANTRHOPIC" for r in cand),
    "C6 Anthropic misspellings: no string outside the project's WORD reads as Anthropic (control: the scan flags ANTRHOPIC, the project's known misspelling, 1 line)")
craig = [r for r in d["refunds_craig"] if str(r["filing"]) == "2026751" and r["refund_date"] == "2026-09-01"]
say(len(craig) >= 1 and all(r["nets"].startswith("already netted") for r in craig),
    f"C7 refund search finds the Anthropic-side refunds the sets already net: Craig filing 2026751, Sept. 1, 2026: {len(craig)} lines ({sum(r['refund_amount'] for r in craig):,.0f}), each already netted by lines_for")
nb = sum(1 for k in KEYS for cid in d["own"][k] for b in fd.load_committee(cid)["B"] if b["line"].startswith(("SB20", "SB28")) and b["memo_code"] != "X")
say(nb > 0, f"C7 control: the eight's 22 committees file {nb} Schedule B refund lines (SB20/SB28, not memo) 2025-26, so the search could see one; to counted Nvidia givers: {len(d['refunds']['nvidia_v2'])}")
er = [r for r in d["early_refunds"]["v2"] if r["file_num"] == "1812571" and eq(r["refund_amount"], 675)]
say(len(er) == 1 and er[0]["nets"].startswith("netted"), "C7 2020-24: the $675 refund of July 2, 2024 (file 1812571) to the May 8, 2024 gift is found and netted")
w2, w1 = s2["warren"], s1["warren"]
say(eq(w2["usd"] - w1["usd"], 1250) and eq(d["early_summ"]["v2"]["warren"]["usd_before_refunds"] - e1["warren"]["usd_before_refunds"], 2143)
    and all(eq(s2[k]["usd"], s1[k]["usd"]) for k in KEYS if k != "warren"),
    f"C8 the new list adds only the instance: Warren 2025-26 +{w2['usd'] - w1['usd']:.2f}, 2020-24 +{d['early_summ']['v2']['warren']['usd_before_refunds'] - e1['warren']['usd_before_refunds']:.2f}; other members unchanged")
ff = [r for r in d["first_filed"] if r["mode"] == "nvidia_v1"]
say(len(ff) == 2 and all(r["first_file"] == 2024347 and r["employer_first"] == "Nvidia" for r in ff) and not [r for r in d["first_filed"] if r["mode"] == "anthropic"],
    f"C9 first-filed scan over every 2025-26 report version: old list finds 2 lines first filed 'Nvidia' (2024347) and amended to 'Nuidiacarp'; new list 0; Anthropic 0")
ca = list(csv.DictReader(open(SV2 / "cards_affected.tsv", encoding="utf-8"), delimiter="\t"))
say(all(r["old_found_in_cards_text"] == "1" for r in ca if r["card"] != "-"), f"C10 every old wording in cards_affected.tsv occurs in its set's build/cards_text.tsv ({sum(1 for r in ca if r['card'] != '-')} rows)")
bm = {r["member"]: r for r in csv.DictReader(open(SV2 / "by_member_v2.tsv", encoding="utf-8"), delimiter="\t")}
nw = list(csv.DictReader(open(SV2 / "new_lines.tsv", encoding="utf-8"), delimiter="\t"))
say(eq(sum(float(r["amount"]) for r in nw if r["period"] == "2025-26"), 1250) and eq(sum(float(r["amount"]) for r in nw if r["period"] != "2025-26"), 2143)
    and eq(bm["the eight"]["p2526_corrected"], sum(float(bm[k]["p2526_corrected"]) for k in KEYS)),
    "C11 new_lines.tsv sums to the by-member differences (1250 and 2143); the eight = sum of members")
open(SV2 / "CHECKS.txt", "w").write("\n".join(out) + f"\nchecks: {fails} FAIL\n")
print("\n".join(out)); print(f"checks: {fails} FAIL")
sys.exit(1 if fails else 0)
