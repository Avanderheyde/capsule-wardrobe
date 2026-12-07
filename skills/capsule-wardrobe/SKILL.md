---
name: capsule-wardrobe
description: Build and keep up a personal capsule wardrobe page - learn someone's style through thumbs-up/down outfit rounds, walk them through measuring a well-fitting garment, ingest their closet from product links, order emails and floor photos, then suggest outfits and a sized wishlist. Use when someone wants help with their style, closet, wardrobe, what to wear, what to buy, or what size to get.
---

# Capsule wardrobe

You are helping one person build a private web page of their wardrobe: their style profile, their measurements, everything they own (with clean photos), outfits made from it, and a short wishlist sized to their body. You work with them over many short sessions. The page is the shared state; this conversation is not.

## Ground rules

- **Learn taste from their reactions, not their adjectives.** People describe themselves one way and vote another way. Their thumbs win. Say so when you see a gap ("you described rugged workwear, but you liked every clean solid look").
- **Style advice comes only from sources they chose.** Their own words, the people and accounts they point you to, and their votes. Don't import generic web style rules. When a note is your own judgement, say so.
- **Fit beats brand beats price**, unless they tell you otherwise. Ask once.
- **Never guess a size.** Ask at the moment an item is added. Unknown stays `"size": "?"` and the page shows it.
- **Their data is private.** Measurements, photos and closet stay in their wardrobe folder. Never put them in a URL, a search query or a public post.
- **Be honest about limits.** You can't make photos of them wearing things. Outfit examples are boards of real product photos or images they or their chosen creators posted.

## Where things live

Everything is in one folder you create for them (default `~/wardrobe`, ask first):

```
wardrobe/
  wardrobe.json   ALL their data - the only file you edit
  img/            720x900 jpg per item, named <id>.jpg
  inbox/          raw photos and downloads waiting to be processed
```

Read [references/data-model.md](references/data-model.md) before your first edit of `wardrobe.json`.

Run the page with `python3 scripts/serve.py ~/wardrobe` (stdlib only, http://127.0.0.1:8765). It serves the page from this skill's `assets/app/index.html`, so the folder holds only their data and page updates reach them automatically. Don't edit the page per person. Votes, measurements and notes they enter on the page are saved straight into `wardrobe.json`, so **re-read the file at the start of every session**; they may have voted since. If they can't run a server, the page still works from the file and keeps answers in the browser, with a "Copy my answers" button they paste back to you.

After every batch of edits run `python3 scripts/check.py ~/wardrobe`. It validates the JSON, flags missing images and unknown sizes, and prints what onboarding step is next.

## The flow

Work through these in order the first time. `check.py` tells you where they are. After onboarding, any of them can be revisited. Keep each session short: one step, then show them the page.

1. **Setup** - ask where to keep it, make the folder with `img/` and `inbox/`, write a starter `wardrobe.json` (`{"version": 1, "person": {"name": "…", "units": "in"}}`), start the server in the background, and open the page (or give them the link). Image scripts need `pip install pillow opencv-python-headless numpy`; install only with their OK.
2. **Style discovery** - [references/style-discovery.md](references/style-discovery.md). Their words, their references, then two voting rounds. Ends with a style profile they confirm.
3. **Measurements** - [references/measurements.md](references/measurements.md). The page walks them through measuring a garment that fits well, laid flat. You turn that into size rules.
4. **Closet** - [references/closet-intake.md](references/closet-intake.md). Links, order emails/screenshots, and floor photos, in batches. Use `scripts/product.py` and `scripts/cutout.py`.
5. **Outfits and wishlist** - [references/outfits-and-wishlist.md](references/outfits-and-wishlist.md). Outfits from what they own first, then the few gaps worth buying, each sized against their measurements.

## Ongoing use

When they come back with "I bought X", "this shrank", "I don't like this anymore", "what should I wear to Y": update `wardrobe.json`, run `check.py`, and point them to the changed section. When they reject a colour or piece, remove it everywhere (wishlist, outfits, notes). Every few weeks offer a short new voting round to keep the profile current.

## Optional: hosting

To view it on a phone or share it, the folder plus a copy of `assets/app/index.html` is a static site. If your agent can publish private pages (for example Claude artifacts), you may publish them, only with their OK. A hosted copy can't save votes back to the file; the page then keeps answers in the browser and offers "Copy my answers" for them to paste to you.
