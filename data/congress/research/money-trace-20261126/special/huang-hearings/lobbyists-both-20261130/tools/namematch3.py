#!/usr/bin/env python3
"""v3 (round 3, 2026-11-30): name matching between the committees' lines ("LAST, FIRST MIDDLE") and the lobbyist rosters.

old_staff_match / old_same  reproduce v2 exactly (recipient2.py 'who' test; gifts2.fec_match / combine2.same_person):
    the roster surname's space-separated tokens must all appear among the line surname's tokens, and the first letters agree.
    So 'CARL-YODER' (tokens CARL YODER) never matches a line filed 'CARLYODER' (one token): the cause of the v2 gap.
wide(line_name, person) -> basis or ''   the v3 matcher. Surname: letters only after removing accents, punctuation, spaces and suffixes
    (JR SR II III IV V ESQ MD PHD), compared whole; else the two surnames' parts in either order; else one part of a double surname;
    else one a truncation of the other (shorter >= 5 letters). First name: the same, an initial, a common short form (table NICK),
    a prefix of 3+ letters, or the roster's middle name or nickname. The basis names the surname and first-name test used.
A wide match is a CANDIDATE only: it is decided by reading the line (tools/decide3.py), never counted on the name alone."""
import pathlib as _rp; _RC = str(_rp.Path(__file__).resolve().parents[6]); _RNV = str(_rp.Path(__file__).resolve().parents[7] / 'nvidia'); _RCH = str(_rp.Path(__file__).resolve().parents[7] / 'huang-three-chairmen-ties')  # repository paths (scripts/repo_paths.py)
import re, unicodedata
SUFFIX = {'JR', 'SR', 'II', 'III', 'IV', 'V', 'ESQ', 'MD', 'PHD', 'DDS', 'CPA', 'RET'}
PREFIX = {'MR', 'MRS', 'MS', 'MISS', 'DR', 'HON', 'REV', 'PROF', 'SEN', 'REP', 'AMB', 'GEN', 'COL', 'CAPT', 'THE'}
GROUPS = """ABIGAIL ABBY ABBIE|ALEXANDER ALEX AL SANDY XANDER|ALEXANDRA ALEX ALEXA SANDRA ALLIE LEXI|ALFRED AL ALFIE FRED|ALBERT AL BERT|ANDREW ANDY DREW|
ANTHONY TONY|ARTHUR ART|BARBARA BARB BARBIE BABS|BENJAMIN BEN BENNY BENJI|BRADLEY BRAD|BRIDGET BRIDIE|CATHERINE CATHY CATE KATE KATIE KAT CAT|
KATHERINE KATHY KATE KATIE KAT KATHRYN KATHLEEN KAY|CHARLES CHARLIE CHUCK CHAS CHAZ|CHRISTOPHER CHRIS KIT TOPHER|CHRISTINE CHRIS CHRISSY TINA|
CHRISTINA CHRIS TINA|DANIEL DAN DANNY|DAVID DAVE DAVY|DEBORAH DEBBIE DEB DEBRA|DONALD DON DONNIE|DOUGLAS DOUG|EDWARD ED EDDIE TED NED|
EDWIN ED|ELIZABETH LIZ BETH BETSY LIZZIE ELIZA BETTY LISA LIBBY ELLIE|ELEANOR ELLIE NORA|EMILY EM EMMY|FRANCIS FRANK FRAN|FRANKLIN FRANK|
FREDERICK FRED FREDDY RICK|GERALD JERRY GERRY|GREGORY GREG|HAROLD HAL HARRY|HENRY HANK HARRY|HERBERT HERB|ISABELLA BELLA IZZY|JACOB JAKE|
JAMES JIM JIMMY JAMIE JAY|JANET JAN|JEFFREY JEFF GEOFFREY|JENNIFER JEN JENNY JENN|JESSICA JESS JESSIE|JONATHAN JON JOHN|JOHN JACK JOHNNY JON|
JOSEPH JOE JOEY|JOSHUA JOSH|JUDITH JUDY|KENNETH KEN KENNY|KIMBERLY KIM|LAWRENCE LARRY|LEONARD LEN LENNY LEO|MARGARET MAGGIE MEG PEGGY PEG MARGE GRETA MARGIE|
MATTHEW MATT|MICHAEL MIKE MICK MICKEY|MICHELLE SHELLY|MITCHELL MITCH|NATHANIEL NATE NAT|NATHAN NATE|NICHOLAS NICK NICKY|NICOLE NIKKI NICKI|
PATRICIA PAT PATTY TRISH TRICIA|PATRICK PAT PATTY|PETER PETE|PHILIP PHIL PHILLIP|RANDALL RANDY|RAYMOND RAY|REBECCA BECKY BECCA|RICHARD RICK RICH DICK RICKY RICHIE|
ROBERT ROB BOB BOBBY ROBBIE BERT|RONALD RON RONNIE|SAMANTHA SAM SAMMY|SAMUEL SAM SAMMY|STEPHEN STEVE STEVIE|STEVEN STEVE|STEPHANIE STEPH|
SUSAN SUE SUSIE SUZY|SUZANNE SUE SUZY|TERRENCE TERRY|THEODORE TED TEDDY THEO|THOMAS TOM TOMMY|TIMOTHY TIM TIMMY|VICTORIA VICKY TORI|
VINCENT VINCE|WALTER WALT WALLY|WILLIAM BILL BILLY WILL WILLIE LIAM|ZACHARY ZACH ZACK|GEORGE|SARAH SALLY SADIE|ALLISON ALLIE ALI|
ANNA ANN ANNIE|ANNE ANN ANNIE|LAUREN LAURIE|MADELINE MADDIE|MEGAN MEG|VALERIE VAL|EVAN EV|GABRIEL GABE|GABRIELLE GABBY|
HOWARD HOWIE|JACQUELINE JACKIE|JOANNA JO|LOUIS LOU|MARTIN MARTY|MAXWELL MAX|NORMAN NORM|OLIVIA LIV|RANDOLPH RANDY|ROSEMARY ROSE ROSIE|
SAMUELA SAM|STANLEY STAN|THADDEUS THAD|TRIPP|ELLEN|DOROTHY DOT DOTTIE|CYNTHIA CINDY|LEONARDO LEO|BRIAN|JUSTIN|KYLE|"""
NICK = {}
for grp in GROUPS.replace('\n', '').split('|'):
    ws = grp.split()
    for w in ws: NICK.setdefault(w, set()).update(ws)
