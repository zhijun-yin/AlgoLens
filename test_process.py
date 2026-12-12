import os
from pathlib import Path
import tempfile
import unittest

from benchmark import sample


@unittest.skipUnless(os.name == 'posix' and Path('/usr/bin/time').is_file(), '需要 Linux / GNU time')
class ProcessTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.tmp = Path(folder.name)

    def program(self, line):
        path = self.tmp / 'solve'
        path.write_text('#!/bin/sh\n' + line + '\n', encoding='utf-8')
        path.chmod(0o700)
        return path

    def test_clock(self):
        p = self.program("cat; echo 'ALGOLENS 22000 10 3' >&2")
        r = sample(p, '1  2\n', '1 2', 3, self.tmp)
        self.assertEqual((r['us'], r['comparisons'], r['swaps']), (22, 10, 3))
        r = sample(self.program('cat'), '3', None, 3, self.tmp)
        self.assertEqual(r['clock'], '进程计时')
        self.assertIsNone(r['comparisons'])

    def test_wrong(self):
        with self.assertRaises(ValueError):
            sample(self.program('echo 1'), '', '2', 2, self.tmp)
        with self.assertRaises(RuntimeError):
            sample(self.program('exit 7'), '', None, 2, self.tmp)

    def test_limit(self):
        with self.assertRaisesRegex(RuntimeError, '超出'):
            sample(self.program('sleep 3'), '', None, .1, self.tmp)
