# Capsule Wardrobe

An agent skill that builds you a private page of your wardrobe: what your style actually is, measurements that predict fit, everything you own with clean photos, outfits from what you already have, and a short wishlist where every size is checked against you.

Works with any agent that supports [Agent Skills](https://agentskills.io): Claude Code, Codex, GitHub Copilot, Gemini CLI, Cursor, OpenCode, Windsurf and more.

## How it works

1. **Style.** Describe your style in your own words, and point to people whose style you'd copy. Then vote 👍 🤷 👎 on about 16 outfits, and on a second, narrower round. Your votes count more than your description: most people like something a little different from how they describe themselves. You confirm the style profile before anything gets recommended.
2. **Measure.** Lay the tee and the jeans that fit you best flat on a table and measure them. The page shows you where. These numbers line up with the "laid flat" size tables many brands publish, so a size can be checked instead of guessed.
3. **Closet.** Send product links, order emails or screenshots, or photos of things laid on the floor. Your agent pulls the official photo, or cuts your photo out onto white, and asks for any size it can't find.
4. **Outfits and wishlist.** Outfits made from what you own come first. Then a few pieces worth buying, each one shown with the outfits it unlocks and the reason for its size.

Everything stays on your computer in one folder: a `wardrobe.json` and your photos. The page runs on a small local server (Python standard library only), and what you type or vote on the page is saved to that file for your agent to read.

## Install

<details>
<summary><strong>Claude Code</strong></summary>

```bash
claude plugin marketplace add Avanderheyde/capsule-wardrobe
claude plugin install capsule-wardrobe@capsule-wardrobe
```

</details>

<details>
<summary><strong>Codex</strong></summary>

```bash
codex plugin marketplace add Avanderheyde/capsule-wardrobe
codex plugin add capsule-wardrobe@capsule-wardrobe
```

</details>

<details>
<summary><strong>GitHub Copilot</strong> (CLI and VS Code)</summary>

```bash
copilot plugin marketplace add Avanderheyde/capsule-wardrobe
copilot plugin install capsule-wardrobe@capsule-wardrobe
```

In VS Code, run **Chat: Install Plugin From Source** and enter `https://github.com/Avanderheyde/capsule-wardrobe`.

</details>

<details>
<summary><strong>Gemini CLI</strong></summary>

```bash
gemini skills install https://github.com/Avanderheyde/capsule-wardrobe.git --path skills/capsule-wardrobe
```

</details>

<details>
<summary><strong>Cursor, OpenCode, Windsurf, Amp and others</strong></summary>

```bash
npx skills@latest add Avanderheyde/capsule-wardrobe
```

Add `-a <agent>` to pick the agent, or leave it off to choose from a list. To update, run `npx skills@latest update`.

</details>

<details>
<summary><strong>Anything else</strong></summary>

Copy `skills/capsule-wardrobe/` into your agent's skills folder, or point your agent at `skills/capsule-wardrobe/SKILL.md`.

</details>

## Start

Tell your agent something like:

> Help me build my capsule wardrobe.

It will ask where to keep your wardrobe folder (default `~/wardrobe`), start the page, and walk you through the five steps. Come back any time with "I bought…", "this shrank", "what should I wear to…", or "give me another voting round".

## What you need

- Python 3.9 or later. The page and server use only the standard library.
- For photo tools: `pip install pillow opencv-python-headless numpy`. Your agent will ask before installing them.
- A tape measure, or a piece of string and a ruler.
- Optional: a browser tool in your agent (for example Claude in Chrome, or a Playwright or Chrome DevTools MCP). With one, your agent can read product pages that block scripts, open size guides, and, if you agree, read your order history on stores you're signed into to fill your closet quickly. Without one, you paste links and image addresses yourself.

## See it first

```bash
python3 skills/capsule-wardrobe/scripts/serve.py skills/capsule-wardrobe/assets/demo
```

Then open http://127.0.0.1:8765. The demo uses drawn shapes instead of real product photos.

## Privacy

Your measurements, photos and closet never leave your wardrobe folder unless you choose to publish them. The skill tells the agent not to put personal details in URLs or searches, and to keep prices paid, order numbers and addresses out of the file. Product lookups contact only the store pages you send.

## Limits

- Agents can't create photos of you wearing things. Outfit boards for voting are built from real product photos, or from posts you and your chosen creators shared.
- Instagram, TikTok and Pinterest usually block agents. Send links to specific posts plus screenshots.
- Many brands publish only body-size charts, not garment measurements. When that happens, the wishlist card says so instead of pretending to an exact fit.

## License

MIT
