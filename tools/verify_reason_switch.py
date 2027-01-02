"""One application-only switch with the existing board reviewer and all four schedules."""
import copy
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

import board_review_enable as review
import verify_practice_switch as practice
import verify_faa_switch as previous
from board_queue_read import APP, RESOURCE_GROUP, assert_ok, read_azure
from verify_discovery_promotion_settings import fingerprint

SOURCE = "b41f0f3211a85aacf79b1b5f2726fbbd53434c24"
ROLLBACK = "30ad75c4d0b3430a1050c7b5f99fc10d270db684"
BASE = practice.IMAGE
IMAGE = previous.REGISTRY + "7c3c04f42ef02321168251f5cf9b132f9f6471f1f8cf06e81214f8f511e22078"
PRIOR = APP + "--practice31650855550262"
MARK = "reason318"
TRIAGE_SOURCE = "ccf5c0473a386b36f73229dae102f457f923a275"
MAP_SOURCE = "bead50c33831b519dc39db1f23c1440207c936d8"
SHORTCUT_SOURCE = "1eef2e0b28dd0918bc88b35b5d4d1cd31af9e899"
LOCATION_SOURCE = "5330a221b2f6d1553079c2323591e04e9b9619c3"
WORKFLOW_SOURCE = "4617ebb4a364682fceed858e5321b50a10028d4c"
LANDING_SOURCE = "86cf16ab179a3cb481e5ebfce6aecf8a251332f6"
CONNECTED_SOURCE = "a94c1126fd4f59e45355363156d2a6dbe704799d"
TIMING_SOURCE = "05fcc8cbc77842933b4a5a5b4ec7f3c77fe12a15"
GRAPHICS_SOURCE = "0eca5abed3ec13da24afe01a8c2b759b7cedb407"
RETURN_SOURCE = "f1f10889671081ce8bd6f6f09975030179a343ef"
RESULT_SOURCE = "1077a56440ed6c4ef87dd9d6428c11c190ec0f90"
RECOVERY_SOURCE = "eec63297bc2f2f91668d1608cbd2cf98c0508a6d"
LIBRARY_SOURCE = "609f9b3849ef6223371f44e9a0c136f7a12a6ce6"
SCOPE_SOURCE = "9c8fc9bc39201886711383ca99b8d201771be4e2"
ENTRY_SOURCE = "bd41e13f2e03b73909737afe22146340ff9f1a09"
MENU_SOURCE = "40d23f70ad0d86d4345a1a07b9bcc248e5aa8f9f"
REQUEST_SOURCE = "f3d569e9736ba8f03cb1fd3e8bff0a0ff0daf5c0"
FLYWHEEL_SOURCE = "178a17488e326904530bfaefcbfcda4ebf70631d"
RESEARCH_SOURCE = "f1f8498e83f3087a6ea86bf21bb6dfc78cccba6e"
CALENDAR_SOURCE = "abb1129c48f22d018771bb44fc7d59f84a0ce62f"
CALENDAR_SWITCH = os.environ.get("SOURCE_COMMIT") == CALENDAR_SOURCE
RESEARCH_SWITCH = CALENDAR_SWITCH or os.environ.get("SOURCE_COMMIT") == RESEARCH_SOURCE
FLYWHEEL_SWITCH = RESEARCH_SWITCH or os.environ.get("SOURCE_COMMIT") == FLYWHEEL_SOURCE
REQUEST_SWITCH = FLYWHEEL_SWITCH or os.environ.get("SOURCE_COMMIT") == REQUEST_SOURCE
MENU_SWITCH = REQUEST_SWITCH or os.environ.get("SOURCE_COMMIT") == MENU_SOURCE
ENTRY_SWITCH = MENU_SWITCH or os.environ.get("SOURCE_COMMIT") == ENTRY_SOURCE
SCOPE_SWITCH = ENTRY_SWITCH or os.environ.get("SOURCE_COMMIT") == SCOPE_SOURCE
LIBRARY_SWITCH = SCOPE_SWITCH or os.environ.get("SOURCE_COMMIT") == LIBRARY_SOURCE
RECOVERY_SWITCH = LIBRARY_SWITCH or os.environ.get("SOURCE_COMMIT") == RECOVERY_SOURCE
RESULT_SWITCH = RECOVERY_SWITCH or os.environ.get("SOURCE_COMMIT") == RESULT_SOURCE
RETURN_SWITCH = RESULT_SWITCH or os.environ.get("SOURCE_COMMIT") == RETURN_SOURCE
GRAPHICS_SWITCH = RETURN_SWITCH or os.environ.get("SOURCE_COMMIT") == GRAPHICS_SOURCE
TIMING_SWITCH = GRAPHICS_SWITCH or os.environ.get("SOURCE_COMMIT") == TIMING_SOURCE
CONNECTED_SWITCH = TIMING_SWITCH or os.environ.get("SOURCE_COMMIT") == CONNECTED_SOURCE
LANDING_SWITCH = CONNECTED_SWITCH or os.environ.get("SOURCE_COMMIT") == LANDING_SOURCE
WORKFLOW_SWITCH = LANDING_SWITCH or os.environ.get("SOURCE_COMMIT") == WORKFLOW_SOURCE
LOCATION_SWITCH = WORKFLOW_SWITCH or os.environ.get("SOURCE_COMMIT") == LOCATION_SOURCE
SHORTCUT_SWITCH = LOCATION_SWITCH or os.environ.get("SOURCE_COMMIT") == SHORTCUT_SOURCE
MAP_SWITCH = SHORTCUT_SWITCH or os.environ.get("SOURCE_COMMIT") == MAP_SOURCE
TRIAGE_SWITCH = MAP_SWITCH or os.environ.get("SOURCE_COMMIT") == TRIAGE_SOURCE
if TRIAGE_SWITCH:
    ROLLBACK, SOURCE = SOURCE, TRIAGE_SOURCE
    BASE = IMAGE
    IMAGE = previous.REGISTRY + "f3a4c1dc4677778a183e5874538a3a52168b571e924c9d0b55ff02406bea075a"
    PRIOR = APP + "--reason31850877713621"
    MARK = "triage323"


