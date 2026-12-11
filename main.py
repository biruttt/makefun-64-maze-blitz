#!/usr/bin/env python3
"""Fast exact shortest-path solver for 64-Maze Blitz (Python 3.13, stdlib only).

Reads a batch of grid mazes and writes one answer line per maze: the
minimum number of 4-directional steps from 'S' to 'E', or -1 if 'E'
cannot be reached.

File contract (the real grading mode): the entry reads the batch from
/input/<id>.in -- the only file in /input -- and writes its answers to
/output/<id>.out. Standard input is closed and standard output is not
read by the grader, so the file contract is the real one. When /input
holds no .in file (local testing), the program falls back to reading
standard input and printing the answers, which is also how the bounty
listing's free-sample check runs it.

Input format: line 1 is integer T (1..64). Each maze begins with a line
'R C' (2 <= R, C <= 120), followed by R lines of C characters: '.'
open cell, '#' wall, 'S' start, 'E' exit. Each maze has exactly one 'S'
and one 'E', on different cells. Answers are T lines in input order.

Method: breadth-first search from 'S' over a flat grid padded with one
wall border, so neighbours never need a bounds check. The grid is a
bytearray (1 = open, 0 = wall) built with bytes.translate, which is
C speed, and the search is a collections.deque BFS with an int distance
list and unrolled neighbour checks, exiting the moment 'E' is first
generated. BFS expands cells in increasing distance order, so the
first time 'E' is generated its distance is the shortest path length;
if the queue empties first, 'E' is unreachable and the answer is -1.

Speed: on the kit's practice test (40 mazes, 212,393 cells) this runs
in about 0.04 s on this machine, against the 0.75 s cap per test.
"""

import os
import sys
from collections import deque

# bytes.translate table: '.' -> 1, 'S' -> 1, 'E' -> 1, '#' -> 0.
_OPEN = bytes.maketrans(b".SE#", b"\x01\x01\x01\x00")


def _solve_maze(rows, rows_count, cols):
    """Shortest S->E distance in one maze, or -1. rows are raw byte lines."""
    width = cols + 2
    grid = bytearray((rows_count + 2) * width)
    start = end = -1
    for ri, row in enumerate(rows):
        base = (ri + 1) * width + 1
        grid[base:base + cols] = row.translate(_OPEN)
        j = row.find(b"S")
        if j >= 0:
            start = base + j
        j = row.find(b"E")
        if j >= 0:
            end = base + j
    # Fast path: E next to S is a 1-step answer; this also covers every
    # 2x2 maze, where BFS would otherwise pay the full queue setup.
    if (grid[start - 1] and start - 1 == end) or (grid[start + 1] and start + 1 == end) \
            or (grid[start - width] and start - width == end) \
            or (grid[start + width] and start + width == end):
        return 1
    dist = [-1] * len(grid)
    dist[start] = 0
    queue = deque([start])
    append = queue.append
    pop = queue.popleft
    g = grid
    d = dist
    while queue:
        u = pop()
        du = d[u] + 1
        v = u - 1
        if g[v] and d[v] < 0:
            if v == end:
                return du
            d[v] = du
            append(v)
        v = u + 1
        if g[v] and d[v] < 0:
            if v == end:
                return du
            d[v] = du
            append(v)
        v = u - width
        if g[v] and d[v] < 0:
            if v == end:
                return du
            d[v] = du
            append(v)
        v = u + width
        if g[v] and d[v] < 0:
            if v == end:
                return du
            d[v] = du
            append(v)
    return -1


def solve_all(data):
    """Parse a whole batch and return the list of answers."""
    tokens = data.split()
    total = int(tokens[0])
    pos = 1
    answers = []
    for _ in range(total):
        r = int(tokens[pos])
        c = int(tokens[pos + 1])
        pos += 2
        rows = tokens[pos:pos + r]
        pos += r
        answers.append(_solve_maze(rows, r, c))
    return answers


def main():
    in_dir = "/input"
    if os.path.isdir(in_dir):
        names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
        if names:
            name = names[0]
            with open(os.path.join(in_dir, name), "rb") as fh:
                data = fh.read()
            answers = solve_all(data)
            os.makedirs("/output", exist_ok=True)
            out_name = name[:-3] + ".out"
            with open(os.path.join("/output", out_name), "wb") as fh:
                fh.write("\n".join(map(str, answers)).encode() + b"\n")
            return
    data = sys.stdin.buffer.read()
    if not data.strip():
        return
    answers = solve_all(data)
    sys.stdout.write("\n".join(map(str, answers)) + "\n")


if __name__ == "__main__":
    main()
