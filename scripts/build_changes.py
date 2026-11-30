"""Write CHANGES.md from each set's ROUNDS.md (what each version set out to do and what failed on the way) and its audits'
dispositions.tsv (every finding that was not a plain confirmation, and what was done about it). Nothing is typed here.
    python3 scripts/build_changes.py [--check]"""
import csv, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import reader_rounds as RR

REPO = Path(__file__).resolve().parents[1]
HH = REPO / 'data/congress/research/money-trace-20261126/special/huang-hearings'
SETS = [('all', 'The combined set (all eight leaders)'), ('hfac', 'House Foreign Affairs (Mast, Meeks)'), ('hpsci', 'House Intelligence (Crawford, Himes)'),
        ('china', 'Select Committee on the CCP (Moolenaar, Khanna)'), ('banking', 'Senate Banking (Scott, Warren)')]
ABS = re.compile(r'(~|/home/kevin|/mnt/data|/mnt/work)/[^\s;,)]*')
csv.field_size_limit(10 ** 9)


def clean(s):
    s = ABS.sub(lambda m: '<owner’s machine>/' + m.group(0).rstrip('/').split('/')[-1], s)
    return s.replace('|', '\\|').replace('\n', ' ').strip()


def rounds(s):
    out, cur, taking = [], None, False
    for line in (HH / s / 'ROUNDS.md').read_text(encoding='utf-8').splitlines():
        if line.startswith('## '):
            cur = [line[3:].strip(), []]
            out.append(cur)
            taking = False
        elif cur and re.match(r'- (Set out|Aim|Failed|Result|Checks|Counts)', line):
            cur[1].append(line[2:].strip())
            taking = True
        elif line.startswith('- '):
            taking = False
        elif cur and taking and line.startswith('  ') and not line.strip().startswith('-'):
            cur[1][-1] += ' ' + line.strip()
    return out


def disp_rows(p):
    rows = list(csv.reader(open(p, encoding='utf-8', newline=''), delimiter='\t'))
    return rows[0], rows[1:]


