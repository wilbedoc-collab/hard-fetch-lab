#!/usr/bin/env python3
import re
from urllib.parse import urlparse


def norm(s: str) -> str:
    s = (s or '').lower().strip()
    s = re.sub(r'\s+', ' ', s)
    return s


def compute_target_title_match(url: str, title: str, text: str) -> float:
    title_n = norm(title)
    text_n = norm(text[:2000])
    if not title_n:
        return 0.0
    if title_n in text_n:
        return 1.0
    tokens = [t for t in re.split(r'[^a-z0-9가-힣]+', title_n) if len(t) >= 3]
    if not tokens:
        return 0.0
    matched = sum(1 for t in tokens if t in text_n)
    return matched / max(1, len(tokens))


def article_body_density(text: str) -> float:
    body = (text or '').strip()
    if not body:
        return 0.0
    lines = [line.strip() for line in body.splitlines() if line.strip()]
    if not lines:
        return 0.0
    long_lines = [line for line in lines if len(line) >= 40]
    return min(1.0, len(long_lines) / max(1, len(lines)))


def marker_penalty(text: str, markers) -> float:
    lowered = norm(text)
    hits = sum(1 for m in markers if norm(m) in lowered)
    return min(1.0, hits / max(1, len(markers)))


def duplicate_boilerplate_ratio(text: str) -> float:
    lines = [line.strip() for line in (text or '').splitlines() if len(line.strip()) >= 8]
    if not lines:
        return 0.0
    unique = len(set(lines))
    dup = max(0, len(lines) - unique)
    return dup / max(1, len(lines))


def comment_body_relevance(text: str) -> float:
    body = norm(text)
    if not body:
        return 0.0
    positive = ['article', '본문', 'question', 'answer', 'issue', 'pull request', '설명', '내용']
    negative = ['sign in', 'join now', 'please wait for verification', 'page not found', 'top content']
    p = sum(1 for x in positive if x in body)
    n = sum(1 for x in negative if x in body)
    raw = 0.5 + 0.1 * p - 0.15 * n
    return max(0.0, min(1.0, raw))


def evaluate(url: str, candidate: dict) -> dict:
    text = candidate.get('content_text') or candidate.get('text') or ''
    title = candidate.get('title') or ''
    auth_markers = ['sign in', 'log in', '로그인', '구독자 전용', '프리미엄 구독', 'premium contents', 'member-only', 'join now', 'subscribe', '구독', 'captcha']
    not_found_markers = ['page not found', 'article not found', 'we can’t find the page', '404', 'top content on linkedin', 'article_not_found']

    target_match = compute_target_title_match(url, title, text)
    density = article_body_density(text)
    auth_penalty = marker_penalty(text, auth_markers)
    not_found_penalty = marker_penalty(text, not_found_markers)
    relevance = comment_body_relevance(text)
    dup_ratio = duplicate_boilerplate_ratio(text)

    fidelity_score = max(0.0, min(1.0,
        0.35 * target_match +
        0.25 * density +
        0.20 * relevance -
        0.25 * auth_penalty -
        0.20 * not_found_penalty -
        0.15 * dup_ratio
    ))

    if auth_penalty >= 0.15:
        lift_category = 'ACCESS_STATE_CLARIFIED'
    elif not_found_penalty >= 0.35:
        lift_category = 'WRONG_ARTICLE_OR_SHELL'
    elif target_match >= 0.9 and density >= 0.45 and relevance >= 0.65 and auth_penalty < 0.2 and not_found_penalty < 0.2:
        lift_category = 'CLEAR_CONTENT_LIFT'
    elif fidelity_score >= 0.42:
        lift_category = 'PARTIAL_CONTEXT_LIFT'
    else:
        lift_category = 'NO_LIFT'

    return {
        'lift_category': lift_category,
        'fidelity_score': round(fidelity_score, 4),
        'target_title_match': round(target_match, 4),
        'article_body_density': round(density, 4),
        'auth_marker_penalty': round(auth_penalty, 4),
        'not_found_marker_penalty': round(not_found_penalty, 4),
        'comment_body_relevance': round(relevance, 4),
        'duplicate_boilerplate_ratio': round(dup_ratio, 4),
    }
