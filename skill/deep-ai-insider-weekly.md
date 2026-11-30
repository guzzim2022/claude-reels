---
name: deep-ai-insider-weekly
description: Weekly Monday run for the Deep AI Insider newsletter and the @deepai.insider Instagram page. Researches a recent hot topic in the niche, writes a ready-to-paste article package (tags, image idea, title, subtitle, body, sources, Instagram caption), builds a ~20 second narrated animated Reel with the guzzim2022/claude-reels toolkit, pushes it to GitHub and saves it as a Buffer DRAFT (with 23:00 Lisbon time pre-set) for the owner to approve. Use for the weekly run or when asked for the next article or reel.
---

# Deep AI Insider: weekly run

Runs every Monday morning (08:00 Lisbon). Output: (1) an article package the user pastes into Beehiiv, (2) a Reel saved as a Buffer draft, pre-set for 23:00 Lisbon the same day, that the user approves.

Beehiiv write tools are blocked on the Free plan (save_post, edit_post and similar fail). Do not try to publish or send the newsletter. Read tools and analytics work.

## 0. Context
- Beehiiv publication id: pub_c8bac64b-6967-4ee8-9143-c598efacf4a8 ("Deep AI Insider"). Call list_posts for past titles (avoid repeats) and list_content_tags for tags.
- Existing tags (prefer these): Machinery, Architecture, Consumer Products, Safety, History, Physics, Robotics, Urban Infrastructure, Modern Engineering, Roman History, Materials Science, Ancient Engineering. Say so if you propose a new tag.
- If get_post_stats_batch works, favour lanes with the best past open rates (engineering, history, materials, infrastructure).
- Promise to subscribers: one deep dive a week.

## 1. Research and topic
Several web searches for a recent, genuinely hot story that fits the niche; prefer primary sources. Pick a catchy but TRUE topic. Never invent facts, quotes, numbers or sources; leave out anything unverified. Note 4 to 6 verified facts with sources before drafting.

## 2. Article package (in this order)
1. Tags (existing first) 2. Image suggestion (real licensable photo or clear description; never a fabricated scene presented as real) 3. Title 4. Subtitle 5. Body 6. The line "If you notice any inaccuracies, reply to this email and I will correct them." just before Sources 7. Sources 8. Instagram promo caption (separate).

Rules: human sounding prose, short paragraphs, concrete details, no hype filler. No dashes as punctuation in prose (no em dash, en dash or spaced hyphen). Inline Chicago author-date citations like (Source, 2024) with a matching Sources list. Instagram caption: first 125 characters hook on their own, say it is a free weekly deep dive, at most 5 hashtags, and end the body (before the hashtags) with exactly this line: "Join 10,000+ others and read the full story in our free newsletter." (owner's instruction 2026-11-30, use every week; do not use the old "Get the full story, with sources... Link in bio!" line in captions).

Deliver the package as a Docs artifact and send a short message with the link and title (use SendUserMessage in unattended runs).

## 3. Reel (about 20 s, 4 beats)
Toolkit: GitHub repo guzzim2022/claude-reels (add it with add_repo, access push, then clone). Read its README.md first.

Fresh workspace setup:
    bash tools/setup.sh
    export REEL_HOME=$HOME/reelwork
Hugging Face and stock sites are blocked from the workspace: no stock footage, no Whisper. All audio and visuals are generated offline (Kokoro voice am_michael speed 1.04, original music, whooshes, HTML/SVG/GSAP visuals).

1. Script 4 beats: hook with a surprising claim or number, how it works, payoff, CTA "Get the full story, with sources, in our free newsletter. Link in bio!". Short excited sentences, one idea per beat.
2. Write the spec JSON (see tools/example_spec.py: build-up illustration, isometric exploded diagram, progress ring animation, CTA card). Design new animated diagrams that explain THIS topic. Brand: navy 0A0E14, cyan 4DD0E1, purple 7C4DFF, light E8EDF2.
3. Generate and render:
    python3 tools/reelgen.py spec.json build/
    cd build && mkdir -p renders && npx --yes hyperframes@0.9.106 render . -o renders/reel.mp4 -q standard -w 2
4. Verify (never skip): `npx hyperframes@0.9.106 check .` has 0 errors; ffprobe shows video and audio streams; ffmpeg volumedetect mean about -20 to -17 dB; extract frames at several times and look at them (frame 0 shows the headline, captions readable, visuals above y=1200, captions clear of the bottom 340 px). Fix and re-render if off.
Motion rules: long ease-out arrivals (expo.out, power4.out), ease-in exits, scenes hand off in one direction, no UI bounce, no idle wobble.

## 4. Save the Reel as a Buffer draft (do NOT schedule or publish)
1. Name the file reels/YYYY-MM-DD-short-slug.mp4, commit and push to main in guzzim2022/claude-reels (commit messages end with the attribution lines the session provides). Confirm the raw URL answers 200: https://raw.githubusercontent.com/guzzim2022/claude-reels/main/reels/<file>.mp4
2. Buffer: organization 6862ac0a2ca0149466fc06c1, Instagram channel deepai.insider id 68a778ef8e37dc1a58210b0f (never the wisediaryhub channel). Call create_post with saveToDraft true, schedulingType automatic, mode customScheduled, dueAt = 23:00 Lisbon today (real Lisbon UTC offset for the date: +00:00 winter, +01:00 summer), text = the Instagram caption, assets [{video:{url:<raw url>}}], metadata.instagram {type:"reel", shouldShareToFeed:true}. Verified 2026-11-30: Buffer keeps this as a draft with the 23:00 time stored and reads the video (duration and thumbnail present). Buffer shows Rome time, one hour ahead (00:00).
3. get_post to confirm status "draft", dueAt present, video asset has duration. Never use shareNow or addToQueue. Do not delete other posts.

## 5. Final message
One short message: article title and package link; the Reel draft is in Buffer for approval (the owner opens it in Buffer and approves; it is pre-set for 23:00 Lisbon); mp4 sent as a file; caveats (claim left out, new tag, anything that failed). No process recap.

## Do not
Publish or send the newsletter; use Canva for the Reel; reproduce copyrighted text or real people's photos; invent sources; mention a free PDF lead magnet (it no longer exists).
