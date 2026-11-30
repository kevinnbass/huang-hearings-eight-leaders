#!/usr/bin/env python3
"""Employer-named gifts to the eight Huang-hearing leaders, by the project's own ledger code, for any employer pattern.

  python3 -I count.py            writes ../tables/*.tsv (nvidia and the anthropic control) from M/filings and raw/ (bulk_scan.py)

Engine: research/money-trace-20261126 scripts fec_member_money.lines_for (the code that builds every dossier-<key>/anthropic_lines.csv),
run with its employer regex WORD (and reattributions.WORD, used by R200's resolve) replaced by the pattern of the run. Nothing in the
project is written: money() (which writes dossiers) is never called; its committee-list logic is repeated here (kinds()).
Counted = non-memo receipt lines from an individual whose employer or occupation matches, over the member's campaign, own joint
fundraising and leadership committees (latest version of each report: fec_dossier.load_committee), net of refunds as lines_for applies
them, plus R200 reattributions; plus conduit (ActBlue, WinRed) earmark lines whose employer matches and that the member's committee
does not itself report as a matching counted line (conduit-only and employer-conflict lines are counted, RULINGS_final6 (1)).
"""
from __future__ import annotations
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import collections, csv, functools, json, re, sys
from pathlib import Path

ROOT = Path(_RC)
M = ROOT / "research" / "money-trace-20261126"
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import fec_dossier as fd            # noqa: E402
import fec_member_money as fmm      # noqa: E402
import reattributions as ra         # noqa: E402
import person_aliases as pa         # noqa: E402

KEYS = ["mast", "meeks", "crawford", "himes", "moolenaar", "khanna", "scott", "warren"]
PATTERNS = {
    "anthropic": re.compile(r"\b(ANTHROPIC|ANTROPIC|ANTRHOPIC|ANTHROPICAI)\b"),       # = fmm.WORD as shipped (asserted below)
    "nvidia": re.compile(r"\b(NVIDIA|NVDIA|NIVIDIA|NVIDA|NIVIDA|NVIDEA|NVIDIACORP|NVIDIACORPORATION)\b"),
}
BROAD = re.compile(r"N[IV]{1,3}D[IE]{0,2}A", re.I)
CONDUITS = {"C00401224": "ActBlue", "C00694323": "WinRed"}
assert fmm.WORD.pattern == PATTERNS["anthropic"].pattern, "the project's WORD changed: update this control"

_load = fd.load_committee
fd.load_committee = functools.lru_cache(maxsize=None)(_load)       # lines_for reads fd.load_committee: one parse per committee


def kinds(key: str) -> list[tuple[str, str]]:
    """= fec_member_money.money(): the committees and their kinds (campaign, own joint, leadership), shared joint committees excluded."""
    race = fd.RACES[key]
    camp = list(fd.campaign_ids(race))
    sur = re.sub(r"[^A-Z]", "", (race.get("member") or key).split()[-1].upper().replace("JR", "")) or key.upper()
    found = fmm.jfcs(key)
    shared_ids = set(race.get("shared_joint", []))
    joint = (set(race.get("joint", [])) | {j for j, n, _ in found if sur in re.sub(r"[^A-Z]", "", n.upper())}) - shared_ids
    return [(c, "campaign committee") for c in camp if c not in joint] + [(c, "joint fundraising committee") for c in sorted(joint)] \
        + [(c, "leadership PAC") for c in race.get("leadership", [])]


def zip5(z: str) -> str:
    return re.sub(r"\D", "", z or "")[:5]


def by_line(cid: str) -> dict:
    c = fd.load_committee(cid)
    return {(a["file"], a["line_no"]): a for a in c["A"]} | {("B", b["file"], b["line_no"]): b for b in c["B"]}


