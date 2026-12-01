"""Proposed chip-export rule (a sketch for scripts/ai_bills.py SUBJ["chip exports"]; nothing shared is edited). On top of the current one-sentence
rule (tools/project_rule.py, copied from the script):
  P1 (title + record): a title (short, display or official) names the chip object AND any field of the same status record names an export-control
     term (export control(s), Export Control Reform Act, Export Administration Regulations, Bureau of Industry and Security, Entity List,
     smuggling, diversion) -> catches H.R. 6322 / S. 1473 ("Stop Stealing our Chips Act": BIS whistleblower program for export-control violations).
  P2 (remote access): one sentence names "remote access" and export controls / the Export Control Reform Act -> H.R. 2683 / S. 3519.
  P3 (companions): a bill whose 119th-Congress related bill of the same short title matches, matches.
  N1 (false positives): a sentence about the Export-Import Bank (EXIM) or "export areas" is not an export-control sentence (S. 753, H.R. 1615, S. 5254).
  Bill level (not testable on the status record alone): a verdict from the sponsor's release holds for every cosponsor (H.R. 9546 Cloud Security Act,
  whose status record is silent; today the table gives Gottheimer the rule and Moolenaar not).
Usage: proposed_rule.py <bulk.jsonl> [fresh.jsonl ...] -> prints the codes matched and why"""
import sys, re, json
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import project_rule as P
OBJ = P.OBJ
EXPC = re.compile(r"(?i:export controls?\b|Export Control Reform Act|Export Administration Regulations|Bureau of Industry and Security|\bEntity List\b|smuggl|\bdiver(?:t|ts|ted|ting|sion)\b)")
EXIM = re.compile(r"Export-Import Bank|\bEXIM\b|export areas")
REMOTE = re.compile(r"(?i)remote access")
def cos_n1(v):
    for s in re.split(r"(?<=[.;:])\s+", v or ""):
        if s and not EXIM.search(s) and P.ACT.search(s) and (P.OBJ.search(s) or (P.AI.search(s) and P.WHO.search(s))):
            return s
    return None
def verdict(r):
    f = P.fields(r)
    for name, v in f:
        if cos_n1(v): return "current (N1 applied): " + name
    titles = [v for n, v in f if "title" in n]
    if any(OBJ.search(t) for t in titles) and any(EXPC.search(v) for _, v in f): return "P1 title+record"
    for name, v in f:
        for s in re.split(r"(?<=[.;:])\s+", v or ""):
            if REMOTE.search(s) and re.search(r"(?i)export control|Export Control Reform Act", s): return "P2 remote access: " + name
    return ""
if __name__ == "__main__":
    B = {}
    for p in sys.argv[1:]:
        for l in open(p): r = json.loads(l); B[r["code"]] = r
    hit = {c: verdict(r) for c, r in B.items()}
    hit = {c: v for c, v in hit.items() if v}
    st = lambda r: next((t for tt, t in r["titles"] if tt.startswith("Short Title(s) as Introduced")), "")
    for c, r in B.items():                                    # P3
        if c in hit: continue
        for x in r["related"]:
            if x["congress"] == "119" and x["code"] in hit and st(r) and st(B.get(x["code"], {"titles": []})) == st(r):
                hit[c] = "P3 companion of " + x["code"]
    for c in sorted(hit): print(c, "|", hit[c])
