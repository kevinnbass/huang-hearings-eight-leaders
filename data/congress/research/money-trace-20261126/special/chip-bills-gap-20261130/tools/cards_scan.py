"""Members affected under both bases the project uses, and the printed chip-bill counts on per-member card sets that would change.
Basis 1: bills/member_subject_bills.tsv rule "chip exports" (the general table). Basis 2: the card builder's list (nvidia chip_bill_backers.csv +
bills/backers_supplement.csv, alt_member_dossier_x.backers()). Scans member-<key>-N.html of figures-alt/cards and every build under
/mnt/work/congress/builds for the members who hold a missed in-class bill (one pass, those members' files only).
Usage: python3 -I cards_scan.py <bulk.jsonl> <fresh.jsonl> <out_dir>"""
import sys, json, csv, re, glob, html, collections
from pathlib import Path
ROOT = Path("/mnt/data/projects/anthropic/congress"); M = ROOT / "research/money-trace-20261126"; O = Path(sys.argv[3]); T = Path(__file__).resolve().parent
def rd(p, d="\t"): return list(csv.DictReader(open(p, encoding="utf-8"), delimiter=d))
B = {}
for l in open(sys.argv[1]): r = json.loads(l); B[r["code"]] = r
for l in open(sys.argv[2]): r = json.loads(l); B[r["code"]] = r
CL = {r["code"]: r for r in rd(T / "classes.tsv")}
INC = [c for c, x in CL.items() if x["class"] == "in"]
def num(c):
    m = re.match(r"([a-z]+)(\d+)", c); t, n = m.groups()
    return {"hr": "H.R.", "s": "S.", "sres": "S.Res."}[t] + " " + n
races = json.load(open(M / "races.json")); BIO2K = {v.get("bioguide"): k for k, v in races.items() if isinstance(v, dict) and v.get("bioguide")}
roster = [r for r in csv.reader(open(ROOT / "research/roster_serving.csv")) if r and not r[0].startswith("#")]
SERV = {r[5] for r in roster[1:] if r[5] != "VACANT"}
held = collections.defaultdict(dict)
for c in INC:
    r = B[c]
    held[r["sponsor"]][num(c)] = "sponsor"
    for x in r["cosponsors"]:
        if not x["wd"]: held[x["bio"]].setdefault(num(c), "cosponsor")
ce = collections.defaultdict(set)
for x in rd(M / "bills/member_subject_bills.tsv"):
    if "chip exports" in (x["rules"] or "").split("; "): ce[x["bioguide"]].add(x["bill"])
bk = collections.defaultdict(set)
for x in rd(Path("/home/kevin/nvidia/research/chip_bill_backers.csv"), ",") + rd(M / "bills/backers_supplement.csv", ","):
    if not (x.get("withdrawn") or "").strip(): bk[x["bioguide"]].add(x["bill"])
rows = []; cardkeys = {}
for bio in sorted(SERV, key=lambda b: BIO2K.get(b, b)):
    h = held.get(bio, {}); m1 = sorted(set(h) - ce[bio]); m2 = sorted(set(h) - bk[bio])
    w1 = sorted(b for b in ce[bio] if b not in h); w2 = sorted(b for b in bk[bio] if b not in h)
    if m1 or m2 or w1 or w2:
        k = BIO2K.get(bio, "")
        rows.append([k, bio, len(h), "; ".join(f"{b} ({h[b]})" for b in sorted(h)), len(ce[bio]), len(m1), "; ".join(m1), "; ".join(w1), len(bk[bio]), len(m2), "; ".join(m2), "; ".join(w2)])
        hb = {b: v for b, v in h.items() if not b.startswith("S.Res.")}          # counts of "bills" leave out the resolution (S.Res. 598)
        m2b = [b for b in m2 if not b.startswith("S.Res.")]
        if m2: cardkeys[k] = (len(hb), len([b for b in hb if hb[b] == "cosponsor"]), m2b + [b + " (resolution, not counted as a bill)" for b in m2 if b.startswith("S.Res.")], len(bk[bio]))
