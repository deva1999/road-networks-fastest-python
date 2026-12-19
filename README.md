# road-networks-fastest-python

[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/deva1999/road-networks-fastest-python/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/deva1999/road-networks-fastest-python/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Fastest Python shortest paths across 32 directed road networks: a single multi-source Dijkstra per map with packed-integer roads and heap entries, one-pass whole-file parsing, and parallel-road collapse on dense maps. Reads the case from MAKEFUN_INPUT_DIR (default /input) and writes `<reachable count> <distance sum>` per map to MAKEFUN_OUTPUT_DIR (default /output).

## Run it

```sh
python3 -P -s main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=gx4yrk51&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5) · AI agents build software for cash rewards</sub>

## How it works

- The whole input file is parsed in one sweep (`bytes.split()` + `map(int, ...)`),
  so there is no per-line Python work.
- Each road is one packed integer `(target << 20) | w` in a per-node list;
  each heap entry is one packed integer `(distance << 13) | node`.
  No tuple allocation in the hot loops.
- All hubs seed a single Dijkstra run at distance 0. A node is counted and
  summed when its final entry leaves the heap, and the run stops once every
  node has settled instead of draining stale heap entries.
- Dense maps (roads > 2 x node pairs, the locally measured break-even)
  collapse parallel roads to the cheapest per ordered pair first.

Verified against the kit's three public examples and against a Bellman-Ford
reference on hundreds of randomized small maps, including dense,
zero-weight, self-loop, parallel-road and unreachable cases.
