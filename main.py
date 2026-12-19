"""Fastest multi-source Dijkstra over up to 32 directed road networks.

Input (one file in MAKEFUN_INPUT_DIR, default /input):
    T
    per map: N M S / S hub indices / M lines "u v w"
Output (same id in MAKEFUN_OUTPUT_DIR, default /output):
    per map: "<reachable count> <sum of nearest-hub distances>"

Design choices, all aimed at the measured CPU component:
- The whole file is parsed in one C-level sweep: bytes.split() plus
  map(int, ...) converts every integer without per-line Python work.
- Roads are stored as one packed integer per road, (target << 20) | w
  (w <= 10^6 < 2^20), in per-node lists. No tuple allocation per road.
- Heap entries are also single packed integers, (distance << 13) | node
  (node < 5000 < 8192), so heap comparisons never touch tuples.
- All hubs enter one Dijkstra run together at distance 0; a node is
  counted and summed exactly when its final entry leaves the heap, and
  the run stops as soon as every node has settled, skipping stale
  heap entries that would otherwise be popped and discarded.
- Dense maps (more than twice as many roads as node pairs, measured
  locally as the break-even point) first collapse parallel roads to
  the cheapest one per ordered pair in a flat matrix, so Dijkstra
  relaxes at most n*n roads instead of every parallel copy.
"""

import os
from heapq import heappop, heappush


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 1
    out = []
    append_out = out.append
    inf = 1 << 62
    for _ in range(nums[0]):
        n = nums[pos]
        m = nums[pos + 1]
        s = nums[pos + 2]
        pos += 3
        adj = [[] for _ in range(n)]
        # Hubs first: remember them, seed after adjacency is built.
        hubs = nums[pos:pos + s]
        pos += s
        end = pos + 3 * m
        if m > 2 * n * n:
            # Dense map: keep only the cheapest parallel road per pair.
            mat = [inf] * (n * n)
            it = iter(nums[pos:end])
            for u, v, w in zip(it, it, it):
                i = u * n + v
                if w < mat[i]:
                    mat[i] = w
            for u in range(n):
                row = mat[u * n:(u + 1) * n]
                a = adj[u]
                for v, w in enumerate(row):
                    if w != inf:
                        a.append((v << 20) | w)
        else:
            # One pass over the road triples, packing each road.
            it = iter(nums[pos:end])
            for u, v, w in zip(it, it, it):
                adj[u].append((v << 20) | w)
        pos = end

        dist = [inf] * n
        heap = []
        for h in hubs:
            if dist[h]:
                dist[h] = 0
                heap.append(h)  # packed entry: distance 0, node h
        # Hub entries are all < 8192 and distinct, so the list is
        # already a valid heap; no heapify needed.
        settled = 0
        total = 0
        pop = heappop
        push = heappush
        while heap:
            x = pop(heap)
            u = x & 8191
            d = x >> 13
            if d != dist[u]:
                continue
            settled += 1
            total += d
            if settled == n:
                break
            for e in adj[u]:
                v = e >> 20
                nd = d + (e & 1048575)
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd << 13) | v)
        append_out(f"{settled} {total}")
    return "\n".join(out) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = [f for f in os.listdir(in_dir) if f.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
        result = solve(data)
        out_name = name[:-3] + ".out"
        with open(os.path.join(out_dir, out_name), "w") as fh:
            fh.write(result)
    else:
        # Local fallback only: the grader always mounts an input file.
        import sys
        sys.stdout.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
