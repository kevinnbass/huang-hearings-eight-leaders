"""v10 (round 5): the corrected lobbyist measurement (L v2: gifts.tsv counted yes/no, bucket named/other/firmpac, gift_date by rule R199; by_member.tsv bases).
v9 (round 4 fix): both companies' lobbyists, by one rule, for Mast and Meeks, by script from the lobbyist measurement (L) and the reports themselves.
Run: python3 -I tools/lobbyists.py      (after build_tables.py and nvidia_side.py; read-only on L, the project's filings and the FEC pages fetched this round)
Writes tables/lobbyists.tsv (L's by_member rows for the two and for the eight), lobbyists_rows.tsv (L's gifts.tsv rows for the two, every status, with pointers),
lobbyists_firms.tsv (counted rows by member, company and firm), lobbyists_confirm.tsv (every counted line re-read on the committee's FEC report line and on
the lobbyist's own LD-203 item where L cites one), fec_rule.tsv (the small-gift sentence's parts, each found on a saved FEC/eCFR page), refreshes the
Nvidia and lobbyist columns of pair_summary.tsv, and appends pages/SOURCES.tsv rows (L's files and the filings cited, sha256; the FEC pages copied)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, glob, hashlib, json, re, shutil, html
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]; T = HERE / 'tables'; PG = HERE / 'pages'
M = HERE.parents[2]
L = M / 'special' / 'huang-hearings' / 'lobbyists-both-20261130'
FECP = Path('/tmp/claude-1000/-mnt-data-projects-anthropic-congress/d18de85a-4026-43ed-866b-9265eca7519f/scratchpad/fec_hfac')
MEM = ('mast', 'meeks')
def rd(p): return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def wr(name, rows, cols=None):
    cols = cols or list(rows[0])
    with open(T / name, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(rows)
SRC = []

def main():
    bm = {r['member']: r for r in rd(L / 'tables' / 'by_member.tsv')}
    rows = rd(L / 'tables' / 'gifts.tsv')
    # 1. by_member for the two, and the eight summed (the combined set's figure); a second sum from the rows must agree
    out = []
    for m in MEM: out.append(dict(bm[m], scope=m))
    eight = {k: f"{sum(float(r[k]) for r in bm.values()):.2f}" if k.endswith('_usd') else str(sum(int(r[k]) for r in bm.values()))
             for k in bm['mast'] if k not in ('member', 'name', 'coverage_end_by_committee')}
    eight['coverage_end_by_committee'] = 'see lobbyists-both-20261130/tables/coverage.tsv'
    out.append(dict(member='eight', name='the eight leaders', scope='eight', **eight))
    wr('lobbyists.tsv', out, ['scope'] + [k for k in out[0] if k != 'scope'])
    mine = [dict(r) for r in rows if r['member'] in MEM]
    wr('lobbyists_rows.tsv', mine)
    # v12 (L v3): the in-doubt lines of the two members (not counted; the sources card states them by amount and side, no names)
    idz = [dict(x) for x in rd(L / 'tables' / 'in_doubt.tsv') if x['member'] in MEM and x['decision'] == 'in doubt']
    wr('lobbyists_in_doubt.tsv', idz, list(rd(L / 'tables' / 'in_doubt.tsv')[0].keys()))
    for m in MEM:
        for side in ('anthropic', 'nvidia'):
            c = [r for r in mine if r['member'] == m and r['client_side'] == side and r['counted'] == 'yes']
            s = sum(float(r['amount']) for r in c)
            assert abs(s - float(bm[m][f'{side}_total_usd'])) < .01 and len(c) == int(bm[m][f'{side}_total_gifts']), (m, side, s)
            named = sum(float(r['amount']) for r in c if r['bucket'] == 'named')
            pac = sum(float(r['amount']) for r in c if r['bucket'] == 'firmpac')
            assert abs(named - float(bm[m][f'{side}_named_usd'])) < .01 and abs(pac - float(bm[m][f'{side}_firmpac_usd'])) < .01, (m, side)
            ld = sum(float(r['amount']) for r in c if r['on_lobbyist_report'] == 'yes')
            assert abs(ld - float(bm[m][f'{side}_lobbyist_reports_basis_usd'])) < .01, (m, side, ld)
            f24 = sum(float(r['amount']) for r in c if r['from_2024'] == 'yes'); f24l = sum(float(r['amount']) for r in c if r['from_2024'] == 'yes' and r['on_lobbyist_report'] == 'yes')
            assert abs(f24 - float(bm[m][f'{side}_from2024_total_usd'])) < .01 and abs(f24l - float(bm[m][f'{side}_from2024_lobbyist_reports_basis_usd'])) < .01, (m, side, f24, f24l)
            # v12 (L v3): lines in doubt (in_doubt.tsv: a name matching a lobbyist, no employer or another) are recorded, never counted; the sum must equal by_member
            dz = [x for x in rd(L / 'tables' / 'in_doubt.tsv') if x['member'] == m and x['side'] == side and x['decision'] == 'in doubt']
            assert abs(sum(float(x['amount']) for x in dz) - float(bm[m][f'{side}_in_doubt_usd'])) < .01, (m, side, 'in doubt')
    # 2. firms: counted rows by member, company and firm
    fr = {}
    for r in mine:
        if r['counted'] != 'yes': continue
        k = (r['member'], r['client_side'], r['firm']); f = fr.setdefault(k, dict(member=k[0], side=k[1], firm=k[2], gifts=0, usd=0.0, named_usd=0.0, other_usd=0.0,
                                                                                       firm_pac_usd=0.0, givers=set(), first='9999', last='0000', ld203_usd=0.0, doubt_usd=0.0))
        a = float(r['amount']); d = r['gift_date']   # v10: the date by rule R199 (L v2 gift_date)
        f['gifts'] += 1; f['usd'] += a; f['first'] = min(f['first'], d); f['last'] = max(f['last'], d)
        if r['bucket'] == 'firmpac': f['firm_pac_usd'] += a
        elif r['bucket'] == 'named': f['named_usd'] += a; f['givers'].add(r['giver'])
        else: f['other_usd'] += a; f['givers'].add(r['giver'])
        if r['on_lobbyist_report'] == 'yes': f['ld203_usd'] += a
    fo = []
    for k in sorted(fr, key=lambda k: (k[0], k[1], -fr[k]['usd'])):
        f = fr[k]; f['lobbyists'] = len(f['givers']); del f['givers']
        for x in ('usd', 'named_usd', 'other_usd', 'firm_pac_usd', 'ld203_usd', 'doubt_usd'): f[x] = f'{f[x]:.2f}'
        fo.append(f)
    wr('lobbyists_firms.tsv', fo)
    # the firms' registrations for the company (L roster.tsv: the client's effective date on the firm's filings, and any termination)
    ro = rd(L / 'tables' / 'roster.tsv'); fs = {(f['side'], f['firm']) for f in fo}
    reg = sorted({(r['side'], r['registrant'], r['registered_from'], r['registration_ended']) for r in ro if (r['side'], r['registrant']) in fs})
    wr('lobbyists_firm_reg.tsv', [dict(side=a, firm=b, registered_from=c, registration_ended=d, source='lobbyists-both-20261130/tables/roster.tsv') for a, b, c, d in reg])
    SRC.append(dict(file='(not copied) lobbyists-both-20261130/tables/roster.tsv', sha256=sha(L / 'tables' / 'roster.tsv'), copied_from=str(L / 'tables' / 'roster.tsv'),
                    url_or_note='the lobbyist measurement: firms registered for each company, lobbyists named by quarter; v9, cited by path'))
    # 3. every counted line re-read: the committee's FEC line (file and 1-based line as L cites them) and the lobbyist's LD-203 item
    ld = {}
    for fp in sorted(glob.glob(str(L / 'raw' / 'ld203' / '*.json'))):
        for r in json.load(open(fp))['results']: ld.setdefault(r['filing_uuid'], (fp, r))
    cf = []
    for r in mine:
        if r['counted'] != 'yes': continue
        fec_ok = ld_ok = ''
        m = re.match(r'file (\d+) line (\d+) .*?(C00\d{6})', r['fec_filing_and_line'])
        if m:
            fp = M / 'filings' / m.group(3) / f'{m.group(1)}.fec'
            if not fp.exists(): fp = L / 'fec' / 'files' / m.group(3) / f'{m.group(1)}.fec'   # v10: a 48-hour notice only L saved (file 2042448)
            line = fp.read_text(encoding='utf-8', errors='replace').split('\n')[int(m.group(2)) - 1]
            x = [v.strip('"') for v in line.split('\x1c')]
            amt_ok = any(re.fullmatch(r'\d+\.\d\d', v) and abs(float(v) - float(r['amount'])) < .01 for v in x[17:22])   # v10: a 48-hour notice (F65) carries the amount at field 17
            toks = [t for t in re.findall(r'[A-Z]{3,}', r['giver'].upper())] if 'organization report' not in r['giver'] else []   # surname as filed may be any of the giver's names (Brim / Mason)
            name_ok = any(re.search(r'\b' + t + r'\b', line.upper()) for t in toks) if toks else ('PAC' in line.upper() or 'BHFS' in line.upper() or 'BGR' in line.upper())
            date_ok = r['committee_date'].replace('-', '') in x
            fec_ok = 'yes' if (amt_ok and name_ok and date_ok) else 'NO'
            SRC.append(dict(file=f'(not copied) {fp.relative_to(M / "special" / "huang-hearings") if "lobbyists-both" in str(fp) else "filings/" + m.group(3) + "/" + m.group(1) + ".fec"}', sha256=sha(fp), copied_from=str(fp),
                            url_or_note='FEC electronic filing cited for a lobbyist\'s gift (lobbyists_rows.tsv); v9, cited by path'))
        if r['ld203_filing_uuid']:
            fp, rep = ld[r['ld203_filing_uuid']]
            hits = [it for it in rep.get('contribution_items') or [] if abs(float(it['amount']) - float(r['amount'])) < .01 and it['date'] == r['ld203_date']
                    and re.search(r['member'], (it.get('honoree_name') or '') + ' ' + (it.get('payee_name') or ''), re.I)]
            ld_ok = 'yes' if hits else 'NO'
            SRC.append(dict(file=f'(not copied) lobbyists-both-20261130/{Path(fp).relative_to(L)}', sha256=sha(fp), copied_from=fp,
                            url_or_note='LD-203 contribution reports as pulled from lda.gov by the lobbyist measurement; v9, cited by path'))
        cf.append(dict(member=r['member'], side=r['client_side'], giver=r['giver'], firm=r['firm'], amount=r['amount'], committee_date=r['committee_date'],
                       ld203_date=r['ld203_date'], fec_pointer=r['fec_filing_and_line'][:60], fec_line_confirmed=fec_ok or 'no FEC line (L: none on the committee\'s reports)',
                       ld203_item_confirmed=ld_ok or 'no LD-203 item (L: none filed or not yet due)'))
    assert all(c['fec_line_confirmed'] != 'NO' and c['ld203_item_confirmed'] != 'NO' for c in cf), [c for c in cf if 'NO' in (c['fec_line_confirmed'], c['ld203_item_confirmed'])]
    cf.sort(key=lambda c: (c['member'], -float(c['amount'])))
    wr('lobbyists_confirm.tsv', cf)
    # Keelen: the Aug. 4, 2025 line on Mast for Congress's report (file 1920222 line 1209), the day before Vogel's Nvidia registration
    kl = (M / 'filings' / 'C00632257' / '1920222.fec').read_text(encoding='utf-8', errors='replace').split('\n')[1208]
    assert 'KEELEN' in kl and '20250804' in kl and '1000.00' in kl
    # 4. the FEC's small-gift rule: each part of the sentence found on a saved page (copied here with sha256)
    pages = [('fec-help-cand-individual-contributions.html', 'help-candidates-and-committees_filing-reports_individual-contributions_.html',
              'https://www.fec.gov/help-candidates-and-committees/filing-reports/individual-contributions/'),
             ('fec-help-pac-earmarked-contributions.html', 'help-candidates-and-committees_filing-pac-reports_earmarked-contributions_.html',
              'https://www.fec.gov/help-candidates-and-committees/filing-pac-reports/earmarked-contributions/'),
             ('ecfr-11cfr104.3.html', 'ecfr-104-3.html', 'https://www.ecfr.gov/api/renderer/v1/content/enhanced/current/title-11?part=104&section=104.3 (the FEC\'s regulation, 11 CFR 104.3)')]
    for name, src, url in pages:
        dst = PG / name
        if not dst.exists(): shutil.copyfile(FECP / src, dst)
        SRC.append(dict(file=name, sha256=sha(dst), copied_from=str(FECP / src), url_or_note=f'{url}; fetched 2026-11-30 (hfac v9 round)'))
    def txt(n):
        t = (PG / n).read_text(encoding='utf-8', errors='replace'); t = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', t, flags=re.S | re.I)
        return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t)))
    parts = [('campaign committees: a giver is itemized once gifts exceed $200 in the election cycle', 'fec-help-cand-individual-contributions.html',
              'Aggregates over $200 when added to other contributions received from the same source during the election cycle'),
             ('itemized givers are listed with employer', 'fec-help-cand-individual-contributions.html', 'Employer (if from an individual)'),
             ('other committees (PACs, party committees): over $200 in a calendar year', 'ecfr-11cfr104.3.html',
              'whose contribution or contributions aggregate in excess of $200 per calendar year (or per election cycle in the case of an authorized committee)'),
             ('conduits list each earmarked gift they pass on, $200 or less included', 'fec-help-pac-earmarked-contributions.html',
              'The name and mailing address of each person making an earmarked contribution, including earmarked contributions of $200 or less'),
             ('conduits must give employer only above $200', 'fec-help-pac-earmarked-contributions.html',
              'The occupation and employer of each individual making an earmarked contribution exceeding $200')]
    fr_ = []
    for what, page, words in parts:
        fr_.append(dict(part=what, page=page, words=words, found='yes' if words in txt(page) else 'NO', sha256=sha(PG / page)))
    assert all(p['found'] == 'yes' for p in fr_), fr_
    wr('fec_rule.tsv', fr_)
    # 5. pair_summary.tsv: the Nvidia like-for-like figures and both companies' lobbyists (read by the combined set)
    ns = {r['member']: r for r in rd(T / 'nvidia_side.tsv')}; tp = rd(T / 'trade_pac_gifts.tsv')
    PS = T / 'pair_summary.tsv'; ps = rd(PS); hdr = list(ps[0].keys())
    new = ['nvidia_employer_usd', 'nvidia_employer_people', 'nvidia_employer_basis', 'nvpac_usd', 'trade_pacs_listing_nvidia_usd',
           'anthropic_lobbyists_usd', 'anthropic_lobbyists_named_usd', 'anthropic_lobbyists_ld203_usd', 'nvidia_lobbyists_usd', 'nvidia_lobbyists_named_usd',
           'nvidia_lobbyists_ld203_usd', 'nvidia_lobbyists_doubt_usd', 'anthropic_lobbyists_doubt_usd', 'lobbyists_basis',
           # v10: the v2 measurement's other bases and parts, so the combined set compares like with like
           'anthropic_lobbyists_gifts', 'anthropic_lobbyists_firmpac_usd', 'anthropic_lobbyists_from2024_usd', 'anthropic_lobbyists_from2024_ld203_usd',
           'nvidia_lobbyists_gifts', 'nvidia_lobbyists_other_usd', 'nvidia_lobbyists_firmpac_usd', 'nvidia_lobbyists_from2024_usd', 'nvidia_lobbyists_from2024_ld203_usd',
           'lobbyists_not_counted_before_registration_usd', 'lobbyists_coverage_end_by_committee', 'lobbyists_measurement_version']
    hdr = [h for h in hdr if h not in new] + new
    for r in ps:
        k = r['key']; b = bm[k]
        nb = [x for x in rows if x['member'] == k and x['counted'] == 'no' and x['reason'].startswith('not counted: dated before the firm')]
        r.update(nvidia_employer_usd=ns[k]['nvidia_usd'], nvidia_employer_people=ns[k]['nvidia_people'],
                 nvidia_employer_basis='people who list Nvidia as employer, counted by the Anthropic rule (nvidia-side-20261130 by_member.tsv), committees\' reports and conduits through Oct. 14, 2026',
                 nvpac_usd=ns[k]['nvpac_usd'], trade_pacs_listing_nvidia_usd=f"{sum(float(x['usd']) for x in tp if x['member'] == k):.2f}",
                 anthropic_lobbyists_usd=b['anthropic_total_usd'], anthropic_lobbyists_named_usd=b['anthropic_named_usd'], anthropic_lobbyists_ld203_usd=b['anthropic_lobbyist_reports_basis_usd'],
                 nvidia_lobbyists_usd=b['nvidia_total_usd'], nvidia_lobbyists_named_usd=b['nvidia_named_usd'], nvidia_lobbyists_ld203_usd=b['nvidia_lobbyist_reports_basis_usd'],
                 nvidia_lobbyists_doubt_usd=b['nvidia_in_doubt_usd'], anthropic_lobbyists_doubt_usd=b['anthropic_in_doubt_usd'],
                 lobbyists_basis='lobbyists and PACs of firms registered for the company on the gift\'s date (dated by rule R199), to the member\'s own committees; the lobbyists\' own reports (LD-203, Jan. 2023 to June 2026) and every committee report and 48-hour notice on file Nov. 30, 2026 (coverage by committee in lobbyists_coverage_end_by_committee); *_ld203_usd = by the lobbyists\' own reports alone; not added to the employer totals',
                 anthropic_lobbyists_gifts=b['anthropic_total_gifts'], anthropic_lobbyists_firmpac_usd=b['anthropic_firmpac_usd'],
                 anthropic_lobbyists_from2024_usd=b['anthropic_from2024_total_usd'], anthropic_lobbyists_from2024_ld203_usd=b['anthropic_from2024_lobbyist_reports_basis_usd'],
                 nvidia_lobbyists_gifts=b['nvidia_total_gifts'], nvidia_lobbyists_other_usd=b['nvidia_other_usd'], nvidia_lobbyists_firmpac_usd=b['nvidia_firmpac_usd'],
                 nvidia_lobbyists_from2024_usd=b['nvidia_from2024_total_usd'], nvidia_lobbyists_from2024_ld203_usd=b['nvidia_from2024_lobbyist_reports_basis_usd'],
                 lobbyists_not_counted_before_registration_usd=f"{sum(float(x['amount']) for x in nb):.2f}", lobbyists_coverage_end_by_committee=b['coverage_end_by_committee'],
                 lobbyists_measurement_version='lobbyists-both-20261130 v3')
    wr('pair_summary.tsv', ps, hdr)
    # 6. L's files cited, with sha256 (v10: the v2 files; the v1 summary and checks are no longer cited)
    for fn in ('READ_SUMMARY.txt', 'CHANGES_v2.tsv', 'CHANGES_v3.tsv', 'cards_affected.tsv', 'tables/by_member.tsv', 'tables/gifts.tsv', 'tables/in_doubt.tsv', 'tables/coverage.tsv', 'tools/checks2.py', 'raw/MANIFEST.tsv'):
        SRC.append(dict(file=f'(not copied) lobbyists-both-20261130/{fn}', sha256=sha(L / fn), copied_from=str(L / fn),
                        url_or_note='the lobbyist measurement v3 (both companies, one rule; v3 adds the hyphen-less surname match and the in-doubt lines); v12, cited by path'))
    sp = PG / 'SOURCES.tsv'; allrows = rd(sp)
    drop = {'(not copied) lobbyists-both-20261130/tools/checks.py'}
    new_by = {r['file']: r for r in SRC}
    kept = []
    for r in allrows:
        if r['file'] in drop: continue
        if r['file'] in new_by and r['file'].startswith('(not copied) lobbyists-both-20261130/') and r['sha256'] != new_by[r['file']]['sha256']: continue   # the v1 citation, replaced below
        kept.append(r)
    have = {r['file']: r for r in kept}; seen = set(); add = []
    for r in SRC:
        if r['file'] in have: assert have[r['file']]['sha256'] == r['sha256'], ('SOURCES sha256 changed', r['file'])
        elif r['file'] not in seen: add.append(r); seen.add(r['file'])
    with open(sp, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['file', 'sha256', 'copied_from', 'url_or_note'], delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(kept + add)
    for t in ('lobbyists.tsv', 'lobbyists_firms.tsv', 'lobbyists_confirm.tsv', 'fec_rule.tsv'):
        print('==', t); print(open(T / t).read()[:3000])

if __name__ == '__main__':
    main()
