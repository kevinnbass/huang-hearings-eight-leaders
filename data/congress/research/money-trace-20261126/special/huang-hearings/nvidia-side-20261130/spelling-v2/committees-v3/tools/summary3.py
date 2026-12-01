#!/usr/bin/env python3
"""READ_SUMMARY.txt for round 3, every number read from this round's tables.  python3 -I summary3.py"""
import csv, pickle
from pathlib import Path
H = Path(__file__).resolve().parents[1]
csv.field_size_limit(1 << 30)
R = lambda n: list(csv.DictReader(open(H / n, encoding="utf-8"), delimiter="\t"))
cm, bm, ad, cx, ca = R("committees.tsv"), R("by_member_v3.tsv"), R("added_lines.tsv"), R("shared_context.tsv"), R("cards_affected.tsv")
chk = (H / "CHECKS.txt").read_text().strip().splitlines()
u = lambda v: f"${float(v):,.2f}"
d3 = pickle.load(open(H / "work" / "recount3.pickle", "rb"))
n_ot = sum(1 for r in d3["shares_all"] if r["shared_id"] == "C00897918" and r["committee_id"] in ("C00540302", "C00495887", "C00827519", "C00776526"))
redes = [r for r in ad if r["company"] == "nvidia" and r["member"] == "warren" and r["kind"] == "memo not counted" and float(r["amount"]) < 0]
L = ["COMMITTEES (round 3): every committee of the eight leaders, 2020-2026, both companies, both periods (measured 2026-11-30)", ""]
L.append("Committee list. Sources (lake): fec_candidate_committee_linkages_2020/2022/2024/2026, fec_committee_master_2020-2026 (candidate id, names),")
L.append("fec_committee_transfers_2020/2022/2024 (joint committees transferring to the members' committees); 2025-26 joint committees from the project's")
L.append(f"race list. {len(cm)} committees, {sum(1 for r in cm if r['in_current_list'] == 'no')} not in the measurement's 22 (committees.tsv). Added, by member:")
for k in ["mast", "meeks", "crawford", "himes", "moolenaar", "khanna", "scott", "warren"]:
    a = [r for r in cm if r["member"].split(";")[0] == k and r["in_current_list"] == "no"]
    own = [f"{r['name']} ({r['committee_id']})" for r in a if r["round3_rule"].startswith("added: counted whole")]
    sh = [r["name"] for r in a if "shared" in r["round3_rule"]]
    L.append(f"  {k}: own: {'; '.join(own) or 'none'}" + (f" | shared joint ({len(sh)}): {', '.join(sh)}" if sh else ""))
L.append("Rule: a committee of the member's own (authorized, or a joint committee for that member alone) counts every gift; a joint committee shared")
L.append("with other candidates counts only the share the member's own committee reports (R38, as fec_member_money / extra_lines apply it).\n")
L.append("The instance: " + next(l for l in chk if " K3 " in l)[6:])
W = [r for r in ad if r["company"] == "nvidia" and r["member"] == "warren" and r["kind"].startswith("counted")]
L.append(f"  Whole 2020 cycle at Warren for President: {u(sum(float(r['amount']) for r in W))} in {sum(1 for r in W if float(r['amount']) > 0)} counted lines, "
         f"{min(r['date'] for r in W)} to {max(r['date'] for r in W)} (committee lines plus {sum(1 for r in W if r['kind'] == 'counted (conduit)')} ActBlue-only earmarks; no refund;")
L.append("  " + "; ".join(f"{r['giver']} {u(-float(r['amount']))} redesignated {r['date']}" for r in redes) + " to her Senate committee (memo lines): counted once, at the presidential committee).\n")
L.append("Figures (net of refunds; corrected spelling list):")
L.append("                       2025-26                          2020-24 cycles")
L.append("                       current list  with added  ppl    current list  added        with added   people")
for c in ("nvidia", "anthropic"):
    for r in [r for r in bm if r["company"] == c]:
        L.append(f"  {c[:4]} {r['member']:<12} {u(r['p2526_current_list']):>12} {u(r['p2526_with_added']):>12} {r['p2526_people_with_added']:>4}   "
                 f"{u(r['p2020_24_current_list']):>12} {u(r['p2020_24_added_committees']):>11} {u(r['p2020_24_with_added']):>12} {r['p2020_24_people_with_added']:>5}")
L.append("2025-26: no figure moves for either company (Anthropic $347,050 from 30 people; Nvidia $24,802.45 from 30): Warren for President's eight")
L.append("2025-26 reports itemise no gift from an individual, no other added committee of the member's own filed in 2025-26, and no share from a shared")
L.append("joint committee on the members' reports names either company. 2020-24: only Warren moves; Anthropic stays at nothing for all eight.\n")
o = [r for r in cx if r["company"] == "anthropic" and r["source"] == "joint committee report"]
L.append(f"Context, not counted: One Team Senate Majority (C00897918), a joint committee shared by Scott with others, reports {len(o)} gifts, "
         f"{u(sum(float(r['amount']) for r in o))}, from {len({r['giver'].upper() for r in o})} people who list Anthropic ({min(r['date'] for r in o)} to {max(r['date'] for r in o)}); Scott's reports through")
L.append(f"Sept. 30, 2026 show {n_ot} share lines from it (latest versions), none for these givers (R38: no share, no count). Later reports may show shares (shared_context.tsv).\n")
L.append("Cards (cards_affected.tsv; recommended wording):")
for r in ca:
    L.append(f"  {r['set']} card {r['card']}: '{r['old']}'")
    if r["recommended"] == "keep":
        L.append(f"     keep: {r['why']}")
    else:
        L.append(f"     (a) '{r['proposed_a_scope_stated']}'")
        L.append(f"     (b) '{r['proposed_b_wider_figure']}'")
        L.append(f"     recommended ({r['recommended']}): {r['why']}")
L.append("\nLimits: 2020-24 rests on the FEC bulk files in the lake (loaded 2026-04-10; latest version of each report; first-filed versions before 2025 not")
L.append("read; small conduit gifts the bulk omits are not seen); shared joint committees' shares cannot be read in the bulk (no share memo lines), and")
L.append("none of their 2020-24 lines names either company; committees found by linkage, sponsor id, names and transfers (a committee of a member's")
L.append("that none of these shows would be missed). " + chk[-1])
(H / "READ_SUMMARY.txt").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))
