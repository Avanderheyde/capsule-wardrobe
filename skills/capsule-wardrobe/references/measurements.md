# Measurements

Goal: numbers you can compare directly with the garment measurements brands publish, plus a few size rules ("tees L, jeans 32x32").

## Why garment measurements, not body measurements

Body measurements need a second person and a fit guess on top. A shirt that already fits them, laid flat, gives the answer directly: if a new shirt's flat chest is within half an inch of theirs, it'll fit the same. Brands that publish **garment** tables (often "laid flat" or "product measurements") can be checked exactly. Brands that only publish **body** charts can't; say so on the wishlist card.

## What to ask for

Point them to the Measure section of the page. It has a diagram for each number and saves as they type. Tell them:

- You need a tape measure (or a string and a ruler), a flat table, and 10 minutes.
- Pick the **best-fitting** tee or shirt and the **best-fitting** jeans or trousers you own. Not the newest; the one you'd buy again.
- Lay it flat, smooth it, don't stretch it. Measure across the front only (the page says "flat"; don't double it).

### Top (laid flat)

- **Chest:** armpit seam to armpit seam, straight across.
- **Length:** highest point of the shoulder (where the collar meets it) straight down to the hem.
- **Shoulder:** shoulder seam to shoulder seam across the back.
- **Sleeve:** shoulder seam to cuff. Note if they measured from the centre back neck instead; custom shirt makers use that.

### Bottom (laid flat, buttoned)

- **Waist:** across the top of the waistband.
- **Front rise:** crotch seam up to the top of the waistband.
- **Thigh:** 1 inch below the crotch, straight across one leg.
- **Inseam:** crotch seam down to the hem along the inside.
- **Leg opening:** across the hem.

### Body basics

Height, weight, shoe size, and optionally chest and waist measured on the body. Plus free text: sizes they usually buy at brands they know, and fit problems (big thighs, long arms, short torso, broad shoulders).

If they have saved measurements from a custom shirt maker or tailor, ask for those; they're the best data you'll get. Record what each number means.

## Turning it into size rules

Write `size_rules`: one line per garment type with the size and the reason. Examples:

- Tees: L (their best tee is 22" flat; most L tees are 21.5-22.5")
- Jeans: 32x32 straight (waist 16.25 flat; slim cuts fail at the thigh)
- Shoes: US 11 (10.5 in loafers that run long)

Knits can run 0.5-1" smaller in the chest than wovens and still fit. Oversized cuts: compare length and shoulder, not chest.

For every wishlist item, compare the brand's garment table with their numbers and put the comparison in `size_why`. If the brand only has a body chart, write that.