def conduit_lines() -> list[dict]:
    """Earmark lines from raw/ (bulk_scan.py), parsed as FEC 8.x SA records (field numbers as fec_dossier.load_committee)."""
    out = []
    for p in sorted((HERE / "raw").glob("*.tsv")):
        head = p.open(encoding="utf-8").readline().rstrip("\n").split("\t")
        if head[1] != "conduit":
            continue
        filer, fn = head[2], head[3]
        for ln in p.read_text(encoding="utf-8").split("\n")[1:]:
            if not ln:
                continue
            x = ln.split("|")
            if not x[0].startswith("SA"):
                continue
            gx = lambda i: x[i].strip().strip('"') if i < len(x) else ""      # noqa: E731
            # ActBlue puts "Earmarked for X (C...)" in the memo text (field 43); WinRed in the purpose field (22)
            m = re.search(r"\((C\d{8})\)", gx(43)) or re.search(r"\((C\d{8})\)", gx(22)) or re.search(r"(C\d{8})", gx(25))
            out.append(dict(conduit=CONDUITS.get(filer, filer), conduit_id=filer, file=fn, line=gx(0), tran=gx(2), back_ref=gx(3), entity=gx(5),
                            name=f"{gx(7)}, {gx(8)}".strip(", "), city=gx(14), state=gx(15), zip=gx(16), election=gx(17), date=fd.iso(gx(19)),
                            amount=fd.num(gx(20)), employer=gx(23), occupation=gx(24), donor_committee_id=gx(25), memo_code=gx(42), memo_text=gx(43) or gx(22),
                            earmarked_for=m.group(1) if m else ""))
    return out


def notice_lines() -> list[dict]:
    """48-hour notice lines (Form 6, F65) of the eight's committees from raw/ (bulk_scan.py kept every pattern line of their filings)."""
    out = []
    for p in sorted((HERE / "raw").glob("*.tsv")):
        head = p.open(encoding="utf-8").readline().rstrip("\n").split("\t")
        if head[1] != "own" or not head[4].upper().startswith("F6"):
            continue
        for ln in p.read_text(encoding="utf-8").split("\n")[1:]:
            x = [v.strip().strip('"') for v in ln.split("|")]
            if not x[0].upper().startswith("F65") or len(x) < 20:
                continue
            out.append(dict(committee_id=head[2], file=head[3], tran=x[2], entity=x[3], name=f"{x[5]}, {x[6]}".strip(", "), city=x[12], state=x[13],
                            zip=x[14], date=fd.iso(x[16]), amount=fd.num(x[17]), employer=x[18], occupation=x[19]))
    return out


