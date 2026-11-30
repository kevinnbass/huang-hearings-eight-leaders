"""Excerpts of saved news and organisation pages (material under copyright that is not an official record).

The repository does not hold these pages whole. For each one (listed in scripts/excerpt_pages.tsv) it holds, at the page's own
file name in the set's pages/ folder, an excerpt file: a header naming the page's address, the time it was read and the sha256 and
size of the whole saved page, then each passage of the page that a card quotes or relies on, with about one sentence of context on
each side, passages separated by a line "[…]". pages/EXCERPTS.tsv lists each excerpted file with the same facts.

Which passages: every string the set builders use that is found on the page: each cell of the sets' tables and tools tables (and
each quoted piece of a cell, and each piece of a quotation cut by an ellipsis), each quotation on the built cards, each string
constant of four words or more in the sets' tools (the checks hold some passages in their code), and the quotations of the
project's research rows. A passage is kept when it is found on the page's text (tags stripped, entities decoded, white space
collapsed; curly and straight quotes and case treated alike when finding it, the page's own characters kept).
The excerpt files are plain text; the set tools read them as they read the page (an HTML reader finds no tags, and for an excerpt
of a PDF, scripts/shims/pdftotext prints the text)."""
import ast, csv, hashlib, html, re, subprocess
from pathlib import Path

csv.field_size_limit(10 ** 9)
MARK = b'EXCERPT, not the whole page.'
FOLD = str.maketrans({'’': "'", '‘': "'", '“': '"', '”': '"', ' ': ' ', '–': '-', '—': '-'})


def page_text(p):
    p = Path(p)
    if p.suffix == '.pdf':
        real = next((x for x in ('/usr/bin/pdftotext', '/usr/local/bin/pdftotext') if Path(x).exists()), 'pdftotext')
        t = subprocess.run([real, '-layout', str(p), '-'], capture_output=True, text=True, check=True).stdout
    else:
        t = p.read_bytes().decode('utf-8', errors='replace')
        if p.suffix in ('.html', '.htm', '.xml', '.json'):
            if p.suffix == '.json':
                t = t.encode('utf-8').decode('unicode_escape', errors='replace') if '\\u' in t else t
                t = t.replace('\\/', '/')
            t = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', t)
            t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
    return re.sub(r'\s+', ' ', t.replace('​', '')).strip()


def fold(s):
    s = s.translate(FOLD)
    lo = s.lower()
    return lo if len(lo) == len(s) else s


def _strings_of_py(p):
    out = []
    try:
        tree = ast.parse(Path(p).read_text(encoding='utf-8'))
    except (SyntaxError, UnicodeDecodeError):
        return out
    for n in ast.walk(tree):
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and len(n.value.split()) >= 4:
            out.append(n.value)
    return out


def candidates(set_dirs, extra_tsvs=()):
    """Every string a set builder could look for on a saved page."""
    cells = set()
    for sd in set_dirs:
        sd = Path(sd)
        files = list((sd / 'tables').glob('*.tsv')) + list((sd / 'tools').glob('*.tsv')) + [sd / 'story.tsv', sd / 'build' / 'cards_text.tsv']
        for f in files:
            if f.exists():
                for row in csv.reader(open(f, encoding='utf-8', errors='replace', newline=''), delimiter='\t'):
                    cells.update(c for c in row if len(c.split()) >= 3)
        for f in (sd / 'tools').glob('*.py'):
            cells.update(_strings_of_py(f))
    for f in extra_tsvs:
        if Path(f).exists():
            for row in csv.reader(open(f, encoding='utf-8', errors='replace', newline=''), delimiter='\t'):
                cells.update(c for c in row if len(c.split()) >= 3)
    out = set()
    cells = {piece for c in cells for piece in re.split(r'\s*\|\|\s*', c)}      # some tables hold several passages in one cell, ' || ' apart
    for c in cells:
        c = re.sub(r'\s+', ' ', c).strip()
        if len(c.split()) <= 80:
            out.add(c)
        for q in re.findall(r'[“"]([^“”"]{12,600})[”"]', c):
            out.add(q.strip())
        for piece in re.split(r'\s*(?:…|\.\.\.)\s*', c):
            if 3 <= len(piece.split()) <= 80:
                out.add(piece.strip(' "“”'))
    return {fold(x.strip(' .,;:')) for x in out if len(x.split()) >= 3 and len(x) >= 15}


