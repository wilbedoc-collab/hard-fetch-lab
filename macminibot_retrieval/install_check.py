#!/usr/bin/env python3
import importlib.util
import json
import shutil
from pathlib import Path

REQUIRED_PY = ['curl_cffi', 'bs4', 'yaml']
OPTIONAL_BINS = ['yt-dlp', 'gh', 'node']
ROOT = Path('/Users/ahnbot/.openclaw/workspace/macminibot_retrieval')
VENDOR_ROOT = Path('/Users/ahnbot/.openclaw/workspace/vendor/insane-search')
VENV = ROOT / '.venv-insane-search'
VENV_PYTHON = VENV / 'bin' / 'python'
MANIFEST = Path('/Users/ahnbot/.openclaw/workspace/vendor/VENDOR_MANIFEST.json')


def has_py_module(name):
    return importlib.util.find_spec(name) is not None


def main():
    report = {
        'vendor_exists': VENDOR_ROOT.exists(),
        'vendor_manifest_exists': MANIFEST.exists(),
        'venv_exists': VENV.exists(),
        'venv_python_exists': VENV_PYTHON.exists(),
        'python_modules_in_current_env': {name: has_py_module(name) for name in REQUIRED_PY},
        'binaries': {name: bool(shutil.which(name)) for name in OPTIONAL_BINS},
        'ok': True,
    }
    if not report['vendor_exists'] or not report['vendor_manifest_exists']:
        report['ok'] = False
    if not report['venv_exists'] or not report['venv_python_exists']:
        report['ok'] = False
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report['ok'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
