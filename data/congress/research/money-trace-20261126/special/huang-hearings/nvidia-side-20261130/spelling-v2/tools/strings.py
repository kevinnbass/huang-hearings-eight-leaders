#!/usr/bin/env python3
"""Every distinct employer and occupation string on lines received by, or earmarked to, the eight leaders' 22 committees, and the
strings that plausibly mean Nvidia or Anthropic (edit distance and tokens), for reading by eye.

  python3 -I strings.py      reads ../lake/*_20{20,22,24}.tsv (lake FEC bulk, 2020-2024 cycles), ../raw/*.tsv (scan_raw.py: every
                             SA/F65 line of the 22 committees' 2025-26 filings, all versions; ActBlue/WinRed earmarks to them);
                             writes ../work/strings_all.tsv (string, field, source, lines, dollars) and ../work/fuzzy_hits.tsv
Plant control: STRINGS_PLANT=<tsv> adds that file's lines (lake column layout) before matching.
"""
import collections, csv, os, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
csv.field_size_limit(1 << 30)


def dl(a: str, b: str) -> int:
    """Damerau-Levenshtein (optimal string alignment)."""
    d = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a) + 1):
        d[i][0] = i
    for j in range(len(b) + 1):
        d[0][j] = j
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            c = 0 if a[i - 1] == b[j - 1] else 1
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + c)
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                d[i][j] = min(d[i][j], d[i - 2][j - 2] + 1)
    return d[-1][-1]


TARGETS = {
    "nvidia": dict(tokens=["NVIDIA"], compact=["NVIDIA", "NVIDIACORP", "NVIDIACORPORATION", "NVIDIAINC"], sub=["NVID", "NVDA", "NUID", "NIVID", "INVID", "NVDI", "NIVD", "NVIIDA", "NVIDEA"],
                   tokdist=2, compdist=2),
    "mellanox": dict(tokens=["MELLANOX"], compact=["MELLANOX", "MELLANOXTECHNOLOGIES"], sub=["MELLAN", "MELANOX"], tokdist=2, compdist=2),
    "anthropic": dict(tokens=["ANTHROPIC"], compact=["ANTHROPIC", "ANTHROPICPBC", "ANTHROPICAI", "ANTHROPICINC", "ANTHROPICLLC"],
                      sub=["ANTHROP", "ANTROP", "ANTRHOP", "ANHTROP", "ATHROP", "ANTHORP", "ANTHRPO", "ANTHRO"], tokdist=2, compdist=2),
}
STOP = {"ANTHROPOLOGIST", "ANTHROPOLOGY", "PHILANTHROPIST", "PHILANTHROPY", "PHILANTHROPIC"}


def match(s: str) -> list[str]:
    u = s.upper()
    toks = re.findall(r"[A-Z0-9]+", u)
    comp = "".join(toks)
    out = []
    for name, t in TARGETS.items():
        why = []
        for tok in toks:
            if tok in STOP:
                continue
            for tt in t["tokens"]:
                if abs(len(tok) - len(tt)) <= t["tokdist"] and dl(tok, tt) <= t["tokdist"]:
                    why.append(f"token {tok}~{tt}")
        for ct in t["compact"]:
            for k in range(max(1, len(ct) - 2), len(ct) + 3):        # a compact prefix of about the target's length
                if dl(comp[:k], ct) <= t["compdist"] and len(comp) <= len(ct) + 12:
                    why.append(f"compact {comp[:k]}~{ct}")
                    break
        for sb in t["sub"]:
            if sb in comp and (any(sb in w and w not in STOP for w in toks) or not any(sb in w for w in toks)):
                why.append(f"contains {sb}")
        if why:
            out.append(name + ": " + "; ".join(sorted(set(why))[:4]))
    return out


def rows():
    """(source, employer, occupation, amount)"""
    for p in sorted((HERE / "lake").glob("*_20[12][024].tsv")):
        for r in csv.DictReader(open(p, encoding="utf-8"), delimiter="\t"):
            if r["entity_tp"] != "IND":
                continue
            yield f"lake {p.stem}", r["employer"] or "", r["occupation"] or "", float(r["transaction_amt"] or 0)
    for p in sorted((HERE / "raw").glob("*.tsv")):
        f = p.open(encoding="utf-8")
        head = f.readline().rstrip("\n").split("\t")
        for ln in f:
            x = [v.strip().strip('"') for v in ln.rstrip("\n").split("|")]
            if x[0].upper().startswith("SA") and len(x) > 24:
                if x[5] != "IND":
                    continue
                try:
                    a = float(x[20] or 0)
                except ValueError:
                    a = 0.0
                yield f"efile {head[1]}", x[23], x[24], a
            elif x[0].upper().startswith("F65") and len(x) >= 20:
                if x[3] != "IND":
                    continue
                try:
                    a = float(x[17] or 0)
                except ValueError:
                    a = 0.0
                yield "efile notice", x[18], x[19], a
    if os.environ.get("STRINGS_PLANT"):
        for r in csv.DictReader(open(os.environ["STRINGS_PLANT"], encoding="utf-8"), delimiter="\t"):
            yield "plant", r["employer"], r["occupation"], float(r["transaction_amt"])


def main():
    agg = collections.defaultdict(lambda: [0, 0.0, set()])
    for src, emp, occ, amt in rows():
        for fld, s in (("employer", emp), ("occupation", occ)):
            k = (s.strip().upper(), fld)
            a = agg[k]
            a[0] += 1; a[1] += amt; a[2].add(src.split()[0] + ("-" + src.split()[1] if len(src.split()) > 1 else ""))
    out = HERE / "work"
    out.mkdir(exist_ok=True)
    n_emp = sum(1 for (s, f) in agg if f == "employer")
    n_occ = sum(1 for (s, f) in agg if f == "occupation")
    with open(out / "strings_all.tsv", "w", encoding="utf-8") as f:
        f.write("string\tfield\tlines\tdollars_gross\tsources\n")
        for (s, fld), (n, d, src) in sorted(agg.items(), key=lambda kv: -kv[1][0]):
            f.write(f"{s}\t{fld}\t{n}\t{d:.2f}\t{','.join(sorted(src))}\n")
    hits = []
    cache = {}
    for (s, fld), (n, d, src) in agg.items():
        if s not in cache:
            cache[s] = match(s)
        for m in cache[s]:
            hits.append((m.split(":")[0], s, fld, n, d, m.split(": ", 1)[1], ",".join(sorted(src))))
    hits.sort(key=lambda h: (h[0], -h[3]))
    with open(out / "fuzzy_hits.tsv", "w", encoding="utf-8") as f:
        f.write("target\tstring\tfield\tlines\tdollars_gross\twhy\tsources\n")
        for h in hits:
            f.write("\t".join(str(v) if not isinstance(v, float) else f"{v:.2f}" for v in h) + "\n")
    print(f"distinct employer strings {n_emp}, occupation strings {n_occ}; fuzzy hits {len(hits)} "
          f"({collections.Counter(h[0] for h in hits)})")


if __name__ == "__main__":
    main()
