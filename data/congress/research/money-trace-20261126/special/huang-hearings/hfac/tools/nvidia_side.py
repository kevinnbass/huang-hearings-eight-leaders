"""v8 (round "Nvidia's side"): the Nvidia figures this set prints, by script from the nvidia-side measurement (N) and the filings themselves.
Run: python3 -I tools/nvidia_side.py      (after build_tables.py; read-only on N, the repository and the project)
Writes tables/nvidia_side.tsv (one row per member: N's counts, Nvidia and the Anthropic control), nvidia_side_rows.tsv (N's rows for Mast and Meeks,
with their pointers), conduit_reports.tsv (ActBlue's and WinRed's report versions in force, from the e-filing index), trade_pac_gifts.tsv (each PAC gift:
the PAC's own Schedule B line, re-read here from the copy in pages/, and the campaign's Schedule A receipt), trade_groups.tsv (member lists),
nvpac.tsv (Nvidia's PAC: Form 1 and its one report, Schedule B lines by kind), letter_image_read.tsv (the Nov. 12 letter's quoted words read against
the scan's image), and appends pages/SOURCES.tsv rows (copies and N's files, sha256)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, hashlib, shutil, zipfile
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]; T = HERE / 'tables'; PG = HERE / 'pages'
M = HERE.parents[2]                                   # research/money-trace-20261126
N = M / 'special' / 'huang-hearings' / 'nvidia-side-20261130'
REPO = Path(_RCH)
BULK = M / 'fec-efile-bulk'
MEM = ('mast', 'meeks')
CAMPAIGN = {'mast': 'C00632257', 'meeks': 'C00430991'}
OWN = {'mast': 'C00632257 C00583161 C00583153'.split(), 'meeks': 'C00430991 C00833319 C00377143'.split()}
PACS = {'C00613521': ('sia', 'Semiconductor Industry Association'), 'C00419036': ('iti', 'Information Technology Industry Council (ITI)'),
        'C00328369': ('technet', 'TechNet'), 'C00960070': ('nvpac', 'NVIDIA Corporation Employees Federal PAC')}
def rd(p): return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def wr(name, rows, cols=None):
    cols = cols or list(rows[0])
    with open(T / name, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(rows)
def fec_lines(p): return [l.rstrip('\r').split('\x1c') for l in Path(p).read_text(encoding='latin-1').split('\n') if l.strip()]
def q(s): return s.strip().strip('"')

SRC = []                                              # rows to add to pages/SOURCES.tsv
def copy(src, name, note):
    dst = PG / name
    if not dst.exists(): shutil.copyfile(src, dst)
    assert sha(dst) == sha(src), name
    SRC.append(dict(file=name, sha256=sha(dst), copied_from=str(src), url_or_note=note))

def main():
    # 1. N's counts for the two members, and its Anthropic control against this set's own totals
    bm = {r['member']: r for r in rd(N / 'tables' / 'by_member.tsv')}
    ctl = {r['member']: r for r in rd(N / 'tables' / 'control_anthropic.tsv')}
    cr = rd(N / 'tables' / 'committees_read.tsv')
    g = rd(T / 'gifts.tsv')
    rows = []
    for m in MEM:
        b, c = bm[m], ctl[m]
        mine = sum(float(x['usd']) for x in g if x['member'] == m)
        comm = [r for r in cr if r['member'] == m]
        assert sorted(r['committee_id'] for r in comm) == sorted(OWN[m]), m
        rows.append(dict(member=m, nvidia_usd=b['nvidia_counted_usd'], nvidia_people=b['nvidia_people'], nvidia_gifts=b['nvidia_gifts'],
                         nvidia_from_committee_reports_usd=b['nvidia_from_committee_reports_usd'], nvidia_conduit_only_usd=b['nvidia_conduit_only_usd'],
                         nvidia_notice_only_usd=b['nvidia_notice_only_usd'], nvidia_2020_2024_usd=b['nvidia_2020_2024_usd'], nvpac_usd=b['nvpac_usd'],
                         trade_pacs_listing_nvidia_usd=b['trade_pacs_listing_nvidia_usd'], committees_read=len(comm),
                         reports_read=sum(int(r['reports']) for r in comm), committee_reports_cover_to=min(r['covers_to'] for r in comm),
                         committee_reports_cover_to_max=max(r['covers_to'] for r in comm),
                         anthropic_control_usd=c['recomputed_usd'], anthropic_this_set_usd=f'{mine:.2f}', anthropic_control_result=c['result'],
                         source='nvidia-side-20261130/tables/by_member.tsv; control_anthropic.tsv; committees_read.tsv'))
        assert abs(float(c['recomputed_usd']) - mine) < .01, (m, c['recomputed_usd'], mine)
    wr('nvidia_side.tsv', rows)
    nr = [dict(r, n_table='gifts_nvidia.tsv') for r in rd(N / 'tables' / 'gifts_nvidia.tsv') if r['member'] in MEM]
    wr('nvidia_side_rows.tsv', nr)

    # 2. the conduits' report versions in force (ActBlue, WinRed), from the e-filing index: the "through" date the card prints
    pick = {}
    for r in rd(BULK / 'index.tsv'):
        if r['filer_id'] in ('C00401224', 'C00694323') and r['base_form'] == 'F3X' and r['cov_through'] >= '20250101':
            k = (r['filer_id'], r['cov_from'], r['cov_through'])
            if k not in pick or int(r['file_number']) > int(pick[k]['file_number']): pick[k] = r
    cv = [dict(conduit={'C00401224': 'ActBlue', 'C00694323': 'WinRed'}[k[0]], cov_from=k[1], cov_through=k[2], file_number=v['file_number'])
          for k, v in sorted(pick.items()) if k[1] >= '20250101']
    wr('conduit_reports.tsv', cv)

    # 3. trade-group and Nvidia PAC gifts: the PAC's own line (copy in pages/, re-read) and the campaign's receipt
    pg = rd(N / 'tables' / 'pac_gifts.tsv'); out = []
    idx = {r['file_number']: r for r in rd(BULK / 'index.tsv') if r['filer_id'] in PACS}
    for r in pg:
        if r['member'] not in MEM: continue
        key = PACS[r['pac_id']][0]
        src = REPO / 'data' / 'money' / 'raw' / 'fec' / 'efile' / r['pac_id'] / f"{r['filing']}.fec"
        name = f"fec-{key}pac-{r['filing']}.fec"
        copy(src, name, f"FEC electronic filing {r['filing']}: {PACS[r['pac_id']][1]} PAC ({r['pac_id']}), Schedule B; copy from the three-chairmen repository; v8, read only")
        # the same filing as N read it (the daily e-filing archive), byte for byte
        ix = idx[r['filing']]
        with zipfile.ZipFile(BULK / f"{ix['day']}.zip") as z: zb = z.read(ix['member'])
        same = hashlib.sha256(zb).hexdigest() == sha(PG / name)
        ln = [x for x in fec_lines(PG / name) if len(x) > 2 and x[2] == r['tran']]
        assert len(ln) == 1, (name, r['tran']); x = ln[0]
        d = x[19]; assert x[0] == 'SB23' and x[24] in OWN[r['member']], (name, x[24])
        # the campaign committee's receipt (Schedule A, line 11C), in the campaign's own filings on file
        rec = []
        for f in sorted((M / 'filings' / CAMPAIGN[r['member']]).glob('*.fec')):
            for y in fec_lines(f):
                if y[0].upper().startswith('SA11C') and r['pac_id'] in y and abs(float(q(y[20]) or 0) - float(x[20])) < .01:
                    rec.append((f.name[:-4], q(y[19]), q(y[20])))
        out.append(dict(pac=key, pac_id=r['pac_id'], member=r['member'], to_committee=x[6], date_sent=f'{d[:4]}-{d[4:6]}-{d[6:]}', usd=f'{float(x[20]):.2f}',
                        line=x[0], tran=x[2], pac_filing=r['filing'], pac_file=name, pac_file_equals_archive_copy='yes' if same else 'no',
                        receipt_files=';'.join(a for a, _, _ in rec), receipt_date=';'.join(f'{b[:4]}-{b[4:6]}-{b[6:]}' for _, b, _ in rec),
                        n_row='nvidia-side-20261130/tables/pac_gifts.tsv'))
    out.sort(key=lambda r: (r['member'], r['date_sent']))
    wr('trade_pac_gifts.tsv', out)
    for m in MEM:
        for f in {o['receipt_files'] for o in out if o['member'] == m}:
            for fn in filter(None, f.split(';')):
                copy(M / 'filings' / CAMPAIGN[m] / f'{fn}.fec', f'fec-{m}-campaign-{fn}.fec', f"FEC electronic filing {fn}: {m.title()}'s campaign committee ({CAMPAIGN[m]}), receipts from the trade groups' PACs; v8, read only")
    # the reports of each PAC read (N), with coverage: a gift to neither member is a statement over these reports
    rr = rd(N / 'tables' / 'pac_reports_read.tsv'); tg = []
    for pid, (key, nm) in PACS.items():
        mine = [r for r in rr if r['pac_id'] == pid]
        lst = REPO / 'sources' / 'trade-groups' / f'{key}-members.txt'
        names = lst.read_text(encoding='utf-8').splitlines() if lst.exists() else []
        if lst.exists(): copy(lst, f'{key}-members.txt', f'{nm} member list as saved Nov. 14, 2026 (names read from the saved page by script); copy from the three-chairmen repository; v8, read only')
        tg.append(dict(group=key, name=nm, pac_id=pid, reports_read=len(mine), first_from=min((r['cov_from'] for r in mine), default=''),
                       last_through=max((r['cov_through'] for r in mine), default=''), sb_lines_nonmemo=sum(int(r['sb_lines_nonmemo']) for r in mine),
                       gifts_to_mast=sum(1 for o in out if o['pac_id'] == pid and o['member'] == 'mast'), gifts_to_meeks=sum(1 for o in out if o['pac_id'] == pid and o['member'] == 'meeks'),
                       lists_nvidia='yes' if 'NVIDIA' in names else ('' if not names else 'no'), lists_anthropic='yes' if 'Anthropic' in names else ('' if not names else 'no'),
                       list_saved=next((l.split(': ', 1)[1][:10] for l in names if l.startswith('FETCHED:')), ''), list_file=f'{key}-members.txt' if names else ''))
    wr('trade_groups.tsv', tg)

    # 4. Nvidia's PAC: its Form 1 and its one report
    f1 = N / 'nvpac' / '2009877.fec'; f3 = N / 'nvpac' / '2022059.fec'
    copy(f1, 'fec-nvpac-2009877.fec', 'FEC electronic filing 2009877: NVIDIA Corporation Employees Federal PAC (C00960070), statement of organization (Form 1); copy from nvidia-side-20261130/nvpac; v8, read only')
    copy(f3, 'fec-nvpac-2022059.fec', 'FEC electronic filing 2022059: NVIDIA Corporation Employees Federal PAC (C00960070), quarterly report Q3 2026; copy from nvidia-side-20261130/nvpac; v8, read only')
    a = fec_lines(PG / 'fec-nvpac-2009877.fec')[1]; b = fec_lines(PG / 'fec-nvpac-2022059.fec')
    kinds = {}
    for y in b[2:]: kinds[y[0][:6]] = kinds.get(y[0][:6], 0) + 1
    later = [r['file_number'] for r in rd(BULK / 'index.tsv') if r['filer_id'] == 'C00960070']
    wr('nvpac.tsv', [dict(committee_id=a[1], name=a[3], connected_org=next(v for v in a if v.startswith('NVIDIA Corporation') and v != a[3]),
                          form1_date=f'{a[14][:4]}-{a[14][4:6]}-{a[14][6:]}', form1_signed=f'{a[20][:4]}-{a[20][4:6]}-{a[20][6:]}', report_file='2022059', report_from=f'{b[1][13][:4]}-{b[1][13][4:6]}-{b[1][13][6:]}',
                          report_through=f'{b[1][14][:4]}-{b[1][14][4:6]}-{b[1][14][6:]}',
                          sb_lines_by_kind='; '.join(f'{k} {v}' for k, v in sorted(kinds.items()) if k.startswith('SB')),
                          gifts_to_candidates_or_committees=sum(v for k, v in kinds.items() if k.startswith(('SB23', 'SB22', 'SB24', 'SB25', 'SB26', 'SB27', 'SB28', 'SB29'))),
                          filings_in_index=';'.join(later), index_through=max(r['day'] for r in rd(BULK / 'index.tsv')))])

    # 5. the Nov. 12 letter's quoted words, read against the scanned image (page 1 rendered at 110 dpi and read by eye in this round)
    ocr = (PG / 'hfac-letter-huang-20261112.ocr.txt').read_text(encoding='utf-8', errors='replace')
    li = []
    for words, where in (('appear for a closed-door, transcribed interview on December 1, 2026', 'paragraph 1, lines 2-3'),
                         ('or a subpoena will be issued', 'paragraph 3, line 2 ("by 8 p.m. EST on November 13, 2026, or a subpoena will be issued.")')):
        li.append(dict(words=words, page=1, where_on_image=where, read_against_image='yes, 2026-11-30, hfac v8 round (pdftoppm -r 110, page viewed whole)',
                       in_ocr_text='yes' if ' '.join(words.split()) in ' '.join(ocr.split()) else 'no', file='hfac-letter-huang-20261112.pdf'))
    wr('letter_image_read.tsv', li)

    # 6. N's files this set cites, with sha256 (not copied)
    for fn in ('READ_SUMMARY.txt', 'CHECKS.txt', 'tables/by_member.tsv', 'tables/control_anthropic.tsv', 'tables/committees_read.tsv', 'tables/gifts_nvidia.tsv',
               'tables/pac_gifts.tsv', 'tables/pac_reports_read.tsv'):
        SRC.append(dict(file=f'(not copied) nvidia-side-20261130/{fn}', sha256=sha(N / fn), copied_from=str(N / fn),
                        url_or_note='the nvidia-side measurement (Nvidia-employer gifts by the Anthropic rule; PACs); v8, cited by path'))
    sp = PG / 'SOURCES.tsv'; have = {r['file']: r for r in rd(sp)}
    add = [r for r in SRC if r['file'] not in have]
    for r in SRC:
        if r['file'] in have: assert have[r['file']]['sha256'] == r['sha256'], ('SOURCES sha256 changed', r['file'])
    if add:
        with open(sp, 'a', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=['file', 'sha256', 'copied_from', 'url_or_note'], delimiter='\t', lineterminator='\n'); w.writerows(add)
    for t in ('nvidia_side.tsv', 'trade_pac_gifts.tsv', 'trade_groups.tsv', 'nvpac.tsv', 'conduit_reports.tsv', 'letter_image_read.tsv'):
        print('==', t); print(open(T / t).read())

if __name__ == '__main__':
    main()
