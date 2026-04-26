#!/usr/bin/env python3
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent

TESTS = [
    {
        'url': 'https://example.com',
        'expected_verdict': 'OK',
        'expected_method': 'direct_http_fetch',
        'min_text_len': 50,
        'block_detected': False,
    },
    {
        'url': 'https://github.com/openclaw/openclaw',
        'expected_verdict': 'OK',
        'expected_method': 'gh_api',
        'min_text_len': 100,
        'block_detected': False,
    },
    {
        'url': 'https://medium.com/',
        'expected_verdicts': ['OK', 'PARTIAL_OK', 'AUTH_OR_ACCESS_REQUIRED'],
        'expected_method': 'jina_reader_fetch',
        'min_text_len': 100,
        'block_detected': False,
    },
]


def main():
    for case in TESTS:
        r = subprocess.run(['python3', str(ROOT / 'run_insane_fetch.py'), case['url']], capture_output=True, text=True)
        data = json.loads(r.stdout)
        assert data['method_used'] == case['expected_method'], (case['url'], data['method_used'])
        if 'expected_verdict' in case:
            assert data['verdict'] == case['expected_verdict'], (case['url'], data['verdict'])
        else:
            assert data['verdict'] in case['expected_verdicts'], (case['url'], data['verdict'])
        assert len(data['text']) >= case['min_text_len'], (case['url'], len(data['text']))
        assert data['block_detected'] == case['block_detected'], (case['url'], data['block_detected'])
        assert isinstance(data.get('method_trace', []), list) and len(data.get('method_trace', [])) >= 1
        print('PASS', case['url'], data['verdict'], data['method_used'])
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
