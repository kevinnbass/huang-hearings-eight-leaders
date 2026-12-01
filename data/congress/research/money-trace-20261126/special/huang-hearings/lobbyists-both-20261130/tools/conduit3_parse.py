#!/usr/bin/env python3
"""v3 (round 3): read on stdin the lines of a conduit's (ActBlue / WinRed) .fec report that name one of the eight's 22 committees
(prefiltered by grep -F on the committee ids), keep the Schedule A lines, and write one JSON line each to stdout: file, line text
fields as filed EXCEPT the street (never written): name parts, city, state, date, amount, employer, occupation, memo code and text,
the committee ids the line names. Usage: unzip -p <day>.zip <file>.fec | grep -a -F -f ids | python3 -I conduit3_parse.py <file> <conduit id>"""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import sys, json, re
fn, conduit = sys.argv[1], sys.argv[2]
IDS = ['C00632257','C00583161','C00583153','C00430991','C00833319','C00377143','C00462374','C00927939','C00570770','C00434191','C00494112',
       'C00561530','C00938795','C00583526','C00503185','C00540302','C00776526','C00827519','C00495887','C00500843','C00916700','C00912543']
def g(x, i): return x[i].strip().strip('"') if i < len(x) else ''
def iso(d): d = (d or '').strip(); return f'{d[:4]}-{d[4:6]}-{d[6:8]}' if len(d) == 8 and d.isdigit() else d
n = 0
for raw in sys.stdin.buffer:
    ln = raw.decode('latin-1').rstrip('\r\n')
    x = ln.split('\x1c') if '\x1c' in ln else None
    if x is None:
        import csv; x = next(csv.reader([ln]))
    if not g(x, 0).upper().startswith('SA'): continue
    ids = sorted({i for i in IDS if i in ln})
    try: amt = float(g(x, 20) or 0)
    except ValueError: amt = 0.0
    print(json.dumps(dict(src='conduit-efile', conduit=conduit, file=fn, line=g(x, 0), tran=g(x, 2), back_ref=g(x, 3), entity=g(x, 5),
                          name=(g(x, 6) or ', '.join(v for v in (g(x, 7), ' '.join(v for v in (g(x, 8), g(x, 9)) if v)) if v)), prefix=g(x, 10), suffix=g(x, 11),
                          city=g(x, 14), state=g(x, 15), date=iso(g(x, 19)), amount=amt, employer=g(x, 23), occupation=g(x, 24),
                          donor_committee_id=g(x, 25), memo=g(x, 42), memo_text=g(x, 43), cids=ids)))
    n += 1
print(f'{fn}: {n} SA lines', file=sys.stderr)
