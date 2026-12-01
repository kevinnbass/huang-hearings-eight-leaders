"""Print the reading view of listed bills from the scan: titles, policy area, legislative subjects, latest CRS summary, sponsor, latest action,
related bills. Usage: dump.py <bulk.jsonl> code [code ...]"""
import sys, json
want = sys.argv[2:]
B = {}
for line in open(sys.argv[1]):
    r = json.loads(line)
    if r["code"] in want: B[r["code"]] = r
for c in want:
    r = B.get(c)
    if not r: print("== MISSING", c); continue
    sh = sorted({t for tt, t in r["titles"] if tt.startswith("Short")})
    print(f"== {c} | {r['introduced']} | {r['sponsor_name']} | short: {sh[:3]}\n  official: {r['title'][:400]}\n  policy: {r['policy']} | subj: {'; '.join(r['subjects'])[:400]}")
    print(f"  latest: {r['latest'].get('date')} {str(r['latest'].get('text'))[:120]} | related119: {[x['code'] for x in r['related'] if x['congress']=='119'][:8]}")
    if r["summaries"]: print("  summary:", r["summaries"][-1][:1400])
