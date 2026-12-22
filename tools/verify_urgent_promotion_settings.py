"""Compare the app and schedules around the isolated urgent receiver switch."""
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import time

from verify_discovery_promotion_settings import (
    APP,
    RESOURCE_GROUP,
    application_settings,
    fingerprint,
    read_azure,
    require,
    scheduled_settings,
)

FLAG = "SALUS_OBSERVATION_URGENT"

def normalized_application(app, active):
    current = copy.deepcopy(app)
    container, = current["properties"]["template"]["containers"]
    flags = [entry for entry in container["env"] if entry["name"] == FLAG]
    require(flags == ([{"name": FLAG, "value": "enabled"}] if active else []),
            "Urgent receiver flag mismatch.")
    if active:
        container["env"] = [entry for entry in container["env"] if entry["name"] != FLAG]
    return current

def read_state(image, active):
    app = read_azure("containerApps", APP)
    props = app["properties"]
    if props["provisioningState"] in {"Failed", "Canceled"}:
        raise ValueError("Application provisioning reached a failure state.")
    container, = props["template"]["containers"]
    if (container["image"] != image or props["provisioningState"] != "Succeeded"
            or not props.get("latestReadyRevisionName")
            or props["latestReadyRevisionName"] != props.get("latestRevisionName")):
        return None
    settings, scope = application_settings(normalized_application(app, active), image)
    identity, environment, policy, template = settings
    groups = {
        "app identity and environment": (identity, environment),
        "app policy": policy,
        "app template": template,
        **{f"scheduled job {key}": value for key, value
           in scheduled_settings(scope, os.environ["PREVIOUS_WORKER_IMAGE"]).items()},
    }
    return {name: fingerprint(value) for name, value in groups.items()}

def main(phase, image):
    require(phase in {"before", "after", "rollback"}, "Unsupported urgent release phase.")
    require(os.environ["AZURE_RESOURCE_GROUP"] == RESOURCE_GROUP, "Unexpected Azure resource group.")
    file = Path(os.environ["RUNNER_TEMP"]) / "v3304-urgent-scope.json"
    if phase == "before":
        result = read_state(image, False)
        require(result is not None, "The v3.299 application is not ready.")
        with file.open("x", encoding="ascii") as handle:
            json.dump(result, handle, sort_keys=True)
    else:
        baseline = json.loads(file.read_text(encoding="ascii"))
        for attempt in range(12):
            current = read_state(image, phase == "after")
            if current == baseline:
                break
            if attempt == 11:
                changed = sorted(k for k in baseline if not current or current.get(k) != baseline[k])
                raise ValueError("Scoped settings did not converge: " + ", ".join(changed))
            time.sleep(5)
    print("OBSERVATION_URGENT_SCOPED_CONFIGURATION_VERIFIED")

if __name__ == "__main__":
    try:
        main(*sys.argv[1:])
    except ValueError as failure:
        raise SystemExit(str(failure)) from None
    except (KeyError, OSError, TypeError, subprocess.SubprocessError):
        raise SystemExit("Unable to verify scoped urgent Observation settings.") from None
