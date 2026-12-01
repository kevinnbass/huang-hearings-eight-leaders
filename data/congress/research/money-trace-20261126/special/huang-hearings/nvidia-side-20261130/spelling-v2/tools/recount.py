#!/usr/bin/env python3
"""Recount of the Nvidia side with the corrected spelling list, refunds netted for every counted line, the first-filed rule (R11) read
from every report version, and the Anthropic control.

  python3 -I recount.py [--plant]     writes ../work/recount.pickle (and with --plant ../work/recount_plant.pickle: planted lines and
                                      a planted refund, as a control; nothing else differs)

2025-26: the measurement's own engine (../../tools/count.py = fec_member_money.lines_for, refunds and R200 included for committee-report
lines), with its raw folder pointed at ../raw (scan_raw.py: every line, any employer) and the pattern replaced. Refunds to givers whose
counted line is a conduit earmark or a 48-hour notice (count.py does not net those) are netted here: a Schedule B refund line (SB20/SB28,
not memo) of the member's committee to the same person (fec_member_money.person), same amount, dated on or after the gift; the latest such
gift on or before the refund (R54); refunds lines_for already used are recognised and not used twice.
2020-24: lake FEC bulk tables (fec_individual_contributions_2020/2022/2024, loaded 2026-04-10; the bulk file carries the latest version
of each report), the measurement's write_tables.py logic (not memo, dedup by sub_id, conduit line dropped when the committee's own line of
the same gift lies within 3 days), plus refunds: the committee's 22Y lines (contribution refund to an individual) to the same person.
"""
from __future__ import annotations
import collections, csv, datetime as dt, importlib.util, pickle, re, sys
from pathlib import Path

SV2 = Path(__file__).resolve().parents[1]
OLD = SV2.parent
sys.path.insert(0, str(SV2 / "tools"))
import patterns as P                                    # noqa: E402
spec = importlib.util.spec_from_file_location("nv_count", OLD / "tools" / "count.py")
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)
C.HERE = SV2                                            # conduit and notice lines from ../raw (every line, any employer)
C.NOTICES = C.notice_lines()
C.PATTERNS["nvidia"] = P.RX["nvidia_v1"]
C.PATTERNS["nvidia_v2"] = P.RX["nvidia_v2"]
C.PATTERNS["mellanox"] = P.RX["mellanox"]
fd, fmm, pa = C.fd, C.fmm, C.pa
KEYS = C.KEYS
person = fmm.person
csv.field_size_limit(1 << 30)
PLANT = "--plant" in sys.argv


def near_after(g, r):
    return g <= r


def refunds_2526(mode: str, res: dict, keys=None, extra_b: dict | None = None) -> list[dict]:
    """Every Schedule B refund line of each member's committees to a counted giver of this mode; what nets it."""
    out = []
    keys = keys or KEYS
    rows = res["rows"]
    for key in keys:
        ks = C.kinds(key)
        mine = [r for r in rows if r["member"] == key]
        persons = {person(r["giver"]) for r in mine if r["kind"].startswith("counted") or r["kind"].startswith("refund")}
        if not persons:
            continue
        for cid, kind in ks:
            c = fd.load_committee(cid)
            bl = list(c["B"]) + (extra_b.get(cid, []) if extra_b else [])
            for b in sorted(bl, key=lambda b: b["date"]):
                if not b["line"].startswith(("SB20", "SB28")) or b["memo_code"] == "X" or person(b["payee"]) not in persons:
                    continue
                p = person(b["payee"])
                # already used by lines_for (a committee-report line marked refunded on this date, or a partial-refund line of this tran)
                used = [r for r in mine if r["committee_id"] == cid and person(r["giver"]) == p and
                        ((r["kind"] == "refunded (not counted)" and f"refunded {b['date']}" in r["note"] and abs(float(r["amount"]) - b["amount"]) < 0.005)
                         or (r["kind"] == "refund" and str(r["tran"]) == str(b["tran"])))]
                row = dict(period="2025-26", mode=mode, member=key, committee_id=cid, committee=c["name"], payee=b["payee"], refund_date=b["date"],
                           refund_amount=round(b["amount"], 2), filing=b["file"], line_no=b["line_no"], line=b["line"], tran=b["tran"],
                           purpose=b["purpose"], memo_text=b.get("memo_text", ""))
                if used:
                    out.append(dict(row, nets="already netted by the ledger code (lines_for)", gift_date=used[0]["date"], gift_amount=used[0]["amount"],
                                    gift_source=used[0]["source"], gift_employer=used[0]["employer"], new=0))
                    continue
                cand = [r for r in mine if r["committee_id"] == cid and person(r["giver"]) == p and r["kind"].startswith("counted")
                        and not r.get("_refunded") and abs(float(r["amount"]) - b["amount"]) < 0.005 and r["date"] <= b["date"]]
                cand.sort(key=lambda r: r["date"], reverse=True)
                if cand:
                    g = cand[0]
                    g["_refunded"] = b["date"]
                    out.append(dict(row, nets="netted here (the counted line is a " + g["source"] + ")", gift_date=g["date"], gift_amount=g["amount"],
                                    gift_source=g["source"], gift_employer=g["employer"], new=1))
                else:
                    out.append(dict(row, nets="no counted line of that person, committee and amount on or before it: context", gift_date="", gift_amount="",
                                    gift_source="", gift_employer="", new=0))
    return out


