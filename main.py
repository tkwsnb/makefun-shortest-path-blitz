import heapq
import os

IN_DIR = "/input"
OUT_DIR = "/output"


def main():
    in_name = ""
    for name in os.listdir(IN_DIR):
        if name.endswith(".in"):
            in_name = name
            break

    stem = in_name[:-3]
    with open(os.path.join(IN_DIR, in_name), "rb") as f:
        nums = list(map(int, f.read().split()))

    N, M, Q = nums[0], nums[1], nums[2]
    ans = [-1] * Q
    qbase = 3 + 3 * M

    if M == 0:
        for idx, (s, t) in enumerate(zip(nums[qbase::2], nums[qbase + 1::2])):
            if s == t:
                ans[idx] = 0
    else:
        groups = {}
        for idx, (s, t) in enumerate(zip(nums[qbase::2], nums[qbase + 1::2])):
            if s == t:
                ans[idx] = 0
            else:
                g = groups.get(s)
                if g is None:
                    groups[s] = [(t, idx)]
                else:
                    g.append((t, idx))

        if groups:
            adj = [[] for _ in range(N)]
            ws = nums[5:qbase:3]
            for u, v, w in zip(nums[3:qbase:3], nums[4:qbase:3], ws):
                adj[u].append((v, w))

            INF = 1 << 62
            dist = [INF] * N
            heappush = heapq.heappush
            heappop = heapq.heappop
            max_w = max(ws)

            if max_w <= 64 and M >= 2 * N:
                heapify = heapq.heapify
                width = max_w + 1
                for s, qlist in groups.items():
                    if not adj[s]:
                        continue

                    targets = {t for t, _ in qlist}
                    remaining = len(targets)

                    dist[s] = 0
                    touched = [s]
                    touched_append = touched.append

                    buckets = [[] for _ in range(width)]
                    buckets_append = [bk.append for bk in buckets]
                    buckets[0].append(s)
                    pending = 1
                    cur = 0
                    bidx = 0
                    empty_scans = 0
                    fallback = False

                    while pending:
                        b = buckets[bidx]
                        if not b:
                            empty_scans += 1
                            if empty_scans > 8192:
                                fallback = True
                                break
                            cur += 1
                            bidx += 1
                            if bidx == width:
                                bidx = 0
                            continue

                        b_pop = b.pop
                        while b:
                            u = b_pop()
                            pending -= 1
                            if dist[u] != cur:
                                continue
                            if u in targets:
                                targets.remove(u)
                                remaining -= 1
                                if remaining == 0:
                                    break
                            for v, w in adj[u]:
                                nd = cur + w
                                dv = dist[v]
                                if nd < dv:
                                    if dv == INF:
                                        touched_append(v)
                                    dist[v] = nd
                                    bi = bidx + w
                                    if bi >= width:
                                        bi -= width
                                    buckets_append[bi](v)
                                    pending += 1

                        if remaining == 0:
                            break
                        cur += 1
                        bidx += 1
                        if bidx == width:
                            bidx = 0

                    if fallback:
                        heap = [(dist[v], v) for v in touched if dist[v] > cur]
                        heapify(heap)
                        while heap:
                            d, u = heappop(heap)
                            if d != dist[u]:
                                continue
                            if u in targets:
                                targets.remove(u)
                                remaining -= 1
                                if remaining == 0:
                                    break
                            for v, w in adj[u]:
                                nd = d + w
                                dv = dist[v]
                                if nd < dv:
                                    if dv == INF:
                                        touched_append(v)
                                    dist[v] = nd
                                    heappush(heap, (nd, v))

                    for t, idx in qlist:
                        dt = dist[t]
                        if dt != INF:
                            ans[idx] = dt

                    for u in touched:
                        dist[u] = INF
            else:
                for s, qlist in groups.items():
                    if not adj[s]:
                        continue

                    targets = {t for t, _ in qlist}
                    remaining = len(targets)

                    dist[s] = 0
                    touched = [s]
                    touched_append = touched.append
                    heap = [(0, s)]

                    while heap:
                        d, u = heappop(heap)
                        if d != dist[u]:
                            continue
                        if u in targets:
                            remaining -= 1
                            if remaining == 0:
                                break
                        for v, w in adj[u]:
                            nd = d + w
                            dv = dist[v]
                            if nd < dv:
                                if dv == INF:
                                    touched_append(v)
                                dist[v] = nd
                                heappush(heap, (nd, v))

                    for t, idx in qlist:
                        dt = dist[t]
                        if dt != INF:
                            ans[idx] = dt

                    for u in touched:
                        dist[u] = INF

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, stem + ".out"), "w", encoding="ascii") as f:
        f.write("\n".join(map(str, ans)) + "\n")


if __name__ == "__main__":
    main()
