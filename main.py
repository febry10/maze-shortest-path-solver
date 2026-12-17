"""Fastest Python maze shortest-path solver (make.fun bounty).

Bidirectional breadth-first search, one level at a time, over a byte
grid padded with a wall border, so the inner loop needs no bounds
checks at all.  Wall cells are pre-marked in the visited array, so
each neighbour test is a single array lookup.  The smaller frontier
is expanded first, and a level that meets the other side returns the
best candidate found in that whole level (the first meeting level
always contains a shortest path, so the level minimum is exact).

Open grids (no walls anywhere) are answered directly with the
Manhattan distance, which costs one C-speed count of '#'.

Reads mazes from $MAKEFUN_INPUT_DIR (else /input) and writes answers
to $MAKEFUN_OUTPUT_DIR (else /output): one integer line per maze, in
file order.  Standard library only, no network.
"""

import os

# translate() table: '#' (35) -> 3 (wall), everything else -> 0 (open).
_TABLE = bytes(35) + b"\x03" + bytes(220)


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
    if chunk.count(35) == 0:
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
