# For agents

This repo is one skill: `skills/capsule-wardrobe/`. If your agent doesn't load skills automatically, read `skills/capsule-wardrobe/SKILL.md` and follow it when someone asks for help with their style, closet, outfits, what to buy or what size to get.

Working on the repo itself:
- The page is `skills/capsule-wardrobe/assets/app/index.html`, one file, no build step, no dependencies. It must keep working with any `wardrobe.json` that matches `references/data-model.md`, including an empty one.
- Try changes against the demo: `python3 skills/capsule-wardrobe/scripts/serve.py skills/capsule-wardrobe/assets/demo` and `python3 skills/capsule-wardrobe/scripts/check.py skills/capsule-wardrobe/assets/demo`.
- Never commit real people's data or brand product photos. The demo uses drawn shapes on purpose.
