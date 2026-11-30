"""Path rewriting for the set tools copied into this repository, and the reverse map used when comparing rebuilt files.

On the owner's machine the tools name three folders by absolute path. In this repository each lives under data/:
    /mnt/data/projects/anthropic/congress          -> data/congress
    /home/kevin/nvidia                             -> data/nvidia
    /home/kevin/code/huang-three-chairmen-ties     -> data/huang-three-chairmen-ties
rewrite() replaces every string literal in a tool that starts with one of those paths by an expression computed from the tool's own
location (so the repository can sit anywhere), and adds one line defining _RC, _RNV and _RCH after the module docstring. Nothing else in
the tool changes. Docstrings and comments are left as they are.
to_project() maps the paths a rebuilt table prints back to the paths the project printed, so rebuilt files compare byte for byte."""
import ast, io, re, tokenize

PREFIXES = [('/home/kevin/code/huang-three-chairmen-ties', '_RCH'), ('/mnt/data/projects/anthropic/congress', '_RC'), ('/home/kevin/nvidia', '_RNV')]
MARK = '# repository paths (scripts/repo_paths.py)'


def _header(depth):
    return (f"import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[{depth}]); "
            f"_RNV = str(_rp.Path(__file__).resolve().parents[{depth + 1}] / 'nvidia'); "
            f"_RCH = str(_rp.Path(__file__).resolve().parents[{depth + 1}] / 'huang-three-chairmen-ties')  {MARK}\n")


def _offsets(text):
    starts, pos = [0], 0
    for line in text.splitlines(keepends=True):
        pos += len(line)
        starts.append(pos)
    return starts


def rewrite(text, depth_to_root):
    if MARK in text:
        return text
    starts = _offsets(text)
    off = lambda rc: starts[rc[0] - 1] + rc[1]
    edits = []
    toks = list(tokenize.generate_tokens(io.StringIO(text).readline))
    for i, t in enumerate(toks):
        if t.type == tokenize.STRING:
            m = re.match(r'([rRbBuU]*)([\'"]{1,3})', t.string)
            pre, q = m.group(1), m.group(2)
            if 'b' in pre.lower():
                continue
            body = t.string[len(pre) + len(q):-len(q)]
            for p, var in PREFIXES:
                if body == p or body.startswith(p + '/'):
                    rest = body[len(p):]
                    new = var if not rest else f'({var} + {pre}{q}{rest}{q})'
                    edits.append((off(t.start), off(t.end), new))
                    break
        elif t.type == getattr(tokenize, 'FSTRING_MIDDLE', -1) and toks[i - 1].type == tokenize.FSTRING_START:
            for p, var in PREFIXES:
                if t.string == p or t.string.startswith(p + '/'):
                    a = off(t.start)
                    edits.append((a, a + len(p), '{' + var + '}'))
                    break
    for a, b, new in sorted(edits, reverse=True):
        text = text[:a] + new + text[b:]
    # the header goes after the docstring and any __future__ import
    tree = ast.parse(text)
    line = 1
    for node in tree.body:
        if isinstance(node, ast.Expr) and isinstance(getattr(node, 'value', None), ast.Constant) and isinstance(node.value.value, str) and node is tree.body[0]:
            line = node.end_lineno + 1
            continue
        if isinstance(node, ast.ImportFrom) and node.module == '__future__':
            line = node.end_lineno + 1
            continue
        break
    ls = text.splitlines(keepends=True)
    ls.insert(line - 1, _header(depth_to_root))
    out = ''.join(ls)
    ast.parse(out)
    return out


def to_project(text, data_root, sets_root=None):
    """data_root: the absolute data/ folder the build ran against (str). Longest first, so nested roots map correctly."""
    pairs = [(data_root.rstrip('/') + '/huang-three-chairmen-ties', '/home/kevin/code/huang-three-chairmen-ties'),
             (data_root.rstrip('/') + '/congress', '/mnt/data/projects/anthropic/congress'),
             (data_root.rstrip('/') + '/nvidia', '/home/kevin/nvidia')]
    for a, b in pairs:
        text = text.replace(a, b)
    return text


# Paths of the owner's machine that no rebuild needs. The three roots above are kept (tables record what they read there, and
# to_project() maps the repository's data/ back to them); every other path on the machine becomes <owner's machine>/<file name>.
LOCAL_RX = re.compile(r'(?:/home/kevin(?!/nvidia(?=[/\s"\'<>|]|$))(?!/code/huang-three-chairmen-ties(?=[/\s"\'<>|]|$))|~(?=/(?:Downloads|\.venvs|code|repos|nvidia)\b)|'
                      r'/mnt/data/projects/(?!anthropic/congress(?=[/\s"\'<>|]|$))|/mnt/(?:work|vault|staging|lanes|fast)(?=/))[^\s"\'<>|`,;)\]]*')


def scrub_local(text):
    n = 0

    def rep(m):
        nonlocal n
        n += 1
        name = m.group(0).rstrip('/.').split('/')[-1]
        return "<owner's machine>/" + name
    return LOCAL_RX.sub(rep, text), n
