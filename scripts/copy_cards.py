"""Copy each set's current card pages and PNGs to cards/<set>/NN.html and NN.png (NN = the card's number as built); a card number
that no longer exists in the set is taken out of cards/<set>/.
    python3 scripts/copy_cards.py [set ...]"""
import re, shutil, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
HH = REPO / 'data/congress/research/money-trace-20261126/special/huang-hearings'


def copy(sets):
    n = 0
    for s in sets:
        d = REPO / 'cards' / s
        d.mkdir(parents=True, exist_ok=True)
        want = set()
        for p in sorted((HH / s / 'build').glob(f'{s}-*.*')):
            m = re.fullmatch(rf'{s}-(\d+)\.(png|html)', p.name)
            if m:
                q = d / f'{int(m.group(1)):02d}.{m.group(2)}'
                want.add(q.name)
                if not q.exists() or q.read_bytes() != p.read_bytes():
                    shutil.copyfile(p, q)
                    n += 1
        for q in sorted(d.iterdir()):
            if q.name not in want:
                q.unlink()
                n += 1
    return n


if __name__ == '__main__':
    print(f'copy_cards: {copy(sys.argv[1:] or ["hfac", "hpsci", "china", "banking", "all"])} files changed')
