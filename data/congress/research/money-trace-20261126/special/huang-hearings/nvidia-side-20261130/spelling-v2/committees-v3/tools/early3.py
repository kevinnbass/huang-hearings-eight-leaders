"""2020-24 counting at a given committee->member map, the measurement's rules (write_tables.py; recount.py early()):
non-memo lines whose employer/occupation matches; dedup by sub_id; a conduit earmark is dropped when the committee's own line of the same person
lies within 3 days for the same amount (or own lines of that person within 3 days add up to it); lines dated 2025 or later left to the main
window; refunds: the receiving committee's 22Y line to the same person (fec_member_money.person), same amount, on or after the gift (latest gift)."""
import csv, datetime as dt, sys
sys.path.insert(0, "/mnt/data/projects/anthropic/congress/scripts")
import person_aliases as pa      # noqa: E402
import fec_member_money as fmm   # noqa: E402
CONDUITS = ("C00401224", "C00694323")


def iso(d):
    return f"{d[4:]}-{d[:2]}-{d[2:4]}" if len(d) == 8 else d


def count(lines, refunds, cmap, rx):
    """lines/refunds: lake rows (dicts); cmap: committee id -> member key. Returns rows, refund rows."""
    rows, seen = [], set()
    for r in lines:
        if r["sub_id"] in seen or r["entity_tp"] != "IND" or r["transaction_tp"] == "22Y":
            continue
        seen.add(r["sub_id"])
        tgt = r["cmte_id"] if r["cmte_id"] not in CONDUITS else r["other_id"]
        if tgt not in cmap or not rx.search(((r["employer"] or "") + " | " + (r["occupation"] or "")).upper()):
            continue
        rows.append(dict(member=cmap[tgt], cycle_table=r["cyc"], committee_id=r["cmte_id"], target=tgt, earmarked_for=tgt if tgt != r["cmte_id"] else "",
                         giver=r["name"], employer=r["employer"], occupation=r["occupation"], city=r["city"], state=r["state"], zip5=r["zip5"],
                         date=iso(r["transaction_dt"]), amount=r["transaction_amt"], tp=r["transaction_tp"], memo_cd=r["memo_cd"], file_num=r["file_num"],
                         tran_id=r["tran_id"], sub_id=r["sub_id"], kind="memo not counted" if r["memo_cd"] == "X" else "counted"))
    near = lambda a, b: abs((dt.date.fromisoformat(a) - dt.date.fromisoformat(b)).days) <= 3
    own = [r for r in rows if not r["earmarked_for"] and r["memo_cd"] != "X"]
    used = set()
    for r in rows:
        if not r["earmarked_for"]:
            continue
        cand = [q for q in own if id(q) not in used and q["target"] == r["target"] and pa.key(q["giver"]) == pa.key(r["giver"]) and near(q["date"], r["date"])]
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
    out = []
    for b in sorted(refunds, key=lambda b: iso(b["transaction_dt"])):
        if b["cmte_id"] not in cmap:
            continue
        bd, ba = iso(b["transaction_dt"]), float(b["transaction_amt"])
        persons = {fmm.person(r["giver"]) for r in rows if r["target"] == b["cmte_id"] and r["kind"].startswith("counted")}
        if fmm.person(b["name"]) not in persons:
            continue
        cand = [r for r in rows if r["kind"].startswith("counted") and not r.get("_refunded") and r["target"] == b["cmte_id"]
                and fmm.person(r["giver"]) == fmm.person(b["name"]) and abs(float(r["amount"]) - ba) < 0.005 and r["date"] <= bd]
        cand.sort(key=lambda r: r["date"], reverse=True)
        row = dict(period="2020-24", member=cmap[b["cmte_id"]], committee_id=b["cmte_id"], payee=b["name"], refund_date=bd, refund_amount=ba, file_num=b["file_num"],
                   tran_id=b["tran_id"], sub_id=b["sub_id"], cycle_table=b["cyc"])
        if cand:
            cand[0]["_refunded"] = bd
            cand[0]["kind"] = "refunded (not counted)"
            out.append(dict(row, nets="netted (22Y refund of this gift)", gift_date=cand[0]["date"], gift_amount=cand[0]["amount"], gift_employer=cand[0]["employer"]))
        else:
            out.append(dict(row, nets="refund to a counted giver with no counted gift of that amount on or before it: context", gift_date="", gift_amount="", gift_employer=""))
    return rows, out


def summary(rows, keys):
    s = {}
    for k in keys:
        e = [r for r in rows if r["member"] == k and r["kind"].startswith("counted")]
        g = [r for r in rows if r["member"] == k and (r["kind"].startswith("counted") or r["kind"] == "refunded (not counted)")]
        s[k] = dict(usd=round(sum(float(r["amount"]) for r in e), 2), people=len({pa.key(r["giver"]) for r in e}),
                    gifts=sum(1 for r in e if float(r["amount"]) > 0), usd_before_refunds=round(sum(float(r["amount"]) for r in g), 2))
    return s
