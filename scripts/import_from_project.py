"""Import the five card sets and every input their tools read from the project on the owner's machine into this repository.

Run:  python3 -I scripts/import_from_project.py [--project DIR]
      (only on the machine that holds the project; everyone else rebuilds from data/ with scripts/build_all.py)

Idempotent: a file whose bytes are already in place is left alone; a file that disappeared from a set is removed here (one file at a
time, never a folder tree). Writes:
  data/congress/research/money-trace-20261126/special/huang-hearings/<set>/   the set as it stands in the project (see SET_SKIP)
  data/congress/..., data/nvidia/..., data/huang-three-chairmen-ties/...        the inputs listed in scripts/inputs.tsv, vendored by mode
  data/MANIFEST.tsv        one row per vendored input: sha256, bytes, original path, original sha256/bytes, mode, source address, time read
  IMPORT_MANIFEST.tsv      one row per imported set file: set, version, path, sha256, bytes
  cards/<set>/NN.png, NN.html   the current cards, numbered as built
The set tools are copied with their absolute paths rewritten (scripts/repo_paths.py) so that they run from this repository."""
import argparse, zipfile, csv, datetime as dt, hashlib, io, json, os, re, shutil, sqlite3, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import repo_paths as RP  # noqa: E402
import excerpts as EX  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
DATA = REPO / 'data'
HHREL = 'research/money-trace-20261126/special/huang-hearings'
SETS = ['hfac', 'hpsci', 'china', 'banking', 'all']
SIBLINGS = ['common', 'xcheck-20261130', 'nvidia-side-20261130', 'lobbyists-both-20261130']
NOW = dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
ROOTS = {'C': ('/mnt/data/projects/anthropic/congress', DATA / 'congress'),
         'NV': ('/home/kevin/nvidia', DATA / 'nvidia'),
         'CH': ('/home/kevin/code/huang-three-chairmen-ties', DATA / 'huang-three-chairmen-ties')}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def skip_set_file(rel, done=()):
    """Files of a set folder that are not imported: agent prompts, caches, auditors' scratch, and the PNGs of superseded builds
    (their HTML and tables are kept: the checks' controls read them)."""
    parts = rel.split('/')
    if '__pycache__' in parts or rel.endswith('.pyc'):
        return True
    if any(p.startswith('SUBAGENT_PROMPT') for p in parts):
        return True
    if rel in RELOCATE:
        return False
    if parts[0] in IN_PROGRESS and parts[0] not in done:
        return True                   # a reader round still running (its copies hold planted faults, no dispositions yet): not included
    if len(parts) > 1 and parts[0].startswith('audit') and parts[1] == 'work':
        return True                   # auditors' scratch
    if len(parts) > 3 and parts[0].startswith('audit') and parts[1].startswith('read_') and parts[2] == 'work':
        return True                   # a reader's own scratch (raw filing scans, query outputs): its findings and dispositions are kept
    if len(parts) > 1 and parts[0].startswith('audit') and parts[1] in ('copy_n', 'copy_s'):
        return rel.endswith('.png')   # the readers' copies of the cards with planted faults: kept (a check reads them), labelled, no PNGs
    if 'planted' in rel.split('/')[-1]:
        return True                   # other files with planted faults: not shipped
    if rel.endswith('.png') and not (parts[0] in ('build', 'pages')):
        return True
    return False


SPELLING_V2_READ = {'spelling-v2/raw/2024347.tsv', 'spelling-v2/lake/own_2024.tsv'}
# a file of a measurement kept only in part: the lines a set reads (Banking's check reads the 2022-cycle lines naming McIntyre from this
# 45 MB extract; nothing records its sha256)
SIBLING_LINES = {('nvidia-side-20261130', 'spelling-v2/lake/own_2024.tsv'): 'MCINTYRE'}
IN_PROGRESS = ('audit-r8',)            # reader rounds still running: their copies hold planted faults and they have no dispositions yet


def finished_in(set_dir):
    """Rounds of IN_PROGRESS already finished for one set while others still run: both readers done and the set's dispositions written.
    Such a round is imported for that set (with its planted faults, from the round's control file, for that set only)."""
    return tuple(f for f in IN_PROGRESS if (set_dir / f / 'dispositions.tsv').exists()
                 and all((set_dir / f / r / 'DONE').exists() for r in ('read_n', 'read_s')))
# a control file a check reads, moved under the audit folder it belongs to (its name says it holds planted faults); the check's path follows
RELOCATE = {'audit-v4-planted.tsv': 'audit-v4/audit-v4-planted.tsv'}
CODE_PATCH = [("HERE / 'audit-v4-planted.tsv'", "HERE / 'audit-v4' / 'audit-v4-planted.tsv'"),
              ("HERE.parent / 'r2-planted.tsv'", "HERE.parent / 'audit-r2-controls' / 'r2-planted.tsv'"),
              ("HERE.parent / 'r3-planted.tsv'", "HERE.parent / 'audit-r3-controls' / 'r3-planted.tsv'"),
              ("HERE.parent / 'r4-planted.tsv'", "HERE.parent / 'audit-r4-controls' / 'r4-planted.tsv'"),
              ("HERE.parents[0] / 'r4-planted.tsv'", "HERE.parents[0] / 'audit-r4-controls' / 'r4-planted.tsv'"),
              ("HERE.parent / 'r5-planted.tsv'", "HERE.parent / 'audit-r5-controls' / 'r5-planted.tsv'"),
              ("HERE.parents[0] / 'r5-planted.tsv'", "HERE.parents[0] / 'audit-r5-controls' / 'r5-planted.tsv'"),
              ("HERE.parent / 'r6-planted.tsv'", "HERE.parent / 'audit-r6-controls' / 'r6-planted.tsv'"),
              ("HERE.parents[0] / 'r6-planted.tsv'", "HERE.parents[0] / 'audit-r6-controls' / 'r6-planted.tsv'"),
              ("HERE.parent / 'r7-planted.tsv'", "HERE.parent / 'audit-r7-controls' / 'r7-planted.tsv'"),
              ("HERE.parents[0] / 'r7-planted.tsv'", "HERE.parents[0] / 'audit-r7-controls' / 'r7-planted.tsv'"),
              ("HERE.parent / 'r8-planted.tsv'", "HERE.parent / 'audit-r8-controls' / 'r8-planted.tsv'"),
              ("HERE.parents[0] / 'r8-planted.tsv'", "HERE.parents[0] / 'audit-r8-controls' / 'r8-planted.tsv'"),
              # SOURCES.tsv rows that named a file by its absolute project path name the repository's copy relative to the set
              # (localize_sources): the check that looks for the absolute path also accepts the relative row it became
              ("srcs7 = lambda pth: {r['file'] for r in rd(pth)}",
               "srcs7 = lambda pth: {v for r in rd(pth) for v in (r['file'], __import__('os').path.normpath(str(HERE / r['file'])))}"),
              ("d = {r[0]: r[1] for r in rows[1:]}",
               "d = {k: r[1] for r in rows[1:] for k in (r[0], __import__('os').path.normpath(str(HERE / r[0])))}")]
