"""v9 (brief r5 C): employer source rule, both companies, all years printed.
For every counted gift of this set that two sources report (an online giving platform's line, ActBlue or WinRed, and the receiving committee's own line),
compare the employer each files. Project rule (rulings R10, R36, R58 in research/money-trace-20261126/rulings.tsv): a gift counts when EITHER the
conduit's line or the committee's own line files the company (same name, day and amount = the same gift); where the two differ the card says what both show.
Applied the same way to Anthropic and Nvidia.
Run: python3 -I tools/employer_sources.py   (reads tables/, the project's FEC bulk extract donor_full/indiv26_donor_lines.tsv, and the lake through lake-psql
for 2020-2024; writes tables/employer_source_pairs.tsv and tables/employer_source_summary.tsv)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, re, subprocess
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent
T = HERE / 'tables'
M = Path((_RC + '/research/money-trace-20261126'))
csv.field_size_limit(10 ** 9)


def rd(p):
    return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))


def key(name):
    s, _, f = name.upper().partition(',')
    return re.sub(r'[^A-Z]', '', s) + ',' + (re.sub(r'[^A-Z ]', '', f).split() or [''])[0]


def company(e):
    e = (e or '').upper()
    return 'ANTHROPIC' if 'ANTHROP' in e else ('NVIDIA' if re.search(r'NVID|NIVIDIA|NVIDA', e) else (re.sub(r'[^A-Z ]', '', e).strip() or '(none)'))


pairs, unpaired = [], []


def add(side, year, member, gift, c_emp, k_emp, c_src, k_src):
    pairs.append({'side': side, 'years': year, 'member': member, 'gift': gift, 'committee_employer': c_emp, 'conduit_employer': k_emp,
                  'same_company': 'yes' if company(c_emp) == company(k_emp) else 'NO', 'same_text': 'yes' if c_emp.strip().upper() == k_emp.strip().upper() else 'no',
                  'committee_line': c_src, 'conduit_line': k_src})


# A. Anthropic 2026: the nine's lines on the Victory Fund report against WinRed's lines earmarked for the fund; Markov's WinRed gift to the NRSC (card 4)
ind = rd(M / 'donor_full/indiv26_donor_lines.tsv')
wr = {}
for x in ind:
    if x['cmte_id'] == 'C00694323' and x['transaction_tp'] == '24T':
        wr.setdefault((x['other_id'], key(x['name']), x['date'], str(int(float(x['amount'])))), []).append(x)
for g in rd(T / 'gifts.tsv'):
    k = ('C00776526', key(f"{g['surname']}, {g['first']}"), g['date'], str(int(float(g['usd']))))
    hit = wr.get(k) or [x for kk, v in wr.items() for x in v if kk[0] == k[0] and kk[2:] == k[2:] and kk[1].split(',')[1] == k[1].split(',')[1]
                         and (k[1].split(',')[0] in kk[1].split(',')[0] or kk[1].split(',')[0] in k[1].split(',')[0])]   # a hyphenated surname filed joined (EdwardsAppell / APPELL)
    if hit:
        add('anthropic', '2026', 'scott', f"{g['first'].title()} {g['surname'].title()} {g['date']} ${float(g['usd']):,.0f}", g['employer_as_filed'], hit[0]['employer'],
            f"FEC {g['filing'].split()[0]} {g['tran_id']}", f"WinRed FEC {hit[0]['file_num']} {hit[0]['tran_id']} (bulk indiv26)")
    else:
        unpaired.append(('anthropic', 'scott', g['surname'], g['date'], g['earmarked_via'] or 'not earmarked'))
for g in rd(T / 'nrsc_direct.tsv'):
    if g['how_filed'] == 'through WinRed':
        sur, first = g['giver'].split()[-1], g['giver'].split()[0]
        hit = wr.get(('C00027466', key(f'{sur}, {first}'), g['nrsc_date'], str(int(float(g['usd'])))))
        assert hit, g
        add('anthropic', '2026', 'nrsc (card 4)', f"{g['giver']} {g['nrsc_date']} ${float(g['usd']):,.0f}", g['employer_as_filed'], hit[0]['employer'],
            f"NRSC FEC {g['nrsc_file']} {g['tran_id']}", f"WinRed FEC {hit[0]['file_num']} {hit[0]['tran_id']} (bulk indiv26)")

# B. Nvidia 2026: Warren's committee lines against ActBlue's lines for the same gift (the measurement keeps both; the conduit's as 'memo not counted');
# conduit-only gifts (ActBlue to Warren 48, WinRed to Scott 3) have no committee line to compare: the measurement found none of the same name, day and amount.
nv = rd(T / 'nvidia_side_gifts.tsv')
twin = {(key(x['giver']), x['date'], x['amount']): x for x in nv if x['kind'] == 'memo not counted'}
nv_cmte_only26 = 0
for x in nv:
    if x['kind'] == 'counted':
        t = twin.get((key(x['giver']), x['date'], x['amount']))
        if not t:   # v10: a gift given straight to the campaign (no conduit line); allowed only for the first-filed lines of spelling-v2
            assert 'first-filed rule' in x['note'], x
            nv_cmte_only26 += 1
            continue
        add('nvidia', '2026', x['member'], f"{x['giver'].title()} {x['date']} ${float(x['amount']):,.2f}", x['employer'], t['employer'],
            f"FEC {x['filing']} {x['tran']}", f"ActBlue FEC {t['filing']} {t['tran']}")
nv_conduit_only = sum(1 for x in nv if x['kind'] == 'counted (conduit)')

# C. Nvidia 2020-2024: Warren's committee lines against ActBlue lines in the FEC bulk tables (lake) of the same name, day and amount; Scott's WinRed line against
# his campaign's lines. One query.
e = rd(T / 'nvidia_side_2020_2024.tsv')
vals = []
for x in e:
    if x['kind'].startswith('memo') or 'refund' in x['kind']:   # v10: a refund row is not a gift
        continue
    d = x['date']
    other = 'C00401224' if x['committee_id'] == 'C00500843' else x['earmarked_for']
    target = x['committee_id'] if x['committee_id'] != 'C00694323' else 'C00694323'
    want_cmte = 'C00401224' if x['committee_id'] == 'C00500843' else x['earmarked_for']
    want_other = x['committee_id'] if x['committee_id'] == 'C00500843' else ''
    vals.append((x['cycle_table'], want_cmte, want_other, x['giver'].upper().split(',')[0].strip().replace("'", "''"), d[5:7] + d[8:10] + d[:4], x['amount'], x))
sql = []
for i, (cy, cm, ot, sur, dt, amt, _) in enumerate(vals):
    sql.append(f"select {i} as i, cmte_id, name_, employer, other_id, transaction_tp, file_num, tran_id from lake.fec_individual_contributions_{cy} "
               f"where cmte_id='{cm}' and transaction_dt='{dt}' and transaction_amt::numeric={float(amt)} and lower(name_) like '{sur.lower()},%'" + (f" and other_id='{ot}'" if ot else ''))
import hashlib
q = ' union all '.join(sql)
cache = T / 'employer_source_lake_2020_2024.txt'   # the lake's answer, kept with the query's fingerprint (canon cpu-efficiency: no rerun of an unchanged query)
fp_ = hashlib.sha256(q.encode()).hexdigest()
if cache.exists() and cache.read_text(encoding='utf-8').split('\n', 1)[0] == fp_:
    out = cache.read_text(encoding='utf-8').split('\n', 1)[1]
else:
    out = subprocess.run(['lake-psql', '-At', '-F', '\t', '-c', q], capture_output=True, text=True, check=True).stdout
    cache.write_text(fp_ + '\n' + out, encoding='utf-8')
hits = {}
for ln in out.strip().split('\n'):
    if ln:
        i, cm, nm, emp, ot, tp, fn, tr = ln.split('\t')
        hits.setdefault(int(i), []).append((nm, emp, ot, tp, fn, tr))
c_only = 0
for i, (cy, cm, ot, sur, dt, amt, x) in enumerate(vals):
    h = [r for r in hits.get(i, []) if key(r[0]) == key(x['giver'])]
    if not h:
        c_only += 1
        continue
    if x['committee_id'] == 'C00500843':
        add('nvidia', '2020-2024', 'warren', f"{x['giver'].title()} {x['date']} ${float(amt):,.0f}", x['employer'], h[0][1],
            f"FEC {x['file_num']} {x['tran_id']}", f"ActBlue FEC {h[0][4]} {h[0][5]} (lake {cy})")
    else:
        add('nvidia', '2020-2024', 'scott', f"{x['giver'].title()} {x['date']} ${float(amt):,.0f}", h[0][1], x['employer'],
            f"FEC {h[0][4]} {h[0][5]} (lake {cy})", f"WinRed FEC {x['file_num']} {x['tran_id']}")

# controls: the pair finder finds the known twins; the comparison flags a planted difference
n_an = sum(1 for p in pairs if p['side'] == 'anthropic' and p['member'] == 'scott')
earm = sum(1 for g in rd(T / 'gifts.tsv') if g['earmarked_via'])
assert n_an == earm == 7, (n_an, earm)
memo_2020 = sum(1 for x in e if x['kind'].startswith('memo'))
found_2020 = sum(1 for p in pairs if p['years'] == '2020-2024' and p['member'] == 'warren')
assert found_2020 >= memo_2020, (found_2020, memo_2020)
assert company('Google LLC') != company('ANTHROPIC PBC') and company('Anthropic') == company('ANTHROPIC PBC') and company('NVIDIA CORPORATION') == company('Nvidia')
cols = ['side', 'years', 'member', 'gift', 'committee_employer', 'conduit_employer', 'same_company', 'same_text', 'committee_line', 'conduit_line']
with open(T / 'employer_source_pairs.tsv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=cols, delimiter='\t', lineterminator='\n')
    w.writeheader()
    w.writerows(pairs)
summ = []
for side in ('anthropic', 'nvidia'):
    pp = [p for p in pairs if p['side'] == side]
    summ.append({'side': side, 'gifts_in_both_sources': len(pp), 'employer_differs_company': sum(p['same_company'] == 'NO' for p in pp),
                 'employer_differs_text_only': sum(p['same_company'] == 'yes' and p['same_text'] == 'no' for p in pp),
                 'one_source_only': (len(unpaired) if side == 'anthropic' else nv_conduit_only + c_only + nv_cmte_only26),
                 'rule': 'R10/R36/R58: either source filing the company counts; where they differ the card says what both show',
                 'control': f'pair finder finds the 7 WinRed-earmarked lines of the nine and >= the {memo_2020} ActBlue twins the measurement marked; a planted Google/Anthropic pair is flagged'})
with open(T / 'employer_source_summary.tsv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(summ[0].keys()), delimiter='\t', lineterminator='\n')
    w.writeheader()
    w.writerows(summ)
for s_ in summ:
    print(s_)
print('unpaired anthropic:', unpaired, '; nvidia 2020-24 committee-only:', c_only, 'of', len(vals))
