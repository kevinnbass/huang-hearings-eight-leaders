#!/usr/bin/env python3
"""Output tables from ../work/recount.pickle and ../work/fuzzy_hits.tsv.

  python3 -I tables.py     writes ../candidates.tsv, new_lines.tsv, refunds.tsv, first_filed.tsv, context_lines.tsv, mellanox_lines.tsv,
                           by_member_v2.tsv, by_giver_v2.tsv, cards_affected.tsv, spelling_patch.diff
"""
import collections, csv, difflib, pickle, re, sys
from pathlib import Path
SV2 = Path(__file__).resolve().parents[1]
OLD = SV2.parent
HH = OLD.parent
sys.path.insert(0, "/mnt/data/projects/anthropic/congress/scripts")
sys.path.insert(0, str(SV2 / "tools"))
import person_aliases as pa     # noqa: E402
import patterns as P            # noqa: E402
csv.field_size_limit(1 << 30)
KEYS = ["mast", "meeks", "crawford", "himes", "moolenaar", "khanna", "scott", "warren"]
STATE = {"mast": "FL", "meeks": "NY", "crawford": "AR", "himes": "CT", "moolenaar": "MI", "khanna": "CA", "scott": "SC", "warren": "MA"}
d = pickle.load(open(SV2 / "work" / "recount.pickle", "rb"))


def w(name, rows, cols=None):
    cols = cols or (list(rows[0]) if rows else ["none"])
    with open(SV2 / name, "w", newline="", encoding="utf-8") as f:
        x = csv.DictWriter(f, fieldnames=cols, delimiter="\t", lineterminator="\n", extrasaction="ignore")
        x.writeheader()
        x.writerows(rows)


def m(v):
    return f"{float(v):.2f}"


# ---- verdicts, read by eye (positive tie = the same person's other filings)
MC = ("McIntyre, Bruce (Los Gatos, CA, software architect): the same person files NVIDIA CORP / NVIDIA CORP. at Warren's own campaign "
      "(Sept. 25, 2020; Dec. 6, 2023; Feb. 14 and May 8, 2024; lake 2020/2024) and NVIDIA CORP or NVIDIA CORPORATION at 40+ other committees in 2025-26 "
      "(FEC bulk indiv26 of Nov. 22, 2026), same city, ZIP5 and occupation; the July 1, 2026 and Sept. 23, 2026 lines were first filed as 'Nvidia' (report 2024347)")
VERDICT = {
    "NUIDIACARP": ("Nvidia (misspelt): count", MC),
    "NUIDIA CORP": ("Nvidia (misspelt): count", MC),
    "MELLANOX": ("Mellanox, an Nvidia subsidiary since 2020: listed apart, not counted",
                 "Huff, Thomas (San Jose, CA, software developer): files MELLANOX on every line to Khanna (via ActBlue and on his campaign's report); no line of his "
                 "in indiv26 names Nvidia (bulk Nvidia-string pass of the measurement)"),
    "NOVIDA CONSULTING": ("not Nvidia", "Strawhecker, Kurt (Omaha, NE, consultant): a consulting firm; no Nvidia filing of his"),
    "NEXIDIA": ("not Nvidia", "Nexidia is a speech-analytics company (Parker, Harry, Roswell, GA, business consultant)"),
    "UCI & NVIDIA": ("already matched by the old list (whole word NVIDIA): counted in 2020-24 as a conduit line",
                     "Pritchard, Mike (Encinitas, CA, researcher); his committee line of the same gift files UC IRVINE / PROFESSOR (context_lines.tsv)"),
    "NVIDIA": ("already counted", ""), "NVIDIA CORP": ("already counted", ""), "NVIDIA CORPORATION": ("already counted", ""), "NVIDIA CORP.": ("already counted", ""),
    "ANTHROPIC": ("already counted (project WORD)", ""), "ANTHROPIC PBC": ("already counted (project WORD)", ""), "ANTHROPIC, PBC": ("already counted (project WORD)", ""),
    "ANTRHOPIC": ("already counted (project WORD lists ANTRHOPIC)", "one line, $3,500, the hpsci set's 'ANTRHOPIC' line"),
}
cand = []
for r in csv.DictReader(open(SV2 / "work" / "fuzzy_hits.tsv", encoding="utf-8"), delimiter="\t"):
    v, tie = VERDICT.get(r["string"], ("not the company (read by eye: a person's or other firm's name, or a different word)" if r["target"] != "anthropic"
                                       else "not Anthropic (anthropology, philanthropy, Anthropologie, Lathrop GPM)", ""))
    cand.append(dict(target=r["target"], string=r["string"], field=r["field"], lines_all_versions_and_sources=r["lines"], dollars_gross_all_versions=r["dollars_gross"],
                     sources=r["sources"], matched_because=r["why"], verdict=v, positive_tie=tie,
                     old_list_matches=int(bool(P.RX["nvidia_v1"].search(r["string"]) if r["target"] != "anthropic" else P.RX["anthropic"].search(r["string"]))),
                     new_list_matches=int(bool(P.RX["nvidia_v2"].search(r["string"]) if r["target"] != "anthropic" else P.RX["anthropic"].search(r["string"])))))
