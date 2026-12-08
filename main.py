"""Exact 0/1 knapsack solver for the make.fun Knapsack Blitz bounty.

Reads the single batch file in /input/<id>.in and writes one answer per
case to /output/<id>.out.  Pure Python 3.13 standard library.

Per case the solver picks the cheapest exact method the case admits:
  * every usable item fits            -> sum of values
  * small capacity                    -> DP over capacities
  * small total value                 -> DP over values
  * few usable items (n <= 30)        -> meet in the middle
  * anything else (should not occur)  -> Pareto-frontier DP
"""

import os
from bisect import bisect_right

INF = 1 << 62


def dp_capacity(items, W):
    """Max value with capacity W.  dp[c] = best value using weight <= c.

    One list comprehension per item (no intermediate list, no map call):
    roughly twice as fast as building a candidate list and mapping max.
    """
    dp = [0] * (W + 1)
    for w, v in items:
        dp[w:] = [x + v if x + v > y else y
                  for x, y in zip(dp[:W + 1 - w], dp[w:])]
    return dp[W]


def dp_value(items, total_v, W):
    """Max value with capacity W.  dp[x] = min weight achieving value x.

    Same single-comprehension update as dp_capacity, with min instead
    of max; measured ~1.7x faster than a candidate list plus map(min).
    """
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        dp[v:] = [y if (c := x + w) >= y else c
                  for x, y in zip(dp[:total_v + 1 - v], dp[v:])]
    # Largest value whose min weight fits, scanning top-down in C-speed
    # chunks so a large table stays cheap.
    hi = total_v
    while hi >= 0:
        lo = hi - 4095
        if lo < 0:
            lo = 0
        if min(dp[lo:hi + 1]) <= W:
            for val in range(hi, lo - 1, -1):
                if dp[val] <= W:
                    return val
        hi = lo - 1
    return 0


def _subsets(half, W):
    subs = [(0, 0)]
    for w, v in half:
        subs += [(w0 + w, v0 + v) for w0, v0 in subs if w0 + w <= W]
    return subs


def meet_in_middle(items, W):
    n = len(items)
    half = n // 2
    left = _subsets(items[:half], W)
    right = _subsets(items[half:], W)
    # Prune the left half to non-dominated (weight, value) pairs.
    left.sort()
    ws = []
    vs = []
    best = -1
    for w, v in left:
        if v > best:
            best = v
            ws.append(w)
            vs.append(v)
    ans = 0
    for w, v in right:
        i = bisect_right(ws, W - w) - 1
        if i >= 0:
            tot = v + vs[i]
            if tot > ans:
                ans = tot
    return ans


def pareto(items, W):
    """Fallback: keep the non-dominated (weight, value) frontier."""
    front = [(0, 0)]
    for w, v in items:
        new = [(fw + w, fv + v) for fw, fv in front if fw + w <= W]
        merged = sorted(front + new, key=lambda p: (p[0], -p[1]))
        pruned = []
        best = -1
        last_w = -1
        for mw, mv in merged:
            if mw == last_w:
                continue
            if mv > best:
                best = mv
                last_w = mw
                pruned.append((mw, mv))
        front = pruned
    return front[-1][1]


def solve_case(raw_items, W):
    # Keep only usable items with positive value; a zero-value item can
    # never improve the answer and an overweight item can never be taken.
    items = [(w, v) for w, v in raw_items if w <= W and v > 0]
    n = len(items)
    if n == 0 or W == 0:
        return 0
    total_w = 0
    total_v = 0
    for w, v in items:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v

    # Rough cost model (arbitrary units): capacity/value DP does about
    # 20 units per cell in C-level list operations; meet in the middle
    # about 150 units per generated subset (tuple work).
    cap_cost = n * (W + 1) * 20 if W + 1 <= 2000000 else None
    val_cost = n * (total_v + 1) * 20 if total_v + 1 <= 2000000 else None
    mitm_cost = (1 << (n // 2 + 1)) * 150 if n <= 34 else None

    best_cost = None
    best_method = None
    for cost, method in ((cap_cost, 0), (val_cost, 1), (mitm_cost, 2)):
        if cost is not None and (best_cost is None or cost < best_cost):
            best_cost = cost
            best_method = method

    if best_method == 0:
        return dp_capacity(items, W)
    if best_method == 1:
        return dp_value(items, total_v, W)
    if best_method == 2:
        return meet_in_middle(items, W)
    return pareto(items, W)


def main():
    names = [name for name in os.listdir('/input') if name.endswith('.in')]
    name = names[0]
    with open(os.path.join('/input', name), 'rb') as fh:
        nums = list(map(int, fh.read().split()))
    pos = 0
    t = nums[pos]
    pos += 1
    answers = []
    for _ in range(t):
        n, W = nums[pos], nums[pos + 1]
        pos += 2
        raw = nums[pos:pos + 2 * n]
        pos += 2 * n
        raw_items = list(zip(raw[0::2], raw[1::2]))
        answers.append(str(solve_case(raw_items, W)))
    os.makedirs('/output', exist_ok=True)
    out_name = name[:-3] + '.out'
    with open(os.path.join('/output', out_name), 'w') as fh:
        fh.write('\n'.join(answers))
        fh.write('\n')


if __name__ == '__main__':
    main()
