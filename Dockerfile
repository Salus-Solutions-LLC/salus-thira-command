FROM docker.io/library/debian:bookworm-slim AS whisper-assets
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl && rm -rf /var/lib/apt/lists/*
RUN mkdir -p /opt/whisper/bin /opt/whisper/lib /opt/whisper/models /tmp/whisper && \
    curl --fail --location --retry 3 --output /tmp/whisper.tar.gz https://github.com/ggml-org/whisper.cpp/releases/download/b4938/whisper-bin-ubuntu-x64.tar.gz && \
    echo "f4cfc1f969a13805908fb72043ce7cc896eb42e0b8afbe841dc8e7298923b061  /tmp/whisper.tar.gz" | sha256sum --check --strict && \
    tar --extract --gzip --file /tmp/whisper.tar.gz --directory /tmp/whisper && \
    find /tmp/whisper -type f -name whisper-cli -exec install -m 0555 '{}' /opt/whisper/bin/whisper-cli \; && \
    test -x /opt/whisper/bin/whisper-cli && \
    find /tmp/whisper -name '*.so*' -exec cp -L '{}' /opt/whisper/bin/ \; && \
    curl --fail --location --retry 3 --output /opt/whisper/models/ggml-tiny.en.bin https://huggingface.co/ggerganov/whisper.cpp/resolve/5359861c739e955e79d9a303bcbc70fb988958b1/ggml-tiny.en.bin && \
    echo "921e4cf8686fdd993dcd081a5da5b6c365bfde1162e72b08d75ac75289920b1f  /opt/whisper/models/ggml-tiny.en.bin" | sha256sum --check --strict && \
    BINARY_SHA="$(sha256sum /opt/whisper/bin/whisper-cli | cut -d ' ' -f 1)" && \
    printf '{"release":"b4938","archive_sha256":"f4cfc1f969a13805908fb72043ce7cc896eb42e0b8afbe841dc8e7298923b061","binary_sha256":"%s","model":"tiny.en","model_sha256":"921e4cf8686fdd993dcd081a5da5b6c365bfde1162e72b08d75ac75289920b1f"}\n' "$BINARY_SHA" > /opt/whisper/manifest.json && \
    chmod -R a-w /opt/whisper

FROM docker.io/library/debian:bookworm-slim AS writer-assets
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl && \
    curl --proto '=https' --proto-redir '=https' --fail --location --retry 3 -o /tmp/office.tgz https://download.documentfoundation.org/libreoffice/stable/26.8.4/deb/x86_64/LibreOffice_26.8.4_Linux_x86-64_deb.tar.gz && \
    echo '85f94dd96f82406b84270e3818666ef3a906a5963105fcf4c8e7724d3e6bff75  /tmp/office.tgz' | sha256sum --check --strict && \
    mkdir /tmp/office && tar xzf /tmp/office.tgz -C /tmp/office --strip-components=1 && \
    for deb in /tmp/office/DEBS/*.deb; do dpkg-deb -x "$deb" /tmp/office-root || exit 1; done && \
    test -x /tmp/office-root/opt/libreoffice26.8/program/soffice

FROM docker.io/library/python:3.12-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
ENV LD_LIBRARY_PATH=/opt/whisper/bin
WORKDIR /app
COPY --from=writer-assets /tmp/office-root/opt/libreoffice26.8 /opt/libreoffice26.8
COPY requirements.txt ./
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg=7:5.1.9-0+deb12u1 tesseract-ocr=5.3.0-2 tesseract-ocr-eng=1:4.1.0-2 poppler-utils fonts-dejavu-core libxinerama1 libxrender1 libxext6 libxslt1.1 libsm6 libdbus-1-3 libcups2 libnss3 libxrandr2 libcairo2 libglu1-mesa && rm -rf /var/lib/apt/lists/*
RUN mkdir -p /opt/salcapa-pdf-render && \
    install -m 0555 /usr/bin/pdftoppm /opt/salcapa-pdf-render/pdftoppm && \
    RENDERER_SHA="$(sha256sum /opt/salcapa-pdf-render/pdftoppm | cut -d ' ' -f 1)" && \
    CONFIG_SHA="$(printf '%s' 'dpi=150;color=RGB;format=PNG;cropbox=true;pages=12;network=false' | sha256sum | cut -d ' ' -f 1)" && \
    printf '{"profile_key":"PDR-LOCAL-CPU-V1","name":"SalCAPA bounded local PDF page renderer","status":"Active","executable_path":"/opt/salcapa-pdf-render/pdftoppm","executable_sha256":"%s","renderer_version":"Debian bookworm poppler-utils","renderer_provenance":"Debian package installed in the governed production image","renderer_license":"GPL-2.0-or-later","configuration_sha256":"%s","approved_purposes":["scanned page","handwriting","layout","visible text"],"dpi":150,"color_mode":"RGB","output_format":"PNG","max_pages":12,"max_pixels_per_page":40000000,"max_total_pixels":120000000,"max_output_bytes_per_page":67108864,"max_total_output_bytes":134217728,"timeout_seconds":30,"known_limitations":"Compare rendered pages with the original PDF; rendering does not establish source truth.","external_processing":false,"no_network":true}\n' "$RENDERER_SHA" "$CONFIG_SHA" > /opt/salcapa-pdf-render/active-profile.json && \
    chmod -R a-w /opt/salcapa-pdf-render
RUN ln -s /opt/libreoffice26.8/program/soffice /usr/bin/soffice && soffice --version | grep -F 'LibreOffice 26.8.4.'
RUN pip install --no-cache-dir -r requirements.txt && pip check
RUN python -c "import importlib.util as u, pyvips as v, exifread; assert not u.find_spec('PIL') and not u.find_spec('reportlab'); assert tuple(v.version(i) for i in range(3)) == (8,18,8); assert v.Image.text('Salus').width > 0"
RUN useradd --create-home --uid 10001 salus
COPY --from=whisper-assets /opt/whisper /opt/whisper
COPY . .
RUN test -f "/app/Protection Advisor Report Template.docx"
RUN python tools/reconstruct_v343_source.py && python tools/verify_v343_source.py
RUN python tools/reconstruct_salops_preparedness.py
RUN python tools/reconstruct_personnel_assessment.py
RUN python tools/reconstruct_salintel_relationships.py
RUN python tools/reconstruct_salintel_research.py
RUN python tools/reconstruct_salintel_handoffs.py
RUN python tools/reconstruct_facility_assessment.py
RUN python tools/reconstruct_salintel_monitoring.py
RUN python tools/reconstruct_salcapa_assurance.py
RUN python tools/reconstruct_salcapa_contextual_guidance.py
RUN python tools/reconstruct_salcapa_human_first_communications.py
RUN python tools/reconstruct_salops_plan_assembly.py
RUN python tools/reconstruct_salcapa_commercial.py
RUN python tools/reconstruct_salcapa_contextual_intake.py
RUN python tools/reconstruct_salcapa_material_processing.py
RUN python tools/reconstruct_salcapa_office_processing.py
RUN python tools/reconstruct_salcapa_pdf_processing.py
RUN python tools/reconstruct_salcapa_image_ocr_processing.py
RUN python -c "import inspect, salcapa_audio_video_processing as media; assert 'worker_timeout_seconds' in inspect.signature(media._decode_media).parameters"
RUN python tools/reconstruct_salcapa_visual_geospatial.py
RUN python tools/reconstruct_salcapa_facility_imagery.py
RUN python tools/reconstruct_salcapa_facility_review_profiles.py
RUN python tools/reconstruct_salcapa_facility_review_profiles_ui.py
RUN python tools/reconstruct_salcapa_visual_object_processing.py
RUN python tools/reconstruct_salcapa_handwriting_ocr_processing.py
RUN python tools/reconstruct_salcapa_pdf_page_rendering.py
RUN python tools/reconstruct_salcapa_demo_fixtures.py
RUN python tools/reconstruct_salcapa_demo_evaluator.py
RUN python tools/ci_application_learning_image_smoke.py
RUN python -m py_compile salcapa_runtime.py salcapa_m365_intake.py salcapa_m365_material_ingestion.py salcapa_m365_source_change.py salintel_material_index.py salthira_material_evidence_routing.py salcapa_demo_fixtures.py salcapa_demo_evaluator.py salcapa_commercial.py salcapa_contextual_intake.py salcapa_material_processing.py salcapa_office_processing.py salcapa_pdf_processing.py salcapa_pdf_page_rendering.py salcapa_image_ocr_processing.py salcapa_audio_video_processing.py salcapa_facility_imagery.py salcapa_facility_review_profiles.py salcapa_visual_object_processing.py salcapa_handwriting_ocr_processing.py tools/salcapa_pdf_worker.py tools/salcapa_pdf_render_worker.py tools/salcapa_image_ocr_worker.py tools/salcapa_audio_video_worker.py tools/salcapa_visual_object_worker.py tools/salcapa_handwriting_ocr_worker.py salops_preparedness.py salops_plan_assembly.py personnel_assessment.py facility_assessment.py salintel_relationships.py salintel_research.py salintel_handoffs.py salintel_monitoring.py salcapa_assurance.py tools/ci_m365_governed_intake_smoke.py tools/ci_m365_material_ingestion_smoke.py tools/ci_m365_extraction_lineage_smoke.py tools/ci_m365_source_change_reprocessing_smoke.py tools/ci_m365_multiformat_ingestion_acceptance.py tools/ci_salintel_material_index_smoke.py tools/ci_salthira_material_evidence_routing_smoke.py tools/ci_salcapa_demo_fixtures_smoke.py tools/ci_salcapa_demo_evaluator_smoke.py tools/ci_salcapa_commercial_smoke.py tools/ci_salcapa_contextual_intake_smoke.py tools/ci_salcapa_material_processing_smoke.py tools/ci_salcapa_office_processing_smoke.py tools/ci_salcapa_pdf_processing_smoke.py tools/ci_salcapa_pdf_page_rendering_smoke.py tools/ci_salcapa_image_ocr_processing_smoke.py tools/ci_salcapa_audio_video_processing_smoke.py tools/ci_salcapa_facility_imagery_smoke.py tools/ci_salcapa_facility_imagery_ui_smoke.py tools/ci_salcapa_facility_review_profiles_smoke.py tools/ci_salcapa_facility_review_profiles_ui_smoke.py tools/ci_salcapa_visual_object_processing_smoke.py tools/ci_salcapa_handwriting_ocr_processing_smoke.py tools/ci_salops_preparedness_smoke.py tools/ci_salops_plan_assembly_smoke.py tools/ci_salops_plan_assembly_ui_smoke.py tools/ci_personnel_assessment_smoke.py tools/ci_facility_assessment_smoke.py tools/ci_facility_assessment_ui_smoke.py tools/ci_salintel_relationships_smoke.py tools/ci_salintel_research_smoke.py tools/ci_salintel_handoffs_smoke.py tools/ci_salintel_monitoring_smoke.py tools/ci_salcapa_assurance_smoke.py tools/ci_salcapa_assurance_ui_smoke.py tools/ci_salcapa_contextual_guidance_smoke.py tools/ci_salcapa_human_first_communications_smoke.py
RUN mkdir -p /app/attachments /app/backups /app/data && chown -R salus:salus /app
RUN python tools/ci_salcapa_office_processing_smoke.py
USER salus
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health/ready', timeout=3)"
CMD ["uvicorn","salcapa_runtime:app","--host","0.0.0.0","--port","8000","--proxy-headers"]
