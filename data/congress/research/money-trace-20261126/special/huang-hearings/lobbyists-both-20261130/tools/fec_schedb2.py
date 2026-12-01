#!/usr/bin/env python3
"""v2: the givers' side. (a) Every Schedule B line any committee reported paying TO one of the eight's 22 committees, 2023-2026
(api.open.fec.gov /schedules/schedule_b/, recipient_committee_id), so a PAC's gift can be dated by the PAC's own report (ruling R199)
and in-kind/memo lines seen. (b) For the 2023-2024 cycle, the 22 committees' own Schedule B lines to named recipients (refunds and
reimbursements to givers), queries listed in work/schedb_queries.txt (one recipient name per line: '<cid>\t<name>').
Pages in fec/api/ with sha256 in fec/MANIFEST.tsv. Usage: python3 -I tools/fec_schedb2.py to | from"""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import fec_fetch2 as ff
O = ff.O
def pull_sched(tag, params):
    out, page, extra = [], 1, {}
    while True:
        fp = os.path.join(O, 'fec/api', f'{tag}-p{page:03d}.json')
        if not os.path.exists(fp):
            b, shown = ff.api('/schedules/schedule_b/', dict(params, per_page=100, **extra))
            open(fp + '.part', 'wb').write(b); os.replace(fp + '.part', fp); ff.record(fp, shown)
        d = json.load(open(fp)); out += d['results']
        li = (d.get('pagination') or {}).get('last_indexes')
        if not d['results'] or not li: break
        extra = {k: v for k, v in li.items()}
        page += 1
    return out
if __name__ == '__main__':
    if sys.argv[1] == 'to':
        # (a) narrowed to the PACs of roster firms and companies found in the FEC committee master (lake.fec_committee_master_2026):
        # BGR PAC, BHFS-E PC PAC, Continental Strategy PAC, AnthroPAC (no Nvidia PAC is registered). A first unnarrowed pull
        # (schedb-to-<cid>-<year>, all givers incl. conduits' earmark memos) was stopped as too large; its saved pages stay listed, unused.
        for pac in ('C00359588', 'C00390583', 'C00919340', 'C00946111'):
            for per in (2024, 2026):
                r = pull_sched(f'schedb-pac-{pac}-{per}', dict(committee_id=pac, recipient_committee_id=ff.CM, two_year_transaction_period=per, sort='disbursement_date'))
                print(pac, per, len(r), flush=True)
    else:
        for ln in open(os.path.join(O, 'work/schedb_queries.txt')):
            c, nm = ln.rstrip('\n').split('\t')
            tag = f"schedb-from-{c}-2024-" + ''.join(ch for ch in nm.upper() if ch.isalnum())[:30]
            r = pull_sched(tag, dict(committee_id=c, recipient_name=nm, two_year_transaction_period=2024, sort='disbursement_date'))
            print(c, nm, len(r), flush=True)