def summarize(rows, keys=KEYS):
    out = {}
    for key in keys:
        rs = [r for r in rows if r["member"] == key and (r["kind"].startswith("counted") or r["kind"] == "refund")]
        rs_net = [r for r in rs if not r.get("_refunded")]
        pos = [r for r in rs_net if float(r["amount"]) > 0]
        out[key] = dict(usd=round(sum(float(r["amount"]) for r in rs_net), 2), people=len({pa.key(r["giver"]) for r in pos}), gifts=len(pos),
                        usd_before_new_refunds=round(sum(float(r["amount"]) for r in rs), 2))
    return out


# ---------------------------------------------------------------- 2020-2024 (lake)
def iso(d):
    return f"{d[4:]}-{d[:2]}-{d[2:4]}" if len(d) == 8 else d


def early(rx, extra_lines=None):
    own = {k: [c for c, _ in C.kinds(k)] for k in KEYS}
    rows, refunds, seen = [], [], set()
    paths = sorted((SV2 / "lake").glob("*_20[12][024].tsv"))
    allr = []
    for p in paths:
        allr += list(csv.DictReader(open(p, encoding="utf-8"), delimiter="\t"))
    allr += extra_lines or []
    for r in allr:
        if r["sub_id"] in seen:
            continue
        seen.add(r["sub_id"])
        if r["entity_tp"] != "IND":
            continue
        tgt = r["cmte_id"] if r["cmte_id"] not in ("C00401224", "C00694323") else r["other_id"]
        mem = next((k for k in KEYS if tgt in own[k]), None)
        if mem is None:
            continue
        if r["transaction_tp"] == "22Y":
            refunds.append(dict(member=mem, committee_id=r["cmte_id"], payee=r["name"], refund_date=iso(r["transaction_dt"]), refund_amount=float(r["transaction_amt"]),
                                file_num=r["file_num"], tran_id=r["tran_id"], sub_id=r["sub_id"], cycle_table=r["cyc"], memo_text=r["memo_text"], zip5=r["zip5"]))
            continue
        if not rx.search(((r["employer"] or "") + " | " + (r["occupation"] or "")).upper()):
            continue
        rows.append(dict(member=mem, cycle_table=r["cyc"], committee_id=r["cmte_id"], earmarked_for=tgt if tgt != r["cmte_id"] else "", giver=r["name"],
                         employer=r["employer"], occupation=r["occupation"], city=r["city"], state=r["state"], zip5=r["zip5"], date=iso(r["transaction_dt"]),
                         amount=r["transaction_amt"], tp=r["transaction_tp"], memo_cd=r["memo_cd"], file_num=r["file_num"], tran_id=r["tran_id"],
                         sub_id=r["sub_id"], kind="memo not counted" if r["memo_cd"] == "X" else "counted"))

    def _near(a, b):
        return abs((dt.date.fromisoformat(a) - dt.date.fromisoformat(b)).days) <= 3
    own_e = [r for r in rows if not r["earmarked_for"] and r["memo_cd"] != "X"]
    used = set()
    for r in rows:
        if not r["earmarked_for"]:
            continue
        cand = [q for q in own_e if id(q) not in used and q["member"] == r["member"] and pa.key(q["giver"]) == pa.key(r["giver"]) and _near(q["date"], r["date"])]
        one = next((q for q in cand if abs(float(q["amount"]) - float(r["amount"])) < 0.005), None)
        hit = [one] if one else (cand if cand and abs(sum(float(q["amount"]) for q in cand) - float(r["amount"])) < 0.005 else [])
        if hit:
            used.update(id(q) for q in hit)
            r["kind"] = "memo not counted (same gift on the committee's own line)"
        else:
            r["kind"] = "counted (conduit)"
    for r in rows:
        if r["date"] >= "2025-01-01":
            r["kind"] = "dated 2025 or later: main window, not counted here"
    # refunds: 22Y of the receiving committee to the same person, same amount, gift on or before; latest such gift (R54)
    rf_out = []
    for b in sorted(refunds, key=lambda b: b["refund_date"]):
        cand = [r for r in rows if r["kind"].startswith("counted") and not r.get("_refunded") and r["member"] == b["member"]
                and (r["earmarked_for"] or r["committee_id"]) == b["committee_id"] and person(r["giver"]) == person(b["payee"])
                and abs(float(r["amount"]) - b["refund_amount"]) < 0.005 and r["date"] <= b["refund_date"]]
        persons = {person(r["giver"]) for r in rows if r["member"] == b["member"] and r["kind"].startswith("counted")}
        if not cand and person(b["payee"]) not in persons:
            continue
        cand.sort(key=lambda r: r["date"], reverse=True)
        if cand:
            cand[0]["_refunded"] = b["refund_date"]
            cand[0]["kind"] = "refunded (not counted)"
            rf_out.append(dict(b, period="2020-24", nets="netted (22Y refund of this gift)", gift_date=cand[0]["date"], gift_amount=cand[0]["amount"],
                               gift_employer=cand[0]["employer"], gift_sub_id=cand[0]["sub_id"]))
        else:
            rf_out.append(dict(b, period="2020-24", nets="refund to a counted giver with no counted gift of that amount on or before it: context",
                               gift_date="", gift_amount="", gift_employer="", gift_sub_id=""))
    return rows, rf_out


