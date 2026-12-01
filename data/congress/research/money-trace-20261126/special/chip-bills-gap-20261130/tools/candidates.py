"""Broad candidate filter over the scan (record level, deliberately over-inclusive): a bill is a candidate when its titles, policy area,
legislative subjects or CRS summaries name a chip object AND an export-control term anywhere in the record, or its title names a chip object,
or a subject term is an export-control term and the record names technology/computing/AI. Usage: candidates.py <bulk.jsonl> <out.tsv>"""
import sys, json, re, csv
OBJ = re.compile(r"(?<![A-Za-z])(?:chips?|Chips?|CHIPS)(?![A-Za-z])|(?i:semiconductor|integrated circuit|\bGPUs?\b|graphics processing|advanced comput|microelectronic|computing hardware|\bcompute\b|lithograph|wafer|high-performance comput|supercomput|chipmak|foundr(?:y|ies)\b)")
EXP = re.compile(r"(?i:export|smuggl|\bdiver(?:t|sion|ted|ting)\b|Entity List|Bureau of Industry and Security|\bBIS\b|Commerce Control List|remote access|location verification|end[- ]use|countr(?:y|ies) of concern|foreign adversar)")
SUBJX = re.compile(r"(?i:export control|trade restrictions|Export Administration|Export-Import)")
TEXP = re.compile(r"(?i:export control|Export Control Reform Act|Export Administration|Bureau of Industry and Security|\bBIS\b|Entity List|remote access|smuggl|\bdiver(?:t|sion)\b|license[sd]? (?:for|to) (?:the )?export)")
TECH = re.compile(r"(?i:technolog|comput|artificial intelligence|\bAI\b|chip|semiconductor)")
rows = []
for line in open(sys.argv[1]):
    r = json.loads(line)
    fields = [t for _, t in r["titles"]] + [r["title"], r["policy"]] + r["subjects"] + r["summaries"]
    blob = " | ".join(fields)
    tblob = " | ".join([t for _, t in r["titles"]] + [r["title"]])
    why = []
    if OBJ.search(blob) and EXP.search(blob): why.append("obj+exp in record")
    if OBJ.search(tblob): why.append("obj in title")
    if any(SUBJX.search(s) for s in r["subjects"]) and TECH.search(blob): why.append("export subject+tech")
    if TEXP.search(tblob): why.append("export-control term in title")
    if why:
        st = next((t for tt, t in r["titles"] if tt.startswith("Short Title(s) as Introduced")), "") or next((t for tt, t in r["titles"] if tt.startswith("Display")), r["title"])
        rows.append([r["code"], st, r["title"][:300], r["introduced"], r["sponsor_name"], r["policy"], "; ".join(why),
                     "; ".join(s for s in r["subjects"] if re.search(r"(?i)export|trade restr|comput|semicond|technolog|China|sanction", s)),
                     (r["summaries"][-1][:600] if r["summaries"] else "")])
with open(sys.argv[2], "w", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n"); w.writerow(["code", "short", "official", "introduced", "sponsor", "policy", "why", "subjects_sel", "summary"]); w.writerows(rows)
print("candidates", len(rows))
