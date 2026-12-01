"""Employer as filed by the receiving committee vs by the conduit that passed the gift on, for every counted line (M/donor_gifts.tsv) and every
Anthropic-listed earmarked line of M/donor_other_federal.tsv.

Sources (read only):
  work/indiv26_givers.txt   lines of the FEC bulk individual file indiv26 (file of 2026-11-22) whose name starts with a counted giver's surname, first name
                            (tools/bulk_grep.sh); holds both the committees' own lines (15, 15E with the conduit's id) and the conduits' lines (24T, memo
                            "EARMARKED FOR <committee> (<id>)"); conduit reports in it run through Oct. 14, 2026 (the latest ActBlue/WinRed reports filed).
  work/lake_2024_givers.tsv, work/lake_2022_givers.tsv   the same from lake.fec_individual_contributions_2024/_2022 (pre-2025 counted lines' givers).
  work/cm26.txt             FEC committee master (names).
Run:  python3 -I tools/measure.py                 writes pairs.tsv, conflicts.tsv, by_giver_employers.tsv, by_giver_switch_gifts.tsv, by_member.tsv,
                                                  class_totals.tsv, top20_givers.tsv, markov.tsv, READ_SUMMARY.txt
      python3 -I tools/measure.py --plant DIR     control: plants a conduit line filing another employer for one counted gift whose conduit line files
                                                  Anthropic, plus one for a gift with no conduit line, runs on the copy and writes into DIR only.
"""
import csv, re, sys, collections
from datetime import date, timedelta
from pathlib import Path

O = Path(__file__).resolve().parents[1]; M = O.parents[1]; W = O / 'work'
AN = re.compile(r'\bANTHROPIC|\bANTROPIC|\bANTRHOPIC|\bANTHROPHIC|\bANTHRO\b|\bANTHRO PLC', re.I)
BLANK = re.compile(r'^\s*$|^N/?A$|^NONE$|^INFORMATION REQUESTED|^REQUESTED|^BEST EFFORT', re.I)
COLS = ['cmte', 'amndt', 'rpt', 'pgi', 'image', 'tp', 'entity', 'name', 'city', 'state', 'zip', 'employer', 'occupation', 'dt', 'amt', 'other_id', 'tran',
        'file', 'memo_cd', 'memo', 'sub_id']

def rd(p): return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))
def wr(p, rows, cols=None):
    cols = cols or (list(rows[0]) if rows else ['empty'])
    with open(p, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter='\t', lineterminator='\n', extrasaction='ignore'); w.writeheader(); w.writerows(rows)
def iso(s):
    s = (s or '').strip()
    if re.fullmatch(r'\d{8}', s): return f'{s[4:8]}-{s[0:2]}-{s[2:4]}'
    return s if re.fullmatch(r'\d{4}-\d{2}-\d{2}', s) else ''
def d(s): return date.fromisoformat(s)
def sur_canon(s): return re.sub(r'[^A-Z]', '', s.upper())
def namekey(n):
    n = (n or '').strip().strip('"').upper()
    if ',' not in n: return ('', '')
    s, f = n.split(',', 1)
    f = re.sub(r'^(DR|MR|MS|MRS)\.?\s+', '', f.strip()).split()
    return (sur_canon(s), re.sub(r'[^A-Z]', '', f[0]) if f else '')
def first_ok(a, b): return bool(a) and bool(b) and (a.startswith(b) or b.startswith(a))
def same_name(k1, k2): return k1[0] == k2[0] and first_ok(k1[1], k2[1])
def is_an(emp, occ=''): return bool(AN.search(f'{emp} {occ}'))
def norm(s): return re.sub(r'\s+', ' ', re.sub(r'[",.]', ' ', (s or '').upper())).strip()

def load_bulk(extra_lines=()):
    out = []
    for ln in list(open(W / 'indiv26_givers.txt', encoding='latin-1')) + list(extra_lines):
        x = ln.rstrip('\n').split('|')
        if len(x) < 21: continue
        r = dict(zip(COLS, x)); r['src'] = 'indiv26'; out.append(r)
    for fn, tag in (('lake_2024_givers.tsv', 'lake2024'), ('lake_2022_givers.tsv', 'lake2022')):
        for r0 in rd(W / fn):
            r = dict(cmte=r0['cmte_id'], amndt='', rpt='', pgi='', image='', tp=r0['transaction_tp'], entity='IND', name=r0['name_'], city=r0['city'],
                     state=r0['state'], zip=r0['zip_code'], employer=r0['employer'], occupation=r0['occupation'], dt=r0['transaction_dt'],
                     amt=r0['transaction_amt'], other_id=r0['other_id'], tran=r0['tran_id'], file=r0['file_num'], memo_cd=r0['memo_cd'], memo=r0['memo_text'],
                     sub_id=r0['sub_id'], src=tag)
            out.append(r)
    seen = set(); res = []
    for r in out:
        if r['sub_id'] and r['sub_id'] in seen: continue
        seen.add(r['sub_id'])
        r['date'] = iso(r['dt']); r['usd'] = float(r['amt'] or 0); r['key'] = namekey(r['name']); r['zip5'] = (r['zip'] or '')[:5]
        res.append(r)
    return res

