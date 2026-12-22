"""The approved page-2 footer is accepted without permitting page body text."""

import os
import subprocess
import sys
import textwrap


def test_page_two_footer_contract(tmp_path):
    env = os.environ.copy()
    env.update(
        SALUS_DB_PATH=str(tmp_path / "orders.db"),
        SALUS_LOCAL_STORAGE_DIR=str(tmp_path / "files"),
        SALUS_BACKUP_DIR=str(tmp_path / "backups"),
        SALUS_SEED_DEMO="0",
        SALUS_AUTH_MODE="session",
    )
    program = textwrap.dedent(
        """
        import hashlib, io, json, zipfile
        from fastapi import HTTPException
        from tools import fictional_pdf as canvas
        import app

        source_sha = 'a' * 64
        def evidence(footer):
            output = io.BytesIO()
            pdf = canvas.Canvas(output)
            pdf.drawString(60, 40, 'page 1 of 3')
            pdf.showPage()
            pdf.drawString(60, 40, footer)
            pdf.showPage()
            pdf.drawString(60, 40, 'page 3 of 3')
            pdf.save()
            rendered = output.getvalue()
            manifest = {
                'report_sha256': source_sha,
                'pdf_sha256': hashlib.sha256(rendered).hexdigest(),
                'renderer': 'ReportLab footer contract check',
                'pages': [{'page': n, 'checked_full_size': False, 'note': 'Test only.'}
                          for n in range(1, 4)],
                'native_word': 'Pending', 'accessibility': 'Pending',
                'parity': 'Pending', 'notes': 'Fictional footer contract.'
            }
            archive = io.BytesIO()
            with zipfile.ZipFile(archive, 'w') as output_zip:
                output_zip.writestr('manifest.json', json.dumps(manifest))
                output_zip.writestr('rendered.pdf', rendered)
            return archive.getvalue()

        for footer in ('Salus Confidential | page 2 of 3',
                       '| Salus Confidential | page 2 of 3'):
            app.inspect_package_qa_archive(evidence(footer), source_sha)
        try:
            app.inspect_package_qa_archive(
                evidence('Report body | Salus Confidential | page 2 of 3'), source_sha)
        except HTTPException as error:
            assert error.status_code == 422
        else:
            raise AssertionError('Page-2 body text was accepted')
        """
    )
    result = subprocess.run(
        [sys.executable, "-c", program], env=env,
        capture_output=True, text=True, timeout=120, check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
