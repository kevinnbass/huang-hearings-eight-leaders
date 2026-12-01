#!/usr/bin/env python3
"""Round 3: the committees the measurement's list lacks (ids.py), both companies, both periods.

  python3 -I recount3.py [--plant]   writes ../work/recount3.pickle (or recount3_plant.pickle)

2025-26: raw/ (scan_raw_added.py: every SA and F65 line of every filing of the 36 added committees; every ActBlue/WinRed line naming one).
  Own-added committees (ids.OWN_ADDED): every non-memo SA line whose employer or occupation matches, latest version of each report; a line
  first filed with the company and amended away also counts (R11); a conduit earmark counts when the committee's own line of the same person
  and amount within 3 days does not (or names another employer: either filing, R201), as in ../../tools/count.py; refunds: SB20/SB28 lines
  are not in raw/ (scan kept SA and F65), so any refund question is answered by a direct read listed in the output.
  Shared joint committees (ids.SHARED): gifts at the joint committee are context; the member's count takes only the share the member's own
  committee reports (R38): read in ../raw (round 1 scan: every SA line of the 22 committees), lines 'JFC TRANSFER: <shared committee>'.
2020-24: lake/hits_YYYY.tsv and lake/refunds22y_YYYY.tsv (lake fec_individual_contributions_YYYY, loaded 2026-04-10), early3.count.
"""
import collections, csv, datetime as dt, glob, importlib.util, pickle, re, sys
from pathlib import Path
H = Path(__file__).resolve().parents[1]
SV2 = H.parent
sys.path.insert(0, str(H / "tools")); sys.path.insert(0, str(SV2 / "tools"))
sys.path.insert(0, "/mnt/data/projects/anthropic/congress/scripts")
import ids, early3, patterns as P            # noqa: E402
import person_aliases as pa                   # noqa: E402
csv.field_size_limit(1 << 30)
PLANT = "--plant" in sys.argv
RX = {"nvidia_v2": P.RX["nvidia_v2"], "anthropic": P.RX["anthropic"], "nvidia_v1": P.RX["nvidia_v1"]}
CONDUITS = {"C00401224": "ActBlue", "C00694323": "WinRed"}
iso = lambda s: f"{s[:4]}-{s[4:6]}-{s[6:]}" if re.fullmatch(r"\d{8}", s or "") else s
num = lambda s: float(s) if re.fullmatch(r"-?\d+(\.\d+)?", (s or "").strip()) else 0.0


def raw_files():
    out = []
    for p in sorted((H / "raw").glob("*.tsv")):
        h = p.open(encoding="utf-8").readline().rstrip("\n").split("\t")
        out.append((h, p))
    return out


def lines_of(p):
    for ln in p.read_text(encoding="utf-8").split("\n")[1:]:
        if ln:
            yield [v.strip().strip('"') for v in ln.split("|")]


def own_2526(files, plant=None):
    """Own-added committees: latest version per (committee, coverage) of report forms, + R11 first-filed lines."""
    groups = collections.defaultdict(list)
    for h, p in files:
        if h[1] != "own" or h[2] not in ids.OWN_ADDED or not h[5] or h[4][:2] not in ("F3",):
            continue
        groups[(h[2], h[5], h[6])].append((int(h[3]), h[4], p))
    rows = []
    for (cid, frm, to), vs in groups.items():
        vs.sort()
        first = next((v for v in vs if v[1].upper().endswith("N")), vs[0]); latest = vs[-1]
        lat = {x[2]: x for x in lines_of(latest[2]) if x[0].upper().startswith("SA") and len(x) > 24}
        if plant and plant["committee_id"] == cid and latest == vs[-1] and frm == plant["frm"]:
            lat["PLANT"] = plant["x"]
        fst = {x[2]: x for x in lines_of(first[2]) if x[0].upper().startswith("SA") and len(x) > 24} if first != latest else {}
        for t, x in list(lat.items()) + [(t, x) for t, x in fst.items()]:
            src_latest = t in lat and lat[t] is x
            if x[5] != "IND" or (len(x) > 42 and x[42] == "X") or not iso(x[19]) >= "2025-01-01":
                continue
            rows.append(dict(committee_id=cid, member=ids.OWN_ADDED[cid][0], file=(latest if src_latest else first)[0], version="latest" if src_latest else "first filed",
                             tran=t, line=x[0], giver=f"{x[7]}, {x[8]}".strip(", "), city=x[14], state=x[15], zip5=re.sub(r"\D", "", x[16])[:5], date=iso(x[19]),
                             amount=num(x[20]), employer=x[23], occupation=x[24], latest_employer=(lat[t][23] if t in lat else "(not in latest)")))
    return rows