def main(plant_dir=None):
    cm = {}
    for ln in open(W / 'cm26.txt', encoding='latin-1'):
        x = ln.split('|'); cm[x[0]] = x[1]
    byname = {}
    for k, v in cm.items(): byname.setdefault(v.strip().upper(), k)
    gifts = rd(M / 'donor_gifts.tsv'); fed = rd(M / 'donor_other_federal.tsv')
    plant_lines = []
    if plant_dir:
        # P1: a conduit line filing another employer for a counted committee-side gift that ActBlue also filed (same name, recipient, day, amount):
        #     the matcher must then see two candidate conduit lines; the planted one carries the latest sub_id and is put on the gift's day, so it wins
        #     only if it is truly read. P2: a conduit line for a counted direct gift that had no conduit line at all.
        pass
    bulk = load_bulk()
    # conduits: committees filing 24T lines among these givers' lines, plus the conduit ids on earmarked (15E) committee lines
    conduits = {r['cmte'] for r in bulk if r['tp'] == '24T'} | {r['other_id'] for r in bulk if r['tp'] == '15E' and r['other_id'] in
                                                                 {'C00401224', 'C00694323', 'C00468314', 'C00679191', 'C00797670'}}
    conduits |= {'C00401224', 'C00694323'}
    def recip(r):
        if r['other_id'] and re.fullmatch(r'C\d{8}', r['other_id']): return r['other_id']
        if r['other_id'] == 'COO46314': return 'C00468314'
        m = re.search(r'\((C\d{8})\)', r['memo'] or ''); return m.group(1) if m else ''
    raw = []
    for r in rd(W / 'raw_conduit_lines.tsv'):
        if 'EARMARK' in r['memo'].upper():
            r = dict(r); r['src'] = 'raw'; r['date'] = iso(r['dt']); r['usd'] = float(r['amt'] or 0); r['key'] = namekey(r['name']); r['zip5'] = r['zip'][:5]; raw.append(r)
    bulk.extend(raw)
    con_lines = [r for r in bulk if r['cmte'] in conduits and (r['tp'] in ('24T', '15E', '15') and (r['tp'] == '24T' or 'EARMARK' in (r['memo'] or '').upper())) and r['date']]
    com_lines = [r for r in bulk if r['cmte'] not in conduits and r['date']]
    if plant_dir:
        plant_lines.extend(make_plants(gifts, con_lines, com_lines, recip))
        for p in plant_lines:
            r = dict(zip(COLS, p.split('|'))); r['src'] = 'PLANT'; r['date'] = iso(r['dt']); r['usd'] = float(r['amt']); r['key'] = namekey(r['name'])
            r['zip5'] = r['zip'][:5]; con_lines.append(r); bulk.append(r)
    con_by_rec = collections.defaultdict(list)
    for r in con_lines: con_by_rec[recip(r)].append(r)
    com_by_cmte = collections.defaultdict(list)
    for r in com_lines: com_by_cmte[r['cmte']].append(r)
    by_sub = {r['sub_id']: r for r in bulk if r['sub_id']}
    by_tran = {(r['cmte'], r['tran']): r for r in bulk if r['tran']}

    fcache = {}
    def filings_lines(cid):
        # the committee's own e-filings saved in M/filings/<id>/ (all versions): Schedule A lines, bulk-format dicts
        if cid in fcache: return fcache[cid]
        res = []
        for fp in sorted((M / 'filings' / cid).glob('*.fec')) if cid and (M / 'filings' / cid).is_dir() else []:
            for i, ln in enumerate(open(fp, encoding='latin-1'), 1):
                if not ln.startswith(('SA', '"SA')): continue
                x = [v.strip('"') for v in ln.rstrip('\r\n').split('\x1c')]
                if len(x) < 25: continue
                dt = x[19]
                res.append(dict(cmte=cid, tp='15E' if 'EARMARK' in ' '.join(x[22:26]).upper() else '15', other_id='', name=f'{x[7]}, {x[8]}',
                                key=namekey(f'{x[7]}, {x[8]}'), date=iso(f'{dt[4:6]}{dt[6:8]}{dt[0:4]}') if re.fullmatch(r'\d{8}', dt) else '',
                                usd=float(x[20] or 0) if re.fullmatch(r'-?[\d.]+', x[20] or '') else 0.0, employer=x[23], occupation=x[24],
                                file=fp.stem, tran=f'{x[2]} line {i}', memo=x[22], sub_id='', src='filings'))
        fcache[cid] = [r for r in res if r['date']]
        return fcache[cid]
    def find_com(cid, key, d0, a, lo=-3, hi=10, any_amount=False):
        # committee's own line(s): same name, the committee, date in [d0+lo, d0+hi], amount a (or two halves, or the sum of the day's lines)
        c = [r for r in com_by_cmte.get(cid, []) if same_name(r['key'], key) and lo <= (d(r['date']) - d0).days <= hi and r['tp'] not in ('22Y',)]
        if not c: c = [r for r in filings_lines(cid) if same_name(r['key'], key) and lo <= (d(r['date']) - d0).days <= hi]
        if not c: return []
        ex = [r for r in c if abs(r['usd'] - a) < .01]
        if ex and not any_amount: return [min(ex, key=lambda r: abs((d(r['date']) - d0).days))]
        days = collections.defaultdict(list)
        for r in c: days[r['date']].append(r)
        for dd in sorted(days, key=lambda s: abs((d(s) - d0).days)):
            if abs(sum(r['usd'] for r in days[dd]) - a) < .01 or any_amount: return days[dd]
        return []

    def find_con(rid, key, d0, amounts, lo=-10, hi=3):
        c = [r for r in con_by_rec.get(rid, []) if same_name(r['key'], key) and r['entity'] in ('IND', '') and lo <= (d(r['date']) - d0).days <= hi]
        if not c: return [], 'none in window'
        fits = [r for r in c if any(abs(r['usd'] - a) < .01 for a in amounts)]
        if fits:
            best = min(abs((d(r['date']) - d0).days) for r in fits)
            return [r for r in fits if abs((d(r['date']) - d0).days) == best], 'amount'
        days = collections.defaultdict(list)
        for r in c: days[r['date']].append(r)
        for dd in sorted(days, key=lambda s: abs((d(s) - d0).days)):
            if any(abs(sum(r['usd'] for r in days[dd]) - a) < .01 for a in amounts): return days[dd], 'sum of the day'
        # same giver, same recipient, inside the window, amount differs (the committee splits or itemises part): nearest day, flagged
        dd = min(days, key=lambda s: abs((d(s) - d0).days))
        return days[dd], 'amount differs: conduit ' + '+'.join(f"{r['usd']:.2f}" for r in days[dd]) + f' vs line {min(amounts):.2f}..{max(amounts):.2f}'

    def classify(ce, co, ke, ko):
        """ce/co committee employer/occupation, ke/ko conduit employer/occupation"""
        if ce is None: return 'committee employer not read (pack row, no committee line located)', ''
        a1, a2 = is_an(ce, co), is_an(ke, ko)
        b1, b2 = bool(BLANK.search(ce or '')) and not a1, bool(BLANK.search(ke or '')) and not a2
        if a1 and a2: return ('same' if norm(ce) == norm(ke) else 'both Anthropic, spelling differs'), ''
        if a1 and b2: return 'one side blank (conduit blank)', ke
        if a2 and b1: return 'one side blank (committee blank)', ce
        if a1 and not a2: return 'committee Anthropic / conduit other', ke
        if a2 and not a1: return 'conduit Anthropic / committee other', ce
        return 'neither Anthropic', f'{ce} | {ke}'

    LAST_CONDUIT_COVER = '2026-10-14'
    pairs = []
    def gift_pair(g, src_table, rowno):
        key = namekey(g.get('name_as_filed') or g.get('person_key', '').replace(',', ', '))
        d0 = d(g['date']); a = float(g['usd'])
        ek = g.get('extra_kind', ''); via = g.get('via_id', '')
        rid = g.get('filing_committee_id') or g.get('committee_id') or byname.get(g.get('committee', '').strip().upper(), '')
        jfc = via if ek == 'share' else ''
        counted_is_conduit = (ek in ('conduit', 'conduit_conflict')) or (ek == 'before2025' and via in conduits)
        m = re.search(r'sub_id[ =](\d+)', g.get('filing_path', ''))
        own = by_sub.get(m.group(1)) if m else None
        if own is None and g.get('filing_tran'): own = by_tran.get((rid, g['filing_tran']))
        if own is not None and own['cmte'] in conduits: counted_is_conduit = True
        com, con, why, match = [], [], '', ''
        conduit_id = ''
        if counted_is_conduit:
            # the counted line is the conduit's own line: its employer is the counted row's (pointer: the row's filing path / bulk sub_id)
            con = [own] if own else [dict(cmte=via or 'C00401224', file=g.get('filing_file', ''), tran=g.get('filing_tran', ''), date=g['date'], usd=a,
                                          memo='(counted row; ' + g.get('filing_path', '') + ')', sub_id='', src='counted', employer=g['employer_as_filed'],
                                          occupation=g['occupation_as_filed'], other_id=rid)]
            conduit_id = (own or {}).get('cmte') or via
            if own: rid = recip(own) or rid
            ce = co = ''
            com = find_com(rid, key, d0, a, lo=-3, hi=12)
            if not com: com = find_com(rid, key, d0, a, lo=-3, hi=12, any_amount=True)
            ke, ko = g['employer_as_filed'], g['occupation_as_filed']
            if com: ce, co = com[0]['employer'], com[0]['occupation']
            if not com: why = 'committee line not found in the bulk file (the gift is on the conduit report only)'
            match = 'counted line is the conduit line'
        else:
            ce, co = g['employer_as_filed'], g['occupation_as_filed']
            target = jfc or rid
            # the committee's own receipt line in the bulk (for a share: the joint committee's receipt from the giver)
            if jfc:
                com = find_com(jfc, key, d0, a, lo=-60, hi=3, any_amount=True)
            elif own is not None:
                com = [own]
            else:
                com = find_com(rid, key, d0, a, lo=-3, hi=3)
                if not com and g.get('pointer_source') == 'pack row':
                    # pack rows carry no committee id: the one committee line of the same name, day and amount anywhere in the bulk file
                    cand = [r for r in com_lines if same_name(r['key'], key) and r['date'] == g['date'] and abs(r['usd'] - a) < .01]
                    if len({r['cmte'] for r in cand}) == 1: com = cand[:1]; rid = cand[0]['cmte']
            amounts = {a, 2 * a, a / 2}
            if com: amounts |= {sum(r['usd'] for r in com)} | {r['usd'] for r in com}
            dref = d(com[0]['date']) if (com and jfc) else d0
            if target:
                con, match = find_con(target, key, dref, amounts)
            if com and com[0]['tp'] == '15E' and com[0]['other_id']: conduit_id = {'COO46314': 'C00468314'}.get(com[0]['other_id'], com[0]['other_id'])
            if con: conduit_id = con[0]['cmte']
            if not con:
                via_flag = bool(conduit_id) or ('EARMARK' in ' '.join(r['memo'] or '' for r in com).upper())
                own_text = ''
                if not com and g.get('filing_line_no') and str(g.get('filing_path', '')).endswith('.fec'):
                    fp = Path(g['filing_path']); fp = fp if fp.is_absolute() else (M.parents[1] / fp if str(fp).startswith('research/') else M / fp)
                    try:
                        own_text = open(fp, encoding='latin-1').read().split('\n')[int(g['filing_line_no']) - 1].replace('\x1c', '|')
                    except (OSError, IndexError, ValueError):
                        own_text = ''
                    if 'EARMARK' in own_text.upper(): via_flag = True
                if g.get('filing_line') == 'F65' and not com: own_text = own_text or 'F65 notice (carries no conduit field)'
                if g['date'] > LAST_CONDUIT_COVER and via_flag: why = f'conduit report covering {g["date"]} not filed yet (latest covers to {LAST_CONDUIT_COVER})'
                elif via_flag: why = f'earmarked on the committee line (conduit {conduit_id or "named in memo"}) but no conduit line in the bulk file: {match or "no candidates"}'
                elif g['date'] > LAST_CONDUIT_COVER and not com and own_text.startswith('F65'): why = f'NOT DECIDABLE YET: 48-hour notice only (no conduit field) and no conduit report yet covers {g["date"]}'
                elif g['date'] > LAST_CONDUIT_COVER and not com and own_text: why = f'not through a conduit: the committee\'s own line (read on disk) has no earmark text; no conduit report yet covers {g["date"]}'
                elif g['date'] > LAST_CONDUIT_COVER and not com: why = f'NOT DECIDABLE YET: committee line not in the bulk file and not read; no conduit report yet covers {g["date"]}'
                elif com: why = 'not through a conduit: committee line is a direct receipt (type ' + com[0]['tp'] + ', no conduit id) and no conduit line names this committee for the giver'
                else: why = 'not shown through a conduit: no conduit line names this committee for the giver within 10 days; committee line not located in the bulk file'
                if 'nearest in window' in (match or ''): why += f' ({match})'
        ce_note = ''
        if not counted_is_conduit and not (ce or '').strip() and com:
            ce, co = com[0]['employer'], com[0]['occupation']; ce_note = 'committee employer read from the committee line in the bulk file (the counted row carries none)'
        if not counted_is_conduit and not (ce or '').strip() and not com and g.get('pointer_source') == 'pack row': ce = None
        through = bool(con) or bool(conduit_id) or counted_is_conduit or why.startswith(('earmarked', 'conduit report covering'))
        if con:
            ke, ko = con[0]['employer'], con[0]['occupation']
            if len({(r['employer'], r['occupation']) for r in con}) > 1:
                ke = ' / '.join(sorted({r['employer'] for r in con})); ko = ' / '.join(sorted({r['occupation'] for r in con}))
            if counted_is_conduit: ke, ko = g['employer_as_filed'], g['occupation_as_filed']
            if com or not counted_is_conduit:
                cls, other = classify(ce, co, ke, ko)
                if len(con) > 1 and not counted_is_conduit:
                    # several conduit lines for one gift: any line filing another employer makes it a conflict
                    per = [classify(ce, co, r['employer'], r['occupation']) for r in con]
                    worst = [x for x in per if x[0] not in ('same', 'both Anthropic, spelling differs')]
                    if worst: cls, other = worst[0]
            else:
                cls, other = 'committee line not found (conduit-only gift)', ''
            # also compare the bulk committee line where the counted line is from a later/other version (first-filed rule)
        else:
            ke = ko = ''
            cls = 'no conduit line found' if through else ('not decidable yet (after the last conduit report)' if why.startswith('NOT DECIDABLE') else 'not through a conduit')
            other = ''
        bulk_ce = com[0]['employer'] if com else ''
        pairs.append(dict(source_table=src_table, row=rowno, person_key=g['person_key'], name_as_filed=g.get('name_as_filed', ''),
                          member_key=g.get('member_key', ''), set_name=g.get('set_name', ''), date=g['date'], usd=f'{a:.2f}', gift_id=g.get('gift_id', ''),
                          extra_kind=ek, pointer_source=g.get('pointer_source', ''), recipient_id=rid, recipient=cm.get(rid, g.get('committee', '')),
                          joint_committee=jfc, counted_side='conduit' if counted_is_conduit else 'committee',
                          committee_employer=ce, committee_occupation=co,
                          committee_line='; '.join(f"{r['cmte']} file {r['file']} tran {r['tran']} {r['date']} {r['usd']:.2f} tp {r['tp']} conduit {r['other_id'] or '-'} sub_id {r['sub_id']}" for r in com) or (g.get('filing_path', '') if not counted_is_conduit else ''),
                          committee_employer_bulk_line=bulk_ce,
                          conduit_id=conduit_id, conduit=cm.get(conduit_id, ''), conduit_employer=ke, conduit_occupation=ko,
                          conduit_line='; '.join(f"{r['cmte']} file {r['file']} tran {r['tran']} {r['date']} {r['usd']:.2f} memo {r['memo']} sub_id {r['sub_id']}{' PLANTED' if r['src']=='PLANT' else ''}" for r in con),
                          conduit_match=match, date_gap_days=(str((d(con[0]['date']) - d0).days) if con else ''),
                          klass=cls, other_employer_as_filed=other,
                          occupation_same=('yes' if con and norm(co) == norm(ko) else ('no' if con else '')), why_no_conduit_line=why, note=ce_note,
                          planted='yes' if any(r['src'] == 'PLANT' for r in con) else ''))
    for i, g in enumerate(gifts, 1): gift_pair(g, 'donor_gifts', i)
    n_fed = 0
    for i, f in enumerate(fed, 1):
        if not is_an(f['employer_as_filed'], f['occupation_as_filed']): continue
        earm = f['transaction_tp'] in ('24T', '15E') or f['via_conduit'] or 'EARMARK' in (f['memo_text'] or '').upper()
        if not earm: continue
        n_fed += 1
        g = dict(person_key=f['person_key'], name_as_filed=f['name_as_filed'], member_key='', set_name='', date=f['date'], usd=f['gross_usd'],
                 gift_id='', extra_kind='', pointer_source=f['source'], committee_id=f['recipient_id'], committee=f['recipient_name'],
                 filing_committee_id=f['recipient_id'], filing_tran=f['tran_id'], filing_path=(f"sub_id {f['sub_id']}" if f['sub_id'] else f"e-filing {f['file_num']} tran {f['tran_id']}"),
                 employer_as_filed=f['employer_as_filed'], occupation_as_filed=f['occupation_as_filed'], via_id=(f['via_conduit'] or ('C00401224' if f['transaction_tp'] == '24T' else '')))
        if f['transaction_tp'] == '24T': g['extra_kind'] = 'conduit'
        gift_pair(g, 'donor_other_federal', i)
    # 24T rows of donor_other_federal: the conduit is the recipient_id? no: recipient_id is the earmark target and via_conduit the conduit. handled above.

    out = Path(plant_dir) if plant_dir else O
    out.mkdir(parents=True, exist_ok=True)
    wr(out / 'pairs.tsv', pairs)
    # ---- per-person employer strings (2025-26), committee and conduit lines, attributed by name + (Anthropic on the line or a ZIP5 of the person's Anthropic lines)
    persons = collections.defaultdict(lambda: dict(keys=set(), states=set(), cities=set(), zips=set()))
    for g in gifts:
        p = persons[g['person_key']]; p['keys'].add(namekey(g['name_as_filed'])); p['keys'].add(namekey(g['person_key'].split('#')[0].replace(',', ', ')))
        p['states'].add(g['state_as_filed'].upper()); p['cities'].add(g['city_as_filed'].upper())
    for f in fed:
        if f['person_key'] in persons and f['identity_class'] == 'firm':
            persons[f['person_key']]['keys'].add(namekey(f['name_as_filed']))
    keyidx = collections.defaultdict(list)
    for pk, p in persons.items():
        for k in p['keys']:
            if k[0]: keyidx[k[0]].append(pk)
    def owners(r):
        return [pk for pk in keyidx.get(r['key'][0], []) if any(same_name(r['key'], k) for k in persons[pk]['keys'])]
    lines25 = [r for r in bulk if r['src'] in ('indiv26', 'PLANT') and r['date'] >= '2025-01-01' and r['tp'] not in ('22Y',) and r['usd'] > 0]
    for r in lines25:
        if is_an(r['employer'], r['occupation']) and r['zip5']:
            for pk in owners(r):
                if r['state'].upper() in persons[pk]['states']: persons[pk]['zips'].add(r['zip5'])
    split_names = collections.Counter(k for pk in persons for k in {k for k in persons[pk]['keys']})
    att = collections.defaultdict(list); unatt = collections.Counter()
    for r in lines25:
        for pk in owners(r):
            p = persons[pk]
            mine = is_an(r['employer'], r['occupation']) and r['state'].upper() in p['states'] or (r['zip5'] and r['zip5'] in p['zips']) or \
                   (not p['zips'] and r['city'].upper() in p['cities'] and r['state'].upper() in p['states'])
            if mine: att[pk].append(r)
            else: unatt[pk] += 1
    # counted lines not in the bulk file (e-filings after it, notices, pack rows) also enter the person's strings; a counted line that the bulk holds is not added twice
    have = {(r['cmte'], r['date'], round(r['usd'], 2)) for pk in att for r in att[pk]}
    for g in gifts:
        c = g['filing_committee_id'] or g['committee_id']
        if g['date'] >= '2025-01-01' and (c, g['date'], round(float(g['usd']), 2)) not in have and g['employer_as_filed'].strip():
            att[g['person_key']].append(dict(employer=g['employer_as_filed'], occupation=g['occupation_as_filed'], date=g['date'], cmte=c, src='counted line',
                                            tp=g.get('filing_line', ''), sub_id=''))
    def side_of(r):
        if r.get('src') == 'counted line': return 'committee (counted line not in bulk)'
        if r.get('cmte') in conduits: return 'conduit'
        return 'committee, earmarked' if r.get('tp') == '15E' else 'committee, direct'
    emp_rows = []; switch_rows = []; person_summary = {}
    pair_by_person = collections.defaultdict(list)
    for p in pairs:
        if p['source_table'] == 'donor_gifts': pair_by_person[p['person_key']].append(p)
    for pk in sorted(persons):
        ls = att[pk]; groups = collections.defaultdict(list)
        for r in ls:
            groups[(norm(r['employer']) or '(blank)', side_of(r))].append(r)
        for (e, side), v in sorted(groups.items(), key=lambda kv: (min(x['date'] for x in kv[1]), kv[0][1])):
            emp_rows.append(dict(person_key=pk, employer_norm=e, side=side, employer_as_filed=' / '.join(sorted({x['employer'] for x in v})),
                                 anthropic_in_employer_or_occupation='yes' if any(is_an(x['employer'], x['occupation']) for x in v) else 'no',
                                 blank='yes' if (e == '(blank)' or BLANK.search(e)) and not is_an(e) else 'no',
                                 first_date=min(x['date'] for x in v), last_date=max(x['date'] for x in v), lines=len(v),
                                 same_name_other_place_lines_not_attributed=unatt[pk]))
        an = [r['date'] for r in ls if is_an(r['employer'], r['occupation'])]
        oth = [(r['date'], r['employer'], side_of(r)) for r in ls
               if not is_an(r['employer'], r['occupation']) and not BLANK.search(r['employer'] or '') and norm(r['employer']) not in ('RETIRED',)]
        if not an or not oth: pattern = 'Anthropic only' if an and not oth else ('no Anthropic line attributed' if not an else '')
        else:
            a0, a1 = min(an), max(an); o0, o1 = min(x[0] for x in oth), max(x[0] for x in oth)
            sides = collections.Counter(x[2] for x in oth)
            where = ', '.join(f'{k} {v}' for k, v in sides.most_common())
            if o1 < a0: pattern = f'change: other employer filed to {o1}, Anthropic from {a0} [other on: {where}]'
            elif o0 > a1: pattern = f'change: Anthropic filed to {a1}, other employer from {o0} [other on: {where}]'
            else: pattern = f'overlap: Anthropic {a0}..{a1}, other employer {o0}..{o1} [other on: {where}]'
        person_summary[pk] = pattern
        if oth and an:
            o0, o1 = min(x[0] for x in oth), max(x[0] for x in oth)
            for p in pair_by_person[pk]:
                if o0 <= p['date'] <= o1 or (p['date'] < min(an)):
                    near = sorted(oth, key=lambda x: abs((d(x[0]) - d(p['date'])).days))[:3]
                    switch_rows.append(dict(person_key=pk, pattern=pattern, member_key=p['member_key'], date=p['date'], usd=p['usd'], klass=p['klass'],
                                            committee_employer=p['committee_employer'], conduit_employer=p['conduit_employer'],
                                            other_employer_lines_nearest='; '.join(f'{x[0]} {x[1]} ({x[2]})' for x in near)))
    wr(out / 'by_giver_employers.tsv', emp_rows)
    wr(out / 'by_giver_switch_gifts.tsv', switch_rows, ['person_key', 'pattern', 'member_key', 'date', 'usd', 'klass', 'committee_employer', 'conduit_employer', 'other_employer_lines_nearest'])
    # ---- rule applied to each conflict row
    RULE = {
        'committee Anthropic / conduit other': ('counted with a note', 'The committee\'s own line files Anthropic, so the line is counted (R38: a gift counts when its filing says Anthropic; R11 first-filed line decides). R58 (direction-neutral): where the conduit and the committee file different employers the card says what both show. R10/R36 are written only for the other direction; R24 (another employer named -> not counted) is written for the set\'s own committee lines and is silent on a conduit\'s line.'),
        'conduit Anthropic / committee other': ('counted with a note', 'R10/R36: the conduit\'s earmark matched by name, day and amount proves the gift; counted with one sentence saying what both filings show (R58). Already listed in complete/k2/employer_conflicts.tsv when the counted line is the conduit\'s (extra conduit_conflict).'),
        'one side blank (conduit blank)': ('counted', 'Committee line files Anthropic (R38); a blank on the conduit is not another employer (R24 not engaged).'),
        'one side blank (committee blank)': ('counted', 'Conduit line files Anthropic (R38 gifts only the conduit reports; R10 analogue); R22 "not counted" applies to a set\'s own line with no employer when no Anthropic line of the same gift exists.'),
    }
    conf = []
    for p in pairs:
        if p['klass'] in RULE:
            dec, why = RULE[p['klass']]
            silent = ''
            if p['klass'] == 'committee Anthropic / conduit other':
                silent = 'R10/R36 name only the conduit-Anthropic direction; if R24\'s reasoning ("the filing may be right about where the person worked") were applied to the conduit\'s line the way R10 applies the conduit\'s line in the other direction, this line would not be counted'
            if p['klass'] == 'conduit Anthropic / committee other' and p['counted_side'] == 'committee':
                silent = 'counted line is the committee\'s and files another employer? check'
            conf.append(dict(p, rule_decides=dec, rule_basis=why, rule_silent_or_asymmetric=silent,
                             listed_in_employer_conflicts=''))
    k2 = rd(M / 'complete' / 'k2' / 'employer_conflicts.tsv')
    k2keys = {(r['member_key'], namekey(r['giver'])[0], r['gift_date']) for r in k2}
    for c in conf:
        c['listed_in_employer_conflicts'] = 'yes' if (c['member_key'], namekey(c['name_as_filed'] or c['person_key'].replace(',', ', '))[0], c['date']) in k2keys else 'no'
    wr(out / 'conflicts.tsv', conf, (list(conf[0]) if conf else list(pairs[0]) + ['rule_decides', 'rule_basis', 'rule_silent_or_asymmetric', 'listed_in_employer_conflicts']))
    # ---- totals
    tot = collections.defaultdict(lambda: [0, 0.0])
    for p in pairs:
        t = tot[(p['source_table'], p['klass'])]; t[0] += 1; t[1] += float(p['usd'])
    ct = [dict(source_table=k[0], klass=k[1], rows=v[0], usd=f'{v[1]:.2f}') for k, v in sorted(tot.items())]
    wr(out / 'class_totals.tsv', ct)
    mem_tot = collections.defaultdict(float)
    for g in gifts: mem_tot[g['member_key']] += float(g['usd'])
    bym = collections.defaultdict(lambda: dict(rows=0, usd=0.0, givers=set()))
    for p in pairs:
        if p['source_table'] == 'donor_gifts' and p['klass'] == 'committee Anthropic / conduit other':
            b = bym[p['member_key']]; b['rows'] += 1; b['usd'] += float(p['usd']); b['givers'].add(p['person_key'])
    bym2 = collections.defaultdict(lambda: dict(rows=0, usd=0.0))
    for p in pairs:
        if p['source_table'] == 'donor_gifts' and p['klass'] == 'conduit Anthropic / committee other':
            b = bym2[p['member_key']]; b['rows'] += 1; b['usd'] += float(p['usd'])
    mrows = []
    for mk in sorted(set(bym) | set(bym2), key=lambda k: -(bym[k]['usd'] if k in bym else 0)):
        b = bym.get(mk, dict(rows=0, usd=0.0, givers=set())); b2 = bym2.get(mk, dict(rows=0, usd=0.0))
        mrows.append(dict(member_key=mk, counted_total_usd=f'{mem_tot[mk]:.2f}', committee_only_anthropic_rows=b['rows'], committee_only_anthropic_usd=f"{b['usd']:.2f}",
                          share_of_total=f"{b['usd'] / mem_tot[mk]:.4f}" if mem_tot[mk] else '', givers='; '.join(sorted(b['givers'])),
                          conduit_only_anthropic_rows=b2['rows'], conduit_only_anthropic_usd=f"{b2['usd']:.2f}"))
    wr(out / 'by_member.tsv', mrows, ['member_key', 'counted_total_usd', 'committee_only_anthropic_rows', 'committee_only_anthropic_usd', 'share_of_total', 'givers',
                                      'conduit_only_anthropic_rows', 'conduit_only_anthropic_usd'])
    # per giver totals and top 20
    gt = collections.defaultdict(lambda: dict(usd=0.0, rows=0, cls=collections.Counter(), cls_usd=collections.defaultdict(float)))
    for p in pairs:
        if p['source_table'] != 'donor_gifts': continue
        t = gt[p['person_key']]; t['usd'] += float(p['usd']); t['rows'] += 1; t['cls'][p['klass']] += 1; t['cls_usd'][p['klass']] += float(p['usd'])
    grow = []
    emp_by = collections.defaultdict(list)
    for e in emp_rows: emp_by[e['person_key']].append(e)
    for i, (pk, t) in enumerate(sorted(gt.items(), key=lambda kv: -kv[1]['usd']), 1):
        grow.append(dict(rank=i, person_key=pk, counted_usd=f"{t['usd']:.2f}", counted_rows=t['rows'],
                         classes='; '.join(f"{k} {v} (${t['cls_usd'][k]:,.2f})" for k, v in t['cls'].most_common()),
                         pattern=person_summary.get(pk, ''),
                         employer_strings='; '.join(f"{e['employer_as_filed']} ({e['side']}) {e['first_date']}..{e['last_date']} x{e['lines']}" for e in emp_by[pk])))
    wr(out / 'by_giver.tsv', grow)
    wr(out / 'top20_givers.tsv', grow[:20])
    mk = [p for p in pairs if p['person_key'].startswith('MARKOV,TODOR') and p['source_table'] == 'donor_gifts']
    wr(out / 'markov.tsv', mk)
    return dict(pairs=pairs, conf=conf, ct=ct, mrows=mrows, grow=grow, emp_rows=emp_rows, switch_rows=switch_rows, n_fed=n_fed, person_summary=person_summary,
                markov=mk, plant_lines=plant_lines, conduits=sorted(conduits), lines25=len(lines25))

