"""EXTRACT, not the project's whole script: the functions of the project's scripts/alt_member_dossier_x.py (sha256 ea0e358672090061b3cc2cdb2e017b45a28810be981f883cc4fc1d882db037a3) and scripts/alt_member_dossier_dark.py (sha256 e63176941ef00267283187d2eafe459298491920c593d1733f8756df74ecd92d) that china/tools/nvidia_compare.py calls, copied verbatim by scripts/import_from_project.py. Only nvidia_facts() and what it uses."""
from __future__ import annotations
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[1]); _RNV = str(_rp.Path(__file__).resolve().parents[2] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[2] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import collections, csv, json, re
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MT = ROOT / "research" / "money-trace-20261126"
NV = Path((_RNV + "/research"))


def rows(p: Path, delim: str = ",") -> list[dict]:
    with open(p, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=delim))


CHAIRMEN = ("mast", "moolenaar", "crawford")


_NV_FACTS: dict = {}


def _nv_dossier_lines(key: str) -> list[dict]:
    """Nvidia-labelled individual receipt lines (memo lines too) of the set's own committees' filings (dossier-<key>/campaign_receipts.csv)."""
    p = MT / f"dossier-{key}" / "campaign_receipts.csv"
    if not key or not p.exists():
        return []
    with open(p, encoding="utf-8", errors="replace", newline="") as fh:
        head = fh.readline()
        keep = [ln for ln in fh if "NVIDIA" in ln.upper()]
    return [r for r in csv.DictReader([head] + keep) if r.get("entity") == "IND" and re.search(r"\bNVIDIA\b", (r.get("employer") or "") + " " + (r.get("occupation") or ""), re.I)]


