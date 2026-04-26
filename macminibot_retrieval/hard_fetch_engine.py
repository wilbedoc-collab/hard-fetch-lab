#!/usr/bin/env python3
import json
import time

from block_detector import detect_soft_block
from content_extractors import domain_hint, improve_readability, is_probably_html_response
from domain_profiles import DOMAIN_PROFILES
from fidelity_evaluator import evaluate as evaluate_fidelity
from fetch_methods import (
    curl_cffi_fetch_if_available,
    direct_http_fetch,
    github_readme_via_raw_if_available,
    github_via_gh_or_raw_url_if_available,
    jina_reader_fetch,
    youtube_metadata_via_yt_dlp_if_available,
    youtube_watch_page_extract,
)
from url_variants import build_url_variants

METHODS = {
    'direct_http_fetch': direct_http_fetch,
    'curl_cffi_fetch': curl_cffi_fetch_if_available,
    'jina_reader_fetch': jina_reader_fetch,
    'gh_api': github_via_gh_or_raw_url_if_available,
    'github_raw_readme': github_readme_via_raw_if_available,
    'yt_dlp': youtube_metadata_via_yt_dlp_if_available,
    'youtube_watch_page_extract': youtube_watch_page_extract,
}

STACKOVERFLOW_STACKPRINTER = 'https://stackprinter.appspot.com/export?format=HTML&service=stackoverflow&question={qid}&printer=false'


def merge_trace(results):
    trace = []
    for item in results:
        trace.extend(item.get('method_trace', []))
    return trace


def classify_quality(text: str, auth_markers=None):
    body = (text or '').strip().lower()
    auth_markers = auth_markers or []
    if any(marker.lower() in body for marker in auth_markers):
        return 'AUTH_OR_ACCESS_REQUIRED'
    if not body:
        return 'LOW_QUALITY_OR_EMPTY_CONTENT'
    if len(body) < 180:
        return 'PARTIAL_OK'
    return 'OK'


def postprocess_result(url: str, result: dict, auth_markers):
    text = result.get('content_text', '') or ''
    if is_probably_html_response(text):
        improved = improve_readability(url, text)
        result['content_text'] = improved['text']
        if improved.get('title') and result.get('title') == url:
            result['title'] = improved['title']
        result['content_quality'] = improved['quality']
    else:
        result['content_quality'] = result.get('content_quality') or ('usable' if len(text) > 1000 else 'fair' if len(text) > 180 else 'poor')

    result['fidelity'] = evaluate_fidelity(url, result)
    fidelity = result['fidelity']
    verdict = classify_quality(result.get('content_text', ''), auth_markers=auth_markers)

    ok_ceiling_applied = None
    fidelity_blockers = []
    policy_blockers = []

    if fidelity.get('auth_marker_penalty', 0) > 0:
        fidelity_blockers.append('auth_marker_present')
    if fidelity.get('not_found_marker_penalty', 0) > 0:
        fidelity_blockers.append('not_found_marker_present')
    if fidelity.get('duplicate_boilerplate_ratio', 0) > 0.35:
        fidelity_blockers.append('boilerplate_too_high')
    if fidelity.get('article_body_density', 0) < 0.30:
        fidelity_blockers.append('body_density_too_low')

    hint = domain_hint(url)
    if hint in ('linkedin', 'reddit') and verdict == 'OK':
        verdict = 'AUTH_OR_ACCESS_REQUIRED'
        ok_ceiling_applied = hint
        policy_blockers.append('domain_ok_ceiling')
    if hint == 'naver' and 'premium.naver.com' in url and verdict == 'OK':
        verdict = 'AUTH_OR_ACCESS_REQUIRED'
        ok_ceiling_applied = 'naver_premium'
        policy_blockers.append('domain_ok_ceiling')
    if hint == 'medium' and fidelity.get('auth_marker_penalty', 0) > 0 and verdict == 'OK':
        verdict = 'PARTIAL_OK'
        ok_ceiling_applied = 'medium_member_only'
        policy_blockers.append('domain_ok_ceiling')

    if verdict == 'OK':
        strong_title = fidelity.get('target_title_match', 0) >= 0.9
        strong_body = fidelity.get('comment_body_relevance', 0) >= 0.65
        enough_density = fidelity.get('article_body_density', 0) >= 0.45
        low_dup = fidelity.get('duplicate_boilerplate_ratio', 0) <= 0.25
        shell_like = fidelity.get('lift_category') in ('ACCESS_STATE_CLARIFIED', 'WRONG_ARTICLE_OR_SHELL', 'NO_LIFT')
        if not ((strong_title or strong_body) and enough_density and low_dup and not shell_like and fidelity.get('auth_marker_penalty', 0) == 0 and fidelity.get('not_found_marker_penalty', 0) == 0):
            verdict = 'PARTIAL_OK' if fidelity.get('lift_category') == 'PARTIAL_CONTEXT_LIFT' else 'AUTH_OR_ACCESS_REQUIRED' if fidelity.get('lift_category') == 'ACCESS_STATE_CLARIFIED' else 'PARTIAL_OK'
            policy_blockers.append('ok_promotion_guard_failed')

    result['selected_reason'] = f"best_candidate_by_score:{score_candidate(result)}"
    result['rejected_better_text_because'] = []
    result['ok_ceiling_applied'] = ok_ceiling_applied
    result['fidelity_blockers'] = fidelity_blockers
    result['policy_blockers'] = policy_blockers
    result['verdict'] = verdict
    result['ok'] = verdict == 'OK'
    result['error_type'] = None if verdict in ('OK', 'PARTIAL_OK') else verdict
    return result


