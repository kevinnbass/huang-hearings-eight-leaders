#!/usr/bin/env python3
"""Checks for the Nvidia-side measurement; each with a control. Writes ../CHECKS.txt; exit 1 on any FAIL.

  python3 -I checks.py
K1 by_member = sum of gifts_nvidia.tsv counted+refund lines (Decimal, a second pass over the written table); control: +$1 planted fails.
K2 second route: the own-committee lines from the bulk archive (raw/, bulk_scan.py; a separate parser over separate files), latest version of each
   report, non-memo SA11 individual lines with Nvidia in employer/occupation, less SB refunds lines lines_for matched = committee-report part of K1.
K3 Anthropic control: the same code reproduces rankings.tsv dollars, people and gifts for all eight (control_anthropic.tsv).
K4 planted lines: an Nvidia line in Mast for Congress, a misspelt "NIVIDIA" line in Himes's leadership PAC and a conduit earmark "NVDIA" to
   Moolenaar are each found and counted; a planted "INVIDIAN LLC" line is not.
K5 sibling sets: banking v6 (Warren $54, 9 gifts, 2 people; Scott $0), china (Khanna $18,069, 9 people; Moolenaar $0), hfac (no Nvidia line
   for Mast, Meeks), the three-chairmen repository (no Nvidia-employed giver to Mast, Moolenaar, Crawford): compared, disagreements printed.
K6 FEC bulk file indiv26 (2026-11-22) and the lake's 2025 table: every Nvidia line there for the eight's committees is in gifts_nvidia.tsv
   (same giver, date, amount), or listed with its reason.
"""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import collections, csv, pickle, re, sys
from decimal import Decimal
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "tools"))
KEYS = ["mast", "meeks", "crawford", "himes", "moolenaar", "khanna", "scott", "warren"]
NV = re.compile(r"\b(NVIDIA|NVDIA|NIVIDIA|NVIDA|NIVIDA|NVIDEA|NVIDIACORP|NVIDIACORPORATION)\b")
OUT = []
bad = 0


def say(ok, line):
    global bad
    bad += 0 if ok else 1
    OUT.append(("PASS  " if ok else "FAIL  ") + line)


def tsv(name):
    return list(csv.DictReader(open(HERE / "tables" / name, encoding="utf-8"), delimiter="\t"))


def k1():
    g = tsv("gifts_nvidia.tsv")
    bm = {r["member"]: r for r in tsv("by_member.tsv")}
    def tot(rows):
        s = collections.defaultdict(Decimal)
        for r in rows:
            if r["kind"].startswith("counted") or r["kind"] == "refund":
                s[r["member"]] += Decimal(r["amount"])
        return s
    s = tot(g)
    ok = all(s[k] == Decimal(bm[k]["nvidia_counted_usd"]) for k in KEYS)
    say(ok, "K1 by_member.tsv = sum of counted lines in gifts_nvidia.tsv for all eight: " + ", ".join(f"{k} {s[k]}" for k in KEYS))
    planted = g + [dict(g[0], member="himes", amount="1.00", kind="counted")]
    s2 = tot(planted)
    say(s2["himes"] != Decimal(bm["himes"]["nvidia_counted_usd"]), "K1 control: a planted $1 counted line for Himes makes the comparison fail")