def nvidia_facts(bioguide: str) -> dict:
    """Nvidia employees' gifts to the member's committees, counted as the Anthropic figure is (closing audit a7, lanes 133, 135, 139):
      - the nvidia project's table plus the Nvidia-labelled receipts in the filings on disk that it lacks (scripts/nvidia_extra.py), each
        gift ONCE: an extra line that is the table's own row (same committee and transaction id, or same committee, date and giver with
        the amount within $1: the bulk file drops cents) adds only the cents (Kennedy: $99 in 3 gifts printed for $74.75 in 2);
      - a gift to a joint fundraising committee that is not the member's own counts only as the member's own committees' reported shares
        of it (their memo lines in that giver's name; Merkley: $13,500 to Oregon Blue Victory Fund, $3,500 reported by his campaign);
      - itemised_only: a committee's election-cycle aggregate for a giver exceeds that giver's itemised lines (Jacobs: $700 of $900), so
        the sentence says "in itemised gifts"."""
    if bioguide in _NV_FACTS:
        return _NV_FACTS[bioguide]
    nv = [r for r in rows(NV / "employee_gifts.csv") if r["side"] == "nvidia" and r["bioguide"] == bioguide]
    ex = [r for r in _nvidia_extra() if r["bioguide"] == bioguide]
    try:
        key = next((k for k, v in _races_json().items() if v.get("bioguide") == bioguide), "")
        rc = _races_json().get(key, {})
    except Exception:
        key, rc = "", {}
    own = set(rc.get("campaign") or []) | set(rc.get("joint") or []) | set(rc.get("leadership") or [])
    dl = _nv_dossier_lines(key)
    shared = [r for r in nv if "joint" in r["committee_kind"] and own and r["committee_id"] not in own]
    nv = [r for r in nv if r not in shared]
    share_usd, share_n, share_people = 0.0, 0, set()
    for r in shared:      # the member's own committees' memo lines in that giver's name, once per giver
        if r["dn"] in share_people:
            continue
        ms = [l for l in dl if (l.get("memo_code") or "").strip().upper() == "X" and l["committee_id"] in own and _nv_nhash(l["name"]) == r["dn"] and float(l["amount"] or 0) > 0]
        if ms:
            share_usd += sum(float(l["amount"]) for l in ms)
            share_n += 1
            share_people.add(r["dn"])
    cents, kept = 0.0, []
    left = list(nv)
    for e in ex:
        m = next((r for r in left if r["committee_id"] == e["committee_id"] and ((r.get("tran_id") and r["tran_id"] == e["tran"]) or
                  (r["date"] == e["date"] and r["dn"] == _nv_nhash(e["name"]))) and abs(float(r["usd"]) - float(e["amount"])) < 1), None)
        if m is not None and float(e["amount"]) > 0:
            left.remove(m)
            cents += float(e["amount"]) - float(m["usd"])
        else:
            kept.append(e)
    # a negative row is a charge-back or refund that nets a gift of the same person (nvidia_extra.py; G166): dollars net, the gift it cancels is not counted
    pos, ngv = [r for r in kept if float(r["amount"]) > 0], [r for r in kept if float(r["amount"]) < 0]
    # A person is the surname and first given name, hashed as the nvidia table's column dn is (audit a7-113, Warner; G164)
    usd_ = sum(float(r["usd"]) for r in nv) + cents + sum(float(r["amount"]) for r in kept) + share_usd
    people = {r["dn"] or r["donor"] for r in nv} | {_nv_nhash(r["name"]) for r in pos} | share_people
    # itemised only: the committee's own aggregate for a giver is above that giver's itemised lines to it in the same election cycle
    item = False
    by = collections.defaultdict(lambda: [0.0, 0.0])
    for l in dl:
        if (l.get("memo_code") or "").strip().upper() == "X" or not l["line"].startswith("SA11A"):
            continue
        try:
            a, g = float(l["amount"] or 0), float(l["aggregate"] or 0)
        except ValueError:
            continue
        k = (l["committee_id"], _nv_nhash(l["name"]), l["date"][:4])
        by[k][0] += a
        by[k][1] = max(by[k][1], g)
    seen_tr = set()
    by2 = collections.defaultdict(lambda: [0.0, 0.0])
    for l in sorted(dl, key=lambda l: l["file"], reverse=True):      # each transaction once (its latest filing)
        if (l.get("memo_code") or "").strip().upper() == "X" or not l["line"].startswith("SA11A") or (l["committee_id"], l["tran"]) in seen_tr:
            continue
        seen_tr.add((l["committee_id"], l["tran"]))
        try:
            a, g = float(l["amount"] or 0), float(l["aggregate"] or 0)
        except ValueError:
            continue
        k = (l["committee_id"], _nv_nhash(l["name"]))
        by2[k][0] += a
        by2[k][1] = max(by2[k][1], g)
    item = any(g > a + 0.99 for a, g in by2.values())
    out = dict(usd=usd_, people=len(people), gifts=max(0, len(nv) + len(pos) - len(ngv) + share_n), itemised_only=item, repeats_dropped=len(ex) - len(kept),
               shared_jfc_gross=sum(float(r["usd"]) for r in shared), shared_jfc_counted=share_usd)
    _NV_FACTS[bioguide] = out
    return out


def _nv_nhash(last_first: str) -> str:
    import hashlib
    a, _, b_ = last_first.upper().partition(",")
    return hashlib.sha256((re.sub(r"[^A-Z]", "", a) + "|" + (re.sub(r"[^A-Z ]", "", b_).split() or [""])[0]).encode()).hexdigest()[:10]


_NVX: dict = {}


def _nvidia_extra() -> list[dict]:
    if "v" not in _NVX:
        p = MT / "nvidia_extra" / "nvidia_extra_lines.tsv"
        _NVX["v"] = list(csv.DictReader(open(p, encoding="utf-8"), delimiter="\t")) if p.exists() else []
    return _NVX["v"]


MAP_KEY = {"johnson-la": "johnson"}


@lru_cache(maxsize=1)
def _races_json() -> dict:
    return json.loads((MT / "races.json").read_text(encoding="utf-8"))

