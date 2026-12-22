"""Time limits for administrator-managed member accounts. All instants are UTC."""
import hashlib
import json
import secrets
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field
from typing import Literal

ROLES = {'Contributor', 'Client Executive'}
DAY = 86400
DURATIONS = (60, 480, 1440, 10080, 43200)


class TermDecision(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    version: str = Field(pattern=r'^[0-9a-f]{64}$')
    kind: Literal['guest', 'personnel']
    minutes: int | None = None
    assignment_end: str = ''
    agreement_end: str = ''
    verified: bool = False
    # Opaque reference to the contact's confirmation. Never store correspondence.
    confirmation: str = Field(default='', max_length=64, pattern=r'^[A-Za-z0-9_-]*$')


def stamp():
    return int(datetime.now(timezone.utc).timestamp())


def assigned(conn, uid, tenant):
    return [row['id'] for row in conn.execute(
        "SELECT DISTINCT a.id FROM assessments a JOIN assessment_access m ON m.assessment_id=a.id "
        "WHERE m.user_id=? AND a.tenant_id=? ORDER BY a.id", (uid, tenant))]


def version(row, ids):
    fields = [row[k] for k in ('id', 'tenant_id', 'role', 'sensitivity_clearance', 'status',
                              'updated_at', 'access_term')]
    return hashlib.sha256(json.dumps([fields, ids], default=str).encode()).hexdigest()


def guest(minutes, tenant, role):
    if minutes not in DURATIONS:
        raise HTTPException(422, 'Choose a guest duration of at most 30 days.')
    start = stamp()
    return json.dumps(dict(kind='guest', start=start, end=start + minutes * 60,
                           tenant=tenant, role=role, change=secrets.token_hex(16)))


def end_of_day(text):
    try:
        d = datetime.strptime(text, '%Y-%m-%d').replace(tzinfo=timezone.utc)
        return int((d + timedelta(days=1)).timestamp())
    except (TypeError, ValueError, OverflowError):
        raise HTTPException(422, 'Enter valid assignment and agreement end dates.')


def decide(p, row, ids):
    if row['role'] not in ROLES:
        raise HTTPException(403, 'Only Protected Member roles use this review.')
    if not secrets.compare_digest(p.version, version(row, ids)):
        raise HTTPException(409, 'Account or assignments changed. Refresh and review again.')
    if p.kind == 'guest':
        if p.assignment_end or p.agreement_end or p.confirmation or p.verified:
            raise HTTPException(422, 'A guest needs only a fixed term.')
        return guest(p.minutes, row['tenant_id'], row['role'])
    if not ids or p.minutes is not None or not p.verified or len(p.confirmation) < 8:
        raise HTTPException(422, 'Confirm assigned work and the designated contact’s verification.')
    try:
        prior = json.loads(row['access_term'] or '{}')
    except (TypeError, ValueError):
        prior = {}
    if isinstance(prior, dict) and prior.get('confirmation') == p.confirmation:
        raise HTTPException(409, 'Use a fresh confirmation for this review.')
    start = stamp()
    assignment = end_of_day(p.assignment_end)
    agreement = end_of_day(p.agreement_end)
    if min(assignment, agreement) <= start:
        raise HTTPException(422, 'An assignment or agreement has already ended.')
    return json.dumps(dict(kind='personnel', start=start, tenant=row['tenant_id'], role=row['role'],
                           end=min(assignment, agreement, start + 90 * DAY), ids=ids,
                           assignment=assignment, agreement=agreement,
                           confirmation=p.confirmation, change=secrets.token_hex(16)))


def details(raw, tenant, role, ids):
    if raw == '':
        return {'state': 'Unreviewed'}
    try:
        d = json.loads(raw)
        if d.get('kind') == 'suspended':
            return {'state': 'Review required'}
        start, end = d['start'], d['end']
        now = stamp()
        if (d['role'] != role or d['tenant'] != tenant or role not in ROLES
                or type(start) is not int or type(end) is not int or not start <= now or end <= start):
            raise ValueError
        result = {'kind': d['kind'], 'expires': end}
        if d['kind'] == 'personnel':
            if (not ids or d['ids'] != ids or not d['confirmation']
                    or end != min(d['assignment'], d['agreement'], start + 90 * DAY)):
                raise ValueError
            result.update(assignment=d['assignment'], agreement=d['agreement'])
        elif d['kind'] != 'guest' or end - start not in [v * 60 for v in DURATIONS]:
            raise ValueError
        return dict(result, state='Expired' if now >= end else
                    'Due soon' if end - now <= 7 * DAY else 'Current')
    except (ValueError, KeyError, TypeError, AttributeError):
        return {'state': 'Review required'}


def allowed(conn, uid):
    row = conn.execute("SELECT tenant_id,role,status,access_term FROM users WHERE id=?", (uid,)).fetchone()
    if not row or row['status'] != 'Active':
        return False
    if row['access_term'] == '':
        # Existing untimed accounts and separate buyer accounts retain their prior controls.
        return True
    tenant = row['tenant_id']
    active = conn.execute("SELECT id FROM tenants WHERE id=? AND status='Active'", (tenant,)).fetchone()
    return bool(active and details(row['access_term'], tenant, row['role'],
                                   assigned(conn, uid, tenant))['state'] in ('Current', 'Due soon'))


def suspend(conn, uid):
    conn.execute("UPDATE users SET access_term=? WHERE id=? AND access_term<>''",
                 (json.dumps({'kind': 'suspended', 'change': secrets.token_hex(16)}), uid))
    conn.execute("DELETE FROM auth_sessions WHERE user_id=?", (uid,))
