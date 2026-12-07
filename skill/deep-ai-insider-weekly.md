---
name: deep-ai-insider-weekly
description: Weekly Monday run for the Deep AI Insider newsletter and the @deepai.insider Instagram page. Researches a recent hot topic in the niche and writes a ready-to-paste article package (tags, image idea, title, subtitle, body, sources, Instagram caption) plus three build-ready VIDEO IDEAS for later. It does not render a video, push to GitHub or touch Buffer. Use for the weekly run or when asked for the next article or reel ideas.
---

# Deep AI Insider: weekly run

Runs every Monday morning (08:00 Lisbon). Output: (1) an article package the user pastes into Beehiiv, (2) three video ideas, written up so a video can be built from any of them later. No video is produced in this run.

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

## 3. Video ideas (ideas only, do NOT build a video)
Add these to the same Docs artifact as section 9, after the Instagram caption. Write THREE ideas for short vertical videos (Reels, about 20 s, 4 beats) based on the verified facts from step 1. They can be three angles on this week's topic, or one on the topic and two on other recent stories from the research. Every idea must use only verified facts and name the source for each.

For each idea give:
1. Working title.
2. Angle: one sentence on why it would stop the scroll (surprising number, myth, contrast).
3. Hook line: the first spoken line, under 125 characters, and the headline shown in frame 0.
4. Four beats, each with: voiceover (short excited sentences, about 12 words, one idea per beat, about 50 words in total), visual (what animates, described so it can be built offline with HTML/SVG/GSAP: build-up illustration, exploded diagram, bar comparison, progress ring, count-up number; no stock footage, no real people's photos), on-screen text, and the verified fact plus source it relies on. Beat 1 hook, beat 2 how it works, beat 3 payoff, beat 4 call to action "Get the full story, with sources, in our free newsletter. Link in bio!"
5. Caption draft following the Instagram caption rules in step 2.
6. Build notes: anything risky (a claim left out, a number that needs wording care), and an effort guess (low, medium, high).

Do not set up the toolkit, run tools/reelgen.py, render, push anything to GitHub, or create or edit anything in Buffer. The Reel toolkit in the repo (README.md, tools/reelgen.py, tools/example_spec.py) stays available for when an idea is picked later. Brand for later builds: navy 0A0E14, cyan 4DD0E1, purple 7C4DFF, light E8EDF2.

Deliver the package and the ideas as one Docs artifact and send a short message with the link and title (use SendUserMessage in unattended runs).

## 4. Final message
One short message: article title and package link; the three video ideas by working title only, with a note that the full idea cards are in the doc and no video was made; caveats (claim left out, new tag, anything that failed). No process recap.

## Do not
Publish or send the newsletter; render or generate a video; push to GitHub; create, edit, schedule or publish anything in Buffer or on Instagram; use Canva; reproduce copyrighted text or real people's photos; invent sources; mention a free PDF lead magnet (it no longer exists).
