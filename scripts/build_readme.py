"""Write README.md from docs/README.template.md. Every number and date comes from the sets' tables, their built card text, the
audits' tables or data/MANIFEST.tsv; nothing is typed here.   python3 scripts/build_readme.py [--check]
--check: exit 1 if README.md differs from what the template gives (nothing is written)."""
import collections, csv, html, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
HH = REPO / 'data/congress/research/money-trace-20261126/special/huang-hearings'
SETS = ['all', 'hfac', 'hpsci', 'china', 'banking']
NAMES = {'all': 'All eight', 'hfac': 'House Foreign Affairs', 'hpsci': 'House Intelligence', 'china': 'Select Committee on the CCP', 'banking': 'Senate Banking'}
csv.field_size_limit(10 ** 9)


def rd(p):
    return list(csv.DictReader(open(p, encoding='utf-8', newline=''), delimiter='\t'))


def usd(x):
    return f'${float(x):,.0f}' if float(x) == int(float(x)) else f'${float(x):,.2f}'


def headlines(s):
    rows = rd(HH / s / 'build' / 'cards_text.tsv')
    story = {r['card']: r['headline'] for r in rd(HH / s / 'story.tsv')}
    out = {}
    for r in rows:
        c = r['card']
        if 'kind' in r:
            if r['kind'] == 'headline':
                out[c] = r['text']
        elif r.get('headline'):
            out.setdefault(c, r['headline'])
    for c in story:
        if not out.get(c):
            out[c] = story[c]
    n = len(sorted((HH / s / 'build').glob(f'{s}-*.html')))
    return [(i, out.get(str(i), '')) for i in range(1, n + 1)]


def grid(s, per_row=4):
    hl = headlines(s)
    cells = []
    for i, h in hl:
        alt = html.escape(f'Card {i} of {len(hl)}: {h}', quote=True)
        cells.append(f'<td width="25%" valign="top"><a href="cards/{s}/{i:02d}.png"><img src="cards/{s}/{i:02d}.png" width="200" alt="{alt}"></a>'
                     f'<br><sub><b>{i}.</b> {html.escape(h)}</sub></td>')
    rows = ['<tr>' + ''.join(cells[k:k + per_row]) + '</tr>' for k in range(0, len(cells), per_row)]
    return '<table>\n' + '\n'.join(rows) + '\n</table>'


def and_join(xs):
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]


