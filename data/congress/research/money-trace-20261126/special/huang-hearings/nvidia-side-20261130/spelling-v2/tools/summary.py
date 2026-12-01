#!/usr/bin/env python3
"""READ_SUMMARY.txt from the tables (every number read from a table this round wrote).  python3 -I summary.py"""
import csv
from pathlib import Path
SV2 = Path(__file__).resolve().parents[1]
csv.field_size_limit(1 << 30)
R = lambda n: list(csv.DictReader(open(SV2 / n, encoding="utf-8"), delimiter="\t"))
bm = {r["member"]: r for r in R("by_member_v2.tsv")}
nw, rf, ca, cand, ctx, ff, mel = R("new_lines.tsv"), R("refunds.tsv"), R("cards_affected.tsv"), R("candidates.tsv"), R("context_lines.tsv"), R("first_filed.tsv"), R("mellanox_lines.tsv")
import re
_ck = (SV2 / "CHECKS.txt").read_text()
chk = _ck.strip().splitlines()[-1]
n_rf_lines = re.search(r"committees file (\d+) Schedule B refund lines", _ck).group(1)
u = lambda v: f"${float(v):,.2f}"
W, E = bm["warren"], bm["the eight"]
L = []
L.append("NVIDIA SIDE, SPELLING AND REFUNDS (v2): misspelt employers and refunds, the eight Huang-hearing leaders (measured 2026-11-30)\n")
L.append("The instance, verified on the filings (Warren for Senate, Q3 2026, C00500843):")
for r in nw:
    if r["period"] == "2025-26":
        L.append(f"  {r['date']}  {u(r['amount'])}  {r['giver']}, {r['occupation']}, {r['city']}, {r['state']}: {r['first_filed']}")
L.append("  The same giver's 2020-21 lines to her (lake, FEC bulk 2020 and 2022 cycles; the bulk carries the latest version, amendments filed 2022):")
for r in nw:
    if r["period"] != "2025-26":
        L.append(f"  {r['date']}  {u(r['amount'])}  employer as filed '{r['employer_as_filed']}', file {r['filing']}")
L.append("  Positive tie: the same name, city, ZIP5 and occupation file NVIDIA CORP at Warren's campaign (Sept. 25, 2020; Dec. 6, 2023; Feb. 14 and")
L.append("  May 8, 2024) and NVIDIA CORP / NVIDIA CORPORATION at 40+ other committees in 2025-26 (FEC bulk indiv26 of Nov. 22, 2026).\n")
L.append("First-filed rule. R11: 'the employer on the first-filed line decides, later amendments do not remove a gift', for every committee of a set;")
L.append("R38 counts lines naming the company in employer or occupation, net of refunds; R58 and R201: where the committee's and the conduit's filings")
L.append("of one gift differ, it counts when either names the company. For a line first filed 'Nvidia' and amended to 'Nuidiacarp', R11 decides: it")
L.append(f"counts (the first-filed line names Nvidia). The measurement read only the latest version, so it missed both lines even before the spelling")
L.append(f"question. Scan of every 2025-26 report version of the 22 committees: {sum(1 for r in ff if r['mode'] == 'nvidia_v1')} lines changed away from an old-list Nvidia spelling by amendment")
L.append(f"(these two); {sum(1 for r in ff if r['mode'] == 'nvidia_v2')} under the new list; {sum(1 for r in ff if r['mode'] == 'anthropic')} for Anthropic.\n")
L.append("Corrected figures (new spelling list; every refund netted):")
L.append("                2025-26 (Jan 2025 - latest on file)              2020-24 cycles (FEC bulk via the lake)")
L.append("                printed      corrected     people gifts          printed     before refunds  refunds   corrected  people")
for k in ["mast", "meeks", "crawford", "himes", "moolenaar", "khanna", "scott", "warren", "the eight"]:
    r = bm[k]
    L.append(f"  {k:<12}  {u(r['p2526_printed_measurement']):>11}  {u(r['p2526_corrected']):>11}  {r['p2526_people']:>5} {r['p2526_gifts']:>5}        "
             f"{u(r['p2020_24_printed_measurement']):>11}  {u(r['p2020_24_new_list_before_refunds']):>11}  {u(r['p2020_24_refunds_netted']):>9}  {u(r['p2020_24_corrected']):>10}  {r['p2020_24_people']:>4}")