BOUND = re.compile(r'[.!?]["\')\]”’]?\s')


def _expand(text, a, b, n=1, cap=400):
    ends = [m.end() for m in BOUND.finditer(text)]
    before = [e for e in ends if e <= a]
    start = before[-(n + 1)] if len(before) > n else 0
    start = max(start, a - cap)
    after = [e for e in ends if e >= b]
    end = after[n] if len(after) > n else len(text)
    end = min(end, b + cap)
    return start, end


TS_LINE = re.compile(r'^\[\d+:\d{2}(?::\d{2})?\]')


def _raw_lines(full_path):
    raw = Path(full_path).read_bytes().decode('utf-8', errors='replace')
    raw = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', raw)
    return [re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', l)).replace('\u200b', '')).strip() for l in raw.split('\n')]


def excerpt_lines(full_path, cands, header):
    """A timestamped transcript ("[1:01:36] ..." one line each): the excerpt keeps whole lines, as saved, around each passage
    (one line before and after), so that a tool reading the page line by line finds the same lines."""
    lines = [l for l in _raw_lines(full_path) if l]
    folded = [fold(l) for l in lines]
    starts, pos = [], 0
    for f in folded:
        starts.append(pos); pos += len(f) + 1
    joined = ' '.join(folded)
    import bisect
    rng = []
    for c in cands:
        i = joined.find(c)
        while i >= 0:
            a = bisect.bisect_right(starts, i) - 1
            b = bisect.bisect_right(starts, i + len(c) - 1) - 1
            rng.append([max(0, a - 1), min(len(lines) - 1, b + 1)])
            i = joined.find(c, i + len(c))
    rng.sort()
    merged = []
    for a, b in rng:
        if merged and a <= merged[-1][1] + 1:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    body = '\n[…]\n'.join('\n'.join(lines[a:b + 1]) for a, b in merged)
    return (header + '\n\n' + (body or '(no passage of this page is quoted or relied on by the current cards)') + '\n').encode('utf-8'), len(merged)


def excerpt(full_path, cands, header):
    if sum(1 for l in _raw_lines(full_path) if TS_LINE.match(l)) >= 20:
        return excerpt_lines(full_path, cands, header)
    t = page_text(full_path)
    ft = fold(t)
    spans = []
    for c in cands:
        i = ft.find(c)
        while i >= 0:
            spans.append(_expand(t, i, i + len(c)))
            i = ft.find(c, i + len(c))
    spans.sort()
    merged = []
    for a, b in spans:
        if merged and a <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    body = '\n\n[…]\n\n'.join(t[a:b].strip() for a, b in merged)
    return (header + '\n\n' + (body or '(no passage of this page is quoted or relied on by the current cards)') + '\n').encode('utf-8'), len(merged)


def header_for(url, read_utc, full_sha, full_bytes):
    return (MARK.decode() + f' Address: {url or "(not recorded; see pages/EXCERPTS.tsv)"}. Read: {read_utc}. Whole saved page: sha256 {full_sha}, '
            f'{full_bytes} bytes. Below: each passage a card quotes or relies on, with about one sentence of context on each side.')


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canonical_url(p):
    """The page's own address, where it states one (canonical link, og:url, or a JSON 'url')."""
    try:
        t = Path(p).read_bytes().decode('utf-8', errors='replace')
    except OSError:
        return ''
    for rx in (r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)', r'<link[^>]+href=["\']([^"\']+)["\'][^>]+rel=["\']canonical',
               r'<meta[^>]+property=["\']og:url["\'][^>]+content=["\']([^"\']+)', r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:url',
               r'"url"\s*:\s*"(https?:[^"]+)"', r'^(?:URL|Source|Address)\s*:\s*(https?://\S+)'):
        m = re.search(rx, t, re.I | re.M)
        if m:
            return html.unescape(m.group(1)).replace('\\/', '/')
    return ''
