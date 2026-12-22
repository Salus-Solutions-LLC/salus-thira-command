"""Verify actual reconstructed image code using a disposable prototype database."""
import hashlib
import json
import os
from pathlib import Path
import runpy
import tempfile

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    'salcapa_material_processing.py': '6bccdf4490beef77ca65a26a71c585088f1346fb2e63cbe9afd4b7808344187a',
    'application_learning_observer.py': 'b7e0f2e103399da4bd94d63ac81b74efcccfc40fd6c9ac0c79f40da7de7342d6',
}


def main():
    for name, expected in EXPECTED.items():
        actual = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        if actual != expected:
            raise RuntimeError('RECONSTRUCTED_LEARNING_SOURCE_MISMATCH: ' + name)
    with tempfile.TemporaryDirectory() as tmp:
        os.environ.update({
            'SALUS_ENV': 'development', 'SALUS_AUTH_MODE': 'prototype',
            'SALUS_DB_BACKEND': 'sqlite', 'SALUS_SECRET_BACKEND': 'env',
            'SALUS_SEED_DEMO': '1',
            'SALUS_DB_PATH': str(Path(tmp) / 'image-learning.db'),
            'SALUS_BACKUP_DIR': str(Path(tmp) / 'backups'),
            'SALUS_LOCAL_STORAGE_DIR': str(Path(tmp) / 'attachments'),
        })
        fixture = runpy.run_path(
            str(ROOT / 'tools/ci_salcapa_material_processing_smoke.py'),
            run_name='__main__')
        try:
            core = fixture['core']
            assert core.DB_BACKEND == 'sqlite' and core.AUTH_MODE == 'prototype'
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
        finally:
            fixture['WORKSPACE'].cleanup()
    print('SALCAPA_RECONSTRUCTED_IMAGE_LEARNING_PASS')


if __name__ == '__main__':
    main()
