"""Write docs/EVIDENCE.tsv: for each card, each number it prints, the table row it comes from, the input files in data/ that table is
built from, and their original source addresses.   python3 scripts/make_evidence.py [--check]

Three sets (the combined set, Foreign Affairs, Banking) register every printed number as they build (build/card_numbers.tsv or
build/numbers.tsv): their rows say 'registered'. The other two (Intelligence, China) have no such register; for them each dollar
amount and percentage printed is matched by value to a cell of the set's tables ('matched by value'), and their tools/checks.py
recomputes every printed number. 'table_from' is the set's own DATA.md line for that table; 'data_files' and 'source_urls' resolve
the files it names through data/MANIFEST.tsv and the set's pages/SOURCES.tsv."""
import csv, io, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
HHR = 'data/congress/research/money-trace-20261126/special/huang-hearings'
HH = REPO / HHR
MR = 'data/congress/research/money-trace-20261126/'
csv.field_size_limit(10 ** 9)


def rd(p):
    return list(csv.DictReader(open(p, encoding='utf-8', newline=''), delimiter='\t'))


MAN = {r['path']: r for r in rd(REPO / 'data' / 'MANIFEST.tsv')}


def data_md(s):
    """table name -> its 'from' text, from the set's DATA.md markdown tables."""
    out = {}
    p = HH / s / 'DATA.md'
    if not p.exists():
        return out
    for line in p.read_text(encoding='utf-8').splitlines():
        cells = [c.strip().strip('`') for c in line.strip().strip('|').split('|')]
        if len(cells) >= 3 and re.fullmatch(r'[\w./-]+\.(tsv|json|csv)', cells[0]):
            out[Path(cells[0]).name] = cells[-1]
    return out


def resolve(s, text):
    """data files and source URLs for the file names a DATA.md 'from' text gives."""
    files, urls = [], []
    src = {r.get('file') or r.get('id') or '': r for r in rd(HH / s / 'pages' / 'SOURCES.tsv')} if (HH / s / 'pages' / 'SOURCES.tsv').exists() else {}
    for tok in re.findall(r'[\w./-]+\.(?:tsv|csv|json|sqlite|fec|xml|html|pdf|txt)', text):
        name = tok.split('/')[-1]
        cand = [p for p in MAN if p.endswith('/' + tok.replace('M/', '')) or p.endswith('/' + name)] if '/' in tok or tok.startswith('M') else [p for p in MAN if p.endswith('/' + name)]
        if tok.startswith('pages/') or name in src:
            r = src.get(name)
            files.append(f'{HHR}/{s}/pages/{name}')
            if r:
                urls.append(r.get('url') or r.get('source') or '')
            continue
        for c in cand[:3]:
            files.append(c)
            urls.append(MAN[c]['source'])
    return '; '.join(dict.fromkeys(f for f in files if f)), '; '.join(dict.fromkeys(u for u in urls if u))


def tables_of(how):
    return [t for t in re.findall(r'([\w-]+\.tsv)', how)]


