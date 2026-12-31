# Brand characters (owner's choice, 2026-11-05)

3D animated-film style. Every scene that shows a character sends its reference image
(characters/ref/<name>.jpg) to FLUX.2 klein so the character stays the same.

| name in post.md | Persian | reference | how to describe it in a prompt |
|---|---|---|---|
| mahtab | مهتاب | ref/mahtab.jpg | young Iranian female home-care nurse, light-grey loosely draped hijab, navy nurse uniform with mint trim, silver stethoscope, navy medical bag |
| ebrahim | ابراهیم | ref/ebrahim.jpg | young Iranian male nurse, short dark hair, short trimmed beard, navy nurse uniform with mint trim, silver stethoscope, tablet |
| khonejan | خونه‌جان | ref/khonejan.jpg | friendly cartoon house mascot: navy roof, ivory walls, mint square window-eyes, wooden arched door, white gloves, silver stethoscope, red heart balloon |

In post.md a reel scene names its characters with `characters_<n>: mahtab, khonejan`
(up to 4). In image_prompt_<n> refer to them as "the nurse from image 0",
"the house character from image 1", in the same order.
Rules: no text in images; never a real patient; medical scenes stay safe (no needles shown).

## Available poses (characters/cut)
- mahtab: waving with one hand, medical bag in the other
- mahtab-walk: standing with the medical bag, waving (use for walk-in entrances)
- mahtab-phone: smiling, talking on a mobile phone held to her ear (booking / call scenes)
- ebrahim: standing, holding a tablet to his chest
- ebrahim-thumbsup: smiling, thumbs up, tablet in the other hand (approval / "done")
- mahtab-explain: smiling, one open palm raised to the side, no bag (explaining / offering info)
- ebrahim-explain: calm, both open hands in front of chest, tablet under arm (explaining)
- khonejan: waving, heart balloon, stethoscope, wooden door (re-cut 2026-11-07: chimney and balloon string now complete; old cut in cut/archive)
- khonejan-worried: worried, gloved hands on its cheeks, no balloon (problem / opening scenes; use with "mood": "worried")
- khonejan-happy: jumping for joy, both gloved arms raised, door open like a smile, heart balloon (celebration / success; stethoscope not visible in this one)
- ebrahim-point: smiling, pointing up and to the side with his index finger (showing an important point)
- mahtab-clipboard: smiling, holding a blank clipboard against her chest (checklists / information scenes)
- khonejan-thinking: one gloved hand on its chin, eyes looking up, curious (thinking / question scenes; left wall edge slightly rough in the cut)
- ebrahim-walk: walking briskly in side three-quarter view carrying the navy medical bag (entrances / arrival scenes)
- mahtab-wave-both: waving with right hand, bag in left (near-duplicate of mahtab, slightly different head tilt)
- khonejan-surprised: eyes wide, door open like a mouth, gloved hands up beside it, heart balloon (surprise / reveal)
- mahtab-doorbell: pressing a doorbell with one finger, bag in the other hand, three-quarter view (arrival scenes)
- mahtab-laugh: laughing happily with eyes crinkled, one hand on her chest, no bag (reaction / joke scenes)
- ebrahim-relieved: eyes closed, gentle smile, hand on chest, exhaling (relief scenes; slight jagged edge at the cut-out sides)
- khonejan-shy: shy half-closed window-eyes, rosy cheeks, one gloved hand behind its head, no balloon (shy / modest scenes)
- mahtab-sorry: apologetic, one palm raised, gentle regretful smile, no bag (apology / delay scenes)
- ebrahim-doorbell: side view pressing a round doorbell button on a wall panel (button stays in the cut-out), tablet at his side (arrival scenes)
- khonejan-proud: proud grin, heart balloon, stethoscope on the side (hands are not exactly on its hips) (proud / confident scenes)
- mahtab-chair: sitting on a wooden chair, hands on her knees, medical bag on the floor beside her (sitting / listening scenes)
- ebrahim-pharmacy-bag: tablet held to his chest, blank white paper carrier bag hanging from his forearm (pharmacy / supplies scenes)
- khonejan-sleepy-night: sleepy, window-eyes glowing yellow and half shut, one glove rubbing an eye, no balloon (night scenes; no yawn, stethoscope tube not visible)
- mahtab-checklist-point: pointing at a blank clipboard sheet (checklist scenes; sheet restored by hand mask, do not delete this cut)
- khonejan-relieved: eyes closed in a contented smile, glove on its front, heart balloon floating beside it (relief / closing lines like «خیالم راحت شد»; balloon string restored by mask, do not delete this cut)
- khonejan-confused: both gloved arms raised out to the sides in a shrug, curious look, no balloon (confusion / question scenes; eyes are not uneven)
- ebrahim-caution: serious calm look, one open palm out to the side, tablet at his chest (warning / "careful" lines; palm points sideways, not at the viewer)
- mahtab-thinking: finger on her chin, eyes looking up, arms folded, no bag (thinking / question scenes)
- mahtab-bp-monitor: holding a home blood pressure monitor with navy arm cuff in both hands, smiling, no patient (BP / vitals scenes; the small screen shows faint digits, avoid close-ups)
- ebrahim-sorry: apologetic, one palm raised to the side, regretful smile, tablet at his chest (apology / delay scenes)
- mahtab-pointing-up: smiling, one finger pointing up as a reminder, no bag (tips / "one more thing" lines)
- ebrahim-laugh: laughing with eyes closed, hand on his chest, tablet held at his side (reaction / joke scenes)
- khonejan-waving-goodbye: waving with one glove, heart balloon in the other (closing / goodbye lines; near-duplicate of khonejan)
- ebrahim-phone: smiling, talking on a mobile phone held to his ear, tablet in the other hand (call / booking scenes)
- khonejan-pointing: pointing to the side with one glove, heart balloon in the other (presenting info; near-duplicate of khonejan-waving-goodbye in composition)
- mahtab-listening: head tilted, one hand cupped at her ear, kind smile, no bag (listening scenes; hand is close to the hijab)
- mahtab-relieved: eyes softly closed, gentle smile, hand on her chest, no bag (relief / reassurance lines)
- ebrahim-listening: head tilted, hand cupped at his ear, kind smile, tablet under the other arm (listening scenes)
- khonejan-laughing: eyes as joyful arcs, door open in a wide laugh, glove on its front, heart balloon (laughing / joke reactions; the window-eyes become arcs)
- mahtab-sleepy: eyes half-closed, one hand covering a yawn, no bag (sleepy / late-night lines; slightly jagged trouser edges in the cut)
- ebrahim-chair: sitting on a wooden chair, holding a tablet in both hands, no bag (sitting / waiting / reading scenes)

Older versions of replaced cut-outs live in characters/cut/archive (not used by the reels).
Quality notes per run: characters/quality-log.md.

New poses come from characters/pose-backlog.json (scheduled task, Thursdays and Saturdays).