def early_summary(rows):
    out = {}
    for k in KEYS:
        e = [r for r in rows if r["member"] == k and r["kind"].startswith("counted")]
        g = [r for r in rows if r["member"] == k and (r["kind"].startswith("counted") or r["kind"] == "refunded (not counted)")]
        out[k] = dict(usd=round(sum(float(r["amount"]) for r in e), 2), people=len({pa.key(r["giver"]) for r in e}), gifts=len(e),
                      usd_before_refunds=round(sum(float(r["amount"]) for r in g), 2), people_before_refunds=len({pa.key(r["giver"]) for r in g}))
    return out


# ---------------------------------------------------------------- R11: first-filed versions (raw, 2025-26 reports)
def first_filed(rxs: dict) -> list[dict]:
    groups = collections.defaultdict(list)
    for p in sorted((SV2 / "raw").glob("*.tsv")):
        h = p.open(encoding="utf-8").readline().rstrip("\n").split("\t")
        if h[1] != "own" or h[4].upper().startswith(("F6", "F24")) or not h[5]:
            continue
        groups[(h[2], h[5], h[6], h[4][:2] if h[4].startswith("F3X") is False else "F3X")].append((int(h[3]), h[4], p))
    out = []
    for (cid, frm, to, base), vs in groups.items():
        if len(vs) < 2:
            continue
        vs.sort()
        firsts = [v for v in vs if v[1].upper().endswith("N")] or [vs[0]]
        f1, latest = firsts[0], vs[-1]

        def lines(p):
            d = {}
            for ln in p.read_text(encoding="utf-8").split("\n")[1:]:
                x = [v.strip().strip('"') for v in ln.split("|")]
                if x[0].upper().startswith("SA") and len(x) > 24:
                    d[x[2]] = x
            return d
        a, b = lines(f1[2]), lines(latest[2])
        for mode, rx in rxs.items():
            for t, x in a.items():
                if x[5] != "IND" or not rx.search((x[23] + " | " + x[24]).upper()):
                    continue
                y = b.get(t)
                if y is not None and rx.search((y[23] + " | " + y[24]).upper()):
                    continue
                out.append(dict(mode=mode, committee_id=cid, covers=f"{frm}..{to}", first_file=f1[0], latest_file=latest[0], versions=";".join(str(v[0]) for v in vs),
                                tran=t, line=x[0], giver=f"{x[7]}, {x[8]}", city=x[14], state=x[15], date=x[19], amount=x[20], employer_first=x[23],
                                occupation_first=x[24], employer_latest=(y[23] if y else "(line not in the latest version)"), memo_code=x[42] if len(x) > 42 else ""))
    return out


