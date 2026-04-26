#!/usr/bin/env python3
import json
import re
import subprocess
import urllib.request
from urllib.error import URLError, HTTPError


def _trace(method_name, attempted=True, skipped_reason=None, elapsed_ms=None, status_code=None, error=None, content_len=0):
    return {
        'method_name': method_name,
        'attempted': attempted,
        'skipped_reason': skipped_reason,
        'elapsed_ms': elapsed_ms,
        'status_code': status_code,
        'error': error,
        'content_len': content_len,
    }


def direct_http_fetch(url: str, timeout: int = 10):
    import time
    start = time.time()
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read(200000).decode('utf-8', 'ignore')
            return {
                'ok': True,
                'final_url': r.geturl(),
                'status_code': getattr(r, 'status', 200),
                'method_used': 'direct_http_fetch',
                'content_text': body,
                'title': url,
                'method_trace': [_trace('direct_http_fetch', elapsed_ms=int((time.time()-start)*1000), status_code=getattr(r, 'status', 200), content_len=len(body))],
            }
    except HTTPError as e:
        return {
            'ok': False,
            'final_url': url,
            'status_code': e.code,
            'method_used': 'direct_http_fetch',
            'error_type': 'HTTP_ERROR',
            'warnings': [f'http_{e.code}'],
            'method_trace': [_trace('direct_http_fetch', elapsed_ms=int((time.time()-start)*1000), status_code=e.code, error=f'http_{e.code}')],
        }
    except URLError as e:
        return {
            'ok': False,
            'final_url': url,
            'method_used': 'direct_http_fetch',
            'error_type': 'NETWORK_ERROR',
            'warnings': [str(e.reason)],
            'method_trace': [_trace('direct_http_fetch', elapsed_ms=int((time.time()-start)*1000), error=str(e.reason))],
        }


