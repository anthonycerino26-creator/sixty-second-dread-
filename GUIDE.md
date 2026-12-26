# Making a Sixty Second Dread Short

Work in a new folder outside this repository. `example/` holds the full source of the first Short.

1. **Story.** Original fiction only, 115-140 spoken words, 45-57 seconds. A hook in the first sentence, one clear strange rule, two or three escalations, a last line that turns it. Dread, not gore. No real people, brands, existing characters or retold known stories (creepypasta included), no suicide or self-harm, no sexual content, no children being hurt. Read `LOG.md` and use a different premise, place, narrator and ending from every entry there.
2. **Voice.** Run `setup.sh` in the work folder, copy the four example files there, and replace the lines in `tts.py`. Vary the narrator (am_michael, af_heart, bm_george, bf_emma, am_onyx). Write numbers as words. Print the cue times.
3. **Pictures.** Draw NEW scenes for this story, 6-9 of them, each showing what is being said. Reuse only the helpers in `draw.py` (R, P, V, G, T, window, surf, arr); do not reuse the example's radio, street, house 12 or man at the window. Keep the look: flat illustrated shapes, dark blue-green night, one warm light, film grain, slow camera moves. Change the `S` and `cam` tables and scene effects in `render.py` to match. Keep captions in the 1290-1550 band and keep important things above y=1250.
4. **Check.** `python3 render.py s` makes `sheet.png` (set its times to one or two per scene). Look at it. Fix anything broken, unreadable, hidden by captions or unclear before the full render.
5. **Finish.** `python3 render.py v`, `python3 mix.py` (fit rain, clicks and hits to the story), then `finish.sh`, which must pass. Look at a few frames of `final.mp4`.
6. **Link.** `publish_file.sh final.mp4 slug` prints the link to upload from. The link must answer 200 before use.
7. **Log.** Add one line to `LOG.md` on main: date, title, premise, narrator, places, ending, and when it is posted.

Title: under 70 characters, first-person or a plain eerie statement, not clickbait. Description: one or two sentences plus `#shorts #scarystories #horror`. Category 24, not made for kids, labeled as AI-generated on every platform. On Instagram use `#scarystories #horror #creepy` instead.
Never write personal details about the channel owner here. This repository is public.