def context_lines(rows_2526, early_rows, con, rx):
    """Step 4: lines to the eight's committees from a person counted for Nvidia (same name key AND a ZIP5 of that person's Nvidia lines,
    same cycle) whose own employer/occupation does not match: listed as context, never counted."""
    out = []
    for key in KEYS:
        ks = C.kinds(key)
        mine = {c for c, _ in ks}
        cnt = [r for r in rows_2526 if r["member"] == key and (r["kind"].startswith("counted") or r["kind"].startswith("refunded"))]
        ids = collections.defaultdict(set)
        for r in cnt:
            ids[pa.key(r["giver"])].add(r.get("zip5", ""))
        seen = set()
        for cid, kind in ks:
            for a in fd.load_committee(cid)["A"]:
                k = pa.key(a["name"])
                if a["entity"] != "IND" or k not in ids or C.zip5(a["zip"]) not in ids[k] or a["date"] < "2025-01-01":
                    continue
                if rx.search((a["employer"] + " | " + a.get("occupation", "")).upper()):
                    continue
                out.append(dict(period="2025-26", member=key, committee_id=cid, source="committee report (latest version)", giver=a["name"], employer=a["employer"],
                                occupation=a["occupation"], city=a["city"], state=a["state"], zip5=C.zip5(a["zip"]), date=a["date"], amount=a["amount"],
                                memo_code=a["memo_code"], filing=a["file"], line_no=a["line_no"], tran=a["tran"]))
        for e in con:
            k = pa.key(e["name"])
            if e["earmarked_for"] not in mine or e["entity"] != "IND" or k not in ids or C.zip5(e["zip"]) not in ids[k] or e["date"] < "2025-01-01":
                continue
            if rx.search((e["employer"] + " | " + e["occupation"]).upper()):
                continue
            out.append(dict(period="2025-26", member=key, committee_id=e["earmarked_for"], source=f"conduit {e['conduit']} earmark", giver=e["name"], employer=e["employer"],
                            occupation=e["occupation"], city=e["city"], state=e["state"], zip5=C.zip5(e["zip"]), date=e["date"], amount=e["amount"],
                            memo_code=e["memo_code"], filing=e["file"], line_no="", tran=e["tran"]))
    # 2020-24 (lake): same name key and ZIP5 and cycle table as a counted line
    ids = collections.defaultdict(set)
    for r in early_rows:
        if r["kind"].startswith("counted") or r["kind"].startswith("refunded"):
            ids[(r["member"], r["cycle_table"], pa.key(r["giver"]))].add(r["zip5"])
    own = {k: [c for c, _ in C.kinds(k)] for k in KEYS}
    seen = set()
    for p in sorted((SV2 / "lake").glob("*_20[12][024].tsv")):
        for r in csv.DictReader(open(p, encoding="utf-8"), delimiter="\t"):
            if r["entity_tp"] != "IND" or r["transaction_tp"] == "22Y" or r["sub_id"] in seen:
                continue
            tgt = r["cmte_id"] if r["cmte_id"] not in ("C00401224", "C00694323") else r["other_id"]
            mem = next((k for k in KEYS if tgt in own[k]), None)
            if mem is None:
                continue
            z = ids.get((mem, r["cyc"], pa.key(r["name"])))
            if not z or r["zip5"] not in z or rx.search(((r["employer"] or "") + " | " + (r["occupation"] or "")).upper()):
                continue
            seen.add(r["sub_id"])
            out.append(dict(period="2020-24 (cycle " + r["cyc"] + ")", member=mem, committee_id=r["cmte_id"], source="lake FEC bulk " + p.stem, giver=r["name"],
                            employer=r["employer"], occupation=r["occupation"], city=r["city"], state=r["state"], zip5=r["zip5"], date=iso(r["transaction_dt"]),
                            amount=r["transaction_amt"], memo_code=r["memo_cd"], filing=r["file_num"], line_no="", tran=r["tran_id"]))
    return out