def deacc(x): return ''.join(c for c in unicodedata.normalize('NFKD', x or '') if not unicodedata.combining(c))
def U(x): return re.sub(r'\s+', ' ', deacc(x).upper()).strip()
def nrm(x): return re.sub(r'[^A-Z0-9]+', ' ', U(x)).strip()
def toks(x): return [t for t in re.sub(r"['’`]", '', U(x)).replace('-', ' ').replace('.', ' ').replace(',', ' ').split() if t]
def compact(ts): return ''.join(re.sub(r'[^A-Z]', '', t) for t in ts)
def split_line(name):
    """'LAST, FIRST MIDDLE SUFFIX' -> (surname tokens, given tokens), suffixes and titles dropped"""
    n = U(name)
    if ',' in n:
        last, rest = n.split(',', 1)
    else:
        p = n.split(); last, rest = (p[-1] if p else ''), ' '.join(p[:-1])
    lt = [t for t in toks(last) if t not in SUFFIX]
    gt = [t for t in toks(rest) if t not in SUFFIX and t not in PREFIX]
    return lt, gt
def person(first, middle, last, nickname='', suffix=''):
    f = [t for t in toks(first) if t not in PREFIX]
    mid = [t for t in toks(middle) if t not in SUFFIX]
    nick = set(toks(nickname)) | set(re.findall(r'"([A-Za-z]+)"', (middle or '') + ' ' + (first or '')))
    nick = {nrm(x) for x in nick if x}
    lt = [t for t in toks(last) if t not in SUFFIX]
    return dict(first=f, middle=mid, last=lt, nick=nick, lastc=compact(lt), firstc=compact(f[:1]))
# ---------------------------------------------------------------- the v2 predicates, verbatim in effect
def old_staff_match(line_name, s_last_nrm, s_first_nrm, s_nick):
    """recipient2.py: s['last'] (nrm of last_name), s['first'] (nrm of first_name), s['nick'] (space-joined)"""
    n = (line_name or '').upper(); last = nrm(n.split(',')[0]); first = nrm(n.split(',')[1]) if ',' in n else ''
    return bool(s_last_nrm and set(s_last_nrm.split()) <= set(last.split()) and first[:1] and (first[:1] == s_first_nrm[:1] or any(first[:1] == k[:1] for k in s_nick.split())))
def old_same(line_name, giver):
    """combine2.same_person (and gifts2.fec_match's individual test, identical in effect)"""
    n = U(line_name)
    if ',' in n: last, first = nrm(n.split(',')[0]), nrm(n.split(',')[1])
    else:
        p = nrm(n).split(); last, first = (p[-1] if p else ''), (p[0] if p else '')
    gt = [t for t in nrm(giver).split() if len(t) > 1]
    return bool(last) and all(t in gt for t in last.split()) and bool(first[:1]) and any(t[0] == first[0] for t in gt if t not in last.split())