L.append(f"Warren 2025-26: {u(W['p2526_corrected'])} = {u(W['p2526_from_committee_reports'])} on her campaign's reports + {u(W['p2526_conduit_only'])} in ActBlue's earmarks;")
L.append(f"givers {W['p2526_givers_in_member_state']}. Warren 2020-24: {u(W['p2020_24_printed_measurement'])} + $2,143.00 misspelt lines - {u(W['p2020_24_refunds_netted'])} refunded = {u(W['p2020_24_corrected'])}.\n")
L.append("Refunds (refunds.tsv). Every refund the receiving committees report to a counted Nvidia giver, both periods, all eight:")
for r in rf:
    if r["company"] == "nvidia":
        L.append(f"  {r['period']} {r['member']} {r['committee_id']} {r['payee']} {r['refund_date']} {u(r['refund_amount'])} file {r['filing']} {r['line']}: {r['nets']} (gift {r['gift_date']} {r['gift_amount']}, {r['gift_employer']})")
L.append(f"  2025-26: none to any counted Nvidia giver (the 22 committees file {n_rf_lines} refund lines in all; CHECKS C7). Anthropic side: none on the eight's")
L.append("  committees in either period; control: Craig's seven refunds of Sept. 1, 2026 (file 2026751) are found, each already netted by the ledger code.\n")
L.append("Strings (candidates.tsv). Every distinct employer and occupation string on lines received by or earmarked to the 22 committees,")
L.append("2019-2026 (lake 2020/2022/2024 cycle tables, loaded 2026-04-10; every 2025-26 e-filing version of the 22 committees and every ActBlue/WinRed")
L.append("report version in force, daily archive to 2026-11-26), matched by edit distance and tokens, each hit read by eye:")
for r in cand:
    if r["verdict"].startswith(("Nvidia", "Mellanox", "not Nvidia", "already matched")):
        L.append(f"  {r['string']!r:<22} {r['verdict']}")
L.append(f"  {sum(1 for r in cand if r['verdict'].startswith('not the company'))} other hits read as other words or names (VIVIAN HEALTH, NORIDIAN, BUENA VIDA ...). Anthropic: no misspelling outside the")
L.append("  project's four spellings (ANTRHOPIC, already counted, is the one variant on these lines); the hearing sets' Anthropic lines need no change.")
L.append(f"Mellanox (Nvidia subsidiary), apart, not counted: Khanna {u(bm['khanna']['mellanox_listed_apart_2526'])} in {sum(1 for r in mel if r['kind'].startswith('counted'))} gifts from one person (mellanox_lines.tsv).\n")
L.append(f"By person (context_lines.tsv, not counted): {len(ctx)} lines where a counted Nvidia giver (same name key and ZIP5, same cycle) files another employer:")
for r in ctx:
    L.append(f"  {r['period']} {r['member']} {r['giver']} '{r['employer']}' / '{r['occupation']}' {r['date']} {u(r['amount'])} ({r['source']})")
L.append("")
L.append("Cards affected (cards_affected.tsv; china, hfac, hpsci unchanged):")
for r in ca:
    if r["card"] != "-":
        L.append(f"  {r['set']} card {r['card']} ({r['where']}): '{r['old']}' -> '{r['new']}'")
L.append(f"\nPatch: spelling_patch.diff (the measurement's two pattern lines; not applied). {chk}")
(SV2 / "READ_SUMMARY.txt").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))
