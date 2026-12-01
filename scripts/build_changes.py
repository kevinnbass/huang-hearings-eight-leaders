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
    hh = MT / 'special/huang-hearings'
    short = {'all': 'combined', 'hfac': 'Foreign Affairs', 'hpsci': 'Intelligence', 'china': 'China', 'banking': 'Banking'}
    c2 = lambda x: (f'${float(x):,.2f}' if float(x) != int(float(x)) else f'${float(x):,.0f}')

    def summary_head(p, paras=2):
        """The first paragraphs of a measurement's summary after its title line, as written."""
        t = p.read_text(encoding='utf-8')
        ps = [x for x in re.split(r'\n\s*\n', t) if x.strip()]
        return ' '.join(clean(' '.join(x.split())) for x in ps[1:1 + paras])

    def reader_round(rn, extra=None):
        rr = {s_: next((r for r in RR.rounds(s_) if r['round'] == rn), None) for s_, _ in SETS}
        if not all(rr.values()):
            return
        L.extend([f'## Reader round {rn.split("-r")[-1]} ({rr["all"]["date"] or "Nov. 30, 2026"})', '',
                  'Two independent readers per set (numbers and quotations; story and fairness), each reading a copy of the cards with faults '
                  f'planted in it (`{rn}-controls/{rn.split("-")[1]}-planted.tsv`). "Blocking" is the class the set\'s dispositions give a '
                  'finding (planted faults excepted); every one was fixed in the next version.', '',
                  '| Set | Numbers reader: findings | Story reader: findings | Blocking findings (fixed) | Planted faults caught | Dispositions |',
                  '|---|---|---|---|---|---|'])
        for s_, _ in SETS:
            r = rr[s_]
            vc = {n.split(' ')[1]: f'{k}: ' + ', '.join(f'{c} {v}' for v, c in vv) for n, k, vv in r['readers']}
            L.append(f'| {short[s_]} | {vc.get("N", "–")} | {vc.get("S", "–")} | {r["blocking_real"]} | {r["caught"]} of {r["planted"]} | {r["dispositions"]} |')
        for s_, _ in SETS:
            for m in rr[s_]['missed_rows']:
                L.append('')
                L.append(f'Missed by its reader ({short[s_]}): ' + clean(' — '.join(v for k, v in m.items() if v and k not in ('record', 'check'))))
            for f in rr[s_]['reverify']:
                rv = RR.rd(hh / s_ / rn / f)
                L.append(f'Re-verified after the miss ({short[s_]}, `{rn}/{f}`): {len(rv)} numbers re-read from the records.')
        L.extend(['', f'Each set\'s dispositions are listed under the set below (`{rn}`).', ''])
        if extra:
            extra()

    def lobbyists():
        if not (LBD / 'tables/by_member.tsv').exists():
            return
        rs = RR.rd(LBD / 'tables/by_member.tsv')
        rule = re.search(r'^Rule(?: \(one rule, both companies, all eight\))?\.(.*?)\n\n', (LBD / 'READ_SUMMARY.txt').read_text(encoding='utf-8'), re.S | re.M)
        L.extend(['## Lobbyists at both companies\' firms, counted the same way', '',
                  'Since their round-4 versions the sets state what lobbyists and the registered PACs of firms lobbying for Anthropic, and for Nvidia, '
                  'gave the eight. The measurement is in `data/congress/research/money-trace-20261126/special/huang-hearings/lobbyists-both-20261130/` '
                  '(`READ_SUMMARY.txt`, written by its script; `tables/`; `tools/`; `CHANGES_v2.tsv`; the saved lda.gov responses in `raw/` with '
                  '`raw/MANIFEST.tsv`; the first version\'s tables in `tables-v1/`, the second\'s in `tables-v2/`; `CHANGES_v3.tsv`).', '',
                  '**What is counted:** the rule of v2 (below), with the name test of v3. '
                  + (clean(' '.join(rule.group(1).split())) if rule else 'Its full statement is in `READ_SUMMARY.txt`; v2\'s tables are kept in `tables-v2/`.'), '',
                  '| Leader | Anthropic\'s firms: named | other | firm PAC | with the committees\' reports (gifts) | by the lobbyists\' own reports alone | '
                  'Nvidia\'s firms: named | other | firm PAC | with the committees\' reports (gifts) | by the lobbyists\' own reports alone |',
                  '|---|---|---|---|---|---|---|---|---|---|---|'])
        cols = ['anthropic_named_usd', 'anthropic_other_usd', 'anthropic_firmpac_usd', 'anthropic_total_usd', 'anthropic_lobbyist_reports_basis_usd',
                'nvidia_named_usd', 'nvidia_other_usd', 'nvidia_firmpac_usd', 'nvidia_total_usd', 'nvidia_lobbyist_reports_basis_usd']
        tots = [0.0] * len(cols)
        for r in rs:
            v = [r[c] for c in cols]
            tots = [a + float(b) for a, b in zip(tots, v)]
            cell = [c2(x) for x in v]
            cell[3] += f' ({r["anthropic_total_gifts"]})'; cell[8] += f' ({r["nvidia_total_gifts"]})'
            L.append(f'| {r["name"]} | ' + ' | '.join(cell) + ' |')
        L.append('| **The eight** | ' + ' | '.join(f'**{c2(round(t, 2))}**' for t in tots) + ' |')
        ch = RR.rd(LBD / 'CHANGES_v2.tsv') if (LBD / 'CHANGES_v2.tsv').exists() else []
        grp = lambda pat: [r for r in ch if re.search(pat, r['why'], re.I)]
        L.extend(['', '**The measurement\'s correction (v2).** Its first version (tables kept in `tables-v1/`) was wrong in five ways; '
                  f'`CHANGES_v2.tsv` lists every changed cell and row ({len(ch)}), each with its reason and source:', ''])
        for label, pat in (('an in-kind event cost counted as a firm PAC\'s gift (BGR\'s $973.31 to Meeks, which his campaign paid back as '
                            '"Catering & Venue Rental"); now shown apart', r'reimbursed|in-kind|firm itself reports'),
                           ('a gift dated before the firm\'s registration counted (Matthew Keelen\'s $1,000 to Mast, a day before The Vogel Group\'s '
                            'Nvidia registration by the committee\'s date); now not counted', r'before the firm|registration test'),
                           ('uneven coverage: each committee read to a different end date, and no 48-hour notice read; now one window for all, every '
                            'report and notice on file on Nov. 30, 2026', r'one window|48-hour notice'),
                           ('PAC gifts dated by the receiving committee; now by the PAC\'s own report (ruling R199)', r'R199|dated by the PAC'),
                           ('a total typed into the summary that did not equal the rows ($10,000 for $9,500); the summary is now written by script '
                            'from the tables, and the combined set\'s checks C73 and C77 hold the cards to the sums of `by_member.tsv`', r'typed a total')):
            L.append(f'- {label} ({len(grp(pat))} rows of `CHANGES_v2.tsv`).')
        L.extend(['', '**Limits** (as the cards state them): a lobbyist\'s gift is the lobbyist\'s own money; most of these lobbyists were not named on '
                  'the firm\'s filings for that company; firms lobby for many clients; these sums are never added to the employer-listed totals; '
                  'lobbyists\' reports for July to December 2026 are due Jan. 30, 2027.', ''])

    def round7():
        # reader round 7, the two re-measurements the round-7 versions rest on, and the rule on fitting a card's height
        reader_round('audit-r7')
        L.extend(['## Two re-measurements in the round-7 versions', ''])
        if (LBD / 'CHANGES_v3.tsv').exists() and (LBD / 'tables-v2/by_member.tsv').exists():
            c3 = RR.rd(LBD / 'CHANGES_v3.tsv')
            v2 = {r['member']: r for r in RR.rd(LBD / 'tables-v2/by_member.tsv')}
            v3 = {r['member']: r for r in RR.rd(LBD / 'tables/by_member.tsv')}
            new = [r for r in c3 if r['field'] == 'row' and r['old'] == '(none)']
            moved = [(m, k) for m in v3 for k in ('anthropic_total_usd', 'nvidia_total_usd') if m in v2 and v2[m][k] != v3[m][k]]
            t8 = lambda d, k: sum(float(r[k]) for r in d.values())
            idt = [x for x in RR.rd(LBD / 'tables/in_doubt.tsv') if x['decision'] == 'in doubt']
            L.extend(['### Lobbyists\' gifts, v3: a name test that split a hyphenated surname', '',
                      'What was wrong: v2 matched a committee\'s line to a lobbyist only when every space-separated part of the roster surname '
                      'appeared among the parts of the surname as filed. A double surname filed without its hyphen or space (CARLYODER for Carl-Yoder), '
                      'split, truncated, or a first name filed in a short form could not match, so such a gift was never read as a lobbyist\'s. '
                      'v3 (`lobbyists-both-20261130/tools/namematch3.py`) compares names with punctuation and spaces removed, double surnames in '
                      'either order or in part, truncations, and short forms, and counts a match only with a tie on the line itself (employer or '
                      'occupation naming the firm, or a lobbying occupation with an LD-203 under the firm that year; `tools/decide3.py`).', '',
                      f'What changed: {len(new)} gift{"s" if len(new) != 1 else ""} added ('
                      + '; '.join(f"{c2(r['key'].split(' | ')[2])} to {r['key'].split(' | ')[0].title()}, {r['key'].split(' | ')[3]}, {dict(nvidia="Nvidia's", anthropic="Anthropic's")[r['key'].split(' | ')[4]]} side" for r in new)
                      + f'); the totals that moved: ' + '; '.join(f"{v3[m]['name']}, {k.split('_')[0].title()}\'s firms {c2(v2[m][k])} to {c2(v3[m][k])}" for m, k in moved)
                      + f'; the eight from Nvidia\'s firms {c2(t8(v2, "nvidia_total_usd"))} to {c2(t8(v3, "nvidia_total_usd"))}. '
                      f'{len(idt)} lines whose names match but whose filings show no tie to the firm are listed in `tables/in_doubt.tsv` and not counted. '
                      f'Every changed cell is in `CHANGES_v3.tsv` ({len(c3)} rows).', ''])
        C3p = MT / 'special/huang-hearings/nvidia-side-20261130/spelling-v2/committees-v3/by_member_v3.tsv'
        if C3p.exists():
            c3 = {(r['company'], r['member']): r for r in RR.rd(C3p)}
            wa, e8 = c3[('nvidia', 'warren')], c3[('nvidia', 'the eight')]
            L.extend(['### Earlier election cycles over every committee (`.../nvidia-side-20261130/spelling-v2/committees-v3/`)', '',
                      'What was wrong: the earlier-years figure (2020–2024 election cycles) counted, for each leader, only the committees on the '
                      'measurement\'s list of 2025–26; for Warren that was her Senate committee alone, leaving out Warren for President, Inc. '
                      'The re-measurement lists every committee of the eight from the FEC\'s own linkage, committee and transfer files (`committees.tsv`) '
                      'and adds the lines on the committees not listed before (`added_lines.tsv`).', '',
                      f'What changed: people who list Nvidia gave Warren {c2(wa["p2020_24_current_list"])} on the old list and '
                      f'{c2(wa["p2020_24_with_added"])} on every committee ({wa["p2020_24_gifts_with_added"]} gifts from {wa["p2020_24_people_with_added"]} people, '
                      f'{c2(wa["p2020_24_added_committees"])} of it to {wa["added_committees_with_lines"].title().replace(" For ", " for ")}); the eight '
                      f'{c2(e8["p2020_24_current_list"])} to {c2(e8["p2020_24_with_added"])} from {e8["p2020_24_people_with_added"]} people. '
                      'People who list Anthropic gave none of the eight anything in those years, on any committee. The 2025–26 figures did not change.', ''])
        L.extend(['### A rule on fitting a card\'s height', '',
                  'From the round-7 versions on, when a card runs past its fixed height a whole block is moved to another card (or into the '
                  'sources), never trimmed: no approved sentence is cut short or dropped, and type is never made smaller to fit. Each set\'s '
                  '`ROUNDS.md` lists what it moved in that round.', ''])

    def measurements():
        L.extend(['## Three measurements the round-6 versions rest on', ''])
        cb = MT / 'special/chip-bills-gap-20261130'
        if (cb / 'leaders.tsv').exists():
            ld, bills, contra = RR.rd(cb / 'leaders.tsv'), RR.rd(cb / 'bills.tsv'), RR.rd(cb / 'contradictions.tsv')
            L.extend(['### Chip-export bills (`data/congress/research/money-trace-20261126/special/chip-bills-gap-20261130/`)', '',
                      summary_head(cb / 'READ_SUMMARY.txt', 1), '',
                      f'Found: {sum(1 for r in bills if r.get("class") == "in")} chip-export measures in all (`bills.tsv`, class "in"; '
                      f'{sum(1 for r in bills if r.get("class") == "borderline")} more borderline, listed apart); '
                      f'{len(ld)} sponsor or cosponsor rows for the eight ({len({r["bill"] for r in ld})} measures; `leaders.tsv`, with the number of '
                      'reports of each company naming each); '
                      f'{sum(1 for r in contra if r.get("true_false") == "false")} sentences the sets printed that it shows false, each with its correction '
                      '(`contradictions.tsv`). The README\'s table of chip-export bills is drawn from `leaders.tsv`.', ''])
        sp = MT / 'special/huang-hearings/nvidia-side-20261130/spelling-v2'
        if (sp / 'by_member_v2.tsv').exists():
            bm = {r['member']: r for r in RR.rd(sp / 'by_member_v2.tsv')}
            rf = [r for r in RR.rd(sp / 'refunds.tsv') if r['company'] == 'nvidia' and r['nets'].startswith('netted')]; nl = RR.rd(sp / 'new_lines.tsv')
            L.extend(['### Nvidia spellings and refunds (`.../nvidia-side-20261130/spelling-v2/`)', '',
                      summary_head(sp / 'READ_SUMMARY.txt', 1), '',
                      f'Result: {len(nl)} lines added (misspelt employers, and lines first filed as Nvidia and amended later, counted by the first filing, '
                      f'ruling R11); {len(rf)} refund(s) netted. Warren 2025-26: {c2(bm["warren"]["p2526_printed_measurement"])} before, '
                      f'{c2(bm["warren"]["p2526_corrected"])} now, from {bm["warren"]["p2526_people"]} people; the eight: '
                      f'{c2(bm["the eight"]["p2526_printed_measurement"])} before, {c2(bm["the eight"]["p2526_corrected"])} now, '
                      f'from {bm["the eight"]["p2526_people"]} people. Its Anthropic control: the same code reproduces every Anthropic figure '
                      '(`anthropic_2526_control`).', ''])
        ec = MT / 'special/employer-conflicts-reverse-20261130'
        if (ec / 'conflicts.tsv').exists():
            co, cs = RR.rd(ec / 'conflicts.tsv'), RR.rd(ec / 'card_sentences.tsv')
            r201 = next((r for r in RR.rd(MT / 'rulings.tsv') if r['id'] == 'R201'), None)
            eight = {'mast', 'meeks', 'crawford', 'himes', 'moolenaar', 'khanna', 'scott', 'warren'}
            L.extend(['### Employers on two filings (`data/congress/research/money-trace-20261126/special/employer-conflicts-reverse-20261130/`)', '',
                      '**Ruling R201:** ' + (clean(r201['rule']) if r201 else '(not on file)'), '',
                      f'The measurement pairs each counted gift with the other filing of the same gift (the conduit\'s earmark or the committee\'s line) '
                      f'and compares the employers: {len(co)} rows in `conflicts.tsv` across Congress, '
                      f'{sum(1 for r in co if r.get("member_key") in eight)} of them for the eight; `card_sentences.tsv` gives the two-filings sentence '
                      f'a card prints for each ({len(cs)} rows).', ''])

    reader_round('audit-r4')
    reader_round('audit-r5')
    lobbyists()
    reader_round('audit-r6')
    measurements()
    round7()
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
