"""拟合 y = a f(n) + b，a、b 非负。只描述当前区间的经验增长形态。"""
import math

MODELS = {
    'log n': math.log2,
    'n': float,
    'n log n': lambda n: n * math.log2(n),
    'n²': lambda n: n * n,
    'n³': lambda n: n**3,
}


def fit(ns, ys):
    if len(ns) != len(ys) or len(set(ns)) < 4 or any(y is None for y in ys):
        return None
    mean = sum(ys) / len(ys)
    total = sum((y - mean) ** 2 for y in ys)
    if not total or max(ys) - min(ys) < mean * .10:
        return {'name': '近似平坦', 'r2': None, 'uncertain': True}
    scores = []
    for name, f in MODELS.items():
        xs = list(map(f, ns))
        center = sum(xs) / len(xs)
        cov = sum((x - center) * (y - mean) for x, y in zip(xs, ys))
        a = max(0, cov / sum((x - center) ** 2 for x in xs))
        b = mean - a * center
        if b < 0:  # 在 b = 0 的边界重新求最优斜率
            a = sum(x * y for x, y in zip(xs, ys)) / sum(x * x for x in xs)
            b = 0
        error = sum((a * x + b - y) ** 2 for x, y in zip(xs, ys))
        scores.append((1 - error / total, name))
    scores.sort(reverse=True)
    r2, name = scores[0]
    return {'name': name if r2 >= .95 else '信号不足', 'r2': round(r2, 5),
            'uncertain': r2 < .95 or r2 - scores[1][0] < .005}
