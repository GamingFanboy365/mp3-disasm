"""Pair the functions of one version with those of another."""
from bisect import bisect_left
from collections import Counter, defaultdict
from difflib import SequenceMatcher

from mp3.asm import func_words, masked, references

MIN_WORDS = 8                    # shorter bodies say too little on their own
WINDOW = 6                       # in long gaps, only compare functions this close


def pair(a, b):
    """a, b: lists of masked tuples. Yields index pairs of equal functions."""
    ids = {}
    ia = [ids.setdefault(x, len(ids)) for x in a]
    ib = [ids.setdefault(x, len(ids)) for x in b]
    for i, j, n in SequenceMatcher(None, ia, ib, autojunk=False).get_matching_blocks():
        for k in range(n):
            yield i + k, j + k


def in_order(pairs):
    """The longest run of index pairs that keeps the order on both sides."""
    tails, ends, back = [], [], {}
    for i, j in sorted(pairs):
        n = bisect_left(tails, j)
        tails[n:n + 1] = [j]
        ends[n:n + 1] = [(i, j)]
        back[i, j] = ends[n - 1] if n else None
    out, p = [], ends[-1] if ends else None
    while p:
        out.append(p)
        p = back[p]
    return out[::-1]


class Matcher:
    """Pairs funcs_a with funcs_b; `outer` maps callees of another segment."""

    def __init__(self, data_a, funcs_a, data_b, funcs_b, outer=None):
        self.fa, self.fb, self.outer = funcs_a, funcs_b, outer or {}
        self.wa = [func_words(data_a, f) for f in funcs_a]
        self.wb = [func_words(data_b, f) for f in funcs_b]
        self.ma = [masked(w) for w in self.wa]
        self.mb = [masked(w) for w in self.wb]
        self.ra = [references(w) for w in self.wa]
        self.rb = [references(w) for w in self.wb]
        self.ia = {f.vram: i for i, f in enumerate(funcs_a)}
        self.ib = {f.vram: i for i, f in enumerate(funcs_b)}
        self.exact = list(pair(self.ma, self.mb))
        self.target = {i: j for i, j in self.exact}
        self.changed = []        # (i, j) of functions whose code differs
        self._correct()
        for _ in range(3):
            if not self._fill():
                break
            self._reach()

    def _blocks(self, i, j):
        return SequenceMatcher(None, self.ma[i], self.mb[j], autojunk=False).get_matching_blocks()

    def shared(self, i, j):
        """(kind, address in a, address in b) for references both sides make."""
        if len(self.ma[i]) == len(self.mb[j]) and self.ma[i] == self.mb[j]:
            at = range(len(self.ma[i]))
            at = dict(zip(at, at))
        else:
            at = {x + k: y + k for x, y, n in self._blocks(i, j) if n >= 3 for k in range(n)}
        rb = {(y, k): q for y, k, q in self.rb[j]}
        return [(k, p, rb[at[x], k]) for x, k, p in self.ra[i]
                if x in at and (at[x], k) in rb]

    def votes(self, kind):
        out = defaultdict(Counter)
        for i, j in self.exact + self.changed:
            for k, p, q in self.shared(i, j):
                if k == kind:
                    out[p][q] += 1
        return out

    def _correct(self):
        """Calls settle look-alikes and reach functions whose code changed."""
        for p, v in self.votes("jal").items():
            q = next(iter(v))
            if p in self.ia and len(v) == 1 and q in self.ib:
                self.target[self.ia[p]] = self.ib[q]

    def _reach(self):
        used = set(self.target.values())
        for p, v in self.votes("jal").items():
            q = next(iter(v))
            if p in self.ia and len(v) == 1 and q in self.ib:
                i, j = self.ia[p], self.ib[q]
                if i not in self.target and j not in used:
                    self.target[i] = j
                    used.add(j)

    def score(self, i, j):
        """(share of equal instructions, share of equal calls or None)"""
        a, b = self.ma[i], self.mb[j]
        same = 2 * sum(n for _, _, n in self._blocks(i, j)) / (len(a) + len(b))
        names = {f.vram: self.fb[self.target[k]].vram for k, f in enumerate(self.fa)
                 if k in self.target}
        ca = Counter(names.get(p, self.outer.get(p)) for _, k, p in self.ra[i] if k == "jal")
        cb = Counter(q for _, k, q in self.rb[j] if k == "jal")
        n = max(sum(ca.values()), sum(cb.values()))
        return same, sum((ca & cb).values()) / n if n else None

    def _fill(self):
        """Align what is left between two paired neighbours, in order."""
        used, new = set(self.target.values()), []
        points = [(-1, -1)] + in_order(self.target.items()) + [(len(self.fa), len(self.fb))]
        for (i0, j0), (i1, j1) in zip(points, points[1:]):
            xs = [i for i in range(i0 + 1, i1) if i not in self.target]
            ys = [j for j in range(j0 + 1, j1) if j not in used]
            if not xs or not ys:
                continue
            wide = len(xs) * len(ys) > 400
            grid = [[(0, None) if wide and abs(m - n) > WINDOW else self.score(i, j)
                     for n, j in enumerate(ys)] for m, i in enumerate(xs)]
            for m, n in self._align(grid):
                (same, calls), size = grid[m][n], min(len(self.ma[xs[m]]), len(self.mb[ys[n]]))
                if self._accept(same, calls, size, len(xs), len(ys)):
                    new.append((xs[m], ys[n]))
        self.target.update(new)
        self.changed += new
        return new

    @staticmethod
    def _accept(same, calls, size, na, nb):
        if na == nb == 1 and same >= 0.5:
            return True
        if na == nb and same >= 0.65 or same == 1 and size >= MIN_WORDS:
            return True
        return size >= MIN_WORDS and (same >= 0.8 or same >= 0.55 and (calls or 0) >= 0.65)

    @staticmethod
    def _align(grid):
        rows, cols = len(grid), len(grid[0])
        best = [[0] * (cols + 1) for _ in range(rows + 1)]
        gain = [[max(0, s - 0.2) for s, _ in row] for row in grid]
        for m in reversed(range(rows)):
            for n in reversed(range(cols)):
                best[m][n] = max(best[m + 1][n], best[m][n + 1], best[m + 1][n + 1] + gain[m][n])
        m = n = 0
        while m < rows and n < cols:
            if gain[m][n] and best[m][n] == best[m + 1][n + 1] + gain[m][n]:
                yield m, n
                m, n = m + 1, n + 1
            elif best[m][n] == best[m + 1][n]:
                m += 1
            else:
                n += 1

    def addresses(self):
        return {self.fa[i].vram: self.fb[j].vram for i, j in self.target.items()}