def jina_reader_fetch(url: str, timeout: int = 10):
    import time
    start = time.time()
    reader_url = f'https://r.jina.ai/http://{url.removeprefix("https://").removeprefix("http://")}'
    try:
        req = urllib.request.Request(reader_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read(200000).decode('utf-8', 'ignore')
            return {
                'ok': True,
                'final_url': r.geturl(),
                'status_code': getattr(r, 'status', 200),
                'method_used': 'jina_reader_fetch',
                'content_text': body,
                'title': url,
                'method_trace': [_trace('jina_reader_fetch', elapsed_ms=int((time.time()-start)*1000), status_code=getattr(r, 'status', 200), content_len=len(body))],
            }
    except Exception as e:
        return {
            'ok': False,
            'final_url': reader_url,
            'method_used': 'jina_reader_fetch',
            'error_type': 'JINA_ERROR',
            'warnings': [str(e)],
            'method_trace': [_trace('jina_reader_fetch', elapsed_ms=int((time.time()-start)*1000), error=str(e))],
        }


def curl_cffi_fetch_if_available(url: str, timeout: int = 10):
    import time
    start = time.time()
    try:
        from curl_cffi import requests as curl_requests
    except Exception:
        return {
            'ok': False,
            'method_used': 'curl_cffi_fetch',
            'error_type': 'METHOD_DEPENDENCY_MISSING',
            'warnings': ['curl_cffi unavailable'],
            'method_trace': [_trace('curl_cffi_fetch', attempted=False, skipped_reason='dependency_missing')],
        }
    try:
        r = curl_requests.get(url, impersonate='safari17_0', timeout=timeout)
        body = (r.text or '')[:200000]
        return {
            'ok': r.status_code < 400,
            'final_url': str(r.url),
            'status_code': r.status_code,
            'method_used': 'curl_cffi_fetch',
            'content_text': body,
            'title': url,
            'method_trace': [_trace('curl_cffi_fetch', elapsed_ms=int((time.time()-start)*1000), status_code=r.status_code, content_len=len(body))],
            'warnings': [] if r.status_code < 400 else [f'http_{r.status_code}'],
            'error_type': None if r.status_code < 400 else 'HTTP_ERROR',
        }
    except Exception as e:
        return {
            'ok': False,
            'method_used': 'curl_cffi_fetch',
            'error_type': 'ENGINE_ERROR',
            'warnings': [str(e)],
            'method_trace': [_trace('curl_cffi_fetch', elapsed_ms=int((time.time()-start)*1000), error=str(e))],
        }


def youtube_watch_page_extract(url: str, timeout: int = 10):
    import time
    start = time.time()
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read(250000).decode('utf-8', 'ignore')
        title_match = re.search(r'"title"\s*:\s*\{\s*"simpleText"\s*:\s*"([^"]+)"', body)
        desc_match = re.search(r'"shortDescription"\s*:\s*"([^"]+)"', body)
        parts = []
        if title_match:
            parts.append(title_match.group(1).encode('utf-8', 'ignore').decode('unicode_escape', 'ignore'))
        if desc_match:
            parts.append(desc_match.group(1).encode('utf-8', 'ignore').decode('unicode_escape', 'ignore'))
        text = '\n\n'.join([p for p in parts if p]).strip()
        return {
            'ok': bool(text),
            'final_url': url,
            'status_code': 200,
            'method_used': 'youtube_watch_page_extract',
            'content_text': text,
            'title': parts[0] if parts else url,
            'warnings': [] if text else ['watch_page_parse_failed'],
            'error_type': None if text else 'LOW_QUALITY_OR_EMPTY_CONTENT',
            'method_trace': [_trace('youtube_watch_page_extract', elapsed_ms=int((time.time()-start)*1000), status_code=200, content_len=len(text))],
        }
    except Exception as e:
        return {
            'ok': False,
            'method_used': 'youtube_watch_page_extract',
            'error_type': 'ENGINE_ERROR',
            'warnings': [str(e)],
            'method_trace': [_trace('youtube_watch_page_extract', elapsed_ms=int((time.time()-start)*1000), error=str(e))],
        }


def youtube_metadata_via_yt_dlp_if_available(url: str, timeout: int = 15):
    import time
    start = time.time()
    try:
        completed = subprocess.run(
            ['yt-dlp', '--dump-single-json', '--skip-download', url],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        if completed.returncode != 0:
            return {'ok': False, 'method_used': 'yt_dlp', 'error_type': 'METHOD_DEPENDENCY_MISSING', 'warnings': [completed.stderr.strip() or 'yt-dlp failed'], 'method_trace': [_trace('yt_dlp', elapsed_ms=int((time.time()-start)*1000), error=completed.stderr.strip() or 'yt-dlp failed')]}
        data = json.loads(completed.stdout)
        text = '\n'.join([data.get('title', ''), data.get('description', '')]).strip()
        return {
            'ok': True,
            'final_url': data.get('webpage_url', url),
            'method_used': 'yt_dlp',
            'title': data.get('title', url),
            'content_text': text,
            'method_trace': [_trace('yt_dlp', elapsed_ms=int((time.time()-start)*1000), content_len=len(text))],
        }
    except FileNotFoundError:
        return {'ok': False, 'method_used': 'yt_dlp', 'error_type': 'METHOD_DEPENDENCY_MISSING', 'warnings': ['yt-dlp not installed'], 'method_trace': [_trace('yt_dlp', attempted=False, skipped_reason='dependency_missing')]}
    except Exception as e:
        return {'ok': False, 'method_used': 'yt_dlp', 'error_type': 'ENGINE_ERROR', 'warnings': [str(e)], 'method_trace': [_trace('yt_dlp', elapsed_ms=int((time.time()-start)*1000), error=str(e))]}


def github_readme_via_raw_if_available(url: str, timeout: int = 10):
    import time
    start = time.time()
    if 'github.com/' not in url:
        return {'ok': False, 'method_used': 'github_raw_readme', 'error_type': 'METHOD_NOT_APPLICABLE', 'method_trace': [_trace('github_raw_readme', attempted=False, skipped_reason='not_github')]}
    try:
        tail = url.split('github.com/',1)[1].strip('/')
        parts = tail.split('/')
        if len(parts) < 2:
            return {'ok': False, 'method_used': 'github_raw_readme', 'error_type': 'METHOD_NOT_APPLICABLE', 'method_trace': [_trace('github_raw_readme', attempted=False, skipped_reason='not_repo_url')]}
        owner, repo = parts[0], parts[1]
        raw_url = f'https://raw.githubusercontent.com/{owner}/{repo}/main/README.md'
        req = urllib.request.Request(raw_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read(200000).decode('utf-8', 'ignore')
        return {'ok': True, 'final_url': raw_url, 'status_code': getattr(r, 'status', 200), 'method_used': 'github_raw_readme', 'content_text': body, 'title': f'{owner}/{repo} README', 'method_trace': [_trace('github_raw_readme', elapsed_ms=int((time.time()-start)*1000), status_code=getattr(r, 'status', 200), content_len=len(body))]}
    except Exception as e:
        return {'ok': False, 'method_used': 'github_raw_readme', 'error_type': 'ENGINE_ERROR', 'warnings': [str(e)], 'method_trace': [_trace('github_raw_readme', elapsed_ms=int((time.time()-start)*1000), error=str(e))]}


def github_via_gh_or_raw_url_if_available(url: str, timeout: int = 10):
    import time
    start = time.time()
    if 'github.com' not in url:
        return {'ok': False, 'method_used': 'gh_api', 'error_type': 'METHOD_NOT_APPLICABLE', 'method_trace': [_trace('gh_api', attempted=False, skipped_reason='not_github')]}
    try:
        completed = subprocess.run(['gh', 'api', url.replace('https://github.com/', 'repos/')], capture_output=True, text=True, timeout=timeout)
        if completed.returncode == 0:
            return {'ok': True, 'final_url': url, 'method_used': 'gh_api', 'title': url, 'content_text': completed.stdout[:200000], 'method_trace': [_trace('gh_api', elapsed_ms=int((time.time()-start)*1000), content_len=len(completed.stdout[:200000]))]}
        return {'ok': False, 'method_used': 'gh_api', 'error_type': 'ENGINE_ERROR', 'warnings': [completed.stderr.strip() or 'gh failed'], 'method_trace': [_trace('gh_api', elapsed_ms=int((time.time()-start)*1000), error=completed.stderr.strip() or 'gh failed')]}
    except FileNotFoundError:
        return {'ok': False, 'method_used': 'gh_api', 'error_type': 'METHOD_DEPENDENCY_MISSING', 'warnings': ['gh not installed'], 'method_trace': [_trace('gh_api', attempted=False, skipped_reason='dependency_missing')]}
    except Exception as e:
        return {'ok': False, 'method_used': 'gh_api', 'error_type': 'ENGINE_ERROR', 'warnings': [str(e)], 'method_trace': [_trace('gh_api', elapsed_ms=int((time.time()-start)*1000), error=str(e))]}
