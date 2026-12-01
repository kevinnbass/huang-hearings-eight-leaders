#!/usr/bin/env python3
"""Fuzzy pass (../../tools/strings.py match) over every distinct employer/occupation string at the added committees (lake, 2020-24 cycles,
lake/strings_YYYY.tsv) and, when present, work/strings_2526.tsv (2025-26 e-filings and bulk). Writes work/fuzzy_added.tsv."""
import csv, importlib.util, sys
from pathlib import Path
H = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("st", H.parent / "tools" / "strings.py"); st = importlib.util.module_from_spec(spec); spec.loader.exec_module(st)
csv.field_size_limit(1 << 30)
cache, out = {}, []
files = sorted((H / "lake").glob("strings_20*.tsv")) + ([H / "work" / "strings_2526.tsv"] if (H / "work" / "strings_2526.tsv").exists() else [])
for p in files:
    for r in csv.DictReader(open(p, encoding="utf-8"), delimiter="\t"):
        for fld in ("employer", "occupation"):
            s = r[fld]
            if s not in cache:
                cache[s] = st.match(s)
            for m in cache[s]:
                out.append(dict(source=p.stem, cyc=r["cyc"], tgt=r["tgt"], conduit=r["conduit"], field=fld, string=s, other=r["occupation" if fld == "employer" else "employer"],
                                lines=r["n"], usd=r["usd"], target=m.split(":")[0], why=m.split(": ", 1)[1]))
with open(H / "work" / "fuzzy_added.tsv", "w", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0]) if out else ["none"], delimiter="\t", lineterminator="\n"); w.writeheader(); w.writerows(out)
print("strings read", len(cache), "hits", len(out))
