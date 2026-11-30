"""Write CHANGES.md from each set's ROUNDS.md (what each version set out to do and what failed on the way) and its audits'
dispositions.tsv (every finding that was not a plain confirmation, and what was done about it). Nothing is typed here.
    python3 scripts/build_changes.py [--check]"""
import csv, re, sys
from pathlib import Path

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
         'are in the set\'s `audit*/findings.tsv`). Paths on the owner\'s machine are shortened to the file name. A reader round still in '
         'progress when this copy was made (its folders `audit-r3/`) is not included.', '']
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
    for s, title in SETS:
        L += [f'## {title}', '', '### Versions', '']
        for head, items in rounds(s):
            L.append(f'- **{clean(head)}**')
            for it in items:
                L.append(f'  - {clean(it)}')
        L.append('')
        for d in sorted(p for p in (HH / s).glob('audit*') if p.is_dir()):
            if not (d / 'dispositions.tsv').exists():
                continue
            h, rows = disp_rows(d / 'dispositions.tsv')
            L += [f'### {d.name}: {len(rows)} dispositions', '']
            readers = sorted(x for x in d.iterdir() if x.is_dir() and (x / 'findings.tsv').exists())
            if readers:
                names = {'read_n': 'the numbers reader', 'read_s': 'the story and fairness reader'}
                L.append(f'A round of {len(readers)} independent readers, each reading every card with faults planted in a copy of the cards for a control:')
                for x in readers:
                    fr = list(csv.DictReader(open(x / 'findings.tsv', encoding='utf-8', newline=''), delimiter='\t'))
                    vc = {}
                    for r in fr:
                        v = (r.get('verdict') or '').split(' ')[0].lower() or '(none)'
                        vc[v] = vc.get(v, 0) + 1
                    L.append(f'- {names.get(x.name, x.name)} ({x.name}): {len(fr)} findings: ' + ', '.join(f'{n} {k}' for k, n in sorted(vc.items(), key=lambda t: -t[1])))
                hi = {k: i for i, k in enumerate(h)}
                done_col = next((c for c in ('done', 'disposition', 'what_changed') if c in hi), None)
                if done_col:
                    pc = sum(1 for r in rows if r[hi[done_col]].lower().startswith('planted control, caught'))
                    pn = sum(1 for r in rows if r[hi[done_col]].lower().startswith('planted control') and not r[hi[done_col]].lower().startswith('planted control, caught'))
                    L.append(f'- planted controls caught by the readers: {pc}' + (f'; planted controls not caught: {pn}' if pn else ''))
                L.append('')
            L += [ '| ' + ' | '.join(clean(x) for x in h) + ' |', '|' + '---|' * len(h)]
            for r in rows:
                r = (r + [''] * len(h))[:len(h)]
                L.append('| ' + ' | '.join(clean(x) for x in r) + ' |')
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