def run(mode: str, conduits: list[dict], plant: dict | None = None) -> dict:
    rx = PATTERNS[mode]
    fmm.WORD = rx
    ra.WORD = rx
    rows, info, memo_rows, broad = [], [], [], []
    for key in KEYS:
        ks = kinds(key)
        mine = {c for c, _ in ks}
        member_lines = []
        for cid, kind in ks:
            if plant and plant["committee_id"] == cid:
                c = fd.load_committee(cid)
                if not any(a.get("tran") == plant["tran"] for a in c["A"]):
                    c["A"].append(dict(c["A"][0], **plant))
            ls, cancelled, inf = fmm.lines_for(cid, kind)
            info.append(dict(member=key, **inf, kind=kind))
            idx = by_line(cid)
            used = {(l["file"], l["line_no"]) for l in ls}
            for l in ls:
                if l["why"] != "employer Anthropic":       # = employer matches this run's pattern (AnthroPAC, surname Amodei: other rules)
                    continue
                a = idx.get((l["file"], l["line_no"])) or idx.get(("B", l["file"], l["line_no"])) or {}
                k = "refunded (not counted)" if l.get("refunded") else ("refund" if l["amount"] < 0 and l.get("partial_of") else
                                                                       "counted (reattribution)" if l.get("reattribution") else "counted")
                member_lines.append(dict(member=key, committee_id=cid, committee=l["committee"], committee_kind=kind, giver=l["name"], employer=l["employer"],
                                         occupation=l["occupation"], city=l["city"], state=l["state"], zip5=zip5(a.get("zip", "")), date=l["date"],
                                         amount=round(l["amount"], 2), election=a.get("election", ""), filing=l["file"], line_no=l["line_no"], tran=l["tran"],
                                         kind=k, source="committee report", note=(f"refunded {l['refunded']}" if l.get("refunded") else "")
                                         + (f"partial refund of tran {l['partial_of']}" if l.get("partial_of") else "")
                                         + (f"R200 {l['reattribution']} ({l.get('reattrib_paired_by', '')})" if l.get("reattribution") else "")))
            c = fd.load_committee(cid)
            for a in c["A"]:
                txt = (a["employer"] + " | " + a.get("occupation", "")).upper()
                if a["entity"] == "IND" and rx.search(txt) and a["memo_code"] == "X" and (a["file"], a["line_no"]) not in used:
                    memo_rows.append(dict(member=key, committee_id=cid, committee=c["name"], committee_kind=kind, giver=a["name"], employer=a["employer"],
                                          occupation=a["occupation"], city=a["city"], state=a["state"], zip5=zip5(a["zip"]), date=a["date"],
                                          amount=a["amount"], election=a["election"], filing=a["file"], line_no=a["line_no"], tran=a["tran"],
                                          kind="memo not counted", source="committee report", note=(a.get("memo_text") or "")[:120]))
                if mode == "nvidia" and a["entity"] != "IND" and (a["donor_committee_id"] == "C00960070" or BROAD.search(a["name"] + " " + a["donor_committee"])):
                    broad.append(dict(member=key, committee_id=cid, giver=a["name"], employer="(committee or organisation: " + a["entity"] + " " + a["donor_committee_id"] + ")",
                                      occupation=a["line"], date=a["date"], amount=a["amount"], filing=a["file"], line_no=a["line_no"]))
                if mode == "nvidia" and BROAD.search(txt) and not rx.search(txt):
                    broad.append(dict(member=key, committee_id=cid, giver=a["name"], employer=a["employer"], occupation=a["occupation"], date=a["date"],
                                      amount=a["amount"], filing=a["file"], line_no=a["line_no"]))
        # conduit earmarks to the member's own committees
        # a conduit's earmark and the committee's receipt of the same gift may carry dates a few days apart: matched within 3 days
        counted_sig = collections.defaultdict(list)      # (person, committee) -> [[date, amount, used]]
        for r in member_lines:
            if r["kind"].startswith("counted"):
                counted_sig[(pa.key(r["giver"]), r["committee_id"])].append([r["date"], round(r["amount"], 2), False])

        def near(d1, d2, days=3):
            import datetime as _d
            return abs((_d.date.fromisoformat(d1) - _d.date.fromisoformat(d2)).days) <= days if d1 and d2 else False
        for e in conduits:
            if e["earmarked_for"] not in mine or e["entity"] != "IND" or e["date"] < "2025-01-01":
                continue
            txt = (e["employer"] + " | " + e["occupation"]).upper()
            if not rx.search(txt):
                if mode == "nvidia" and BROAD.search(txt):
                    broad.append(dict(member=key, committee_id=e["conduit_id"], giver=e["name"], employer=e["employer"], occupation=e["occupation"],
                                      date=e["date"], amount=e["amount"], filing=e["file"], line_no=e["tran"]))
                continue
            sig = (pa.key(e["name"]), e["earmarked_for"])
            base = dict(member=key, committee_id=e["earmarked_for"], committee=dict(ks and [(c, fd.committee_name(c)) for c, _ in ks]).get(e["earmarked_for"], ""),
                        committee_kind=dict(ks)[e["earmarked_for"]], giver=e["name"], employer=e["employer"], occupation=e["occupation"], city=e["city"],
                        state=e["state"], zip5=zip5(e["zip"]), date=e["date"], amount=e["amount"], election=e["election"], filing=e["file"],
                        line_no="", tran=e["tran"], source=f"conduit {e['conduit']} ({e['conduit_id']}) earmark")
            # the committee may book one conduit gift as one line, or split it by election (a $7,000 earmark = $3,500 primary + $3,500 general)
            cand = [q for q in counted_sig.get(sig, []) if not q[2] and near(q[0], e["date"])]
            one = next((q for q in sorted(cand, key=lambda q: q[0] != e["date"]) if abs(q[1] - e["amount"]) < 0.005), None)
            hit = [one] if one else ([q for q in cand if q[0] == cand[0][0]] if cand and abs(sum(q[1] for q in cand if q[0] == cand[0][0]) - e["amount"]) < 0.005
                                     else (cand if cand and abs(sum(q[1] for q in cand) - e["amount"]) < 0.005 else []))
            if hit:
                for q in hit:
                    q[2] = True
                memo_rows.append(dict(base, kind="memo not counted", note="the same gift is counted from the committee's own report"))
                continue
            # does the committee itself report this gift (any employer)?
            own = [a for cid in mine for a in fd.load_committee(cid)["A"] if cid == e["earmarked_for"] and a["entity"] == "IND"
                   and pa.key(a["name"]) == pa.key(e["name"]) and near(a["date"], e["date"])]
            own = [a for a in own if abs(a["amount"] - e["amount"]) < 0.005] or (own if abs(sum(a["amount"] for a in own if a["memo_code"] != "X") - e["amount"]) < 0.005 else [])
            note = (f"employer conflict: the committee's own line {own[0]['file']}:{own[0]['line_no']} files employer '{own[0]['employer']}', "
                    f"occupation '{own[0]['occupation']}'" if own else "only the conduit itemizes it (the committee's reports do not list this gift)")
            rows_kind = "counted (conduit)"
            member_lines.append(dict(base, kind=rows_kind, note=note))
        # 48-hour notice lines no report covers yet (RULINGS_final6 (2): counted): a notice line dated after the committee's last report's
        # close, from a person whose employer or occupation matches, not already counted from a report or a conduit line
        last_to = {i["cid"]: i["to"] for i in info if i["member"] == key}
        seen_n = set()
        for n in NOTICES:
            if n["committee_id"] not in mine or n["entity"] != "IND" or not rx.search((n["employer"] + " | " + n["occupation"]).upper()):
                continue
            k_ = (n["committee_id"], n["tran"], n["date"], n["amount"])
            if k_ in seen_n:          # the same notice line refiled
                continue
            seen_n.add(k_)
            lt = last_to.get(n["committee_id"], "")
            dup = any(r["committee_id"] == n["committee_id"] and pa.key(r["giver"]) == pa.key(n["name"]) and r["date"] == n["date"]
                      and abs(r["amount"] - n["amount"]) < 0.005 for r in member_lines if r["kind"].startswith("counted"))
            base = dict(member=key, committee_id=n["committee_id"], committee=fd.committee_name(n["committee_id"]), committee_kind=dict(ks)[n["committee_id"]],
                        giver=n["name"], employer=n["employer"], occupation=n["occupation"], city=n["city"], state=n["state"], zip5=zip5(n["zip"]),
                        date=n["date"], amount=n["amount"], election="", filing=n["file"], line_no="", tran=n["tran"], source="48-hour notice (Form 6)")
            if dup or (lt and n["date"] <= lt):
                memo_rows.append(dict(base, kind="memo not counted", note="notice inside a period a report covers" + (" (the report line is counted)" if dup else "")))
            else:
                member_lines.append(dict(base, kind="counted (notice)", note=f"dated after the committee's last report on file (covers to {lt}); no report holds it yet"))
        rows += member_lines
    return dict(rows=rows, info=info, memo=memo_rows, broad=broad)


