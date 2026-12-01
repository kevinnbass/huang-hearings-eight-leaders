#!/usr/bin/env python3
"""Raw scan of FEC e-filings (M/fec-efile-bulk, daily archive 2025-01-01 .. 2026-11-26) keeping EVERY line, whatever the employer,
for the eight Huang-hearing leaders' 22 committees (lobbyists-both-20261130/tables/coverage.tsv):

  python3 -I scan_raw.py <out_dir> [--jobs N]

  conduit: ActBlue C00401224 and WinRed C00694323 F3X reports, latest version of each (filer, coverage) pair (= ../tools/bulk_scan.py);
           kept: every line naming one of the 22 committee ids (earmark memo, purpose or committee id field).
  own:     every filing (all versions, 48-hour notices included) of the 22 committees: kept: every SA and F65 line.
Output format = ../tools/bulk_scan.py (header '#\t<kind>\t<filer>\t<file>\t<form>...', then lines with \x1c replaced by '|'), so
../tools/count.py conduit_lines()/notice_lines() read it unchanged. One file per filing, written whole and moved into place;
a filing already done is skipped (resumable).
"""
import csv, os, sys, zipfile
from multiprocessing import Pool
from pathlib import Path

B = Path("/mnt/data/projects/anthropic/congress/research/money-trace-20261126/fec-efile-bulk")
COV = Path("/mnt/data/projects/anthropic/congress/research/money-trace-20261126/special/huang-hearings/lobbyists-both-20261130/tables/coverage.tsv")
CONDUITS = {"C00401224": "ActBlue", "C00694323": "WinRed"}
OWN = sorted({r["committee_id"] for r in csv.DictReader(open(COV, encoding="utf-8"), delimiter="\t")})
assert len(OWN) == 22, OWN
TARGET = [c.encode() for c in OWN]
CHUNK = 64 << 20


def members():
    rows = list(csv.DictReader(open(B / "index.tsv", encoding="utf-8"), delimiter="\t"))
    pick, out = {}, []
    for r in rows:
        if r["filer_id"] in CONDUITS and r["base_form"] == "F3X":
            k = (r["filer_id"], r["cov_from"], r["cov_through"])
            if k not in pick or int(r["file_number"]) > int(pick[k]["file_number"]):
                pick[k] = r
        elif r["filer_id"] in OWN:
            out.append(("own", r))
    return out + [("conduit", r) for r in pick.values()]


def scan(job):
    kind, r, outdir = job
    dest = Path(outdir) / f"{r['file_number']}.tsv"
    if dest.exists():
        return r["file_number"], "skip"
    n_lines = hits = 0
    res = []
    with zipfile.ZipFile(B / f"{r['day']}.zip") as z, z.open(r["member"]) as fh:
        tail = b""
        while True:
            buf = fh.read(CHUNK)
            data = tail + buf
            if buf:
                cut = data.rfind(b"\n")
                if cut < 0:
                    tail = data
                    continue
                data, tail = data[:cut + 1], data[cut + 1:]
            for ln in data.split(b"\n"):
                if not ln:
                    continue
                n_lines += 1
                if kind == "conduit":
                    if not any(t in ln for t in TARGET):
                        continue
                else:
                    h = ln.lstrip(b'"')[:3].upper()
                    if not (h.startswith(b"SA") or h.startswith(b"F65")):
                        continue
                hits += 1
                res.append(ln.rstrip(b"\r").decode("latin-1").replace("\x1c", "|").replace("\t", " "))
            if not buf:
                break
    tmp = dest.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(f"#\t{kind}\t{r['filer_id']}\t{r['file_number']}\t{r['form_type']}\t{r['cov_from']}\t{r['cov_through']}\t{r['day']}\tlines={n_lines}\thits={hits}\n")
        for x in res:
            f.write(x + "\n")
    os.replace(tmp, dest)
    return r["file_number"], f"{kind} lines={n_lines} hits={hits}"


if __name__ == "__main__":
    outdir = sys.argv[1]
    jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 8
    Path(outdir).mkdir(parents=True, exist_ok=True)
    ms = members()
    ms.sort(key=lambda x: -int(x[1]["usize"] or 0))
    print(f"members: {len(ms)} (conduit {sum(1 for k, _ in ms if k == 'conduit')}, own {sum(1 for k, _ in ms if k == 'own')})", flush=True)
    with Pool(jobs) as p:
        for fn, s in p.imap_unordered(scan, [(k, r, outdir) for k, r in ms]):
            print(fn, s, flush=True)
    Path(outdir, "SCAN_DONE").write_text("done\n")