def k2():
    d = pickle.load(open(HERE / "work" / "count_result.pickle", "rb"))
    own = d["own"]
    # latest version per (filer, coverage) among the raw own files: read the header lines
    heads = []
    for p in (HERE / "raw").glob("*.tsv"):
        h = p.open(encoding="utf-8").readline().rstrip("\n").split("\t")
        if h[1] == "own":
            heads.append((h, p))
    latest = {}
    for h, p in heads:
        if not h[4].upper().startswith(("F3", "F3X")) or h[4].upper().startswith("F3L") or h[6] < "20250101":
            continue      # the window: reports covering 2025 on (earlier years are gifts_nvidia_2020_2024.tsv, from the lake)
        k = (h[2], h[5], h[6])
        if k not in latest or int(h[3]) > int(latest[k][0][3]):
            latest[k] = (h, p)
    s = collections.defaultdict(Decimal)
    n = collections.Counter()
    for (filer, _, _), (h, p) in latest.items():
        mem = next((k for k in KEYS if filer in own[k]), None)
        if mem is None:
            continue
        for ln in p.read_text(encoding="utf-8").split("\n")[1:]:
            x = [v.strip().strip('"') for v in ln.split("|")]
            if len(x) < 25 or not x[0].upper().startswith("SA11") or x[5] != "IND":
                continue
            if (x[42].strip().upper() if len(x) > 42 else "") == "X":
                continue
            if NV.search((x[23] + " | " + x[24]).upper()):
                s[mem] += Decimal(x[20] or "0")
                n[mem] += 1
    g = tsv("gifts_nvidia.tsv")
    mine = collections.defaultdict(Decimal)
    refunded = collections.defaultdict(Decimal)
    for r in g:
        if r["source"] != "committee report":
            continue
        if r["kind"].startswith("counted") or r["kind"] == "refund":
            mine[r["member"]] += Decimal(r["amount"])
        if r["kind"] == "refunded (not counted)":
            refunded[r["member"]] += Decimal(r["amount"])
    diffs = {k: (s[k], mine[k] + refunded[k]) for k in KEYS if s[k] != mine[k] + refunded[k]}
    say(not diffs, f"K2 second route (bulk archive, own parser, {len(latest)} latest reports): gross Nvidia lines per member equal counted + refunded "
        f"lines from the ledger code; lines {dict(n)}; differences {diffs}")
    say(len(latest) > 50 and sum(n.values()) > 0, "K2 control: the second route read reports and saw lines (it can see a hit)")


def k3():
    c = tsv("control_anthropic.tsv")
    say(all(r["result"] == "PASS" for r in c), "K3 Anthropic control, same code: " + "; ".join(
        f"{r['member']} {r['recomputed_usd']}/{r['recomputed_people']}/{r['recomputed_gifts']} vs {r['rankings_usd']}/{r['rankings_people']}/{r['rankings_gifts']} {r['result']}" for r in c))


def k4():
    import count as cnt
    con = cnt.conduit_lines()
    base = cnt.summarize(cnt.run("nvidia", con)["rows"])
    plants = [("mast", dict(committee_id="C00632257", tran="PLANT1", file=999999901, line_no=1, line="SA11AI", entity="IND", name="PLANT, ANNE",
                            employer="NVIDIA CORP", occupation="ENGINEER", date="2026-03-01", amount=777.0, memo_code="", memo_text="", back_ref="",
                            donor_committee_id="", donor_committee="", city="SANTA CLARA", state="CA", zip="95051", election="P2026", aggregate=777.0)),
              ("himes", dict(committee_id="C00494112", tran="PLANT2", file=999999902, line_no=1, line="SA11AI", entity="IND", name="PLANT, BEN",
                             employer="NIVIDIA", occupation="ENGINEER", date="2026-03-02", amount=333.0, memo_code="", memo_text="", back_ref="",
                             donor_committee_id="", donor_committee="", city="AUSTIN", state="TX", zip="78701", election="P2026", aggregate=333.0)),
              ("meeks", dict(committee_id="C00430991", tran="PLANT3", file=999999903, line_no=1, line="SA11AI", entity="IND", name="PLANT, CARL",
                             employer="INVIDIAN LLC", occupation="CONSULTANT", date="2026-03-03", amount=555.0, memo_code="", memo_text="", back_ref="",
                             donor_committee_id="", donor_committee="", city="QUEENS", state="NY", zip="11434", election="P2026", aggregate=555.0))]
    for _, p in plants:
        c = cnt.fd.load_committee(p["committee_id"])
        c["A"].append(dict(c["A"][0], **p))
    con2 = con + [dict(conduit="WinRed", conduit_id="C00694323", file="999999904", line="SA11AI", tran="PLANT4", back_ref="", entity="IND",
                       name="PLANT, DORA", city="MIDLAND", state="MI", zip="48640", election="G2026", date="2026-09-01", amount=222.0,
                       employer="NVDIA", occupation="ANALYST", donor_committee_id="", memo_code="X",
                       memo_text="EARMARKED FOR MOOLENAAR FOR CONGRESS (C00561530)", earmarked_for="C00561530")]
    after = cnt.summarize(cnt.run("nvidia", con2)["rows"])
    delta = {k: round(after[k]["usd"] - base[k]["usd"], 2) for k in KEYS}
    want = {"mast": 777.0, "himes": 333.0, "moolenaar": 222.0}
    say(all(abs(delta[k] - want.get(k, 0.0)) < 0.005 for k in KEYS),
        f"K4 planted: Mast +777 (NVIDIA CORP), Himes leadership PAC +333 (NIVIDIA), Moolenaar +222 (conduit NVDIA) found; Meeks 'INVIDIAN LLC' +555 not counted; deltas {delta}")


