# wardrobe.json

One file holds everything. The page renders whatever is in it; empty sections show the onboarding step instead. A complete example is `assets/demo/wardrobe.json`.

## Who writes what

| Key | Written by |
|---|---|
| `style.description`, `style.references`, `style.votes`, `style.vote_notes`, `measurements` | the person, on the page (the server saves them). You may fill them from chat too. |
| everything else | you |

Never overwrite a key the page writes without reading the file first. Edit with a small script or a careful JSON edit, then run `scripts/check.py`.

## Shape

```jsonc
{
  "version": 1,
  "person": {
    "name": "Sam",
    "units": "in",                 // "in" or "cm" - all measurements use this
    "priority": "fit",             // what wins when they conflict: fit | price | brand
    "notes": "Runs warm, office is business casual, cycles to work"
  },

  "style": {
    "description": "their own words, unedited",
    "references": [ { "name": "@someone", "url": "https://…", "why": "how they wear wide trousers" } ],
    "rounds": [
      {
        "id": "r1",
        "title": "Round 1 · broad directions",
        "intro": "React fast. Thumbs, not essays.",
        "boards": [
          {
            "id": "r1-01",
            "title": "Black and cream, nothing else",
            "img": "img/board_r1-01.jpg",   // local file, or an https image URL
            "pieces": ["black heavyweight tee", "cream pleated trousers", "dark brown loafers"],
            "source": "@someone",            // whose look this is, if any
            "url": "https://…",              // link back to the post or product
            "tags": ["minimal", "contrast", "solid"]
          }
        ]
      }
    ],
    "votes": { "r1-01": "up" },            // up | meh | down
    "vote_notes": { "r1-01": "love it but no loafers" },
    "profile": {
      "summary": "Clean, solid, high-contrast…",
      "likes": ["solid colours", "black + cream"],
      "avoid": ["plaid", "statement jackets"],
      "confirmed": false                    // true once they agree with it
    }
  },

  "measurements": {
    "body":   { "height": "", "weight": "", "chest": "", "waist": "", "hips": "", "shoe": "" },
    "top":    { "garment": "which shirt they measured", "size": "", "chest": "", "length": "", "shoulder": "", "sleeve": "" },
    "bottom": { "garment": "", "size": "", "waist": "", "rise": "", "thigh": "", "inseam": "", "opening": "" },
    "usual":  "free text: sizes they buy at brands they know",
    "fit_problems": "free text: e.g. big thighs, long arms"
  },

  "size_rules": [ { "what": "Tees", "size": "L", "why": "chest 22 flat matches their best tee" } ],

  "closet": [
    {
      "id": "bm-white-tee",          // lowercase, dashes; also the image name
      "cat": "Tops",                 // Tops | Layers | Outerwear | Bottoms | Shoes | Accessories
      "type": "Plain tees",          // sub-type, see list below - required
      "brand": "Buck Mason",
      "name": "Slub Classic Tee",
      "color": "#F2F0EA",            // swatch hex
      "size": "L",                   // "?" if unknown, never guess
      "status": "core",              // core | rotation | check | retire
      "note": "slightly short after drying",
      "url": "https://…",
      "img": "img/bm-white-tee.jpg",
      "photo": "product"             // product | cutout | none
    }
  ],

  "outfits": [
    {
      "id": "o1",
      "name": "Black and cream",
      "line": "the one they'll wear most",
      "items": ["bm-white-tee", "wish:cream-trouser"],   // closet ids, or wish:<id> for wishlist pieces
      "notes": [ { "text": "cuff once, no break", "source": "@someone" } ]
    }
  ],

  "wishlist": [
    {
      "id": "cream-trouser",
      "tier": 1,                     // 1 need now · 2 next · 3 nice to have · 4 backup
      "by": "agent",                 // you | agent  (who suggested it)
      "brand": "…", "name": "…",
      "img": "img/wish-cream-trouser.jpg",
      "price": "$148",
      "url": "https://…",
      "size": "32", "size_why": "waist 16.5 flat vs their 16.25; thigh +0.5",
      "why": "unlocks outfits 1, 3 and 4",
      "fabric": "100% cotton"
    }
  ]
}
```

## Sub-types (`type`)

Use these so the page's second filter row stays tidy. Add a new one only if nothing fits.

- **Tops:** Plain tees, Logo & graphic tees, Henleys, Polos, Long-sleeve tees, Button-ups, Sweatshirts
- **Layers:** Hoodies, Sweaters, Cardigans, Zips, Overshirts, Vests
- **Outerwear:** Coats, Jackets, Rain shells, Puffers
- **Bottoms:** Jeans, Chinos & trousers, Shorts, Joggers
- **Shoes:** Sneakers, Boots, Loafers, Sandals
- **Accessories:** Belts, Hats, Bags, Watches, Other

## Status

- `core` - worn weekly
- `rotation` - situational, worn sometimes
- `check` - probably the wrong size or never worn; find out why
- `retire` - on its way out; keep it listed until it's gone

## Images

`img/<id>.jpg`, 720x900 (4:5), on white or near-white. `scripts/product.py` and `scripts/cutout.py` both produce this. Boards for style rounds may be any 4:5 image; `scripts/board.py` makes one from 2-4 product photos.
