"""Proposed check (to become a gate beside scripts/ai_bills.py's check()): fails while any bill on the reference list of chip-export bills
(chip_export_reference.tsv) lacks a "chip exports" row in the member table for one of its serving sponsors or cosponsors (from the status
records), or while the table carries "chip exports" on a bill the reference list classes out. Exit 1 on any miss, 0 when complete.
Usage: python3 -I check_chip_bills.py <reference.tsv> <member_subject_bills.tsv> <bulk.jsonl> [fresh.jsonl ...]"""
import sys, csv, json, re
ref = {r["code"] for r in csv.DictReader(open(sys.argv[1]), delimiter="\t")}
out_codes = {"hr1615", "s753", "s5254"}                                 # classed out with reason in classes.tsv (EXIM sentences)
B = {}
for p in sys.argv[3:]:
    for l in open(p): r = json.loads(l); B[r["code"]] = r
roster = [r for r in csv.reader(open("/mnt/data/projects/anthropic/congress/research/roster_serving.csv")) if r and not r[0].startswith("#")]
SERV = {r[5] for r in roster[1:] if r[5] != "VACANT"}
have = set(); wrong = set()
for x in csv.DictReader(open(sys.argv[2]), delimiter="\t"):
    if "chip exports" in (x["rules"] or "").split("; "):
        have.add((x["code"], x["bioguide"]))
        if x["code"] in out_codes: wrong.add((x["code"], x["bioguide"]))
miss = []
for c in sorted(ref):
    r = B[c]
    hs = {r["sponsor"]} | {y["bio"] for y in r["cosponsors"] if not y["wd"]}
    for b in sorted(hs & SERV):
        if (c, b) not in have: miss.append((c, b))
bills = sorted({c for c, _ in miss})
print(f"reference bills {len(ref)}; member-bill pairs missing {len(miss)} on {len(bills)} bills: {' '.join(bills)}; wrongly in {len(wrong)}")
sys.exit(1 if miss or wrong else 0)