# ---------------------------------------------------------------- v3
def surname_basis(lt, pt):
    a, b = compact(lt), compact(pt)
    if not a or not b: return ''
    if lt == pt: return 'surname as filed'
    if a == b: return 'surname without punctuation or spaces'
    if len(lt) > 1 and len(pt) > 1 and sorted(lt) == sorted(pt): return 'double surname in the other order'
    if compact(sorted(lt)) == compact(sorted(pt)): return 'double surname in the other order'
    if len(pt) > 1 or len(lt) > 1:
        sl, sp = set(lt), set(pt)
        if (sl < sp or sp < sl) and max(len(t) for t in (sl & sp) or ['']) >= 3: return 'one part of a double surname'
        # hyphen dropped on one part only, e.g. CARLYODER vs CARL YODER handled above; YODER vs CARLYODER:
    if len(a) >= 5 and len(b) >= 5 and a != b and (a.startswith(b) or b.startswith(a)) and min(len(a), len(b)) >= 5: return 'surname truncated'
    if len(pt) > 1 and (a == compact(pt[-1:]) or a == compact(pt[:1])) and len(a) >= 3: return 'one part of a double surname'
    return ''
def strict_first(line_name, p):
    """the reverse check: '' when the line's first name agrees in full (same, short form, prefix, middle name or nickname), else why not"""
    lt, gt = split_line(line_name)
    if not gt: return 'no first name on the line'
    f0 = compact(gt[:1]); pf = compact(p['first'][:1])
    if len(f0) == 1: return f'first initial only ({f0}; roster {pf or "-"})'
    b = first_basis(gt, p)
    if b and b not in ('first initial', 'middle initial'): return ''
    return f'first name differs (line {f0}; roster {pf or "-"}{" " + " ".join(p["middle"]) if p["middle"] else ""})'
def first_basis(gt, p):
    if not gt: return ''
    f0 = compact(gt[:1]); pf = compact(p['first'][:1]); pm = [compact([t]) for t in p['middle']]; pn = p['nick']
    if not pf and not pm: return ''
    if f0 == pf: return 'first name as filed'
    allf = [compact([t]) for t in gt]
    if pf and len(f0) == 1 and f0 == pf[:1]: return 'first initial'
    if pf and (f0 in NICK.get(pf, set()) or pf in NICK.get(f0, set())): return 'common short form'
    if pf and len(f0) >= 3 and len(pf) >= 3 and (pf.startswith(f0) or f0.startswith(pf)): return 'first name shortened'
    if f0 in pn or any(f0 == m for m in pm if len(m) > 1): return "roster's middle name or nickname"
    if len(f0) == 1 and any(m[:1] == f0 for m in pm if m): return 'middle initial'
    if pf and len(pf) == 1 and any(t == m for t in allf for m in pm if len(m) > 1): return "roster first initial, middle name as filed"
    return ''
def wide(line_name, p):
    lt, gt = split_line(line_name)
    lc = compact(lt)
    if not lc or not (any(compact([t])[:3] in lc for t in p['last'] if t) or (lc[:3] in p['lastc'])): return ''   # quick reject (no surname part can agree)
    s = surname_basis(lt, p['last'])
    if not s: return ''
    f = first_basis(gt, p)
    if not f: return ''
    return s + '; ' + f
# ---------------------------------------------------------------- speed: an index so that wide() is tried only where a surname part can agree
import functools
split_line = functools.lru_cache(maxsize=None)(split_line)
class Index:
    """items: [(key, person)]. find(line_name) -> [(key, person, basis)] for which wide() holds. A person is tried when a 3-letter
    start of one of its surname parts occurs anywhere in the line's surname letters, or the line surname's 3-letter start occurs in
    the person's surname letters (truncations, joined or reordered double surnames): a superset of what wide() can accept."""
    def __init__(self, items):
        self.by = {}
        self.items = items
        for k, p in items:
            for t in set([compact([t]) for t in p['last']] + [p['lastc']]):
                if len(t) >= 3: self.by.setdefault(t[:3], []).append((k, p))
                elif t: self.by.setdefault(t, []).append((k, p))
    @functools.lru_cache(maxsize=None)
    def _cands(self, lc):
        seen, out = set(), []
        grams = {lc[i:i + 3] for i in range(max(1, len(lc) - 2))} | {lc[:2], lc}
        for gm in grams:
            for k, p in self.by.get(gm, []):
                if id(p) not in seen: seen.add(id(p)); out.append((k, p))
        return tuple(out)
    def find(self, line_name):
        lt, gt = split_line(line_name)
        lc = compact(lt)
        if not lc: return []
        out = []
        for k, p in self._cands(lc):
            b = wide(line_name, p)
            if b: out.append((k, p, b))
        return out