NOTICES = notice_lines()


def summarize(rows: list[dict]) -> dict:
    out = {}
    for key in KEYS:
        rs = [r for r in rows if r["member"] == key and (r["kind"].startswith("counted") or r["kind"] == "refund")]
        pos = [r for r in rs if r["amount"] > 0]
        people = {pa.key(r["giver"]) for r in pos}
        out[key] = dict(usd=round(sum(r["amount"] for r in rs), 2), people=len(people), gifts=len(pos),
                        first=min((r["date"] for r in pos), default=""), last=max((r["date"] for r in pos), default=""),
                        largest=max((r["amount"] for r in pos), default=0.0))
    return out


if __name__ == "__main__":
    import pickle
    con = conduit_lines()
    res = {m: run(m, con) for m in ("anthropic", "nvidia")}
    res["notices_read"] = len(NOTICES)
    own = {k: [c for c, _ in kinds(k)] for k in KEYS}
    summ = {m: summarize(res[m]["rows"]) for m in ("anthropic", "nvidia")}
    (HERE / "work").mkdir(exist_ok=True)
    with open(HERE / "work" / "count_result.pickle", "wb") as f:
        pickle.dump(dict(res=res, conduits=con, own=own, summ=summ), f)
    for m in res:
        if m in summ:
            print(m, json.dumps(summ[m]))
