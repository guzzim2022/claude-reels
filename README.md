# Weekly Reels for @deepai.insider

Files in `reels/` are fetched by Buffer via raw.githubusercontent.com URLs.
Pipeline: article topic -> 4-beat script -> `tools/reelgen.py` (voice + music + HyperFrames HTML) -> render MP4 -> push to `reels/` -> Buffer schedule.

## Setup (fresh workspace)
    bash tools/setup.sh            # installs kokoro-onnx, gsap, hyperframes; downloads TTS models from GitHub
    export REEL_HOME=$HOME/reelwork

## Make a reel
    python3 tools/example_spec.py spec.json      # see this file for the spec format and scene examples
    python3 tools/reelgen.py spec.json build/     # writes build/index.html + assets (voice, music, sfx)
    cd build && npx --yes hyperframes@0.9.106 render . -o renders/reel.mp4 -q standard -w 2   # ~75 s for 20 s

## Spec format (JSON)
`{"voice":"am_michael","speed":1.04,"beats":[{"voice":"spoken text","visual":"<html/svg>","js":"gsap code using @T","sfx":[0.65]}]}`
- Beat = one scene. 4 beats ~ 20 s: hook, mechanism, payoff, call to action.
- Captions are generated from `voice` (short pages, active word highlighted, timed per clause).
- `visual` is HTML/SVG in a 1080x1920 frame scaled to 0.88 from the top-centre; keep it above y=1200 (captions sit at y=1235; Reels UI covers the bottom 340 px).
- `js` is GSAP added to the master timeline `tl`; `@T` = scene start + 0.3 s. Seek-safe only: no Date.now, Math.random, network, or CSS animations.
- SVG groups with a transform attribute must be wrapped (outer g carries the translate, inner g is animated).
- `sfx` = seconds after the scene entry at which a pop plays. Whooshes on scene changes are automatic.

## Rules that matter
- Brand: navy 0A0E14, cyan 4DD0E1, purple 7C4DFF, light E8EDF2. Inter, heavy weights.
- Motion: arrivals ease out long (expo.out, power4.out), exits ease in; no bounce on UI, no idle wobble; scenes hand off in the same direction (left); first frame already shows the headline.
- Audio is generated offline (Kokoro voice, numpy music, ffmpeg whooshes); no licensed material.