w("candidates.tsv", cand)

# ---- new lines (counted under v2, not under v1)
key = lambda r: (r["member"], str(r["filing"]), str(r["line_no"]), str(r["tran"]), r["source"])
k1 = {key(r) for r in d["res"]["nvidia"]["rows"]}
new = []
for r in d["res"]["nvidia_v2"]["rows"]:
    if key(r) not in k1:
        ff = [f for f in d["first_filed"] if f["tran"] == str(r["tran"]) and f["mode"] == "nvidia_v1"]
        new.append(dict(period="2025-26", member=r["member"], committee_id=r["committee_id"], giver=r["giver"], employer_as_filed=r["employer"], occupation=r["occupation"],
                        city=r["city"], state=r["state"], date=r["date"], amount=m(r["amount"]), kind=r["kind"], filing=r["filing"], line_no=r["line_no"], tran=r["tran"],
                        source=r["source"], first_filed=(f"report {ff[0]['first_file']} files employer '{ff[0]['employer_first']}'; amendments {ff[0]['versions']} "
                                                         f"(latest {ff[0]['latest_file']}) file '{ff[0]['employer_latest']}'" if ff else "")))
e1 = {r["sub_id"] for r in d["early"]["v1"]}
for r in d["early"]["v2"]:
    if r["sub_id"] not in e1:
        new.append(dict(period=f"2020-24 (cycle table {r['cycle_table']})", member=r["member"], committee_id=r["committee_id"], giver=r["giver"], employer_as_filed=r["employer"],
                        occupation=r["occupation"], city=r["city"], state=r["state"], date=r["date"], amount=m(r["amount"]), kind=r["kind"], filing=r["file_num"],
                        line_no="", tran=r["tran_id"], source="lake fec_individual_contributions_" + r["cycle_table"] + f" (sub_id {r['sub_id']})",
                        first_filed="bulk file carries the latest version (amendment, file " + r["file_num"] + "); the first-filed version (2021) is not in the daily archive (2025 on) and was not read"))
w("new_lines.tsv", new)

# ---- refunds
rf = []
for r in d["refunds"]["nvidia_v2"]:
    rf.append(dict(r, company="nvidia"))
for r in d["early_refunds"]["v2"]:
    rf.append(dict(period=r["period"], mode="nvidia_v2", member=r["member"], committee_id=r["committee_id"], payee=r["payee"], refund_date=r["refund_date"],
                   refund_amount=m(r["refund_amount"]), filing=r["file_num"], line_no="", line="22Y (contribution refund to an individual)", tran=r["tran_id"],
                   nets=r["nets"], gift_date=r["gift_date"], gift_amount=r["gift_amount"], gift_employer=r["gift_employer"], company="nvidia"))
for r in d["refunds"]["anthropic"] + d["refunds_craig"]:
    rf.append(dict(r, company="anthropic (control)"))
for r in d["early_refunds"]["anthropic"]:
    rf.append(dict(r, company="anthropic (control)"))
RCOLS = ["company", "period", "member", "committee_id", "payee", "refund_date", "refund_amount", "filing", "line_no", "line", "tran", "nets", "gift_date", "gift_amount",
         "gift_employer", "gift_source"]
