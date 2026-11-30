"""v9 (reader round 4; both companies' lobbyists; one small-gift sentence), 2026-11-30.
(1) Save into pages/ with sha256 rows in pages/SOURCES.tsv (rows added once, never removed; a changed file fails):
    - the lobbyist measurement's files (L = ../lobbyists-both-20261130): summary, by-member and gift tables, the committee-side read,
      its checks output, Khanna's 2026 honoree search, the two LD-203 pages holding Pfrang's and Smedile's items, Nvidia's 2025-26 LD-2 pages;
    - the FEC's own help pages on itemisation (fetched 2026-11-30 by the round's session into its scratchpad, passed as --fetched DIR).
(2) Write tables/lobbyists_both.tsv (the pair's figures, by script from L's by_member.tsv, both companies) and
    tables/lobbyists_both_gifts.tsv (L's rows for the pair, counted and not counted, with LD-203 and FEC pointers), and confirm the
    pair's three largest counted lines on the committee's own .fec reports (M/filings) and on the lobbyist's own LD-203 page.
(3) Write tables/nvside_2020_2024_people.tsv: the 2020-24 Nvidia-employer givers to Khanna by person (reader N3: one giver filed under four
    forms of his name), merged only on proof: same surname, city, state and occupation, first names one a prefix of the other, and a shared
    middle name across the forms. Every other name stands alone.
Run: python3 -I tools/v9_pages.py --fetched DIR (idempotent)."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, hashlib, json, re, shutil, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parents[1]
P, T = HERE / 'pages', HERE / 'tables'
M = HERE.parents[2]
L = HERE.parent / 'lobbyists-both-20261130'
FD = Path(sys.argv[sys.argv.index('--fetched') + 1]) if '--fetched' in sys.argv else None
KEYS = ['moolenaar', 'khanna']
FILES = [(f'lob-{a.replace("/", "-")}', L / a, str(L / a), w, u) for a, w, u in [
    ('READ_SUMMARY.txt', 'Lobbyists of both companies to the eight leaders (measured 2026-11-30): rule, results, coverage, controls', 'v9: lobbyist lines, cards 1, 2, 3, 10'),
    ('tables/by_member.tsv', 'Lobbyist measurement: per member, both companies, named / other / firm PAC', 'v9: lobbyist figures'),
    ('tables/gifts.tsv', 'Lobbyist measurement: every item read, counted or not, with LD-203 and FEC pointers', 'v9: lobbyist lines, not-counted count'),
    ('tables/recipient_side.tsv', 'Lobbyist measurement: committee-report lines read on the receiving side', 'v9: Khanna read on his committee'),
    ('work/checks_final3.out', 'Lobbyist measurement: its checks, third run (0 FAIL; repository control item by item)', 'v9: basis'),
    ('raw/honoree/hon-Khanna-2026-p001.json', 'lda.gov LD-203 search by honoree “Khanna”, 2026 (8 reports; none from a firm registered for either company)', 'v9: Khanna $0, control that the search sees items'),
    ('raw/ld203/reg5357-2025-p004.json', 'lda.gov LD-203 pages, BGR Government Affairs, 2025 (Pfrang year-end report 6dbeac15: $875 Sept. 30 and Dec. 31, 2025 to Moolenaar for Congress)', 'v9: Moolenaar Nvidia named lines'),
    ('raw/ld203/reg5357-2026-p002.json', 'lda.gov LD-203 pages, BGR Government Affairs, 2026 (Pfrang mid-year report 1f67a7dc: $875 March 31, 2026)', 'v9: Moolenaar Nvidia named line'),
    ('raw/ld203/reg20744-2026-p001.json', 'lda.gov LD-203 pages, Tiber Creek Group, 2026 (Smedile mid-year report cd1c2f90: $250 April 29, 2026)', 'v9: Moolenaar Nvidia other line'),
    ('raw/filings/nvidia-2025-p001.json', 'lda.gov LD-1/LD-2 filings for client Nvidia, 2025 (BGR names Pfrang for Q3 and Q4 2025)', 'v9: named for Nvidia that quarter'),
    ('raw/filings/nvidia-2026-p001.json', 'lda.gov LD-1/LD-2 filings for client Nvidia, 2026 (BGR names Pfrang for Q1 2026; Tiber Creek does not name Smedile)', 'v9: named / not named'),
]]
FILES += [('xc9-repo-lda-nvidia-2025.json', Path((_RCH + '/data/lobbying/raw/lda/nvidia-2025.json')),
           (_RCH + '/data/lobbying/raw/lda/nvidia-2025.json'),
           'lda.gov filings for client Nvidia, 2025 (three-chairmen repo raw): Q3/Q4 2025 reports 5970151e/adf866b5 and ade7c6b4/e76ce48d say only “including S.A. 3505” in the NDAA line, never the act’s name',
           'v9: card 6 GAIN AI Act note (reader N4)')]
FEC = [
    ('fec-individual-contributions.html', 'https://www.fec.gov/help-candidates-and-committees/filing-reports/individual-contributions/',
     'FEC, Filing candidate reports, Individual contributions (fetched 2026-11-30): itemised when it “Aggregates over $200 ... during the election cycle”', 'v9: small-gift sentence (campaign committees)'),
    ('fec-best-efforts-document-receipts.html', 'https://www.fec.gov/help-candidates-and-committees/best-efforts-document-receipts/',
     'FEC, Best efforts to document receipts (fetched 2026-11-30): candidates over $200 in an election cycle; party committees, PACs and SSFs over $200 in a calendar year', 'v9: small-gift sentence (PACs, parties)'),
    ('fec-pac-recording-receipts.html', 'https://www.fec.gov/help-candidates-and-committees/keeping-pac-records-nonconnected/recording-receipts/',
     'FEC, Keeping PAC records, Recording receipts (fetched 2026-11-30): over $200 aggregated in the same calendar year', 'v9: small-gift sentence (PACs)'),
    ('fec-earmarked-contributions-pac.html', 'https://www.fec.gov/help-candidates-and-committees/filing-pac-reports/earmarked-contributions/',
     'FEC, Filing PAC reports, Earmarked contributions (fetched 2026-11-30): a conduit itemises each earmarked gift “including earmarked contributions of $200 or less”; occupation and employer for those over $200', 'v9: small-gift sentence (conduits)'),
    ('fec-contributions-received-through-conduits.html', 'https://www.fec.gov/help-candidates-and-committees/filing-reports/contributions-received-through-conduits/',
     'FEC, Filing candidate reports, Contributions received through conduits (fetched 2026-11-30)', 'v9: small-gift sentence (conduits)'),
]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def rd(p):
    return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))


def wr(p, rows, cols):
    with open(p, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, cols, delimiter='\t', extrasaction='raise'); w.writeheader(); w.writerows(rows)


def text(p):
    t = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', p.read_text(errors='replace'), flags=re.S)
    import html
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t)))


def save_pages():
    src = rd(P / 'SOURCES.tsv')
    cols = list(src[0])
    have = {r['file']: r for r in src}
    items = FILES + [(n, (FD / n) if FD else None, u, w, us) for n, u, w, us in FEC]
    for name, s, origin, what, used in items:
        dst = P / name
        if not dst.exists():
            assert s is not None and s.exists(), f'source missing for {name}'
            shutil.copy2(s, dst)
        if name in have:
            assert have[name]['sha256'] == sha(dst), f'sha changed {name}'
        else:
            src.append({c: '' for c in cols} | {'file': name, 'sha256': sha(dst), 'source_path': origin, 'what': what, 'used_for': used})
    wr(P / 'SOURCES.tsv', src, cols)
    # the FEC pages hold the words the sentence rests on (a page that changed its rule would fail here)
    c, b, e = text(P / 'fec-individual-contributions.html'), text(P / 'fec-best-efforts-document-receipts.html'), text(P / 'fec-earmarked-contributions-pac.html')
    r = text(P / 'fec-pac-recording-receipts.html')
    assert 'Aggregates over $200 when added to other contributions received from the same source during the election cycle' in c
    assert 'whose contributions exceed $200 per election cycle' in b and 'whose contributions exceed $200 per calendar year' in b
    assert 'during the same calendar year' in r
    assert 'including earmarked contributions of $200 or less' in e and 'The occupation and employer of each individual making an earmarked contribution exceeding $200' in e
    import json as _j
    nv = {r['filing_uuid'][:8]: ' '.join(a.get('description') or '' for a in r['lobbying_activities']) for r in _j.load(open(P / 'xc9-repo-lda-nvidia-2025.json'))['results']}
    assert all('including S.A. 3505' in nv[u] and 'GAIN' not in nv[u].upper().replace('BARGAIN', '') for u in ('5970151e', 'adf866b5', 'ade7c6b4', 'e76ce48d'))
    stale = [x['file'] for x in src if (P / x['file']).exists() and sha(P / x['file']) != x['sha256']]
    print('pages saved;', len(src), 'rows; stale sha256 rows:', stale)


def lobby_tables():
    bm = {r['member']: r for r in rd(P / 'lob-tables-by_member.tsv')}
    out = []
    for k in KEYS:
        b = bm[k]
        row = {'member_key': k}
        for side in ('anthropic', 'nvidia'):
            for f in ('named_usd', 'named_gifts', 'other_usd', 'other_gifts', 'firmpac_usd', 'firmpac_gifts', 'total_usd', 'total_gifts',
                      'ld203_through_2026_06_30_usd', 'committee_report_only_usd', 'doubt_usd', 'company_pac_shown_apart_usd'):
                row[f'{side}_{f}'] = b[f'{side}_{f}']
            assert abs(float(b[f'{side}_named_usd']) + float(b[f'{side}_other_usd']) + float(b[f'{side}_firmpac_usd']) - float(b[f'{side}_total_usd'])) < 0.005
        out.append(row)
    g = [r for r in rd(P / 'lob-tables-gifts.tsv') if r['member'] in KEYS]
    for k in KEYS:   # the counted rows sum to the member's figures, side by side
        for side in ('anthropic', 'nvidia'):
            cs = [r for r in g if r['member'] == k and r['status'] == 'counted' and r['client_side'] == side]
            assert abs(sum(float(r['amount']) for r in cs) - float(bm[k][f'{side}_total_usd'])) < 0.005, (k, side)
            assert abs(sum(float(r['amount']) for r in cs if r['named_for_client_that_quarter'] == 'yes') - float(bm[k][f'{side}_named_usd'])) < 0.005
    # the three largest counted lines: on the committee's .fec report (line as pointed) and on the lobbyist's own LD-203 page
    cnt = sorted([r for r in g if r['status'] == 'counted'], key=lambda r: -float(r['amount']))
    top = cnt[:3]
    conf = {}
    for r in cnt:
        m = re.match(r'file (\d+) line (\d+)', r['fec_filing_and_line'])
        fec = ''
        if m:
            cid = re.search(r'C00\d{6}', r['fec_filing_and_line']).group(0)
            x = (M / 'filings' / cid / f'{m.group(1)}.fec').read_text(errors='replace').split('\n')[int(m.group(2)) - 1].split('\x1c')
            if x[0].startswith('SA11') and x[7].upper() == r['giver'].split()[-1].upper() and x[19] == r['committee_date'].replace('-', '') and abs(float(x[20]) - float(r['amount'])) < 0.005:
                fec = f'{cid}/{m.group(1)}.fec line {m.group(2)}: {x[8]} {x[7]}, {x[23]}, {x[19]}, {x[20]}'
        ld = ''
        for pg in P.glob('lob-raw-ld203-*.json'):
            for f in json.load(open(pg))['results']:
                if f['filing_uuid'] == r['ld203_filing_uuid']:
                    for it in f['contribution_items']:
                        if it['date'] == r['ld203_date'] and abs(float(it['amount']) - float(r['amount'])) < 0.005 and 'MOOLENAAR' in (it['payee_name'] or '').upper():
                            ld = f'{pg.name} {r["ld203_filing_uuid"][:8]}: {it["date"]} {it["amount"]} {it["payee_name"]}'
        conf[id(r)] = (fec, ld)
    for r in top:
        assert all(conf[id(r)]), ('top line not confirmed', r['giver'], r['amount'])
    # named that quarter, read on the saved LD-2 pages: the firm's Nvidia filing for the gift's quarter lists the lobbyist
    def named(r):
        y, mth = int(r['committee_date'][:4]), int(r['committee_date'][5:7])
        per = ['first_quarter', 'second_quarter', 'third_quarter', 'fourth_quarter'][(mth - 1) // 3]
        for pg in P.glob('lob-raw-filings-nvidia-*.json'):
            for f in json.load(open(pg))['results']:
                if f['filing_year'] == y and f['filing_period'] == per and f['registrant']['name'].upper().startswith(r['firm'].split(',')[0].split(' (')[0].upper()[:10]):
                    if any(lb['lobbyist']['last_name'].upper() == r['giver'].split()[-1].upper() for a in f['lobbying_activities'] for lb in a['lobbyists']):
                        return 'yes'
        return 'no'
    rows = []
    for r in g:
        n = named(r) if r['status'] == 'counted' else ''
        if r['status'] == 'counted':
            assert n == r['named_for_client_that_quarter'], (r['giver'], r['committee_date'], n)
        rows.append({'member_key': r['member'], 'status': r['status'], 'client_side': r['client_side'], 'giver': r['giver'], 'firm': r['firm'],
                     'named_for_client_that_quarter': r['named_for_client_that_quarter'], 'named_reread_on_ld2': n,
                     'ld203_date': r['ld203_date'], 'committee_date': r['committee_date'], 'amount': r['amount'],
                     'ld203_filing_uuid': r['ld203_filing_uuid'], 'fec_filing_and_line': r['fec_filing_and_line'], 'counted_on_basis': r['counted_on_basis'], 'note': r['note'],
                     'confirmed_on_fec_report': conf.get(id(r), ('', ''))[0], 'confirmed_on_ld203': conf.get(id(r), ('', ''))[1],
                     'source': 'pages/lob-tables-gifts.tsv'})
    wr(T / 'lobbyists_both_gifts.tsv', rows, list(rows[0]))
    # not counted on the Nvidia side for the pair: items from lobbyists at Nvidia's firms dated before the firm's Nvidia registration
    for o in out:
        k = o['member_key']
        o['nvidia_not_counted_before_registration'] = sum(1 for r in g if r['member'] == k and r['status'] == 'not counted' and 'registered nvidia' in r['note'] + r['counted_on_basis'])
        o['anthropic_not_counted_before_registration'] = sum(1 for r in g if r['member'] == k and r['status'] == 'not counted' and 'registered anthropic' in r['note'] + r['counted_on_basis'])
        o['source'] = 'pages/lob-tables-by_member.tsv; pages/lob-tables-gifts.tsv'
    wr(T / 'lobbyists_both.tsv', out, list(out[0]))
    # Khanna: the honoree search sees items (control) and none is from a firm in the measurement's roster for either company
    h = json.load(open(P / 'lob-raw-honoree-hon-Khanna-2026-p001.json'))
    seen = [it for f in h['results'] for it in f['contribution_items'] if 'KHANNA' in (it['honoree_name'] or '').upper() or 'RO FOR CONGRESS' in (it['payee_name'] or '').upper()]
    assert seen and not any(r['member'] == 'khanna' for r in g)
    print('lobbyist tables:', [(o['member_key'], o['anthropic_total_usd'], o['nvidia_total_usd'], o['nvidia_named_usd']) for o in out],
          'top3', [(r['giver'], r['amount'], conf[id(r)][0][:30]) for r in top], 'khanna honoree items seen', len(seen))


def earlier_people():
    e = [r for r in rd(P / 'nvside-tables-gifts_nvidia_2020_2024.tsv') if r['member'] == 'khanna' and r['kind'].startswith('counted')]
    names = sorted({r['giver'] for r in e})
    attrs = {n: {(r['city'], r['state'], r['occupation']) for r in e if r['giver'] == n} for n in names}
    parent = {n: n for n in names}

    def find(n):
        while parent[n] != n:
            n = parent[n]
        return n
    basis = {}
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            la, fa = [x.strip() for x in a.split(',', 1)]
            lb, fb = [x.strip() for x in b.split(',', 1)]
            if la != lb or attrs[a] != attrs[b] or len(attrs[a]) != 1:
                continue
            f1, f2 = fa.split()[0], fb.split()[0]
            if not (f1.startswith(f2) or f2.startswith(f1)):
                continue
            # a shared middle name across the forms of this surname (e.g. SUDHIR on both ANI SUDHIR and ANIRUDDHA SUDHIR)
            forms = [n for n in names if n.split(',')[0].strip() == la]
            mids = [set(n.split(',', 1)[1].split()[1:]) for n in forms]
            firsts = {n.split(',', 1)[1].split()[0] for n in forms}
            shared_mid = any(len({n.split(',', 1)[1].split()[0] for n in forms if m_ in n.split(',', 1)[1].split()[1:]}) == len(firsts) for m_ in set().union(*mids))
            if shared_mid:
                parent[find(b)] = find(a)
                basis[b] = basis[a] = (f'same surname, city, state and occupation ({"; ".join(" ".join(x) for x in attrs[a])}); first names {" / ".join(sorted(firsts))} '
                                       'one a prefix of the other; middle name shared across the forms')
    rows = []
    for n in names:
        rows.append({'giver_as_filed': n, 'person_key': find(n), 'gifts': sum(1 for r in e if r['giver'] == n),
                     'usd': f'{sum(float(r["amount"]) for r in e if r["giver"] == n):.2f}', 'merge_basis': basis.get(n, 'stands alone'),
                     'source': 'pages/nvside-tables-gifts_nvidia_2020_2024.tsv'})
    people = len({r['person_key'] for r in rows})
    merged = {r['person_key'] for r in rows if r['merge_basis'] != 'stands alone'}
    assert people == 7 and len(names) == 10 and merged == {'VAIDYA, ANI'}, (people, names, merged)
    wr(T / 'nvside_2020_2024_people.tsv', rows, list(rows[0]))
    print('2020-24 Nvidia givers to Khanna:', len(names), 'names as filed,', people, 'people; merged', merged)


if __name__ == '__main__':
    save_pages()
    lobby_tables()
    earlier_people()
