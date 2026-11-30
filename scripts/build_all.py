"""Rebuild every table and card page of the five sets from data/ and check them.

    python3 scripts/build_all.py --check      rebuild in a scratch copy, compare with the committed files, run every set's checks
    python3 scripts/build_all.py              rebuild in place, then render the PNGs (needs playwright; see requirements.txt)
    options: --sets hfac,banking   only these sets (the combined set 'all' reads the four pair sets' tables)
             --work DIR            where --check builds (default: a new temporary folder; it is left for inspection on failure)
             --no-png              in write mode, skip the PNG rendering

The steps of each set are in scripts/steps.tsv; each runs as `python3 -s -B -X utf8 <tool>` from the set's folder, with PYTHONHASHSEED=0 and a minimal environment, with no network,
database or key. Exit 0 only when every rebuilt file equals the committed one (after the normalisation below) and every set's
checks.py ends with FAIL 0.

What is normalised before comparing, and why (docs/REPRODUCIBILITY.md has the full list):
  1. absolute paths: the tools print the folders they read; the repository's own data/ folder is mapped back to the paths the project
     used on the owner's machine (scripts/repo_paths.py), so a table reads the same wherever the repository sits;
  2. inputs vendored in part (data/MANIFEST.tsv, mode other than 'whole'): where a rebuilt table records such an input's sha256 and size,
     they are mapped to the original file's sha256 and size, which the manifest records;
  3. the PNGs are not rebuilt by --check (a browser's pixels differ by machine and fonts); checks.py checks their sizes as committed,
     and two sets' checks test that each PNG is newer than its HTML: --check marks the committed PNGs as current before the checks run;
  4. file times: each vendored input gets back its original modification time (data/MANIFEST.tsv) and the tools run with
     TZ=America/Chicago, because the China set prints "FEC reports on file <date>" from the newest filing's file time.
"""
import argparse, csv, filecmp, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import repo_paths as RP  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
HHREL = Path('research/money-trace-20261126/special/huang-hearings')
ALL_SETS = ['hfac', 'hpsci', 'china', 'banking', 'all']
TEXT_EXT = {'.tsv', '.csv', '.txt', '.json', '.html', '.md', '.xml', '.log', '.css', ''}
COMPARED = ('tables', 'build', 'pages')
NOT_COMPARED = re.compile(r'\.png$|^build/capture\.json$|^build/capture\.log$')


def steps():
    out = {}
    for r in csv.DictReader(open(REPO / 'scripts' / 'steps.tsv', encoding='utf-8'), delimiter='\t'):
        out.setdefault(r['set'], []).append(r['argv'].split())
    return out


def subset_map():
    """sha256 and size of each input vendored in part, mapped to the original's."""
    m = []
    for r in csv.DictReader(open(REPO / 'data' / 'MANIFEST.tsv', encoding='utf-8'), delimiter='\t'):
        if r['mode'] not in ('whole', 'generated') and r['original_sha256']:
            m.append((r['sha256'], r['original_sha256'], r['bytes'], r['original_bytes']))
    return m


def normalise(path, data_root, smap):
    if path.suffix not in TEXT_EXT:
        return
    b = path.read_bytes()
    try:
        t = b.decode('utf-8')
    except UnicodeDecodeError:
        return
    t2 = RP.to_project(t, str(data_root))
    t2 = RP.scrub_local(t2)[0]          # the same rewrite of other local paths as the import (scripts/repo_paths.py)
    if 'checks' in path.parts:          # a check log printing {card: count} in the order the file system lists the cards: sorted by card
        t2 = re.sub(r'\{(\d+: \d+(?:, \d+: \d+)*)\}', lambda m: '{' + ', '.join(sorted(m.group(1).split(', '), key=lambda x: int(x.split(':')[0]))) + '}', t2)
    if any(s in t2 for s, *_ in smap):
        lines = t2.split('\n')
        for i, l in enumerate(lines):
            for s, o, nb, ob in smap:
                if s in l:
                    l = l.replace(s, o)
                    l = re.sub(rf'(?<![\d.]){nb}(?![\d.])', ob, l)
            lines[i] = l
        t2 = '\n'.join(lines)
    if t2 != t:
        path.write_bytes(t2.encode('utf-8'))