def k5():
    """Reconciliation, not agreement: each sibling figure must equal the part of this measurement it searched (the committees' own reports),
    and the whole difference must be lines of a kind the sibling did not search (conduit-only earmarks), listed in gifts_nvidia.tsv."""
    bm = {r["member"]: r for r in tsv("by_member.tsv")}
    H = HERE.parent
    lines = []
    bk = list(csv.DictReader(open(H / "banking/tables/nvidia_employer_gifts.tsv", encoding="utf-8"), delimiter="\t"))
    w = [r for r in bk if r["recipient"] == "warren"]
    def part(k, printed_usd, printed_people, what):
        cr, tot = Decimal(bm[k]["nvidia_from_committee_reports_usd"]), Decimal(bm[k]["nvidia_counted_usd"])
        co = Decimal(bm[k]["nvidia_conduit_only_usd"])
        nt = Decimal(bm[k]["nvidia_notice_only_usd"])
        ok = cr == Decimal(printed_usd) and (printed_people is None or int(bm[k]["nvidia_from_committee_reports_people"]) == printed_people) and cr + co + nt == tot
        lines.append((k, ok, f"{what}: sibling prints ${printed_usd}" + (f", {printed_people} people" if printed_people is not None else "")
                      + f"; this measurement, committees' own reports ${cr} ({bm[k]['nvidia_from_committee_reports_people']} people); plus conduit-only "
                      + f"${co} ({bm[k]['nvidia_conduit_only_gifts']} gifts, {bm[k]['nvidia_conduit_only_new_people']} more people); plus 48-hour-notice-only ${nt} "
                      + f"({bm[k]['nvidia_notice_only_gifts']} gifts, {bm[k]['nvidia_notice_only_new_people']} more people) = ${tot}, {bm[k]['nvidia_people']} people"
                      + ("" if co + nt == 0 else "  << DISAGREES with what the set prints")))
    part("warren", sum(Decimal(r["usd"]) for r in w), len({r["surname"] for r in w}), "banking v6 Warren")
    part("scott", "0", 0, "banking v6 Scott")
    part("khanna", "18069", 9, "china Khanna")
    part("moolenaar", "0", 0, "china Moolenaar")
    hf = {r["member"]: r for r in csv.DictReader(open(H / "hfac/tables/nvidia_gifts_check.tsv", encoding="utf-8"), delimiter="\t")}
    part("mast", "0", 0 if hf["mast"]["lines_naming_nvidia"] == "0" else -1, "hfac Mast (no line names Nvidia)")
    part("meeks", "0", 0 if hf["meeks"]["lines_naming_nvidia"] == "0" else -1, "hfac Meeks (no line names Nvidia)")
    repo = Path((_RCH + "/research/employee_gifts.csv"))
    rr = list(csv.DictReader(open(repo, encoding="utf-8")))
    nvr = [r for r in rr if r["side"] != "anthropic"]
    for k in ("mast", "moolenaar", "crawford"):
        part(k, "0", 0 if not nvr else -1, f"three-chairmen repo {k} (no Nvidia-employed giver)")
    for k, ok, what in lines:
        say(ok, f"K5 reconciliation [{k}]: {what}")
    say(len(bk) > 0 and len(hf) > 0 and len(rr) > 0, "K5 control: the sibling tables were read (rows: banking %d, hfac %d, repo %d)" % (len(bk), len(hf), len(rr)))


