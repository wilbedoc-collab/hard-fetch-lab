#!/usr/bin/env python3
import html
import json
import re
from urllib.parse import urlparse


def strip_html_to_text(raw: str) -> str:
    text = re.sub(r'(?is)<script.*?>.*?</script>', ' ', raw or '')
    text = re.sub(r'(?is)<style.*?>.*?</style>', ' ', text)
    text = re.sub(r'(?is)<noscript.*?>.*?</noscript>', ' ', text)
    text = re.sub(r'(?i)<br\s*/?>', '\n', text)
    text = re.sub(r'(?i)</p\s*>', '\n\n', text)
    text = re.sub(r'(?is)<[^>]+>', ' ', text)
    text = html.unescape(text)
    text = re.sub(r'\r', '', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r'[ \t]{2,}', ' ', text)
    return text.strip()


def extract_title_from_html(raw: str) -> str:
    m = re.search(r'(?is)<title[^>]*>(.*?)</title>', raw or '')
    return html.unescape(m.group(1).strip()) if m else ''


def extract_meta_description(raw: str) -> str:
    for pattern in [
        r'(?is)<meta[^>]+name=["\']description["\'][^>]+content=["\'](.*?)["\']',
        r'(?is)<meta[^>]+property=["\']og:description["\'][^>]+content=["\'](.*?)["\']',
    ]:
        m = re.search(pattern, raw or '')
        if m:
            return html.unescape(m.group(1).strip())
    return ''


def extract_json_ld_text(raw: str) -> str:
    blocks = re.findall(r'(?is)<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', raw or '')
    parts = []
    for block in blocks:
        try:
            data = json.loads(block)
            if isinstance(data, dict):
                for key in ['headline', 'description', 'articleBody', 'text', 'name']:
                    value = data.get(key)
                    if isinstance(value, str) and value.strip():
                        parts.append(value.strip())
            elif isinstance(data, list):
                for item in data:
                    if isinstance(item, dict):
                        for key in ['headline', 'description', 'articleBody', 'text', 'name']:
                            value = item.get(key)
                            if isinstance(value, str) and value.strip():
                                parts.append(value.strip())
        except Exception:
            continue
    dedup = []
    seen = set()
    for p in parts:
        if p not in seen:
            seen.add(p)
            dedup.append(p)
    return '\n\n'.join(dedup[:10]).strip()


def clean_candidate_text(text: str) -> str:
    lines = [line.strip() for line in (text or '').splitlines()]
    kept = []
    junk_markers = ['sign in', 'join now', 'cookie', 'privacy policy', 'terms', 'all rights reserved']
    for line in lines:
        if len(line) < 2:
            continue
        lowered = line.lower()
        if any(marker in lowered for marker in junk_markers) and len(line) < 120:
            continue
        kept.append(line)
    text = '\n'.join(kept)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()


def improve_readability(url: str, raw: str) -> dict:
    title = extract_title_from_html(raw)
    meta = extract_meta_description(raw)
    json_ld = extract_json_ld_text(raw)
    body = strip_html_to_text(raw)
    pieces = [p for p in [title, meta, json_ld, body] if p]
    joined = '\n\n'.join(pieces)
    joined = clean_candidate_text(joined)
    return {
        'title': title,
        'text': joined[:200000],
        'quality': score_text_quality(url, joined),
    }


def score_text_quality(url: str, text: str) -> str:
    body = (text or '').strip()
    if not body:
        return 'poor'
    if len(body) < 180:
        return 'poor'
    if len(body) < 1200:
        return 'fair'
    return 'usable'


def is_probably_html_response(text: str) -> bool:
    lowered = (text or '').lower()
    return '<html' in lowered or '<!doctype html' in lowered or '<head' in lowered


def domain_hint(url: str) -> str:
    netloc = urlparse(url).netloc.lower()
    if 'naver.com' in netloc:
        return 'naver'
    if 'youtube.com' in netloc or 'youtu.be' in netloc:
        return 'youtube'
    if 'github.com' in netloc:
        return 'github'
    if 'reddit.com' in netloc:
        return 'reddit'
    if 'linkedin.com' in netloc:
        return 'linkedin'
    if 'medium.com' in netloc:
        return 'medium'
    if 'substack.com' in netloc or netloc.endswith('.substack.com'):
        return 'substack'
    if 'stackoverflow.com' in netloc:
        return 'stackoverflow'
    return 'generic'
