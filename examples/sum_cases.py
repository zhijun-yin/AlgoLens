from random import Random

SHAPES = ['随机整数', '全为一']


def make_case(n, shape, seed):
    rng = Random(seed)
    a = [rng.randint(-10000, 10000) for _ in range(n)] if shape == SHAPES[0] else [1] * n
    # 返回完整标准输入和预期标准输出。第二项可以为 None，届时只记录性能。
    return str(n) + '\n' + ' '.join(map(str, a)) + '\n', str(sum(a))