TZ = 'America/Chicago'   # the time zone of the machine the sets were built on; china/tools/build_cards.py dates "filings on file" by file times


def restore_mtimes():
    """Give each vendored input the modification time its original had (data/MANIFEST.tsv): one tool reads it (see TZ)."""
    import datetime as dt
    for r in csv.DictReader(open(REPO / 'data' / 'MANIFEST.tsv', encoding='utf-8'), delimiter='\t'):
        if r['original_mtime_utc']:
            t = dt.datetime.strptime(r['original_mtime_utc'], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=dt.timezone.utc).timestamp()
            p = REPO / r['path']
            if p.exists() and abs(p.stat().st_mtime - t) > 1:
                os.utime(p, (t, t))


def make_shadow(work):
    """work/data mirrors the repository's data/: every folder links to the repository's, except the chain down to the sets, which are copied
    (the tools write into their own set folder and find their inputs by walking up from it)."""
    src = REPO / 'data'
    chain = [Path('congress')] + [Path('congress') / Path(*HHREL.parts[:i]) for i in range(1, len(HHREL.parts) + 1)]
    for c in chain:
        (work / 'data' / c).mkdir(parents=True, exist_ok=True)
    for c in [Path('.')] + chain[:-1]:
        for e in sorted((src / c).iterdir()):
            rel = c / e.name
            if rel in chain:
                continue
            dst = work / 'data' / rel
            if not dst.exists():
                os.symlink(e, dst)
    hh = work / 'data' / 'congress' / HHREL
    for e in sorted((src / 'congress' / HHREL).iterdir()):
        shutil.copytree(e, hh / e.name, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'), symlinks=False)
    return work / 'data'


def checks_passed(last_line, returncode):
    """A set's checks pass only if checks.py exits 0 AND its last line says FAIL 0. Some sets' checks.py exit 0 whatever the count,
    so the printed count decides as much as the exit code."""
    m = re.search(r'checks: (\d+), FAIL (\d+)', last_line)
    return returncode == 0 and bool(m) and int(m.group(2)) == 0 and int(m.group(1)) > 0


def control_checks_rule():
    """Planted controls for checks_passed(): each must be judged as written, or build_all stops."""
    cases = [('checks: 26, FAIL 1', 0, False), ('checks: 26, FAIL 0', 1, False), ('no summary line', 0, False), ('checks: 0, FAIL 0', 0, False),
             ('checks: 26, FAIL 0', 0, True)]
    bad = [c for c in cases if checks_passed(c[0], c[1]) != c[2]]
    print(f'  control: the checks rule judges {len(cases)} planted results as written' + (f'; WRONG on {bad}' if bad else ' (e.g. "FAIL 1" with exit 0 fails)'))
    return not bad


def run_set(s, sd, data_root, smap, log, check_mode, render):
    ok, res = True, ''
    t_start = time.time() - 1
    env = {'PATH': str(REPO / 'scripts' / 'shims') + os.pathsep + os.environ.get('PATH', '/usr/bin:/bin'), 'HOME': os.environ.get('HOME', '/'), 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8', 'TZ': TZ, 'PYTHONHASHSEED': '0'}
    for argv in steps()[s]:
        if 'checks.py' in argv[0]:
            if check_mode or not render:   # PNGs not re-rendered: mark the committed ones as current for the checks' "PNG newer than HTML" test
                now = time.time() + 2
                for png in (sd / 'build').glob('*.png'):
                    os.utime(png, (now, now))
            elif render:
                r = subprocess.run([sys.executable, str(REPO / 'scripts' / 'render_png.py'), str(sd)])
                if r.returncode != 0:
                    print(f'  {s}: PNG rendering FAILED'); return False, 'render failed'
        t0 = time.time()
        p = subprocess.run([sys.executable, '-s', '-B', '-X', 'utf8'] + argv, cwd=sd, env=env, capture_output=True, text=True)
        last = (p.stdout.strip().splitlines() or [''])[-1]
        log.write(f'$ {s}: python3 {" ".join(argv)}  -> exit {p.returncode} ({time.time() - t0:.1f}s)\n{p.stdout[-3000:]}{p.stderr[-3000:]}\n')
        if 'checks.py' in argv[0]:
            res = last
            if not checks_passed(last, p.returncode):
                ok = False
            print(f'  {s}: {last}  (exit {p.returncode})')
        elif p.returncode != 0:
            print(f'  {s}: {" ".join(argv)} FAILED (exit {p.returncode}): {(p.stderr.strip().splitlines() or [""])[-1][:300]}')
            return False, f'{argv[0]} failed'
    # Outputs are put in the project's terms (paths, sha256 of partly kept inputs) once the set's last step has run, so that no tool
    # reads a path into the project (which a copy of this repository does not have); only files written by this run are touched.
    for sub in COMPARED:
        for f in (sd / sub).rglob('*') if (sd / sub).exists() else []:
            if f.is_file() and '__pycache__' not in f.parts and f.stat().st_mtime >= t_start and f.suffix != '.png':
                normalise(f, data_root, smap)
    return ok, res


def compare(s, built, committed):
    diffs = []
    for sub in COMPARED:
        for f in sorted((built / sub).rglob('*')) if (built / sub).exists() else []:
            if not f.is_file() or '__pycache__' in f.parts:
                continue
            rel = f.relative_to(built).as_posix()
            if NOT_COMPARED.search(rel):
                continue
            c = committed / rel
            if not c.exists():
                diffs.append(('new file', rel))
            elif not filecmp.cmp(f, c, shallow=False):
                diffs.append(('differs', rel))
    return diffs


def quote_control(s, sd, log):
    """Planted control for the quotation checks on excerpts: alter one letter of a quotation that a card prints and that rests only on
    an excerpt file (not on a member's post), in the excerpt and its text copy, run the set's checks.py, and require a FAIL; then
    put the files back. Returns (ran, caught, note)."""
    import excerpts as EX
    ex = sd / 'EXCERPTS.tsv'
    if not ex.exists():
        return False, True, 'no excerpted page'
    cards = (sd / 'build' / 'cards_text.tsv').read_text(encoding='utf-8')
    quotes = sorted({EX.fold(q.strip(' .,;:')) for q in re.findall(r'\u201c([^\u201c\u201d]{20,400})\u201d', cards) if len(q.split()) >= 4}, key=len, reverse=True)
    posts = sd.parents[3] / 'posts-study-20261126' / 'posts_all.tsv'
    pf = EX.fold(posts.read_text(encoding='utf-8', errors='replace')) if posts.exists() else ''
    for r in csv.DictReader(open(ex, encoding='utf-8'), delimiter='\t'):
        if r['passages'] in ('', '0'):
            continue
        f = sd / 'pages' / r['file']
        t = f.read_text(encoding='utf-8')
        ft = EX.fold(t)
        for q in quotes:
            i = ft.find(q)
            if i < 0 or q in pf:
                continue
            j = next((k for k in range(i + len(q) // 2, i + len(q)) if t[k].isalpha()), None)
            if j is None:
                continue
            new = 'e' if t[j].lower() == 'a' else 'a'
            # every saved page in the five sets that carries this quotation (an excerpt, its text copy, a sibling set's copy)
            targets = [x for x in sorted(sd.parent.glob('*/pages/**/*')) if x.is_file() and x.suffix in ('.html', '.txt', '.pdf', '.json', '.htm')
                       and q in EX.fold(x.read_text(encoding='utf-8', errors='replace'))]
            if any(not x.read_bytes().startswith(EX.MARK) and 'txt' not in x.parts for x in targets):
                continue          # the quotation is also on a page kept whole (an official record): not a test of the excerpts
            saved = {x: x.read_bytes() for x in targets}
            try:
                for x in targets:
                    xt = x.read_text(encoding='utf-8'); xf = EX.fold(xt); k = xf.find(q)
                    if k >= 0:
                        kk = next(m for m in range(k + len(q) // 2, k + len(q)) if xt[m].isalpha())
                        x.write_text(xt[:kk] + ('e' if xt[kk].lower() == 'a' else 'a') + xt[kk + 1:], encoding='utf-8')
                env = {'PATH': str(REPO / 'scripts' / 'shims') + os.pathsep + os.environ.get('PATH', ''), 'HOME': os.environ.get('HOME', '/'),
                       'LC_ALL': 'C.UTF-8', 'TZ': TZ, 'PYTHONHASHSEED': '0'}
                chk = next(a for a in steps()[s] if 'checks.py' in a[0])
                p = subprocess.run([sys.executable, '-s', '-B', '-X', 'utf8'] + chk + (['--out', str(sd / 'build' / 'checks-control')] if s in ('hfac', 'all', 'china') else []),
                                   cwd=sd, env=env, capture_output=True, text=True)
                last = (p.stdout.strip().splitlines() or [''])[-1]
                log.write(f'$ control {s}: one letter of a quotation altered in {len(targets)} saved files: {q[:80]}\n{p.stdout[-2000:]}\n')
                return True, not checks_passed(last, p.returncode), f'pages/{r["file"]} (and {len(targets) - 1} other copies), quotation "{q[:50]}...": {last}'
            finally:
                for x, b in saved.items():
                    x.write_bytes(b)
    return False, True, 'no quotation on its cards rests only on an excerpt'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--sets', default=','.join(ALL_SETS))
    ap.add_argument('--work')
    ap.add_argument('--no-png', action='store_true')
    a = ap.parse_args()
    sets = [s for s in a.sets.split(',') if s]
    smap = subset_map()
    restore_mtimes()
    t0 = time.time()
    print(f'build_all: {"check" if a.check else "write"}; sets {", ".join(sets)}; python {sys.version.split()[0]}')
    vf = subprocess.run([sys.executable, '-I', '-B', str(REPO / 'scripts' / 'verify_data.py')], capture_output=True, text=True)
    print('  ' + (vf.stdout.strip().splitlines() or ['verify_data: no output'])[-1])
    bad = vf.returncode != 0
    bad |= not control_checks_rule()
    if a.check:
        work = Path(a.work) if a.work else Path(tempfile.mkdtemp(prefix='huang-build-'))
        work.mkdir(parents=True, exist_ok=True)
        data_root = make_shadow(work)
    else:
        work, data_root = REPO / 'build-log', REPO / 'data'
        work.mkdir(exist_ok=True)
    log = open(work / 'build_all.log', 'w', encoding='utf-8')
    total_diffs = []
    for s in sets:
        sd = data_root / 'congress' / HHREL / s
        ok, res = run_set(s, sd, data_root, smap, log, a.check, not a.no_png)
        bad |= not ok
        if a.check:
            d = compare(s, sd, REPO / 'data' / 'congress' / HHREL / s)
            for kind, rel in d:
                print(f'  {s}: {kind}: {rel}')
            print(f'  {s}: {"same as committed" if not d else f"{len(d)} files differ from the committed ones"}')
            total_diffs += d
            ran, caught, note = quote_control(s, sd, log)      # after the comparison: it reruns the checks on altered copies
            print(f'  {s}: control, a quotation altered on an excerpt: ' + (('caught: ' if caught else 'NOT CAUGHT: ') if ran else 'not run: ') + note)
            bad |= not caught
    log.close()
    if not a.check and not a.no_png:
        r = subprocess.run([sys.executable, '-I', '-B', str(REPO / 'scripts' / 'copy_cards.py')] + sets, cwd=REPO)
        bad |= r.returncode != 0
    if set(sets) == set(ALL_SETS):   # the generated documents: written in write mode, compared in --check
        for extra in ('build_changes.py', 'make_evidence.py', 'build_readme.py'):
            r = subprocess.run([sys.executable, '-I', '-B', str(REPO / 'scripts' / extra)] + (['--check'] if a.check else []), cwd=REPO,
                               capture_output=True, text=True)
            print('  ' + (r.stdout.strip().splitlines() or [extra + ': no output'])[-1])
            bad |= r.returncode != 0
    bad |= bool(total_diffs)
    print(f'build_all: {"FAIL" if bad else "OK"}; {len(total_diffs)} files differ; {time.time() - t0:.0f}s' + f'; log {work / "build_all.log"}')
    if a.check and not a.work:
        print(f'build_all: the scratch copy is in {work} (delete it when done)')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
