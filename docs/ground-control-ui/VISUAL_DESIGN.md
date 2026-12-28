# Visual Design — The Look We Are Aiming For

The target look is the reference image's calm, premium dark cockpit: rounded charcoal cards on a near-black background, one large hero panel and thin line icons. The flight data shown is the blimp's own, not a camera drone's. The hero panel is a **vision view** that draws the tracked target, because the blimp sends target coordinates, not video.

## Style rules

| Element | Spec |
| --- | --- |
| Background | Near-black graphite #0E0F11, soft vignette |
| Cards | Charcoal #17191C, 20 px corner radius, 16 px gaps, no borders, very subtle inner shadow |
| Text | White #F2F3F5 for values, grey #8A8F98 for labels; Inter or SF Pro; values large and light, labels small and regular |
| Status colours | Green #3DDC84 = healthy / locked; amber #F5A524 = warning; red #FF4D4F = E-STOP, low battery, link lost; cyan #4CC9F0 = autonomous mode |
| Icons | 1.5 px outline icons, monochrome grey; active item in a filled circle like the reference's Home icon |
| Data marks | Thin 1 px lines, rounded bar ends, sparklines with no axes, dashed lines for thresholds |
| Motion | 150 ms fades; values tick smoothly; nothing bounces |

## Image-generator prompt (main screen, tablet landscape)

> A sleek, modern dark-mode ground control dashboard for a small autonomous indoor robotic blimp, shown on an iPad Pro in landscape on a dark graphite background, product-shot style, high detail UI design, Dribbble quality. Near-black background with rounded charcoal cards, 20 px radius, generous spacing, Inter font, thin outline icons, accents in soft green, amber, cyan and one red button.
>
> Left: a slim vertical navigation rail with a small blimp logo and the word "ESP-FLY" at top, then seven outline icons (gauge, eye, line chart, sliders, play-history, checklist, gear), the first highlighted in a filled grey circle; at the bottom a small green glowing "connected" dot.
>
> Top: a thin status bar across the screen with pill-shaped chips: "LINK 20.4 Hz · 49 ms" with a green dot, a segmented toggle "MANUAL | AUTONOMOUS" with AUTONOMOUS highlighted in cyan, a chip "TRACKING", a battery chip "3.92 V", a timer "04:23", a small red dot with "LOG", and on the far right a bold rounded red button labelled "E-STOP".
>
> Center: a large hero card titled "Vision" showing a dark 4:3 camera frame drawn as a faint grid (not a photo), a thin white crosshair at the center, and a glowing green rounded bounding box around a target slightly right of center with a small dot at its center and a dashed line from crosshair to target. Overlay labels in the corners: "TARGET LOCKED" badge top-left, "Yaw error +6.3°" top-right, "cx 196 · cy 118 · w 92 · h 88" bottom-left, and bottom-right a slim progress bar labelled "Area 8,096 / 29,500 to turn".
>
> Right column: a card with a clean 3D render of a small silver foil helium blimp with a tiny white 3D-printed gondola and four small propellers, titled "ESP-FLY Blimp" with a subtitle "Vision-guided autonomous airship"; below it "Battery" with a large "3.92 V" in green and a thin horizontal bar from 3.0 to 4.2 V with a dashed marker at 3.3 V; below that a semicircular yaw dial from L to R with a needle at +6.3° and a small readout "Yaw rate +0.12 rad/s".
>
> Bottom row, three cards: (1) "Motors" showing four circular ring gauges arranged in a diamond labelled M1 front-left, M4 front-right, M2 rear-left, M3 rear-right, each with a number like 140, 20, 0, 152 and a faint second ring for commanded value; (2) "Link" with two minimalist sparklines for packet rate and latency; (3) "Controls" with an on-screen keypad of rounded keys W, A, D, Q, E, M with W and D lit, and a small chip "Keyboard" next to a greyed "Xbox" chip.
>
> Clean, minimal, high contrast, realistic UI, no GPS map, no video footage, no compass, no camera settings.

**Variant prompts:** to see other screen sizes, keep the prompt and change the first sentence to one of these.

- *Desktop:* "…shown full-screen on a 27-inch monitor, 16:9, with the same layout and wider spacing."
- *Phone:* "…shown on an iPhone in portrait: status bar with E-STOP pinned at top, the Vision card full width, then Battery, Yaw, Motors and Controls cards stacked below, and a bottom tab bar with five icons instead of the left rail."

## Layout across screen sizes

| Screen | Width | Navigation | Fly window layout |
| --- | --- | --- | --- |
| Desktop | 1280 px and up | Left rail with icon + label | Vision hero (about 60% width) + right column (blimp, battery, yaw); bottom row of Motors, Link, Controls |
| Tablet / laptop | 768 to 1279 px | Left rail, icons only | Same as desktop but the right column narrows; bottom row may wrap to 2 + 1 |
| Phone | Under 768 px | Bottom tab bar (Fly, Vision, Telemetry, Checklist, More) | One column: Vision, Battery + Yaw side by side, Motors, Controls; status bar sticky at top |

On every size the status bar and the **E-STOP button stay visible and pinned**; it is the one element that never scrolls away or collapses into a menu. The vision frame always keeps a 4:3 ratio, matching the 320 x 240 camera, so target positions are never distorted.