if MAP_SWITCH:
    ROLLBACK, SOURCE = SOURCE, MAP_SOURCE
    BASE = IMAGE
    IMAGE = previous.REGISTRY + "516385b0df17869cfba17f9ddd0e5727a97bb942c5aefebcc0dff541663f2f18"
    PRIOR = APP + "--triage32351225711192"
    MARK = "map324"


if SHORTCUT_SWITCH:
    ROLLBACK, SOURCE = SOURCE, SHORTCUT_SOURCE
    BASE = IMAGE
    practice.access.analyst.ACTIVE_FEED_IMAGE = BASE
    IMAGE = previous.REGISTRY + "bb0cc8f729dfc2443da5399efba31407fe9bcd9fdb9c3579f1913a10103541ee"
    PRIOR = APP + "--map32452029098804"
    MARK = "shortcut325"


if LOCATION_SWITCH:
    ROLLBACK, SOURCE = SOURCE, LOCATION_SOURCE
    BASE = IMAGE
    IMAGE = previous.REGISTRY + "1deb008e65666447f0d4933eb2bbb9e5039ed19d358d785c64d22e7a0baad2d3"
    PRIOR = APP + "--shortcut32552049431609"
    MARK = "location326"


if WORKFLOW_SWITCH:
    ROLLBACK, SOURCE = SOURCE, WORKFLOW_SOURCE
    BASE = IMAGE
    practice.access.analyst.ACTIVE_FEED_IMAGE = BASE
    IMAGE = previous.REGISTRY + "af2d6c540c72cc0dceb8386dc9eb3fe451ddf3578ba526154ab0e345a9cf1728"
    PRIOR = APP + "--location32652125838430"
    MARK = "workflow327"


if LANDING_SWITCH:
    ROLLBACK, SOURCE = SOURCE, LANDING_SOURCE
    BASE = IMAGE
    IMAGE = previous.REGISTRY + "2e7e6c7198daf15c0b26e8030883bec7682417f1943ea4a201a3fe13c4af41eb"
    PRIOR = APP + "--0000272"
    MARK = "landing328"


if CONNECTED_SWITCH:
    ROLLBACK, SOURCE = SOURCE, CONNECTED_SOURCE
    BASE = IMAGE
    IMAGE = previous.REGISTRY + "ce8e363eb78474a5c9f79616cc7e204ef83e2f21c03914af757377030b3d0114"
    PRIOR = APP + "--landing32852170885055"
    MARK = "review330"


if TIMING_SWITCH:
    ROLLBACK, SOURCE = SOURCE, TIMING_SOURCE
    BASE = IMAGE
    IMAGE = previous.REGISTRY + "0f30f16c95ca5566127211a0c8db90f63a268fea515dc156bcbc1a344a3d6239"
    PRIOR = APP + "--review33052239030159"
    MARK = "review331"


if GRAPHICS_SWITCH:
    ROLLBACK, SOURCE = SOURCE, GRAPHICS_SOURCE
    BASE = IMAGE
    IMAGE = previous.REGISTRY + "8d528e6d5fab71049c1a39513e07d5e60048463c545e2f1035eeb906fb6400c2"
    PRIOR = APP + "--review33152335268365"
    MARK = "review332"


if RETURN_SWITCH:
    ROLLBACK, SOURCE = SOURCE, RETURN_SOURCE
    BASE = IMAGE
    IMAGE = previous.REGISTRY + "6e3f801066cba68036ff2eef2bda2eb5749c5d964bc61d56652f7c787f7105cc"
    PRIOR = APP + "--review33252378697860"
    MARK = "review333"


if RESULT_SWITCH:
    ROLLBACK, SOURCE = SOURCE, RESULT_SOURCE
    BASE = IMAGE
    IMAGE = previous.REGISTRY + "dd5b37831ae96606d2a28a3e7098717916a88b9e1ef10c7fcd443fc6a1c44213"
    PRIOR = APP + "--review33352447530419"
    MARK = "review334"


if RECOVERY_SWITCH:
    ROLLBACK, SOURCE = SOURCE, RECOVERY_SOURCE
    BASE = IMAGE
    IMAGE = previous.REGISTRY + "380308f1f5b535171dd262d40dfb9f747f5be90f70f50061c1407a341d36045e"
    PRIOR = APP + "--review33452537747560"
    MARK = "recover335"


