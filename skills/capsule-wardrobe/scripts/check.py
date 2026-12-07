#!/usr/bin/env python3
"""Check a wardrobe folder and say what to do next.

Usage: python3 check.py <wardrobe folder>

Exits 1 on errors (bad JSON, duplicate ids, broken references). Warnings don't fail.
"""
import json, os, sys

CATS = {"Tops", "Layers", "Outerwear", "Bottoms", "Shoes", "Accessories"}
STATUS = {"core", "rotation", "check", "retire"}


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    folder = os.path.abspath(os.path.expanduser(sys.argv[1]))
    path = os.path.join(folder, "wardrobe.json")
    try:
        with open(path, encoding="utf-8") as f:
            W = json.load(f)
    except FileNotFoundError:
        sys.exit(f"ERROR no wardrobe.json in {folder}")
    except json.JSONDecodeError as e:
        sys.exit(f"ERROR wardrobe.json is not valid JSON: {e}")

    err, warn = [], []

    def img_ok(where, p):
        if not p:
            warn.append(f"{where}: no image")
        elif not p.startswith(("http://", "https://")) and not os.path.isfile(os.path.join(folder, p)):
            err.append(f"{where}: image file not found: {p}")

    S = W.get("style", {})
    closet, wish, outfits = W.get("closet", []), W.get("wishlist", []), W.get("outfits", [])

    board_ids = []
    for r in S.get("rounds", []):
        for b in r.get("boards", []):
            board_ids.append(b.get("id"))
            img_ok(f"board {b.get('id')}", b.get("img"))
    for ids, what in ((board_ids, "board"), ([x.get("id") for x in closet], "closet"), ([x.get("id") for x in wish], "wishlist")):
        dup = {i for i in ids if ids.count(i) > 1}
        if dup:
            err.append(f"duplicate {what} ids: {', '.join(map(str, dup))}")
        if None in ids:
            err.append(f"a {what} entry has no id")

    for x in closet:
        w = f"closet {x.get('id')}"
        if x.get("cat") not in CATS:
            warn.append(f"{w}: category {x.get('cat')!r} is not one of {sorted(CATS)}")
        if not x.get("type"):
            warn.append(f"{w}: no sub-type")
        if x.get("status") not in STATUS:
            warn.append(f"{w}: status {x.get('status')!r} should be one of {sorted(STATUS)}")
        img_ok(w, x.get("img"))
    for x in wish:
        img_ok(f"wishlist {x.get('id')}", x.get("img"))
        if not x.get("size"):
            warn.append(f"wishlist {x.get('id')}: no recommended size")

    cids, wids = {x.get("id") for x in closet}, {x.get("id") for x in wish}
    for o in outfits:
        for r in o.get("items", []):
            ok = r[5:] in wids if r.startswith("wish:") else r in cids
            if not ok:
                err.append(f"outfit {o.get('id')}: unknown item {r}")

    unknown = [x.get("id") for x in closet if x.get("size") in (None, "", "?")]

    # progress
    M = W.get("measurements", {})
    votes = S.get("votes", {})
    unvoted = [b for b in board_ids if b not in votes]
    steps = [
        ("Describe style + references", bool(S.get("description", "").strip()) and bool(S.get("references"))),
        ("Round 1 of outfit boards written", bool(board_ids)),
        ("All boards voted", bool(board_ids) and not unvoted),
        ("Style profile confirmed", bool(S.get("profile", {}).get("confirmed"))),
        ("Top + bottom measured", bool(M.get("top", {}).get("chest")) and bool(M.get("bottom", {}).get("waist"))),
        ("Size rules written", bool(W.get("size_rules"))),
        ("Closet has 15+ pieces", len(closet) >= 15),
        ("Outfits from owned pieces", any(not any(r.startswith("wish:") for r in o.get("items", [])) for o in outfits)),
        ("Wishlist", bool(wish)),
    ]

    print(f"{len(closet)} closet · {len(outfits)} outfits · {len(wish)} wishlist · {len(board_ids)} boards ({len(board_ids) - len(unvoted)} voted)")
    for name, done in steps:
        print(f"  [{'x' if done else ' '}] {name}")
    nxt = next((n for n, d in steps if not d), None)
    print(f"NEXT: {nxt}" if nxt else "NEXT: onboarding done - keep it current")
    if unknown:
        print(f"SIZES UNKNOWN ({len(unknown)}): {', '.join(unknown)}")
    for w in warn:
        print("WARN", w)
    for e in err:
        print("ERROR", e)
    sys.exit(1 if err else 0)


if __name__ == "__main__":
    main()
