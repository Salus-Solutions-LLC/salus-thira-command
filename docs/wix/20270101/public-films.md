# Salus Solutions public films

Published on 01 January 2027. The YouTube channel is [Salus Solutions](https://www.youtube.com/@salussolutions4638). All four titles have English captions. On Wix, visitors can read a transcript or continue to the contact form without starting a video.

| Film | Wix placement | YouTube | Length | English cues |
|---|---|---|---:|---:|
| Who Is Salus? | [About](https://www.salus.solutions/about) | [Video](https://youtu.be/onWZPwur-1w) | 2:16 | 42 |
| How Prepared Are You, Really? | [Executive Protection](https://www.salus.solutions/services/executive-protection) | [Video](https://youtu.be/JhDIhz4O3Ao) | 1:52 | 34 |
| What Would You Do? | [Investigations](https://www.salus.solutions/services/investigations) | [Short](https://youtube.com/shorts/0gVzo9uie9g) | 0:52 | 20 |
| What Happens When You Hire Salus? | [Contact](https://www.salus.solutions/contact) | [Video](https://youtu.be/0h_W3gcvS9Y) | 2:05 | 37 |

## About film replacement on 01 January 2027 (Central time)

The revised introduction describes a recent airport exercise without naming the location. The exercise and finding were confirmed by Salus. The public film runs 136 seconds with 42 English cues. Use Wix catalog revision 2 and player revision 7 together. The previous 136-second upload and matching Wix file were removed at the owner's direction. Use the current master for recovery. Do not restore a previous location label or link.

## Publication checks

[Review 1930](https://github.com/Salus-Solutions-LLC/salus-thira-command/pull/1930) covers the four films. [Review 1932](https://github.com/Salus-Solutions-LLC/salus-thira-command/pull/1932) covers their search descriptions and the job directory test. [Review 1933](https://github.com/Salus-Solutions-LLC/salus-thira-command/pull/1933) adds a retry button and the matching YouTube link after a playback interruption. [Review 1934](https://github.com/Salus-Solutions-LLC/salus-thira-command/pull/1934) preserves the visitor’s chosen position when a jump interrupts playback.

- Keep [the caption catalog](film-catalog-01.html) and [the player](film-players-05.html) together. Visitors choose whether to play each film. The player preserves the vertical and horizontal frames and offers English captions. Separate page narration remains available.
- [The search record](film-search-01.json) maps each placement to its public title, description, poster, media, duration and channel link. About and Contact have native Wix search fields. The shared services template adds a description only for the matching player. Recheck both the initial response and the rendered page whenever the films change.
- [The offline test](film-index.test.cjs) checks all four records against the visible films, duration, caption boundaries and prior player controls. [The current playback test](film-playback.live.cjs) covers the four pages, Home and the service directory. It checks caption timing, transcript content, layout, browser history and contact destinations without sending a message.
- If a visitor jumps ahead and the network interrupts the request, the player can reconnect once at that point. A paused film must stay paused. A second failure leaves the retry button, English text and matching YouTube link available. The player never opens YouTube on its own. [Position tests](film-seek.test.cjs) and the [browser test](film-seek.live.cjs) cover failure conditions and normal playback. Use an isolated session and public URLs only.
- Recheck the published [Opportunities directory](https://www.salus.solutions/opportunities) against the current job site map with [the directory test](opportunities-directory.live.cjs) whenever listings change.

## Results on 01 January 2027

Each film played at normal speed through its closing card on desktop Firefox and on phone-sized WebKit and Chromium. Each browser displayed all 133 English captions across the four films. Those checks took about seven minutes of playback per browser. Phone sizes were simulated.

The position and recovery checks covered 29 playback cases and 12 visits to unrelated pages. Nine initial visits received an older copy from Wix and passed on recheck. One interrupted jump reconnected at the selected point while paused. All 48 simulated interruptions recovered. One needed a second manual retry.

Run the latest tests with Playwright in a new directory outside the checkout. The last argument selects films 0 through 3, followed by Home and Services as controls. Use a different result label for each run. For the position test, use a disposable copy of the source folder because the test saves evidence next to its source. Use a label containing “interrupt” to simulate interruptions in the test browser. Keep test results out of source control.

    node /path/to/film-playback.live.cjs chromium live sample 390 012345
    node /path/to/film-seek.live.cjs firefox live interrupt-1 1440 0123

## Reuse and recovery

Check the current public versions before changing a listing. Keep the current channel links in the table above. If a film listing needs reversal, remove only the matching video description from the affected static page. To reverse the single reconnect change, restore [the player with manual recovery](film-players-04.html). For the earlier version with the same search fields and no recovery controls, use [the prior version](film-players-03b.html). Do not overwrite intervening changes. Verify both widths and the unrelated pages again.

© 2027 Salus Solutions LLC. For authorized use only. Contact Salus Solutions for permission to reproduce or redistribute this material.
