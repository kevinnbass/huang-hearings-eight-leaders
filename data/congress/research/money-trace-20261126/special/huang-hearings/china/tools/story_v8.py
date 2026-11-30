"""v8 (Nvidia's side round, 2026-11-30): story.tsv first. Inserts the Nvidia-side card as card 3 (beside the givers card), renumbers the rest
(old 3-9 become 4-10), and sets card 1's headline with Nvidia's like-for-like figure. Every number in a headline is computed from
tables/nvside_summary.tsv (never typed). Reads story-v7.tsv (the kept v7 copy), writes story.tsv with CRLF. Run: python3 -I tools/story_v8.py"""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import csv, io, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parents[1]
T = HERE / 'tables'
W = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten']


def rd(n):
    return list(csv.DictReader(open(T / n, newline='', encoding='utf-8'), delimiter='\t'))


def usd(v):
    return f'${float(v):,.0f}'


NS = {r['member_key']: r for r in rd('nvside_summary.tsv')}
PS = {r['key']: r for r in rd('pair_summary.tsv')}
pair_an = sum(float(PS[k]['counted_usd']) for k in PS)
pair_nv = sum(float(NS[k]['nv_usd']) for k in NS)
k, m = NS['khanna'], NS['moolenaar']
assert float(m['nv_usd']) == 0 and float(k['nv_usd']) == pair_nv   # "all to Khanna"
ak = [float(g['usd']) for g in rd('gifts.tsv') if g['member_key'] == 'khanna']
at_top = sum(1 for x in ak if x == float(k['an_largest_gift']))
assert int(k['nv_gifts_at_or_below_median']) * 2 >= int(k['nv_gifts'])          # "half of them $X or less"
H1 = (f'{usd(pair_an)} from people who list Anthropic as their employer to the two leaders of the committee Jensen Huang faces on Dec. 1; '
      f'people who list Nvidia gave them {usd(pair_nv)}, all to Khanna')
H3 = (f'{k["nv_people"]} people who list Nvidia gave Khanna {usd(k["nv_usd"])} in {k["nv_gifts"]} gifts, half of them '
      f'{usd(k["nv_median_gift"])} or less; {k["an_people"]} who list Anthropic gave him {usd(k["an_usd"])} in {k["an_gifts"]}, '
      f'{at_top} of them {usd(k["an_largest_gift"])}')
raw = (HERE / 'story-v7.tsv').read_bytes().decode('utf-8')
rows = list(csv.reader(io.StringIO(raw.replace('\r\n', '\n')), delimiter='\t'))
hdr, by = rows[0], {r[0]: r for r in rows[1:]}
ix = {h: i for i, h in enumerate(hdr)}
by['1'][ix['headline']] = H1
by['1'][ix['the_one_point']] += ('. v8 (Nvidia side): counted the same way, people who list Nvidia as their employer gave the pair '
                                  f'{usd(pair_nv)} ({k["nv_people"]} people, {k["nv_gifts"]} gifts), all to Khanna; Moolenaar $0')
by['1'][ix['rows_that_prove_it']] += '; tables/nvside_summary.tsv'
nv = [''] * len(hdr)
nv[ix['headline']] = H3
nv[ix['the_one_point']] = ('Nvidia’s side, counted by the Anthropic rule (committee reports, conduit earmarks, 48-hour notices): many small gifts from '
                           f'{k["nv_people"]} people, all filing California addresses (median gift {usd(k["nv_median_gift"])}, largest {usd(k["nv_largest_gift"])}), against '
                           f'{k["an_people"]} people giving mostly {usd(k["an_largest_gift"])}; Moolenaar none; Nvidia’s PAC no gifts through Sept. 30; his district and '
                           'Nvidia’s headquarters as the official pages state them, no conclusion drawn')
nv[ix['why_it_follows']] = 'card 2 is who gave on Anthropic’s side; card 3 is who gave on Nvidia’s, counted the same way (v8, Nvidia-side round)'
nv[ix['rows_that_prove_it']] = ('tables/nvside_summary.tsv; tables/nvside_givers.tsv; tables/nvside_gifts.tsv; pages/nvside-*; pages/xc8-khanna-our-district.html; '
                               'pages/xc8-clerk-K000389.html; pages/xc8-khanna-48h-2034953.fec; pages/xc-lda-nvidia-2025.json')
WHY = {'3': 'card 3 is Nvidia’s side of the givers; card 4 says when Anthropic’s gave, on one axis with what each did and Anthropic’s reports',
       '4': 'card 4 shows the bills on the axis; card 5 says what the chairmen asked for and whose reports name those bills, Anthropic’s and Nvidia’s',
       '5': 'card 5 is the four bills the chairmen named; card 6 is Moolenaar’s own bill and the other bills Anthropic’s reports name',
       '6': 'card 6 closes the bills; card 7 is the time the company itself sat before them',
       '7': 'card 7 is Anthropic before them; card 8 is what they say about the man coming next',
       '8': 'card 8 is what they say about Nvidia; card 9 is what the larger recipient has said to Anthropic',
       '9': 'closes the set'}
out_rows = [hdr]
for new, old in enumerate(['1', '2', None, '3', '4', '5', '6', '7', '8', '9'], 1):
    r = list(by[old]) if old else nv
    r[ix['card']] = str(new)
    if old in WHY:
        r[ix['why_it_follows']] = WHY[old]
    out_rows.append(r)
out = io.StringIO()
csv.writer(out, delimiter='\t', lineterminator='\r\n').writerows(out_rows)
(HERE / 'story.tsv').write_bytes(out.getvalue().encode('utf-8'))
print('story.tsv written:'); [print(' ', r[ix['card']], r[ix['headline']]) for r in out_rows[1:]]
