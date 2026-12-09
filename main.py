import os
from heapq import heappop, heappush

INF = 1 << 62


def solve(data):
    if len(data) > 900000:
        # The C JSON parser converts a large block of ints faster than
        # map(int, ...) by more than its import costs at this size.
        import json

        nums = json.loads(
            b"[" + data.translate(bytes.maketrans(b"\n ", b",,"))[:-1] + b"]"
        )
    else:
        nums = list(map(int, data.split()))
    n, m, q = nums[0], nums[1], nums[2]

    # Adjacency with each edge packed into one int, (weight << 15) | head:
    # node ids fit in 15 bits (n <= 25000 < 32768), and sorting a list of
    # packed edges orders it by weight, which settles neighbours with
    # fewer heap pushes. Self-loops can never shorten a path (weights
    # are >= 0 and s == t answers 0), so they are dropped.
    adj = [[] for _ in range(n)]
    maxw = 0
    it = iter(nums[3 : 3 + 3 * m])
    for u, v, w in zip(it, it, it):
        if u != v:
            adj[u].append((w << 15) | v)
            if w > maxw:
                maxw = w
    if m > 4000:
        for a in adj:
            if len(a) > 1:
                a.sort()

    # Group queries by source: one Dijkstra run per distinct source,
    # however many queries share it (repeated pairs included).
    by_src = {}
    idx = 0
    it = iter(nums[3 + 3 * m :])
    for s, t in zip(it, it):
        entry = by_src.get(s)
        if entry is None:
            by_src[s] = [(t, idx)]
        else:
            entry.append((t, idx))
        idx += 1

    ans = [0] * q
    push = heappush
    pop = heappop
    flag = bytearray(n)  # 1 = target still wanted, 2 = target settled
    # A fresh distance list per source is cheaper than tracking touched
    # nodes, unless there are many sources over a large node set.
    fresh = len(by_src) * n <= 300000
    dist = [INF] * n
    # Dial's bucket Dijkstra beats the heap when every weight is small;
    # with many sources the bucket setup would dominate, so heap there.
    dial = 0 < maxw <= 128 and len(by_src) <= 20

    for s, pairs in by_src.items():
        if not adj[s]:
            for t, i in pairs:
                ans[i] = "0" if t == s else "-1"
            continue
        targets = set()
        for t, _ in pairs:
            targets.add(t)
        for t in targets:
            flag[t] = 1
        rem = len(targets)
        if fresh:
            dist = [INF] * n
            touched = None
        else:
            touched = [s]
        dist[s] = 0

        if dial:
            size = maxw + 1
            buckets = [[] for _ in range(size)]
            buckets[0].append(s)
            settled = bytearray(n)
            pending = 1
            d = 0
            empty_scans = 0
            heap = None
            while pending and rem:
                bucket = buckets[d % size]
                if not bucket:
                    # Long empty stretch (e.g. a sparse chain): hand the
                    # live frontier to a heap instead of scanning on.
                    empty_scans += 1
                    if empty_scans > 65536:
                        heap = [
                            (dist[v] << 15) | v
                            for b in buckets
                            for v in b
                            if not settled[v] and dist[v] >= d
                        ]
                        break
                    d += 1
                    continue
                while bucket:
                    u = bucket.pop()
                    pending -= 1
                    if dist[u] != d or settled[u]:
                        continue
                    settled[u] = 1
                    if flag[u] == 1:
                        flag[u] = 2
                        rem -= 1
                        if not rem:
                            break
                    for e in adj[u]:
                        v = e & 32767
                        nd = d + (e >> 15)
                        if nd < dist[v]:
                            if touched is not None and dist[v] == INF:
                                touched.append(v)
                            dist[v] = nd
                            buckets[nd % size].append(v)
                            pending += 1
                d += 1
            if heap is None:
                heap = []
        else:
            heap = [s]

        # Heap Dijkstra; entries pack (distance << 15) | node into one
        # int so heap comparisons stay on plain ints. Also finishes a
        # Dial run that fell back above.
        while heap and rem:
            e = pop(heap)
            d = e >> 15
            u = e & 32767
            if d != dist[u]:
                continue
            if flag[u] == 1:
                flag[u] = 2
                rem -= 1
                if not rem:
                    break
            for ed in adj[u]:
                v = ed & 32767
                nd = d + (ed >> 15)
                if nd < dist[v]:
                    if touched is not None and dist[v] == INF:
                        touched.append(v)
                    dist[v] = nd
                    push(heap, (nd << 15) | v)

        # Convert each distinct answer to text once; repeated queries
        # then just copy the string reference.
        res = {t: str(dist[t]) if flag[t] == 2 else "-1" for t in targets}
        for t, i in pairs:
            ans[i] = res[t]
        for t in targets:
            flag[t] = 0
        if touched is not None:
            for x in touched:
                dist[x] = INF

    return ("\n".join(ans) + "\n").encode()


def main():
    name = [f for f in os.listdir("/input") if f.endswith(".in")][0]
    with open("/input/" + name, "rb") as fh:
        data = fh.read()
    os.makedirs("/output", exist_ok=True)
    with open("/output/" + name[:-3] + ".out", "wb") as fh:
        fh.write(solve(data))


if __name__ == "__main__":
    main()
