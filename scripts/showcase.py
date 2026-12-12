"""用两次独立的实测结果更新离线首页，保留原始 JSON 便于核对。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def render():
    payload = {}
    for name in ('failure','window'):
        payload[name] = json.loads((ROOT/'demo'/name/'results.json').read_text(encoding='utf8'))
    if not payload['failure']['case'] or payload['window']['names'] != ['window','scan']:
        raise ValueError('课程演示需要 late 反例和 window、scan 两份实测结果')
    template = (ROOT/'src/showcase.html').read_text(encoding='utf8')
    return template.replace('/*EXPERIMENT*/null',json.dumps(payload,ensure_ascii=False).replace('<',r'\u003c'))


if __name__ == '__main__':
    (ROOT/'index.html').write_text(render(), encoding='utf8',newline='\n')
