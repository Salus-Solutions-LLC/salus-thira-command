"""Read a private editorial snapshot from stdin. No network, writes or publishing.
Input contains playlist (URLs in published order), topics (each has video, title
and optionally page), approved (video URLs) and description (Salus playlist
copy). Supply only public video references and public-safe topic names.
Exit 1 means hold. Exit 0 never grants publication authority.
"""
from collections import Counter
import json
import re
import sys
from urllib.parse import urlsplit, parse_qs

SITE = 'https://www.salus.solutions'
LIBRARY = SITE + '/discovery-library'
CONTACT = SITE + '/contact'


def video_id(url):
    u = urlsplit(url)
    if u.scheme != 'https' or u.username or u.password or u.port:
        raise ValueError('invalid source')
    host = u.hostname
    parts = u.path.strip('/').split('/')
    if host == 'youtu.be' and len(parts) == 1:
        key = parts[0]
    elif host in ('youtube.com', 'www.youtube.com', 'm.youtube.com'):
        if parts == ['watch']:
            keys = parse_qs(u.query, keep_blank_values=True).get('v', [])
            if len(keys) != 1:
                raise ValueError('ambiguous video')
            key = keys[0]
        elif len(parts) == 2 and parts[0] in ('embed', 'shorts', 'live'):
            key = parts[1]
        else:
            raise ValueError('not a video')
    else:
        raise ValueError('unrecognized publisher platform')
    if not re.fullmatch('[a-zA-Z0-9_-]{11}', key):
        raise ValueError('invalid video ID')
    return key


def check(snapshot):
    playlist = list(map(video_id, snapshot['playlist']))
    approved = list(map(video_id, snapshot['approved']))
    topics = snapshot['topics']
    linked = [video_id(t['video']) for t in topics]
    issues = []
    if not approved:
        issues.append('Missing approval evidence')
    for label, ids in [('playlist', playlist), ('approval', approved), ('topics', linked)]:
        for key, n in Counter(ids).items():
            if n > 1:
                issues.append(f'Duplicate {label} reference {key}')
    for label, left, right in [('not approved', playlist, approved),
                               ('missing from playlist', approved, playlist),
                               ('no topic', playlist, linked),
                               ('no playlist match', linked, playlist)]:
        for key in sorted(set(left) - set(right)):
            issues.append(f'{key} {label}')
    if set(approved) == set(playlist) and approved != playlist:
        issues.append('Check playlist order')
    titles = [' '.join(t['title'].casefold().split()) for t in topics]
    if not all(titles) or len(set(titles)) != len(titles):
        issues.append('Review missing or duplicate topic titles')
    copy = snapshot['description']
    links = set(re.findall(r'https?://[^\s<>]+', copy, re.I))
    allowed = {LIBRARY, CONTACT}
    for t, key in zip(topics, linked):
        page = t.get('page')
        if not page:
            issues.append(f'{key} pending public topic page')
            continue
        if not (page.startswith(LIBRARY + '?interview=') or page.startswith(LIBRARY + '?topic=') or page.startswith(LIBRARY + '/')):
            issues.append(f'{key} check Salus topic destination')
            continue
        allowed.add(page)
        if page not in links:
            issues.append(f'{key} missing return link')
    if CONTACT not in links or not any(link.startswith(LIBRARY) for link in links):
        issues.append('Missing Discovery or contact destination')
    if links - allowed:
        issues.append('Unrecognized destination in playlist copy')
    if re.search(r'\b(how to (build|implement|create)|do it yourself|DIY|free trial|book a demo)\b', copy, re.I):
        issues.append('Review tutorial or vendor language')
    return issues


if __name__ == '__main__':
    try:
        findings = check(json.load(sys.stdin))
    except (AttributeError, KeyError, TypeError, ValueError):
        sys.exit('Hold. Missing or invalid editorial evidence.')
    for issue in findings:
        print(issue)
    print('Manual content, access, accessibility, rights and live link checks still required.')
    sys.exit(int(bool(findings)))
