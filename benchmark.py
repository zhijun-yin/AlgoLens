"""在 Linux/WSL 上测量本地可信 C++17 单文件程序，生成离线浏览报告。"""
import argparse
import json
import os
from pathlib import Path
import re
import runpy
import statistics
import subprocess
import tempfile
import time

from src.cases import SHAPES, make_case
from src.fit import fit
from src import checks, tasks

ROOT = Path(__file__).resolve().parent
METRICS = ['us', 'comparisons', 'swaps', 'rss']


def execute(exe, data, limit, tmp):
    # GNU time 只包住目标进程，分别记录每次运行的 RSS 峰值。
    rss = tmp / 'rss'
    command = ['/usr/bin/time', '-f', '%M', '-o', str(rss), str(exe)]
    start = time.perf_counter_ns()
    with subprocess.Popen(command, cwd=tmp, start_new_session=True,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as proc:
        try:
            output, err = proc.communicate(data.encode(), timeout=limit)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(proc.pid, 9)
            except ProcessLookupError:
                pass
            proc.communicate()
            raise RuntimeError(f'超出 {limit} 秒时限') from None
    elapsed = time.perf_counter_ns() - start
    if proc.returncode:
        raise RuntimeError(f'程序异常退出 {proc.returncode}，{err[:240].decode(errors="replace")}')
    return output.decode('utf-8', errors='replace'), err, elapsed


class WrongAnswer(ValueError):
    def __init__(self, output):
        super().__init__('程序输出与参考答案不一致')
        self.output = output


def sample(exe, data, expected, limit, tmp, batch=False):
    output, err, elapsed = execute(exe, data, limit, tmp)
    if expected is not None:
        passed = checks.valid_line(output, expected) if batch else output.split() == str(expected).split()
        if not passed:
            raise WrongAnswer(output)
    marker = re.search(rb'^ALGOLENS (\d+) (\d+) (\d+)\r?$', err, re.M)
    comparisons = swaps = None
    if marker:
        elapsed, comparisons, swaps = map(int, marker.groups())
    return {'us': elapsed / 1000, 'comparisons': comparisons, 'swaps': swaps,
            'rss': int((tmp / 'rss').read_text().strip()), 'clock': '核心计时' if marker else '进程计时'}


def bench(args):
    names = [s.stem for s in args.sources]
    if not 1 <= len(names) <= 2 or len(set(names)) != len(names):
        raise ValueError('选择 1 或 2 份不同文件名的 C++ 源码')
    if len(args.sizes) < 4 or sorted(set(args.sizes)) != args.sizes or args.sizes[0] < 2:
        raise ValueError('至少 4 个不重复、递增且不小于 2 的规模')
    if not 1 <= args.repeat <= 50 or args.timeout <= 0:
        raise ValueError('重复次数应为 1 到 50，时限须为正')
    shapes, generate = SHAPES, make_case
    small_sizes = [2, 3, 5, 8]
    if args.task:
        shapes = tasks.SHAPES[args.task]
        def generate(n, shape, seed):
            return tasks.generate(args.task, n, shape, seed)
    elif args.cases:
        adapter = runpy.run_path(str(args.cases))
        shapes, generate = adapter['SHAPES'], adapter['make_case']
        small_sizes = adapter.get('CHECK_SIZES', small_sizes)
    if not shapes or len(set(shapes)) != len(shapes):
        raise ValueError('生成器至少应提供一种分布，名称不可重复')
    result = {'status': 'completed', 'task': args.task, 'preflight': [],
              'names': names, 'sizes': args.sizes, 'repeat': args.repeat,
              'seed': args.seed, 'shapes': shapes, 'series': [], 'checked': 0, 'runs': 0,
              'compiler': subprocess.check_output(['g++', '--version'], text=True).splitlines()[0]}
    slowest = {}
    with tempfile.TemporaryDirectory(prefix='algolens-') as directory:
        tmp = Path(directory)
        for i, src in enumerate(args.sources):
            exe = tmp / f'program{i}'
            subprocess.run(['g++', '-std=c++17', '-O2', str(src.resolve()), '-o', str(exe)], check=True)
            def run(data):
                return execute(exe, data, args.timeout, tmp)[0]
            try:
                verdict = (checks.batch_check(args.task, run) if args.task
                           else checks.adapter_check(generate, shapes, small_sizes, args.seed, run))
            except checks.Failure as exc:
                checks.write_failure(args.out, names[i], exc, '正确性检查')
                raise RuntimeError(f'{names[i]} 未通过核对。{exc} 详见 {args.out}/index.html') from exc
            result['preflight'].append(verdict)
            print(f'{names[i]} 完成 {verdict["count"]} 组小规模核对', flush=True)
        for shape in shapes:
            series = [{'name': name, 'shape': shape, 'points': []} for name in names]
            for n in args.sizes:
                data, expected = generate(n, shape, args.seed + n)
                for i, entry in enumerate(series):
                    try:
                        samples = [sample(tmp / f'program{i}', data, expected, args.timeout, tmp, bool(args.task))
                                   for _ in range(args.repeat)]
                    except (RuntimeError, ValueError) as exc:
                        failure = checks.Failure(f'{shape}，n = {n}，{exc}', data,
                                                 str(expected) if expected is not None else '未提供',
                                                 getattr(exc, 'output', ''))
                        checks.write_failure(args.out, entry['name'], failure, '规模扩展检查')
                        raise RuntimeError(f'{entry["name"]}，{failure}。见 {args.out}/index.html') from exc
                    result['runs'] += args.repeat
                    result['checked'] += args.repeat if expected is not None else 0
                    point = {'n': n, 'times': [x['us'] for x in samples]}
                    for metric in METRICS:
                        values = [x[metric] for x in samples]
                        point[metric] = statistics.median(values) if None not in values else None
                    entry['clock'] = samples[0]['clock']
                    entry['points'].append(point)
                    if n == args.sizes[-1] and (i not in slowest or point['us'] > slowest[i][0]):
                        slowest[i] = point['us'], data
            for entry in series:
                entry['fit'] = {m: fit(args.sizes, [p[m] for p in entry['points']]) for m in METRICS}
                print(shape, entry['name'], entry['fit']['us'], flush=True)
            result['series'].extend(series)
    args.out.mkdir(parents=True, exist_ok=True)
    for i, (_, data) in slowest.items():
        (args.out / f'slowest_{i}.txt').write_text(data, encoding='utf-8')
    return result


def write_report(data, folder):
    folder.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(data, ensure_ascii=False, allow_nan=False)
    (folder / 'results.json').write_text(payload, encoding='utf-8')
    # 数据直接内嵌，离线 file:// 也能查看，不依赖 fetch 或本地服务。
    page = (ROOT / 'src/report.html').read_text(encoding='utf-8')
    page = page.replace('/*DATA*/null', payload.replace('<', r'\u003c'))
    (folder / 'index.html').write_text(page, encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sources', nargs='*', type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--cases', type=Path, help='提供 SHAPES 和 make_case 的本地 Python 脚本')
    mode.add_argument('--task', choices=list(tasks.SHAPES), help='复用 CounterLab 的题型与批量输入协议')
    parser.add_argument('--sizes', type=int, nargs='+', default=[128, 256, 512, 1024, 2048, 4096, 8192])
    parser.add_argument('--repeat', type=int, default=5)
    parser.add_argument('--timeout', type=float, default=3)
    parser.add_argument('--seed', type=int, default=20261212)
    parser.add_argument('--out', type=Path, default=ROOT / 'out')
    args = parser.parse_args()
    if not args.sources:
        if args.cases:
            parser.error('自定义题目须指定 C++ 源文件')
        args.sources = ([ROOT / 'examples' / (args.task + '.cpp')] if args.task
                        else [ROOT / 'examples/quick.cpp', ROOT / 'examples/heap.cpp'])
    try:
        data = bench(args)
    except (RuntimeError, ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(1, str(exc) + '\n')
    write_report(data, args.out)
    print(f"完成 {data['runs']} 次测量，校验 {data['checked']} 次，报告 {args.out}/index.html")


if __name__ == '__main__':
    main()
