#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

from hard_fetch_engine import hard_fetch
from result_normalizer import normalize_result

ROOT = Path('/Users/ahnbot/.openclaw/workspace/macminibot_retrieval')
VENV_PYTHON = ROOT / '.venv-insane-search' / 'bin' / 'python3'
TIMEOUT_SECONDS = 30


def env_ready():
    return VENV_PYTHON.exists()


def run_fetch(url: str) -> dict:
    if not env_ready():
        return {
            'ok': False,
            'source': 'insane-search-inspired-hard-fetch',
            'url': url,
            'error_type': 'ENV_NOT_READY',
            'warnings': ['install_check_required'],
        }
    result = hard_fetch(url, timeout_seconds=TIMEOUT_SECONDS)
    result['source'] = 'insane-search-inspired-hard-fetch'
    result['url'] = url
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument('url')
    args = p.parse_args()
    raw = run_fetch(args.url)
    normalized = normalize_result(raw)
    print(json.dumps(normalized, ensure_ascii=False, indent=2))
    return 0 if normalized.get('ok') else 1


if __name__ == '__main__':
    raise SystemExit(main())
