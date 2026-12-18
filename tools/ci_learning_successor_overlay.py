"""Check the exact two-file learning overlay against the frozen successor source.

This is a local prototype/SQLite application exercise on a disposable CI runner.
It neither creates a release nor verifies Entra, an image or any live service.
"""
import hashlib
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
BASE = '9c88557e53660856383cb032a2e581dcffd53397'
ORIGINAL_BLOB = '89137e341c19e01918e0d6a8a9bde97fe418f448'
OVERLAY = {
    'salcapa_material_processing.py': '6bccdf4490beef77ca65a26a71c585088f1346fb2e63cbe9afd4b7808344187a',
    'application_learning_observer.py': 'b7e0f2e103399da4bd94d63ac81b74efcccfc40fd6c9ac0c79f40da7de7342d6',
}


def main():
    target = (ROOT / 'successor-fixture').resolve()
    if target.parent != ROOT or not target.is_dir():
        raise RuntimeError('ISOLATED_SUCCESSOR_CHECKOUT_REQUIRED')
    identity = subprocess.check_output(
        ['git', '-C', str(target), 'rev-parse', 'HEAD'], text=True).strip()
    if identity != BASE:
        raise RuntimeError('SUCCESSOR_BASE_MISMATCH')
    original = (target / 'salcapa_material_processing.py').read_bytes()
    blob = hashlib.sha1(b'blob ' + str(len(original)).encode() + b'\0' + original).hexdigest()
    if blob != ORIGINAL_BLOB or (target / 'application_learning_observer.py').exists():
        raise RuntimeError('SUCCESSOR_OVERLAY_PRESTATE_MISMATCH')
    for name, expected in OVERLAY.items():
        data = (ROOT / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != expected:
            raise RuntimeError('EXACT_OVERLAY_HASH_REQUIRED')
        shutil.copyfile(ROOT / name, target / name)
    os.environ.update({
        'SALUS_ENV': 'development', 'SALUS_AUTH_MODE': 'prototype',
        'SALUS_DB_BACKEND': 'sqlite', 'SALUS_SECRET_BACKEND': 'env',
        'SALUS_SEED_DEMO': '1',
    })
    fixture = runpy.run_path(
        str(target / 'tools/ci_salcapa_material_processing_smoke.py'), run_name='__main__')
    core = fixture['core']
    if core.DB_BACKEND != 'sqlite' or core.AUTH_MODE != 'prototype':
        raise RuntimeError('PROTOTYPE_FIXTURE_REQUIRED')
    conn = core.db()
    try:
        sources = conn.execute(
            "SELECT * FROM audit_log WHERE action='MATERIAL_DERIVATIVE_REVIEWED'").fetchall()
        observations = conn.execute(
            "SELECT * FROM audit_log WHERE action='LEARNING_OBSERVATION'").fetchall()
        assert len(sources) == len(observations) == 1
        source, observation = sources[0], observations[0]
        assert source['tenant_id'] == observation['tenant_id']
        assert source['user_name'] == observation['user_name']
        assert observation['entity_type'] == 'source_audit'
        assert observation['entity_id'] == source['id']
        detail = json.loads(observation['detail'])
        assert detail['source_audit_id'] == source['id']
        assert detail['state'] == 'candidate_observation'
        assert detail['qualified_lesson'] is False
        assert detail['source_promoted'] is False
        assert detail['automatic_reuse_allowed'] is False
        assert 'reason' not in detail and 'content_text' not in detail
    finally:
        conn.close()
        fixture['WORKSPACE'].cleanup()
    # The frozen identity remains unchanged; only a disposable working overlay exists.
    assert subprocess.check_output(
        ['git', '-C', str(target), 'rev-parse', 'HEAD'], text=True).strip() == BASE
    print(json.dumps({
        'result': 'PASS', 'base_commit': BASE, 'overlay_sha256': OVERLAY,
        'review_events': 1, 'matching_candidate_observations': 1,
        'identity_boundary': 'actual application prototype policy; synthetic identities',
        'database': 'disposable SQLite', 'image_published': False,
        'live_verified': False, 'release_created': False,
    }, sort_keys=True))


if __name__ == '__main__':
    main()
