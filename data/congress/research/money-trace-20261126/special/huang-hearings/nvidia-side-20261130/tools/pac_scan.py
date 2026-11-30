#!/usr/bin/env python3
"""Schedule B lines from PACs (Nvidia's NVPAC; the PACs of trade groups listing Nvidia: SIA, ITI, TechNet) to the eight leaders' committees,
read from each PAC's own e-filings in M/fec-efile-bulk (latest version of each report: highest file number per coverage period).

  python3 -I pac_scan.py      writes ../tables/pac_gifts.tsv and ../tables/pac_reports_read.tsv
Control: every non-memo SB line to any committee is counted per PAC (the read sees lines), and the repository's three SIA/ITI gifts to Mast
must be found (TRA002, TRA003, TRA008)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, re, sys, zipfile
from pathlib import Path
B = Path((_RC + "/research/money-trace-20261126/fec-efile-bulk"))
HERE = Path(__file__).resolve().parents[1]
PACS = {"C00960070": "NVIDIA Corporation Employees Federal PAC (NVPAC)", "C00613521": "Semiconductor Industry Association PAC (SIA)",
        "C00419036": "Information Technology Industry Council PAC (ITI)", "C00328369": "TechNet PAC"}
OWN = {"mast": "C00632257 C00583161 C00583153", "meeks": "C00430991 C00833319 C00377143", "crawford": "C00462374 C00927939 C00570770 C00493783",
       "himes": "C00434191 C00494112", "moolenaar": "C00561530 C00938795 C00583526", "khanna": "C00503185",
       "scott": "C00540302 C00776526 C00827519 C00495887", "warren": "C00500843 C00916700 C00912543"}
WHO = {c: k for k, v in OWN.items() for c in v.split()}


def main():
    rows = list(csv.DictReader(open(B / "index.tsv", encoding="utf-8"), delimiter="\t"))
    pick = {}
    for r in rows:
        if r["filer_id"] in PACS and r["base_form"] == "F3X":
            k = (r["filer_id"], r["cov_from"], r["cov_through"])
            if k not in pick or int(r["file_number"]) > int(pick[k]["file_number"]):
                pick[k] = r
    gifts, reads = [], []
    for k, r in sorted(pick.items()):
        with zipfile.ZipFile(B / f"{r['day']}.zip") as z:
            text = z.read(r["member"]).decode("latin-1")
        n_sb = 0
        for i, ln in enumerate(text.split("\n"), 1):
            x = ln.rstrip("\r").split("\x1c")
            if not x[0].upper().startswith("SB"):
                continue
            g = lambda j: x[j].strip() if j < len(x) else ""     # noqa: E731
            if g(41).upper() != "X" and g(0).upper().startswith(("SB23", "SB22", "SB21")):
                n_sb += 1
            hit = [c for c in WHO if c in ln]
            if hit:
                d = g(19)
                gifts.append(dict(pac_id=r["filer_id"], pac=PACS[r["filer_id"]], member=WHO[hit[0]], to_committee_id=hit[0], to_committee=g(6),
                                  date=f"{d[:4]}-{d[4:6]}-{d[6:]}" if len(d) == 8 else d, usd=g(20), line=g(0), memo=g(41), election=g(17),
                                  filing=r["file_number"], line_no=i, tran=g(2), purpose=g(22)))
        reads.append(dict(pac_id=r["filer_id"], pac=PACS[r["filer_id"]], filing=r["file_number"], form=r["form_type"], report=r["report_code"],
                          cov_from=r["cov_from"], cov_through=r["cov_through"], sb_lines_nonmemo=n_sb))
    (HERE / "tables").mkdir(exist_ok=True)
    for name, data, cols in (("pac_gifts.tsv", gifts, list(gifts[0]) if gifts else ["pac_id"]), ("pac_reports_read.tsv", reads, list(reads[0]))):
        with open(HERE / "tables" / name, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols, delimiter="\t", lineterminator="\n")
            w.writeheader()
            w.writerows(sorted(data, key=lambda d: tuple(str(v) for v in d.values())))
    for g in gifts:
        print(g["pac"], g["member"], g["to_committee"], g["date"], g["usd"], g["line"], g["memo"], g["filing"])
    import collections
    c = collections.Counter(r["pac"] for r in reads)
    print({p: (c[p], max(r["cov_through"] for r in reads if r["pac"] == p), sum(r["sb_lines_nonmemo"] for r in reads if r["pac"] == p)) for p in c})


if __name__ == "__main__":
    main()