with open(O / "members_affected.tsv", "w", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(["member_key", "bioguide", "in_class_held_n", "in_class_held", "table_chip_export_n", "table_missed_n", "table_missed", "table_wrongly_in",
                "card_builder_list_n", "card_builder_missed_n", "card_builder_missed", "card_builder_wrongly_in"]); w.writerows(rows)
# printed counts
NW = {"no": 0, "none": 0, "a": 1, "one": 1, "two": 2, "both": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10}
def n_(w): return int(w) if w.isdigit() else NW.get(w.lower())
PATS = [re.compile(r"name (?:(\w+) of )?the (\w+) chip-export bills? (?:he|she) (sponsors or cosponsors|cosponsors|sponsors)"),
        re.compile(r"name all (\w+) chip-export bills (?:he|she) (sponsors or cosponsors|cosponsors|sponsors)"),
        re.compile(r"name (both) chip-export bills (?:he|she) (sponsors or cosponsors|cosponsors|sponsors)"),
        re.compile(r"name (a|none of the) chip-export bills? (?:he|she) (sponsors or cosponsors|cosponsors|sponsors)"),
        re.compile(r"(?:He|She) backs (\w+) chip-export bills?"),
        re.compile(r"(\w+) chip bills (?:he|she) (cosponsors|sponsors or cosponsors)", re.I),
        re.compile(r"name (\w+) of the (\w+) chip-export bills (?:he|she) backs"),
        re.compile(r"his \w+ AI Act and (\w+) other chip-export bills (?:he|she) (cosponsors)")]
def text(f):
    t = html.unescape(re.sub(r"<style.*?</style>|<script.*?</script>", " ", open(f, encoding="utf-8", errors="replace").read(), flags=re.S))
    return " ".join(re.sub(r"<[^>]+>", " ", t).split())
locs = [("figures-alt/cards", ROOT / "figures-alt/cards")] + [(f"builds/{Path(d).name}", Path(d)) for d in sorted(glob.glob("/mnt/work/congress/builds/*/"))]
out = []; scanned = 0
for lname, d in locs:
    for k, (nall, ncos, miss, nbk) in cardkeys.items():
        for f in sorted(glob.glob(str(d / f"member-{k}-[0-9]*.html"))):
            scanned += 1; t = text(f)
            for i, p in enumerate(PATS):
                for m in p.finditer(t):
                    g = m.groups(); s = m.group(0)
                    if i == 0: printed = n_(g[1]); scope = g[2]
                    elif i in (1, 2): printed = n_(g[0]) if i == 1 else 2; scope = g[1]
                    elif i == 3: printed = None; scope = g[1]
                    elif i == 4: printed = n_(g[0]); scope = "backs"
                    elif i == 5: printed = n_(g[0]); scope = g[1]
                    elif i == 6: printed = n_(g[1]); scope = "backs"
                    else: printed = n_(g[0]); scope = g[1]
                    corr = ncos if scope == "cosponsors" else nall
                    if i == 7: corr = printed      # counts the bills Anthropic's reports name; no missed bill is named in any report (report_hits.tsv)
                    billmiss = [b for b in miss if "resolution" not in b]
                    if printed is None:
                        v = f"list grows by {len(billmiss)} bill(s)" if billmiss else "same (only a resolution missed)"
                    elif printed == corr:
                        v = "same"
                    else:
                        v = "changes" if billmiss else "differs, not from this gap (card older than the builder list)"
                    out.append([lname, k, Path(f).name, s, "" if printed is None else printed, corr, "; ".join(miss), v])
with open(O / "cards_printed_counts.tsv", "w", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(["location", "member_key", "card", "printed", "printed_n", "corrected_n", "missed_bills", "verdict"]); w.writerows(out)
seen = collections.defaultdict(set)
for r in out: seen[r[0]].add(r[1])
print("members with a table-missed bill", sum(1 for r in rows if r[5]), "| card-builder-missed", sum(1 for r in rows if r[9]),
      "| table wrongly-in", sum(1 for r in rows if r[7]), "| files scanned", scanned, "| printed hits", len(out))
print("figures-alt/cards members printing a changing count:", sorted({r[1] for r in out if r[0] == "figures-alt/cards" and (r[7] == "changes" or r[7].startswith("list grows"))}))
print("builds with hits:", len([l for l in seen if l != "figures-alt/cards"]), "members across builds:", sorted({r[1] for r in out if r[0] != "figures-alt/cards" and (r[7] == "changes" or r[7].startswith("list grows"))}))
