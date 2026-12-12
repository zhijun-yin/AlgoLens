"""手动集成回归。实际编译项目外的中文和空格路径，不依赖相邻仓库。"""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from studio import run_bench


def check():
    with TemporaryDirectory(prefix='外部 C++ ', dir=ROOT.parent) as folder:
        source = Path(folder) / '测试 (2).cpp'
        source.write_bytes((ROOT / 'examples/sum.cpp').read_bytes())
        adapter = Path(folder) / '测试 生成器.py'
        adapter.write_bytes((ROOT / 'examples/sum_cases.py').read_bytes())
        report, code = run_bench(('custom', [source], adapter, [32,64,128,256], 1))
        result = json.loads(report.with_name('results.json').read_text(encoding='utf8'))
        assert code == 0 and result['preflight'][0]['count'] == result['checked'] == 8
        print('项目外程序和自定义生成器均已通过', report)


if __name__ == '__main__':
    check()