if LIBRARY_SWITCH:
    ROLLBACK, SOURCE = SOURCE, LIBRARY_SOURCE
    BASE = IMAGE
    IMAGE = previous.REGISTRY + "df232962c9b6a264ba0fdeba739da7ba06ff5cad33a1423d5f97e1c99dabb03a"
    PRIOR = APP + "--recover33552651563355"
    MARK = "library336"


if SCOPE_SWITCH:
    ROLLBACK, SOURCE = SOURCE, SCOPE_SOURCE
    BASE = IMAGE
    IMAGE = previous.REGISTRY + "06fd0566d17f9e1c92cfb500469936646503786769dddddee520a0a00105a72d"
    PRIOR = APP + "--fw33652672440153"
    MARK = "scope337"


if ENTRY_SWITCH:
    ROLLBACK, SOURCE = SOURCE, ENTRY_SOURCE
    BASE = IMAGE
    IMAGE = previous.REGISTRY + "5250d73b9b5c88094fd5cd569d10eb1bc677a381fb2feea015cbcd4ad681992c"
    PRIOR = APP + "--scope33752877267790"
    MARK = "entry338"


if MENU_SWITCH:
    ROLLBACK, SOURCE = SOURCE, MENU_SOURCE
    BASE = IMAGE
    IMAGE = previous.REGISTRY + "9b751a35d2de15d87565654156d2a2a9585655dd9e11f4e62a299da195f90842"
    PRIOR = APP + "--entry33853105710149"
    MARK = "menu339"


if REQUEST_SWITCH:
    ROLLBACK, SOURCE = SOURCE, REQUEST_SOURCE
    BASE = IMAGE
    IMAGE = previous.REGISTRY + "2d83f69671cf3535280e8a8ad8d04745807a847e10dfda836b0f0950f613b992"
    PRIOR = APP + "--menu33953117675469"
    MARK = "requests340"


if FLYWHEEL_SWITCH:
    ROLLBACK, SOURCE = SOURCE, FLYWHEEL_SOURCE
    BASE = IMAGE
    IMAGE = previous.REGISTRY + "0126b2b04ba4dd0b157862beec245b9c0f1f77765cf29c124c00812dab8d47c9"
    PRIOR = APP + "--topic34053173822256"
    MARK = "flywheel341"

if RESEARCH_SWITCH:
    ROLLBACK, SOURCE = SOURCE, RESEARCH_SOURCE
    BASE = IMAGE
    IMAGE = previous.REGISTRY + "20db93c803554fc25d3994c36012280454fa648afccb1287c80973c603e04bc8"
    PRIOR = APP + "--flywheel34153209389739"
    MARK = "research342"

if CALENDAR_SWITCH:
    ROLLBACK, SOURCE = SOURCE, CALENDAR_SOURCE
    BASE = IMAGE
    IMAGE = previous.REGISTRY + "09e5cb952514558e969c6f81bd392522aafc72af152c9e58c3b1c459c5ec9bea"
    PRIOR = APP + "--research34253218920609"
    MARK = "calendar343"


def verify_team_scope(app):
    # Bind the existing owner and discussion access. No permission changes.
    import review_shared_topic340 as topic
    props = app["properties"]
    assert_ok(props["configuration"]["activeRevisionsMode"] == "Single")
    traffic, = props["configuration"]["ingress"]["traffic"]
    assert_ok(traffic.get("latestRevision") is True and traffic.get("weight") == 100)
    template = props["template"]
    assert_ok(template["scale"].get("minReplicas") == 0 and template["scale"].get("maxReplicas") == 1)
    box, = template["containers"]
    assert_ok(box["resources"]["cpu"] == 0.25 and box["resources"]["memory"] == "0.5Gi")
    rows = box["env"]
    shared, = [row["value"] for row in rows if row["name"] == topic.FLAG]
    topic.flags(rows, topic.owner.anchor(), shared, True)


def identities():
    env = os.environ
    run = env["GITHUB_RUN_ID"]
    assert_ok(env["GITHUB_RUN_ATTEMPT"] == "1" and re.fullmatch("[1-9][0-9]{0,17}", run))
    assert_ok(env["SOURCE_COMMIT"] == SOURCE and env["IMAGE_DIGEST"] == IMAGE
              and env["ROLLBACK_IMAGE"] == BASE
              and (TRIAGE_SWITCH or practice.SOURCE == ROLLBACK)
              and env["PREVIOUS_WORKER_IMAGE"] == previous.WORKER
              and env["AZURE_RESOURCE_GROUP"] == RESOURCE_GROUP)
    for folder, commit in (("frozen-release", SOURCE), ("accepted-release", ROLLBACK)):
        assert_ok(previous.command("git", "-C", folder, "rev-parse", "HEAD").decode().strip() == commit)
    assert_ok(previous.command("az", "account", "show", "--query", "id", "--output", "tsv")
              .decode().strip() == env["AZURE_SUBSCRIPTION_ID"])
    return MARK + run


