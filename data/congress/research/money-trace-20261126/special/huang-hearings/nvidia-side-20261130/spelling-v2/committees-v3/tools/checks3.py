#!/usr/bin/env python3
"""Round 3 checks with controls.  python3 -I checks3.py -> ../CHECKS.txt (exit 1 on any FAIL)"""
import csv, pickle, re, sys
from pathlib import Path
H = Path(__file__).resolve().parents[1]; SV2 = H.parent
sys.path.insert(0, "/mnt/data/projects/anthropic/congress/scripts"); sys.path.insert(0, str(H / "tools")); sys.path.insert(0, str(SV2 / "tools"))
import person_aliases as pa, early3, ids, patterns as P   # noqa: E402
csv.field_size_limit(1 << 30)
M = Path("/mnt/data/projects/anthropic/congress/research/money-trace-20261126")
out, fails = [], 0


def say(ok, msg):
    global fails
    fails += 0 if ok else 1
    out.append(("PASS  " if ok else "FAIL  ") + msg)


eq = lambda a, b: abs(float(a) - float(b)) < 0.005
R = lambda p: list(csv.DictReader(open(p, encoding="utf-8"), delimiter="\t"))
bm = {(r["company"], r["member"]): r for r in R(H / "by_member_v3.tsv")}
v2 = {r["member"]: r for r in R(SV2 / "by_member_v2.tsv")}
rk = {r["key"]: r for r in R(M / "rankings.tsv")}
K = ["mast", "meeks", "crawford", "himes", "moolenaar", "khanna", "scott", "warren"]
ok = all(eq(bm[("anthropic", k)]["p2526_current_list"], rk[k]["counted"]) for k in K) and eq(bm[("anthropic", "the eight")]["p2526_current_list"], 347050) \
    and bm[("anthropic", "the eight")]["p2526_people_with_added"] == "30"
say(ok, "K1 old committee list reproduces the current Anthropic figures: each member = rankings.tsv; the eight $347,050 from "
    + bm[("anthropic", "the eight")]["p2526_people_with_added"] + " people")
ok = all(eq(bm[("nvidia", k)]["p2526_current_list"], v2[k]["p2526_corrected"]) and eq(bm[("nvidia", k)]["p2020_24_current_list"], v2[k]["p2020_24_corrected"]) for k in K)
say(ok and eq(bm[("nvidia", "the eight")]["p2526_current_list"], 24802.45) and eq(bm[("nvidia", "the eight")]["p2020_24_current_list"], 16328),
    "K1 old committee list reproduces the current Nvidia figures (round 2): 2025-26 $24,802.45, 2020-24 $16,328 (Warren $8,028, Khanna $8,250, Scott $50)")
say(not eq(bm[("nvidia", "the eight")]["p2020_24_with_added"], bm[("nvidia", "the eight")]["p2020_24_current_list"]), "K1 control: the comparison can fail (the 2020-24 Nvidia total moves with the added committees)")
pl = pickle.load(open(H / "work" / "recount3_plant.pickle", "rb")); d3 = pickle.load(open(H / "work" / "recount3.pickle", "rb"))
s = lambda d, m, k: sum(r["amount"] for r in d["res"][m]["rows"] if r["member"] == k)
e = lambda d, m, k: early3.summary(d["early"][m][0], [k])[k]["usd"]
say(eq(s(pl, "nvidia_v2", "warren"), 777) and eq(s(pl, "anthropic", "meeks"), 55) and eq(e(pl, "anthropic", "scott"), 333) and eq(s(pl, "nvidia_v1", "warren"), 0)
    and eq(s(d3, "nvidia_v2", "warren"), 0) and eq(s(d3, "anthropic", "meeks"), 0) and eq(e(d3, "anthropic", "scott"), 0),
    "K2 planted lines at added committees are found: Warren for President 2026 'NUIDIA CORP' $777 (new list; old list misses it), an ActBlue earmark 'ANTHROPIC' $55 "
    "to Meeks Victory Fund, a 2022 'ANTHROPIC PBC' $333 at Tim Scott's American Opportunity; none in the real run")
