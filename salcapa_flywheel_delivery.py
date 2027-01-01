"""Delivery boundary. Resolve operator credentials and approved media outside the browser."""
from hashlib import sha256
import json
import re
from urllib.parse import urlsplit

import httpx


class Unconfirmed(Exception):
    """Reconcile the previous attempt before sending anything else."""


def check(condition):
    if not condition:
        raise Unconfirmed("Check destination and receipt.")


def youtube(client, details, media, authorize):
    """Single attempt using an organization-specific authenticated HTTP client."""
    check(isinstance(media, bytes) and media and sha256(media).hexdigest() == details["sha256"])
    api = "https://www.googleapis.com"
    authorize()
    response = client.get(api + "/youtube/v3/channels", params={"mine": "true", "part": "id"})
    response.raise_for_status()
    channel = details["channel"]
    check([i["id"] for i in response.json()["items"]] == [channel])
    metadata = {
        "snippet": {"title": details["title"], "description": details["description"]},
        "status": {"privacyStatus": details["privacy"], "selfDeclaredMadeForKids": details["madeForKids"],
                   "containsSyntheticMedia": details["synthetic"]},
    }
    authorize()
    session = client.post(api + "/upload/youtube/v3/videos",
                          params={"uploadType": "resumable", "part": "snippet,status",
                                  "notifySubscribers": "false"},
                          headers={"X-Upload-Content-Length": str(len(media)),
                                   "X-Upload-Content-Type": "video/mp4"}, json=metadata)
    session.raise_for_status()
    location = session.headers["Location"]
    target = urlsplit(location)
    check(target.scheme == "https" and target.netloc in {"www.googleapis.com","youtube.googleapis.com"}
          and target.path == "/upload/youtube/v3/videos" and not target.fragment)
    authorize()
    uploaded = client.put(location, content=media, headers={"Content-Type":"video/mp4"})
    uploaded.raise_for_status()
    video = uploaded.json()["id"]
    check(re.fullmatch(r"[A-Za-z0-9_-]{11}", video))
    return video


def verify_video(client, details, video):
    response = client.get("https://www.googleapis.com/youtube/v3/videos",
                          params={"part":"snippet,status", "id":video})
    response.raise_for_status()
    items = response.json()["items"]
    check(len(items) == 1 and items[0]["id"] == video)
    info, status = items[0]["snippet"], items[0]["status"]
    check(info["channelId"] == details["channel"] and info["title"] == details["title"]
          and info["description"] == details["description"]
          and status["privacyStatus"] == details["privacy"]
          and status["uploadStatus"] == "processed")
    return "https://www.youtube.com/watch?v=" + video


def deliver(conn, tenant, scope, authorize, publish_library, verify_library, video_source=None, post_board=None, verify_board=None):
    """Claim once. The protected runner must recheck the assignment, current revision and destination."""
    from salcapa_flywheel import digest
    row = conn.execute("SELECT * FROM discovery_work WHERE tenant_id=? AND scope=?",
                       (tenant, scope)).fetchone()
    check(row and row["state"] == "queued" and row["reviewer"] and row["content"])
    bound = json.loads(scope)
    plan = json.loads(row["route"])
    version = row["fingerprint"]
    check(bound[0] == tenant and bound[6] == "step" and ("library" in plan or "discussion" in plan))
    check(version == digest([scope, row["content"], plan]))
    if bound[5] == "board" or "discussion" in plan:
        check(bound[5] == "board" and set(plan) == {"discussion"} and callable(post_board) and callable(verify_board))
    else:
        check(callable(publish_library) and callable(verify_library))
    if "youtube" in plan:
        check(callable(video_source))

    def fresh():
        check(authorize(bound, row["reviewer"], plan, version) is True)

    fresh()
    claim = conn.execute("""UPDATE discovery_work SET state='sending'
        WHERE tenant_id=? AND scope=? AND state='queued' AND fingerprint=?""",
                         (tenant, scope, version))
    check(claim.rowcount == 1)
    conn.commit()
    receipt = {}

    def save(state):
        updated = conn.execute("""UPDATE discovery_work SET state=?,receipt=?
            WHERE tenant_id=? AND scope=? AND state='sending' AND fingerprint=?""",
                               (state, json.dumps(receipt), tenant, scope, version))
        check(updated.rowcount == 1)
        conn.commit()

    try:
        if "youtube" in plan:
            fresh()
            token, media = video_source(bound, plan["youtube"]["sha256"])
            with httpx.Client(headers={"Authorization":"Bearer " + token}, follow_redirects=False,
                              trust_env=False, timeout=90) as client:
                video = youtube(client, plan["youtube"], media, fresh)
                receipt["video_id"] = video
                save("sending")
                receipt["youtube"] = verify_video(client, plan["youtube"], video)
                save("sending")
        fresh()
        if "discussion" in plan:
            post_id = post_board(bound, row["content"], version)
            check(verify_board(bound, post_id, version, row["content"]) is True)
            receipt["discussion"] = post_id
            save("published")
            return
        url = publish_library(bound, row["content"], receipt.get("youtube"), version)
        check(urlsplit(url).scheme == "https" and urlsplit(url).netloc == "www.salus.solutions"
              and urlsplit(url).path == "/discoverylibrary-old")
        check(verify_library(bound, url, version, row["content"], receipt.get("youtube")) is True)
        receipt["library"] = url
        save("published")
    except Exception:
        save("uncertain")
        raise Unconfirmed("Delivery requires reconciliation. Do not repeat the upload.") from None
