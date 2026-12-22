"""Run in the isolated Linux test job after the OCR dependencies are installed."""
from io import BytesIO

import pytest
from pathlib import Path

from test_work_contacts import HEADERS, PATH, env, send


@pytest.mark.parametrize("fmt,mime", [("PNG", "image/png"), ("JPEG", "image/jpeg")])
def test_ocr_review_and_include(env, fmt, mime):
    client, _, _ = env
    stream = BytesIO((Path(__file__).parent / "synthetic_media" / ("contact." + fmt.lower())).read_bytes())
    result = client.post(PATH + "/scan", headers={**HEADERS, "Content-Type": mime},
                         content=stream.getvalue())
    assert result.status_code == 200
    fields = result.json()["fields"]
    assert fields["name"].upper() == "AVERY WEST"
    assert fields["email"].lower() == "avery@example.org"
    fields["source"] = "Photograph"
    assert not client.get(PATH).json()["cards"]
    assert send(client, fields=fields, confirmed=False).status_code == 400
    assert not client.get(PATH).json()["cards"]
    assert send(client, fields=fields, verified=True).is_success
    cards = client.get(PATH).json()["cards"]
    assert len(cards) == 1
    card = next(iter(cards.values()))
    assert card["fields"]["email"] == fields["email"]
    assert card["restricted"] and not card["publish"] and not card["share"]
