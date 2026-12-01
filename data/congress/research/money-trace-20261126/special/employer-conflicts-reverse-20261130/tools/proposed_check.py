"""PROPOSED check for the shared build (not wired in; this folder writes nowhere else). It fails while a counted gift whose two filings give different
employers (EITHER direction: committee Anthropic / conduit other, or conduit Anthropic / committee other; and one side blank) has no row in the
project's conflict list, keyed by member, giver surname and gift date.
How the shared build would use it: after scripts/jfc_attrib_vs_transfer.py writes complete/k2/employer_conflicts.tsv, run the pairing
(tools/measure.py, or its logic moved into scripts/) and then this check; promote_sets.py / signoff.py refuse while it exits non-zero.
Run: python3 -I tools/proposed_check.py [--pairs P] [--listing L]     exit 0 = every conflict listed; 1 = unlisted conflicts (printed)."""
import csv, re, sys
from pathlib import Path
O = Path(__file__).resolve().parents[1]; M = O.parents[1]
def arg(n, d):
    return Path(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d
P = arg('--pairs', O / 'pairs.tsv'); L = arg('--listing', M / 'complete' / 'k2' / 'employer_conflicts.tsv')
CONF = ('committee Anthropic / conduit other', 'conduit Anthropic / committee other', 'one side blank (committee blank)', 'one side blank (conduit blank)')
def sur(n): return re.sub(r'[^A-Z]', '', (n or '').upper().split(',')[0])
listed = {(r['member_key'], sur(r['giver']), r['gift_date']) for r in csv.DictReader(open(L, newline=''), delimiter='\t')}
bad = []
for r in csv.DictReader(open(P, newline=''), delimiter='\t'):
    if r['source_table'] != 'donor_gifts' or r['klass'] not in CONF: continue
    if (r['member_key'], sur(r['name_as_filed'] or r['person_key']), r['date']) not in listed: bad.append(r)
for r in bad: print('UNLISTED', r['klass'], r['member_key'], r['person_key'], r['date'], r['usd'], 'committee:', r['committee_employer'], 'conduit:', r['conduit_employer'])
print(f'unlisted conflicts {len(bad)} (${sum(float(r["usd"]) for r in bad):,.2f}); listing {L}')
sys.exit(1 if bad else 0)