def k6():
    g = tsv("gifts_nvidia.tsv")
    have = collections.Counter((r["giver"].upper().replace(" ", ""), r["date"], Decimal(r["amount"])) for r in g if r["kind"] != "unitemized-not-visible" and r["amount"])
    d = pickle.load(open(HERE / "work" / "count_result.pickle", "rb"))
    own = d["own"]
    missing, seen, n = [], set(), 0
    for r in csv.DictReader(open(HERE / "bulkfile/indiv26_eight.tsv", encoding="utf-8"), delimiter="\t"):
        if r["mode"] != "nvidia" or r["SUB_ID"] in seen or r["MEMO_CD"] == "X":
            continue
        seen.add(r["SUB_ID"])
        n += 1
        dt = r["TRANSACTION_DT"]
        key = (r["NAME"].upper().replace(" ", ""), f"{dt[4:]}-{dt[:2]}-{dt[2:4]}", Decimal(r["TRANSACTION_AMT"]))
        if have[key] <= 0:
            missing.append(key)
    say(not missing, f"K6 FEC bulk file indiv26 (as of 2026-11-22): {n} non-memo Nvidia lines for the eight's committees, all in gifts_nvidia.tsv; missing {missing[:5]}")
    an = sum(1 for r in csv.DictReader(open(HERE / "bulkfile/indiv26_eight.tsv", encoding="utf-8"), delimiter="\t") if r["mode"] == "anthropic")
    say(an > 0, f"K6 control: the same bulk-file filter sees Anthropic lines for the eight ({an} rows)")
    lk, nl = [], 0
    for r in csv.DictReader(open(HERE / "lake/own_2026.tsv", encoding="utf-8"), delimiter="\t"):
        if not r.get("cmte_id") or not NV.search((r["employer"] + " | " + r["occupation"]).upper()) or r["memo_cd"] == "X":
            continue
        nl += 1
        dt = r["transaction_dt"]
        key = (r["name"].upper().replace(" ", ""), f"{dt[4:]}-{dt[:2]}-{dt[2:4]}", Decimal(r["transaction_amt"]))
        if have[key] <= 0:
            lk.append(key)
    for r in csv.DictReader(open(HERE / "lake/conduit_2026.tsv", encoding="utf-8"), delimiter="\t"):
        if not r.get("cmte_id") or not NV.search((r["employer"] + " | " + r["occupation"]).upper()):
            continue
        nl += 1
        dt = r["transaction_dt"]
        key = (r["name"].upper().replace(" ", ""), f"{dt[4:]}-{dt[:2]}-{dt[2:4]}", Decimal(r["transaction_amt"]))
        if have[key] <= 0:
            lk.append(key)
    say(not lk, f"K6 lake fec_itcont_2026 (2025 lines, own committees and conduit earmarks): {nl} non-memo Nvidia lines for the eight's committees, all in gifts_nvidia.tsv; missing {lk[:5]}")


if __name__ == "__main__":
    for f in (k1, k2, k3, k5, k6, k4):
        try:
            f()
        except Exception as e:  # a check that cannot run is a FAIL
            say(False, f"{f.__name__} raised {type(e).__name__}: {e}")
    OUT.append(f"checks: {bad} FAIL")
    (HERE / "CHECKS.txt").write_text("\n".join(OUT) + "\n", encoding="utf-8")
    print("\n".join(OUT))
    sys.exit(1 if bad else 0)