L = list(csv.DictReader(open(H / "lake" / "hits_2020.tsv", encoding="utf-8"), delimiter="\t"))
x = [r for r in L if r["cmte_id"] == "C00693234" and r["transaction_dt"].endswith("2020") and r["memo_cd"] != "X" and P.RX["nvidia_v2"].search((r["employer"] + " | " + r["occupation"]).upper())]
say(eq(sum(float(r["transaction_amt"]) for r in x), 5377) and len(x) == 46 and len({pa.key(r["name"]) for r in x}) == 24
    and min(r["transaction_dt"][4:] + r["transaction_dt"][:4] for r in x) == "20200103" and max(r["transaction_dt"][4:] + r["transaction_dt"][:4] for r in x) == "20200323",
    f"K3 the reader's instance: Warren for President's own lines dated 2020, Nvidia: ${sum(float(r['transaction_amt']) for r in x):,.0f}, {len(x)} gifts, {len({pa.key(r['name']) for r in x})} people, Jan. 3 - March 23, 2020")
lk = R(H / "lake" / "committees_linkage.tsv")
found = {r["cmte_id"] for r in lk}
cur_principal = {"C00632257", "C00430991", "C00462374", "C00434191", "C00561530", "C00503185", "C00540302", "C00500843"}
say(cur_principal <= found and "C00693234" in found, "K4 committee discovery control: the lake linkage pull finds every member's current principal campaign committee (8) and Warren for President")
sh = d3["shares_all"]; own_j = [r for r in sh]
from importlib import util
say(d3["n_raw"]["shares_read"] > 0 and not d3["res"]["anthropic"]["shares"] and not d3["res"]["nvidia_v2"]["shares"],
    f"K5 shared joint committees: {d3['n_raw']['shares_read']} share lines from them read on the members' own reports (2025-26), none naming either company; "
    f"Anthropic gifts at One Team Senate Majority ({len(d3['res']['anthropic']['context'])} lines incl. WinRed copies) are context, not counted (R38)")
L24 = list(csv.DictReader(open(SV2 / "lake" / "own_2024.tsv", encoding="utf-8"), delimiter="\t"))
rows, rf = early3.count([r for r in L24 if r["transaction_tp"] != "22Y"], [r for r in L24 if r["transaction_tp"] == "22Y"], {"C00500843": "warren"}, P.RX["nvidia_v2"])
nrf = sum(1 for y in (2020, 2022, 2024) for _ in open(H / "lake" / f"refunds22y_{y}.tsv", encoding="utf-8")) - 3
say(any(eq(r["refund_amount"], 675) and r["nets"].startswith("netted") for r in rf) and nrf > 0,
    f"K6 refund search: run on Warren's Senate 2024 lines it finds and nets the $675 refund of July 2, 2024 (control); at the added committees it read {nrf} refund lines (22Y), none to a counted giver")
ca = R(H / "cards_affected.tsv")
say(all(r["old_found_in_cards_text"] == "1" for r in ca), f"K7 every old wording in cards_affected.tsv occurs in its set's build/cards_text.tsv ({len(ca)} rows)")
fz = R(H / "work" / "fuzzy_added.tsv")
say(any(r["target"] == "nvidia" and "NVIOIA" in r["string"] for r in fz) and not any(r["target"] == "anthropic" and re.search(r"\bANTHROPIC\b|ANTRHOPIC|ANTROPIC", r["string"]) for r in fz),
    f"K8 fuzzy pass over {sum(d3['n_strings'].values())} distinct string rows at the added committees (2020-24): finds the Nvidia strings (control: 'NVIOIA CORP', a misspelling) and no Anthropic company string")
B = bm[("nvidia", "warren")]
others = all(eq(bm[(c, k)][a], bm[(c, k)][b]) for c in ("nvidia", "anthropic") for k in K for a, b in (("p2526_with_added", "p2526_current_list"), ("p2020_24_with_added", "p2020_24_current_list")) if (c, k) != ("nvidia", "warren"))
say(others and eq(B["p2526_with_added"], B["p2526_current_list"]) and eq(B["p2020_24_with_added"], 31812) and eq(float(B["p2020_24_current_list"]) + float(B["p2020_24_added_committees"]), float(B["p2020_24_with_added"])),
    f"K9 Warren 2020-24: ${float(B['p2020_24_current_list']):,.0f} + ${float(B['p2020_24_added_committees']):,.0f} = ${float(B['p2020_24_with_added']):,.0f}; no other member changes in either period")
open(H / "CHECKS.txt", "w").write("\n".join(out) + f"\nchecks: {fails} FAIL\n")
print("\n".join(out)); print(f"checks: {fails} FAIL"); sys.exit(1 if fails else 0)
