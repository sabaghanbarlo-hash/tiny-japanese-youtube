# Plan v3 - Tiny Japanese (written Dec 8, 2026)

This replaces the Nov 2026 growth-test plan (kept as `PLAN-2026-11-growth-test.md`). It is based on the real YouTube Analytics for Oct 15 - Dec 7.

## What the data says
- **Shorts are the engine.** 89% of all views (18,060 of ~18,300) come from Shorts. All long videos together got about 227 views.
- **Long stories do not get found.** 17 stories had 162 views in total (median 6 views each), including the daily-story week (1-6 views each). They also hold viewers badly (about 14% of the video).
- **What wins:** short story-style Shorts with Mika/Alex and a "mistake" hook (e.g. "Alex got a present. Never say this in Japanese!" 888 views, "Alex said this after the meal. Big mistake!" 817) and travel situations (lost in Tokyo 586, pay by card 441). Plain meaning/polite explainers also do very well (polite thank-you 1,055, "chotto can mean NO" 877) and are found through search (about 5% of traffic).
- **The new "xp" Shorts hold viewers much better** (about 57% average viewed vs about 40% for the older Shorts).
- **Posting time is not a lever.** Medians were the same at 06:00 and 22:00 UTC. Content matters, the clock does not.
- **Audience:** about 61% of views come from Japan, 7% Indonesia and only about 3% the US; mostly adults 25-44. Subscribers come slowly (about 10 a week, 71 total).

## Decisions
1. **Keep the two Shorts a day** (already scheduled to Jan 5) and the 8 scene-style videos. They already follow the winning formulas.
2. **Stop the daily story.** One conversation-practice video per week instead (Sundays), written for search: "Japanese Conversation Practice: Ordering Ramen (JLPT N5)". These show every activity on screen (eating, trying on clothes, tea).
3. **Extend the Shorts calendar to Jan 8** with six more in the winning style (meaning, polite vs casual, culture mistakes).
4. Keep all new scripts checked with Actions > "Check stories (no video)" (it can also check the `shorts` folder).

## Added by this plan
| Date (UTC) | Item |
|---|---|
| Sun Dec 13, 11:00 | Story: Ordering Ramen (JLPT N5) |
| Sun Dec 20, 11:00 | Story: Buying Clothes (JLPT N5) |
| Sun Dec 27, 11:00 | Story: Asking for Directions (JLPT N5) |
| Sun Jan 3, 11:00 | Story: Meeting Your Neighbor (JLPT N5) |
| Jan 6-8, 14:00 and 22:00 | 6 Shorts: sumimasen, chopsticks in rice, anata to the boss, daijoubu polite vs casual, itadakimasu, ojama shimasu |

11:00 UTC is 20:00 in Japan, where most viewers are.

## How we will judge it (check on Dec 22 and Jan 8)
- Keep the weekly story if the median story gets at least 30 views or one new subscriber per 3 stories. If it stays near 6 views, stop long videos and give the slot to a third Short.
- Shorts: aim for a median of at least 200 views and at least 55% average viewed. Copy the formulas of the top 10%, drop the bottom 10%.
- Watch search traffic share (5% now) for the explainers.
- Ask Claude for a fresh channel analysis any time; it can read the analytics directly.

## Open question the data raises
Most viewers are in Japan, not English-speaking learners abroad. Either lean into it (Japanese viewers enjoying foreigners learning Japanese) or add English hooks to reach learners. One small test: put the English hook first on screen for a week and compare.

## Card Shorts (added Dec 13)

A new kind of Short, `kind: card`, for the growth plan: a single learning card with Mika and Alex under it. Four types: **compound** (kanji or words that join into a new word, e.g. 山 + 石 = 岩), **quiz** (4 questions, think pause, answer), **what's this?** (pictures and their words) and **twist** (the logical reading is wrong, here is the real one).

- **When:** 3 a week, Tue, Thu and Sat at 18:00 UTC (03:00 in Japan, so it stays between the 14:00 and 22:00 Shorts for learners abroad), from Dec 15 to Jan 9: 12 cards.
- **How:** scripts live in `cards/` (same format as the Reels in `tiny-japanese-video`), `schedule.json` lists them with `"kind": "card"`, and the daily Scheduled publishing run renders them with `tiny-scene-reels/cards` (`--youtube` writes the title, description and thumbnail) and uploads them like every other Short. The title, description, hashtags and tags go through the same optimizer as every upload.
- **Quota:** YouTube allows about 6 uploads a day. A day with two Shorts, a Sunday story and up to three cross-posts can reach that, so check the Scheduled publishing log if an upload is skipped; the card slots are on days with room.
- **To judge on Jan 8:** do cards beat the median Short (200 views, 55% viewed)? If yes, go to 5 a week; if no, keep the kanji and quiz types and drop the rest.
- Japanese was written with AI help: have a Japanese speaker check `cards/` before the dates.
