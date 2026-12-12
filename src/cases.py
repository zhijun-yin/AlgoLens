import random

SHAPES = ['随机排列', '升序', '降序', '大量重复', '近乎有序']


def make_case(n, shape, seed):
    rng = random.Random(seed)
    a = list(range(n))
    if shape == '随机排列':
        rng.shuffle(a)
    elif shape == '降序':
        a.reverse()
    elif shape == '大量重复':
        a = [rng.randrange(8) for _ in a]
    elif shape == '近乎有序':
        for _ in range(max(1, n // 100)):
            i, j = rng.randrange(n), rng.randrange(n)
            a[i], a[j] = a[j], a[i]
    elif shape != '升序':
        raise ValueError(shape)
    return f'{n}\n' + ' '.join(map(str, a)) + '\n', ' '.join(map(str, sorted(a)))
