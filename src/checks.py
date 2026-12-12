"""启动一次批量核对，独立复测失败行，记录能重现失败的输入和对照输出。"""
from pathlib import Path
import json
import re
from .tasks import bundle


class Failure(RuntimeError):
    def __init__(self, reason, data, expected, actual='', case=None):
        super().__init__(reason)
        self.data = data
        self.expected = expected
        self.actual = actual
        self.case = case


def valid_line(output, expected):
    if len(output.splitlines()) != 1:
        return False
    tokens = output.split()
    if not all(re.fullmatch(r'[+-]?[0-9]{1,32}', x) for x in tokens):
        return False
    return list(map(int, tokens)) == list(map(int, expected.split()))


def batch_check(task, run):
    spec = bundle()['tasks'][task]
    cases = spec['cases']
    data = str(len(cases)) + '\n' + ''.join(c['row'] + '\n' for c in cases)
    expected = [' '.join(map(str, c['expected'])) for c in cases]
    try:
        output = run(data)
    except RuntimeError as exc:
        raise Failure(str(exc), data, '\n'.join(expected)) from exc
    lines = output.splitlines()
    for i, c in enumerate(cases):
        actual = lines[i] if i < len(lines) else ''
        if valid_line(actual, expected[i]):
            continue
        single = '1\n' + c['row'] + '\n'
        try:
            repeat = run(single).splitlines()
        except RuntimeError:
            repeat = []
        if len(repeat) == 1 and repeat[0].split() == actual.split() and actual.strip():
            desc = f"第 {i+1} 组输出不符，单独重跑得到同一错误。"
            replay = None
            if len(actual) < 4096 and all(re.fullmatch(r'[+-]?[0-9]{1,12}', x) for x in actual.split()):
                replay = {'topic': task, 'input': c['input'], 'expected': c['expected'],
                          'actual': list(map(int, actual.split()))}
            raise Failure(desc, single, expected[i], actual, replay)
        raise Failure(f'第 {i+1} 行首次不符。单独运行未复现同一结果，已保留整批输入，请检查跨组状态和输出格式。',
                      data, '\n'.join(expected), output)
    if len(lines) > len(cases):
        raise Failure('批量程序多输出了行。', data, '\n'.join(expected), output)
    return {'count': len(cases), 'domain': spec['domain'], 'title': spec['title']}


def adapter_check(generate, shapes, sizes, seed, run):
    count = 0
    for n in sizes:
        for shape in shapes:
            data, expected = generate(n, shape, seed+n)
            if expected is None:
                continue
            try:
                actual = run(data)
            except RuntimeError as exc:
                raise Failure(str(exc), data, str(expected)) from exc
            if actual.split() != str(expected).split():
                raise Failure(f'小规模检查失败，{shape}，n = {n}。', data, str(expected), actual)
            count += 1
    return {'count': count, 'domain': '自定义输入核对，未提供答案的项目跳过', 'title': '单组输入'}


def write_failure(folder, name, exc, stage):
    folder.mkdir(parents=True, exist_ok=True)
    payload = {'status': 'failed', 'stage': stage, 'name': name, 'reason': str(exc),
               'case': exc.case, 'input': exc.data[:512], 'expected': exc.expected[:512],
               'actual': exc.actual[:512], 'truncated': max(map(len, [exc.data,exc.expected,exc.actual]))>512}
    for path, content in [('failure.txt', exc.data), ('expected.txt', exc.expected), ('actual.txt', exc.actual)]:
        (folder / path).write_text(content, encoding='utf8')
    if exc.case:
        (folder / 'case.json').write_text(json.dumps(exc.case, ensure_ascii=False, indent=2), encoding='utf8')
    raw = json.dumps(payload, ensure_ascii=False)
    template = Path(__file__).with_name('failure.html').read_text(encoding='utf8')
    page = template.replace('/*COUNTER_CSS*/', bundle()['css'] if exc.case else '')
    page = page.replace('/*COUNTER_JS*/', bundle()['js'] if exc.case else '')
    page = page.replace('/*FAILURE*/null', raw.replace('<', r'\u003c'))
    (folder / 'results.json').write_text(raw, encoding='utf8')
    (folder / 'index.html').write_text(page, encoding='utf8')
