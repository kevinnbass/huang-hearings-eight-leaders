"""One summary of every audit and reader round of the five sets, for CHANGES.md and README.md (nothing typed here):
for each set's audit folder, its date (the time its findings were written, from IMPORT_MANIFEST.tsv), who read (one auditor, or
the numbers reader N and the story-and-fairness reader S), counts by verdict, the planted controls caught and missed (from the
table of planted faults and the round's dispositions), and its dispositions."""
import csv, re
import datetime as dt
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
HHREL = 'data/congress/research/money-trace-20261126/special/huang-hearings'
HH = REPO / HHREL
csv.field_size_limit(10 ** 9)
READER = {'read_n': 'reader N (numbers and quotations)', 'read_s': 'reader S (story and fairness)'}
# the table of planted faults for each reader round (the readers' copies of the cards carry them)
PLANTED = {'audit-r2': HH / 'audit-r2-controls/r2-planted.tsv', 'audit-r3': HH / 'audit-r3-controls/r3-planted.tsv',
           'audit-r4': HH / 'audit-r4-controls/r4-planted.tsv', 'audit-r5': HH / 'audit-r5-controls/r5-planted.tsv',
           'audit-r6': HH / 'audit-r6-controls/r6-planted.tsv', 'audit-r7': HH / 'audit-r7-controls/r7-planted.tsv',
           'audit-r8': HH / 'audit-r8-controls/r8-planted.tsv'}
VORDER = ['confirmed', 'wrong', 'not supported', 'wording', 'cannot check']


def rd(p):
    return list(csv.DictReader(open(p, encoding='utf-8', newline=''), delimiter='\t'))


def _mtimes():
    p = REPO / 'IMPORT_MANIFEST.tsv'
    if not p.exists():
        return {}
    return {r['path']: r.get('project_mtime_utc', '') for r in rd(p)}


def day(iso):
    d = dt.datetime.strptime(iso, '%Y-%m-%dT%H:%M:%SZ')
    m = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.'][d.month - 1]
    return f'{m} {d.day}, {d.year}'


def verdicts(rows):
    c = Counter((r.get('verdict') or '').strip().lower() or '(none)' for r in rows)
    keys = [k for k in VORDER if k in c] + sorted(k for k in c if k not in VORDER)
    return [(k, c[k]) for k in keys]


def planted(s, rnd):
    if rnd == 'audit-v4' and (HH / s / 'audit-v4/audit-v4-planted.tsv').exists():
        return [dict(r, set=s) for r in rd(HH / s / 'audit-v4/audit-v4-planted.tsv')]
    p = PLANTED.get(rnd)
    return [r for r in rd(p) if r['set'] == s] if p and p.exists() else []


def rounds(s):
    mt = _mtimes()
    out = []
    for d in sorted(p for p in (HH / s).glob('audit*') if p.is_dir()):
        dp = d / 'dispositions.tsv'
        readers = sorted(x for x in d.iterdir() if x.is_dir() and (x / 'findings.tsv').exists())
        if readers:
            kind = 'reader round'
            who = [(READER.get(x.name, x.name), x, rd(x / 'findings.tsv')) for x in readers]
        elif 'xcheck' in d.name or 'r200' in d.name or 'nvside' in d.name:
            kind = 'cross-check' if 'xcheck' in d.name else 'nvidia side' if 'nvside' in d.name else 'counting rule'
            who = [('one auditor', d, rd(d / 'findings.tsv'))] if (d / 'findings.tsv').exists() else []
        elif (d / 'findings.tsv').exists():
            kind = 'audit'
            who = [('one auditor, element by element', d, rd(d / 'findings.tsv'))]
        elif dp.exists():
            kind = 'cross-check' if 'xcheck' in d.name else 'counting rule'
            who = []
        else:
            continue
        times = [mt.get(f'{HHREL}/{s}/{x.relative_to(HH / s).as_posix()}/findings.tsv', '') for _, x, _ in who]
        if not any(times) and dp.exists():
            times = [mt.get(f'{HHREL}/{s}/{d.name}/dispositions.tsv', '')]
        times = [t for t in times if t]
        drows = rd(dp) if dp.exists() else []
        pl = planted(s, d.name) if kind == 'reader round' else []
        low = [' '.join(v or '' for v in r.values() if isinstance(v, str)).lower() for r in drows]
        missed = [r for r, t in zip(drows, low) if 'planted' in t and re.search(r'not caught|missed', t)]
        nwrong_n = 0
        for name, x, fr in who:
            if x.name == 'read_n':
                nwrong_n = sum(1 for r in fr if (r.get('verdict') or '').strip().lower() == 'wrong')
        pl_n = [r for r in pl if r['copy'] == 'copy_n']
        miss_n = [r for r in missed if 'read_n' in (r.get('reader') or '') or (r.get('reader') or '') == 'n']
        out.append({'set': s, 'round': d.name, 'kind': kind, 'date': day(max(times)) if times else '',
                    'readers': [(name, len(fr), verdicts(fr)) for name, x, fr in who],
                    'planted': len(pl), 'missed': len(missed), 'caught': len(pl) - len(missed) if pl else 0,
                    'missed_rows': missed,
                    # wrong numbers the numbers reader reported that were not planted ones (from the dispositions)
                    'real_wrong_n': sum(1 for r, t in zip(drows, low) if (r.get('reader') or '') in ('read_n', 'n')
                                        and 'wrong' in (r.get('verdict_of_reader') or r.get('verdict') or '').lower()
                                        and 'planted' not in t) if pl else None,
                    # findings the session classed as blocking (its class column: "BLOCKING", "real, BLOCKING", "(applied: blocking)"),
                    # planted faults excepted; None where the dispositions carry no class column
                    'blocking_real': (sum(1 for r, t in zip(drows, low) if re.search(r'BLOCKING|applied: blocking', r.get('class') or '')
                                          and 'POLISH' not in (r.get('class') or '') and 'planted' not in t) if drows and 'class' in drows[0] else
                                     # no class column: the readers' "wrong" and "not supported" findings, planted faults excepted
                                     sum(1 for r, t in zip(drows, low) if (r.get('verdict') or '').strip().lower() in ('wrong', 'not supported')
                                         and 'planted' not in t) if drows and 'verdict' in drows[0] else None),
                    'dispositions': len(drows), 'has_disp': dp.exists(),
                    'reverify': sorted(p.name for p in d.glob('*reverify*.tsv'))})
    return out
