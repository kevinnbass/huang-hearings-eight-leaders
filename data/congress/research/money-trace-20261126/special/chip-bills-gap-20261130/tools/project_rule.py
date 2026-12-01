"""A faithful copy (read-only re-implementation, not an import) of the chip-export rule in scripts/ai_bills.py (SUBJ["chip exports"],
_CoSentence, _CE_ACT, _CE_OBJ, AI, the foreign-adversary pattern) and of the fields _compact() reads (titles, official title, CRS summaries in
both forms, policy area, legislative subjects). Applies it to every bill of the scan. Usage: project_rule.py <bulk.jsonl> <out.tsv> [planted.jsonl]"""
import sys, re, json, csv
AI = re.compile(r"[Aa]rtificial[ -](?:[Gg]eneral[ -])?[Ii]ntelligence|ARTIFICIAL (?:GENERAL )?INTELLIGENCE|(?<![A-Za-z.])(?:A\.I\.|AI)(?![A-Za-z]|\.[A-Za-z])")
ACT = re.compile(r"\b(?:exports?|exported|exporting|exporters?|exportations?|reexports?|reexported|reexporting|reexportations?|re-exports?|re-exported|diver(?:t|ts|ted|ting|sion)"
                 r"|smuggl(?:e|es|ed|ing|er|ers)|sales? (?:of|to)|sell|selling|sold|transfers?|transferred|transferring|access|location verification)\b", re.I)
OBJ = re.compile(r"(?<![A-Za-z])(?:[Cc]hips?|CHIPS)(?![A-Za-z])|(?i:\bsemiconductors?\b|\bintegrated circuits?\b|\badvanced computing\b|\bGPUs?\b)")
WHO = re.compile(r"foreign adversar|countr(?:y|ies) of concern|\bChina\b|Chinese|People's Republic", re.I)
def cos(v):
    for s in re.split(r"(?<=[.;:])\s+", v or ""):
        if s and ACT.search(s) and (OBJ.search(s) or (AI.search(s) and WHO.search(s))):
            return s
    return None
def fields(r):
    f = []
    for tt, t in r["titles"]:
        f.append(("short title" if tt.startswith("Short Title") else "official title" if tt.startswith("Official Title") else "display title" if tt.startswith("Display") else "title", t))
    f.append(("official title", r["title"]))
    f += [("CRS summary", s) for s in r["summaries"]]
    f.append(("policy area", r["policy"]))
    f += [("legislative subject", s) for s in r["subjects"]]
    return f
def verdict(r):
    for name, v in fields(r):
        s = cos(v)
        if s: return name, s
    return "", ""
if __name__ == "__main__":
    src = [sys.argv[1]] + sys.argv[3:]
    out = []
    for p in src:
        for line in open(p):
            r = json.loads(line); f, s = verdict(r)
            if f: out.append([r["code"], r["title"][:120], f, s[:300]])
    with open(sys.argv[2], "w", newline="") as fo:
        w = csv.writer(fo, delimiter="\t", lineterminator="\n"); w.writerow(["code", "title", "field", "sentence"]); w.writerows(out)
    print("project-rule matches", len(out))
