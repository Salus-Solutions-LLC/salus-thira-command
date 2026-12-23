"""Production readiness must not pass when upload scanning is unavailable."""

import os
import subprocess
import sys
import textwrap


def test_production_readiness_rejects_unaccepted_package_scanner(tmp_path):
    env = os.environ.copy()
    env.update({
        'SALUS_DB_PATH': str(tmp_path / 'candidate.db'),
        'SALUS_LOCAL_STORAGE_DIR': str(tmp_path / 'attachments'),
        'SALUS_BACKUP_DIR': str(tmp_path / 'backups'),
        'SALUS_SEED_DEMO': '0',
        'SALUS_AUTH_MODE': 'prototype',
        'PYTHONPATH': os.pathsep.join(filter(None, (os.getcwd(), env.get('PYTHONPATH', '')))),
    })
    program = textwrap.dedent('''
        # Limit schema initialization flushes to the disposable test database.
        # Keep full durability and run the real app initialization and scanner checks.
        import faulthandler
        import os
        import sqlite3
        from contextlib import closing
        faulthandler.dump_traceback_later(35)
        with closing(sqlite3.connect(os.environ['SALUS_DB_PATH'])) as db:
            assert db.execute('PRAGMA journal_mode=WAL').fetchone()[0] == 'wal'
            import app
        import security_controls

        app.ENVIRONMENT = 'production'
        app.AV_REQUIRED = True
        app.PACKAGE_COMMERCIAL_WORKFLOW_ENABLED = True
        security_controls.AV_MODE = 'clamav'
        security_controls.CLAMSCAN_PATH = '/missing/salus-clamscan'
        app.scanner_configuration = security_controls.scanner_configuration
        result = app.production_readiness()
        assert result['package_scanner'] == {'mode': 'clamav', 'configured': False}
        assert result['ready'] is False
        assert any('governed package scanner release' in issue for issue in result['issues'])

        security_controls.AV_MODE = 'off'
        result = app.production_readiness()
        assert result['package_scanner'] == {'mode': 'off', 'configured': False}
        assert result['ready'] is False

        app.PACKAGE_COMMERCIAL_WORKFLOW_ENABLED = False
        result = app.production_readiness()
        assert not any('governed package scanner release' in issue for issue in result['issues'])
        faulthandler.cancel_dump_traceback_later()
    ''')
    child = tmp_path / 'scanner_gate.py'
    child.write_text(program, encoding='utf-8')
    try:
        result = subprocess.run([sys.executable, str(child)], env=env, text=True,
                                capture_output=True, timeout=45)
    except subprocess.TimeoutExpired as exc:
        diagnostic = (exc.stderr or b'').decode('utf-8', errors='replace')
        raise AssertionError('Scanner readiness timed out after 45 seconds: ' + diagnostic) from exc
    assert result.returncode == 0, result.stdout + result.stderr
