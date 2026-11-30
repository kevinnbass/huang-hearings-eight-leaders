#!/usr/bin/env python3
"""Tables from work/count_result.pickle (count.py), lake/*.tsv and tables/pac_gifts.tsv.

  python3 -I write_tables.py     writes tables/gifts_nvidia.tsv, by_member.tsv, by_giver.tsv, gifts_nvidia_2020_2024.tsv,
                                 control_anthropic.tsv, committees_read.tsv, memo_and_conduit_duplicates.tsv, broad_hits_read.tsv
"""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import collections, csv, pickle, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
M = Path((_RC + "/research/money-trace-20261126"))
sys.path.insert(0, (_RC + "/scripts"))
import person_aliases as pa     # noqa: E402

KEYS = ["mast", "meeks", "crawford", "himes", "moolenaar", "khanna", "scott", "warren"]
STATE = {"mast": "FL", "meeks": "NY", "crawford": "AR", "himes": "CT", "moolenaar": "MI", "khanna": "CA", "scott": "SC", "warren": "MA"}
# Santa Clara County cities and towns (for Khanna's area line only; the district itself is not derivable from a city as filed)
SCC = {"SAN JOSE", "SANTA CLARA", "SUNNYVALE", "CUPERTINO", "MILPITAS", "MOUNTAIN VIEW", "PALO ALTO", "LOS ALTOS", "LOS ALTOS HILLS", "LOS GATOS",
       "SARATOGA", "CAMPBELL", "MONTE SERENO", "MORGAN HILL", "GILROY", "SAN MARTIN"}
NV = re.compile(r"\b(NVIDIA|NVDIA|NIVIDIA|NVIDA|NIVIDA|NVIDEA|NVIDIACORP|NVIDIACORPORATION)\b")
GCOLS = ["member", "committee_id", "committee", "committee_kind", "giver", "employer", "occupation", "city", "state", "zip5", "date", "amount", "election",
         "filing", "line_no", "tran", "kind", "source", "note"]


def w(name, rows, cols):
    with open(HERE / "tables" / name, "w", newline="", encoding="utf-8") as f:
        x = csv.DictWriter(f, fieldnames=cols, delimiter="\t", lineterminator="\n", extrasaction="ignore")
        x.writeheader()
        x.writerows(rows)


def money(v):
    return f"{v:.2f}"


