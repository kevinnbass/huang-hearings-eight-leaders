"""Scan every 119th-Congress BILLSTATUS record in the govinfo bulk zips the lanes saved (read-only) and write one compact JSON line per bill
with titles, policy area, legislative subjects, CRS summaries, sponsor, cosponsors (with dates, withdrawn), related bills and updateDate.
Usage: python3 -I scan_bulk.py <zip_dir> <out.jsonl> [extra BILLSTATUS xml files...]"""
import sys, zipfile, json, re, html, xml.etree.ElementTree as ET
from pathlib import Path
zd, out = Path(sys.argv[1]), Path(sys.argv[2])
extra = [Path(x) for x in sys.argv[3:]]
def txt(s): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()
def rec(data, src):
    b = ET.fromstring(data).find("bill")
    if b is None: return None
    code = (b.findtext("type") or "").lower() + (b.findtext("number") or "")
    titles = [(t.findtext("titleType") or "", t.findtext("title") or "") for t in b.findall("titles/item")]
    sums = []
    for s in b.findall("summaries/summary"):
        for p in ("text", "cdata/text"):
            t = s.findtext(p)
            if t and t.strip(): sums.append(txt(t))
    cos = [dict(bio=c.findtext("bioguideId"), name=c.findtext("fullName"), date=c.findtext("sponsorshipDate"), orig=c.findtext("isOriginalCosponsor"),
                wd=c.findtext("sponsorshipWithdrawnDate") or "") for c in b.findall("cosponsors/item")]
    rel = [dict(code=(x.findtext("type") or "").lower() + (x.findtext("number") or ""), congress=x.findtext("congress"), title=x.findtext("title"),
                types=[y.findtext("type") for y in x.findall("relationshipDetails/item")]) for x in b.findall("relatedBills/item")]
    acts = [dict(date=a.findtext("actionDate"), text=a.findtext("text")) for a in b.findall("actions/item")]
    return dict(code=code, congress=b.findtext("congress"), title=b.findtext("title") or "", titles=titles, introduced=b.findtext("introducedDate"),
                sponsor=b.findtext("sponsors/item/bioguideId"), sponsor_name=b.findtext("sponsors/item/fullName"), policy=b.findtext("policyArea/name") or "",
                subjects=[x.findtext("name") for x in b.findall("subjects/legislativeSubjects/item")], summaries=sums, cosponsors=cos, related=rel,
                update=b.findtext("updateDate"), latest=(acts[0] if acts else {}), src=src)
n = 0
with out.open("w") as fo:
    for z in sorted(zd.glob("BILLSTATUS-119-*.zip")):
        zf = zipfile.ZipFile(z)
        for name in zf.namelist():
            if not name.endswith(".xml"): continue
            r = rec(zf.read(name), f"{z}!{name}")
            if r: fo.write(json.dumps(r) + "\n"); n += 1
    for p in extra:
        r = rec(p.read_bytes(), str(p))
        if r: fo.write(json.dumps(r) + "\n"); n += 1
print("records", n)