def main():
    out = []
    for s in ('all', 'hfac', 'banking', 'hpsci', 'china'):
        dm = data_md(s)
        facts = {}
        if (HH / s / 'tables' / 'facts.tsv').exists():
            for r in rd(HH / s / 'tables' / 'facts.tsv'):
                facts[r['key']] = (r['value'], r.get('how') or r.get('source') or '')

        def row(card, part, printed, reg, table, trow, basis):
            tf = dm.get(table, '')
            how = facts.get(trow.split('=')[0], ('', ''))[1] if table == 'facts.tsv' else ''
            names = tables_of(how) if how else []
            frm = tf or '; '.join(f'{n}: {dm.get(n, "")}' for n in names)
            if how:
                frm = (how + ' | ' + '; '.join(f'{n} from {dm[n]}' for n in names if n in dm)).strip(' |')
            files, urls = resolve(s, frm)
            out.append([s, card, part, printed, basis, reg, f'{HHR}/{s}/tables/{table}' if table else '', trow, frm, files, urls])

        reg = HH / s / 'build' / 'card_numbers.tsv'
        if reg.exists():
            for r in rd(reg):
                if r['kind'] == 'fact':
                    row(r['card'], r['part'], r['printed'], f"fact {r['ref']}", 'facts.tsv', f"{r['ref']}={facts.get(r['ref'], ('',))[0]}", 'registered')
                elif r['kind'] in ('cell', 'date'):
                    parts = [x.strip() for x in r['ref'].split('::')]
                    row(r['card'], r['part'], r['printed'], f"cell {r['ref']}", parts[0] if parts else '', ' :: '.join(parts[1:]), 'registered')
                else:
                    row(r['card'], r['part'], r['printed'], f"{r['kind']}: {r['ref']}", '', '', 'registered (not from a table)')
            continue
        reg = HH / s / 'build' / 'numbers.tsv'
        if reg.exists():
            for r in rd(reg):
                src = r['source']
                m = re.match(r'facts (\w+)', src)
                if m:
                    row(r['card'], '', r['printed'], src, 'facts.tsv', f"{m.group(1)}={r['value']}", 'registered')
                else:
                    t = src.split()[0]
                    t = t if t.endswith('.tsv') else t + '.tsv'
                    row(r['card'], '', r['printed'], src, t if (HH / s / 'tables' / t).exists() else '', r['value'], 'registered')
            continue
        # no register: match dollar amounts and percentages by value
        cells = []
        for tp in sorted((HH / s / 'tables').glob('*.tsv')):
            for i, r in enumerate(rd(tp)):
                for k, v in r.items():
                    try:
                        cells.append((round(float((v or '').replace(',', '').replace('$', '')), 2), tp.name, i + 2, k, r))
                    except ValueError:
                        pass
        ct = rd(HH / s / 'build' / 'cards_text.tsv')
        seen = set()
        for r in ct:
            for tok in re.findall(r'\$[\d,]+(?:\.\d\d)?|\d+(?:\.\d)?%', r['text']):
                key = (r['card'], tok)
                if key in seen:
                    continue
                seen.add(key)
                v = round(float(tok.strip('$%').replace(',', '')), 2)
                hit = next((c for c in cells if c[0] == v), None)
                if hit:
                    firstkey = next(iter(hit[4].items()))
                    row(r['card'], r.get('kind', ''), tok, 'matched by value', hit[1], f'line {hit[2]} ({firstkey[0]}={firstkey[1]}) column {hit[3]}', 'matched by value')
                else:
                    row(r['card'], r.get('kind', ''), tok, 'no single cell (a sum or share; see tools/checks.py)', '', '', 'computed on the card')
    # money numbers without a resolved file: the FEC filings their gifts sit in (from the set's gifts.tsv), with the FEC's address
    keys = [r['key'] for r in rd(HH / 'all' / 'tables' / 'members.tsv')]
    for o in out:
        if o[9] or not re.search(r'\$|usd|gift|giver|people|person', o[3] + ' ' + o[5] + ' ' + o[7], re.I):
            continue
        gp = HH / o[0] / 'tables' / 'gifts.tsv'
        if not gp.exists():
            continue
        who = [k for k in keys if re.search(rf'\b{k}\b', o[5] + ' ' + o[7])]
        fl = []
        for g in rd(gp):
            m = g.get('member') or g.get('member_key') or ('scott' if o[0] == 'banking' else '')
            if who and m not in who:
                continue
            f = (g.get('filing_file') or g.get('fec_file') or g.get('filing') or '').split(' ')[0]
            c = g.get('filing_committee_id') or g.get('committee_id') or ''
            f = Path(f).stem if f.endswith('.fec') else f
            if f:
                fl.append((c, f))
        fl = list(dict.fromkeys(fl))
        if fl:
            o[9] = f'{o[0]}/tables/gifts.tsv ({len(fl)} FEC filings)'
            o[10] = '; '.join(f'https://docquery.fec.gov/dcdev/posted/{f}.fec' for c, f in fl[:12]) + (' …' if len(fl) > 12 else '')
    buf = io.StringIO()
    w = csv.writer(buf, delimiter='\t', lineterminator='\n')
    w.writerow(['set', 'card', 'part', 'printed', 'basis', 'registered_as', 'table', 'table_row', 'table_from', 'data_files', 'source_urls'])
    w.writerows(out)
    t = buf.getvalue()
    p = REPO / 'docs' / 'EVIDENCE.tsv'
    if '--check' in sys.argv:
        same = p.exists() and p.read_text(encoding='utf-8') == t
        print('make_evidence: docs/EVIDENCE.tsv ' + ('is current' if same else 'differs'))
        return 0 if same else 1
    p.write_text(t, encoding='utf-8')
    print(f'make_evidence: {len(out)} rows')
    return 0


if __name__ == '__main__':
    sys.exit(main())
