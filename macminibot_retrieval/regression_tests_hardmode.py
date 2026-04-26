#!/usr/bin/env python3
import json
import subprocess
from pathlib import Path

ROOT = Path('/Users/ahnbot/.openclaw/workspace/macminibot_retrieval')
PYTHON = ROOT / '.venv-insane-search' / 'bin' / 'python3'
RUNNER = ROOT / 'run_insane_fetch.py'

CASES = [
    {
        'url': 'https://m.blog.naver.com/mydskin/224080956349',
        'expect_lift': 'CLEAR_CONTENT_LIFT',
        'expect_verdict': 'OK',
    },
    {
        'url': 'https://contents.premium.naver.com/hsacademy/hsacademy1/contents/260425081718154vf',
        'expect_lift_in': ['ACCESS_STATE_CLARIFIED', 'POLICY_BLOCKED'],
        'forbid_verdict': 'OK',
    },
    {
        'url': 'https://www.reddit.com/r/MachineLearning/comments/1c3j5x1/d_what_are_you_working_on_this_week/',
        'forbid_verdict': 'OK',
    },
    {
        'url': 'https://www.linkedin.com/pulse/future-ai-enterprise-software-example-post/',
        'forbid_verdict': 'OK',
    },
]


def main():
    for case in CASES:
        p = subprocess.run([str(PYTHON), str(RUNNER), case['url']], capture_output=True, text=True, timeout=180)
        data = json.loads(p.stdout)
        if 'expect_lift' in case:
            assert data['fidelity']['lift_category'] == case['expect_lift'], (case['url'], data['fidelity'])
        if 'expect_lift_in' in case:
            assert data['fidelity']['lift_category'] in case['expect_lift_in'], (case['url'], data['fidelity'])
        if 'expect_verdict' in case:
            assert data['verdict'] == case['expect_verdict'], (case['url'], data['verdict'])
        if 'forbid_verdict' in case:
            assert data['verdict'] != case['forbid_verdict'], (case['url'], data['verdict'])
        print('PASS', case['url'], data['verdict'], data['fidelity']['lift_category'])


if __name__ == '__main__':
    main()