def make_plants(gifts, con_lines, com_lines, recip):
    """P1: for the first counted committee-side gift whose conduit line files Anthropic with a single exact-amount line, add a second conduit line on the
    same day, same amount, filing employer PLANTED OTHER CO, and remove nothing: the matcher must report 'committee Anthropic / conduit other' or a
    combined employer string containing PLANTED. P2: for the first counted direct gift (no conduit), add a conduit line earmarked for its committee."""
    out = []
    done = set()
    for g in gifts:
        if g['extra_kind'] or g['pointer_source'] != 'ledger': continue
        k = namekey(g['name_as_filed']); cid = g['filing_committee_id']
        hits = [r for r in con_lines if recip(r) == cid and same_name(r['key'], k) and r['date'] == g['date'] and abs(r['usd'] - float(g['usd'])) < .01]
        if 'P1' not in done and len(hits) == 1 and is_an(hits[0]['employer'], hits[0]['occupation']):
            h = hits[0]
            out.append('|'.join([h['cmte'], 'N', 'M1', 'P', '0', '24T', 'IND', h['name'], h['city'], h['state'], h['zip'], 'PLANTED OTHER CO', 'ENGINEER', h['dt'],
                                 h['amt'], cid, 'PLANT1', '0', '', f'EARMARKED FOR PLANT ({cid})', '9999999999999999991']))
            done.add('P1'); continue
        if 'P2' not in done and not hits and not any(recip(r) == cid and same_name(r['key'], k) for r in con_lines):
            dt = g['date'].replace('-', ''); dt = dt[4:8] + dt[0:4]
            out.append('|'.join(['C00401224', 'N', 'M1', 'P', '0', '24T', 'IND', g['name_as_filed'].upper(), g['city_as_filed'], g['state_as_filed'], '00000',
                                 'PLANTED OTHER CO', 'ENGINEER', dt, g['usd'], cid, 'PLANT2', '0', '', f'EARMARKED FOR PLANT ({cid})', '9999999999999999992']))
            done.add('P2')
        if done == {'P1', 'P2'}: break
    return out

if __name__ == '__main__':
    if '--plant' in sys.argv:
        r = main(sys.argv[sys.argv.index('--plant') + 1])
        for ln in r['plant_lines']: print('PLANTED', ln.split('|')[7], ln.split('|')[13], ln.split('|')[14], ln.split('|')[15])
        for p in r['pairs']:
            if p['planted'] == 'yes': print('REPORTED', p['person_key'], p['member_key'], p['date'], p['usd'], p['klass'], '|', p['conduit_employer'])
    else:
        r = main()
        for c in r['ct']: print(c)