def main():
    L = ['# Changes', '',
         '<!-- Written by scripts/build_changes.py from each set\'s ROUNDS.md and audit*/dispositions.tsv. -->', '',
         'Each set was built, audited element by element, corrected, and audited again. Below, for each set: every version (from the set\'s',
         'own log of rounds: what the round set out to do, what failed on the way and why, the checks\' result), then every audit finding that',
         'was not a plain confirmation, with its disposition (from the audit\'s `dispositions.tsv`; the full findings, confirmations included,',
         'are in the set\'s `audit*/findings.tsv`). Paths on the owner\'s machine are shortened to the file name. The cards carry no '
         'version label; the versions are recorded here and in the README. Dates are in UTC.', '']
    MT = REPO / 'data/congress/research/money-trace-20261126'
    rp = MT / 'rulings.tsv'
    if rp.exists():
        r200 = next((r for r in csv.DictReader(open(rp, encoding='utf-8', newline=''), delimiter='\t') if r['id'] == 'R200'), None)
        bm = list(csv.DictReader(open(MT / 'special/reattribution-20261130/by_member.tsv', encoding='utf-8', newline=''), delimiter='\t'))
        if r200:
            usd = lambda x: f'${float(x):,.0f}'
            L += ['## A counting rule applied to every set: reattributions (Nov. 30, 2026)', '',
                  f'**The rule** (the project\'s ruling R200, {r200["date_utc"][:10]}): {clean(r200["rule"])}', '',
                  'A reattribution is the committee\'s report, under the FEC\'s rules (11 CFR 110.1(k) and 104.8(d)(3)), that part of a gift '
                  'is now the gift of another person: memo lines give the original line, a negative part and the new contributor.', '',
                  'The lines it touches across Congress, and what moved (the project\'s measure over every serving member; its checks: '
                  '`data/congress/research/money-trace-20261126/special/reattribution-20261130/CHECKS.txt`):', '',
                  '| Member | Counted before | Added | Removed | Counted now | House rank before | House rank now | FEC lines (filing:transaction) |',
                  '|---|---|---|---|---|---|---|---|']
            for r in bm:
                L.append(f'| {r["name"]} | {usd(r["counted_now"])} | {usd(r["add_usd"]) if float(r["add_usd"]) else "–"} | '
                         f'{usd(r["remove_usd"]) if float(r["remove_usd"]) else "–"} | {usd(r["new_total"])} | {r["rank_counted_now"]} | {r["new_rank"]} | {r["lines"]} |')
            nlines = sum(len([x for x in r['lines'].split(';') if ':' in x]) for r in bm)
            L += ['', f'{nlines} FEC lines in all; the other rows only move in rank. In these sets: Khanna\'s total, the combined set\'s total and '
                  'people, Khanna\'s and Meeks\'s ranks. Each set\'s dispositions for it are in its `audit-r200/` folder (below).', '']
    NV = MT / 'special/huang-hearings/nvidia-side-20261130'
    if (NV / 'tables/by_member.tsv').exists():
        rs = RR.rd(NV / 'tables/by_member.tsv')
        summ = (NV / 'READ_SUMMARY.txt').read_text(encoding='utf-8')
        rule = re.search(r'Rule \(identical to Anthropic.s\):(.*?)\n\n', summ, re.S).group(1)
        chk = (NV / 'CHECKS.txt').read_text(encoding='utf-8').splitlines()
        k3 = next(l for l in chk if l.startswith('PASS  K3 Anthropic control'))
        k5 = [l for l in chk if ' K5 reconciliation' in l and 'DISAGREES' in l]
        usd2 = lambda x: f'${float(x):,.2f}'.replace('.00', '')
        names = {'mast': 'Mast', 'meeks': 'Meeks', 'crawford': 'Crawford', 'himes': 'Himes', 'moolenaar': 'Moolenaar', 'khanna': 'Khanna',
                 'scott': 'Scott', 'warren': 'Warren'}
        L += ['## Nvidia\'s side, counted the same way (Nov. 30, 2026)', '',
              'The current versions state, beside what people who list Anthropic as their employer gave the eight leaders, what people who list '
              'Nvidia gave them, counted by the same rule and the same code. The measurement is in '
              '`data/congress/research/money-trace-20261126/special/huang-hearings/nvidia-side-20261130/` (its summary `READ_SUMMARY.txt`, '
              'checks `CHECKS.txt`, tables and tools; how to rerun it: `AGENTS.md`).', '',
              '**What was counted:** ' + clean(' '.join(rule.split())), '',
              '| Leader | Nvidia: dollars | people | gifts | of which on the committees\' own reports | only in conduit earmarks | only on 48-hour notices | Anthropic: dollars | people |',
              '|---|---|---|---|---|---|---|---|---|']
        for r in rs:
            L.append(f'| {names.get(r["member"], r["member"])} | {usd2(r["nvidia_counted_usd"])} | {r["nvidia_people"]} | {r["nvidia_gifts"]} | '
                     f'{usd2(r["nvidia_from_committee_reports_usd"])} | {usd2(r["nvidia_conduit_only_usd"])} | {usd2(r.get("nvidia_notice_only_usd") or 0)} | '
                     f'{usd2(r["anthropic_counted_usd"])} | {r["anthropic_people"]} |')
        L += ['', '**The control:** the same code, with Anthropic as the employer word, reproduces every Anthropic figure of the sets '
              '(dollars, people, gifts, for all eight): ' + clean(k3[len('PASS  K3 Anthropic control, same code: '):]), '',
              '**What earlier versions printed wrongly** (the measurement\'s reconciliation with the sets as they then stood, and the sets\' '
              'corrections, each in its `audit-nvside/dispositions.tsv` below):', '']
        for l in k5:
            L.append('- ' + clean(l.split('reconciliation ', 1)[1].replace('  << DISAGREES with what the set prints', '')) + '.')
        hh = MT / 'special/huang-hearings'
        for s_, pat in (('banking', 'no one who lists Nvidia'), ('china', '18,069'), ('all', 'no committee named for it')):
            for row in RR.rd(hh / s_ / 'audit-nvside/dispositions.tsv'):
                t = ' — '.join(v for v in row.values() if v)
                if pat in t:
                    L.append(f'- {dict(SETS)[s_]}, correction: ' + clean(t))
                    break
        L.append('')
    LBD = MT / 'special/huang-hearings/lobbyists-both-20261130'
    if (LBD / 'tables/by_member.tsv').exists():
        hh = MT / 'special/huang-hearings'
        short = {'all': 'combined', 'hfac': 'Foreign Affairs', 'hpsci': 'Intelligence', 'china': 'China', 'banking': 'Banking'}
        r4 = {s_: next((r for r in RR.rounds(s_) if r['round'] == 'audit-r4'), None) for s_, _ in SETS}
        if all(r4.values()):
            L += ['## Reader round 4 (Nov. 30, 2026)', '',
                  'Two independent readers per set (numbers and quotations; story and fairness), each reading a copy of the cards with faults '
                  'planted in it (`audit-r4-controls/r4-planted.tsv`).', '',
                  '| Set | Numbers reader: findings | Story reader: findings | Blocking findings, planted faults excepted (fixed) | Planted faults caught | Dispositions |',
                  '|---|---|---|---|---|---|']
            for s_, _ in SETS:
                r = r4[s_]
                vc = {n.split(' ')[1]: f'{k}: ' + ', '.join(f'{c} {v}' for v, c in vv) for n, k, vv in r['readers']}
                L.append(f'| {short[s_]} | {vc.get("N", "–")} | {vc.get("S", "–")} | {r["blocking_real"]} | {r["caught"]} of {r["planted"]} | {r["dispositions"]} |')
            L += ['', 'Each set\'s dispositions are listed under the set below (`audit-r4`).', '']
        rs = RR.rd(LBD / 'tables/by_member.tsv')
        summ = (LBD / 'READ_SUMMARY.txt').read_text(encoding='utf-8')
        rule = re.search(r'Rule \(one rule, both companies, all eight\)\.(.*?)\n\n', summ, re.S).group(1)
        names = {r['member']: r['name'] for r in rs}
        c2 = lambda x: (f'${float(x):,.2f}' if float(x) != int(float(x)) else f'${float(x):,.0f}')
        L += ['## Lobbyists at both companies\' firms, counted the same way (Nov. 30, 2026)', '',
              'The current versions state what lobbyists and the PACs of firms registered to lobby for Anthropic, and for Nvidia, gave the eight. '
              'The measurement is in `data/congress/research/money-trace-20261126/special/huang-hearings/lobbyists-both-20261130/` (`READ_SUMMARY.txt`, '
              '`tables/`, `tools/`, the saved LD-203 and filing responses in `raw/` with `raw/MANIFEST.tsv`).', '',
              '**What was counted:** ' + clean(' '.join(rule.split())), '',
              '| Leader | Anthropic\'s firms: named | other | firm PAC | total (gifts) | Nvidia\'s firms: named | other | firm PAC | total (gifts) |',
              '|---|---|---|---|---|---|---|---|---|']
        tots = [0.0] * 8
        for r in rs:
            v = [r['anthropic_named_usd'], r['anthropic_other_usd'], r['anthropic_firmpac_usd'], r['anthropic_total_usd'],
                 r['nvidia_named_usd'], r['nvidia_other_usd'], r['nvidia_firmpac_usd'], r['nvidia_total_usd']]
            tots = [a + float(b) for a, b in zip(tots, v)]
            L.append(f'| {names[r["member"]]} | {c2(v[0])} | {c2(v[1])} | {c2(v[2])} | {c2(v[3])} ({r["anthropic_total_gifts"]}) | '
                     f'{c2(v[4])} | {c2(v[5])} | {c2(v[6])} | {c2(v[7])} ({r["nvidia_total_gifts"]}) |')
        L.append('| **The eight** | ' + ' | '.join(f'**{c2(round(t, 2))}**' for t in tots) + ' |')
        corr = (LBD / 'READ_SUMMARY_CORRECTION.txt')
        chk = (hh / 'all/tools/checks.py').read_text(encoding='utf-8')
        guards = re.findall(r"check\('(C7[37])', '([^']*)'", chk)
        L += ['', '**A total the measurement\'s summary misstated.** Its summary gives Anthropic\'s side for the eight as $10,000; its own table sums '
              f'to {c2(round(tots[3], 2))} (named {c2(tots[0])} + other {c2(tots[1])}). The correction appended to the summary: '
              + (clean(corr.read_text(encoding='utf-8').strip()) if corr.exists() else '(none)') + ' The cards print the table\'s sum. '
              'The sets cite the summary as it stood before the correction (its sha256 in their `pages/SOURCES.tsv`), so this repository keeps that '
              'version as `READ_SUMMARY.txt` and the correction beside it as `READ_SUMMARY_CORRECTION.txt`. The checks that now guard the figure '
              '(the combined set\'s `tools/checks.py`): ' + '; '.join(f'{k}: {clean(d)}' for k, d in guards) + '.', '',
              '**Limits** (as the cards state them): a lobbyist\'s gift is the lobbyist\'s own money; most of these lobbyists were not named on the '
              'firm\'s filings for that company; firms lobby for many clients; these sums are never added to the employer-listed totals; lobbyists\' '
              'reports for July to December 2026 are due Jan. 30, 2027.', '']
    for s, title in SETS:
        L += [f'## {title}', '', '### Versions', '']
        for head, items in rounds(s):
            L.append(f'- **{clean(head)}**')
            for it in items:
                L.append(f'  - {clean(it)}')
        L.append('')
        for r in RR.rounds(s):
            if not r['has_disp']:
                continue
            d = HH / s / r['round']
            h, rows = disp_rows(d / 'dispositions.tsv')
            what = {'reader round': 'reader round', 'audit': 'audit', 'cross-check': 'cross-check', 'counting rule': 'counting-rule check', 'nvidia side': 'Nvidia\'s side added (the measurement below)'}[r['kind']]
            L += [f'### {r["round"]}: {what}' + (f', {r["date"]}' if r['date'] else '') + f'; {len(rows)} dispositions', '']
            for name, n, vc in r['readers']:
                L.append(f'- {name}: {n} findings: ' + ', '.join(f'{c} {k}' for k, c in vc))
            if r['kind'] == 'reader round':
                L.append(f'- planted controls (faults planted on purpose in the readers\' copies of the cards): {r["planted"]}; '
                         f'caught {r["caught"]}; missed {r["missed"]}')
                for m in r['missed_rows']:
                    L.append('  - missed: ' + clean(' — '.join(v for k, v in m.items() if k not in ('record', 'check') and v)))
                if r['real_wrong_n'] is not None:
                    L.append(f'- wrong numbers reader N reported, other than the planted ones: {r["real_wrong_n"]}')
            for f in r['reverify']:
                rv = RR.rd(d / f)
                res = ', '.join(f'{c} {k}' for k, c in sorted(__import__('collections').Counter(x.get('result', '') for x in rv).items()))
                L.append(f'- re-verification ({r["round"]}/{f}): {len(rv)} numbers re-read from the records: {res}')
            L.append('')
            L += ['| ' + ' | '.join(clean(x) for x in h) + ' |', '|' + '---|' * len(h)]
            for row in rows:
                row = (row + [''] * len(h))[:len(h)]
                L.append('| ' + ' | '.join(clean(x) for x in row) + ' |')
            L.append('')
    t = '\n'.join(L) + '\n'
    if '--check' in sys.argv:
        same = (REPO / 'CHANGES.md').exists() and (REPO / 'CHANGES.md').read_text(encoding='utf-8') == t
        print('build_changes: CHANGES.md ' + ('is current' if same else 'differs'))
        return 0 if same else 1
    (REPO / 'CHANGES.md').write_text(t, encoding='utf-8')
    print(f'build_changes: CHANGES.md written ({len(L)} lines)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