def conduit_2526(files, plant=None):
    out = []
    for h, p in files:
        if h[1] != "conduit":
            continue
        for x in lines_of(p):
            if not x[0].startswith("SA"):
                continue
            gx = lambda i: x[i] if i < len(x) else ""      # noqa: E731
            m = re.search(r"\((C\d{8})\)", gx(43)) or re.search(r"\((C\d{8})\)", gx(22)) or re.search(r"(C\d{8})", gx(25))
            tgt = m.group(1) if m else ""
            if tgt not in ids.ALL or gx(5) != "IND":
                continue
            out.append(dict(conduit=CONDUITS.get(h[2], h[2]), conduit_id=h[2], file=h[3], tran=gx(2), target=tgt, giver=f"{gx(7)}, {gx(8)}".strip(", "), city=gx(14),
                            state=gx(15), zip5=re.sub(r"\D", "", gx(16))[:5], date=iso(gx(19)), amount=num(gx(20)), employer=gx(23), occupation=gx(24)))
    if plant:
        out.append(plant)
    return out


def shares_2526():
    """Share lines (SA12 memo 'JFC TRANSFER: <shared committee>') on the 22 committees' reports (../raw), latest version per report."""
    names = {v[1].upper(): k for k, v in ids.SHARED.items()}
    groups = collections.defaultdict(list)
    for p in sorted((SV2 / "raw").glob("*.tsv")):
        h = p.open(encoding="utf-8").readline().rstrip("\n").split("\t")
        if h[1] == "own" and h[5] and h[4][:2] == "F3":
            groups[(h[2], h[5], h[6])].append((int(h[3]), p))
    out = []
    for (cid, f, t), vs in groups.items():
        p = max(vs)[1]
        for x in lines_of(p):
            if not x[0].startswith("SA12") or len(x) < 25 or x[5] != "IND":
                continue
            pur = x[22].upper().replace("JFC TRANSFER: ", "").strip()
            j = names.get(pur) or next((k for n, k in names.items() if n in pur), None)
            if j:
                out.append(dict(committee_id=cid, shared_id=j, shared=ids.SHARED[j][1], giver=f"{x[7]}, {x[8]}", date=iso(x[19]), amount=num(x[20]), employer=x[23], occupation=x[24], file=max(vs)[0]))
    return out


def count_2526(own, con, rx):
    near = lambda a, b: abs((dt.date.fromisoformat(a) - dt.date.fromisoformat(b)).days) <= 3
    rows = []
    seen = set()
    for r in own:
        txt = (r["employer"] + " | " + r["occupation"]).upper()
        if not rx.search(txt):
            continue
        k = (r["committee_id"], r["tran"])
        if k in seen:
            continue
        seen.add(k)
        lat_match = rx.search((r["latest_employer"] + " | " + r["occupation"]).upper()) if r["version"] == "first filed" else True
        if r["version"] == "first filed" and lat_match:
            continue          # the latest version of the same line is counted already
        rows.append(dict(r, kind="counted" + (" (R11: first filed with the company, amended away)" if r["version"] == "first filed" else ""), source="committee report"))
    for e in con:
        if e["target"] not in ids.OWN_ADDED or e["date"] < "2025-01-01" or not rx.search((e["employer"] + " | " + e["occupation"]).upper()):
            continue
        same = [r for r in own if r["committee_id"] == e["target"] and r["version"] == "latest" and pa.key(r["giver"]) == pa.key(e["giver"]) and near(r["date"], e["date"])
                and abs(r["amount"] - e["amount"]) < 0.005]
        if same and rx.search((same[0]["employer"] + " | " + same[0]["occupation"]).upper()):
            continue        # the committee's own line is counted
        rows.append(dict(committee_id=e["target"], member=ids.OWN_ADDED[e["target"]][0], file=e["file"], version="conduit", tran=e["tran"], line="", giver=e["giver"],
                         city=e["city"], state=e["state"], zip5=e["zip5"], date=e["date"], amount=e["amount"], employer=e["employer"], occupation=e["occupation"],
                         latest_employer="", kind="counted (conduit)", source=f"conduit {e['conduit']} earmark" + (f"; committee files '{same[0]['employer']}'" if same else "")))
    return rows


