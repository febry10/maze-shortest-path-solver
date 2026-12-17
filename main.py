"""Fastest Python maze shortest-path solver (make.fun bounty).

Bidirectional breadth-first search, one level at a time, over a byte
grid padded with a wall border, so the inner loop needs no bounds
checks at all.  Wall cells are pre-marked in the visited array, so
each neighbour test is a single array lookup.  The smaller frontier
is expanded first, and a level that meets the other side returns the
best candidate found in that whole level (the first meeting level
always contains a shortest path, so the level minimum is exact).
When a frontier narrows to a single cell, the search walks the
corridor step by step with no per-level list allocation — each step
is exactly one BFS level, so the result is identical, only faster
on long thin mazes where plain BFS used to win.

Open grids (no walls anywhere) are answered directly with the
Manhattan distance, which costs one C-speed count of '#'.

Reads mazes from $MAKEFUN_INPUT_DIR (else /input) and writes answers
to $MAKEFUN_OUTPUT_DIR (else /output): one integer line per maze, in
file order.  Standard library only, no network.
"""

import os

# translate() table: '#' (35) -> 3 (wall), everything else -> 0 (open).
_TABLE = bytes(35) + b"\x03" + bytes(220)


def _walk_corridor(side, dist, width, u, d, mark, other):
    """Advance a one-cell BFS frontier along a corridor.

    u is the sole frontier cell, at distance d from its origin,
    marked `mark`; `other` marks the opposite side.  Each step is
    exactly one BFS level: the single unvisited neighbour (if any)
    becomes the next frontier at d+1 — precisely what the general
    level expansion would do for a one-cell frontier, only without
    allocating a list per level.

    Returns (kind, a, b):
      (0, best, 0): the walk met the other side; best is the exact
        shortest-path length.  It is exact because any route through
        an unvisited neighbour of u is longer: the other side has
        not reached that neighbour yet, so it is farther from the
        goal than any cell the other side has already visited.
      (1, 0, 0): the frontier died — no unvisited neighbour and no
        meeting — so there is no path.
      (2, cells, d2): the frontier branched; cells is the next
        level, already marked, at distance d2 = d+1.
    """
    big = 1 << 62
    while True:
        fwd = -1
        rest = None
        n = 0
        best = big
        v = u - 1
        t = side[v]
        if t == 0:
            n += 1
            if n == 1:
                fwd = v
            elif n == 2:
                rest = [fwd, v]
            else:
                rest.append(v)
        elif t == other:
            c = d + 1 + dist[v]
            if c < best:
                best = c
        v = u + 1
        t = side[v]
        if t == 0:
            n += 1
            if n == 1:
                fwd = v
            elif n == 2:
                rest = [fwd, v]
            else:
                rest.append(v)
        elif t == other:
            c = d + 1 + dist[v]
            if c < best:
                best = c
        v = u - width
        t = side[v]
        if t == 0:
            n += 1
            if n == 1:
                fwd = v
            elif n == 2:
                rest = [fwd, v]
            else:
                rest.append(v)
        elif t == other:
            c = d + 1 + dist[v]
            if c < best:
                best = c
        v = u + width
        t = side[v]
        if t == 0:
            n += 1
            if n == 1:
                fwd = v
            elif n == 2:
                rest = [fwd, v]
            else:
                rest.append(v)
        elif t == other:
            c = d + 1 + dist[v]
            if c < best:
                best = c
        if best != big:
            return 0, best, 0
        if n == 0:
            return 1, 0, 0
        if n == 1:
            side[fwd] = mark
            dist[fwd] = d + 1
            d += 1
            u = fwd
            continue
        for w in rest:
            side[w] = mark
            dist[w] = d + 1
        return 2, rest, d + 1


