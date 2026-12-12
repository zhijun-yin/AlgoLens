"""CounterLab 的小样例来自固定包。较大输入另外生成并计算可信输出。"""
from collections import deque
from functools import lru_cache
import gzip
import heapq
import json
from pathlib import Path
from random import Random

SHAPES = {
    'window': ['随机整数', '升序', '降序', '重复台阶'],
    'inversions': ['随机整数', '升序', '降序', '重复台阶'],
    'power': ['随机二进制串', '完整重复', '末字符失配'],
    'topo': ['有向链', '无边图', '随机 DAG'],
}


@lru_cache(maxsize=1)
def bundle():
    with gzip.open(Path(__file__).with_name('counterlab.json.gz'), 'rt', encoding='utf-8') as f:
        result = json.load(f)
    if result.get('format') != 1:
        raise ValueError('不兼容的 CounterLab 数据包')
    return result


def window_min(a, k):
    q = deque()
    values = []
    for i, x in enumerate(a):
        while q and q[0] <= i - k:
            q.popleft()
        while q and a[q[-1]] > x:
            q.pop()
        q.append(i)
        if i >= k - 1:
            values.append(a[q[0]])
    return values


def inversions(a):
    # 坐标压缩 + 树状数组，每个数只统计此前严格大于自己的值。
    rank = {v: i + 1 for i, v in enumerate(sorted(set(a)))}
    tree = [0] * (len(rank) + 1)
    total = 0
    for i, v in enumerate(a):
        p = rank[v]
        total += i
        while p:
            total -= tree[p]
            p -= p & -p
        p = rank[v]
        while p < len(tree):
            tree[p] += 1
            p += p & -p
    return total


def topo(n, edges):
    graph = [[] for _ in range(n + 1)]
    degree = [0] * (n + 1)
    for u, v in edges:
        graph[u].append(v)
        degree[v] += 1
    heap = [i for i in range(1, n + 1) if degree[i] == 0]
    order = []
    while heap:
        u = heapq.heappop(heap)
        order.append(u)
        for v in graph[u]:
            degree[v] -= 1
            if not degree[v]:
                heapq.heappush(heap, v)
    if len(order) != n:
        raise ValueError('有向图中出现环')
    return order


def answer(task, data):
    if task == 'window':
        return window_min(data['a'], data['k'])
    if task == 'inversions':
        return [inversions(data['a'])]
    if task == 'power':
        s = data['s']
        # s+s 中第一次再次出现 s 的位置就是保持字符串不变的最小正循环位移。
        return [len(s) // (s + s).find(s, 1)]
    if task == 'topo':
        return topo(data['n'], data['edges'])
    raise ValueError('未知题目')


def generate(task, n, shape, seed):
    rng = Random(seed)
    if shape not in SHAPES[task] or n < 2:
        raise ValueError('输入分布或规模有误')
    if task in ('inversions', 'window'):
        if shape == '随机整数':
            a = [rng.randrange(-n, n + 1) for _ in range(n)]
        elif shape == '重复台阶':
            a = [(i // 8) % 7 for i in range(n)]
        else:
            a = list(range(n))
            if shape == '降序':
                a.reverse()
        k = max(1, n // 4)
        data = {'a': a, 'k': k}
        row = [n, k, *a] if task == 'window' else [n, *a]
    elif task == 'power':
        if shape == '随机二进制串':
            s = ''.join(rng.choices('ab', k=n))
        elif shape == '完整重复':
            s = 'ab' * (n // 2) if n % 2 == 0 else 'a' * n
        else:
            s = 'a' * (n - 1) + 'b'
        data, row = {'s': s}, [s]
    else:
        order = list(range(1, n + 1))
        rng.shuffle(order)
        edges = []
        if shape == '有向链':
            edges = list(zip(order, order[1:]))
        elif shape == '随机 DAG':
            for i in range(n - 1):
                for j in rng.sample(range(i + 1, n), min(3, n - i - 1)):
                    edges.append((order[i], order[j]))
        data = {'n': n, 'edges': edges}
        row = [n, len(edges), *(v for edge in edges for v in edge)]
    return '1\n' + ' '.join(map(str, row)) + '\n', ' '.join(map(str, answer(task, data)))
