"""Tables for the China-committee pair set (Moolenaar, chair; Khanna, ranking member). Every number the cards print comes from here.
Reads (never writes) the money trace's tables; writes only tables/ in this folder. Run: python3 -I tools/build_tables.py
Inputs (read-only): M/rankings.tsv, M/donor_gifts.tsv, M/donors.tsv, M/bills/companion_counts.tsv, M/bills/anthropic_report_bills.tsv,
M/bills/member_named_bills.tsv, M/bills/member_subject_bills.tsv, /home/kevin/nvidia/research/lobbying_filings.csv,
research/posts-study-20261126/posts_all.tsv, pages/ (copied saved pages), tables/lake_bill_titles.tsv (lake.congress_bills, one query),
lane bill XMLs for bills after the lake's last date, tables/nvidia.tsv (tools/nvidia_compare.py)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, collections, datetime as dt, re, sys
import xml.etree.ElementTree as ET
from pathlib import Path
csv.field_size_limit(10 ** 9)
HERE = Path(__file__).resolve().parents[1]
M = HERE.parents[2]
ROOT = M.parents[1]
T = HERE / 'tables'
P = HERE / 'pages'
KEYS = ['moolenaar', 'khanna']
BIO = {'moolenaar': 'M001194', 'khanna': 'K000389'}
NAME = {'moolenaar': 'John Moolenaar', 'khanna': 'Ro Khanna'}
SURNAME = {'moolenaar': 'Moolenaar', 'khanna': 'Khanna'}
COMMITTEE = 'House Select Committee on the Strategic Competition between the United States and the Chinese Communist Party'
CODE = 'HSZS'


def rd(p, delim='\t'):
    return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter=delim))


def wr(name, rows, cols=None):
    cols = cols or list(rows[0])
    with open(T / name, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, cols, delimiter='\t', extrasaction='raise')
        w.writeheader(); w.writerows(rows)


def posts_from_yaml():
    """Chair / ranking member from the saved congress-legislators committee-membership YAML (block HSZS)."""
    t = (P / 'cl-committee-membership-current.html').read_text()
    i = t.index(CODE + ':')
    blk = t[i:t.index('\n', t.index('\n- name:', i) + 1) + 2000]
    out = {}
    for m in re.finditer(r'- name: (.+)\n  party: (\w+)\n  rank: (\d+)\n(?:  title: (.+)\n)?  bioguide: (\w+)', blk):
        out[m.group(5)] = (m.group(1), m.group(2), int(m.group(3)), m.group(4) or '')
    return out


def gifts():
    g = [r for r in rd(M / 'donor_gifts.tsv') if r['member_key'] in KEYS]
    rows = []
    for r in sorted(g, key=lambda r: (r['member_key'], r['date'], int(r['seq']))):
        rows.append({'member_key': r['member_key'], 'gift_id': r['gift_id'], 'date': r['date'], 'usd': f"{float(r['usd']):.2f}",
                     'person_key': r['person_key'], 'name_as_filed': r['name_as_filed'], 'employer_as_filed': r['employer_as_filed'],
                     'occupation_as_filed': r['occupation_as_filed'], 'committee': r['committee'], 'committee_id': r['committee_id'],
                     'kind': r['kind'], 'basis': r['basis_direct_joint'], 'extra_kind': r['extra_kind'], 'pointer_source': r['pointer_source'],
                     'filing_file': r['filing_file'], 'filing_line_no': r['filing_line_no'], 'filing_tran': r['filing_tran'],
                     'filing_path': r['filing_path'], 'pack_row_id': r['pack_row_id'], 'via_id': r['via_id']})
    return rows


def bill_xml(p):
    b = ET.parse(p).getroot().find('bill')
    off = ''
    for it in b.findall('titles/item'):
        if it.findtext('titleType', '').startswith('Official Title as Introduced'):
            off = it.findtext('title')
    cos = {c.findtext('bioguideId'): (c.findtext('sponsorshipDate'), c.findtext('isOriginalCosponsor'), c.findtext('sponsorshipWithdrawnDate') or '')
           for c in b.findall('cosponsors/item')}
    return {'introduced': b.findtext('introducedDate'), 'title': b.findtext('title'), 'official': off,
            'sponsor': b.findtext('sponsors/item/bioguideId'), 'sponsor_name': b.findtext('sponsors/item/fullName'), 'cos': cos,
            'n_cosponsors': len(cos)}


def main():
    ok = True
    # --- members, posts, money, rank
    yam = posts_from_yaml()
    rk_all = rd(M / 'rankings.tsv')
    rk = {r['key']: r for r in rk_all if r['key'] in KEYS}
    # v6 (R200): the rank is the counted basis's own rank (rank_counted). printed_rank is what the project's member cards printed when
    # last built (read back from them), and goes stale after a counting-rule change (Khanna: printed #17, counted #11). Tie text recomputed.
    house = [r for r in rk_all if r['chamber'] == 'H' and not r['is_candidate']]
    for k in KEYS:
        mine = float(rk[k]['counted'])
        r_c = 1 + sum(1 for r in house if float(r['counted']) > mine + 0.005)
        tied = sum(1 for r in house if abs(float(r['counted']) - mine) < 0.005) > 1
        if r_c != int(rk[k]['rank_counted']):
            print('FAIL rank_counted recomputed', k, r_c, rk[k]['rank_counted']); ok = False
        rk[k] = dict(rk[k], rank_v6=str(r_c), rank_text_v6=f'#{r_c}{" (tied)" if tied else ""} of all {len(house)} House members')
        if rk[k]['printed_rank'] == rk[k]['rank_counted'] and rk[k]['printed_rank_text'] != rk[k]['rank_text_v6']:
            print('FAIL rank text differs from the printed one where the rank agrees', k); ok = False
    G = gifts()
    wr('gifts.tsv', G)
    donors = {r['person_key']: r for r in rd(M / 'donors.tsv')}
    # member-only donor rank (members serving; candidates' sets out) from the same counted lines
    mo = collections.Counter()
    for r in rd(M / 'donor_gifts.tsv'):
        if not r['is_candidate']:
            mo[r['person_key']] += float(r['usd'])
    mo_rank = {k: 1 + sum(1 for w in mo.values() if w > v + 0.005) for k, v in mo.items()}   # competition rank: ties share a rank
    # --- givers
    gv = collections.defaultdict(lambda: {k: 0.0 for k in KEYS})
    gn = collections.defaultdict(lambda: {k: 0 for k in KEYS})
    for g in G:
        gv[g['person_key']][g['member_key']] += float(g['usd'])
        gn[g['person_key']][g['member_key']] += 1
    givers = []
    for pk in gv:
        lines = [g for g in G if g['person_key'] == pk]
        names = sorted({g['name_as_filed'] for g in lines})
        occs = sorted({g['occupation_as_filed'] for g in lines})
        emps = sorted({g['employer_as_filed'] for g in lines})
        d = donors.get(pk, {})
        givers.append({'person_key': pk, 'names_as_filed': ' | '.join(names), 'employers_as_filed': ' | '.join(emps),
                       'occupations_as_filed': ' | '.join(occs), 'usd_moolenaar': f"{gv[pk]['moolenaar']:.2f}", 'usd_khanna': f"{gv[pk]['khanna']:.2f}",
                       'gifts_moolenaar': gn[pk]['moolenaar'], 'gifts_khanna': gn[pk]['khanna'],
                       'usd_pair': f"{gv[pk]['moolenaar'] + gv[pk]['khanna']:.2f}", 'both': 'yes' if all(gv[pk][k] > 0 for k in KEYS) else 'no',
                       'donor_rank_all_sets': d.get('rank_dollars', ''), 'donor_usd_all_sets': d.get('dollars', ''),
                       'donor_members_all_sets': d.get('members', ''), 'donor_rank_members_only': mo_rank.get(pk, ''),
                       'donor_usd_members_only': f"{mo.get(pk, 0):.2f}"})
    givers.sort(key=lambda r: (-float(r['usd_pair']), r['person_key']))
    wr('givers.tsv', givers)
    # --- per member summary (pair_summary.tsv is completed after bills and posts)
    summ = {}
    for k in KEYS:
        gs = [g for g in G if g['member_key'] == k]
        tot = round(sum(float(g['usd']) for g in gs), 2)
        if abs(tot - float(rk[k]['counted'])) > 0.005:
            print('FAIL counted', k, tot, rk[k]['counted']); ok = False
        if len(gs) != int(rk[k]['gifts']) or len({g['person_key'] for g in gs}) != int(rk[k]['people']):
            print('FAIL gifts/people', k); ok = False
        nm, party, rank_in, title = yam[BIO[k]]
        big = max(gs, key=lambda g: float(g['usd']))
        comm = sorted({g['committee'] for g in gs})
        summ[k] = {'key': k, 'bioguide': BIO[k], 'name': NAME[k], 'party': 'R' if party == 'majority' else 'D', 'state': 'MI' if k == 'moolenaar' else 'CA',
                   'committee': COMMITTEE, 'committee_code': CODE, 'post': title, 'counted_usd': f'{tot:.2f}',
                   'rank': rk[k]['rank_v6'], 'rank_text': rk[k]['rank_text_v6'], 'givers': len({g['person_key'] for g in gs}),
                   'gifts': len(gs), 'first_date': min(g['date'] for g in gs), 'last_date': max(g['date'] for g in gs),
                   'largest_gift_usd': f"{float(big['usd']):.2f}", 'own_upto_usd': rk[k]['own_upto'], 'placement': rk[k]['placement'],
                   'committees_receiving': ' | '.join(comm), 'anthropac_usd': '0.00', 'anthropic_lobbyists_usd': '0.00'}
        if rk[k]['own_upto'] != rk[k]['counted']:
            print('NOTE up-to differs', k)
    # --- bills
    cc = {(r['member_key'], r['bill']): r for r in rd(M / 'bills/companion_counts.tsv') if r['member_key'] in KEYS}
    arb = rd(M / 'bills/anthropic_report_bills.tsv')
    named = [r for r in rd(M / 'bills/member_named_bills.tsv') if r['key'] in KEYS]
    nv_f = rd(Path((_RNV + '/research/lobbying_filings.csv')), ',')
    rel = (P / 'chinaselect-20261112-second-request.txt').read_text()
    m = re.search(r'must immediately pass the (.+?) in the NDAA', rel)
    in_release = [x.strip() for x in re.split(r',\s*(?:and\s+)?|\s+and\s+', m.group(1))] if m else []
    if len(in_release) != 4:
        print('FAIL release bills', in_release); ok = False
    BILLS = ['hr6875', 'hr3447', 'hr8170', 'hr2683', 'hr5885', 'hr9340']
    brows = []
    for code in BILLS:
        x = bill_xml(P / f'BILLSTATUS-119{code}.xml')
        num = 'H.R. ' + code[2:]
        roles = {}
        for k in KEYS:
            if x['sponsor'] == BIO[k]:
                roles[k] = ('sponsor', x['introduced'], '')
            elif BIO[k] in x['cos']:
                d0, orig, wd = x['cos'][BIO[k]]
                roles[k] = ('original cosponsor' if orig == 'True' else 'cosponsor', d0, wd)
            else:
                roles[k] = ('', '', '')
        own = sorted({r['uuid'] for r in arb if r['code'] == code})
        own_in = sorted({r['uuid'] for r in arb if r['code'] == code and r['in_house'] == '1'})
        posted = sorted({r['posted'] for r in arb if r['code'] == code})
        qs = sorted({f"{r['year']} {r['quarter']}" for r in arb if r['code'] == code})
        c = next((cc[(k, num)] for k in KEYS if (k, num) in cc), None)
        either = int(c['a_either']) if c else len(own)
        comp_only = int(c['a_companion_only']) if c else 0
        if c and int(c['a_own']) != len(own):
            print('FAIL own count vs companion_counts', num, c['a_own'], len(own)); ok = False
        nv_own = sorted({r['uuid'] for r in nv_f if r['side'] == 'nvidia' and r['current'] == 'yes' and re.search(r'(^|;\s*)H\.R\.\s*' + code[2:] + r'(\s*;|$)', r['bills'])})
        if c and int(c['n_own']) != len(nv_own):
            print('FAIL nvidia own count', num, c['n_own'], len(nv_own)); ok = False
        short = re.sub(r' of 20\d\d$', '', x['title'])
        brows.append({'code': code, 'bill': num, 'short_title': short, 'title': x['title'], 'official_title': x['official'], 'introduced': x['introduced'],
                      'sponsor': x['sponsor_name'], 'cosponsors_n': x['n_cosponsors'],
                      'role_moolenaar': roles['moolenaar'][0], 'role_date_moolenaar': roles['moolenaar'][1],
                      'role_khanna': roles['khanna'][0], 'role_date_khanna': roles['khanna'][1],
                      'in_nov12_release': 'yes' if any(short.lower() == s.lower() for s in in_release) else 'no',
                      'anthropic_reports_own': len(own), 'anthropic_in_house_own': len(own_in), 'anthropic_outside_own': len(own) - len(own_in),
                      'anthropic_reports_companion_only': comp_only, 'anthropic_reports_either': either,
                      'companion': c['companion'] if c else '', 'anthropic_quarters_own': ' | '.join(qs), 'anthropic_first_posted': posted[0] if posted else '',
                      'anthropic_last_posted': posted[-1] if posted else '', 'anthropic_uuids_own': ' '.join(own),
                      'nvidia_reports_own': len(nv_own), 'nvidia_uuids_own': ' '.join(nv_own)})
    if sum(b['in_nov12_release'] == 'yes' for b in brows) != 4:
        print('FAIL release match', in_release); ok = False
    # control: the member_named_bills table (bills a report names, by member) holds exactly the bills here with reports
    for k in KEYS:
        nb = {r['code'] for r in named if r['key'] == k}
        mine = {b['code'] for b in brows if b[f'role_{k}'] and b['anthropic_reports_own'] > 0}
        if nb != mine:
            print('FAIL named bills', k, nb, mine); ok = False
    # the GAIN AI Act is also named without a bill number (as S.Amdt. 3505 or by name): the published three-chairmen repo's family count
    fam = {r['key']: r for r in rd(P / 'repo-lobbying_family_reports.csv', ',')}
    for b in brows:
        b['anthropic_family_extra'] = b['nvidia_family_extra'] = 0
        b['family_extra_uuids_anthropic'] = b['family_extra_uuids_nvidia'] = ''
        if b['code'] == 'hr5885':
            fa, fn = fam['anthropic:GAIN AI Act'], fam['nvidia:GAIN AI Act']
            # repo v4 columns (re-saved 2026-11-29): by_own_number, by_senate_companion_number, by_senate_amendment, by_name_only, uuids
            num_a = set(b['anthropic_uuids_own'].split()) | set(cc[('moolenaar', 'H.R. 5885')]['a_uuids_companion_only'].split())
            num_n = set(b['nvidia_uuids_own'].split())
            if int(fa['by_own_number']) + int(fa['by_senate_companion_number']) != len(num_a) or not num_a <= set(fa['uuids'].split()):
                print('FAIL GAIN by-number set differs from companion_counts'); ok = False
            ua = sorted(set(fa['uuids'].split()) - num_a)
            un = sorted(set(fn['uuids'].split()) - num_n)
            if len(ua) != int(fa['by_senate_amendment']) + int(fa['by_name_only']) or len(un) != int(fn['by_senate_amendment']) + int(fn['by_name_only']):
                print('FAIL GAIN extras'); ok = False
            b['anthropic_family_extra'], b['nvidia_family_extra'] = len(ua), len(un)
            b['family_extra_uuids_anthropic'], b['family_extra_uuids_nvidia'] = ' '.join(ua), ' '.join(un)
            # v6: one basis for the columns (a report naming the bill's number or its other-chamber version, each report once); the reports
            # naming the act WITHOUT a number are listed apart, each read from its saved LD-2 page (Anthropic side) or the nvidia project's
            # filings table (Nvidia side; no page saved here): registrant, client, year, the quarter box checked, the words naming the act
            gnn = []
            QP = {'Q1': ('Jan.', 'March'), 'Q2': ('April', 'June'), 'Q3': ('July', 'Sept.'), 'Q4': ('Oct.', 'Dec.')}
            for u in ua:
                pg = sorted(P.glob(f'lda-{u[:8]}*.html'))
                if len(pg) != 1:
                    print('FAIL no saved LD-2 page for', u); ok = False; continue
                raw = pg[0].read_text(errors='replace')
                txt = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', raw)).replace('​', '')
                reg = re.search(r'Self Employed Individual (.+?) 2\. Address', txt).group(1).strip()
                cli = re.search(r'instrumentality (.+?) 6\. House ID', txt).group(1).strip()
                yr = re.search(r'8\. Year (\d{4})', txt).group(1)
                qs = re.findall(r'(Q[1-4]) \(\d+/\d+ - \d+/\d+\)\s*<input type="checkbox" disabled( checked)?>', re.sub(r'\s+', ' ', raw))
                qc = [q for q, c in qs if c]
                if len(qs) != 4 or len(qc) != 1:
                    print('FAIL quarter box', u, qs); ok = False; continue
                segs = [re.sub(r'\s+', ' ', s).replace('​', '').strip() for s in re.split(r'<br>|<[^>]+>', raw)]
                gs_ = sorted({s.split(';')[0].strip() for s in segs if re.search(r'\bGAIN\b', s)})
                passage = gs_[0] if len(gs_) == 1 else ''
                how = 'Senate amendment 3505 to S. 2296' if 'S.Amdt. 3505' in passage else ('by name' if re.fullmatch(r'GAIN AI Act', passage) else '')
                if not how:
                    print('FAIL how named', u, passage); ok = False
                gnn.append({'side': 'anthropic', 'uuid': u, 'registrant': reg, 'client': cli, 'year': yr, 'quarter': qc[0],
                            'period': f'{QP[qc[0]][0]}–{QP[qc[0]][1]} {yr}', 'how_named': how, 'passage': passage, 'source': f'pages/{pg[0].name}'})
            nvr = {r['uuid']: r for r in nv_f}
            for u in un:
                r = nvr[u]
                gnn.append({'side': 'nvidia', 'uuid': u, 'registrant': r['registrant'], 'client': r['client'], 'year': r['year'], 'quarter': r['quarter'],
                            'period': f'{QP[r["quarter"]][0]}–{QP[r["quarter"]][1]} {r["year"]}',
                            'how_named': 'Senate amendment 3505, without the act’s name' if 'Senate amendment 3505, without the name' in r['chip_measures'] else r['chip_measures'],
                            'passage': r['chip_measures'], 'source': (_RNV + '/research/lobbying_filings.csv (no page saved here)')})
            wr('gain_no_number.tsv', gnn)
    # v6: the Nvidia column on the same basis as Anthropic's (own number or other-chamber version, each report once): from companion_counts
    for b in brows:
        c = next((cc[(k, b['bill'])] for k in KEYS if (k, b['bill']) in cc), None)
        b['nvidia_reports_either'] = int(c['n_either']) if c else b['nvidia_reports_own']
        if c and int(c['n_own']) + int(c['n_companion_only']) != int(c['n_either']):
            print('FAIL nvidia either', b['bill']); ok = False
    wr('bills.tsv', brows)
    # reconcile with the published three-chairmen repo (different basis and filings date): never mixed, stated here
    nvn = {r['key']: r for r in rd(P / 'repo-nv13_numbers.csv', ',')}
    gm = [g for g in G if g['member_key'] == 'moolenaar']
    repo_m, repo_p = float(nvn['emp:anthropic:moolenaar']['value']), int(nvn['emp_people:anthropic:moolenaar']['value'])
    cnt_m = sum(float(g['usd']) for g in gm)
    rec = [{'member_key': 'moolenaar', 'repo_version': 'v4 (commit 56d2478, rebuilt 2026-11-29)', 'repo_figure_usd': f'{repo_m:.2f}', 'repo_people': repo_p,
            'repo_source': 'huang-three-chairmen-ties research/nv13_numbers.csv emp:anthropic:moolenaar, emp_people:anthropic:moolenaar',
            'counted_usd': f'{cnt_m:.2f}', 'counted_people': len({g['person_key'] for g in gm}), 'difference_usd': f'{cnt_m - repo_m:.2f}',
            'earlier_repo_figure': '28000.00 from 4 people (repo before v4; the pack total with the Sept. 30, 2026 cutoff)',
            'reason': 'v4 counts the same 7 lines as this set' if abs(cnt_m - repo_m) < 0.005 else 'differs: see lines'}]
    if abs(cnt_m - repo_m) > 0.005:
        print('NOTE repo figure differs from counted'); 
    wr('repo_reconcile.tsv', rec)
    # v2 (audit CH-A1-17): reattribution memo lines filed with Anthropic as employer, read from the committees' own .fec files of the pair.
    # v6 (ruling R200, 2026-11-30): a reattribution counts for the person it names; each such line is now looked up among the counted lines
    # (donor_gifts.tsv: same filing and line) and written to reattributed.tsv when counted, not_counted.tsv only when not.
    nc = []
    for k, cid in [('moolenaar', 'C00561530'), ('khanna', 'C00503185')]:
        for f in sorted((M / 'filings' / cid).glob('*.fec')):
            for i, ln in enumerate(f.read_text(errors='replace').split('\n'), 1):
                x = ln.split('\x1c')
                if not x[0].startswith('SA') or not re.search(r'anthropic', ln, re.I):
                    continue
                if re.search(r'Reattributed (from|to)', ln):   # a memo line moving money between givers; not the 60-day notice on a counted gift
                    nc.append({'member_key': k, 'file': f'filings/{cid}/{f.name}', 'line_no': i, 'last': x[7], 'first': x[8],
                               'date': f'{x[19][:4]}-{x[19][4:6]}-{x[19][6:8]}', 'usd': x[20], 'employer': next(v for v in x if re.search(r'anthropic', v, re.I)), 'occupation': x[x.index(next(v for v in x if re.search(r'anthropic', v, re.I))) + 1],
                               'memo_text': next((v for v in x if 'Reattributed' in v), ''),
                               # v5 (combined-set number reader): the election designation and memo flag as filed, and the date of the gift moved
                               'election': {'P': 'primary', 'G': 'general'}.get(x[17][:1], x[17]), 'election_as_filed': x[17], 'memo_code': x[42],
                               'moved_from_date': (lambda m: f'{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}' if m else '')(re.search(r'(\d{1,2})/(\d{1,2})/(\d{4})', next((v for v in x if 'Reattributed' in v), ''))),
                               'why': ''})
    by_line = {(g['filing_file'], str(g['filing_line_no'])): g for g in G}
    ra = [r for r in rd(M / 'reattributions_applied.tsv') if r['member'] in KEYS]
    reat, ncl = [], []
    for r in nc:
        g = by_line.get((Path(r['file']).stem, str(r['line_no'])))
        if g and abs(float(g['usd']) - float(r['usd'])) < 0.005 and g['date'] == r['date']:
            r = dict(r, why='reattributed to this person: counted as her gift (ruling R200)', gift_id=g['gift_id'], person_key=g['person_key'],
                     counterpart=next((a['counterpart'] for a in ra if a['file'] == Path(r['file']).stem and a['source'].endswith(f":{r['line_no']}")), ''))
            reat.append(r)
        else:
            ncl.append(dict(r, why='reattribution memo line filed with Anthropic as employer, not among the counted lines'))
    # control: the project's table of applied reattributions lists exactly these counted lines (member, filing, line, amount)
    want = sorted((a['member'], a['file'], a['source'].rsplit(':', 1)[1], f"{float(a['amount']):.2f}") for a in ra if a['kind'] == 'reattributed_in')
    have = sorted((r['member_key'], Path(r['file']).stem, str(r['line_no']), f"{float(r['usd']):.2f}") for r in reat)
    if want != have or any(a['kind'] == 'reattributed_out' for a in ra):
        print('FAIL reattributed lines differ from reattributions_applied.tsv', want, have); ok = False
    if not all(r['counterpart'] for r in reat):
        print('FAIL reattributed line without its counterpart'); ok = False
    NCOLS = ['member_key', 'file', 'line_no', 'last', 'first', 'date', 'usd', 'employer', 'occupation', 'memo_text', 'election', 'election_as_filed', 'memo_code',
             'moved_from_date', 'why']
    wr('reattributed.tsv', reat if reat else [dict.fromkeys(NCOLS + ['gift_id', 'person_key', 'counterpart'], '')], NCOLS + ['gift_id', 'person_key', 'counterpart'])
    wr('not_counted.tsv', ncl if ncl else [dict.fromkeys(NCOLS, '')], NCOLS)
    # v6: what "FEC reports on file" means: per committee, its latest report's coverage-through date as the report itself states it
    # (F3 header fields: 11 report code, 12 election code, 13 election date, 15 coverage from, 16 coverage through, 22 date signed);
    # never the files' modification times
    cov = []
    for k, cid in [('moolenaar', 'C00561530'), ('khanna', 'C00503185')]:
        reps_ = []
        for f in sorted((M / 'filings' / cid).glob('*.fec')):
            f3 = next((ln.split('\x1c') for ln in f.read_text(errors='replace').split('\n')[:3] if ln.startswith('F3')), None)
            if not f3 or f3[1] != cid or not re.fullmatch(r'\d{8}', f3[16]):
                print('FAIL no F3 coverage', f); ok = False; continue
            reps_.append((f3[16], f3[15], f3[11], f3[13], f.stem, f3[0]))
        thr, frm, code, edate, stem, form = max(reps_)
        iso = lambda v: f'{v[:4]}-{v[4:6]}-{v[6:8]}' if v else ''  # noqa: E731
        nxt = ''
        if code == '12G' and edate:   # the next report after a pre-general report is the post-general, due 30 days after the election
            nxt = (dt.date.fromisoformat(iso(edate)) + dt.timedelta(days=30)).isoformat()
        cov.append({'member_key': k, 'committee_id': cid, 'reports_on_file': len(reps_), 'latest_file': stem, 'latest_form': form, 'report_code': code,
                    'coverage_from': iso(frm), 'coverage_through': iso(thr), 'election_date': iso(edate), 'next_report_due': nxt,
                    'counted_lines_from_these_files': sum(1 for g in G if g['member_key'] == k and g['filing_path'].startswith(f'research/money-trace-20261126/filings/{cid}/'))})
        if max(g['date'] for g in G if g['member_key'] == k) > iso(thr):
            print('FAIL a counted gift is dated after the coverage end', k); ok = False
    wr('filings_coverage.tsv', cov)
    # v6: counted lines the committee itself flags for refund or reattribution (memo text as filed); they stay counted until a report shows the change
    fl = []
    for g in G:
        if not g['filing_path'].startswith('research/money-trace-20261126/filings/') or not g['filing_line_no']:
            continue
        ln = (M / g['filing_path'].replace('research/money-trace-20261126/', '')).read_text(errors='replace').split('\n')[int(g['filing_line_no']) - 1]
        x = ln.split('\x1c')
        if not x[0].startswith('SA') or x[2] != g['filing_tran'] or f"{float(x[20]):.2f}" != g['usd']:
            print('FAIL counted line pointer', g['gift_id']); ok = False; continue
        m_ = re.search(r'Refund or reattribution[^\x1c]*', ln)
        if m_:
            c_ = next(c for c in cov if c['member_key'] == g['member_key'])
            fl.append({'member_key': g['member_key'], 'gift_id': g['gift_id'], 'person_key': g['person_key'], 'name_as_filed': g['name_as_filed'], 'date': g['date'],
                       'usd': g['usd'], 'election_as_filed': x[17], 'file': g['filing_file'], 'line_no': g['filing_line_no'], 'memo_text': m_.group(0).strip(),
                       'next_report_due': c_['next_report_due'], 'status': 'counted'})
    wr('flagged.tsv', fl if fl else [dict.fromkeys(['member_key', 'gift_id', 'person_key', 'name_as_filed', 'date', 'usd', 'election_as_filed', 'file', 'line_no', 'memo_text', 'next_report_due', 'status'], '')])
    # baseline (audit CH-A1-17, CH-A1-56): share of all Anthropic-employee dollars to serving members dated after June 25, 2025
    allg = [r for r in rd(M / 'donor_gifts.tsv') if not r['is_candidate']]
    tot_all = sum(float(r['usd']) for r in allg)
    aft = sum(float(r['usd']) for r in allg if r['date'] > '2025-06-25')
    pr = sum(float(g['usd']) for g in G)
    pa = sum(float(g['usd']) for g in G if g['date'] > '2025-06-25')
    wr('baseline.tsv', [{'basis': 'all serving members, counted lines (donor_gifts.tsv, is_candidate empty)', 'usd_all': f'{tot_all:.2f}', 'usd_after_20250625': f'{aft:.2f}',
                         'share_after': f'{aft / tot_all:.4f}'}, {'basis': 'this pair', 'usd_all': f'{pr:.2f}', 'usd_after_20250625': f'{pa:.2f}', 'share_after': f'{pa / pr:.4f}'}])
    # reports naming any of these bills (Anthropic side), one row per report
    # v4 (cross-check X06): on the project's companion rule, the same basis as the Anthropic column of cards 3 and 4 (a report naming the
    # House bill or its Senate twin, each report once): the companion-only reports of bills/companion_counts.tsv are added, with the twin named
    comp_only = {}   # uuid -> Senate twins it names (for a bill of the pair whose House number it does not name)
    for b in brows:
        c = next((cc[(k, b['bill'])] for k in KEYS if (k, b['bill']) in cc), None)
        if c and c['a_uuids_companion_only'].strip():
            for u in c['a_uuids_companion_only'].split():
                tw = {r['bill'] for r in arb if r['uuid'] == u and r['bill'] == b['companion']}
                if tw != {b['companion']}:
                    print('FAIL companion-only report does not name the twin in anthropic_report_bills', u, b['companion']); ok = False
                comp_only.setdefault(u, set()).add(b['companion'])
    rep = collections.OrderedDict()
    for r in sorted(arb, key=lambda r: (r['posted'], r['uuid'])):
        if r['code'] in BILLS or (r['uuid'] in comp_only and r['bill'] in comp_only[r['uuid']]):
            e = rep.setdefault(r['uuid'], {'uuid': r['uuid'], 'registrant': r['registrant'], 'in_house': r['in_house'], 'year': r['year'],
                                           'quarter': r['quarter'], 'posted': r['posted'], 'bills': [], 'twins': []})
            (e['bills'] if r['code'] in BILLS else e['twins']).append(r['bill'])
    reps = [{'uuid': v['uuid'], 'registrant': v['registrant'], 'in_house': v['in_house'], 'year': v['year'], 'quarter': v['quarter'], 'posted': v['posted'],
             'bills': '; '.join(sorted(set(v['bills']))), 'senate_twins_only': '; '.join(sorted(set(v['twins']))),
             'basis': 'House bill' if v['bills'] else 'Senate twin only'} for v in rep.values()]
    # control: the union equals the union of each bill's own and companion-only reports (the card 3/4 column's sets)
    want = set()
    for b in brows:
        c = next((cc[(k, b['bill'])] for k in KEYS if (k, b['bill']) in cc), None)
        want |= set(b['anthropic_uuids_own'].split()) | (set(c['a_uuids_companion_only'].split()) if c else set())
    if {r['uuid'] for r in reps} != want:
        print('FAIL reports union vs companion_counts'); ok = False
    wr('anthropic_reports.tsv', reps)
    # other bills on the subject (AI or chips rule of bills/member_subject_bills.tsv) that no Anthropic report on file names
    titles = {}
    for r in csv.reader(open(T / 'lake_bill_titles.tsv'), delimiter='\t'):
        titles[r[0].lower() + r[1]] = r[4]
    for lane, codes in [('mt6-moolenaar', ['hr9546', 'hr11048']), ('mt6-khanna', ['hr9985', 'hr10044', 'hr10538', 'hres1471'])]:
        for cd in codes:
            titles[cd] = bill_xml(M / 'lanes' / lane / 'pages' / f'bill-{cd}.xml')['title']
    other = []
    for r in rd(M / 'bills/member_subject_bills.tsv'):
        if r['member_key'] in KEYS and r['named_own'] == 'no' and r['named_companion'] == 'no' and r['code'] not in BILLS:   # v11: a bill on cards 5-6 is not "more"
            other.append({'member_key': r['member_key'], 'bill': r['bill'], 'code': r['code'], 'role': r['role'], 'date': r['date'],
                          'introduced': r['introduced'], 'title': titles.get(r['code'], '') or r.get('short_title', ''), 'rule': r['rules']})
    # v11 (B1, M/special/chip-bills-gap-20261130/leaders.tsv): every chip-export bill of the pair that is neither on cards 5-6 nor in the list
    # above and that no Anthropic report names is added to the list (Moolenaar: H.R. 6322); the rest must already be on a card.
    CB = M / 'special/chip-bills-gap-20261130/leaders.tsv'
    have = {(o['member_key'], o['code']) for o in other}
    added = []
    for r in rd(CB):
        if r['leader'] not in KEYS:
            continue
        cd = r['bill'].lower().replace('.', '').replace(' ', '')
        if cd in BILLS or (r['leader'], cd) in have:
            continue
        if int(r['anthropic_reports_naming_family'] or 0) != 0:
            print('FAIL chip-export bill named in an Anthropic report but on no card', r['leader'], r['bill']); ok = False; continue
        role = 'sponsor' if r['role'] == 'sponsor' else 'cosponsor'
        other.append({'member_key': r['leader'], 'bill': r['bill'], 'code': cd, 'role': role, 'date': r['date'], 'introduced': '',
                      'title': r['title'], 'rule': 'chip export (chip-bills-gap-20261130 leaders.tsv)'})
        added.append((r['leader'], r['bill']))
    # the shared table took the chip-bills fix on 2026-11-30 (H.R. 6322 now listed there); additions here cover any lag
    if not any(o['member_key'] == 'moolenaar' and o['code'] == 'hr6322' for o in other) or any(o['member_key'] == 'khanna' and 'chip export' in o['rule'] for o in other):
        print('FAIL chip-export list', added); ok = False
    for o in other:
        o['chip_export'] = 'yes' if any(r['leader'] == o['member_key'] and r['bill'] == o['bill'] for r in rd(CB)) else 'no'
    for k in KEYS:   # every chip-export bill of the member is now on card 5, card 6's table or card 6's list
        lc = {r['bill'].lower().replace('.', '').replace(' ', '') for r in rd(CB) if r['leader'] == k}
        on = set(BILLS) | {o['code'] for o in other if o['member_key'] == k}
        if not lc <= on:
            print('FAIL chip-export bills missing', k, lc - on); ok = False
    print('chip-export bills (leaders.tsv): moolenaar', sum(1 for r in rd(CB) if r['leader'] == 'moolenaar'), 'khanna',
          sum(1 for r in rd(CB) if r['leader'] == 'khanna'), '; added to the list:', added)
    for o in other:
        if not o['title']:
            print('FAIL no title', o['bill']); ok = False
    wr('other_subject_bills.tsv', other)
    # --- posts (study window), text read; stance column never used
    pat = {'huang_nvidia': re.compile(r'huang|nvidia|jensen', re.I), 'chips_export': re.compile(r'\bchips?\b|semiconductor|export control', re.I)}
    prow = []
    allp = collections.Counter()
    allrep = collections.Counter()
    allrep_cs = collections.Counter()
    win = {}
    for r in csv.DictReader(open(ROOT / 'research/posts-study-20261126/posts_all.tsv', newline='', encoding='utf-8'), delimiter='\t'):
        k = next((k for k in KEYS if r['bioguide'] == BIO[k]), None)
        if not k:
            continue
        allp[k] += 1
        if r['is_repost'] == 'yes':
            allrep[k] += 1
            allrep_cs[k] += bool(re.search(r'chinaselect', r.get('url', '') + ' ' + r.get('text', '')[:80], re.I))
        win.setdefault(k, [r['date'], r['date']])
        win[k] = [min(win[k][0], r['date']), max(win[k][1], r['date'])]
        t = r['text']
        hits = [n for n, p in pat.items() if p.search(t)]
        if hits:
            prow.append({'member_key': k, 'date': r['date'], 'time_utc': r['time_utc'], 'handle': r['handle'], 'is_repost': r['is_repost'],
                         'url': r['url'], 'kinds': ' '.join(hits), 'text': t.replace('\t', ' ').replace('\n', ' / ')})
    wr('posts.tsv', prow)
    pc = {}
    for k in KEYS:
        mine = [p for p in prow if p['member_key'] == k]
        pc[k] = {'posts_window_first': win[k][0], 'posts_window_last': win[k][1], 'posts_all': allp[k], 'posts_reposts_all': allrep[k], 'posts_reposts_chinaselect': allrep_cs[k],
                 'posts_huang_nvidia': sum('huang_nvidia' in p['kinds'] for p in mine),
                 'posts_huang_nvidia_own': sum('huang_nvidia' in p['kinds'] and p['is_repost'] == 'no' for p in mine),
                 'posts_huang_nvidia_reposts': sum('huang_nvidia' in p['kinds'] and p['is_repost'] == 'yes' for p in mine),
                 'posts_chips_export': sum('chips_export' in p['kinds'] for p in mine)}
    # --- Nvidia comparison (tools/nvidia_compare.py)
    nv = {r['key']: r for r in rd(T / 'nvidia.tsv')}
    out = []
    for k in KEYS:
        s = dict(summ[k])
        s.update(pc[k])
        s['bills_named_sponsored'] = '; '.join(b['bill'] for b in brows if b[f'role_{k}'] == 'sponsor' and b['anthropic_reports_either'] > 0)
        s['bills_named_cosponsored'] = '; '.join(b['bill'] for b in brows if 'cosponsor' in b[f'role_{k}'] and b['anthropic_reports_either'] > 0)
        s['nvidia_employees_usd'] = nv[k]['nv_emp_usd']
        s['nvidia_lobbyists_usd'] = nv[k]['nv_lob_usd']
        s['nvidia_lobbyists_searched'] = nv[k]['nv_lob_searched']
        # v9 (stale fields, brief D): the like-for-like Nvidia-employer figure (tables/nvside_summary.tsv, same rule as counted_usd) and both
        # companies' lobbyists by one rule (tables/lobbyists_both.tsv, from ../lobbyists-both-20261130), so a set reading this row sees no false gap
        ns = {r['member_key']: r for r in rd(T / 'nvside_summary.tsv')}[k]
        lb = {r['member_key']: r for r in rd(T / 'lobbyists_both.tsv')}[k]
        s['nvidia_employees_itemised_on_own_reports_usd'] = nv[k]['nv_emp_usd']
        s['nvidia_employees_usd'] = ns['nv_usd']
        s['nvidia_employees_people'] = ns['nv_people']
        s['nvidia_employees_gifts'] = ns['nv_gifts']
        s['nvidia_employees_basis'] = 'same rule as counted_usd: committee reports, conduit earmarks, 48-hour notices (../nvidia-side-20261130)'
        s['anthropic_lobbyists_usd'] = lb['anthropic_total_usd']
        s['anthropic_lobbyists_named_usd'] = lb['anthropic_named_usd']
        s['nvidia_lobbyists_usd'] = lb['nvidia_total_usd']
        s['nvidia_lobbyists_named_usd'] = lb['nvidia_named_usd']
        s['nvidia_lobbyists_searched'] = 'yes'
        # v10 (lobbyist measurement v2): every basis column, so a set reading this row can state each basis
        for side in ('anthropic', 'nvidia'):
            for f in ('firmpac_usd', 'lobbyist_reports_basis_usd', 'lobbyist_reports_basis_named_usd', 'with_committee_reports_usd',
                      'committee_reports_only_usd', 'from2024_total_usd', 'from2024_named_usd', 'from2024_lobbyist_reports_basis_usd'):
                s[f'{side}_lobbyists_{f}'] = lb[f'{side}_{f}']
        s['lobbyists_coverage_end_by_committee'] = lb['coverage_end_by_committee']
        s['lobbyists_basis'] = ('lobbyist at, or PAC of, a firm registered for the company on the gift date (individual: committee\'s date; PAC: its own report), to the '
                                'member\'s own committees; LD-203s Jan. 2023-June 2026; every committee report and 48-hour notice on file Nov. 30, 2026 (coverage_end_by_committee); '
                                'never added to counted_usd (../lobbyists-both-20261130 v3)')
        s['lobbyists_in_doubt_lines'] = sum(1 for r in rd(T / 'lobbyists_in_doubt.tsv') if r['member_key'] == k)   # v12: matched a name, gave no employer or another; not counted
        s['lobbyists_in_doubt_usd'] = f"{sum(float(r['amount']) for r in rd(T / 'lobbyists_in_doubt.tsv') if r['member_key'] == k):.2f}"
        s['anthropic_lobbyist_rows_read_not_counted'] = sum(1 for r in rd(T / 'anthropic_lobbyist_rows.tsv') if r['member_key'] == k)
        # v11: fields other sets read (B1 chip-export bills; B3 gifts whose two filings differ on employer, R201)
        es = [r for r in rd(T / 'employer_source.tsv') if r['member_key'] == k and r['employers_differ'] == 'yes'] if (T / 'employer_source.tsv').exists() else []
        for sd in ('anthropic', 'nvidia'):
            e1 = [r for r in es if r['side'] == sd]
            s[f'{sd}_employer_two_filings_gifts'] = len(e1)
            s[f'{sd}_employer_two_filings_usd'] = f'{sum(float(r["usd"]) for r in e1):.2f}'
            s[f'{sd}_employer_two_filings_list'] = '; '.join(f'{r["giver_as_filed"]} {r["date"]} {r["usd"]} ({r["employer_counted_line"]} / {r["other_source_employers"]})' for r in e1)
        cbl = [r for r in rd(M / 'special/chip-bills-gap-20261130/leaders.tsv') if r['leader'] == k]
        s['chip_export_bills'] = len(cbl)
        s['chip_export_bills_list'] = '; '.join(f'{r["bill"]} {r["role"]} {r["date"]}' for r in cbl)
        s['other_subject_bills_not_named'] = sum(1 for o in other if o['member_key'] == k)
        out.append(s)
    wr('pair_summary.tsv', out)
    print('tables written' if ok else 'tables written WITH FAILS')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