# control tables at the top of the sets' folder that a check reads: imported into a labelled audit folder (the check's path follows)
ROOT_CONTROLS = {'r2-planted.tsv': 'audit-r2-controls/r2-planted.tsv', 'r3-planted.tsv': 'audit-r3-controls/r3-planted.tsv',
                 'r4-planted.tsv': 'audit-r4-controls/r4-planted.tsv', 'r5-planted.tsv': 'audit-r5-controls/r5-planted.tsv',
                 'r6-planted.tsv': 'audit-r6-controls/r6-planted.tsv', 'r7-planted.tsv': 'audit-r7-controls/r7-planted.tsv'}
ROOT_CONTROL_LABEL = ('CONTROL TABLE, NOT CARD CONTENT. The table in this folder lists the faults planted on purpose in a reader round\'s\n'
                      'copies of the cards (each set\'s audit-rN/copy_n and copy_s), so that a check can test that the readers caught them.\n')
CONTROL_LABEL = ('CONTROL COPIES, NOT THE CARDS. The pages in this folder are an independent reader\'s copy of this set\'s cards with\n'
                 'faults planted in them on purpose, to test that the reader catches them (the audit folder\'s dispositions.tsv says which\n'
                 'were caught). The cards are in the set\'s build/ folder and in cards/<set>/ at the repository root. The set\'s\n'
                 'tools/checks.py reads these copies as a control.\n')


LOCAL_LOG = []


def scrub_local_bytes(b, rel=''):
    """Paths of the owner's machine that the rebuild does not need (a Downloads folder in a style comment, a rendering venv, other
    projects) become <owner's machine>/<file name>; scripts/repo_paths.py scrub_local() is the one rule, which build_all.py also applies
    to every rebuilt file, so the comparison knows about it."""
    if Path(rel).suffix.lower() in ('.png', '.jpg', '.pdf', '.sqlite', '.fec', '.gif', '.zip'):
        return b, 0
    try:
        t = b.decode('utf-8')
    except UnicodeDecodeError:
        return b, 0
    t2, n = RP.scrub_local(t)
    return (t2.encode('utf-8'), n) if n else (b, 0)


def write_if_changed(dst, b):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() and dst.read_bytes() == b:
        return False
    tmp = dst.with_name(dst.name + '.importing')
    tmp.write_bytes(b)
    os.replace(tmp, dst)
    return True


SCRATCH_RX = re.compile(rb'/mnt/work/[^\s"\'<>,;)\]]*')


def scrub_scratch(b):
    """Scratch paths of the owner's machine are not published: each becomes <scratch>."""
    return SCRATCH_RX.sub(b'<scratch>', b)


