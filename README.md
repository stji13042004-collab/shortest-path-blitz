# Shortest Path Blitz

Fastest-solver entry for the make.fun bounty "Shortest Path Blitz:
Fastest Solver Wins". `main.py` (Python 3.13, standard library only)
reads the single case in `/input/<id>.in` and writes one answer per
query to `/output/<id>.out`: the least total weight of a directed path
from `s` to `t`, or `-1` when `t` is unreachable. Answers are exact
integers (path weights can pass 2^53).

## Approach

- Queries are grouped by source, so each distinct source costs one
  Dijkstra run no matter how many queries (or repeated pairs) share it.
  A run stops as soon as every target asked from that source is settled.
- Edges are packed into single ints, `(weight << 15) | head` (node ids
  fit in 15 bits), and each adjacency list is sorted by weight so
  neighbours tend to settle with fewer heap pushes. Heap entries pack
  `(distance << 15) | node` the same way. Self-loops are dropped: with
  non-negative weights they can never shorten a path.
- When every weight is at most 128 and there are few sources, Dial's
  circular-bucket Dijkstra replaces the heap; a long empty stretch of
  buckets hands the live frontier back to the heap, so sparse chains
  cannot stall it.
- The distance array is allocated fresh per source when that is cheap,
  and reset via a touched-node list when there are many sources over a
  large node set.
- Input parsing uses `map(int, data.split())`, switching to the C JSON
  parser for inputs large enough to repay its import. Each distinct
  answer is converted to text once, however often it is asked.

Zero-weight edges and cycles, parallel edges, self-loops, repeated
queries and `s == t` (answer 0) are all handled.
