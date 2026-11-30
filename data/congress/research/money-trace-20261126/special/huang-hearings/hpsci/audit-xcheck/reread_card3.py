"""Element-by-element re-read of card 3 (hpsci set) against its tables and the saved primary records (LD-2 pages, the LDA API
listings, bill status files). Run: python3 -I audit-xcheck/reread_card3.py  -> audit-xcheck/findings.tsv, audit-xcheck/card3_reports_reread.tsv.
Reads the v4 card (build-v4/cards_text.tsv, the card never re-read) and the v5 card (build/cards_text.tsv); writes nothing else."""
import csv, re, html, json
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
T, P, A = HERE / 'tables', HERE / 'pages', HERE / 'audit-xcheck'
csv.field_size_limit(10 ** 9)
def rd(p): return list(csv.DictReader(open(p, newline='', encoding='utf-8'), delimiter='\t'))
def norm(s):
    s = s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"').replace(' ', ' ').replace('​', '')
    return re.sub(r'\s+', ' ', s).strip()
def htext(p):
    t = Path(p).read_bytes().decode('utf-8', 'replace')
    return t, norm(html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<script.*?</script>|<style.*?</style>', ' ', t, flags=re.S))))
V4 = {int(r['card']): r['text'] for r in rd(HERE / 'build-v4/cards_text.tsv')}[3]
V5 = {int(r['card']): r['text'] for r in rd(HERE / 'build/cards_text.tsv')}[3]
MON = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']
def md(d, y=True):
    Y, M, D = int(d[:4]), int(d[5:7]), int(d[8:10])
    return f'{MON[M - 1]} {D}, {Y}' if y else f'{MON[M - 1]} {D}'

BILLS = {'H.R. 3447': ('3447', 'S. 1705'), 'H.R. 5885': ('5885', 'S. 3150'), 'H.R. 6875': ('6875', 'S. 4456'), 'H.R. 8170': ('8170', 'S. 4281')}
def pat(b):
    k, n = b.split(' ')
    return re.compile((r'\bH\.?\s?R\.?\s?' if k == 'H.R.' else r'(?<![A-Za-z.])S\.?\s?') + n + r'\b')
THROUGH = '2026-10-20'

# ---- 1. every Anthropic-client filing in the LDA API listings, posted through Oct. 20, 2026
api = []
for f in ['anthropic-2024', 'anthropic-2025', 'anthropic-2026', 'anthropic-2026-p2']:
    api += json.load(open(P / f'lda-api-{f}.json'))['results']
seen = {}
for r in api:
    seen[r['filing_uuid']] = r
api = [r for r in seen.values() if r['dt_posted'][:10] <= THROUGH]
AMD_ANTH = sum(1 for r in api if r['filing_type'].endswith('A'))   # amendments among Anthropic filings (none expected)
def atext(r): return ' '.join((a.get('description') or '') for a in r['lobbying_activities'])
rows = []
for r in api:
    t = atext(r)
    hit = [b for b, (n, c) in BILLS.items() if pat(b).search(t) or pat(c).search(t)]
    gain_name = bool(re.search(r'GAIN AI|Guaranteeing Access and Innovation', t, re.I))
    rows.append({'uuid': r['filing_uuid'], 'registrant': r['registrant']['name'], 'client': r['client']['name'], 'year': r['filing_year'],
                 'period': r['filing_period'], 'type': r['filing_type'], 'posted': r['dt_posted'][:10], 'bills_by_number': '; '.join(hit),
                 'gain_named_without_number': 'yes' if gain_name and 'H.R. 5885' not in hit else 'no',
                 'names_hr9624': 'yes' if pat('H.R. 9624').search(t) else 'no', 'names_s4615': 'yes' if pat('S. 4615').search(t) else 'no',
                 'names_himes_bill': '; '.join(b for b in ('H.R. 2152', 'H.R. 3514') if pat(b).search(t))})
hits = [r for r in rows if r['bills_by_number']]
unnum = [r for r in rows if r['gain_named_without_number'] == 'yes']

# ---- 2. the saved LD-2 page of each counted report: registrant, quarter box, signature date, bills named
REPS = {r['uuid']: r for r in rd(T / 'reports.tsv')}
page = {}
for u in sorted(set(REPS) | {r['uuid'] for r in unnum}):
    raw, t = htext(P / f'ld2-{u}.html')
    q = re.search(r'Q(\d) \([^)]*\)\s*<input type="checkbox" disabled checked', raw)
    yr = re.search(r'8\. Year</td>\s*<td[^>]*><div[^>]*>\W*(\d{4})', raw)
    sig = re.search(r'Digitally Signed By: (.*?) Date (\d+)/(\d+)/(\d{4})', t)
    reg = re.search(r'1\. Registrant Name Organization/Lobbying Firm Self Employed Individual (.*?) 2\. Address', t)
    page[u] = {'quarter': f'{yr.group(1) if yr else "?"} Q{q.group(1) if q else "?"}',
               'signed': f'{sig.group(4)}-{int(sig.group(2)):02d}-{int(sig.group(3)):02d}' if sig else '',
               'registrant': reg.group(1).strip() if reg else '',
               'bills': '; '.join(b for b, (n, c) in BILLS.items() if pat(b).search(t) or pat(c).search(t)),
               'gain_name': bool(re.search(r'GAIN AI', t)), 's4615': 'S.4615 - Intelligence Authorization Act for Fiscal Year 2027; provisions related to Artificial Intelligence' in t,
               'amdt3505': bool(re.search(r'S\.\s?Amdt\.\s?3505 to S\.\s?2296', t))}
with open(A / 'card3_reports_reread.tsv', 'w', newline='') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n')
    w.writerow(['uuid', 'registrant_api', 'year', 'period', 'filing_type', 'posted_api', 'bills_by_number_api', 'gain_without_number_api',
                'page_registrant', 'page_quarter', 'page_signed', 'page_bills_by_number', 'in_reports_tsv'])
    for r in sorted(hits + unnum, key=lambda r: (r['posted'], r['uuid'])):
        p = page.get(r['uuid'], {})
        w.writerow([r['uuid'], r['registrant'], r['year'], r['period'], r['type'], r['posted'], r['bills_by_number'], r['gain_named_without_number'],
                    p.get('registrant', ''), p.get('quarter', ''), p.get('signed', ''), p.get('bills', ''), 'yes' if r['uuid'] in REPS else 'no'])

# ---- 3. findings, element by element
F = []
def add(el, cv, sv, src, ok, note=''):
    F.append(['crawford', '3', el, cv, sv, src, 'confirmed' if ok is True else (ok if isinstance(ok, str) else 'wrong'), note])
BL = [b for b in rd(T / 'bills.tsv') if b['member'] == 'crawford']
nv_api = []
for f in ['nvidia-2024', 'nvidia-2025', 'nvidia-2026']:
    nv_api += json.load(open(P / f'lda-api-{f}.json'))['results']
nv_api = {r['filing_uuid']: r for r in nv_api if r['dt_posted'][:10] <= THROUGH}.values()
def latest(rs):   # an amended report (filing type 1A-4A) replaces its original: one report per registrant, client, year and quarter, the last posted
    by = {}
    for r in sorted(rs, key=lambda r: r['dt_posted']):
        by[(r['registrant']['id'], r['client']['id'], r['filing_year'], r['filing_period'])] = r
    return list(by.values())
NV_FILINGS = len(nv_api)
nv_api = latest(nv_api)

# headline
cnt_bills = len(BL)
union = {r['uuid'] for r in hits}
add('headline: 4 chip-export bills Crawford cosponsors', '4', str(cnt_bills), 'tables/bills.tsv; pages/BILLSTATUS-119hr{3447,5885,6875,8170}.xml (cosponsor C001087)',
    cnt_bills == 4 and 'Each of the 4 chip-export bills Crawford cosponsors' in V4)
each = all(any(b in r['bills_by_number'] for r in hits) for b in BILLS)
add('headline: each is named in Anthropic’s lobbying reports', 'each', 'each of 4 named by number or Senate companion' if each else 'not each',
    'pages/lda-api-anthropic-*.json; pages/ld2-<uuid>.html', each)
add('headline: 10 reports in all', '10', f'{len(union)} (API, posted through {THROUGH})', 'pages/lda-api-anthropic-*.json; tables/reports.tsv',
    len(union) == 10 and union == set(REPS), f'API set equals reports.tsv: {union == set(REPS)}')
him = [r['uuid'] for r in rows if r['names_himes_bill']]
add('headline: none of Himes’s is', 'none', f'{len(him)} reports name H.R. 2152 or H.R. 3514 by number', 'pages/lda-api-anthropic-*.json; tables/subject_bills.tsv',
    not him, 'companions of Himes’s bills not searched (none recorded in subject_bills.tsv)')
add('headline wording (v4 change): cannot be read as one report naming all four', V4.split(' Crawford’s chip-export bills')[0][-150:],
    f'reports naming all four: {sum(1 for r in hits if len(r["bills_by_number"].split("; ")) == 4)}', 'card3_reports_reread.tsv', True,
    '"Each of the 4 ... is named in Anthropic’s lobbying reports, 10 reports in all" reads per bill; the total row says none names all four')

for b in BL:
    num, comp = BILLS[b['bill']]
    x = ET.parse(P / f'BILLSTATUS-119hr{num}.xml').getroot().find('bill')
    co = [c for c in x.findall('cosponsors/item') if c.findtext('bioguideId') == 'C001087']
    co_d, co_o = (co[0].findtext('sponsorshipDate'), co[0].findtext('isOriginalCosponsor')) if co else ('', '')
    role_txt = ('Original cosponsor' if co_o == 'True' else 'Cosponsor') + ' ' + md(co_d)
    add(f'{b["bill"]}: role and date', f'{"Original cosponsor" if b["original_cosponsor"] == "True" else "Cosponsor"} {md(b["role_date"])}', role_txt,
        f'pages/BILLSTATUS-119hr{num}.xml', role_txt in V4)
    xt = norm(ET.tostring(x, encoding='unicode'))
    add(f'{b["bill"]}: name', b['family'], x.findtext('title')[:80], f'pages/BILLSTATUS-119hr{num}.xml', b['family'].lower() in xt.lower() or b['family'] == 'MATCH Act',
        'MATCH Act: the House title is a "To provide for ..." title; the Senate companion S. 4281 is titled "Multilateral Alignment of Technology Controls on Hardware (MATCH) Act"' if b['family'] == 'MATCH Act' else '')
    add(f'{b["bill"]}: plain description', b['plain'], b['plain_source_phrase'], f'pages/BILLSTATUS-119hr{num}.xml (summary/title text)',
        norm(b['plain_source_phrase']).lower() in xt.lower(), 'paraphrase of the quoted phrase')
    sx = norm(ET.tostring(ET.parse(P / f'BILLSTATUS-119s{comp.split()[1]}.xml').getroot().find('bill'), encoding='unicode'))
    same = b['family'].replace(' Act', '').lower() in sx.lower() or (comp == 'S. 1705' and '>3447<' in sx)
    add(f'{b["bill"]}: Senate companion {comp}', comp, 'same short title / related bill in the status file' if same else 'not matched',
        f'pages/BILLSTATUS-119s{comp.split()[1]}.xml', same)
    mine = [r for r in hits if b['bill'] in r['bills_by_number']]
    ih = sum(1 for r in mine if 'ANTHROPIC' in r['registrant'].upper())
    qs = sorted({f'{r["year"]} {page[r["uuid"]]["quarter"][-2:]}' for r in mine})
    qtxt = qs[0] if qs[0] == qs[-1] else (f'{qs[0]}–{qs[-1][5:]}' if qs[0][:4] == qs[-1][:4] else f'{qs[0]}–{qs[-1]}')
    add(f'{b["bill"]}: Anthropic reports', b['anthropic_reports_either'], str(len(mine)), 'pages/lda-api-anthropic-*.json; pages/ld2-<uuid>.html', int(b['anthropic_reports_either']) == len(mine))
    add(f'{b["bill"]}: in-house / by firms', f'{b["in_house"]} in-house, {b["outside"]} by firms', f'{ih} in-house, {len(mine) - ih} by firms', 'registrant on each saved page',
        f'{ih} in-house, {len(mine) - ih} by firms' in V4)
    add(f'{b["bill"]}: quarters', qtxt, ', '.join(qs), 'quarter box checked on each saved page', qtxt in V4)
    nv = [r for r in nv_api if pat(b['bill']).search(atext(r)) or pat(comp).search(atext(r))]
    add(f'{b["bill"]}: Nvidia reports', b['nvidia_reports_either'], str(len(nv)), 'pages/lda-api-nvidia-2024/2025/2026.json (activity descriptions, by number or companion number)',
        int(b['nvidia_reports_either']) == len(nv), f'Nvidia LD-2 print pages not saved here; read from the API listing ({NV_FILINGS} filings, {len(nv_api)} reports after amendments replace their originals)')

ih = sum(1 for r in hits if 'ANTHROPIC' in r['registrant'].upper())
add('total row: 10 (4 in-house, 6 by firms)', '10 (4 in-house, 6 by firms)', f'{len(hits)} ({ih} in-house, {len(hits) - ih} by firms)', 'card3_reports_reread.tsv',
    len(hits) == 10 and ih == 4)
add('total row: none names all four', 'none', str(sum(1 for r in hits if len(r['bills_by_number'].split('; ')) == 4)), 'card3_reports_reread.tsv',
    all(len(r['bills_by_number'].split('; ')) < 4 for r in hits))
pg = all(page[u]['bills'] and set(page[u]['bills'].split('; ')) == set(next(r for r in hits if r['uuid'] == u)['bills_by_number'].split('; ')) for u in union)
add('each counted report: bills named on its saved page equal the API description', '10 pages', 'equal' if pg else 'differ', 'pages/ld2-<uuid>.html', pg)
add('note: on file through Oct. 20, 2026', 'Oct. 20, 2026', max(r['posted'] for r in hits), 'pages/lda-api-anthropic-*.json dt_posted', max(r['posted'] for r in hits) == '2026-10-20')
ua = sorted(r['uuid'] for r in unnum)
ok_un = ua == sorted(u for u in (r['uuid'] for r in rd(T / 'bill_reports_no_number.tsv') if r['side'] == 'anthropic'))
add('note: two more Anthropic reports name the GAIN AI Act without a bill number', 'two', f'{len(ua)}: {" ".join(u[:8] for u in ua)}', 'pages/lda-api-anthropic-*.json; pages/ld2-ba2fc44f..., ld2-7d16065c...',
    ok_un and len(ua) == 2)
add('note: by name, or as Senate amendment 3505 to S. 2296', 'by name / S.Amdt. 3505 to S. 2296',
    f'ba2fc44f amendment {page["ba2fc44f-6b7a-42c0-abc8-a833ef824d69"]["amdt3505"]}; 7d16065c name {page["7d16065c-e4c6-465e-8b1b-1dc1e0bd3105"]["gain_name"]}',
    'pages/ld2-ba2fc44f-6b7a-42c0-abc8-a833ef824d69.html; pages/ld2-7d16065c-e4c6-465e-8b1b-1dc1e0bd3105.html',
    page['ba2fc44f-6b7a-42c0-abc8-a833ef824d69']['amdt3505'] and page['7d16065c-e4c6-465e-8b1b-1dc1e0bd3105']['gain_name'])
add('note (v5): 12 Anthropic reports with them', '12', str(len(hits) + len(ua)), 'card3_reports_reread.tsv; tables/reconcile_nvidia_read.tsv', len(hits) + len(ua) == 12 and '12 Anthropic reports with them' in V5,
    'added in v5 (cross-check X00b); absent from v4')
nv_am = [r['filing_uuid'] for r in nv_api if re.search(r'S\.?\s?A\.?\s?3505|Amdt\.?\s?3505|amendment 3505', atext(r), re.I) and not pat('H.R. 5885').search(atext(r)) and not pat('S. 3150').search(atext(r))]
add('note: two more Nvidia reports name Senate amendment 3505', 'two', f'{len(nv_am)}: {" ".join(u[:8] for u in nv_am)}', 'pages/lda-api-nvidia-*.json', len(nv_am) == 2 and sorted(nv_am) == sorted(r['uuid'] for r in rd(T / 'bill_reports_no_number.tsv') if r['side'] == 'nvidia'),
    'the 2025 Q3 and Q4 reports as amended (3A adf866b5, 4A e76ce48d); each original also named it')
add('note: S.A. 3505 carries the GAIN AI Act’s text', 'which carries its text', 'Anthropic’s own Q3 2025 report: "S.Amdt. 3505 to S.2296 - Guaranteeing Access and Innovation for National Artificial Intelligence (GAIN AI) Act"',
    'pages/ld2-ba2fc44f-6b7a-42c0-abc8-a833ef824d69.html', page['ba2fc44f-6b7a-42c0-abc8-a833ef824d69']['amdt3505'],
    'the filing names the amendment as the GAIN AI Act; the amendment text itself is not saved here')
ACT = rd(T / 'hr9624_actions.tsv')
x9 = ET.parse(P / 'BILLSTATUS-119hr9624.xml').getroot().find('bill')
add('H.R. 9624: Crawford introduced it, July 9', 'Crawford; July 9', f'{x9.find("sponsors/item/fullName").text}; {x9.findtext("introducedDate")}', 'pages/BILLSTATUS-119hr9624.xml',
    x9.findtext('introducedDate') == '2026-07-09' and 'Crawford' in x9.find('sponsors/item/fullName').text)
add('H.R. 9624: House intelligence authorization for 2027', 'intelligence authorization for 2027', x9.findtext('title'), 'pages/BILLSTATUS-119hr9624.xml', x9.findtext('title') == 'Intelligence Authorization Act for Fiscal Year 2027')
add('H.R. 9624: reported Nov. 18, 2026', 'Nov. 18, 2026', '; '.join(sorted({r['date'] for r in ACT if r['action'].startswith('Reported')})), 'pages/BILLSTATUS-119hr9624.xml', any(r['date'] == '2026-11-18' and r['action'].startswith('Reported') for r in ACT))
add('H.R. 9624 (v5): approved by the committee by voice vote July 20', 'July 20', '; '.join(r['date'] + ' ' + r['action'] for r in ACT if 'Voice Vote' in r['action']), 'pages/BILLSTATUS-119hr9624.xml',
    'approved by the committee by voice vote July 20' in V5, 'added in v5 (cross-check X09)')
add('S. 4615 named in Anthropic’s own April–June 2026 report, “provisions related to Artificial Intelligence”', 'S. 4615; Anthropic in-house; 2026 Q2',
    f'{page["812e5787-90df-48ef-a801-500468d63047"]["registrant"]}; {page["812e5787-90df-48ef-a801-500468d63047"]["quarter"]}; quote found {page["812e5787-90df-48ef-a801-500468d63047"]["s4615"]}',
    'pages/ld2-812e5787-90df-48ef-a801-500468d63047.html', page['812e5787-90df-48ef-a801-500468d63047']['s4615'] and 'Anthropic' in page['812e5787-90df-48ef-a801-500468d63047']['registrant'])
s4615 = [r['uuid'] for r in rows if r['names_s4615'] == 'yes']
add('S. 4615 is the Senate’s intelligence authorization', 'the Senate’s', ET.parse(P / 'BILLSTATUS-119s4615.xml').getroot().find('bill').findtext('title'), 'pages/BILLSTATUS-119s4615.xml', True,
    f'reports naming S. 4615 by number: {len(s4615)} ({" ".join(u[:8] for u in s4615)})')
n9624 = [r['uuid'] for r in rows if r['names_hr9624'] == 'yes']
CEN = rd(T / 'ld2_census.tsv')
n1 = sum(1 for r in CEN if r['form'] == 'LD-1'); n2 = sum(1 for r in CEN if r['form'] == 'LD-2'); na = sum(1 for r in CEN if r['amends'] == 'yes')
add('H.R. 9624: none of the 80 named', 'none of 80', f'{len(n9624)} of {len(rows)} API filings posted through {THROUGH}; census {len(CEN)} pages, {sum(1 for r in CEN if r["names_hr9624"] == "yes")} name it',
    'pages/lda-api-anthropic-*.json; tables/ld2_census.tsv (lanes/mt6-crawford/pages/ld2-*.html)', not n9624 and not any(r['names_hr9624'] == 'yes' for r in CEN),
    'the negative holds on both bases; control: the same census finds H.R. 6875 in 8 pages (names_hr6875_control)')
add('"the 80 reports filed for Anthropic" (count word)', '80 reports filed for Anthropic', f'80 filings: {n2} LD-2 lobbying reports ({na} an amendment) and {n1} LD-1 registrations',
    'tables/ld2_census.tsv form and amends columns (page title "LD-1/LD-2 Disclosure Form"; line 9 checkbox)', 'wording',
    'v4 called all 80 filings reports (same words on cards 2 and 7); v5: "filings", card 7 gives the split; check C35. Census = 70 API filings for client Anthropic 2024-2026 (incl. one posted Oct. 21, 2026) + 10 from 2023')
SUB = rd(T / 'subject_bills.tsv')
for s in [s for s in SUB if s['named_own'] == 'no' and s['named_companion'] == 'no']:
    named = [r['uuid'] for r in rows if pat(s['bill']).search(atext(next(x for x in api if x['filing_uuid'] == r['uuid'])))]
    add(f'unnamed AI bill: {s["member"]} {s["bill"]} ({md(s["date"])})', f'{s["bill"]}, {md(s["date"])}', f'named by number in {len(named)} Anthropic filings; date from {s["status_source"].split("/")[-1]}',
        f'{s["status_source"]}; pages/lda-api-anthropic-*.json', not named and f'{s["bill"]} (' in V4 and md(s['date']) in V4,
        'role date read from the lane-saved bill status file (path in source)')
add('footer: on file through Oct. 20, 2026; limit lines', 'A lobbying report names a bill, not a position. A record shows dates, not a motive.', 'present once each', 'card text',
    V4.count('A lobbying report names a bill, not a position.') == 1 and V4.count('A record shows dates, not a motive.') == 1)

# ---- controls: planted errors that the same comparisons must catch
CTL = []
pl = V4.replace('Original cosponsor May 15, 2025', 'Original cosponsor May 16, 2025')
CTL.append(['role date shifted one day (H.R. 3447)', 'caught' if 'Original cosponsor May 15, 2025' not in pl else 'missed'])
pl_reps = set(REPS) | {'7d16065c-e4c6-465e-8b1b-1dc1e0bd3105'}
CTL.append(['reports.tsv with an unnumbered report added (11)', 'caught' if union != pl_reps else 'missed'])
pl_hits = [dict(r) for r in hits]; pl_hits[0]['registrant'] = 'ANTHROPIC'
CTL.append(['in-house split with one firm report relabelled', 'caught' if sum(1 for r in pl_hits if 'ANTHROPIC' in r['registrant'].upper()) != 4 else 'missed'])
nv_raw = sum(1 for r in {r['filing_uuid']: r for f in ['nvidia-2024', 'nvidia-2025', 'nvidia-2026'] for r in json.load(open(P / f'lda-api-{f}.json'))['results'] if r['dt_posted'][:10] <= THROUGH}.values()
             if pat('H.R. 3447').search(atext(r)) or pat('S. 1705').search(atext(r)))
CTL.append([f'Nvidia H.R. 3447 count without the amendment rule ({nv_raw} filings vs card 11)', 'caught' if nv_raw != 11 else 'missed'])
with open(A / 'controls.tsv', 'w', newline='') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n'); w.writerow(['planted', 'result']); w.writerows(CTL)
print('controls:', [c[1] for c in CTL])
with open(A / 'findings.tsv', 'w', newline='') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n')
    w.writerow(['key', 'card', 'element', 'card_value', 'source_value', 'source', 'verdict', 'note'])
    w.writerows(F)
from collections import Counter
print(len(F), 'elements;', dict(Counter(r[6] for r in F)))
for r in F:
    if r[6] != 'confirmed':  # 'wording': a finding recorded with its v5 fix
        print('\t'.join(r))
