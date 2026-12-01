"""v10 (brief C): one pass over the FEC bulk individual-contributions file (research/primary/bulk-20261126/indiv26.zip, file dated 2026-11-22)
keeping every line filed by, or earmarked for, the five committees of this set (CMTE_ID or OTHER_ID), conduit memo lines included.
Writes tables/indiv26_five_committees.tsv (cached; rerun only if the zip changes). Run: nice python3 -I tools/indiv26_extract.py"""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import zipfile, csv, hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
Z = Path((_RC + '/research/primary/bulk-20261126/indiv26.zip'))
FIVE = {'C00462374', 'C00927939', 'C00570770', 'C00434191', 'C00494112'}
COLS = ['CMTE_ID', 'AMNDT_IND', 'RPT_TP', 'TRANSACTION_PGI', 'IMAGE_NUM', 'TRANSACTION_TP', 'ENTITY_TP', 'NAME', 'CITY', 'STATE', 'ZIP_CODE', 'EMPLOYER', 'OCCUPATION',
        'TRANSACTION_DT', 'TRANSACTION_AMT', 'OTHER_ID', 'TRAN_ID', 'FILE_NUM', 'MEMO_CD', 'MEMO_TEXT', 'SUB_ID']
out = []
with zipfile.ZipFile(Z) as z:
    for n in z.namelist():
        if not n.endswith('.txt'):
            continue
        with z.open(n) as f:
            for raw in f:
                if b'C004' not in raw and b'C005' not in raw and b'C009' not in raw:
                    continue
                x = raw.decode('latin-1').rstrip('\r\n').split('|')
                if len(x) >= 21 and (x[0] in FIVE or x[15] in FIVE):
                    out.append([n] + x[:21])
with open(HERE / 'tables/indiv26_five_committees.tsv', 'w', newline='') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(['bulk_member'] + COLS); w.writerows(out)
print(len(out), 'lines; zip', Z.stat().st_size, 'bytes')