def prior_evidence():
    evidence = [
        (50657304701, "59599a11ea71517f8b33ed2fa01e989726386c9e", "azure-board-review"),
        (50855550262, "28db5e8c28c146118a72af2a401bf552165625a7", "azure-application-deploy"),
        (50874490106, "c00f67893eaa19e3c5ee07867b4d4582a2a7838c", "azure-image-publish"),
    ]
    if TRIAGE_SWITCH:
        evidence.extend([
            (50877713621, "5c699cc57fc18deb65cbccd7de45730337925cf9", "azure-application-deploy"),
            (51167203603, "b4f75736c9ff63e70a440493b261b48a856fa145", "azure-image-publish"),
        ])
    if MAP_SWITCH:
        evidence.extend([
            (51225711192, "d8c9305b74bb6ffb8a945e8f3b160b945ccc2af5", "azure-application-deploy"),
            (51975541066, "c935335062998f03899048e166e6ff1ffc30c145", "azure-image-publish"),
        ])
    if SHORTCUT_SWITCH:
        evidence.extend([
            (52029098804, "71d0eda391c04ec7f302e69c1fb6b5552d80981a", "azure-application-deploy"),
            (52038470263, "f2bd822e224bd8c297d34930c17a3b13295f1917", "azure-feed-map324"),
            (52047441330, "a76e59087167fbf3a46ba040c642b523081b7cb0", "azure-image-publish"),
        ])
    if LOCATION_SWITCH:
        evidence.extend([
            (52049431609, "9085433051a25378ada30046087276c14243df53", "azure-application-deploy"),
            (52124104521, "247a619ac09e06df19eaed33cb4830d7b941adfb", "azure-image-publish"),
        ])
    if WORKFLOW_SWITCH:
        evidence.extend([
            (52125838430, "002f20b08b233c0a57619e5889b78b1d9eed69d3", "azure-application-deploy"),
            (52149765982, "ef433a545ebfe644e30985c7b554aa6a01165083", "azure-image-publish"),
        ])
    if LANDING_SWITCH:
        evidence.extend([
            (52151613670, "633e69afe557cc9f73c808da8aef028952946eb8", "azure-application-deploy"),
            (52157390996, "c516ed49ef82a4690bc6b8e81b6038a991bd7b43", "azure-v3327-restricted-signin"),
            (52166475276, "4fd325bd205b66dae83ae5d30045f8ee52fb43d3", "azure-image-publish"),
        ])
    if CONNECTED_SWITCH:
        evidence.extend([
            (52170885055, "aceacedcdb6ca5d9eb763d77e3aa856092cb1735", "azure-application-deploy"),
            (52231276721, "ec8e7a809bc87f786332a611752be5388701d854", "azure-image-publish"),
        ])
    if TIMING_SWITCH:
        evidence.extend([
            (52239030159, "5c9e4c5cfa4f7884dc01c687355e23366a7bd271", "azure-application-deploy"),
            (52328344413, "f23d2ee508a50fb60894a60a5042e3748aa97936", "azure-image-publish"),
        ])
    if GRAPHICS_SWITCH:
        evidence.extend([
            (52335268365, "19b5b78784233f51c6e029ea89d70e734b627885", "azure-application-deploy"),
            (52374915146, "17992ffd6a32d6df11187a6b6ce9cc30a60bbe6c", "azure-image-publish"),
        ])
    if RETURN_SWITCH:
        evidence.extend([
            (52378697860, "c2d81d97cbac1027196b300d917b476c21d45be9", "azure-application-deploy"),
            (52444799026, "fffeed2fc5ba6038d70af7bdff2b43dbaa9c7556", "azure-image-publish"),
        ])
    if RESULT_SWITCH:
        evidence.extend([
            (52447530419, "62a437e2ee626f454354717a46b15a93bf249033", "azure-application-deploy"),
            (52529833952, "57bdcd37d95c4b58eecaff665f2c2117bd4e8bf0", "azure-image-publish"),
        ])
    if RECOVERY_SWITCH:
        evidence.extend([
            (52537747560, "60cfe68d44416195a886ccad538857971d2044fe", "azure-application-deploy"),
            (52578984821, "52a00155247b63ef8a0d10976ad8b886ad91f4de", "azure-image-publish"),
        ])
    if LIBRARY_SWITCH:
        evidence.extend([
            (52651563355, "3596052caf8a14a86d87da5a7b634b989dcf2f74", "azure-application-deploy"),
            (52661965224, "c9f2be282ab1007d440664f4baa2359f21930a0f", "azure-image-publish"),
        ])
    if SCOPE_SWITCH:
        evidence.extend([
            (52664041051, "d19758904be6424b2afb4a25565967209e3c3f69", "azure-application-deploy"),
            (52874119396, "41d0ad27b18802058fd273a023f828be762361e3", "azure-image-publish"),
        ])
    if ENTRY_SWITCH:
        evidence.extend([
            (52877267790, "db10f019a817fcfec4c2d094fcd5d83444257751", "azure-application-deploy"),
            (53103622774, "6e319d56c9b50dda254077d35d5353bac918f8e0", "azure-image-publish"),
        ])
    if MENU_SWITCH:
        evidence.extend([
            (53105710149, "50198e1613a20789554056f4f1605da1f4c94005", "azure-application-deploy"),
            (53115483334, "bce9460c2f20ab5cd9382bee03c46fa43ae86b74", "azure-image-publish"),
        ])
    if REQUEST_SWITCH:
        evidence.extend([
            (53117675469, "d17382bcd3aef525b8abe89a77948102e066be8c", "azure-application-deploy"),
            (53165926149, "616a6279950e9271139feda220f47d70f5d53ec9", "azure-image-publish"),
        ])
    if FLYWHEEL_SWITCH:
        evidence.extend([
            (53170160976, "e378fc793f4c166d485d8b4847009908b723e530", "azure-application-deploy"),
            (53173822256, "1a6203c872f52fd16062c5fc3a21d61ab595404d", "azure-v3340-topic-request"),
            (53198785495, "d8d138ffdf96405940b06963b3178d95546dacd5", "azure-image-publish"),
        ])
    if RESEARCH_SWITCH:
        evidence.extend([
            (53209389739, "040bdf0e7068ddf3afd47310c414e764cdd9ae81", "azure-application-deploy"),
            (53215968665, "8e53a8dda2faea0aacb798c35befde06cff4f09b", "azure-image-publish"),
        ])
    if CALENDAR_SWITCH:
        evidence.extend([
            (53218920609, "f101cd0cfc24b113fca7f7deb440d9da37b7a22c", "azure-application-deploy"),
            (53325789297, "36e9dfa28b753fd9418d6c491c27450c3fb2914c", "azure-image-publish"),
        ])
    for number, sha, name in evidence:
        url = "repos/Salus-Solutions-LLC/salus-thira-command/actions/runs/" + str(number)
        meta = json.loads(previous.command("gh", "api", url))
        assert_ok(meta["id"] == number and meta["event"] == "push" and meta["run_attempt"] == 1
                  and meta["head_sha"] == sha and meta["head_branch"] == "development/salcapa-platform"
                  and meta["path"] == ".github/workflows/" + name + ".yml"
                  and meta["status"] == "completed" and meta["conclusion"] == "success")


