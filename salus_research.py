"""Read-only staff workspace. No external requests or client-supplied identity."""
import re
import os
from pathlib import Path

STAFF = frozenset(('Assessment Director', 'System Administrator'))
LEVELS = {'Standard': 1, 'Restricted': 2, 'Sensitive': 3, 'Highly Sensitive': 4}
REGISTER = Path(__file__).with_name('SALUS_OSINT_GLOBAL_ENDPOINT_REGISTER.md')


def chat_links(ctx):
    # Resolve only after the active user and assignment have been checked.
    result = {}
    for area in ('ROLLOUT', 'OSINT', 'LIBRARY', 'ADVON'):
        key = f"SALUS_STAFF_CHAT_{ctx['tenant_id']}_{ctx['user_id']}_{area}"
        token = os.environ.get(key, '')
        if re.fullmatch(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}', token):
            prefix = 'https://chatgpt.com/c/' if area == 'ADVON' else 'codex://threads/'
            result[area] = prefix + token
    return result


def assigned(db, ctx, assessment_id=None):
    if (ctx.get('auth_mode') not in ('session', 'oidc') or
            ctx.get('role') not in STAFF or not ctx.get('user_id') or
            not ctx.get('tenant_id') or ctx.get('clearance') not in LEVELS):
        raise PermissionError
    rows = db.execute("""
        SELECT DISTINCT a.id,a.name,a.status,a.target_completion,a.classification
        FROM users u JOIN assessment_access m ON m.user_id=u.id
        JOIN assessments a ON a.id=m.assessment_id AND a.tenant_id=u.tenant_id
        WHERE u.id=? AND u.tenant_id=? AND u.status='Active' AND u.role=?
          AND u.sensitivity_clearance=? AND (? IS NULL OR a.id=?)
        ORDER BY a.target_completion,a.id
    """, (ctx['user_id'], ctx['tenant_id'], ctx['role'], ctx['clearance'],
          assessment_id, assessment_id))
    items = [dict(r) for r in rows if LEVELS.get(r['classification'], 99)
             <= LEVELS[ctx['clearance']]]
    if not items:
        raise PermissionError
    return items


def search_register(markdown, term, offset=0):
    terms = term.casefold().split()
    hits = []
    for line in markdown.splitlines():
        cells = [s.strip() for s in line.strip().strip('|').split('|')]
        if len(cells) != 4 or not re.fullmatch(r'[A-Z][A-Z0-9_-]*-[A-Z0-9]+', cells[0]):
            continue
        plain = [re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', c) for c in cells]
        if all(word in ' '.join(plain).casefold() for word in terms):
            hits.append(dict(zip(('id', 'source', 'reach', 'use'), plain)))
    return {'total': len(hits), 'items': hits[offset:offset+20]}


def workspace(db, ctx, assessment_id, term, offset, log, register=REGISTER, *, search=False):
    items = assigned(db, ctx, assessment_id)
    payload = {'assignments': items}
    if assessment_id is not None:
        payload['chats'] = chat_links(ctx)
    if assessment_id is not None and search:
        payload['research'] = search_register(register.read_text(encoding='utf-8-sig'), term, offset)
    log(db, 'RESEARCH_VIEW', 'assessment', assessment_id,
        'register' if search and assessment_id is not None else 'assignments',
        ctx['username'], tenant_override=ctx['tenant_id'])
    db.commit()
    return payload
