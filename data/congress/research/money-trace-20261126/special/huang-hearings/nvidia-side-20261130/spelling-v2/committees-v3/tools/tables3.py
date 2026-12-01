#!/usr/bin/env python3
"""Round 3 tables from work/recount3.pickle and ../work/recount.pickle (round 1-2, the 22 committees).
  python3 -I tables3.py -> added_lines.tsv, shared_context.tsv, refunds_v3.tsv, by_member_v3.tsv, cards_affected.tsv"""
import collections, csv, pickle, re, sys
from pathlib import Path
H = Path(__file__).resolve().parents[1]; SV2 = H.parent; HH = SV2.parent.parent
sys.path.insert(0, "/mnt/data/projects/anthropic/congress/scripts"); sys.path.insert(0, str(H / "tools"))
import person_aliases as pa   # noqa: E402
import ids                    # noqa: E402
csv.field_size_limit(1 << 30)
KEYS = ["mast", "meeks", "crawford", "himes", "moolenaar", "khanna", "scott", "warren"]
d3 = pickle.load(open(H / "work" / "recount3.pickle", "rb"))
d2 = pickle.load(open(SV2 / "work" / "recount.pickle", "rb"))
M = Path("/mnt/data/projects/anthropic/congress/research/money-trace-20261126")
rk = {r["key"]: r for r in csv.DictReader(open(M / "rankings.tsv", encoding="utf-8"), delimiter="\t")}


def w(name, rows, cols=None):
    cols = cols or (list(rows[0]) if rows else ["none"])
    with open(H / name, "w", newline="", encoding="utf-8") as f:
        x = csv.DictWriter(f, fieldnames=cols, delimiter="\t", lineterminator="\n", extrasaction="ignore"); x.writeheader(); x.writerows(rows)


m2 = lambda v: f"{float(v):.2f}"
added = []
for comp, mode in (("nvidia", "nvidia_v2"), ("anthropic", "anthropic")):
    for r in d3["early"][mode][0]:
        added.append(dict(company=comp, period="2020-24", member=r["member"], committee_id=r["target"], committee=ids.OWN_ADDED[r["target"]][1], via=r["committee_id"] if r["earmarked_for"] else "",
                          giver=r["giver"], employer=r["employer"], occupation=r["occupation"], city=r["city"], state=r["state"], date=r["date"], amount=m2(r["amount"]),
                          kind=r["kind"], filing=r["file_num"], tran=r["tran_id"], source=f"lake fec_individual_contributions_{r['cycle_table']} sub_id {r['sub_id']}"))
    for r in d3["res"][mode]["rows"]:
        added.append(dict(company=comp, period="2025-26", member=r["member"], committee_id=r["committee_id"], committee=ids.OWN_ADDED[r["committee_id"]][1], via="",
                          giver=r["giver"], employer=r["employer"], occupation=r["occupation"], city=r["city"], state=r["state"], date=r["date"], amount=m2(r["amount"]),
                          kind=r["kind"], filing=r["file"], tran=r["tran"], source=r["source"]))
added.sort(key=lambda r: (r["company"], r["member"], r["date"]))
w("added_lines.tsv", added)
ctx = []
for comp, mode in (("nvidia", "nvidia_v2"), ("anthropic", "anthropic")):
    for r in d3["res"][mode]["context"]:
        ctx.append(dict(company=comp, period="2025-26", **{k: r[k] for k in ("member", "committee_id", "shared", "giver", "date", "amount", "employer", "occupation", "file", "source")},
                        counted="no: shared joint committee; no share of this giver on the member's own reports through their last report (R38)"))
    for r in d3["early_shared"][mode]:
        ctx.append(dict(company=comp, period="2020-24", member=ids.SHARED.get(r["cmte_id"], ids.SHARED.get(r["other_id"], ("", "")))[0], committee_id=r["cmte_id"],
                        shared="", giver=r["name"], date=r["transaction_dt"], amount=r["transaction_amt"], employer=r["employer"], occupation=r["occupation"], file=r["file_num"],
                        source="lake", counted="no: shared joint committee"))
w("shared_context.tsv", ctx, ["company", "period", "member", "committee_id", "shared", "giver", "date", "amount", "employer", "occupation", "file", "source", "counted"])
rf = []
for comp, mode in (("nvidia", "nvidia_v2"), ("anthropic", "anthropic")):
    for r in d3["early"][mode][1]:
        rf.append(dict(company=comp, **r))
