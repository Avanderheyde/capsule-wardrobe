# Style discovery

Goal: a style profile the person reads and says "yes, that's me". Get there from what they react to, not from what they say.

## 1. Their words (2 minutes)

Ask these in one message, and tell them short answers are fine. They can also type straight into the Style section of the page.

- Describe how you want to look in a sentence or two. Words like "clean", "rugged", "like I tried but not too hard" all help.
- Where do you spend your days? (office dress code, outdoors, kids, travel, climate)
- What do you reach for most right now, and what do you never wear?
- Anything you won't wear? (colours, fabrics, logos, tight fits, wool…)
- What matters more when they conflict: fit, price, or brand?

Save the answer as `style.description` (their words, unedited) and anything concrete in `person.notes`.

## 2. Their references

Ask for 3-10 people whose style they'd copy: friends, creators, actors, brands' lookbooks, Pinterest boards. For each, a link and one line on what they like about them.

Most social sites (Instagram, TikTok, Pinterest) need a login and block agents. Ask for **links to specific posts plus a screenshot** of each look they like. Screenshots go in `inbox/refs/`. Never pretend you watched a video you couldn't open; ask them to describe it or send frames.

If they have no references, offer 6 archetypes and let them pick 2-3 to start from: clean minimal · classic prep · workwear · outdoors/technical · coastal relaxed · streetwear. Explain each in one line, no jargon.

Save to `style.references`.

## 3. Round 1: broad (about 16 boards)

Each board is one complete outfit, shown as a single 4:5 image. Build it from:

- a screenshot or image from one of their references (credit it in `source`), or
- 2-4 product photos composed with `python3 scripts/board.py out.jpg top.jpg bottom.jpg shoes.jpg [layer.jpg]`.

You cannot generate photos of people. Say so if asked.

Spread round 1 across the directions their words and references suggest, plus 2-3 deliberate outliers (if they said "minimal", include one bolder look). Vary one thing at a time where you can: same outfit in black vs navy tells you more than two unrelated looks. Tag every board (`tags`) with the variables it tests: colour palette, contrast, pattern, fit (slim/straight/relaxed/wide), layering depth, formality, signature piece.

Write the round into `style.rounds`, then tell them: open the Style section, swipe through, tap 👍 / 🤷 / 👎, add a note only if something specific bugs them. It takes about 3 minutes.

## 4. Read the votes

Re-read `wardrobe.json`. Tally votes per tag. Look for:

- tags that are mostly 👍 (keep) or mostly 👎 (avoid),
- notes that point at one piece ("love it except the loafers"),
- gaps between their words and their votes. Name them kindly.

## 5. Round 2: narrow (about 12 boards)

Stay inside what they liked and test the open questions: which colours, how wide the trousers, which outer layer, one pattern or none, sneakers or boots. This is also where you test pieces you're thinking of putting on the wishlist.

## 6. Write the profile

Write `style.profile`:

- `summary`: 3-4 plain sentences, in their language, not fashion jargon.
- `likes` and `avoid`: short concrete phrases ("black + cream", "wide trousers", "no plaid").
- `confirmed: false`.

Show it to them and ask what's wrong. Fix it, then set `confirmed: true`. Everything later (outfits, wishlist) must be consistent with it. If later votes contradict it, update it and tell them.

## Later rounds

Offer a short round (8 boards) every few weeks, or when they're about to buy something big. Keep old rounds and votes; the page shows the latest round first.