def score_candidate(result: dict):
    verdict_rank = {'OK': 4, 'PARTIAL_OK': 3, 'AUTH_OR_ACCESS_REQUIRED': 2, 'LOW_QUALITY_OR_EMPTY_CONTENT': 1}
    quality_rank = {'usable': 3, 'fair': 2, 'poor': 1}
    fidelity_score = result.get('fidelity', {}).get('fidelity_score', 0)
    lift_rank = {
        'CLEAR_CONTENT_LIFT': 5,
        'PARTIAL_CONTEXT_LIFT': 4,
        'ACCESS_STATE_CLARIFIED': 3,
        'WRONG_ARTICLE_OR_SHELL': 1,
        'NO_LIFT': 0,
        'POLICY_BLOCKED': -1,
    }
    return (
        lift_rank.get(result.get('fidelity', {}).get('lift_category'), 0),
        verdict_rank.get(result.get('verdict'), 0),
        quality_rank.get(result.get('content_quality'), 0),
        fidelity_score,
        len(result.get('content_text', '') or ''),
    )


def should_consider(result: dict):
    text = result.get('content_text', '') or ''
    if not result.get('method_used'):
        return False
    if detect_soft_block(text) and 'verification' not in text.lower():
        return False
    if not text and not result.get('ok'):
        return False
    return True


def expand_variants(url: str, hint: str):
    variants = []
    seen = set()
    for candidate in build_url_variants(url):
        if candidate not in seen:
            seen.add(candidate)
            variants.append(candidate)
    if hint == 'reddit' and not url.endswith('.json'):
        json_url = url.rstrip('/') + '.json'
        if json_url not in seen:
            variants.append(json_url)
    if hint == 'stackoverflow':
        import re
        m = re.search(r'/questions/(\d+)', url)
        if m:
            stackprinter = STACKOVERFLOW_STACKPRINTER.format(qid=m.group(1))
            if stackprinter not in seen:
                variants.insert(0, stackprinter)
    return variants


def filter_methods_by_url(methods, url: str, hint: str):
    if hint == 'github' and ('/pull/' in url or '/issues/' in url):
        return [m for m in methods if m != 'github_raw_readme']
    return methods


def hard_fetch(url: str, timeout_seconds: int = 30):
    start = time.time()
    hint = domain_hint(url)
    profile = DOMAIN_PROFILES.get(hint, DOMAIN_PROFILES['generic'])
    auth_markers = profile.get('auth_markers') or DOMAIN_PROFILES['generic']['auth_markers']
    preferred_methods = profile['preferred_methods']

    attempts = []
    best = None
    variants = expand_variants(url, hint)

    for candidate in variants:
        if time.time() - start > timeout_seconds:
            break
        current_methods = filter_methods_by_url(preferred_methods, candidate, hint)
        for method_name in current_methods:
            if time.time() - start > timeout_seconds:
                break
            fn = METHODS[method_name]
            result = fn(candidate)
            result = postprocess_result(candidate, result, auth_markers)
            attempts.append(result)
            if should_consider(result):
                if best is None or score_candidate(result) > score_candidate(best):
                    best = json.loads(json.dumps(result, ensure_ascii=False))
                if result.get('fidelity', {}).get('lift_category') == 'CLEAR_CONTENT_LIFT' and result.get('content_quality') == 'usable':
                    best = json.loads(json.dumps(result, ensure_ascii=False))
                    break
        if best and best.get('fidelity', {}).get('lift_category') == 'CLEAR_CONTENT_LIFT' and best.get('content_quality') == 'usable':
            break

    if time.time() - start > timeout_seconds and best is None:
        return {
            'ok': False,
            'final_url': url,
            'method_used': 'hard_fetch_engine',
            'error_type': 'TIMEOUT',
            'warnings': ['hard_timeout_exceeded'],
            'elapsed_ms': int((time.time() - start) * 1000),
            'method_trace': merge_trace(attempts),
            'candidates': attempts,
        }

    if best is not None:
        best['elapsed_ms'] = int((time.time() - start) * 1000)
        best['method_trace'] = merge_trace(attempts)
        best['final_url'] = best.get('final_url') or url
        best['candidates'] = attempts
        return best

    last_error = next((x.get('error_type') for x in reversed(attempts) if x.get('error_type')), 'LOW_QUALITY_OR_EMPTY_CONTENT')
    return {
        'ok': False,
        'final_url': url,
        'method_used': attempts[-1].get('method_used', 'hard_fetch_engine') if attempts else 'hard_fetch_engine',
        'error_type': last_error,
        'warnings': ['all_fetch_methods_exhausted'],
        'elapsed_ms': int((time.time() - start) * 1000),
        'method_trace': merge_trace(attempts),
        'candidates': attempts,
    }