def main():
    d = pickle.load(open(HERE / "work" / "count_result.pickle", "rb"))
    nv, an = d["res"]["nvidia"], d["res"]["anthropic"]
    (HERE / "tables").mkdir(exist_ok=True)
    rows = sorted(nv["rows"], key=lambda r: (KEYS.index(r["member"]), r["giver"].upper(), r["date"], str(r["tran"])))
    for r in rows:
        r["amount"] = money(r["amount"])
    memo = sorted(nv["memo"], key=lambda r: (KEYS.index(r["member"]), r["date"]))
    for r in memo:
        r["amount"] = money(float(r["amount"]))
    # unitemized: what no line can show (per committee, from the reports' summary page: individual unitemized receipts)
    unit = []
    for i in nv["info"]:
        unit.append(dict(member=i["member"], committee_id=i["cid"], committee=i["name"], committee_kind=i["kind"], giver="", employer="", occupation="",
                         city="", state="", date=f"{i['frm']}..{i['to']}", amount="", election="", filing="", line_no="", tran="",
                         kind="unitemized-not-visible", source="committee reports (summary)",
                         note=f"{i['reports']} reports read; gifts a committee need not itemize (a giver's total under $200 a cycle) carry no employer and cannot be seen unless a conduit itemizes them"))
    w("gifts_nvidia.tsv", rows + memo + unit, GCOLS)
    # by giver
    giv = collections.defaultdict(lambda: dict(usd=0.0, gifts=0, members=set(), employers=set(), cities=set(), first="", last=""))
    for r in rows:
        if not (r["kind"].startswith("counted") or r["kind"] == "refund"):
            continue
        k = pa.key(r["giver"])
        g = giv[k]
        a = float(r["amount"])
        g["usd"] += a
        if a > 0:
            g["gifts"] += 1
            g["first"] = min(g["first"] or r["date"], r["date"])
            g["last"] = max(g["last"], r["date"])
        g["members"].add(r["member"]); g["employers"].add(r["employer"]); g["cities"].add(f"{r['city']}, {r['state']}")
        g.setdefault("name", r["giver"]); g.setdefault("occ", set()).add(r["occupation"])
    gr = [dict(person_key=k, giver_as_filed=g["name"], members=";".join(sorted(g["members"], key=KEYS.index)), usd=money(g["usd"]), gifts=g["gifts"],
               first_date=g["first"], last_date=g["last"], employers_as_filed="; ".join(sorted(g["employers"])), occupations_as_filed="; ".join(sorted(g["occ"])),
               city_state_as_filed="; ".join(sorted(g["cities"]))) for k, g in giv.items()]
    gr.sort(key=lambda r: -float(r["usd"]))
    w("by_giver.tsv", gr, list(gr[0]) if gr else ["person_key"])
    # rankings (Anthropic side, as printed)
    rk = {r["key"]: r for r in csv.DictReader(open(M / "rankings.tsv", encoding="utf-8"), delimiter="\t")}
    # earlier years (lake), Nvidia strict, not memo, dedup by sub_id
    early = []
    seen = set()
    for p in sorted((HERE / "lake").glob("*_20[12][02468].tsv")):
        if "pac_" in p.name:
            continue
        for r in csv.DictReader(open(p, encoding="utf-8"), delimiter="\t"):
            if not r.get("cmte_id") or r["tbl"] == "2026" or r["sub_id"] in seen:
                continue
            if not NV.search((r["employer"] + " | " + r["occupation"]).upper()) or r["entity_tp"] != "IND":
                continue
            seen.add(r["sub_id"])
            tgt = r["cmte_id"] if r["cmte_id"] not in ("C00401224", "C00694323") else (r["other_id"] or (re.search(r"C\d{8}", r["memo_text"]) or [""])[0])
            mem = next(k for k in KEYS if tgt in d["own"][k] or (k == "crawford" and tgt == "C00493783"))
            early.append(dict(member=mem, cycle_table=r["tbl"], committee_id=r["cmte_id"], earmarked_for=tgt if tgt != r["cmte_id"] else "", giver=r["name"],
                              employer=r["employer"], occupation=r["occupation"], city=r["city"], state=r["state"],
                              date=f"{r['transaction_dt'][4:]}-{r['transaction_dt'][:2]}-{r['transaction_dt'][2:4]}", amount=r["transaction_amt"],
                              tp=r["transaction_tp"], memo_cd=r["memo_cd"], file_num=r["file_num"], tran_id=r["tran_id"], sub_id=r["sub_id"],
                              kind="memo not counted" if r["memo_cd"] == "X" else "counted"))
    # a conduit's earmark line and the committee's own line of the same gift are one gift: the conduit line is counted only when no own
    # line of the same person and amount lies within 3 days (or own lines of that person within 3 days add up to it)
    import datetime as _d
    def _near(a, b):
        return abs((_d.date.fromisoformat(a) - _d.date.fromisoformat(b)).days) <= 3
    own_early = [r for r in early if not r["earmarked_for"] and r["memo_cd"] != "X"]
    used = set()
    for r in early:
        if not r["earmarked_for"]:
            continue
        cand = [q for q in own_early if id(q) not in used and q["member"] == r["member"] and pa.key(q["giver"]) == pa.key(r["giver"]) and _near(q["date"], r["date"])]
        one = next((q for q in cand if abs(float(q["amount"]) - float(r["amount"])) < 0.005), None)
        hit = [one] if one else (cand if cand and abs(sum(float(q["amount"]) for q in cand) - float(r["amount"])) < 0.005 else [])
        if hit:
            used.update(id(q) for q in hit)
            r["kind"] = "memo not counted (same gift on the committee's own line)"
        else:
            r["kind"] = "counted (conduit)"
    early.sort(key=lambda r: (KEYS.index(r["member"]), r["date"]))
    # lines of the 2020-2024 tables dated 2025 or later belong to the main window (they are in gifts_nvidia.tsv if a 2025-26 report holds them)
    for r in early:
        if r["date"] >= "2025-01-01":
            r["kind"] = "dated 2025 or later: main window, not counted here"
    w("gifts_nvidia_2020_2024.tsv", early, list(early[0]) if early else ["member"])
    # PACs
    pacs = list(csv.DictReader(open(HERE / "tables" / "pac_gifts.tsv", encoding="utf-8"), delimiter="\t"))
    bm = []
    for k in KEYS:
        rs = [r for r in rows if r["member"] == k and (r["kind"].startswith("counted") or r["kind"] == "refund")]
        pos = [r for r in rs if float(r["amount"]) > 0]
        people = {}
        for r in pos:
            people.setdefault(pa.key(r["giver"]), r)
        ins = sum(1 for r in people.values() if r["state"].upper() == STATE[k])
        scc = sum(1 for r in people.values() if r["state"].upper() == "CA" and r["city"].upper() in SCC)
        e = [r for r in early if r["member"] == k and r["kind"].startswith("counted")]
        cr = [r for r in rs if r["source"] == "committee report"]
        co = [r for r in rs if r["source"].startswith("conduit")]
        nt = [r for r in rs if r["source"].startswith("48-hour")]
        a = rk[k]
        bm.append(dict(member=k, nvidia_counted_usd=money(sum(float(r["amount"]) for r in rs)), nvidia_people=len(people), nvidia_gifts=len(pos),
                       nvidia_people_by_name_and_zip5=len({(pa.key(r["giver"]), r.get("zip5", "")) for r in pos}),
                       nvidia_first=min((r["date"] for r in pos), default=""), nvidia_last=max((r["date"] for r in pos), default=""),
                       nvidia_largest=money(max((float(r["amount"]) for r in pos), default=0.0)),
                       nvidia_from_committee_reports_usd=money(sum(float(r["amount"]) for r in cr)),
                       nvidia_from_committee_reports_people=len({pa.key(r["giver"]) for r in cr if float(r["amount"]) > 0}),
                       nvidia_from_committee_reports_gifts=sum(1 for r in cr if float(r["amount"]) > 0),
                       nvidia_conduit_only_usd=money(sum(float(r["amount"]) for r in co)),
                       nvidia_conduit_only_gifts=len(co),
                       nvidia_conduit_only_new_people=len({pa.key(r["giver"]) for r in co} - {pa.key(r["giver"]) for r in cr}),
                       nvidia_notice_only_usd=money(sum(float(r["amount"]) for r in nt)), nvidia_notice_only_gifts=len(nt),
                       nvidia_notice_only_new_people=len({pa.key(r["giver"]) for r in nt} - {pa.key(r["giver"]) for r in cr + co}),
                       givers_in_member_state=f"{ins} of {len(people)} ({STATE[k]})",
                       givers_in_santa_clara_county=(f"{scc} of {len(people)}" if k == "khanna" else ""),
                       anthropic_counted_usd=a["counted"], anthropic_people=a["people"], anthropic_gifts=a["gifts"], anthropic_largest=a["largest_gift"],
                       nvidia_2020_2024_usd=money(sum(float(r["amount"]) for r in e)), nvidia_2020_2024_people=len({pa.key(r["giver"]) for r in e}),
                       nvpac_usd=money(sum(float(p["usd"]) for p in pacs if p["member"] == k and p["pac_id"] == "C00960070" and p["memo"] != "X")),
                       trade_pacs_listing_nvidia_usd=money(sum(float(p["usd"]) for p in pacs if p["member"] == k and p["pac_id"] != "C00960070" and p["memo"] != "X")),
                       trade_pacs_detail="; ".join(f"{p['pac'].split('(')[-1].rstrip(')')} {p['date']} ${float(p['usd']):,.0f}" for p in pacs if p["member"] == k)))
    w("by_member.tsv", bm, list(bm[0]))
    # control table
    ctl = []
    sa = d["summ"]["anthropic"]
    for k in KEYS:
        a = rk[k]
        ok = abs(sa[k]["usd"] - float(a["counted"])) < 0.005 and sa[k]["people"] == int(a["people"]) and sa[k]["gifts"] == int(a["gifts"])
        ctl.append(dict(member=k, recomputed_usd=money(sa[k]["usd"]), recomputed_people=sa[k]["people"], recomputed_gifts=sa[k]["gifts"],
                        rankings_usd=a["counted"], rankings_people=a["people"], rankings_gifts=a["gifts"], result="PASS" if ok else "FAIL"))
    w("control_anthropic.tsv", ctl, list(ctl[0]))
    w("committees_read.tsv", [dict(member=i["member"], committee_id=i["cid"], committee=i["name"], kind=i["kind"], reports=i["reports"], covers_from=i["frm"],
                                   covers_to=i["to"], receipts=money(i["receipts"])) for i in nv["info"]],
      ["member", "committee_id", "committee", "kind", "reports", "covers_from", "covers_to", "receipts"])
    w("broad_hits_read.tsv", nv["broad"], ["member", "committee_id", "giver", "employer", "occupation", "date", "amount", "filing", "line_no"])
    for r in bm:
        print(r)
    for r in ctl:
        print(r)


if __name__ == "__main__":
    main()