w("refunds_v3.tsv", rf, ["company", "period", "member", "committee_id", "payee", "refund_date", "refund_amount", "file_num", "tran_id", "nets", "gift_date", "gift_amount", "gift_employer"])

# by member
def s22(comp, k):
    if comp == "nvidia":
        s = d2["summ"]["nvidia_v2"][k]; e = d2["early_summ"]["v2"][k]
        p26 = {pa.key(r["giver"]) for r in d2["res"]["nvidia_v2"]["rows"] if r["member"] == k and r["kind"].startswith("counted") and not r.get("_refunded") and float(r["amount"]) > 0}
        p24 = {pa.key(r["giver"]) for r in d2["early"]["v2"] if r["member"] == k and r["kind"].startswith("counted")}
        return s["usd"], p26, s["gifts"], e["usd"], p24, e["gifts"]
    s = d2["summ"]["anthropic"][k]; e = d2["early_summ"]["anthropic"][k]
    p26 = {pa.key(r["giver"]) for r in d2["res"]["anthropic"]["rows"] if r["member"] == k and (r["kind"].startswith("counted")) and not r.get("_refunded") and float(r["amount"]) > 0}
    p24 = {pa.key(r["giver"]) for r in d2["early"]["anthropic"] if r["member"] == k and r["kind"].startswith("counted")}
    return s["usd"], p26, s["gifts"], e["usd"], p24, e["gifts"]


bm = []
tot = collections.defaultdict(lambda: collections.defaultdict(float)); tp = collections.defaultdict(lambda: collections.defaultdict(set))
for comp, mode in (("anthropic", "anthropic"), ("nvidia", "nvidia_v2")):
    for k in KEYS:
        u26, p26, g26, u24, p24, g24 = s22(comp, k)
        a26 = [r for r in d3["res"][mode]["rows"] if r["member"] == k]
        a24 = [r for r in d3["early"][mode][0] if r["member"] == k and r["kind"].startswith("counted")]
        q26 = {pa.key(r["giver"]) for r in a26}; q24 = {pa.key(r["giver"]) for r in a24}
        v26, v24 = sum(r["amount"] for r in a26), sum(float(r["amount"]) for r in a24)
        row = dict(company=comp, member=k, p2526_current_list=m2(u26), p2526_added_committees=m2(v26), p2526_with_added=m2(u26 + v26), p2526_people_with_added=len(p26 | q26),
                   p2020_24_current_list=m2(u24), p2020_24_people_current=len(p24), p2020_24_added_committees=m2(v24), p2020_24_with_added=m2(u24 + v24),
                   p2020_24_people_with_added=len(p24 | q24), p2020_24_gifts_with_added=g24 + sum(1 for r in a24 if float(r["amount"]) > 0),
                   added_committees_with_lines="; ".join(sorted({ids.OWN_ADDED[r["target"]][1] for r in a24} | {ids.OWN_ADDED[r["committee_id"]][1] for r in a26})))
        bm.append(row)
        for f in ("p2526_current_list", "p2526_with_added", "p2020_24_current_list", "p2020_24_with_added"):
            tot[comp][f] += float(row[f])
        tp[comp]["26"] |= p26 | q26; tp[comp]["24c"] |= p24; tp[comp]["24"] |= p24 | q24
    bm.append(dict(company=comp, member="the eight", p2526_current_list=m2(tot[comp]["p2526_current_list"]), p2526_added_committees=m2(tot[comp]["p2526_with_added"] - tot[comp]["p2526_current_list"]),
                   p2526_with_added=m2(tot[comp]["p2526_with_added"]), p2526_people_with_added=len(tp[comp]["26"]), p2020_24_current_list=m2(tot[comp]["p2020_24_current_list"]),
                   p2020_24_people_current=len(tp[comp]["24c"]), p2020_24_added_committees=m2(tot[comp]["p2020_24_with_added"] - tot[comp]["p2020_24_current_list"]),
                   p2020_24_with_added=m2(tot[comp]["p2020_24_with_added"]), p2020_24_people_with_added=len(tp[comp]["24"]), p2020_24_gifts_with_added="", added_committees_with_lines=""))
w("by_member_v3.tsv", bm)

