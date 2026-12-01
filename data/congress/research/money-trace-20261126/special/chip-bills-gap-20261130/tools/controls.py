"""Controls for the chip-bill gap measure. C1: the broad search finds the four bills of the Nov. 12 release and the GAIN AI Act (both chambers).
C2: planted bills in a COPY of the scan are found by the broad search (and the stealth one by the proposed rule, not by the current rule).
C3: the proposed check fails on the real table and passes on a planted-complete copy; a copy with one row removed fails again.
Usage: python3 -I controls.py <work_dir> <out_dir>"""
import sys, json, csv, subprocess, shutil
from pathlib import Path
W, O = Path(sys.argv[1]), Path(sys.argv[2]); T = Path(__file__).resolve().parent
M = Path("/mnt/data/projects/anthropic/congress/research/money-trace-20261126")
res = []
def ok(name, cond, detail): res.append([name, "pass" if cond else "FAIL", detail]); return cond
cand = {r["code"] for r in csv.DictReader(open(W / "cand.tsv"), delimiter="\t")}
want = ["hr6875", "s4456", "hr3447", "s1705", "hr8170", "s4281", "hr2683", "s3519", "hr5885", "s3150"]
ok("C1 search finds Nov. 12 four + GAIN AI", all(c in cand for c in want), "missing: " + " ".join(c for c in want if c not in cand) or "none")
# C2 planted copy
B = [json.loads(l) for l in open(W / "bulk119.jsonl")]
tmpl = next(r for r in B if r["code"] == "hr3303")
p1 = dict(tmpl, code="hr99901", title="Prevent Advanced GPU Diversion Act", titles=[["Short Title(s) as Introduced", "Prevent Advanced GPU Diversion Act"],
          ["Official Title as Introduced", "To prohibit the export of advanced graphics processing units to countries of concern."]], summaries=[], subjects=[], policy="")
p2 = dict(tmpl, code="hr99902", title="Protect Our Silicon Act", titles=[["Short Title(s) as Introduced", "Protect Our Silicon Chips Act"],
          ["Official Title as Introduced", "To establish a whistleblower program at the Bureau of Industry and Security."]],
          summaries=["This bill creates a whistleblower incentive program for individuals who report violations of U.S. export control laws."], subjects=["Trade restrictions"], policy="Foreign Trade and International Finance")
cp = W / "planted_copy.jsonl"
shutil.copyfile(W / "bulk119.jsonl", cp)
with open(cp, "a") as f:
    for p in (p1, p2): f.write(json.dumps(p) + "\n")
subprocess.run([sys.executable, "-I", str(T / "candidates.py"), str(cp), str(W / "cand_planted.tsv")], check=True, capture_output=True)
cp_c = {r["code"] for r in csv.DictReader(open(W / "cand_planted.tsv"), delimiter="\t")}
ok("C2a planted GPU title found by broad search", "hr99901" in cp_c, "")
ok("C2b planted stealth title found by broad search", "hr99902" in cp_c, "")
sys.path.insert(0, str(T)); import project_rule as PR, proposed_rule as PP
ok("C2c current rule misses the stealth plant (reproduces the H.R. 6322 gap)", PR.verdict(p2)[0] == "", "")
ok("C2d proposed rule finds the stealth plant", PP.verdict(p2) != "", PP.verdict(p2))
ok("C2e current rule finds the GPU plant (control that the copy works)", PR.verdict(p1)[0] != "", PR.verdict(p1)[0])
# C3 proposed check
chk = [sys.executable, "-I", str(T / "check_chip_bills.py"), str(O / "chip_export_reference.tsv")]
real = subprocess.run(chk + [str(M / "bills/member_subject_bills.tsv"), str(W / "bulk119.jsonl"), str(W / "fresh.jsonl")], capture_output=True, text=True)
ok("C3a check FAILS on the real table", real.returncode == 1, real.stdout.strip())
rows = list(csv.DictReader(open(M / "bills/member_subject_bills.tsv"), delimiter="\t")); cols = list(rows[0].keys())
F = {json.loads(l)["code"]: json.loads(l) for l in open(W / "fresh.jsonl")}
ref = [r["code"] for r in csv.DictReader(open(O / "chip_export_reference.tsv"), delimiter="\t")]
roster = [r for r in csv.reader(open("/mnt/data/projects/anthropic/congress/research/roster_serving.csv")) if r and not r[0].startswith("#")]
SERV = {r[5] for r in roster[1:] if r[5] != "VACANT"}
have = {(r["code"], r["bioguide"]) for r in rows if "chip exports" in (r["rules"] or "").split("; ")}
fixed = [dict(r, rules="; ".join(x for x in r["rules"].split("; ") if x != "chip exports")) if r["code"] in ("hr1615", "s753", "s5254") else r for r in rows]
for c in ref:
    r = F[c]
    for b in ({r["sponsor"]} | {y["bio"] for y in r["cosponsors"] if not y["wd"]}) & SERV:
        if (c, b) not in have: fixed.append(dict({k: "" for k in cols}, code=c, bioguide=b, rules="chip exports"))
def wt(p, rs):
    with open(p, "w", newline="") as f:
        w = csv.DictWriter(f, cols, delimiter="\t", lineterminator="\n"); w.writeheader(); w.writerows(rs)
wt(W / "msb_planted_complete.tsv", fixed)
good = subprocess.run(chk + [str(W / "msb_planted_complete.tsv"), str(W / "bulk119.jsonl"), str(W / "fresh.jsonl")], capture_output=True, text=True)
ok("C3b check PASSES on a planted-complete copy", good.returncode == 0, good.stdout.strip())
drop = [r for r in fixed if not (r["code"] == "hr6322" and r["bioguide"] == "C001087")]
wt(W / "msb_planted_drop.tsv", drop)
bad = subprocess.run(chk + [str(W / "msb_planted_drop.tsv"), str(W / "bulk119.jsonl"), str(W / "fresh.jsonl")], capture_output=True, text=True)
ok("C3c check FAILS again with Crawford's H.R. 6322 row removed", bad.returncode == 1, bad.stdout.strip())
with open(O / "controls.tsv", "w", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n"); w.writerow(["control", "result", "detail"]); w.writerows(res)
for r in res: print(*r, sep=" | ")
sys.exit(0 if all(r[1] == "pass" for r in res) else 1)