def controls(app, owner, image):
    # Check the exact revision and actual image before comparing all non-image controls.
    p = app["properties"]
    assert_ok(app["name"] == APP and owner == p["latestRevisionName"])
    template = copy.deepcopy(p["template"])
    box, = template["containers"]
    assert_ok(image in (BASE, IMAGE) and box.pop("image") == image)
    template.pop("revisionSuffix", None)
    return fingerprint([app["identity"], p.get("managedEnvironmentId"), p["configuration"], template])


def snapshot(app, owner, image):
    original = controls(app, owner, image)
    if LANDING_SWITCH:
        import restricted_signin327 as restricted
        # Verify the existing restricted assignment without changing any setting.
        expected_base = previous.REGISTRY + "2e7e6c7198daf15c0b26e8030883bec7682417f1943ea4a201a3fe13c4af41eb" if CONNECTED_SWITCH else restricted.IMAGE
        if TIMING_SWITCH:
            expected_base = previous.REGISTRY + "ce8e363eb78474a5c9f79616cc7e204ef83e2f21c03914af757377030b3d0114"
        if GRAPHICS_SWITCH:
            expected_base = previous.REGISTRY + "0f30f16c95ca5566127211a0c8db90f63a268fea515dc156bcbc1a344a3d6239"
        if RETURN_SWITCH:
            expected_base = previous.REGISTRY + "8d528e6d5fab71049c1a39513e07d5e60048463c545e2f1035eeb906fb6400c2"
        if RESULT_SWITCH:
            expected_base = previous.REGISTRY + "6e3f801066cba68036ff2eef2bda2eb5749c5d964bc61d56652f7c787f7105cc"
        if RECOVERY_SWITCH:
            expected_base = previous.REGISTRY + "dd5b37831ae96606d2a28a3e7098717916a88b9e1ef10c7fcd443fc6a1c44213"
        if LIBRARY_SWITCH:
            expected_base = previous.REGISTRY + "380308f1f5b535171dd262d40dfb9f747f5be90f70f50061c1407a341d36045e"
        if SCOPE_SWITCH:
            expected_base = previous.REGISTRY + "df232962c9b6a264ba0fdeba739da7ba06ff5cad33a1423d5f97e1c99dabb03a"
        if ENTRY_SWITCH:
            expected_base = previous.REGISTRY + "06fd0566d17f9e1c92cfb500469936646503786769dddddee520a0a00105a72d"
        if MENU_SWITCH:
            expected_base = previous.REGISTRY + "5250d73b9b5c88094fd5cd569d10eb1bc677a381fb2feea015cbcd4ad681992c"
        if REQUEST_SWITCH:
            expected_base = previous.REGISTRY + "9b751a35d2de15d87565654156d2a2a9585655dd9e11f4e62a299da195f90842"
        if FLYWHEEL_SWITCH:
            expected_base = previous.REGISTRY + "2d83f69671cf3535280e8a8ad8d04745807a847e10dfda836b0f0950f613b992"
            verify_team_scope(app)
        if RESEARCH_SWITCH:
            expected_base = previous.REGISTRY + "0126b2b04ba4dd0b157862beec245b9c0f1f77765cf29c124c00812dab8d47c9"
        if CALENDAR_SWITCH:
            expected_base = previous.REGISTRY + "20db93c803554fc25d3994c36012280454fa648afccb1287c80973c603e04bc8"
        assert_ok(BASE == expected_base and image in (IMAGE, BASE))
        restricted.check(app["properties"], restricted.controls(), image)
    # Check the pinned scheduled feed worker and all 34 keys while changing only the web image.
    comparable = copy.deepcopy(app)
    comparable["properties"]["template"]["containers"][0]["image"] = practice.IMAGE
    return {"app": original, "review_and_jobs": practice.snapshot(comparable, owner, practice.IMAGE)}