w("refunds.tsv", rf, RCOLS)
w("first_filed.tsv", d["first_filed"], list(d["first_filed"][0]) if d["first_filed"] else ["none"])
w("context_lines.tsv", d["context"])
mel = [r for r in d["res"]["mellanox"]["rows"]]
for r in mel:
    r["amount"] = m(r["amount"])
w("mellanox_lines.tsv", mel, ["member", "committee_id", "giver", "employer", "occupation", "city", "state", "date", "amount", "kind", "filing", "line_no", "tran", "source"])

# ---- by member
OLDBM = {r["member"]: r for r in csv.DictReader(open(OLD / "tables" / "by_member.tsv", encoding="utf-8"), delimiter="\t")}
bm = []
for k in KEYS:
    s1, s2 = d["summ"]["nvidia"][k], d["summ"]["nvidia_v2"][k]
    e1s, e2s = d["early_summ"]["v1"][k], d["early_summ"]["v2"][k]
    rows = [r for r in d["res"]["nvidia_v2"]["rows"] if r["member"] == k and r["kind"].startswith("counted") and not r.get("_refunded") and float(r["amount"]) > 0]
    people = {}
    for r in rows:
        people.setdefault(pa.key(r["giver"]), r)
    cr = [r for r in d["res"]["nvidia_v2"]["rows"] if r["member"] == k and r["source"] == "committee report" and (r["kind"].startswith("counted") or r["kind"] == "refund")]
    co = [r for r in d["res"]["nvidia_v2"]["rows"] if r["member"] == k and r["source"].startswith("conduit") and r["kind"].startswith("counted") and not r.get("_refunded")]
    bm.append(dict(member=k,
                   p2526_printed_measurement=OLDBM[k]["nvidia_counted_usd"], p2526_old_list_recomputed=m(s1["usd"]), p2526_new_list_before_new_refunds=m(s2["usd_before_new_refunds"]),
                   p2526_refunds_newly_netted=m(s2["usd_before_new_refunds"] - s2["usd"]), p2526_corrected=m(s2["usd"]), p2526_people=s2["people"], p2526_gifts=s2["gifts"],
                   p2526_from_committee_reports=m(sum(float(r["amount"]) for r in cr)), p2526_conduit_only=m(sum(float(r["amount"]) for r in co)),
                   p2526_givers_in_member_state=f"{sum(1 for r in people.values() if r['state'].upper() == STATE[k])} of {len(people)} ({STATE[k]})",
                   p2020_24_printed_measurement=OLDBM[k]["nvidia_2020_2024_usd"], p2020_24_old_list_before_refunds=m(e1s["usd_before_refunds"]),
                   p2020_24_new_list_before_refunds=m(e2s["usd_before_refunds"]), p2020_24_refunds_netted=m(e2s["usd_before_refunds"] - e2s["usd"]),
                   p2020_24_corrected=m(e2s["usd"]), p2020_24_people=e2s["people"], p2020_24_gifts=e2s["gifts"],
                   mellanox_listed_apart_2526=m(d["summ"]["mellanox"][k]["usd"]),
                   anthropic_2526_control=m(d["summ"]["anthropic"][k]["usd"])))
