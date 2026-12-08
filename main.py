import os
import sys
from bisect import bisect_right
from itertools import islice


def dp_cap(items, W):
    groups = {}
    for w, v in items:
        g = groups.get(w)
        if g is None:
            groups[w] = [v]
        else:
            g.append(v)
    eff = []
    ap = eff.append
    for w, vs in groups.items():
        k = W // w
        if len(vs) > k:
            vs.sort(reverse=True)
            vs = vs[:k]
        for v in vs:
            ap((w, v))
    eff.sort()
    dp = [0] * (W + 1)
    cur = 0
    for w, v in eff:
        hi = cur + w
        if hi > W:
            hi = W
        if hi > cur:
            dp[cur + 1:hi + 1] = [dp[cur]] * (hi - cur)
        dp[w:hi + 1] = map(max, islice(dp, w, hi + 1), map(v.__add__, islice(dp, 0, hi + 1 - w)))
        cur = hi
    return dp[cur]


def dp_val(items, W):
    groups = {}
    for w, v in items:
        g = groups.get(v)
        if g is None:
            groups[v] = [w]
        else:
            g.append(w)
    eff = []
    ap = eff.append
    for v, ws in groups.items():
        ws.sort()
        s = 0
        for w in ws:
            s += w
            if s > W:
                break
            ap((w, v))
    eff.sort(key=lambda t: t[1])
    V = 0
    for w, v in eff:
        V += v
    INF = W + 1
    dp = [INF] * (V + 1)
    dp[0] = 0
    cur = 0
    for w, v in eff:
        hi = cur + v
        if hi > V:
            hi = V
        dp[v:hi + 1] = map(min, islice(dp, v, hi + 1), map(w.__add__, islice(dp, 0, hi + 1 - v)))
        cur = hi
    for val in range(V, -1, -1):
        if dp[val] <= W:
            return val
    return 0


def mitm(items, W):
    n = len(items)
    h = n // 2
    pairs = [(0, 0)]
    for w, v in items[h:]:
        pairs += [(pw + w, pv + v) for pw, pv in pairs if pw + w <= W]
    pairs.sort()
    bw = []
    bv = []
    best = -1
    for w, v in pairs:
        if v > best:
            bw.append(w)
            bv.append(v)
            best = v
    pairs = [(0, 0)]
    for w, v in items[:h]:
        pairs += [(pw + w, pv + v) for pw, pv in pairs if pw + w <= W]
    br = bisect_right
    ans = 0
    for w, v in pairs:
        cand = v + bv[br(bw, W - w) - 1]
        if cand > ans:
            ans = cand
    return ans


def frontier(items, W, dense_elems, ratio_pct, D):
    from math import sqrt
    groups = {}
    for w, v in items:
        g = groups.get(w)
        if g is None:
            groups[w] = [v]
        else:
            g.append(v)
    eff = []
    ap = eff.append
    for w, vs in groups.items():
        k = W // w
        if len(vs) > k:
            vs.sort(reverse=True)
            vs = vs[:k]
        for v in vs:
            ap((w, v))
    eff.sort()
    ws = [0]
    vs = [0]
    br = bisect_right
    total = len(eff)
    for idx in range(total):
        w, v = eff[idx]
        lim = br(ws, W - w)
        sw = [x + w for x in ws[:lim]]
        sv = [y + v for y in vs[:lim]]
        n = len(ws)
        nws = []
        nvs = []
        apw = nws.append
        apv = nvs.append
        i = 0
        j = 0
        best = -1
        while i < n or j < lim:
            if j >= lim or (i < n and ws[i] < sw[j]):
                cw = ws[i]
                cv = vs[i]
                i += 1
            elif i >= n or sw[j] < ws[i]:
                cw = sw[j]
                cv = sv[j]
                j += 1
            else:
                cw = ws[i]
                cv = vs[i] if vs[i] >= sv[j] else sv[j]
                i += 1
                j += 1
            if cv > best:
                apw(cw)
                apv(cv)
                best = cv
        if len(nws) > 60000 and dense_elems < (1 << 60):
            return None
        F = len(nws)
        est = F * sqrt(total / (idx + 1))
        if est > D:
            est = D
        if total * est * 100 > dense_elems * ratio_pct:
            return None
        ws = nws
        vs = nvs
    return vs[-1]


def solve_case(items, W):
    n = len(items)
    if n == 0:
        return 0
    sumW = 0
    sumV = 0
    for w, v in items:
        sumW += w
        sumV += v
    if sumW <= W:
        return sumV
    big = 1 << 62
    cap = n * (W + 1) if W <= 3000000 else big
    val = n * (sumV + 1) if sumV <= 3000000 else big
    dense = cap if cap <= val else val
    if dense < 20000:
        if cap <= val:
            return dp_cap(items, W)
        return dp_val(items, W)
    if dense == big and n <= 34:
        dense = (1 << (n // 2)) * 24
    ratio_pct = 40 if sumW > (1 << 31) else 75
    D = (W if W <= sumV else sumV) + 1
    r = frontier(items, W, dense, ratio_pct, D)
    if r is not None:
        return r
    if n <= 34:
        return mitm(items, W)
    if cap != big and cap <= val:
        return dp_cap(items, W)
    if val != big:
        return dp_val(items, W)
    return frontier(items, W, big, 100, D)


def main():
    indir = os.environ.get('MAKEFUN_INPUT_DIR') or '/input'
    outdir = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    name = None
    data = None
    try:
        files = os.listdir(indir)
    except OSError:
        files = []
    cand = [f for f in files if f.endswith('.in')] or files
    if cand:
        name = cand[0]
        with open(os.path.join(indir, name), 'rb') as fh:
            data = fh.read()
    else:
        data = sys.stdin.buffer.read()
    nums = list(map(int, data.split()))
    out = []
    if nums:
        T = nums[0]
        p = 1
        L = len(nums)
        ap = out.append
        for _ in range(T):
            if p + 1 >= L:
                break
            N = nums[p]
            W = nums[p + 1]
            p += 2
            items = []
            iap = items.append
            for _i in range(N):
                w = nums[p]
                v = nums[p + 1]
                p += 2
                if w <= W and v > 0:
                    iap((w, v))
            ap(str(solve_case(items, W)))
    text = '\n'.join(out)
    if text:
        text += '\n'
    if name:
        oname = name[:-3] + '.out' if name.endswith('.in') else name + '.out'
        os.makedirs(outdir, exist_ok=True)
        with open(os.path.join(outdir, oname), 'w') as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)


main()
