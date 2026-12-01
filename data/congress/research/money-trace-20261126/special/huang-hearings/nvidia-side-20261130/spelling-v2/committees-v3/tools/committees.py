#!/usr/bin/env python3
"""committees.tsv: every committee of the eight, 2020-2026, with where it was found and how round 3 counts it.
Sources: lake.fec_candidate_committee_linkages_{2020,2022,2024,2026} and lake.fec_committee_master_{2020..2026} (cand_id sponsor, names;
lake/committees_linkage.tsv, lake/committee_master_rows.tsv), lake.fec_committee_transfers_{2020,2022,2024} (joint committees transferring to the
members' committees; lake/jfc_transfers_in.tsv), the project's race list (fec_dossier.RACES, fec_member_money.jfcs for 2025-26 joint committees),
and the 22-committee list of the measurement (lobbyists-both-20261130/tables/coverage.tsv)."""
import collections, csv, sys
from pathlib import Path
H = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(H / "tools"))
import ids
csv.field_size_limit(1 << 30)
COV = H.parents[2] / "lobbyists-both-20261130" / "tables" / "coverage.tsv"
cur = {r["committee_id"]: r for r in csv.DictReader(open(COV, encoding="utf-8"), delimiter="\t")}
cm = collections.defaultdict(lambda: dict(tbl=set(), nm="", tp="", dsgn="", cand=""))
for r in csv.DictReader(open(H / "lake" / "committee_master_rows.tsv", encoding="utf-8"), delimiter="\t"):
    x = cm[r["cmte_id"]]; x["tbl"].add(r["tbl"]); x["nm"] = r["cmte_nm"]; x["tp"] = r["cmte_tp"]; x["dsgn"] = r["cmte_dsgn"]; x["cand"] = r["cand_id"] or x["cand"]
src = collections.defaultdict(set)
for r in csv.DictReader(open(H / "lake" / "committees_linkage.tsv", encoding="utf-8"), delimiter="\t"):
    src[r["cmte_id"]].add("linkage" if r["src"] == "linkage" else "committee master candidate id")
jt = collections.defaultdict(set)
for ln in open(H / "lake" / "jfc_transfers_in.tsv", encoding="utf-8"):
    y, to, j, nm, *_ = ln.rstrip("\n").split("\t")
    src[j].add("transfers to the member's committees (lake fec_committee_transfers_" + y + ")"); jt[j].add(y)
for c in ids.OWN_ADDED:
    src[c].add("committee master name / linkage")
KEY = {r["committee_id"]: r["member"] for r in cur.values()}
ROLE = {r["committee_id"]: r["role"] for r in cur.values()}
for c, v in ids.OWN_ADDED.items():
    KEY[c] = v[0]
for c, v in ids.SHARED.items():
    KEY[c] = v[0]
SHARED_2526 = {"C00493783": "crawford", "C00816108": "mast", "C00837518": "scott", "C00897918": "scott"}   # races.json shared_joint / fec_member_money.jfcs
rows = []
for c in sorted(set(cur) | set(ids.OWN_ADDED) | set(ids.SHARED) | {"C00752998"}, key=lambda c: (KEY.get(c, "zz"), c)):
    m = cm.get(c, dict(tbl=set(), nm="", tp="", dsgn="", cand=""))
    if c == "C00752998":
        rule = "not the member's: Warren, Pa. (name match only); not counted"
    elif c in cur:
        rule = "counted whole (measurement)"
    elif c in ids.OWN_ADDED:
        rule = "added: counted whole (" + ids.OWN_ADDED[c][2] + ")"
    else:
        rule = "added: shared joint committee: only the share the member's own committee reports counts (R38); gifts at it listed as context"
    rows.append(dict(member=KEY.get(c, "none (Warren, Pa.)"), committee_id=c, name=("WARREN VICTORY FUND" if c == "C00752998" else "") or m["nm"] or (cur.get(c, {}).get("committee") or ids.SHARED.get(c, ("", ""))[1]),
                     type=f"{m['tp']}/{m['dsgn']}" if m["tp"] else "", role_in_measurement=ROLE.get(c, ""),
                     cycles_in_committee_master=",".join(sorted(m["tbl"])), jfc_transfer_cycles=",".join(sorted(jt.get(c, ()))),
                     found_by="; ".join(sorted(src.get(c, set()) | ({"measurement list (coverage.tsv)"} if c in cur else set()) | ({"project race list 2025-26 (shared_joint / jfcs)"} if c in SHARED_2526 else set()))),
                     in_current_list="yes" if c in cur else "no", round3_rule=rule))
with open(H / "committees.tsv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n"); w.writeheader(); w.writerows(rows)
print(len(rows), "committees;", sum(1 for r in rows if r["in_current_list"] == "no"), "not in the current list")
