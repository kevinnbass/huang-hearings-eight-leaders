"""Every number the hfac cards print, computed from tables/ (no number typed). compute() -> (facts dict, how dict); writes tables/facts.tsv.
Run: python3 -I tools/facts.py"""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, re
from datetime import date
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]; T = HERE / 'tables'
def rd(n): return list(csv.DictReader(open(T / n, newline=''), delimiter='\t'))
WIN = ('2026-04-29', '2026-05-11')          # Mast's spring 2026 gifts: first to last date of the run (read from gifts.tsv below, asserted)

def compute():
    F, H = {}, {}
    def put(k, v, how): F[k] = v; H[k] = how
    g = rd('gifts.tsv'); rk = {r['member']: r for r in rd('ranks.tsv')}; we = rd('where_ended.tsv'); giv = rd('givers.tsv')
    for m in ('mast', 'meeks'):
        gm = [x for x in g if x['member'] == m]
        put(f'{m}_usd', sum(float(x['usd']) for x in gm), f'sum gifts.tsv usd, member={m}')
        put(f'{m}_gifts', len(gm), f'rows gifts.tsv member={m}')
        put(f'{m}_people', len({x['person_key'] for x in gm}), f'distinct person_key gifts.tsv member={m}')
        put(f'{m}_rank', int(rk[m]['rank_counted']), 'ranks.tsv rank_counted')
        put(f'{m}_jfc_usd', sum(float(x['usd']) for x in gm if x['joint'] == '1'), 'gifts to his joint fundraising committee')
        put(f'{m}_first', min(x['date'] for x in gm), 'first gift date'); put(f'{m}_last', max(x['date'] for x in gm), 'last gift date')
        put(f'{m}_largest', max(float(x['usd']) for x in gm), 'largest gift')
        for r in we:
            if r['member'] == m:
                put(f"{m}_to_{ {'his campaign': 'campaign', 'his leadership PAC': 'lpac', 'party committee': 'party'}[r['recipient_kind']] }", float(r['usd']), f"where_ended.tsv {r['recipient']}")
        pac = [r for r in rd('anthropac.tsv') if r['member'] == m]
        assert len(pac) == 1
        put(f'{m}_pac', float(pac[0]['usd']), 'anthropac.tsv'); put(f'{m}_pac_date', pac[0]['date'], 'anthropac.tsv')
    # the House count is the denominator rankings.tsv prints
    n_house = {int(re.search(r'of all (\d+) House', r['printed_rank_text']).group(1)) for r in rk.values()}
    assert len(n_house) == 1; put('house_n', n_house.pop(), 'ranks.tsv printed_rank_text')
    put('pair_usd', F['mast_usd'] + F['meeks_usd'], 'sum of both'); put('pair_gifts', F['mast_gifts'] + F['meeks_gifts'], 'sum of both')
    put('pair_people', len({x['person_key'] for x in g}), 'distinct person_key over both')
    put('both_people', len({x['person_key'] for x in g if x['member'] == 'mast'} & {x['person_key'] for x in g if x['member'] == 'meeks'}), 'gave to both')
    for m in ('mast', 'meeks'):
        assert abs(sum(v for k, v in F.items() if k.startswith(f'{m}_to_')) - F[f'{m}_usd']) < 0.01, m
    # Mast's spring 2026 run
    gm = sorted([x for x in g if x['member'] == 'mast' and x['date'] >= '2026-01-01'], key=lambda x: x['date'])
    assert (gm[0]['date'], gm[-1]['date']) == WIN
    put('mast_win_usd', sum(float(x['usd']) for x in gm), f'Mast gifts {WIN[0]}..{WIN[1]}'); put('mast_win_gifts', len(gm), 'count')
    put('mast_win_people', len({x['person_key'] for x in gm}), 'people')
    put('mast_win_days', (date.fromisoformat(WIN[1]) - date.fromisoformat(WIN[0])).days + 1, 'days, both ends counted')
    put('mast_may4_usd', sum(float(x['usd']) for x in g if x['member'] == 'mast' and x['date'] == '2026-05-04'), 'Mast gifts dated 2026-05-04')
    put('mast_may4_gifts', sum(1 for x in g if x['member'] == 'mast' and x['date'] == '2026-05-04'), 'count')
    put('mast_before_win_usd', F['mast_usd'] - F['mast_win_usd'], 'Mast gifts before the run')
    # Meeks's two months
    for k, pre in (('meeks_oct_usd', '2025-10'), ('meeks_jun_usd', '2026-06')):
        put(k, sum(float(x['usd']) for x in g if x['member'] == 'meeks' and x['date'].startswith(pre)), f'Meeks gifts dated {pre}')
    put('meeks_oct_gifts', sum(1 for x in g if x['member'] == 'meeks' and x['date'].startswith('2025-10')), 'count')
    put('meeks_jun_gifts', sum(1 for x in g if x['member'] == 'meeks' and x['date'].startswith('2026-06')), 'count')
    assert abs(F['meeks_oct_usd'] + F['meeks_jun_usd'] - F['meeks_usd']) < 0.01
    # the roundtable and the first gift
    lm = {r['n']: r for r in rd('landmarks.tsv')}
    first = min(F['mast_first'], F['meeks_first'])
    put('pair_first', first, 'first gift to either')
    put('roundtable_days', (date.fromisoformat(first) - date.fromisoformat(lm['1']['date'])).days, 'days from the Amodei roundtable to the first gift')
    # givers to the other leaders
    put('givers_other_n', sum(1 for r in giv if int(r['other_leaders_n']) > 0), 'givers.tsv other_leaders_n > 0')
    put('ziegler_leaders', int(next(r for r in giv if r['person_key'] == 'ZIEGLER,DANIEL')['other_leaders_n']) + 2, 'Ziegler: other leaders + Mast + Meeks')
    for r in giv:
        for part in filter(None, r['other_leaders_detail'].split(';')):
            m, usd, _ = part.split(':'); F.setdefault(f'other_to_{m}', 0.0); F[f'other_to_{m}'] += float(usd); H[f'other_to_{m}'] = 'givers.tsv other_leaders_detail'
    # bills and reports
    br = {(r['bill'], r['side']): r for r in rd('bill_reports.tsv')}
    for b in ('H.R. 6875', 'H.R. 3447', 'H.R. 8170', 'H.R. 2683', 'H.R. 6879'):
        c = b.replace('H.R. ', 'hr')
        for s in ('anthropic', 'nvidia'):
            put(f'{c}_{s}', int(br[(b, s)]['reports']), 'bill_reports.tsv'); put(f'{c}_{s}_inhouse', int(br[(b, s)]['in_house']), 'bill_reports.tsv')
            put(f'{c}_{s}_outside', int(br[(b, s)]['outside']), 'bill_reports.tsv')
    for s in ('anthropic', 'nvidia'):
        u = set()
        for b in ('H.R. 6875', 'H.R. 3447', 'H.R. 8170'):
            u |= set(br[(b, s)]['uuids'].split())
        put(f'three_{s}', len(u), 'distinct reports naming any of H.R. 6875, 3447, 8170')
    put('approved_n', len(rd('committee_votes.tsv')), 'committee_votes.tsv rows')
    put('approved_named_n', sum(1 for b in ('H.R. 6875', 'H.R. 3447', 'H.R. 8170', 'H.R. 2683') if int(br[(b, 'anthropic')]['reports']) > 0), 'approved bills Anthropic reports name')
    for r in rd('committee_votes.tsv'): put(f"{r['code']}_vote", r['vote'].replace('-', '–'), 'committee_votes.tsv'); put(f"{r['code']}_date", r['date'], 'committee_votes.tsv')
    # posts
    pp = rd('posts_huang.tsv')
    for m in ('mast', 'meeks'):
        put(f'{m}_posts_huang', sum(1 for r in pp if r['member'] == m and r['counted'] == 'yes'), 'posts_huang.tsv counted=yes')
    sp = {r['bioguide']: r for r in rd('posts_span.tsv')}
    put('posts_first', min(r['first'] for r in sp.values()), 'posts_span.tsv'); put('posts_last', max(r['last'] for r in sp.values()), 'posts_span.tsv')
    put('landmarks_n', len(lm), 'landmarks.tsv rows')
    put('hr6875_report_dates_n', len(rd('hr6875_report_dates.tsv')), 'hr6875_report_dates.tsv rows')
    ad = rd('pfa_ad_mast.tsv')[0]
    put('ad_start', ad['start'], 'pfa_ad_mast.tsv'); put('ad_end', ad['end'], 'pfa_ad_mast.tsv'); put('ad_days', int(ad['days']), 'pfa_ad_mast.tsv (Google count)')
    put('ad_min', float(ad['spend_min_usd']), 'pfa_ad_mast.tsv'); put('ad_max', float(ad['spend_max_usd']), 'pfa_ad_mast.tsv'); put('ad_zips', int(ad['zip_codes_n']), 'pfa_ad_mast.tsv')
    # v5 (cross-check X20): Public First Action's TV time in Mast's market, from the stations' FCC files (pfa_tv_mast.tsv)
    tv = rd('pfa_tv_mast.tsv'); od = [r for r in tv if r['kind'] == 'order']; iv = [r for r in tv if r['kind'] == 'invoice']
    put('tv_stations_n', len({r['station'] for r in od}), 'pfa_tv_mast.tsv stations with an order')
    put('tv_ordered_n', sum(int(r['spots']) for r in od), 'pfa_tv_mast.tsv orders, spots'); put('tv_ordered_usd', sum(float(r['gross_usd']) for r in od), 'orders, gross')
    put('tv_aired_n', sum(int(r['spots']) for r in iv), 'pfa_tv_mast.tsv invoices, spot lines'); put('tv_aired_usd', sum(float(r['gross_usd']) for r in iv), 'invoices, gross')
    ad_days = sorted(x.split()[0] for r in iv for x in r['aired_station_time'].split('; '))
    put('tv_first_air', ad_days[0], 'earliest invoice airing'); put('tv_last_air', ad_days[-1], 'latest invoice airing')
    # v6 (re-read of card 6): Google's zip codes against the Census district table; Public First Action's stated and listed count
    zc = rd('pfa_ad_zips_cd.tsv'); assert len(zc) == F['ad_zips']
    put('ad_zips_in', sum(1 for r in zc if r['in_fl21'] == 'yes'), 'pfa_ad_zips_cd.tsv in_fl21=yes'); put('ad_zips_whole', sum(1 for r in zc if r['wholly_fl21'] == 'yes'), 'pfa_ad_zips_cd.tsv wholly_fl21=yes')
    pl = rd('pfa_release_list.tsv')
    put('pfa_stated_n', int(pl[0]['stated_n']), 'pfa_release_list.tsv stated_n (the release says 12)'); put('pfa_listed_n', len(pl), 'pfa_release_list.tsv rows (names listed)')
    assert any(r['name'] == 'Brian Mast' for r in pl)
    rc = rd('reconcile_repo.tsv')
    put('repo_mast_usd', float(rc[0]['usd']), 'reconcile_repo.tsv repository'); put('repo_mast_people', int(rc[0]['people_or_person']), 'reconcile_repo.tsv')
    only = [r for r in rc if r['basis'] == 'line in this set only']
    put('swap_lines', len(only), 'lines in this set only'); put('swap_usd', sum(float(r['usd']) for r in only), 'their dollars')
    assert abs(F['repo_mast_usd'] + F['swap_usd'] - F['mast_usd']) < 0.01
    wm = rd('window_members.tsv')
    assert wm[0]['member'] == 'mast' and abs(float(wm[0]['usd']) - F['mast_win_usd']) < .01
    put('win_members_n', len(wm), 'window_members.tsv rows'); put('win_next_usd', float(wm[1]['usd']), 'window_members.tsv second row')
    put('win_next_name', wm[1]['name'], 'window_members.tsv second row')
    fd = rd('anthropac_first_day.tsv'); cz = rd('anthropac_dates_census.tsv')[0]
    put('pac_first_date', cz['first_date'], 'anthropac_dates_census.tsv'); put('pac_first_n', len(fd), 'anthropac_first_day.tsv rows')
    put('pac_first_names', ', '.join(r['name'] for r in fd), 'anthropac_first_day.tsv names')
    assert F['pac_first_date'] == F['meeks_pac_date']
    # v4: Anthropic counts by the companion rule (bill_reports_companion.tsv); these are the counts card 4 prints
    bc = {r['bill']: r for r in rd('bill_reports_companion.tsv')}; u = set()
    for b, r in bc.items():
        c = b.replace('H.R. ', 'hr')
        put(f'{c}_a_either', int(r['either']), 'bill_reports_companion.tsv either'); put(f'{c}_a_inhouse', int(r['either_in_house']), 'companion rule, in-house')
        put(f'{c}_a_outside', int(r['either_outside']), 'companion rule, outside'); put(f'{c}_a_componly', int(r['companion_only']), 'reports naming only the companion')
        if b in ('H.R. 6875', 'H.R. 3447', 'H.R. 8170'): u |= set(r['uuids_own'].split()) | set(r['uuids_companion_only'].split())
    put('three_a_either', len(u), 'distinct reports naming any of the three or its companion')
    put('approved_named_n', sum(1 for b in ('H.R. 6875', 'H.R. 3447', 'H.R. 8170', 'H.R. 2683') if int(bc[b]['either']) > 0), 'approved bills named, companion rule')
    # v7 (reader round 3): the House comparison for Mast's 13 days; AnthroPAC's June 29 report; the NRCC's memo line; Nvidia lines and reports
    wh = rd('window_house.tsv'); assert wh[0]['member'] == 'mast' and all(float(r['usd']) < float(wh[0]['usd']) for r in wh[1:])
    put('win_house_n', len(wh), 'window_house.tsv rows (House members with gifts dated in the 13 days)')
    put('win_house_next_usd', float(wh[1]['usd']), 'window_house.tsv second row'); put('win_house_next_name', wh[1]['name'], 'window_house.tsv second row')
    jn = rd('anthropac_jun29.tsv'); mem = [r for r in jn if r['kind'] == 'member']; oth = [r for r in jn if r['kind'] != 'member']
    assert len(mem) == F['pac_first_n']
    put('pac_jun29_n', len(jn), 'anthropac_jun29.tsv rows (the PAC\'s report, gifts dated June 29, 2026)'); put('pac_jun29_members', len(mem), 'kind=member')
    put('pac_jun29_other', len(oth), 'kind=other committee')
    nr = rd('nrcc_memo_mast.tsv'); assert len(nr) == 1 and abs(float(nr[0]['usd']) - F['mast_to_party']) < .01
    put('nrcc_memo_usd', float(nr[0]['usd']), 'nrcc_memo_mast.tsv (FEC file 2000696 memo line)')
    ng = rd('nvidia_gifts_check.tsv'); assert sum(int(r['lines_naming_anthropic']) for r in ng) > 0      # the scan can see a hit
    put('nvidia_lines', sum(int(r['lines_naming_nvidia']) for r in ng), 'nvidia_gifts_check.tsv'); put('six_committees_n', len(ng), 'nvidia_gifts_check.tsv rows')
    nb = {r['bill']: r for r in rd('nvidia_bill_reports.tsv')}
    for b, r in nb.items():
        c = b.replace('H.R. ', 'hr'); put(f'{c}_n_either', int(r['either']), 'nvidia_bill_reports.tsv either')
    appr = ('H.R. 6875', 'H.R. 3447', 'H.R. 8170', 'H.R. 2683')
    put('three_n_either', len(set().union(*(set(nb[b]['uuids'].split()) for b in appr[:3]))), 'distinct Nvidia reports naming any of the first three or its companion')
    put('nv_approved_named_n', sum(1 for b in appr if int(nb[b]['either']) > 0), 'approved bills Nvidia reports name')
    put('both_approved_named_n', sum(1 for b in appr if int(nb[b]['either']) > 0 and F[b.replace('H.R. ', 'hr') + '_a_either'] > 0), 'approved bills both companies\' reports name')
    # v11 (B1, chip-bills-gap-20261130): the committee approved seven chip-export bills (committee_approved_chip_bills.tsv); the three added (April 22, 2026)
    # are named in no report of either company (the measurement's family counts, companions included). The headline counts are recomputed over all seven.
    cab = rd('committee_approved_chip_bills.tsv'); assert [r['bill'] for r in cab[:4]] == list(appr)
    for r in cab[4:]:
        c = r['bill'].replace('H.R. ', 'hr')
        put(f'{c}_a_either', int(r['anthropic_reports']), 'committee_approved_chip_bills.tsv anthropic_reports (chip-bills-gap family count)')
        put(f'{c}_n_either', int(r['nvidia_reports']), 'committee_approved_chip_bills.tsv nvidia_reports (chip-bills-gap family count)')
    cd = lambda b: b.replace('H.R. ', 'hr')
    put('approved_all_n', len(cab), 'committee_approved_chip_bills.tsv rows (chip-export bills the committee approved)')
    put('approved_added_n', len(cab) - len(appr), 'rows added in v11 (B1)')
    assert len({r['date'] for r in cab[4:]}) == 1; put('approved_added_date', cab[4]['date'], 'committee_approved_chip_bills.tsv date of the added rows')
    put('approved_named_n', sum(1 for r in cab if F[cd(r['bill']) + '_a_either'] > 0), 'approved bills (all seven) Anthropic reports name, companion rule')
    put('nv_approved_named_n', sum(1 for r in cab if F[cd(r['bill']) + '_n_either'] > 0), 'approved bills (all seven) Nvidia reports name')
    put('both_approved_named_n', sum(1 for r in cab if F[cd(r['bill']) + '_n_either'] > 0 and F[cd(r['bill']) + '_a_either'] > 0), 'approved bills (all seven) both companies\' reports name')
    # v8 (round "Nvidia's side"): people who list Nvidia as their employer, Nvidia's PAC, the trade groups' PACs (tools/nvidia_side.py tables)
    ns = {r['member']: r for r in rd('nvidia_side.tsv')}
    for m in ('mast', 'meeks'):
        assert abs(float(ns[m]['anthropic_control_usd']) - F[f'{m}_usd']) < .01      # N's code reproduces this set's Anthropic figure
        put(f'nv_{m}_usd', float(ns[m]['nvidia_usd']), 'nvidia_side.tsv nvidia_usd (N by_member.tsv)'); put(f'nv_{m}_people', int(ns[m]['nvidia_people']), 'nvidia_side.tsv')
    cv = rd('conduit_reports.tsv'); thr = max(r['cov_through'] for r in cv)
    assert {r['conduit'] for r in cv if r['cov_through'] == thr} == {'ActBlue', 'WinRed'}
    put('conduit_through', f'{thr[:4]}-{thr[4:6]}-{thr[6:]}', 'conduit_reports.tsv: latest coverage date, both conduits')
    nv = rd('nvpac.tsv')[0]
    put('nvpac_form1', nv['form1_date'], 'nvpac.tsv form1_date (FEC file 2009877)'); put('nvpac_through', nv['report_through'], 'nvpac.tsv report_through (FEC file 2022059)')
    put('nvpac_gifts', int(nv['gifts_to_candidates_or_committees']), 'nvpac.tsv Schedule B gift lines')
    tp = rd('trade_pac_gifts.tsv')
    def tps(pac, m): return [r for r in tp if r['pac'] == pac and r['member'] == m]
    put('sia_mast_usd', sum(float(r['usd']) for r in tps('sia', 'mast')), 'trade_pac_gifts.tsv sia mast'); put('sia_mast_n', len(tps('sia', 'mast')), 'count')
    put('sia_mast_d1', tps('sia', 'mast')[0]['date_sent'], 'trade_pac_gifts.tsv'); put('sia_mast_d2', tps('sia', 'mast')[1]['date_sent'], 'trade_pac_gifts.tsv')
    put('sia_meeks_usd', sum(float(r['usd']) for r in tps('sia', 'meeks')), 'trade_pac_gifts.tsv sia meeks'); put('sia_meeks_n', len(tps('sia', 'meeks')), 'count')
    put('sia_meeks_date', tps('sia', 'meeks')[0]['date_sent'], 'trade_pac_gifts.tsv'); put('sia_meeks_receipt', tps('sia', 'meeks')[0]['receipt_date'], 'trade_pac_gifts.tsv receipt_date')
    put('iti_mast_usd', sum(float(r['usd']) for r in tps('iti', 'mast')), 'trade_pac_gifts.tsv iti mast'); put('iti_mast_date', tps('iti', 'mast')[0]['date_sent'], 'trade_pac_gifts.tsv')
    tg = {r['group']: r for r in rd('trade_groups.tsv')}
    put('technet_gifts', int(tg['technet']['gifts_to_mast']) + int(tg['technet']['gifts_to_meeks']), 'trade_groups.tsv technet')
    assert tg['sia']['lists_nvidia'] == tg['iti']['lists_nvidia'] == tg['technet']['lists_nvidia'] == tg['technet']['lists_anthropic'] == 'yes'
    put('lists_saved', tg['sia']['list_saved'], 'trade_groups.tsv list_saved')
    # v10 (round 5): both companies' lobbyists from the corrected measurement (L v2), every basis it gives (tools/lobbyists.py tables)
    def rd_l(n): return list(csv.DictReader(open(T.parents[1] / 'lobbyists-both-20261130' / 'tables' / n, newline='', encoding='utf-8'), delimiter='\t'))
    lb = {r['scope']: r for r in rd('lobbyists.tsv')}; lr = rd('lobbyists_rows.tsv')
    BASES = {'total': 'total', 'named': 'named', 'other': 'other', 'firmpac': 'firmpac', 'ld203': 'lobbyist_reports_basis', 'committee': 'committee_reports_only',
             'f24': 'from2024_total', 'f24ld203': 'from2024_lobbyist_reports_basis', 'withcomm': 'with_committee_reports'}
    for m in ('mast', 'meeks'):
        for sd, s2 in (('anthropic', 'a'), ('nvidia', 'n')):
            b = lb[m]
            for k, col in BASES.items():
                put(f'lob_{m}_{s2}_{k}', float(b[f'{sd}_{col}_usd']), f'lobbyists.tsv {m} {sd}_{col}_usd')
            put(f'lob_{m}_{s2}_gifts', int(b[f'{sd}_total_gifts']), f'lobbyists.tsv {m} {sd}_total_gifts')
            put(f'lob_{m}_{s2}_min', min(F[f'lob_{m}_{s2}_{k}'] for k in ('total', 'ld203', 'f24', 'f24ld203', 'withcomm')), 'the smallest of the measurement\'s bases (own reports alone; with the committees\' reports; from 2023 or 2024)')
            c = [r for r in lr if r['member'] == m and r['client_side'] == sd and r['counted'] == 'yes' and r['bucket'] != 'firmpac']
            put(f'lob_{m}_{s2}_people', len({r['giver'] for r in c}), 'distinct lobbyists counted (firm PACs apart)')
            put(f'lob_{m}_{s2}_named_people', len({r['giver'] for r in c if r['bucket'] == 'named'}), 'distinct lobbyists named for the company that quarter')
    # the headline floor: the largest multiple of $500 below both members' Nvidia-side sums on every basis
    lo = min(F['lob_mast_n_min'], F['lob_meeks_n_min']); fl = float(int(lo // 500) * 500)
    if fl == lo: fl -= 500
    put('lob_nv_floor', fl, 'largest multiple of 500 below the smaller Nvidia-side sum on every basis (by_member.tsv)')
    assert F['lob_mast_n_min'] > F['lob_nv_floor'] and F['lob_meeks_n_min'] > F['lob_nv_floor']
    put('lob_people_all', sum(F[f'lob_{m}_{s}_people'] for m in ('mast', 'meeks') for s in ('a', 'n')), 'lobbyists counted for either company, both members')
    put('lob_named_all', sum(F[f'lob_{m}_{s}_named_people'] for m in ('mast', 'meeks') for s in ('a', 'n')), 'of them, named for that company')
    nb = [r for r in lr if r['counted'] == 'no' and r['reason'].startswith('not counted: dated before the firm')]
    assert len(nb) == 1 and nb[0]['member'] == 'mast'
    put('lob_before_reg_usd', float(nb[0]['amount']), 'lobbyists_rows.tsv: the one gift dated before its firm\'s registration (by the committee\'s date, rule R199), not counted')
    # coverage of the committees' reports and notices (L coverage.tsv, the same reading period for every lobbyist figure and every "nothing")
    cov = [r for r in rd_l('coverage.tsv') if r['member'] in ('mast', 'meeks')]
    for m in ('mast', 'meeks'):
        cm = [r for r in cov if r['member'] == m]
        put(f'cov_{m}_rep_min', min(r['report_coverage_end'] for r in cm), 'L coverage.tsv: earliest report coverage end of the member\'s committees')
        put(f'cov_{m}_rep_max', max(r['report_coverage_end'] for r in cm), 'L coverage.tsv: latest report coverage end')
        put(f'cov_{m}_notice', max(r['last_notice_line_date'] for r in cm if r['last_notice_line_date'] not in ('', '-')), 'L coverage.tsv: last 48-hour notice line date')
    # v10 (item C): counted gifts whose conduit and committee lines give different employers (tools/employer_sources.py; R10/R36 applied to both companies)
    es = [r for r in rd('employer_sources.tsv') if r['side'] == 'anthropic' and r['sources_differ'] == 'yes']
    gifts_d = {}
    for r in es: gifts_d.setdefault((r['member'], r['giver'], r['date'], r['conduit_pointers']), []).append(r)
    assert len(gifts_d) == 1, gifts_d.keys()
    (m_, g_, d_, cp_), rs = next(iter(gifts_d.items()))
    put('empdiff_gifts', len(gifts_d), 'employer_sources.tsv: counted gifts (one conduit earmark each) whose sources differ')
    put('empdiff_usd', sum(float(r['usd']) for r in rs), 'employer_sources.tsv: the committee lines of that gift')
    put('empdiff_date', d_, 'employer_sources.tsv date'); put('empdiff_conduit_emp', rs[0]['conduit_employers'], 'employer_sources.tsv conduit_employers')
    put('empdiff_member', m_, 'employer_sources.tsv member'); put('empdiff_giver', g_, 'employer_sources.tsv giver')
    # v11 (B3, R201; r6 read_s 4, read_n): the gift is two lines on the campaign's report (one $7,000 line on ActBlue's); the card says "two gift lines"
    put('empdiff_lines', len(rs), 'employer_sources.tsv: committee lines of that gift'); assert len({r['usd'] for r in rs}) == 1
    put('empdiff_line_usd', float(rs[0]['usd']), 'employer_sources.tsv: each committee line')
    lc = rd('lobbyists_confirm.tsv'); put('lob_confirm_n', len(lc), 'lobbyists_confirm.tsv rows (every counted line re-read)')
    # v12 (L v3): lines to the two members whose name matches a lobbyist but give no employer (in doubt, not counted); by side, amounts only
    dz = rd('lobbyists_in_doubt.tsv'); assert all(x['member'] == 'mast' for x in dz)
    put('doubt_n', len(dz), 'lobbyists_in_doubt.tsv rows (Mast only)')
    for sd in ('nvidia', 'anthropic'):
        xs = [x for x in dz if x['side'] == sd]; assert len(xs) == 1
        put(f'doubt_{sd}_usd', float(xs[0]['amount']), f'lobbyists_in_doubt.tsv side={sd}')
    # card 7: the July 28, 2025 letter and the first gift, as two dated facts
    put('meeks_letter_date', rd('quotes.tsv')[7]['date'], 'quotes.tsv row 7 date (Meeks-Krishnamoorthi letter)')
    return F, H

if __name__ == '__main__':
    F, H = compute()
    with open(T / 'facts.tsv', 'w', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(['key', 'value', 'how'])
        for k in F: w.writerow([k, F[k], H[k]])
    for k in F: print(k, F[k])