# ------------------------------------------------------------------------------------------------ sets
def make_excerpts(project):
    """(set, file) -> (excerpt bytes, EXCERPTS.tsv row) for each page in scripts/excerpt_pages.tsv, from the project's whole page."""
    hh = Path(project) / HHREL
    lanes = sorted((Path(project) / 'research/money-trace-20261126/lanes').glob('mt6-*/rows.tsv'))
    cands = EX.candidates([hh / s for s in SETS], lanes)
    # passages a set's checks read that no card quotes (a post's byline and date), named by hand in scripts/excerpt_extra.tsv
    EXTRA = {}
    xp = REPO / 'scripts' / 'excerpt_extra.tsv'
    if xp.exists():
        for x in csv.DictReader(open(xp, encoding='utf-8'), delimiter='\t'):
            EXTRA.setdefault((x['set'], x['file']), []).append(x['passage'])
    urls = {}
    for s in SETS:
        sp = hh / s / 'pages' / 'SOURCES.tsv'
        if sp.exists():
            for r in csv.DictReader(open(sp, encoding='utf-8', newline=''), delimiter='\t'):
                f = Path(r.get('file') or '').name
                u = next((v for k, v in r.items() if k in ('url', 'url_or_note', 'source') and (v or '').startswith('http')), '')
                if f and u:
                    urls[(s, f)] = u
    out = {}
    for r in csv.DictReader(open(REPO / 'scripts' / 'excerpt_pages.tsv', encoding='utf-8'), delimiter='\t'):
        s, f = r['set'], r['file']
        full = hh / s / 'pages' / f
        if not full.exists():
            print(f'import: excerpt list names {s}/pages/{f}, which the set no longer has (skipped)')
            continue
        fb = full.read_bytes()
        sib = f.split('--', 1)
        url = urls.get((s, f)) or (urls.get((sib[0], sib[1])) if len(sib) == 2 else '') or EX.canonical_url(full)
        read = dt.datetime.fromtimestamp(full.stat().st_mtime, dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        if not url and f.endswith('.txt'):
            url = next((v for (ss, ff), v in urls.items() if ss == s and ff.rsplit('.', 1)[0] == f.rsplit('.', 1)[0]), '') or \
                next((r2['url'] for (ss, ff), (_, r2) in out.items() if ss == s and ff.rsplit('.', 1)[0] == f.rsplit('.', 1)[0] and r2['url']), '')
        twin = out.get((sib[0], sib[1])) if len(sib) == 2 else None
        if twin and twin[1]['full_sha256'] == sha(fb):     # the combined set's copy of a pair set's page: the same excerpt, byte for byte
            out[(s, f)] = (twin[0], dict(twin[1], file=f, kind=r['kind']))
            continue
        extra = [EX.fold(x) for (es, ef), xs in EXTRA.items() if (es, ef) == (r['set'], r['file']) for x in xs]
        b, n = EX.excerpt(full, list(cands) + extra, EX.header_for(url, read, sha(fb), len(fb)))
        out[(s, f)] = (b, {'file': f, 'kind': r['kind'], 'url': url, 'read_utc': read, 'full_sha256': sha(fb), 'full_bytes': len(fb),
                            'excerpt_sha256': sha(b), 'excerpt_bytes': len(b), 'passages': n})
    return out


def patch_sources(b, ex_rows):
    """In a set's pages/SOURCES.tsv, the sha256 (and size) of an excerpted page become the excerpt's: the file here is the excerpt."""
    lines = b.decode('utf-8').split('\n')
    for i, l in enumerate(lines):
        for r in ex_rows:
            if r['file'] in l.split('\t')[0] and r['full_sha256'] in l:
                l = l.replace(r['full_sha256'], r['excerpt_sha256'])
                l = re.sub(rf'(?<=\t){r["full_bytes"]}(?=\t|$)', str(r['excerpt_bytes']), l)
        lines[i] = l
    return '\n'.join(lines).encode('utf-8')


def import_sets(project, excerpts):
    rows, changed = [], 0
    hh = Path(project) / HHREL
    for s in SETS + SIBLINGS:
        ex_rows = [v[1] for (ss, f), v in excerpts.items() if ss == s]
        ex_files = {r['file'] for r in ex_rows}
        src, dst = hh / s, DATA / 'congress' / HHREL / s
        want = set()
        cited = set()
        if (src / 'pages' / 'SOURCES.tsv').exists():
            cited = set(re.findall(r'\b[0-9a-f]{64}\b', (src / 'pages' / 'SOURCES.tsv').read_text(encoding='utf-8', errors='replace')))
        if s in SIBLINGS:                     # a measurement's file that a set cites by sha256: kept byte for byte (its tools are never run here)
            cited = set().union(*[set(re.findall(r'\b[0-9a-f]{64}\b', (hh / x / 'pages' / 'SOURCES.tsv').read_text(encoding='utf-8', errors='replace')))
                                  for x in SETS if (hh / x / 'pages' / 'SOURCES.tsv').exists()])
        for dp, dn, fn in os.walk(src):
            dn.sort()
            for f in sorted(fn):
                p = Path(dp) / f
                rel = p.relative_to(src).as_posix()
                if skip_set_file(rel, finished_in(src)):
                    continue
                if s in ('nvidia-side-20261130', 'lobbyists-both-20261130') and re.match(r'(?:spelling-v2/)?work/', rel) and \
                        p.stat().st_size > 1_000_000:
                    continue                  # a measurement's large intermediate files (caches of FEC lines of 276 and 395 MB): not needed;
                                              # its small work files (hashes, check runs the sets cite, logs) are kept
                if s == 'nvidia-side-20261130' and re.match(r'spelling-v2/(?:raw|lake|bulk)/', rel) and rel not in SPELLING_V2_READ:
                    continue                  # the spelling re-scan's raw byte scans and bulk/lake extracts (780 MB, files up to 82 MB): only the
                                              # files the sets read are kept; the rest are listed in the measurement's own manifests
                if rel.startswith('pages/txt/') and rel[len('pages/txt/'):-4] in ex_files:
                    old_txt = dst / rel          # the text copy of an excerpted page: never the project's (whole) one; the build
                    if old_txt.exists():         # writes it again, from the current excerpt (one set writes it only when absent)
                        old_txt.unlink()
                        changed += 1
                    continue
                b = p.read_bytes()
                if (s, rel) in SIBLING_LINES:
                    w_ = SIBLING_LINES[(s, rel)]
                    ls_ = b.split(b'\n')
                    b = b'\n'.join([ls_[0]] + [l for l in ls_[1:] if w_.encode() in l.upper()]) + b'\n'
                    LOCAL_LOG.append((s, rel + f' (kept only the header and the lines naming {w_})', 0))
                if s == 'lobbyists-both-20261130' and rel == 'READ_SUMMARY.txt' and b'\nCORRECTION ' in b:
                    # the sets cite (sha256 in their SOURCES.tsv) the summary as it stood before a correction was appended to it: the
                    # repository keeps that version under the name they cite, and the appended correction beside it
                    i = b.index(b'\nCORRECTION ')
                    corr = b[i + 1:]
                    changed += write_if_changed(dst / 'READ_SUMMARY_CORRECTION.txt', corr)
                    want.add('READ_SUMMARY_CORRECTION.txt')
                    b = b[:i]
                if rel.startswith('pages/') and rel[len('pages/'):] in ex_files:
                    b = excerpts[(s, rel[len('pages/'):])][0]
                if rel == 'pages/SOURCES.tsv' and ex_rows:
                    b = patch_sources(b, ex_rows)
                if rel.startswith('tools/') and rel.endswith('.py') and not (s in SIBLINGS and sha(b) in cited):
                    t = b.decode('utf-8')
                    for a_, b_ in CODE_PATCH:
                        t = t.replace(a_, b_)
                    b = RP.rewrite(t, depth_to_root=6).encode('utf-8')
                rel = RELOCATE.get(rel, rel)
                if sha(b) in cited:
                    pass                      # a saved page the set cites by sha256 (pages/SOURCES.tsv): kept byte for byte, paths and all
                else:
                    b = scrub_scratch(b)
                b, nloc = (b, 0) if sha(b) in cited else scrub_local_bytes(b, rel)
                if nloc:
                    LOCAL_LOG.append((s, rel, nloc))
                changed += write_if_changed(dst / rel, b)
                want.add(rel)
                if len(rel.split('/')) == 3 and rel.split('/')[1] in ('copy_n', 'copy_s') and rel.split('/')[0].startswith('audit'):
                    lab = rel.rsplit('/', 1)[0] + '/CONTROL_COPIES_README.txt'
                    changed += write_if_changed(dst / lab, CONTROL_LABEL.encode())
                    want.add(lab)
                rows.append([s, set_version(src), f'data/congress/{HHREL}/{s}/{rel}', sha(b), len(b), sha(p.read_bytes()), p.stat().st_size, utc(p)])
        for dp, dn, fn in os.walk(dst, topdown=False):      # files no longer in the set: removed one by one
            for f in fn:
                rel = (Path(dp) / f).relative_to(dst).as_posix()
                if rel not in want and rel != 'EXCERPTS.tsv' and '__pycache__' not in rel and not (rel.startswith('pages/txt/') and rel[len('pages/txt/'):-4] in ex_files):
                    (Path(dp) / f).unlink()
                    changed += 1
            for d in dn:
                q = Path(dp) / d
                if q.is_dir() and not any(q.iterdir()):
                    q.rmdir()
    # a round still running for some sets: its control file only with the rows of the sets that have finished it (the others' planted
    # faults stay out while their readers read)
    for f in IN_PROGRESS:
        n = f.split('-')[1]
        src = hh / f'{n}-planted.tsv'
        fin = [x for x in SETS if f in finished_in(hh / x)]
        dst = DATA / 'congress' / HHREL / f'{f}-controls' / f'{n}-planted.tsv'
        if src.exists() and fin:
            ls = src.read_bytes().decode('utf-8').splitlines(keepends=True)
            col = ls[0].rstrip('\n').split('\t').index('set')
            b = ''.join([ls[0]] + [l for l in ls[1:] if l.split('\t')[col] in fin]).encode('utf-8')
            changed += write_if_changed(dst, b)
            changed += write_if_changed(dst.parent / 'CONTROL_README.txt', (ROOT_CONTROL_LABEL + f'\nThis copy holds only the rows of the sets that '
                                        f'finished this round ({", ".join(fin)}); the round is still running for the others.\n').encode())
            rows.append(['(controls)', 'n/a', f'data/congress/{HHREL}/{f}-controls/{n}-planted.tsv', sha(b), len(b), sha(src.read_bytes()),
                         src.stat().st_size, utc(src)])
    for name, rel in ROOT_CONTROLS.items():
        src = hh / name
        if src.exists():
            dst = DATA / 'congress' / HHREL / rel
            changed += write_if_changed(dst, src.read_bytes())
            changed += write_if_changed(dst.parent / 'CONTROL_README.txt', ROOT_CONTROL_LABEL.encode())
            rows.append(['(controls)', 'n/a', f'data/congress/{HHREL}/{rel}', sha(src.read_bytes()), src.stat().st_size, sha(src.read_bytes()), src.stat().st_size, utc(src)])
    return rows, changed


_VER = {}


def utc(p):
    import datetime as dt
    return dt.datetime.fromtimestamp(p.stat().st_mtime, dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def set_version(src):
    """The set's current version: the version its log of rounds (ROUNDS.md) names in its last round heading (the cards no longer print
    one)."""
    if src not in _VER:
        v = 'n/a'
        rp = src / 'ROUNDS.md'
        if rp.exists():
            heads = [l for l in rp.read_text(encoding='utf-8').splitlines() if l.startswith('## ')]
            for h in reversed(heads):
                m = re.findall(r'\bv(\d+(?:\.\d+)?)\b', h)
                if m:
                    v = 'v' + m[0]            # the first: a heading may also name another measurement's version ("spelling v2")
                    break
        _VER[src] = v
    return _VER[src]


# ------------------------------------------------------------------------------------------------ inputs
def orig_path(spec):
    k, rel = spec.split(':', 1)
    return Path(ROOTS[k][0]) / rel, ROOTS[k][1] / rel


FEC_KEEP_IDS = ('C00776526', 'C00946111', 'C00027466')


def fec_lines(b):
    """The lines of an FEC filing the set tools read, with the street lines of individuals blanked (the build never reads them):
    every line that is not an itemised schedule line (header, summary, text); every line naming Anthropic or Nvidia anywhere; every
    line naming one of FEC_KEEP_IDS in a field other than the filer's own (Scott's joint committee, AnthroPAC, the NRSC); the lines those lines point back to (their parent
    transactions); and the memo lines under a kept parent that names one of FEC_KEEP_IDS. Fields 12-13 (street 1, street 2) are emptied
    on every kept itemised line whose entity is IND."""
    t = b.decode('latin-1')
    lines = t.split('\n')
    recs = [l.split('\x1c') for l in lines]
    keep = set()
    by_tran = {}
    for i, r in enumerate(recs):
        if len(r) > 2:
            by_tran.setdefault(r[2].strip('"'), []).append(i)
    idparents = set()
    for i, (l, r) in enumerate(zip(lines, recs)):
        if not l.strip():
            continue
        if not re.match(r'"?S[A-E]', r[0]):
            keep.add(i)
            continue
        u = l.upper()
        if 'ANTHROP' in u or 'NVIDIA' in u or r[0].strip('"') == 'SB23':      # SB23: a committee's contributions to candidates
            keep.add(i)
        if any(c in [x.strip('"') for x in r[2:]] for c in FEC_KEEP_IDS):     # field 1 is the filer's own id
            keep.add(i)
            idparents.add(r[2].strip('"'))
    for i in list(keep):          # parents of kept lines
        r = recs[i]
        if len(r) > 3 and r[3].strip('"'):
            keep.update(by_tran.get(r[3].strip('"'), []))
    for i, r in enumerate(recs):  # memo lines under a parent kept for its committee id
        if len(r) > 3 and r[3].strip('"') in idparents:
            keep.add(i)
    out = []
    for i in sorted(keep):
        r = recs[i]
        if re.match(r'"?S[AB]', r[0]) and len(r) > 16 and r[5].strip('"') == 'IND':
            r = list(r); r[12] = ''; r[13] = ''
        out.append('\x1c'.join(r))
    return ('\n'.join(out) + ('\n' if t.endswith('\n') else '')).encode('latin-1'), f'{len(keep)} of {sum(1 for l in lines if l.strip())} lines'


def grep_lines(b, word):
    t = b.decode('utf-8', errors='surrogateescape')
    ls = t.splitlines(keepends=True)
    keep = [ls[0]] + [l for l in ls[1:] if word in l.upper()]
    return ''.join(keep).encode('utf-8', errors='surrogateescape'), f'header + {len(keep) - 1} of {len(ls) - 1} lines containing {word}'


def sqlite_subset(src, dst, tables):
    """A copy of the named tables only (rows in their stored order), in a new SQLite file; nothing else of the database."""
    tmp = dst.with_name(dst.name + '.importing')
    if tmp.exists():
        tmp.unlink()
    a = sqlite3.connect(f'file:{src}?mode=ro', uri=True)
    b = sqlite3.connect(tmp)
    for t in tables:
        sql = a.execute("select sql from sqlite_master where type='table' and name=?", (t,)).fetchone()[0]
        b.execute(sql)
        cols = [r[1] for r in a.execute(f'pragma table_info("{t}")')]
        rows = a.execute(f'select * from "{t}" order by rowid').fetchall()
        b.executemany(f'insert into "{t}" values ({",".join("?" * len(cols))})', rows)
    for (isql,) in a.execute("select sql from sqlite_master where type='index' and sql is not null and tbl_name in (%s) order by name" % ','.join('?' * len(tables)), tables):
        b.execute(isql)          # the same indexes, so that queries without a full ORDER BY return rows in the same order
    b.commit(); b.execute('vacuum'); b.close(); a.close()
    nb = tmp.read_bytes()
    if dst.exists() and dst.read_bytes() == nb:
        tmp.unlink()
    else:
        os.replace(tmp, dst)
    return f'tables {", ".join(tables)} only, with their indexes (rows in stored order)'


def py_extract(src_text, names, depth):
    """The named top-level functions and assignments of a project script, copied verbatim (decorators included), with the imports they use."""
    import ast
    tree = ast.parse(src_text)
    lines = src_text.splitlines(keepends=True)
    parts = []
    for node in tree.body:
        nm = getattr(node, 'name', None)
        if nm is None and isinstance(node, (ast.Assign, ast.AnnAssign)):
            tg = node.targets if isinstance(node, ast.Assign) else [node.target]
            nm = next((t.id for t in tg if isinstance(t, ast.Name)), None)
        if nm in names:
            start = min([node.lineno] + [d.lineno for d in getattr(node, 'decorator_list', [])])
            parts.append(''.join(lines[start - 1: node.end_lineno]))
    found = set()
    for p in parts:
        m = re.match(r'(?:@.*\n)*(?:def |)(\w+)', p)
        found.add(m.group(1) if m else '')
    return parts


def vendor_inputs(project_ok=True):
    man = []
    spec = list(csv.DictReader(open(REPO / 'scripts' / 'inputs.tsv', encoding='utf-8'), delimiter='\t'))
    for r in spec:
        src, dst = orig_path(r['input'])
        if r.get('dest'):
            dst = orig_path(r['dest'])[1]
        mode = r['mode']
        ob = src.read_bytes() if not mode.startswith(('sqlite_subset', 'zip_members')) else None
        note = ''
        if mode == 'whole':
            b = ob
            if r['input'].endswith('.json') and 'member_' in r['input']:
                b = scrub_local_bytes(scrub_scratch(b), '.json')[0]
            write_if_changed(dst, b)
        elif mode == 'fec_lines':
            b, note = fec_lines(ob)
            write_if_changed(dst, b)
        elif mode.startswith('rows:'):
            # a table's header and the rows whose first field is one of the ids named
            ids = set(mode.split(':', 1)[1].split(','))
            ls = ob.decode('utf-8', errors='surrogateescape').splitlines(keepends=True)
            keep = [ls[0]] + [l for l in ls[1:] if l.split('\t', 1)[0] in ids]
            b = ''.join(keep).encode('utf-8', errors='surrogateescape')
            note = f'header + the rows {", ".join(sorted(ids))} ({len(keep) - 1} of {len(ls) - 1})'
            write_if_changed(dst, b)
        elif mode.startswith('grep:'):
            b, note = grep_lines(ob, mode.split(':', 1)[1])
            write_if_changed(dst, b)
        elif mode.startswith('sqlite_subset:'):
            dst.parent.mkdir(parents=True, exist_ok=True)
            note = sqlite_subset(src, dst, mode.split(':', 1)[1].split(','))
            b = dst.read_bytes()
        elif mode.startswith('version_read_by:'):
            # the version of a file in a git repository that a set recorded reading (sha256 in its tables/inputs.tsv), from that repository's history
            import subprocess
            setname = mode.split(':', 1)[1]
            rec = {x['path']: x['sha256'] for x in csv.DictReader(open(Path(ROOTS['C'][0]) / HHREL / setname / 'tables' / 'inputs.tsv', encoding='utf-8'), delimiter='\t')}
            want_sha = rec.get(str(src))
            repo_dir, relp = ROOTS['CH'][0], str(src)[len(ROOTS['CH'][0]) + 1:]
            b, hit = ob, ''
            if want_sha and sha(ob) != want_sha:
                for c in subprocess.run(['git', '-C', repo_dir, 'log', '--format=%H', '-n', '200', '--', relp], capture_output=True, text=True, check=True).stdout.split():
                    v = subprocess.run(['git', '-C', repo_dir, 'show', f'{c}:{relp}'], capture_output=True, check=True).stdout
                    if sha(v) == want_sha:
                        b, hit = v, c
                        break
                if not hit:
                    raise SystemExit(f'import: no version of {src} in its history has the sha256 the {setname} set recorded')
            write_if_changed(dst, b)
            note = f'the version the {setname} set read' + (f' (commit {hit[:12]} of that repository; the file has changed since)' if hit else ' (the current file)')
            ob = b
        elif mode.startswith('zip_members:'):
            # a daily FEC e-filing archive (gigabytes): only the filings the build extracts, each byte for byte under its own name
            want = mode.split(':', 1)[1].split(',')
            buf = io.BytesIO()
            with zipfile.ZipFile(src) as zi, zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as zo:
                for m in want:
                    info = zi.getinfo(m)
                    zo.writestr(zipfile.ZipInfo(m, date_time=info.date_time), zi.read(m), compress_type=zipfile.ZIP_DEFLATED)
            b = buf.getvalue()
            write_if_changed(dst, b)
            note = f'{len(want)} of {len(zipfile.ZipFile(src).namelist())} filings: ' + ', '.join(want)
        elif mode == 'scrub_scratch':
            b = scrub_local_bytes(scrub_scratch(ob), str(src))[0]
            write_if_changed(dst, b)
        else:
            raise SystemExit(f'unknown mode {mode}')
        if mode.startswith(('sqlite_subset:', 'zip_members:')):
            h = hashlib.sha256()
            with open(src, 'rb') as fh:
                for chunk in iter(lambda: fh.read(1 << 22), b''):
                    h.update(chunk)
            osha, osz = h.hexdigest(), src.stat().st_size
        else:
            osha, osz = sha(ob), len(ob)
        man.append({'path': dst.relative_to(REPO).as_posix(), 'sha256': sha(b), 'bytes': len(b), 'mode': mode.split(':')[0],
                    'how': note or ('the whole file, as saved' if mode == 'whole' else mode), 'original_path': str(src),
                    'original_sha256': osha, 'original_bytes': osz,
                    'original_mtime_utc': dt.datetime.fromtimestamp(src.stat().st_mtime, dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
                    'read_utc': NOW, 'source': r['source'], 'what': r['what']})
    return man


# ------------------------------------------------------------------------------------------------ generated modules
def write_generated(project):
    """data/congress/scripts/: the two project scripts the set tools import or run, in the smallest form that gives the same result."""
    out = []
    # 1. alt_member_dossier_x.nvidia_facts and what it calls (china/tools/nvidia_compare.py imports it)
    sx = (Path(project) / 'scripts' / 'alt_member_dossier_x.py').read_text(encoding='utf-8')
    sd = (Path(project) / 'scripts' / 'alt_member_dossier_dark.py').read_text(encoding='utf-8')
    names_x = ['CHAIRMEN', '_NV_FACTS', '_nv_dossier_lines', 'nvidia_facts', '_nv_nhash', '_NVX', '_nvidia_extra', 'MAP_KEY', '_races_json']
    names_d = ['rows']
    px = py_extract(sx, names_x, 1); pdk = py_extract(sd, names_d, 1)
    got = sum(1 for _ in px) + len(pdk)
    assert got == len(names_x) + len(names_d), (got, 'extract incomplete')
    head = ('"""EXTRACT, not the project\'s whole script: the functions of the project\'s scripts/alt_member_dossier_x.py (sha256 '
            f'{sha(sx.encode())}) and scripts/alt_member_dossier_dark.py (sha256 {sha(sd.encode())}) that china/tools/nvidia_compare.py calls, '
            'copied verbatim by scripts/import_from_project.py. Only nvidia_facts() and what it uses."""\n'
            'from __future__ import annotations\nimport collections, csv, json, re\nfrom functools import lru_cache\nfrom pathlib import Path\n\n')
    body = ('ROOT = Path(__file__).resolve().parents[1]\nMT = ROOT / "research" / "money-trace-20261126"\n'
            'NV = Path("/home/kevin/nvidia/research")\n\n\n' + '\n\n'.join(pdk + px) + '\n')
    txt = RP.rewrite(head + body, depth_to_root=1)
    write_if_changed(DATA / 'congress' / 'scripts' / 'alt_member_dossier_x.py', txt.encode())
    out.append('data/congress/scripts/alt_member_dossier_x.py')
    # 2. member_db.py --member <key>: the hpsci set runs it; here it returns what the project's script returned when the set was built
    stub = ('"""STAND-IN, not the project\'s scripts/member_db.py (which reads a 1.1 GB database that is not in this repository).\n'
            'The hpsci set\'s tools/build_tables.py runs `member_db.py --member <key>` and saves its JSON as tables/member_<key>.json.\n'
            'This stand-in prints the JSON the project\'s script printed for that key when the set was built, vendored at\n'
            'data/congress/research/money-trace-20261126/member_db_member/<key>.json (data/MANIFEST.tsv gives its origin)."""\n'
            'import sys\nfrom pathlib import Path\n'
            "k = sys.argv[sys.argv.index('--member') + 1]\n"
            "sys.stdout.write((Path(__file__).resolve().parents[1] / 'research' / 'money-trace-20261126' / 'member_db_member' / f'{k}.json').read_text(encoding='utf-8'))\n")
    write_if_changed(DATA / 'congress' / 'scripts' / 'member_db.py', stub.encode())
    out.append('data/congress/scripts/member_db.py')
    return out


# ------------------------------------------------------------------------------------------------ cards
def copy_cards():
    n = 0
    for s in SETS:
        b = DATA / 'congress' / HHREL / s / 'build'
        for p in sorted(b.glob(f'{s}-*.png')) + sorted(b.glob(f'{s}-*.html')):
            m = re.fullmatch(rf'{s}-(\d+)\.(png|html)', p.name)
            if not m:
                continue
            n += write_if_changed(REPO / 'cards' / s / f'{int(m.group(1)):02d}.{m.group(2)}', p.read_bytes())
        want = {f'{int(re.fullmatch(rf"{s}-(\d+)\.(png|html)", p.name).group(1)):02d}.{p.suffix[1:]}' for p in b.glob(f'{s}-*.*')
                if re.fullmatch(rf'{s}-(\d+)\.(png|html)', p.name)}
        for q in sorted((REPO / 'cards' / s).glob('*')):
            if q.name not in want:
                q.unlink(); n += 1
    return n


ALLOWED_ABS = ('/usr/', '/lib', '/etc/', '/proc/', '/sys/', '/dev/', '/tmp/', '/var/', '/run/')
MAX_INPUT = 50 * 1000 * 1000


def guess_source(spec):
    p = spec.split(':', 1)[1]
    m = re.search(r'(?:^|/)(C\d{8})/(\d+)\.fec$', p)
    if m:
        return f'https://docquery.fec.gov/dcdev/posted/{m.group(2)}.fec', f'FEC electronic filing {m.group(2)} of committee {m.group(1)}'
    m = re.search(r'ld2-([0-9a-f-]{36})\.html$', p)
    if m:
        return f'https://lda.senate.gov/filings/public/filing/{m.group(1)}/print/', f'Senate lobbying report (LD-2) {m.group(1)}, printed form'
    m = re.search(r'BILLSTATUS-119([a-z]+)(\d+)\.xml$|bill-([a-z]+)(\d+)\.xml$', p)
    if m:
        t, n = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
        return f'https://www.govinfo.gov/bulkdata/BILLSTATUS/119/{t}/BILLSTATUS-119{t}{n}.xml', f'bill status record, {t.upper()} {n} (119th Congress)'
    if spec.startswith('CH:'):
        return 'https://github.com/kevinnbass/huang-three-chairmen-ties/blob/main/' + p, 'file of the published three-chairmen repository'
    if spec.startswith('NV:'):
        return 'derived: a table or saved page of the owner\u2019s Nvidia project', Path(p).name
    return 'derived: a file of the project (see what the set tools read it for)', Path(p).name


def trace_new_inputs(project, trace_dir):
    """Run every set's steps, as imported here, against the project's own folders (a scratch mirror whose data/ links to them, under
    strace, in a sandbox that can write only the mirror) and return the inputs the steps open that scripts/inputs.tsv does not list."""
    import shutil, subprocess, tempfile
    sys.path.insert(0, str(REPO / 'scripts'))
    import build_all as BA
    work = Path(tempfile.mkdtemp(prefix='huang-trace-', dir=trace_dir))
    d = work / 'data'
    d.mkdir()
    os.symlink(ROOTS['NV'][0], d / 'nvidia')
    os.symlink(ROOTS['CH'][0], d / 'huang-three-chairmen-ties')
    chain = [Path('congress')] + [Path('congress') / Path(*Path(HHREL).parts[:i]) for i in range(1, len(Path(HHREL).parts) + 1)]
    for c in chain + [Path('congress/scripts')]:
        (d / c).mkdir(parents=True, exist_ok=True)
    proj = Path(project)
    for c in [Path('congress')] + chain[:-1]:
        for e in sorted((proj / c.relative_to('congress')).iterdir()):
            rel = c / e.name
            if rel in chain or rel == Path('congress/scripts') or (d / rel).exists():
                continue
            os.symlink(e, d / rel)
    for e in sorted((proj / 'scripts').iterdir()):
        if e.name not in ('member_db.py', 'alt_member_dossier_x.py', 'round_close.py'):
            os.symlink(e, d / 'congress/scripts' / e.name)
    for g in ('member_db.py', 'alt_member_dossier_x.py'):
        shutil.copyfile(DATA / 'congress/scripts' / g, d / 'congress/scripts' / g)
    os.symlink(DATA / 'congress/research/money-trace-20261126/member_db_member', d / 'congress/research/money-trace-20261126/member_db_member')
    for s in SETS + SIBLINGS:
        shutil.copytree(DATA / 'congress' / HHREL / s, d / 'congress' / HHREL / s, ignore=shutil.ignore_patterns('__pycache__'))
    env = dict(os.environ, PATH=str(REPO / 'scripts/shims') + os.pathsep + os.environ.get('PATH', ''), TZ=BA.TZ, LC_ALL='C.UTF-8')
    opened, n = set(), 0
    for s in SETS:
        for argv in BA.steps()[s]:
            n += 1
            sd = d / 'congress' / HHREL / s
            log = work / f'{s}.{n}.strace'
            import shlex
            cmd = f'cd {shlex.quote(str(sd))} && exec strace -f -qq -e trace=openat,open,execve -o {shlex.quote(str(log))} ' + \
                ' '.join(shlex.quote(x) for x in [sys.executable, '-I', '-B', '-X', 'utf8'] + argv)
            pr = subprocess.run(['agent-sandbox', '--rw', str(work), '--no-net', '--', 'bash', '-c', cmd], cwd=work, env=env, capture_output=True, text=True)
            if pr.returncode != 0 and 'checks.py' not in argv[0]:
                print(f'  trace: {s} {argv[0]} exit {pr.returncode}: {(pr.stderr.strip().splitlines() or [""])[-1][:200]}')
            for line in open(log, errors='replace'):
                m = re.search(r'(?:openat|open|execve)\((?:AT_FDCWD, )?"([^"]+)"', line)
                if m and '= -1' not in line:
                    opened.add(m.group(1))
    new, bad = [], []
    listed = {r['input'] for r in csv.DictReader(open(REPO / 'scripts/inputs.tsv', encoding='utf-8'), delimiter='\t')}
    listed |= {r['dest'] for r in csv.DictReader(open(REPO / 'scripts/inputs.tsv', encoding='utf-8'), delimiter='\t') if r['dest']}
    pre = {'congress': 'C', 'nvidia': 'NV', 'huang-three-chairmen-ties': 'CH'}
    absroots = {ROOTS['C'][0]: 'congress', ROOTS['NV'][0]: 'nvidia', ROOTS['CH'][0]: 'huang-three-chairmen-ties'}
    for p in sorted(opened):
        for ar, nm in absroots.items():      # a link resolved by the reader (SQLite resolves links): the same input
            if p.startswith(ar + '/'):
                p = f'{d}/{nm}/' + p[len(ar) + 1:]
        if p.startswith(str(d) + '/'):
            rel = p[len(str(d)) + 1:]
            root, _, rest = rel.partition('/')
            if root not in pre or not os.path.isfile(p) or '__pycache__' in rest or rest.startswith(HHREL + '/') or rest.startswith('scripts/member_db.py') \
                    or rest.startswith('scripts/alt_member_dossier_x.py') or rest.startswith('research/money-trace-20261126/member_db_member/'):
                continue
            spec = f'{pre[root]}:{rest}'
            if spec in listed:
                continue
            size = os.path.getsize(p)
            if spec.split(':', 1)[1].startswith('scripts/'):
                bad.append((p + ' (a project script)', size)); continue
            (bad if size > MAX_INPUT else new).append((spec, size))
        elif p.startswith(str(work)) or p.startswith(str(REPO)) or p.startswith(ALLOWED_ABS) or p.startswith(sys.prefix) or '/site-packages' in p \
                or not os.path.isfile(p) or p.startswith(os.path.expanduser('~/.local/lib')):
            continue
        else:
            bad.append((p, os.path.getsize(p)))
    print(f'import: traced {n} steps in {work}; {len(new)} new inputs, {len(bad)} refused')
    if bad:
        for p, z in bad:
            print(f'  REFUSED (over 50 MB, or outside the three allowed roots): {p} ({z:,} bytes)')
        raise SystemExit('import: inputs refused; see above (vendor them by hand with a mode in scripts/inputs.tsv)')
    if new:
        rows = list(csv.DictReader(open(REPO / 'scripts/inputs.tsv', encoding='utf-8'), delimiter='\t'))
        for spec, z in new:
            src, what = guess_source(spec)
            rows.append({'input': spec, 'mode': 'whole', 'dest': '', 'source': src, 'what': what})
            print(f'  new input: {spec} ({z:,} bytes)')
        rows.sort(key=lambda r: r['input'])
        with open(REPO / 'scripts/inputs.tsv', 'w', encoding='utf-8', newline='') as f:
            w = csv.DictWriter(f, ['input', 'mode', 'dest', 'source', 'what'], delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(rows)
    return new


def regenerate_and_compare(project):
    """Rebuild the sets in place from data/ (no PNG rendering) so that what the excerpts change (text copies of excerpted pages, sha256
    columns) is what the repository's own build gives; then require every card page and card text to be the project's, byte for byte."""
    import subprocess
    r = subprocess.run([sys.executable, str(REPO / 'scripts/build_all.py'), '--no-png'], cwd=REPO)
    hh = Path(project) / HHREL
    rows, worse = [], []
    for s in SETS:
        here = DATA / 'congress' / HHREL / s
        for sub in ('tables', 'build', 'pages'):
            for p in sorted((here / sub).rglob('*')):
                if not p.is_file() or p.suffix == '.png' or '__pycache__' in p.parts:
                    continue
                rel = p.relative_to(here).as_posix()
                q = hh / s / rel
                same = q.exists() and scrub_local_bytes(scrub_scratch(q.read_bytes()), rel)[0] == p.read_bytes()
                if not same:
                    why = ('not in the project' if not q.exists() else
                           'text copy of an excerpted page' if rel.startswith('pages/txt/') else
                           'an excerpt of a news or organisation page (EXCERPTS.tsv)' if rel.startswith('pages/') and rel != 'pages/SOURCES.tsv' else
                           'records the sha256 of the excerpts, not of the whole pages; files named by an absolute path on the owner\u2019s machine name the repository\u2019s copy (its sha256 where only the lines read are kept)' if rel == 'pages/SOURCES.tsv' else
                           'records the sha256 of the excerpts, not of the whole pages' if rel == 'tables/quotes.tsv' else
                           'the owner\u2019s scratch paths replaced by <scratch>' if rel.startswith('tables/member_') else
                           'the project\u2019s check log is older than its current build; this is the log of the run on these files' if rel.startswith('build/checks/') else
                           'differs (see the file)')
                    rows.append([s, rel, why])
                    if sub == 'build' and (rel.endswith('.html') or rel.endswith('cards_text.tsv')):
                        worse.append(f'{s}/{rel}')
    buf = io.StringIO()
    w = csv.writer(buf, delimiter='\t', lineterminator='\n'); w.writerow(['set', 'file', 'how it differs from the project']); w.writerows(rows)
    write_if_changed(REPO / 'docs' / 'DIFFERS_FROM_PROJECT.tsv', buf.getvalue().encode())
    print(f'import: rebuilt in place (exit {r.returncode}); {len(rows)} files differ from the project (docs/DIFFERS_FROM_PROJECT.tsv); card pages that differ: {len(worse)}')
    if worse:
        raise SystemExit('import: these card files differ from the project: ' + ', '.join(worse))


def write_manifest(man):
    cols = ['path', 'sha256', 'bytes', 'mode', 'how', 'original_path', 'original_sha256', 'original_bytes', 'original_mtime_utc', 'read_utc', 'source', 'what']
    old = {}
    mp = DATA / 'MANIFEST.tsv'
    if mp.exists():
        old = {r['path']: r for r in csv.DictReader(open(mp, encoding='utf-8'), delimiter='\t')}
    for r in man:                       # an unchanged input keeps the time it was first read
        o = old.get(r['path'])
        if o and o['sha256'] == r['sha256'] and o['original_sha256'] == str(r['original_sha256']):
            r['read_utc'] = o['read_utc']
    buf = io.StringIO()
    w = csv.DictWriter(buf, cols, delimiter='\t', lineterminator='\n'); w.writeheader(); w.writerows(sorted(man, key=lambda r: r['path']))
    write_if_changed(mp, buf.getvalue().encode())


def localize_sources(rows):
    """A set's pages/SOURCES.tsv that names a file by its absolute path on the owner's machine (the Banking set's FEC filings): the
    path becomes the repository's copy, relative to the set's folder, and sha256 and bytes become that copy's where the repository
    keeps only the lines the tools read (the original's sha256 and bytes stay in data/MANIFEST.tsv). Recorded in docs/DIFFERS."""
    n = 0
    for s in SETS:
        p = DATA / 'congress' / HHREL / s / 'pages' / 'SOURCES.tsv'
        if not p.exists():
            continue
        t = p.read_text(encoding='utf-8')
        lines = t.split('\n')
        head = lines[0].split('\t')
        if 'file' not in head:
            continue
        fi, si = head.index('file'), head.index('sha256') if 'sha256' in head else None
        bi = head.index('bytes') if 'bytes' in head else None
        out = [lines[0]]
        for ln in lines[1:]:
            c = ln.split('\t')
            for ci in range(len(c)):         # every column that names a file by its absolute path (file, copied_from, source_path ...)
                for k, (root, dst) in ROOTS.items():
                    if c[ci].startswith(root + '/'):
                        q = dst / c[ci][len(root) + 1:]
                        if q.exists():
                            c[ci] = os.path.relpath(q, p.parent.parent)   # the set's tools run from the set's folder
                            if ci == fi:
                                b = q.read_bytes()
                                if si is not None and len(c) > si:
                                    c[si] = sha(b)
                                if bi is not None and len(c) > bi:
                                    c[bi] = str(len(b))
                            n += 1
                        elif ci != fi and si is not None and len(c) > si and len(c[fi]) and (p.parent / c[fi]).is_file() \
                                and sha((p.parent / c[fi]).read_bytes()) == c[si]:
                            # a file the repository does not keep at that path (a page's origin in another store): it is byte for byte
                            # the set's own copy (same sha256), so the column names that copy
                            c[ci] = os.path.relpath(p.parent / c[fi], p.parent.parent)
                            n += 1
                        break
            out.append('\t'.join(c))
        nt = '\n'.join(out)
        if nt != t:
            b = nt.encode('utf-8')
            p.write_bytes(b)
            for r in rows:
                if r[2] == p.relative_to(REPO).as_posix():
                    r[3], r[4] = sha(b), len(b)
    if n:
        print(f'import: {n} SOURCES.tsv rows that named a file on the owner\'s machine now name the repository\'s copy')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--project', default=ROOTS['C'][0])
    ap.add_argument('--trace-dir', default=None, help='where the tracing mirror is made (default: the system temporary folder)')
    ap.add_argument('--no-trace', action='store_true')
    a = ap.parse_args()
    excerpts = make_excerpts(a.project)
    rows, ch = import_sets(a.project, excerpts)
    buf = io.StringIO()                  # reader rounds running in the project now (left out): the README's status line names them
    w = csv.writer(buf, delimiter='\t', lineterminator='\n'); w.writerow(['set', 'folder', 'readers_done'])
    for s in SETS:
        for f in IN_PROGRESS:
            d = Path(a.project) / HHREL / s / f
            if d.is_dir() and f not in finished_in(Path(a.project) / HHREL / s):
                w.writerow([s, f, sum(1 for x in d.iterdir() if x.is_dir() and (x / 'DONE').exists())])
    write_if_changed(REPO / 'docs' / 'IN_PROGRESS.tsv', buf.getvalue().encode())
    for s in SETS:
        er = [v[1] for (ss, f), v in sorted(excerpts.items()) if ss == s]
        buf = io.StringIO()
        w = csv.DictWriter(buf, ['file', 'kind', 'url', 'read_utc', 'full_sha256', 'full_bytes', 'excerpt_sha256', 'excerpt_bytes', 'passages'],
                           delimiter='\t', lineterminator='\n')
        w.writeheader(); w.writerows(er)
        write_if_changed(DATA / 'congress' / HHREL / s / 'EXCERPTS.tsv', buf.getvalue().encode())
    gen = write_generated(a.project)
    if not a.no_trace:
        for _ in range(3):                  # a new input can lead a tool further; trace again until nothing new
            if not trace_new_inputs(a.project, a.trace_dir):
                break
            vendor_inputs()
    man = vendor_inputs()
    localize_sources(rows)
    for g in gen:
        b = (REPO / g).read_bytes()
        man.append({'path': g, 'sha256': sha(b), 'bytes': len(b), 'mode': 'generated', 'how': 'written by scripts/import_from_project.py (see its header)',
                    'original_path': '', 'original_sha256': '', 'original_bytes': '', 'original_mtime_utc': '', 'read_utc': NOW, 'source': '', 'what': 'stand-in or extract'})
    buf = io.StringIO()
    w = csv.writer(buf, delimiter='\t', lineterminator='\n'); w.writerow(['set', 'file', 'local_paths_rewritten'])
    w.writerows(sorted(LOCAL_LOG))
    write_if_changed(REPO / 'docs' / 'LOCAL_PATHS_REWRITTEN.tsv', buf.getvalue().encode())
    write_manifest(man)
    regenerate_and_compare(a.project)
    nc = copy_cards()
    oldi = {}
    ip = REPO / 'IMPORT_MANIFEST.tsv'
    if ip.exists():
        oldi = {r['path']: r for r in csv.DictReader(open(ip, encoding='utf-8'), delimiter='\t')}
    buf = io.StringIO()
    w = csv.writer(buf, delimiter='\t', lineterminator='\n')
    w.writerow(['set', 'version', 'path', 'sha256', 'bytes', 'project_sha256', 'project_bytes', 'project_mtime_utc', 'imported_utc'])
    for r in sorted(rows, key=lambda r: r[2]):
        o = oldi.get(r[2])
        w.writerow(r + [o['imported_utc'] if o and o['sha256'] == r[3] else NOW])
    write_if_changed(ip, buf.getvalue().encode())
    vers = {}
    for r in rows:
        vers.setdefault(r[0], r[1])
    print(f'import: {len(rows)} set files ({ch} changed), {len(man)} inputs, {nc} card files changed; versions ' + ', '.join(f'{k} {v}' for k, v in vers.items()))


if __name__ == '__main__':
    main()