def verify(owner, image, expected):
    for attempt in range(36):
        app = read_azure("containerApps", APP)
        p = app["properties"]
        if p["latestRevisionName"] == owner:
            assert_ok(p["provisioningState"] not in {"Failed", "Canceled"})
            if p["provisioningState"] == "Succeeded" and p["latestReadyRevisionName"] == owner:
                assert_ok(snapshot(app, owner, image) == expected)
                return
        if attempt < 35:
            time.sleep(5)
    raise ValueError("Application did not become ready")


def change(suffix, baseline, restore=False):
    current = read_azure("containerApps", APP)
    if restore:
        # A failed candidate may never be ready. Require the exact owner and full original settings.
        assert_ok(controls(current, APP + "--" + suffix, IMAGE) == baseline["app"])
        suffix += "off"
        image = BASE
    else:
        assert_ok(snapshot(current, PRIOR, BASE) == baseline)
        image = IMAGE
    previous.command("az", "containerapp", "update", "--resource-group", RESOURCE_GROUP, "--name", APP,
                     "--image", image, "--revision-suffix", suffix, "--only-show-errors", "--output", "none",
                     timeout=420)


def main(phase):
    assert_ok(phase in {"promote", "verify", "rollback"})
    marker = Path(os.environ["RUNNER_TEMP"]) / ("v3343-first-switch.json" if CALENDAR_SWITCH else "v3342-first-switch.json" if RESEARCH_SWITCH else "v3341-first-switch.json" if FLYWHEEL_SWITCH else "v3340-first-switch.json" if REQUEST_SWITCH else "v3339-first-switch.json" if MENU_SWITCH else "v3338-first-switch.json" if ENTRY_SWITCH else "v3337-first-switch.json" if SCOPE_SWITCH else "v3336-first-switch.json" if LIBRARY_SWITCH else "v3335-first-switch.json" if RECOVERY_SWITCH else "v3334-first-switch.json" if RESULT_SWITCH else "v3333-first-switch.json" if RETURN_SWITCH else "v3332-first-switch.json" if GRAPHICS_SWITCH else "v3331-first-switch.json" if TIMING_SWITCH else "v3330-first-switch.json" if CONNECTED_SWITCH else "v3328-first-switch.json" if LANDING_SWITCH else "v3327-first-switch.json" if WORKFLOW_SWITCH else "v3326-first-switch.json" if LOCATION_SWITCH else "v3325-first-switch.json" if SHORTCUT_SWITCH else "v3324-first-switch.json" if MAP_SWITCH else "v3323-first-switch.json" if TRIAGE_SWITCH else "v3318-first-switch.json")
    closed = marker.with_suffix(".closed")
    assert_ok(not closed.exists())
    if phase == "rollback" and not marker.exists():
        print("REASON_NO_SWITCH_STARTED")
        return
    suffix = identities()
    owner = APP + "--" + suffix
    if phase == "promote":
        prior_evidence()
        review.verify_prerequisites()
        public_checks(False)
        baseline = snapshot(read_azure("containerApps", APP), PRIOR, BASE)
        print("REASON_BASELINE_AND_FOUR_SCHEDULES_VERIFIED", flush=True)
        with marker.open("x", encoding="ascii") as handle:
            json.dump([owner, IMAGE, baseline], handle)
        change(suffix, baseline)
        verify(owner, IMAGE, baseline)
    else:
        saved_owner, saved_image, baseline = json.loads(marker.read_bytes())
        assert_ok(saved_owner == owner and saved_image == IMAGE)
        image = IMAGE
        if phase == "rollback":
            app = read_azure("containerApps", APP)
            if app["properties"]["latestRevisionName"] == owner:
                change(suffix, baseline, restore=True)
                owner += "off"
            else:
                assert_ok(snapshot(app, PRIOR, BASE) == baseline)
                owner = PRIOR
            image = BASE
        verify(owner, image, baseline)
        public_checks(phase == "verify")
        verify(owner, image, baseline)
        marker.rename(closed)
    print("REASON_" + phase.upper() + "_VERIFIED")


def public_reader():
    # Limit retries across a verification pass, including all assets. Public GETs only.
    remaining = 2

    def get(path, status=200):
        nonlocal remaining
        label = {"/api/system/mode": "mode", "/health/ready": "readiness"}.get(path, "public")
        while True:
            try:
                return previous.get(path, status)
            except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as error:
                code = getattr(error, "returncode", 28)
                print("REASON_PUBLIC_TRANSPORT", label, code, flush=True)
                if code not in {6, 7, 18, 28, 52, 55, 56, 92} or remaining == 0:
                    raise
                remaining -= 1
                time.sleep(5)

    return get