def status_line():
    """The status line, from the files: what each set has been through (its audit folders), the reader round running now
    (docs/IN_PROGRESS.tsv, written by the import) and the reports still to come (the Nvidia-side measurement's log of rounds)."""
    sys.path.insert(0, str(REPO / 'scripts'))
    import reader_rounds as RR
    order = ['all', 'hfac', 'hpsci', 'china', 'banking']
    short = {'all': 'combined', 'hfac': 'Foreign Affairs', 'hpsci': 'Intelligence', 'china': 'China', 'banking': 'Banking'}
    rs = {s: RR.rounds(s) for s in order}
    nread = {s: sum(1 for r in rs[s] if r['kind'] == 'reader round') for s in order}
    words = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten'}
    xc = collections.Counter(x.strip() for r in rd(HH / 'xcheck-20261130' / 'xcheck.tsv') for x in r['set'].split(';'))
    r200 = [s for s in order if any(r['round'] == 'audit-r200' for r in rs[s])]
    nv = [s for s in order if any(r['kind'] == 'nvidia side' for r in rs[s])]
    reads = ', '.join(f'{short[s]} {words.get(nread[s], nread[s])}' for s in order)
    lead = (('all five sets' if all(xc.get(s) for s in order) else ', '.join(short[s] for s in order if xc.get(s)))
            + f' have been through the cross-check and rounds of two independent readers each ({reads});'
            + ' the reattribution rule was applied to all (it changed the ' + and_join([short[s] for s in r200]) + ' sets); and '
            + ('all five now state' if len(nv) == 5 else ', '.join(short[s] for s in nv) + ' now state')
            + ' what people who list Nvidia as their employer gave, beside Anthropic\'s.**')
    ip = rd(REPO / 'docs' / 'IN_PROGRESS.tsv') if (REPO / 'docs' / 'IN_PROGRESS.tsv').exists() else []
    out = [lead]
    # the last two reader rounds every set has had: blocking findings the dispositions class as such (planted faults excepted), all fixed
    # in these versions, and the planted faults caught and missed
    num = lambda r: int(re.sub(r'\D', '', r['round']) or 0) if re.fullmatch(r'audit-r\d+', r['round']) else -1
    done_rounds = sorted({num(r) for s in order for r in rs[s] if r['kind'] == 'reader round' and num(r) > 0
                          and all(any(num(x) == num(r) for x in rs[t] if x['kind'] == 'reader round') for t in order)})
    for last in done_rounds[-2:]:
        lr = {s: next(r for r in rs[s] if r['kind'] == 'reader round' and num(r) == last) for s in order}
        bl = ', '.join(f'{short[s]} {lr[s]["blocking_real"]}' for s in order)
        pl, mi = sum(lr[s]['planted'] for s in order), sum(lr[s]['missed'] for s in order)
        ms = '; '.join(f'{short[s]} {lr[s]["missed"]}' for s in order if lr[s]['missed'])
        out.append(f'Reader round {last}: blocking findings, planted faults excepted, {bl}, each fixed in these versions; '
                   + (f'every planted fault caught ({pl} of {pl}).' if not mi else f'{pl - mi} of {pl} planted faults caught (missed: {ms}).'))
    # a round still running for some sets that others have finished (their versions here include it)
    ahead = [(s, r) for s in order for r in rs[s] if r['kind'] == 'reader round' and num(r) > (done_rounds[-1] if done_rounds else 0)]
    for s, r in ahead:
        dsp = rd(HH / s / r['round'] / 'dispositions.tsv')
        blk = [x for x in dsp if 'BLOCKING' in x['class'] and 'planted' not in x['class']]
        uniq = [x for x in blk if 'same as' not in x['class']]
        both = len(blk) - len(uniq)
        out.append(f'The {short[s]} set has finished reader round {num(r)}: {len(uniq)} blocking fault{"s" if len(uniq) != 1 else ""}'
                   + (f' ({"found by both readers" if both == len(uniq) == 1 else f"{both} found by both readers"})' if both else '')
                   + f', fixed in its version here; {r["caught"]} of {r["planted"]} planted faults caught.')
    if ip:
        folders = sorted({r['folder'] for r in ip})
        sets = [s for s in order if any(r['set'] == s for r in ip)]
        n = ', '.join(f'`{f}`' for f in folders)
        out.append(f'Reader round {", ".join(f.split("-r")[-1] for f in folders)} of '
                   + ('all five sets' if len(sets) == 5 else ', '.join(short[s] for s in sets))
                   + f' is running now on these versions ({n}); it is not included here, and its fixes will follow.')
    nr = HH / 'nvidia-side-20261130' / 'ROUNDS.md'
    due = re.findall(r'post-general reports? \(due ([A-Z][a-z]+\.? \d+, \d{4})\)', nr.read_text(encoding='utf-8')) if nr.exists() else []
    if due:
        out.append(f'Still to come: the committees\' post-general reports, due {due[-1]}, which may add gifts for either company.')
    return ' '.join(out)


def rank_of(r):
    """From the rank columns (rank, rank_of, rank_tied), not rank_text: the project's printed rank text was not refreshed by the
    round that applied the reattribution rule (the cards print the rank column)."""
    if float(r['counted_usd'] or 0) == 0 or not r['rank']:
        return '–'
    who = 'House members' if r['chamber'] == 'H' else 'senators'
    return f"#{r['rank']}{' (tied)' if (r.get('rank_tied') or '').strip() not in ('', '0', 'no', 'False') else ''} of all {r['rank_of']} {who}"


def card_text(s):
    return '\n'.join(r['text'] for r in rd(HH / s / 'build' / 'cards_text.tsv'))


def one(rx, text, what):
    m = re.search(rx, text)
    if not m:
        raise SystemExit(f'build_readme: {what} not found in the card text')
    return m.group(1)


