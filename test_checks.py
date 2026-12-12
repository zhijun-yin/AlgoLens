from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest

from src.checks import batch_check, adapter_check, Failure, write_failure
from src.tasks import bundle, answer, generate, SHAPES
from src.fit import fit


class CrossCheckTests(unittest.TestCase):
    def test_all_small_oracles(self):
        counts = {}
        for task, spec in bundle()['tasks'].items():
            counts[task] = len(spec['cases'])
            for case in spec['cases']:
                self.assertEqual(case['expected'], answer(task, case['input']))
        self.assertEqual(counts, dict(window=21324, inversions=3279, power=2046, topo=572))

    def test_protocol(self):
        for task, shapes in SHAPES.items():
            for shape in shapes:
                data, expected = generate(task, 17, shape, 42)
                self.assertEqual(data.splitlines()[0], '1')
                self.assertEqual(len(data.splitlines()), 2)
                self.assertTrue(expected)
                self.assertEqual((data, expected), generate(task, 17, shape, 42))

    def test_batch_and_solo(self):
        def task(data):
            answers = []
            for line in data.splitlines()[1:]:
                n, k, *a = map(int, line.split())
                self.assertEqual(n,len(a))
                answers.append(' '.join(str(min(a[max(0,i-k):i+1])) for i in range(k-1,n)))
            return '\n'.join(answers)
        with self.assertRaises(Failure) as fail:
            batch_check('window',task)
        exc = fail.exception
        self.assertEqual(exc.data, '1\n2 1 0 1\n')
        self.assertEqual(exc.case['actual'], [0,0])
        with TemporaryDirectory() as folder:
            p = Path(folder)
            write_failure(p,'late',exc,'测试')
            self.assertEqual(json.loads((p/'case.json').read_text())['expected'], [0,1])

    def test_state_leak(self):
        def buggy(data):
            return '1\n0\n' if not data.startswith('1\n') else '1\n'
        with self.assertRaises(Failure) as fail:
            batch_check('power',buggy)
        self.assertIsNone(fail.exception.case)
        self.assertTrue(fail.exception.data.startswith('2046\n'))

    def test_format_and_extra(self):
        spec=bundle()['tasks']['power']
        output=''.join('+'+str(c['expected'][0])+'\r\n' for c in spec['cases'])
        self.assertEqual(batch_check('power',lambda _:output)['count'],2046)
        with self.assertRaises(Failure):
            batch_check('power',lambda _:output+'1\n')
        with self.assertRaises(Failure) as fail:
            batch_check('power',lambda _:'oops')
        self.assertIsNone(fail.exception.case)

    def test_other_input(self):
        self.assertEqual(adapter_check(lambda n,s,k: ('1','2'),['a'],[2],0,lambda _:'2')['count'],1)
        self.assertEqual(adapter_check(lambda n,s,k: ('1',None),['a'],[2],0,lambda _:'2')['count'],0)
        with self.assertRaises(Failure):
            adapter_check(lambda n,s,k: ('1','2'),['a'],[2],0,lambda _:'9')

    def test_low_signal(self):
        self.assertEqual(fit([10,20,30,40],[20,12,10,4])['name'],'信号不足')