def public_checks(promoted):
    version = "3.318" if promoted else "3.316"
    if TRIAGE_SWITCH:
        version = "3.323" if promoted else "3.318"
    if MAP_SWITCH:
        version = "3.324" if promoted else "3.323"
    if SHORTCUT_SWITCH:
        version = "3.325" if promoted else "3.324"
    if LOCATION_SWITCH:
        version = "3.326" if promoted else "3.325"
    if WORKFLOW_SWITCH:
        version = "3.327" if promoted else "3.326"
    if LANDING_SWITCH:
        version = "3.328" if promoted else "3.327"
    if CONNECTED_SWITCH:
        version = "3.330" if promoted else "3.328"
    if TIMING_SWITCH:
        version = "3.331" if promoted else "3.330"
    if GRAPHICS_SWITCH:
        version = "3.332" if promoted else "3.331"
    if RETURN_SWITCH:
        version = "3.333" if promoted else "3.332"
    if RESULT_SWITCH:
        version = "3.334" if promoted else "3.333"
    if RECOVERY_SWITCH:
        version = "3.335" if promoted else "3.334"
    if LIBRARY_SWITCH:
        version = "3.336" if promoted else "3.335"
    if SCOPE_SWITCH:
        version = "3.337" if promoted else "3.336"
    if ENTRY_SWITCH:
        version = "3.338" if promoted else "3.337"
    if MENU_SWITCH:
        version = "3.339" if promoted else "3.338"
    if REQUEST_SWITCH:
        version = "3.340" if promoted else "3.339"
    if FLYWHEEL_SWITCH:
        version = "3.341" if promoted else "3.340"
    if RESEARCH_SWITCH:
        version = "3.342" if promoted else "3.341"
    if CALENDAR_SWITCH:
        version = "3.343" if promoted else "3.342"
    folder = Path("frozen-release" if promoted else "accepted-release") / "static"
    get, require = public_reader(), previous.require
    mode = json.loads(get("/api/system/mode"))
    require(mode["version"] == version and mode["auth_mode"] == "oidc"
            and mode["restore_enabled"] is False and mode["level1a_purchase_available"] is False
            and json.loads(get("/health/ready"))["ready"] is True, "Runtime or access boundary changed.")
    root = get("/")
    discovery = "boards2"
    assets = {"app.js": "3.307", "observation-alert.js": "3", "observation-alert.css": "2",
              "discovery-manager.css": discovery, "discovery-manager.js": "boards5" if promoted else "boards4",
              "level1a-member.js": "3.305", "level1a-staff.js": "3.305",
              "public-feeds.js": "3.307", "public-feeds.css": "3.307", "role-home.js": "3.307",
              "work-contacts.js": "3.309", "work-contacts.css": "3.306"}
    assets.update({"board-alert.js": "3", "app.js": "boards3-finding-receipts2" if promoted else "boards3"})
    if TRIAGE_SWITCH:
        assets.update({"app.js": "3.323" if promoted else "boards3-finding-receipts2",
                       "discovery-manager.js": "boards5"})
    if MAP_SWITCH:
        assets["app.js"] = version
        if SHORTCUT_SWITCH and (promoted or LOCATION_SWITCH):
            assets["role-home.js"] = "3.307-cop1"
        if promoted or SHORTCUT_SWITCH:
            assets.update({"discovery-manager.js": "boards6", "public-feeds.js": "geo1",
                           "cop-geography.css": "geo1", "cop-geography.js": "geo2" if LOCATION_SWITCH and promoted else "geo1",
                           "cop-public-maps.js": "geo1"})
    if WORKFLOW_SWITCH:
        assets.update({"cop-geography.js": "geo2", "guidance.js": "", "role-home.css": "3.292"})
        if promoted:
            assets.update({name: "3.327" for name in ("role-home.js", "observation-alert.js", "level1a-member.js", "role-home.css")})
        require(get("/static/assets/how-salcapa-works.svg") == (folder / "assets/how-salcapa-works.svg").read_bytes(),
                "Workflow graphic mismatch.")
    if LANDING_SWITCH:
        require(mode.get("customer_signin_available") is True and mode.get("level1a_draft_available") is False
                and mode.get("oidc_configured") is True, "Restricted sign-in changed.")
        assets.update({name: version for name in ("role-home.js", "observation-alert.js", "level1a-member.js", "role-home.css")})
    if CONNECTED_SWITCH and (promoted or TIMING_SWITCH):
        assets.update({"app.js": "quality2", "role-home.js": "quality1", "role-home.css": "3.329",
                       "level1a-member.js": "3.328", "observation-alert.js": "3.328",
                       "quality-index.js": "quality2", "quality-index.css": "", "readability.css": "3.329",
                       "discovery-manager.js": "3.330", "discovery-manager.css": "3.330",
                       "public-feeds.js": "3.330", "connected-review.js": version,
                       "salcapa-knowledge-status.js": "3.330"})
        get("/api/admin/discovery/evidence", 405)
        get("/api/admin/discovery/evidence/read", 405)
    if GRAPHICS_SWITCH:
        assets.update({"connected-review.js": "3.334" if RECOVERY_SWITCH or (RESULT_SWITCH and promoted) else "3.331", "guidance.js": "", "guidance.css": ""})
        contextual = "salcapa-contextual-guidance.js"
        # The v3.331 build reconstructs an additional newline from its pinned archive.
        expected = (folder / contextual).read_bytes() + (b"" if promoted or RETURN_SWITCH else b"\n")
        require(b'"/static/salcapa-contextual-guidance.js"' in root
                and get("/static/" + contextual) == expected, "Contextual help differs from its build.")
        for tool in (("salcapa", "salintel", "salthira", "salops") if promoted or RETURN_SWITCH else ("salcapa",)):
            diagram = f"assets/how-{tool}-works.svg"
            url = "/static/" + diagram + ("?v=3.332" if promoted or RETURN_SWITCH else "")
            require(get(url) == (folder / diagram).read_bytes(),
                    "The process diagram differs from the release.")
    if RECOVERY_SWITCH:
        assets["app.js"] = "cop-recovery1" if promoted else "quality2"
    if LIBRARY_SWITCH:
        assets["app.js"] = "library30" if promoted else "cop-recovery1"
        if promoted:
            assets.update({"programs.js": "1-org1", "programs.css": "1", "board-alert.js": "library30",
                           "discovery-manager.js": "library30", "discovery-manager.css": "library30"})
    if SCOPE_SWITCH:
        scope = "scope1" if promoted else "library30"
        assets.update({"app.js": "library30", "programs.js": "1-org1", "programs.css": "1",
                       "board-alert.js": "library30", "discovery-manager.js": scope,
                       "discovery-manager.css": scope, "styles.css": "links1" if promoted else ""})
    if ENTRY_SWITCH:
        assets.update({"app.js": "entry1" if promoted else "library30",
                       "role-home.css": "entry1" if promoted else "3.329",
                       "discovery-manager.js": "scope1", "discovery-manager.css": "scope1",
                       "styles.css": "links1"})
    if MENU_SWITCH:
        label = "menu1" if promoted else "entry1"
        assets.update({"app.js": label, "role-home.css": label,
                       "role-home.js": "labels1" if promoted else "quality1",
                       "mobile-shell.js": "menu1" if promoted else "",
                       "mobile-shell.css": "menu1" if promoted else ""})
    if REQUEST_SWITCH:
        label = "requests1" if promoted else "scope1"
        assets.update({"discovery-manager.js": label, "discovery-manager.css": label,
                       "app.js": "menu1", "role-home.css": "menu1", "role-home.js": "labels1",
                       "mobile-shell.js": "menu1", "mobile-shell.css": "menu1"})
        for suffix in ("js", "css"):
            require(root.count(("/static/discovery-manager." + suffix).encode()) == 1,
                    "Unexpected number of discussion review assets.")
    if FLYWHEEL_SWITCH:
        label = "flywheel4" if promoted else "requests1"
        assets.update({"discovery-manager.js": label, "discovery-manager.css": label})
        if RESEARCH_SWITCH:
            assets.update({"discovery-manager.js": "research5" if promoted or CALENDAR_SWITCH else "flywheel4",
                           "discovery-manager.css": "flywheel4"})
        has_team = promoted or RESEARCH_SWITCH
        for asset, value in (("flywheel-team.js", "1"), ("flywheel-episode.js", "2"),
                             ("flywheel-recorder.css", "2")):
            require(root.count(("/static/" + asset).encode()) == int(has_team),
                    "Unexpected Flywheel asset count.")
            if has_team:
                assets[asset] = value
        if has_team:
            get("/api/staff/flywheel", 401)
    require(get("/?view=board-requests") == root, "Review destination differs from the dashboard.")
    get("/api/admin/discovery/board-requests/alert", 401)
    get("/api/admin/public-feeds", 401)
    for operation in ("sync", "decide"):
        get("/api/admin/discovery/board-requests/" + operation, 405)
    get("/api/salcapa/work-contacts?capability=true", 405)
    get("/api/salcapa/work-contacts", 405)
    get("/api/salcapa/work-contacts/scan", 404)
    for asset, label in assets.items():
        url = "/static/" + asset + ("?v=" + label if label else "")
        require(('"' + url + '"').encode() in root and get(url) == (folder / asset).read_bytes(),
                "Application cache label or asset mismatch.")
    if MAP_SWITCH and (promoted or SHORTCUT_SWITCH):
        require(get("/static/cop-land.svg") == (folder / "cop-land.svg").read_bytes(),
                "COP base map differs from the frozen release.")
    for route in ("/api/admin/discovery", "/api/salcapa/observation-alert", "/api/salcapa/observation-wait"):
        get(route, 401)
    get("/api/admin/discovery/campaign?key=verification&revision=0", 401)
    if promoted:
        advisor = get("/protection-advisor/embed")
        require(b'id="privateDecisionCheck"' in advisor and b'id="decisionAfterReview"' in advisor,
                "Expected Advisor guidance was not present.")
        if RETURN_SWITCH:
            require(b'class="review-site-nav" hidden' in advisor
                    and b'href="https://www.salus.solutions/" target="_blank" rel="noopener noreferrer"' in advisor
                    and b'href="https://www.salus.solutions/services" target="_blank" rel="noopener noreferrer"' in advisor,
                    "Missing standalone website navigation.")
        if ENTRY_SWITCH:
            require(b'id="primary" type="checkbox" required>' in advisor
                    and b'id="secondary" type="checkbox">' in advisor
                    and b'aria-label="Salus website home (opens in a new tab)"' in advisor
                    and b'aria-label="Services (opens in a new tab)"' in advisor,
                    "Check the separate opt-in controls and named website links.")


if __name__ == "__main__":
    try:
        main(sys.argv[1])
    except Exception as exc:
        import traceback
        print("REASON_HELD", type(exc).__name__,
              [item.lineno for item in traceback.extract_tb(exc.__traceback__) if item.filename == __file__])
        raise SystemExit("Review the existing application and release evidence before further action.") from None
