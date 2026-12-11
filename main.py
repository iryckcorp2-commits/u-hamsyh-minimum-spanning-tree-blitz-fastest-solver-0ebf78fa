import sys
import gc

# Exact MST total weight (or -1) for one graph on stdin.
# Paths: equal weights -> connectivity scan; tiny weight range ->
# counting buckets; very dense -> heapify + pop; otherwise packed-key
# Kruskal. All use inline path-halving union-find, early exit at V-1.


def main():
    gc.disable()
    n = list(map(int, sys.stdin.buffer.read().split()))
    if len(n) < 2:
        print(0)
        return
    V, E = n[0], n[1]
    if V <= 1:
        print(0)
        return
    if E < V - 1:
        print(-1)
        return
    end = 2 + 3 * E
    U = n[2:end:3]
    Vv = n[3:end:3]
    W = n[4:end:3]
    del n
    wmin = min(W)
    wmax = max(W)
    parent = list(range(V))
    need = V - 1
    taken = 0
    total = 0

    if wmin == wmax:
        # Every spanning tree has the same weight: connectivity only,
        # scan in input order and stop as soon as the tree closes.
        for a, b in zip(U, Vv):
            ra = a
            while parent[ra] != ra:
                parent[ra] = parent[parent[ra]]
                ra = parent[ra]
            rb = b
            while parent[rb] != rb:
                parent[rb] = parent[parent[rb]]
                rb = parent[rb]
            if ra != rb:
                parent[ra] = rb
                taken += 1
                if taken == need:
                    print(wmin * need)
                    return
        print(-1)
        return

    if wmax - wmin <= 16:
        # Tiny weight range: counting buckets beat a comparison sort.
        buckets = [[] for _ in range(wmax - wmin + 1)]
        for u, v, w in zip(U, Vv, W):
            buckets[w - wmin].append((u, v))
        for wi, bk in enumerate(buckets):
            w = wi + wmin
            for a, b in bk:
                ra = a
                while parent[ra] != ra:
                    parent[ra] = parent[parent[ra]]
                    ra = parent[ra]
                rb = b
                while parent[rb] != rb:
                    parent[rb] = parent[parent[rb]]
                    rb = parent[rb]
                if ra != rb:
                    parent[ra] = rb
                    total += w
                    taken += 1
                    if taken == need:
                        print(total)
                        return
        print(-1)
        return

    # Pack each edge into one int: (w - wmin) | u | v, so a plain int
    # sort orders edges by weight with no tuple/key overhead.
    s = V.bit_length()
    s2 = s + s
    mask = (1 << s) - 1
    keys = [((w - wmin) << s2) | (u << s) | v for u, v, w in zip(U, Vv, W)]
    del U, Vv, W

    if E >= 32 * V:
        # Very dense: heapify is linear and Kruskal usually closes the
        # tree after popping only a small fraction of the edges.
        import heapq

        heapq.heapify(keys)
        pop = heapq.heappop
        while keys:
            k = pop(keys)
            a = (k >> s) & mask
            b = k & mask
            ra = a
            while parent[ra] != ra:
                parent[ra] = parent[parent[ra]]
                ra = parent[ra]
            rb = b
            while parent[rb] != rb:
                parent[rb] = parent[parent[rb]]
                rb = parent[rb]
            if ra != rb:
                parent[ra] = rb
                total += (k >> s2) + wmin
                taken += 1
                if taken == need:
                    print(total)
                    return
        print(-1)
        return

    keys.sort()
    for k in keys:
        a = (k >> s) & mask
        b = k & mask
        ra = a
        while parent[ra] != ra:
            parent[ra] = parent[parent[ra]]
            ra = parent[ra]
        rb = b
        while parent[rb] != rb:
            parent[rb] = parent[parent[rb]]
            rb = parent[rb]
        if ra != rb:
            parent[ra] = rb
            total += (k >> s2) + wmin
            taken += 1
            if taken == need:
                print(total)
                return
    print(-1)


if __name__ == "__main__":
    main()