def main():
    con = C.conduit_lines()
    plant = None
    if PLANT:
        # planted: a misspelt own-committee line (Himes), a misspelt conduit earmark (Mast), and a refund of a conduit-only gift (Warren)
        plant = dict(committee_id="C00434191", tran="PLANT-NUIDIA", entity="IND", name="PLANTED, PERSON", employer="NUIDIA CORP", occupation="ENGINEER",
                     date="2026-03-03", amount=444.0, memo_code="", line="SA11AI", file=0, line_no=999999, back_ref="")
        e0 = next(e for e in con if e["earmarked_for"] == "C00632257")
        con = con + [dict(e0, name="PLANTED, CONDUIT", employer="NUIDIACARP", occupation="ENGINEER", date="2026-04-04", amount=333.0, tran="PLANT-C", entity="IND", memo_code="")]
    res = {}
    for m in ("anthropic", "nvidia", "nvidia_v2", "mellanox"):
        res[m] = C.run(m, con, plant if m in ("nvidia", "nvidia_v2") else None)
    extra_b = None
    if PLANT:
        lev = next(r for r in res["nvidia_v2"]["rows"] if r["member"] == "warren" and r["kind"] == "counted (conduit)" and float(r["amount"]) == 100.0)
        extra_b = {"C00500843": [dict(line="SB28A", memo_code="", payee=lev["giver"], date="2026-10-30", amount=100.0, file=0, line_no=888888, tran="PLANT-RF",
                                      purpose="Planted refund", memo_text="", election="")]}
    rf = {m: refunds_2526(m, res[m], extra_b=extra_b if m == "nvidia_v2" else None) for m in ("anthropic", "nvidia", "nvidia_v2")}
    # Craig (Anthropic): control that the refund search finds a refund the hearing sets already net (filing 2026751)
    cr = C.run.__globals__  # same module globals
    saved = C.KEYS
    C.KEYS = ["craig"]
    try:
        craig = C.run("anthropic", con)
    finally:
        C.KEYS = saved
    rf_craig = refunds_2526("anthropic", craig, keys=["craig"])
    summ = {m: summarize(res[m]["rows"]) for m in ("anthropic", "nvidia", "nvidia_v2", "mellanox")}
    plant_early = None
    if PLANT:
        plant_early = [dict(cyc="2022", cmte_id="C00462374", amndt_ind="N", rpt_tp="Q1", transaction_tp="15", entity_tp="IND", name="PLANTED, EARLY", city="X", state="AR",
                            zip5="72000", employer="NUIDIA CORP", occupation="ENGINEER", transaction_dt="03032022", transaction_amt="222", other_id="", tran_id="P1",
                            file_num="0", memo_cd="", memo_text="", sub_id="PLANT1"),
                       dict(cyc="2022", cmte_id="C00462374", amndt_ind="N", rpt_tp="Q2", transaction_tp="22Y", entity_tp="IND", name="PLANTED, EARLY", city="X", state="AR",
                            zip5="72000", employer="", occupation="", transaction_dt="05052022", transaction_amt="222", other_id="", tran_id="P2",
                            file_num="0", memo_cd="", memo_text="", sub_id="PLANT2")]
    e1, rf1 = early(P.RX["nvidia_v1"], plant_early)
    e2, rf2 = early(P.RX["nvidia_v2"], plant_early)
    ea, rfa = early(P.RX["anthropic"])
    em, _ = early(P.RX["mellanox"])
    ff = first_filed({"anthropic": P.RX["anthropic"], "nvidia_v1": P.RX["nvidia_v1"], "nvidia_v2": P.RX["nvidia_v2"]})
    ctx = context_lines(res["nvidia_v2"]["rows"], e2, con, P.RX["nvidia_v2"]) if not PLANT else []
    out = dict(context=ctx, res=res, summ=summ, refunds=rf, craig=craig, refunds_craig=rf_craig, early=dict(v1=e1, v2=e2, anthropic=ea, mellanox=em),
               early_refunds=dict(v1=rf1, v2=rf2, anthropic=rfa), early_summ=dict(v1=early_summary(e1), v2=early_summary(e2), anthropic=early_summary(ea)),
               first_filed=ff, own={k: [c for c, _ in C.kinds(k)] for k in KEYS}, n_conduit=len(con), n_notices=len(C.NOTICES))
    name = "recount_plant.pickle" if PLANT else "recount.pickle"
    with open(SV2 / "work" / name, "wb") as f:
        pickle.dump(out, f)
    for m in summ:
        print("2025-26", m, {k: (v["usd"], v["people"], v["gifts"]) for k, v in summ[m].items() if v["usd"] or v["gifts"]})
    for m in ("v1", "v2", "anthropic"):
        print("2020-24", m, {k: (v["usd_before_refunds"], v["usd"], v["people"], v["gifts"]) for k, v in out["early_summ"][m].items() if v["usd"] or v["gifts"]})
    print("refunds 2025-26 nvidia_v2:", len(rf["nvidia_v2"]), "new", sum(r["new"] for r in rf["nvidia_v2"]), "| craig anthropic:", len(rf_craig),
          "| first-filed rows:", collections.Counter(r["mode"] for r in ff))


if __name__ == "__main__":
    main()