t1 = sum(float(r["p2526_corrected"]) for r in bm)
allp = {pa.key(r["giver"]) for r in d["res"]["nvidia_v2"]["rows"] if r["kind"].startswith("counted") and not r.get("_refunded") and float(r["amount"]) > 0}
allp_old = {pa.key(r["giver"]) for r in d["res"]["nvidia"]["rows"] if r["kind"].startswith("counted") and float(r["amount"]) > 0}
ep = {pa.key(r["giver"]) for r in d["early"]["v2"] if r["kind"].startswith("counted")}
bm.append(dict(member="the eight", p2526_printed_measurement="23552.45", p2526_old_list_recomputed=m(sum(d["summ"]["nvidia"][k]["usd"] for k in KEYS)),
               p2526_new_list_before_new_refunds=m(sum(d["summ"]["nvidia_v2"][k]["usd_before_new_refunds"] for k in KEYS)),
               p2526_refunds_newly_netted=m(sum(d["summ"]["nvidia_v2"][k]["usd_before_new_refunds"] - d["summ"]["nvidia_v2"][k]["usd"] for k in KEYS)),
               p2526_corrected=m(t1), p2526_people=len(allp), p2526_gifts=sum(d["summ"]["nvidia_v2"][k]["gifts"] for k in KEYS),
               p2020_24_printed_measurement=m(sum(float(OLDBM[k]["nvidia_2020_2024_usd"]) for k in KEYS)),
               p2020_24_old_list_before_refunds=m(sum(d["early_summ"]["v1"][k]["usd_before_refunds"] for k in KEYS)),
               p2020_24_new_list_before_refunds=m(sum(d["early_summ"]["v2"][k]["usd_before_refunds"] for k in KEYS)),
               p2020_24_refunds_netted=m(sum(d["early_summ"]["v2"][k]["usd_before_refunds"] - d["early_summ"]["v2"][k]["usd"] for k in KEYS)),
               p2020_24_corrected=m(sum(d["early_summ"]["v2"][k]["usd"] for k in KEYS)), p2020_24_people=len(ep),
               p2020_24_gifts=sum(d["early_summ"]["v2"][k]["gifts"] for k in KEYS), mellanox_listed_apart_2526=m(sum(d["summ"]["mellanox"][k]["usd"] for k in KEYS)),
               anthropic_2526_control=m(sum(d["summ"]["anthropic"][k]["usd"] for k in KEYS))))
w("by_member_v2.tsv", bm)

# ---- by giver (both periods)
giv = collections.defaultdict(lambda: dict(p2526=0.0, g2526=0, p2024=0.0, g2024=0, members=set(), emp=set(), occ=set(), cs=set(), name=""))
for r in d["res"]["nvidia_v2"]["rows"]:
    if not (r["kind"].startswith("counted") or r["kind"] == "refund") or r.get("_refunded"):
        continue
    g = giv[pa.key(r["giver"])]
    g["p2526"] += float(r["amount"]); g["g2526"] += float(r["amount"]) > 0
    g["members"].add(r["member"]); g["emp"].add(r["employer"]); g["occ"].add(r["occupation"]); g["cs"].add(f"{r['city']}, {r['state']}"); g["name"] = g["name"] or r["giver"]
for r in d["early"]["v2"]:
    if not r["kind"].startswith("counted"):
        continue
    g = giv[pa.key(r["giver"])]
    g["p2024"] += float(r["amount"]); g["g2024"] += 1
    g["members"].add(r["member"]); g["emp"].add(r["employer"]); g["occ"].add(r["occupation"]); g["cs"].add(f"{r['city']}, {r['state']}"); g["name"] = g["name"] or r["giver"]
gr = [dict(person_key=k, giver_as_filed=g["name"], members=";".join(sorted(g["members"], key=KEYS.index)), usd_2025_26=m(g["p2526"]), gifts_2025_26=g["g2526"],
           usd_2020_24_net=m(g["p2024"]), gifts_2020_24=g["g2024"], employers_as_filed="; ".join(sorted(g["emp"])), occupations_as_filed="; ".join(sorted(g["occ"])),
           city_state_as_filed="; ".join(sorted(g["cs"])), new_in_v2=int(k not in allp_old and g["p2526"] > 0)) for k, g in giv.items()]
gr.sort(key=lambda r: (-float(r["usd_2025_26"]), -float(r["usd_2020_24_net"])))
w("by_giver_v2.tsv", gr)