def main():
    t = (REPO / 'docs' / 'README.template.md').read_text(encoding='utf-8')
    mem = rd(HH / 'all' / 'tables' / 'members.tsv')
    F = {r['key']: r['value'] for r in rd(HH / 'all' / 'tables' / 'facts.tsv')}
    allt = card_text('all')
    vals = {}
    # status and versions
    imp = rd(REPO / 'IMPORT_MANIFEST.tsv')
    ver = {}
    for r in imp:
        ver.setdefault(r['set'], r['version'])
    vals['VERSIONS'] = ', '.join(f'{NAMES[s]} {ver.get(s, "?")}' for s in ['hfac', 'hpsci', 'china', 'banking', 'all'])
    vals['STATUS'] = status_line()
    for s in SETS:
        vals[f'CARDS:{s}'] = grid(s)
    vals['N_ALL'] = str(len(headlines('all')))
    # the leaders
    # Nvidia-employer figures: the corrected measurement (spelling-v2: misspelt employers added, refunds netted), 2025-26
    NV2 = HH / 'nvidia-side-20261130' / 'spelling-v2'
    nv_all = {r['member']: r for r in rd(NV2 / 'by_member_v2.tsv')}
    nvm = {k: v for k, v in nv_all.items() if k != 'the eight'}

    def cents(x):
        x = float(x)
        return f'${x:,.0f}' if x == int(x) else f'${x:,.2f}'

    def nvcell(k):
        r = nvm[k]
        return cents(r['p2526_corrected']) + (f" from {r['p2526_people']} people" if int(r['p2526_people']) else '')
    lines = ['| Committee | Post | Leader | From people who list Anthropic as employer | People | From people who list Nvidia as employer | Rank in chamber | Their bills named in Anthropic’s lobbying reports |',
             '|---|---|---|---|---|---|---|---|']
    for r in mem:
        lines.append(f"| {r['committee']} | {r['title_as_listed']} | {r['name']} ({r['party']}-{r['state']}) | {usd(r['counted_usd'])} | {r['people']} | "
                     f"{nvcell(r['key'])} | {rank_of(r)} | {F.get('bills_' + r['key'], '–')} |")
    nv_total = sum(float(r['p2526_corrected']) for r in nvm.values())
    assert abs(nv_total - float(nv_all['the eight']['p2526_corrected'])) < .01, 'the eight row disagrees with the member rows'
    LB = HH / 'lobbyists-both-20261130' / 'tables' / 'by_member.tsv'
    lb = {r['member']: r for r in rd(LB)}
    lt = ['| Leader | Anthropic\'s firms: with the committees\' reports | by the lobbyists\' own reports alone | Nvidia\'s firms: with the committees\' reports | by the lobbyists\' own reports alone |',
          '|---|---|---|---|---|']
    tot = [0.0] * 4
    for r in mem:
        x = lb[r['key']]
        v = [x['anthropic_total_usd'], x['anthropic_lobbyist_reports_basis_usd'], x['nvidia_total_usd'], x['nvidia_lobbyist_reports_basis_usd']]
        tot = [a + float(b) for a, b in zip(tot, v)]
        g = lambda u, n: cents(u) + (f' ({n} gift{"s" if int(n) != 1 else ""})' if int(n) else '')
        lt.append(f"| {r['name']} | {g(v[0], x['anthropic_total_gifts'])} | {cents(v[1])} | {g(v[2], x['nvidia_total_gifts'])} | {cents(v[3])} |")
    lt.append('| **The eight** | ' + ' | '.join(f'**{cents(round(t, 2))}**' for t in tot) + ' |')
    vals['LOBBYISTS'] = '\n'.join(lt)
    # lines whose name matches a lobbyist but whose filing shows no tie to the firm: in doubt, not counted (tables/in_doubt.tsv, decision exactly 'in doubt')
    idt = [x for x in rd(HH / 'lobbyists-both-20261130' / 'tables' / 'in_doubt.tsv') if x['decision'] == 'in doubt']
    words = {1: 'One line', 2: 'Two lines', 3: 'Three lines', 4: 'Four lines', 5: 'Five lines', 6: 'Six lines'}
    side = lambda c: sum(1 for x in idt if x['company'] == c)
    vals['LOB_DOUBT'] = (f"{words.get(len(idt), f'{len(idt)} lines')} to the eight ({cents(round(sum(float(x['amount']) for x in idt), 2))}; "
                         f"{side('nvidia')} on Nvidia's side, {side('anthropic')} on Anthropic's) carry a name that matches one of these lobbyists but nothing on the "
                         "filing that ties the giver to the firm; they are in doubt and not counted (`tables/in_doubt.tsv`).") if idt else ''
    # earlier election cycles, every committee of each leader (spelling-v2/committees-v3/by_member_v3.tsv)
    C3 = {(r['company'], r['member']): r for r in rd(NV2 / 'committees-v3' / 'by_member_v3.tsv')}
    wa, e8 = C3[('nvidia', 'warren')], C3[('nvidia', 'the eight')]
    an8 = C3[('anthropic', 'the eight')]
    assert float(an8['p2020_24_with_added']) == 0, 'people who list Anthropic gave the eight something in 2020-2024: the sentence must change'
    vals['EARLIER'] = (f"Earlier election cycles (2020–2024), counted over every committee of each leader: people who list Nvidia gave the eight "
                       f"{cents(e8['p2020_24_with_added'])} from {e8['p2020_24_people_with_added']} people, {cents(wa['p2020_24_with_added'])} of it to Warren "
                       f"({cents(wa['p2020_24_current_list'])} to her Senate campaign and {cents(wa['p2020_24_added_committees'])} to "
                       f"{wa['added_committees_with_lines'].title().replace(' For ', ' for ')}); people who list Anthropic gave them nothing. These years are kept apart "
                       "from the 2025–26 figures above (`data/congress/research/money-trace-20261126/special/huang-hearings/nvidia-side-20261130/spelling-v2/committees-v3/by_member_v3.tsv`).")
    # chip-export bills each leader sponsors or cosponsors, and how many lobbying reports of each company name each (its bill or companion)
    CB = REPO / 'data/congress/research/money-trace-20261126/special/chip-bills-gap-20261130/leaders.tsv'
    cb = rd(CB)
    ct = ['| Leader | Chip-export bills (role) | Named in Anthropic\'s reports | Named in Nvidia\'s reports |', '|---|---|---|---|']
    for r in mem:
        rows = [x for x in cb if x['leader'] == r['key']]
        if not rows:
            ct.append(f"| {r['name']} | none | – | – |")
            continue
        def bname(x):
            n = x['title'] if len(x['title']) < 60 else x['family']
            n = n[len(x['bill']):].strip() if n.startswith(x['bill']) else n
            role = 'original cosponsor' if x['role'] == 'cosponsor (original)' else x['role']
            return f"{x['bill']} {n} ({role})"
        bills = '; '.join(bname(x) for x in rows)
        ct.append(f"| {r['name']} | {bills} | " + '; '.join(x['anthropic_reports_naming_family'] for x in rows) + ' | '
                  + '; '.join(x['nvidia_reports_naming_family'] for x in rows) + ' |')
    vals['CHIP_BILLS'] = '\n'.join(ct)
    vals['CHIP_N'] = str(len({x['bill'] for x in cb}))
    # known faults in these versions (docs/KNOWN_ISSUES.tsv, kept by hand): a section under the status paragraph, and a pointer under
    # the lobbyist table to the rows that touch lobbyist figures; both omitted when the file is absent or empty
    kp = REPO / 'docs' / 'KNOWN_ISSUES.tsv'
    ki = list(csv.DictReader(open(kp, encoding='utf-8', newline=''), delimiter='\t', quoting=csv.QUOTE_NONE)) if kp.exists() else []
    setname = lambda x: ', '.join(NAMES.get(y, {'all sets': 'All five sets'}.get(y, y)) for y in x.split(', '))

    def touches_lobbyists(r):
        if re.search(r'lobbyist', r['issue'] + ' ' + r['card'], re.I):
            return True
        if r['set'] in SETS and r['card'].isdigit():
            hl = {int(x['card']): x for x in rd(HH / r['set'] / 'build' / 'cards_text.tsv')}.get(int(r['card']))
            return bool(hl and re.search(r'lobbyist', hl.get('headline', '') or hl.get('text', '')[:300], re.I))
        return False
    if ki:
        kt = ['', '## Known faults in these versions', '',
              f'What is known and not yet fixed in the versions in this copy ({len(ki)}; from [`docs/KNOWN_ISSUES.tsv`](docs/KNOWN_ISSUES.tsv)): '
              'faults found by a reader round, and limits that only later filings can lift. Read a card with the rows that touch it.', '',
              '| Set | Version | Card | Fault | Status | Found by |', '|---|---|---|---|---|---|']
        for i, r in enumerate(ki, 1):
            cell = lambda v: (v or '').replace('|', '\\|').replace('\n', ' ').strip()
            kt.append(f"| {cell(setname(r['set']))} | {cell(r['version'])} | {cell(r['card'])} | {cell(r['issue'])} | {cell(r['status'])} | {cell(r['found_by'])} |")
        vals['KNOWN_FAULTS'] = '\n'.join(kt) + '\n'
        lob = [i for i, r in enumerate(ki, 1) if touches_lobbyists(r)]
        vals['LOB_FAULTS'] = (f'\n\n**Known faults touching these figures:** {len(lob)} of the {len(ki)} rows in '
                              '[Known faults in these versions](#known-faults-in-these-versions) (rows ' + ', '.join(map(str, lob)) + ' of that table).').replace('(rows ' + str(lob[0]) + ' of', '(row ' + str(lob[0]) + ' of') if lob else ''
    else:
        vals['KNOWN_FAULTS'] = ''
        vals['LOB_FAULTS'] = ''
    common = None
    for s_ in SETS:
        ss = {m.strip() for m in re.findall(r'[^.]*\$200[^.]*\.', card_text(s_))}
        common = ss if common is None else common & ss
    if not common or len(common) != 1:
        raise SystemExit(f'build_readme: the five sets do not print one common small-gift sentence ({len(common or [])} in common)')
    vals['SMALL_GIFT'] = next(iter(common))
    vals['NV_TOTAL'] = f'${nv_total:,.0f}'
    vals['NV_PEOPLE'] = nv_all['the eight']['p2526_people']
    vals['NV_WITH'] = str(sum(1 for r in nvm.values() if float(r['p2526_corrected'])))
    vals['LEADERS'] = '\n'.join(lines)
    vals['TOTAL'] = usd(F['all_usd']); vals['N_GIFTS'] = F['gifts_n']; vals['N_PEOPLE'] = F['people_n']
    words = {1: 'One', 2: 'Two', 3: 'Three', 4: 'Four', 5: 'Five', 6: 'Six', 7: 'Seven', 8: 'Eight'}
    vals['N_WITH'] = words[int(float(F['with_money_n']))]
    vals['N_BILLS'] = F['bills_n']; vals['N_REPORTS'] = F['reports_n']
    vals['FILED'] = one(r'FEC filings on file ([A-Z][a-z]+\.? \d+, \d{4})', allt, 'filing date')
    vals['LOBBY_THROUGH'] = one(r'through the (\w+ quarter of \d{4})', allt, 'lobbying quarter')
    vals['POSTS_WINDOW'] = one(r'members’ posts on X \(([^)]*)\)', allt, 'posts window')
    due = sorted({m.strip() for s in SETS for m in re.findall(r'(?:^|[.;] )([^.;]*post-general reports?[^.;]*?due (?:Dec|Jan|Feb)\. \d+(?:, \d{4})?)', card_text(s))})
    vals['STILL_TO_COME'] = '\n'.join(f'  - "{d}" ({", ".join(NAMES[s] for s in SETS if d in card_text(s))} set)' for d in due) or '  - none stated'
    vals['PYVER'] = 'Python ' + sys.version.split()[0]
    # checks
    cl = ['| Set | Checks | Failed |', '|---|---|---|']
    for s in SETS:
        cf = next(p for p in (HH / s / 'build' / 'checks' / 'checks_result.tsv', HH / s / 'build' / 'checks' / 'checks.tsv') if p.exists())
        st = [next((v for v in row if v in ('PASS', 'FAIL')), None) for row in csv.reader(open(cf, encoding='utf-8', newline=''), delimiter='\t')]
        st = [x for x in st if x]
        cl.append(f'| {NAMES[s]} | {len(st)} | {sum(1 for x in st if x != "PASS")} |')
    vals['CHECKS'] = '\n'.join(cl)
    # sources
    man = rd(REPO / 'data' / 'MANIFEST.tsv')
    kinds = collections.OrderedDict()

    def kind(r):
        p, src = r['path'], r['source']
        if p.endswith('.fec'):
            return 'FEC filings (docquery.fec.gov)'
        if '/ld2-' in p or 'lda.gov' in src or '/lda/' in p:
            return 'Senate lobbying reports and contribution reports (lda.senate.gov)'
        if 'BILLSTATUS' in p or '/bill-h' in p:
            return 'Bill status records (govinfo.gov)'
        if 'posts_all' in p:
            return 'Posts on X by members of Congress (the project’s collection)'
        if p.startswith('data/huang-three-chairmen-ties'):
            return 'Files of the published three-chairmen repository'
        if p.startswith('data/nvidia'):
            return 'Tables of the owner’s Nvidia project'
        if r['mode'] == 'generated' or p.endswith('.py'):
            return 'Code: two stand-ins written by the import, one project script'
        return 'Tables of the project (built from the records above)'
    for r in man:
        k = kind(r)
        kinds.setdefault(k, collections.Counter())
        kinds[k][r['mode']] += 1
        kinds[k]['_bytes'] += int(r['bytes'])
    sl = ['| Kind | Files | Kept | Size here |', '|---|---|---|---|']
    for k, c in kinds.items():
        kept = ', '.join(f'{n} {m.replace("_", " ")}' for m, n in sorted(c.items()) if m != '_bytes')
        sl.append(f'| {k} | {sum(n for m, n in c.items() if m != "_bytes")} | {kept} | {c["_bytes"] / 1e6:.1f} MB |')
    pages = sum(len(rd(HH / s / 'pages' / 'SOURCES.tsv')) for s in SETS if (HH / s / 'pages' / 'SOURCES.tsv').exists())
    sl.append(f'| Saved official pages of the sets (letters, releases, transcripts, filings), in each set’s `pages/` | {pages} rows in the sets’ `pages/SOURCES.tsv` (all saved pages) | whole, with sha256 | |')
    exr = [(s, r) for s in SETS if (HH / s / 'EXCERPTS.tsv').exists() for r in rd(HH / s / 'EXCERPTS.tsv')]
    kinds_ex = collections.Counter(re.sub(r'\s*\(.*', '', r['kind']) for s, r in exr)
    vals['EXCERPTS'] = (f'{len(exr)} saved pages in the five sets are kept as excerpts (' + ', '.join(f'{n} {k}' for k, n in kinds_ex.most_common()) +
                        f'), with {sum(int(r["passages"] or 0) for s, r in exr)} passages in all; whole, they were '
                        f'{sum(int(r["full_bytes"]) for s, r in exr) / 1e6:.1f} MB.')
    sl.append(f'| News reports and organisations’ pages, in the sets’ `pages/` | {len(exr)} | excerpts (see below) | '
              f'{sum(int(r["excerpt_bytes"]) for s, r in exr) / 1e6:.2f} MB |')
    vals['SOURCES'] = ('Modes: *whole* = the file as saved; *fec lines* = only the lines the build reads; *grep* = only the lines naming a word the build '
                       'looks for; *sqlite subset* = six tables of a 1.1 GB database; *scrub scratch* = the file with the owner’s scratch paths replaced.\n\n'
                       + '\n'.join(sl))
    # audits
    al = ['Audits by one auditor, the check of the reattribution rule, and the cross-check\'s dispositions:', '',
          '| Set | Folder | Findings | Confirmed | Wording | Wrong | Other | Dispositions |', '|---|---|---|---|---|---|---|---|']
    for s in SETS:
        for d in sorted(p for p in (HH / s).glob('audit*') if p.is_dir()):
            if any(x.is_dir() and (x / 'findings.tsv').exists() for x in d.iterdir()):
                continue                      # a reader round: in the table above
            f = d / 'findings.tsv'
            disp = len(rd(d / 'dispositions.tsv')) if (d / 'dispositions.tsv').exists() else 0
            if not f.exists():
                al.append(f'| {NAMES[s]} | `{d.name}` | – | – | – | – | – | {disp} |')
                continue
            c = collections.Counter((r.get('verdict') or '').split(' ')[0].lower() for r in rd(f))
            n = sum(c.values())
            al.append(f'| {NAMES[s]} | `{d.name}` | {n} | {c["confirmed"]} | {c["wording"]} | {c["wrong"]} | {n - c["confirmed"] - c["wording"] - c["wrong"]} | {disp} |')
    vals['AUDITS'] = '\n'.join(al)
    sys.path.insert(0, str(REPO / 'scripts'))
    import reader_rounds as RR
    vt = ['| Set | Version in this copy | Versions before it | Audits by one auditor | Reader rounds |', '|---|---|---|---|---|']
    rl = ['Reader rounds (two independent readers each; dates are when the readers finished, in UTC):', '',
          '| Set | Round | Date | Numbers reader: findings by verdict | Story reader: findings by verdict | Planted faults caught | Wrong numbers found (not planted) | Dispositions |',
          '|---|---|---|---|---|---|---|---|']
    for s in ['all', 'hfac', 'hpsci', 'china', 'banking']:
        rs = RR.rounds(s)
        v = ver.get(s, '?')
        n = int(v[1:].split('.')[0]) if v.startswith('v') else 0
        vt.append(f'| {NAMES[s]} | {v} | ' + (', '.join(f'v{i}' for i in range(1, n)) or '–') + ' | '
                  + str(sum(1 for r in rs if r['kind'] == 'audit')) + ' | ' + str(sum(1 for r in rs if r['kind'] == 'reader round')) + ' |')
        for r in rs:
            if r['kind'] != 'reader round':
                continue
            vc = {name.split(' ')[1]: ', '.join(f'{c} {k}' for k, c in v_) for name, _, v_ in r['readers']}
            miss = '' if not r['missed'] else f' (missed {r["missed"]}; the card was then re-verified number by number)' if r['reverify'] else f' (missed {r["missed"]})'
            rl.append(f'| {NAMES[s]} | `{r["round"]}` | {r["date"]} | {vc.get("N", "–")} | {vc.get("S", "–")} | {r["caught"]} of {r["planted"]}{miss} | '
                      f'{r["real_wrong_n"] if r["real_wrong_n"] is not None else "–"} | {r["dispositions"]} |')
    vals['VERSION_TABLE'] = '\n'.join(vt)
    vals['READER_ROUNDS'] = '\n'.join(rl)
    xc = rd(HH / 'xcheck-20261130' / 'xcheck.tsv')
    vc = collections.Counter()
    for r in xc:
        v = r['verdict'].strip('"').lower()
        vc['agree' if v.startswith('agree') else 'are both right on different bases' if v.startswith('both right') else
           'found the set wrong and the other record right (each set corrects these in its next version)' if v.startswith('b right') else
           'could not be decided from the records' if v.startswith('cannot') else 'other'] += 1
    per = collections.Counter(s.strip() for r in xc for s in r['set'].split(';'))
    vals['XCHECK'] = (f'The cross-check of Nov. 30, 2026 set {len(xc)} statements of the sets beside what another set or the three-chairmen repository says '
                      'about the same thing, and read the primary record for each: ' + '; '.join(f'{n} {k}' for k, n in vc.most_common()) + '. Rows per set: '
                      + ', '.join(f'{NAMES.get(k, k)} {n}' for k, n in sorted(per.items())) + '. Each row and what the set did about it is in '
                      '`data/congress/research/money-trace-20261126/special/huang-hearings/xcheck-20261130/xcheck.tsv` and the sets’ `audit-xcheck/dispositions.tsv`.')
    for k, v in vals.items():
        t = t.replace('{{' + k + '}}', str(v))
    left = re.findall(r'\{\{[^}]+\}\}', t)
    if left:
        raise SystemExit(f'build_readme: unfilled {left}')
    if '--check' in sys.argv:
        same = (REPO / 'README.md').read_text(encoding='utf-8') == t
        print('build_readme: README.md ' + ('is current' if same else 'differs from the template'))
        return 0 if same else 1
    (REPO / 'README.md').write_text(t, encoding='utf-8')
    print('build_readme: README.md written')
    return 0


if __name__ == '__main__':
    sys.exit(main())
