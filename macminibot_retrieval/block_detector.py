#!/usr/bin/env python3
SOFT_BLOCK_MARKERS = [
    'Just a moment...',
    'Please enable JS',
    'Cloudflare',
    'Access Denied',
    'captcha',
    'verify you are human',
    'bot check',
]


def detect_soft_block(text: str) -> bool:
    body = (text or '')[:5000]
    lowered = body.lower()
    for marker in SOFT_BLOCK_MARKERS:
        if marker.lower() in lowered:
            return True
    stripped = body.strip()
    if len(stripped) < 120 and any(token in lowered for token in ['denied', 'blocked', 'enable js', 'captcha']):
        return True
    return False
