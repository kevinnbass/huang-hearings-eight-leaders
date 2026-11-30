"""Re-verify every number on card 6 (v7) from the primary files themselves (not from tables/ or facts), after the r3 number reader
missed the planted "$5,275" (true $5,725). Writes audit-r3/card6_reverify.tsv: printed, what, source, value read, result.
Run: python3 -I audit-r3/tools/card6_reverify.py"""
import csv, html, re
from pathlib import Path
H = Path(__file__).resolve().parents[2]; PG = H / 'pages'
def txt(n):
    t = (PG / n).read_text(encoding='utf-8', errors='replace')
    if n.endswith(('.html', '.htm')): t = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<script.*?</script>|<style.*?</style>', ' ', t, flags=re.S | re.I)))
    return re.sub(r'\s+', ' ', t)
card = next(r for r in csv.DictReader(open(H / 'build' / 'cards_text.tsv', newline=''), delimiter='\t') if r['card'] == '6')['text']
rows = []
def row(printed, what, src, got, ok): rows.append([printed, what, src, got, 'confirmed' if (ok and printed in card) else 'FAIL'])
# station files: orders (spots, gross) and invoices (spot lines with the spot code, gross)
inv = sorted(PG.glob('fcc-*-invoice-*.txt')); od = sorted(PG.glob('fcc-*-order-*.txt'))
iv_n = sum(sum(1 for l in f.read_text(errors='replace').split('\n') if 'PFA26FL21TV01H' in l) for f in inv)
iv_usd = sum(float(re.search(r'Gross Total \$?([\d,]+\.\d\d)', txt(f.name)).group(1).replace(',', '')) for f in inv)
days = sorted(f'{m.group(1)}/{m.group(2)}' for f in inv for l in f.read_text(errors='replace').split('\n') if 'PFA26FL21TV01H' in l for m in [re.search(r'(\d\d)/(\d\d)/26', l)])
row('5 local TV spots', 'spots invoiced as aired', ' '.join(f.name for f in inv), str(iv_n), iv_n == 5)
row('$5,725 as invoiced', 'gross of the invoices', ' '.join(f.name for f in inv), f'{iv_usd:.2f}', abs(iv_usd - 5725) < .01)
row('Aug. 19 to Sept. 2, 2026', 'TV airings fall inside the ad dates', 'invoices', ' '.join(days), all('08/19' <= d <= '09/02' for d in days))
# Google's political ads report row for the ad aimed at Mast's district
g = [r for r in csv.DictReader(open(PG / 'repo-google-political-ads-pfa-20260916.csv', newline='', encoding='utf-8')) if r['Ad_ID'] == 'CR08230337604738875393'][0]
z = set(re.findall(r'(\d{5}),Florida', g['Geo_Targeting_Included']))
row('Aug. 19', 'Google Date_Range_Start', 'repo-google-political-ads-pfa-20260916.csv', g['Date_Range_Start'], g['Date_Range_Start'] == '2026-08-19')
row('Sept. 2, 2026', 'Google Date_Range_End', 'same', g['Date_Range_End'], g['Date_Range_End'] == '2026-09-02')
row('$20,000 to $25,000', 'Google spend range, USD', 'same', f"{g['Spend_Range_Min_USD']}-{g['Spend_Range_Max_USD']}", (g['Spend_Range_Min_USD'], g['Spend_Range_Max_USD']) == ('20000', '25000'))
cd = {}
for r in csv.DictReader(open(PG / 'census-tab20_cd11920_zcta520_natl.txt', newline='', encoding='utf-8-sig'), delimiter='|'):
    if r['GEOID_ZCTA5_20'] in z and int(r['AREALAND_PART'] or 0) > 0: cd.setdefault(r['GEOID_ZCTA5_20'], set()).add(r['GEOID_CD119_20'])
row('38 zip codes, each wholly or partly in his district', 'zip codes targeted; in FL-21 (GEOID 1221) by the Census table', 'Google row; census-tab20_cd11920_zcta520_natl.txt',
    f'{len(z)} targeted, {sum(1 for x in z if "1221" in cd.get(x, ()))} touch FL-21', len(z) == 38 and all('1221' in cd.get(x, ()) for x in z))
# Anthropic's announcements
a = txt('anthropic-publicfirst-20260721.html')
row('$40 million', 'Anthropic: total support', 'anthropic-publicfirst-20260721.html', 'bringing our total support to $40 million' if 'bringing our total support to $40 million' in a else '', 'bringing our total support to $40 million' in a)
raw = (PG / 'pfa-consensus-20260717.html').read_text(errors='replace'); dp = re.search(r'datePublished" content="([^"]+)"', raw).group(1)
row('July 17, 2026', 'Public First Action release naming Mast: the page datePublished and Mast in its list', 'pfa-consensus-20260717.html', dp, dp.startswith('2026-07-17') and 'Rep. Brian Mast' in txt('pfa-consensus-20260717.html'))
# dated contacts
row('March 11, 2025', 'Amodei roundtable', 'majorityleader-20250311-amodei.html', 'roundtable with Anthropic CEO', 'closed door roundtable with Anthropic CEO' in txt('majorityleader-20250311-amodei.html') and re.search(r'March 11|3/11/2025|2025-03-11', txt('majorityleader-20250311-amodei.html')) is not None)
f = txt('fortune-nvidia-hfac-20250502.txt')
row('May 2, 2025', 'Fortune publication date', 'fortune-nvidia-hfac-20250502.txt', re.search(r'PUBLISHED: (\S+)', f).group(1), 'PUBLISHED: 2025-05-02' in f)
row('May 4, 2026', 'gathering date as invited (Axios May 1)', 'axios-hfac-valley-20260501.web.txt', 'One informal gathering on May 4', 'One informal gathering on May 4' in txt('axios-hfac-valley-20260501.web.txt'))
row('June 25, 2026', 'Hudson event date', 'hudson-mast-20260625.html', 'June 25, 2026', 'June 25, 2026' in txt('hudson-mast-20260625.html'))
ax = txt('axios-iti-20260908-yahoo.html')
row('Sept. 8, 2026', 'Axios ITI report date', 'axios-iti-20260908-yahoo.html', 'Sept. 8 / September 8, 2026', bool(re.search(r'(Sept?\.? 8|September 8), 2026|2026-09-08', ax)))
lt = (PG / 'txt' / 'hfacdem-ai-dialogue-letter-20260918.pdf.txt').read_text(errors='replace')
row('Sept. 18, 2026', 'Meeks letter date', 'hfacdem-ai-dialogue-letter-20260918.pdf', 'September 18, 2026', 'September 18, 2026' in lt)
with open(H / 'audit-r3' / 'card6_reverify.tsv', 'w', newline='') as fo:
    w = csv.writer(fo, delimiter='\t', lineterminator='\n'); w.writerow(['printed', 'what', 'source', 'value_read', 'result']); w.writerows(rows)
for r in rows: print('\t'.join(r))
print('card 6 numbers:', len(rows), 'FAIL', sum(1 for r in rows if r[-1] != 'confirmed'))
