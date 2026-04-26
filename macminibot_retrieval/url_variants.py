#!/usr/bin/env python3
from urllib.parse import urlparse, urlunparse


def build_url_variants(url: str):
    variants = [url]
    parsed = urlparse(url)
    base_path = parsed.path or ''
    if not base_path.endswith('.json'):
        variants.append(url.rstrip('/') + '.json')
    if not base_path.endswith('/feed'):
        variants.append(url.rstrip('/') + '/feed')
    if not base_path.endswith('/rss'):
        variants.append(url.rstrip('/') + '/rss')
    host = parsed.netloc
    if host.startswith('www.'):
        mobile_host = 'm.' + host[4:]
        variants.append(urlunparse(parsed._replace(netloc=mobile_host)))
    seen = set()
    out = []
    for item in variants:
        if item not in seen:
            seen.add(item)
            out.append(item)
    return out