# cards (old wording must occur in the set's cards_text.tsv)
B = {(r["company"], r["member"]): r for r in bm}
W = B[("nvidia", "warren")]
sen, pres, allw = float(W["p2020_24_current_list"]), float(W["p2020_24_added_committees"]), float(W["p2020_24_with_added"])
pw = W["p2020_24_people_with_added"]
pre2020 = sum(float(r["amount"]) for r in d3["early"]["nvidia_v2"][0] if r["member"] == "warren" and r["kind"].startswith("counted") and r["date"] < "2020-01-01")
u = lambda v: f"${v:,.0f}"
CH = [
    ("all", "12", "people who list Nvidia gave Khanna $8,250, Warren $8,028 (net of a $675 refund) and Scott $50; people who list Anthropic gave the eight nothing",
     f"people who list Nvidia gave Khanna’s campaign $8,250, Warren’s Senate campaign {u(sen)} (net of a $675 refund) and Scott’s campaign $50; people who list Anthropic gave the eight’s committees nothing",
     f"people who list Nvidia gave Khanna $8,250, Warren {u(allw)} ({u(sen)} to her Senate campaign, net of a $675 refund, and {u(pres)} to her 2020 presidential campaign, Warren for President, Inc., March 2019 to March 2020) and Scott $50; people who list Anthropic gave the eight nothing, counted over every committee of theirs in those cycles",
     "b", "the words 'gave Warren' cover all her committees; (b) counts them all and names each, so the card says exactly what was counted"),
    ("banking", "1", "In 2020 through 2024, people who list Nvidia gave Warren $8,028 (net of one $675 refund) and Scott $50; people who list Anthropic gave neither anything",
     f"In the 2020–2024 election cycles, people who list Nvidia gave Warren’s Senate campaign {u(sen)} (net of one $675 refund) and Scott’s campaign $50; people who list Anthropic gave neither anything",
     f"In the 2020–2024 election cycles, people who list Nvidia gave Warren {u(allw)}: {u(sen)} to her Senate campaign (net of one $675 refund) and {u(pres)} to her 2020 presidential campaign (March 2019 to March 2020); Scott $50; people who list Anthropic gave neither anything, on any of their committees",
     "b", "as above; 'In 2020 through 2024' also excludes the 2019 presidential gifts (" + u(pre2020) + "), so the period is named as the election cycles"),
]
ca = []
for s, card, old, a, b, rec, why in CH:
    txt = "\n".join("\t".join(r) for r in csv.reader(open(HH / s / "build" / "cards_text.tsv", encoding="utf-8"), delimiter="\t") if r and r[0] == card)
    ca.append(dict(set=s, card=card, old=old, proposed_a_scope_stated=a, proposed_b_wider_figure=b, recommended=rec, why=why, old_found_in_cards_text=int(old in txt)))
HOLD = [("all", "1", "Warren none", "since 2025, Anthropic: Warren for President has filed no gift from an individual in 2025-26 (its eight reports itemise none); holds"),
        ("all", "12", "people who list Anthropic gave the eight nothing", "holds over every added committee (0 lines in 2020-24, lake; covered by the rewording above)"),
        ("china", "3", "Earlier, kept apart: $8,250 to Khanna from 7 people who list Nvidia, 2019–24; none to Moolenaar or from people who list Anthropic",
         "holds: Khanna has no other committee in the linkage files; Moolenaar's added committees (Moolenaar Victory Fund 2020; three shared) carry no Nvidia or Anthropic line. (The measurement counts 8 people by name key; the card's 7 is the set's own count.)"),
        ("banking", "1", "none in the 22 reports her 3 committees filed for Jan. 1, 2025 through Oct. 14, 2026", "holds: scope stated; Warren for President's 2025-26 reports itemise no individual gift")]
for s, card, old, why in HOLD:
    txt = "\n".join("\t".join(r) for r in csv.reader(open(HH / s / "build" / "cards_text.tsv", encoding="utf-8"), delimiter="\t") if r and r[0] == card)
    ca.append(dict(set=s, card=card, old=old, proposed_a_scope_stated="(unchanged)", proposed_b_wider_figure="(unchanged)", recommended="keep", why=why, old_found_in_cards_text=int(old in txt)))
w("cards_affected.tsv", ca)
print("tables written;", len(added), "added lines;", len(ctx), "context;", len(rf), "refunds; cards", len(ca), "found", sum(r["old_found_in_cards_text"] for r in ca))
for r in bm:
    print(r["company"], r["member"], r["p2526_current_list"], r["p2526_with_added"], r["p2526_people_with_added"], "|", r["p2020_24_current_list"], r["p2020_24_added_committees"], r["p2020_24_with_added"], r["p2020_24_people_with_added"])