# ---- cards affected (old wording must occur in the set's build/cards_text.tsv)
W = {r["member"]: r for r in bm}
wv, wo = W["warren"], OLDBM["warren"]
new8, newp = f"${float(W['the eight']['p2526_corrected']):,.0f}", W["the eight"]["p2526_people"]
newwar = f"${float(wv['p2526_corrected']):,.2f}"
wcr, wco = float(wv["p2526_from_committee_reports"]), float(wv["p2526_conduit_only"])
e_war = f"${float(wv['p2020_24_corrected']):,.0f}"
CH = [
    ("all", "1", "from people who list Nvidia, $23,552", f"from people who list Nvidia, {new8}", "headline and lead"),
    ("all", "1", "From people listing Nvidia: $709.50", f"From people listing Nvidia: {newwar}", "Warren's box"),
    ("all", "1", "gave the eight $23,552 from 29 people", f"gave the eight {new8} from {newp} people", "lead text"),
    ("all", "4", "$23k $83 $710", f"$23k $83 ${float(wv['p2526_corrected'])/1000:,.0f}k", "bills table row 'From people listing Nvidia' (rounded)"),
    ("all", "4", "Warren $709.50)", f"Warren {newwar})", "bills table note (exact)"),
    ("all", "6", "none of the 29 people who list Nvidia", f"none of the {newp} people who list Nvidia", "givers note"),
    ("all", "8", "five to Warren only ($709.50)", f"six to Warren only ({newwar})", "one-leader note"),
    ("all", "9", "Of the $23,552 from people who list Nvidia", f"Of the {new8} from people who list Nvidia", "where it ended up"),
    ("all", "12", "gave the eight $23,552, $22,760 of it to Khanna", f"gave the eight {new8}, $22,760 of it to Khanna", "headline"),
    ("all", "12", "Anthropic $0 Nvidia $709.50", f"Anthropic $0 Nvidia {newwar}", "table"),
    ("all", "12", "Warren $709.50 from five people in 57 gifts ($54 on her campaign’s reports, $655.50 in ActBlue’s earmarks)",
     f"Warren {newwar} from six people in {wv['p2526_gifts']} gifts (${wcr:,.0f} on her campaign’s reports, ${wco:,.2f} in ActBlue’s earmarks)", "text"),
    ("all", "12", "Khanna $8,250, Warren $6,560 and Scott $50", f"Khanna $8,250, Warren {e_war} and Scott $50", "earlier years"),
    ("all", "13", "or the $23,552 from people", f"or the {new8} from people", "lobbyists card note"),
    ("banking", "1", "Warren $709.50 (five people, 57 gifts: $54 on her campaign’s reports, $655.50 through ActBlue",
     f"Warren {newwar} (six people, {wv['p2526_gifts']} gifts: ${wcr:,.0f} on her campaign’s reports, ${wco:,.2f} through ActBlue", "lead"),
    ("banking", "1", "people who list Nvidia gave Warren $6,560 and Scott $50", f"people who list Nvidia gave Warren {e_war} and Scott $50", "earlier years"),
    ("banking", "7", "gave her campaign $709.50 (card 1)", f"gave her campaign {newwar} (card 1)", "contact card note"),
]
ca = []
for s, card, old, newt, where in CH:
    txt = "\n".join("\t".join(r) for r in csv.reader(open(HH / s / "build" / "cards_text.tsv", encoding="utf-8"), delimiter="\t") if r and r[0] == card)
    ca.append(dict(set=s, card=card, where=where, old=old, new=newt, old_found_in_cards_text=int(old in txt), occurrences=txt.count(old)))
for s in ("china", "hfac", "hpsci"):
    ca.append(dict(set=s, card="-", where="every Nvidia figure", old="(Khanna $22,760 / 22 people; Mast, Meeks, Crawford, Himes, Moolenaar $0)", new="unchanged",
                   old_found_in_cards_text="", occurrences=""))
w("cards_affected.tsv", ca)

# ---- spelling patch (a diff against the measurement's two pattern lines; nothing outside this folder is changed)
NEWPAT = P.V2.replace("\\\\", "\\")
patch = []
for rel in ("tools/count.py", "tools/write_tables.py"):
    a = (OLD / rel).read_text(encoding="utf-8").splitlines(keepends=True)
    b = [ln.replace(P.V1, P.V2) if P.V1 in ln else ln for ln in a]
    assert a != b, rel
    patch += difflib.unified_diff(a, b, fromfile="a/" + rel, tofile="b/" + rel, n=1)
(SV2 / "spelling_patch.diff").write_text("".join(patch), encoding="utf-8")
print("tables written; cards rows", len(ca), "old found", sum(1 for r in ca if r["old_found_in_cards_text"] == 1))
