#!/usr/bin/env python3
"""Raw byte scan of FEC e-filings in the daily archive (M/fec-efile-bulk) for Nvidia-like and Anthropic employer strings.

  python3 -I bulk_scan.py <out_dir> [--jobs N]

Members scanned (from index.tsv):
  conduit: ActBlue C00401224 and WinRed C00694323 F3X reports, the latest version of each (filer, coverage) pair (highest file number);
           kept: lines that name one of the eight leaders' committee ids (earmark memo or committee id field).
  own:     every filing (all versions, notices included) of the eight's committees and the NRSC: kept: every line matching the pattern.
Pattern (bytes, case-insensitive): N[IV]{1,3}D[IE]{0,2}A (Nvidia and its misspellings; read later) | ANTHROP | ANTROPIC | ANTRHOPIC.
Per member a result file raw/<file_number>.tsv is written whole and moved into place; a member already done is skipped (resumable).
Splits on b"\\n" only (the FEC field separator \\x1c is never a line break here).
"""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, os, re, sys, zipfile
from multiprocessing import Pool
from pathlib import Path

B = Path((_RC + "/research/money-trace-20261126/fec-efile-bulk"))
CONDUITS = {"C00401224": "ActBlue", "C00694323": "WinRed"}
OWN = ("C00632257 C00583161 C00583153 C00430991 C00833319 C00377143 C00462374 C00927939 C00570770 C00493783 C00434191 C00494112 "
       "C00561530 C00938795 C00583526 C00503185 C00540302 C00776526 C00827519 C00495887 C00500843 C00916700 C00912543 C00027466").split()
TARGET = [c.encode() for c in OWN if c != "C00027466"]
RX = re.compile(rb"N[IV]{1,3}D[IE]{0,2}A|ANTHROP|ANTROPIC|ANTRHOPIC", re.I)
CHUNK = 64 << 20


def members():
    rows = list(csv.DictReader(open(B / "index.tsv", encoding="utf-8"), delimiter="\t"))
    pick = {}
    out = []
    for r in rows:
        if r["filer_id"] in CONDUITS and r["base_form"] == "F3X":
            k = (r["filer_id"], r["cov_from"], r["cov_through"])
            if k not in pick or int(r["file_number"]) > int(pick[k]["file_number"]):
                pick[k] = r
        elif r["filer_id"] in OWN:
            out.append(("own", r))
    out += [("conduit", r) for r in pick.values()]
    return out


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
                if not RX.search(ln):
                    continue
                if kind == "conduit" and not any(t in ln for t in TARGET):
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
    ms.sort(key=lambda x: -int(x[1]["usize"] or 0))   # largest first
    print(f"members: {len(ms)} (conduit {sum(1 for k, _ in ms if k == 'conduit')}, own {sum(1 for k, _ in ms if k == 'own')})", flush=True)
    with Pool(jobs) as p:
        for fn, s in p.imap_unordered(scan, [(k, r, outdir) for k, r in ms]):
            print(fn, s, flush=True)
    Path(outdir, "SCAN_DONE").write_text("done\n")