def context_shared(files, con, rx):
    out = []
    for h, p in files:
        if h[1] != "own" or h[2] not in ids.SHARED or h[4][:2] != "F3":
            continue
        for x in lines_of(p):
            if x[0].startswith("SA") and len(x) > 24 and x[5] == "IND" and rx.search((x[23] + " | " + x[24]).upper()):
                out.append(dict(committee_id=h[2], shared=ids.SHARED[h[2]][1], member=ids.SHARED[h[2]][0], file=h[3], form=h[4], tran=x[2], giver=f"{x[7]}, {x[8]}",
                                date=iso(x[19]), amount=num(x[20]), employer=x[23], occupation=x[24], memo=x[42] if len(x) > 42 else "", source="joint committee report"))
    for e in con:
        if e["target"] in ids.SHARED and rx.search((e["employer"] + " | " + e["occupation"]).upper()):
            out.append(dict(committee_id=e["target"], shared=ids.SHARED[e["target"]][1], member=ids.SHARED[e["target"]][0], file=e["file"], form="conduit", tran=e["tran"],
                            giver=e["giver"], date=e["date"], amount=e["amount"], employer=e["employer"], occupation=e["occupation"], memo="", source=f"conduit {e['conduit']} earmark"))
    return out


def main():
    files = raw_files()
    plant_own = plant_con = None
    if PLANT:
        x = ["SA17A", "C00693234", "PLANT-W"] + [""] * 50
        x[5], x[7], x[8], x[19], x[20], x[23], x[24] = "IND", "PLANTED", "PERSON", "20260305", "777.00", "NUIDIA CORP", "ENGINEER"
        g = next(k for k in ((h[2], h[5]) for h, _ in files if h[1] == "own" and h[2] == "C00693234" and h[4][:2] == "F3"))
        plant_own = dict(committee_id="C00693234", frm=g[1], x=x)
        plant_con = dict(conduit="ActBlue", conduit_id="C00401224", file="0", tran="PLANT-C3", target="C00706341", giver="PLANTED, EARMARK", city="X", state="NY", zip5="11111",
                         date="2026-02-02", amount=55.0, employer="ANTHROPIC", occupation="ENGINEER")
    own = own_2526(files, plant_own)
    con = conduit_2526(files, plant_con)
    shares = shares_2526()
    res = {}
    for m, rx in RX.items():
        res[m] = dict(rows=count_2526(own, con, rx), context=context_shared(files, con, rx),
                      shares=[s for s in shares if rx.search((s["employer"] + " | " + s["occupation"]).upper())])
    # 2020-24
    L = [r for y in (2020, 2022, 2024) for r in csv.DictReader(open(H / "lake" / f"hits_{y}.tsv", encoding="utf-8"), delimiter="\t")]
    R = [r for y in (2020, 2022, 2024) for r in csv.DictReader(open(H / "lake" / f"refunds22y_{y}.tsv", encoding="utf-8"), delimiter="\t")]
    if PLANT:
        L.append(dict(cyc="2022", cmte_id="C00720524", amndt_ind="N", rpt_tp="Q1", transaction_tp="15", entity_tp="IND", name="PLANTED, EARLY3", city="X", state="SC",
                      zip5="29000", employer="ANTHROPIC PBC", occupation="ENGINEER", transaction_dt="03032022", transaction_amt="333", other_id="", tran_id="P3",
                      file_num="0", memo_cd="", memo_text="", sub_id="PLANT3"))
    cmap = {c: v[0] for c, v in ids.OWN_ADDED.items()}
    early = {m: early3.count(L, R, cmap, rx) for m, rx in RX.items()}
    smap = {c: v[0].split(";")[0] for c, v in ids.SHARED.items()}
    early_shared = {m: [r for r in L if (r["cmte_id"] in smap or r["other_id"] in smap) and rx.search(((r["employer"] or "") + " | " + (r["occupation"] or "")).upper())] for m, rx in RX.items()}
    n_strings = {y: sum(1 for _ in open(H / "lake" / f"strings_{y}.tsv", encoding="utf-8")) - 1 for y in (2020, 2022, 2024)}
    n_raw = dict(own_lines=len(own), conduit_lines=len(con), shares_read=len(shares), files=len(files))
    out = dict(res=res, early=early, early_shared=early_shared, n_strings=n_strings, n_raw=n_raw, shares_all=shares)
    with open(H / "work" / ("recount3_plant.pickle" if PLANT else "recount3.pickle"), "wb") as f:
        pickle.dump(out, f)
    for m in RX:
        s = collections.defaultdict(float)
        for r in res[m]["rows"]:
            s[r["member"]] += r["amount"]
        e = early3.summary(early[m][0], ["warren", "meeks", "moolenaar", "scott"])
        print(m, "2025-26 added:", dict(s), "| context at shared:", len(res[m]["context"]), sum(r["amount"] for r in res[m]["context"]), "| shares:", len(res[m]["shares"]),
              "| 2020-24 added:", {k: (v["usd"], v["people"], v["gifts"]) for k, v in e.items() if v["usd"] or v["gifts"]}, "| shared 2020-24 lines:", len(early_shared[m]))
    print(n_raw, n_strings)


if __name__ == "__main__":
    main()