def solve_maze(rows, chunk):
    nrows = len(rows)
    ncols = len(rows[0])

    # Locate S and E (bytes.find runs in C).
    sr = sc = er = ec = -1
    for i, row in enumerate(rows):
        j = row.find(83)  # b'S'
        if j >= 0:
            sr, sc = i, j
        j = row.find(69)  # b'E'
        if j >= 0:
            er, ec = i, j

    # No walls anywhere: the shortest path is the Manhattan distance.
    # find() stops at the first '#' (usually within the first row),
    # while count() would scan the whole chunk even when walls exist.
    if chunk.find(35) < 0:
        return abs(sr - er) + abs(sc - ec)

    width = ncols + 2
    grid = bytearray(b"#" * ((nrows + 2) * width))
    for i, row in enumerate(rows):
        off = (i + 1) * width + 1
        grid[off:off + ncols] = row

    # side: 0 unvisited, 1 reached from S, 2 reached from E, 3 wall.
    side = grid.translate(_TABLE)
    dist = [0] * ((nrows + 2) * width)
    start = (sr + 1) * width + sc + 1
    goal = (er + 1) * width + ec + 1
    side[start] = 1
    side[goal] = 2

    cur_s = [start]
    cur_e = [goal]
    ds = 0
    de = 0
    big = 1 << 62
    while cur_s and cur_e:
        if len(cur_s) <= len(cur_e):
            if len(cur_s) == 1:
                # Corridor walk: a one-cell frontier advances step by
                # step with no per-level list allocation (each step
                # is exactly one BFS level — see _walk_corridor).
                kind, a, b = _walk_corridor(side, dist, width, cur_s[0], ds, 1, 2)
                if kind == 0:
                    return a
                if kind == 1:
                    return -1
                cur_s = a
                ds = b
                continue
            ds += 1
            best = big
            nxt = []
            ap = nxt.append
            for u in cur_s:
                v = u - 1
                t = side[v]
                if t == 0:
                    side[v] = 1
                    dist[v] = ds
                    ap(v)
                elif t == 2:
                    c = ds + dist[v]
                    if c < best:
                        best = c
                v = u + 1
                t = side[v]
                if t == 0:
                    side[v] = 1
                    dist[v] = ds
                    ap(v)
                elif t == 2:
                    c = ds + dist[v]
                    if c < best:
                        best = c
                v = u - width
                t = side[v]
                if t == 0:
                    side[v] = 1
                    dist[v] = ds
                    ap(v)
                elif t == 2:
                    c = ds + dist[v]
                    if c < best:
                        best = c
                v = u + width
                t = side[v]
                if t == 0:
                    side[v] = 1
                    dist[v] = ds
                    ap(v)
                elif t == 2:
                    c = ds + dist[v]
                    if c < best:
                        best = c
            if best != big:
                return best
            cur_s = nxt
        else:
            if len(cur_e) == 1:
                # Corridor walk from the goal side (see _walk_corridor).
                kind, a, b = _walk_corridor(side, dist, width, cur_e[0], de, 2, 1)
                if kind == 0:
                    return a
                if kind == 1:
                    return -1
                cur_e = a
                de = b
                continue
            de += 1
            best = big
            nxt = []
            ap = nxt.append
            for u in cur_e:
                v = u - 1
                t = side[v]
                if t == 0:
                    side[v] = 2
                    dist[v] = de
                    ap(v)
                elif t == 1:
                    c = de + dist[v]
                    if c < best:
                        best = c
                v = u + 1
                t = side[v]
                if t == 0:
                    side[v] = 2
                    dist[v] = de
                    ap(v)
                elif t == 1:
                    c = de + dist[v]
                    if c < best:
                        best = c
                v = u - width
                t = side[v]
                if t == 0:
                    side[v] = 2
                    dist[v] = de
                    ap(v)
                elif t == 1:
                    c = de + dist[v]
                    if c < best:
                        best = c
                v = u + width
                t = side[v]
                if t == 0:
                    side[v] = 2
                    dist[v] = de
                    ap(v)
                elif t == 1:
                    c = de + dist[v]
                    if c < best:
                        best = c
            if best != big:
                return best
            cur_e = nxt
    return -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()

    answers = []
    for chunk in data.split(b"\n\n"):
        if not chunk:
            continue
        rows = chunk.split(b"\n")
        while rows and rows[-1] == b"":
            rows.pop()
        if not rows:
            continue
        answers.append(str(solve_maze(rows, chunk)).encode())

    out_name = name[:-3] + ".out"
    with open(os.path.join(out_dir, out_name), "wb") as f:
        f.write(b"\n".join(answers))
        if answers:
            f.write(b"\n")


if __name__ == "__main__":
    main()
