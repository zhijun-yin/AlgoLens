import json
from pathlib import Path
import unittest

from src.cases import make_case, SHAPES
from src.fit import fit, MODELS


class BenchmarkTests(unittest.TestCase):
    def test_synthetic(self):
        ns = [2**i for i in range(6, 14)]
        for name, fn in MODELS.items():
            res = fit(ns, [2 * fn(n) + 12 for n in ns])
            self.assertEqual(res['name'], name)
            self.assertEqual(res['r2'], 1)

    def test_boundaries(self):
        self.assertIsNone(fit([2, 4], [1, 2]))
        self.assertIsNone(fit([2, 4, 6, 8], [1, 2, None, 3]))
        self.assertTrue(fit([2, 4, 6, 8], [10] * 4)['uncertain'])
        self.assertTrue(fit([2, 4, 6, 8], [50, 9, 30, 1])['uncertain'])

    def test_oracle(self):
        for shape in SHAPES:
            data, expected = make_case(137, shape, 42)
            self.assertEqual((data, expected), make_case(137, shape, 42))
            n, *values = map(int, data.split())
            self.assertEqual(n, len(values))
            self.assertEqual(sorted(values), list(map(int, expected.split())))

    def test_measured(self):
        root = Path(__file__).parent / 'demo'
        data = json.loads((root / 'results.json').read_text(encoding='utf-8'))
        self.assertEqual(data['checked'], data['runs'])
        self.assertEqual(data['runs'], len(data['series']) * len(data['sizes']) * data['repeat'])
        for s in data['series']:
            for p in s['points']:
                self.assertEqual(len(p['times']), data['repeat'])
                if s['name'] == 'quick' and s['shape'] in ('升序', '降序'):
                    self.assertEqual(p['comparisons'], p['n'] * (p['n'] - 1) // 2)
        for i, name in enumerate(data['names']):
            slow = max((s for s in data['series'] if s['name'] == name),
                       key=lambda s: s['points'][-1]['us'])
            n = data['sizes'][-1]
            self.assertEqual((root / f'slowest_{i}.txt').read_text(), make_case(n, slow['shape'], data['seed'] + n)[0])
