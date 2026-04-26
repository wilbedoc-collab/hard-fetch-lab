#!/usr/bin/env python3

DOMAIN_PROFILES = {
    'github': {
        'preferred_methods': ['gh_api', 'github_raw_readme', 'curl_cffi_fetch', 'jina_reader_fetch', 'direct_http_fetch'],
        'auth_markers': [],
    },
    'youtube': {
        'preferred_methods': ['yt_dlp', 'youtube_watch_page_extract', 'jina_reader_fetch', 'curl_cffi_fetch', 'direct_http_fetch'],
        'auth_markers': ['sign in to confirm your age'],
    },
    'naver': {
        'preferred_methods': ['direct_http_fetch', 'curl_cffi_fetch', 'jina_reader_fetch'],
        'auth_markers': ['프리미엄 구독자 전용', '로그인'],
    },
    'medium': {
        'preferred_methods': ['jina_reader_fetch', 'curl_cffi_fetch', 'direct_http_fetch'],
        'auth_markers': ['member-only', 'sign in', 'sign up'],
    },
    'substack': {
        'preferred_methods': ['jina_reader_fetch', 'curl_cffi_fetch', 'direct_http_fetch'],
        'auth_markers': ['sign in', 'subscribe'],
    },
    'reddit': {
        'preferred_methods': ['curl_cffi_fetch', 'jina_reader_fetch', 'direct_http_fetch'],
        'auth_markers': ['blocked by network security', 'log in to your reddit account'],
    },
    'linkedin': {
        'preferred_methods': ['jina_reader_fetch', 'curl_cffi_fetch', 'direct_http_fetch'],
        'auth_markers': ['join now', 'sign in', 'we can’t find the page', 'top content on linkedin', 'article_not_found'],
    },
    'stackoverflow': {
        'preferred_methods': ['direct_http_fetch', 'curl_cffi_fetch', 'jina_reader_fetch'],
        'auth_markers': [],
    },
    'generic': {
        'preferred_methods': ['direct_http_fetch', 'curl_cffi_fetch', 'jina_reader_fetch'],
        'auth_markers': ['sign in', 'log in', 'subscribe to continue', 'membership', 'paywall', 'captcha'],
    },
}
