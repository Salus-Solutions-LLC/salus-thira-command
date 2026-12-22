"""Read-only staff workspace. No external requests or client-supplied identity."""
import hmac
import json
import re
import os
from pathlib import Path

STAFF = frozenset(('Assessment Director', 'System Administrator'))
LEVELS = {'Standard': 1, 'Restricted': 2, 'Sensitive': 3, 'Highly Sensitive': 4}
REGISTER = Path(__file__).with_name('SALUS_OSINT_GLOBAL_ENDPOINT_REGISTER.md')


def _unique_fields(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError("Duplicate field")
    return data


def _project_chats(ctx, areas):
    """Resolve one complete, identity-bound set. Never reuse personal shortcuts."""
    from secret_provider import secret, SecretProviderError

    scope = f"{ctx['tenant_id']}_{ctx['user_id']}"
    key = f"SALUS_STAFF_CHAT_TEAM_{scope}"
    binding = os.getenv(f"SALUS_STAFF_CHAT_OWNER_{scope}", "")
    if (not re.fullmatch(r"[0-9a-f]{64}", binding)
            or os.getenv("SALUS_SECRET_BACKEND", "").strip().lower()
            not in ("azure", "azure_keyvault", "keyvault")
            or key in os.environ or key + "_KEYVAULT_NAME" in os.environ):
        return {}
    try:
        raw = secret(key)
        if not isinstance(raw, str) or len(raw) > 2048:
            return {}
        record = json.loads(raw, object_pairs_hook=_unique_fields)
    except (SecretProviderError, ValueError, RecursionError):
        return {}
    if not isinstance(record, dict) or record.keys() != {"binding", "project", "chats"}:
        return {}
    owner, project, chats = record["binding"], record["project"], record["chats"]
    if (not isinstance(owner, str) or not owner.isascii() or not hmac.compare_digest(owner, binding)
            or not isinstance(project, str) or not re.fullmatch(r"g-p-[0-9a-f]{32}", project)
            or not isinstance(chats, dict) or chats.keys() != set(areas)):
        return {}
    if any(not isinstance(v, str) or not re.fullmatch(
            r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", v) for v in chats.values()):
        return {}
    if len(set(chats.values())) != len(areas):
        return {}
    return {area: f"https://chatgpt.com/g/{project}/c/{chats[area]}" for area in areas}


def project_chat_assignment(ctx):
    """Preserve an existing project-only shortcut assignment after a staff promotion."""
    if ctx.get('role') == 'Program Owner':
        return True
    if ctx.get('role') != 'System Administrator' or ctx.get('clearance') != 'Highly Sensitive':
        return False
    scope = f"{ctx.get('tenant_id')}_{ctx.get('user_id')}"
    return f"SALUS_STAFF_CHAT_OWNER_{scope}" in os.environ


def chat_links(ctx, *, dashboard=False):
    # Resolve only after the active user and assignment have been checked.
    result = {}
    areas = ('ROLLOUT', 'OSINT', 'LIBRARY', 'ADVON')
    if dashboard:
        if os.getenv('SALUS_STAFF_CHAT_VAULT_ENABLED') != '1':
            return {}
        areas += ('WHITE_PAPERS', 'CRISIS_COMMUNICATIONS')
    if project_chat_assignment(ctx):
        return _project_chats(ctx, areas) if dashboard else {}
    for area in areas:
        key = f"SALUS_STAFF_CHAT_{ctx['tenant_id']}_{ctx['user_id']}_{area}"
        if os.getenv('SALUS_STAFF_CHAT_VAULT_ENABLED') == '1':
            if os.getenv('SALUS_SECRET_BACKEND', '').strip().lower() not in ('azure', 'azure_keyvault', 'keyvault'):
                continue
            # Do not resolve unapproved aliases or direct overrides in managed mode.
            if key in os.environ or key + '_KEYVAULT_NAME' in os.environ:
                continue
            from secret_provider import secret, SecretProviderError
            try:
                token = secret(key)
            except SecretProviderError:
                continue
        elif dashboard:
            continue
        else:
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
          AND u.sensitivity_clearance=? AND (CAST(? AS BIGINT) IS NULL OR a.id=?)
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


def source_families(library):
    """Normalize public source-family rows only. Exclude notes and provenance tables."""
    for line in library.splitlines():
        cells = [cell.strip() for cell in line.strip().strip('|').split('|')]
        if len(cells) == 4 and cells[0] == 'OSINT-010':
            # The energy row carries an extra site-level qualification.
            cells[2:] = [' '.join(cells[2:])]
        if len(cells) == 3 and re.fullmatch(r'OSINT-[0-9]{3}', cells[0]):
            yield '| ' + ' | '.join((cells[0], cells[1], 'OSINT Sources & Connectors', cells[2])) + ' |'


def search_public_sources(register, term, offset):
    endpoints = register.read_text(encoding='utf-8-sig')
    if register == REGISTER:
        library = REGISTER.with_name('SALUS_OSINT_SOURCES_LIBRARY.md').read_text(encoding='utf-8-sig')
        endpoints = '\n'.join(source_families(library)) + '\n' + endpoints
    return search_register(endpoints, term, offset)


def workspace(db, ctx, assessment_id, term, offset, log, register=REGISTER, *, search=False):
    items = assigned(db, ctx, assessment_id)
    payload = {'assignments': items}
    if assessment_id is not None:
        payload['chats'] = chat_links(ctx)
    if assessment_id is not None and search:
        payload['research'] = search_public_sources(register, term, offset)
    log(db, 'RESEARCH_VIEW', 'assessment', assessment_id,
        'register' if search and assessment_id is not None else 'assignments',
        ctx['username'], tenant_override=ctx['tenant_id'])
    db.commit()
    return payload
