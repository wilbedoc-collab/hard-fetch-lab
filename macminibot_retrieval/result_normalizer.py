#!/usr/bin/env python3
import json
import re
from html import unescape

from block_detector import detect_soft_block


def strip_html(html: str) -> str:
    text = re.sub(r'<script[\s\S]*?</script>', ' ', html or '', flags=re.I)
    text = re.sub(r'<style[\s\S]*?</style>', ' ', text, flags=re.I)
    text = re.sub(r'<[^>]+>', ' ', text)
    text = unescape(text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def truncate_text(text: str, max_chars: int = 12000):
    if len(text) <= max_chars:
        return text, False
    return text[:max_chars].rstrip() + ' ...', True


def normalize_result(raw: dict) -> dict:
    title = raw.get('title') or raw.get('url') or ''
    content = raw.get('content_text') or raw.get('content_html') or raw.get('content') or ''
    if '<html' in content.lower() or '<div' in content.lower():
        content = strip_html(content)
    content, truncated = truncate_text(content)
    soft_block = detect_soft_block(content)
    error_type = raw.get('error_type')
    base_verdict = raw.get('verdict')
    verdict = base_verdict or ('OK' if bool(raw.get('ok')) and not soft_block and bool(content.strip()) else error_type or ('SOFT_BLOCK_DETECTED' if soft_block else 'LOW_QUALITY_OR_EMPTY_CONTENT'))
    content_quality = raw.get('content_quality') or ('usable' if len(content) > 1000 else 'fair' if len(content) > 180 else 'poor')
    return {
        'ok': verdict == 'OK',
        'verdict': verdict,
        'source': raw.get('source', 'insane-search'),
        'url': raw.get('url'),
        'final_url': raw.get('final_url', raw.get('url')),
        'title': title,
        'text': content,
        'content_quality': content_quality,
        'truncated': truncated,
        'block_detected': soft_block,
        'method_used': raw.get('method_used', 'unknown'),
        'method_trace': raw.get('method_trace', []),
        'warnings': raw.get('warnings', []),
        'elapsed_ms': raw.get('elapsed_ms'),
        'trace_path': raw.get('trace_path'),
        'error_type': error_type,
        'fidelity': raw.get('fidelity'),
        'candidates': raw.get('candidates', []),
    }


if __name__ == '__main__':
    import sys
    data = json.load(sys.stdin)
    print(json.dumps(normalize_result(data), ensure_ascii=False, indent=2))
