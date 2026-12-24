---
name: split-a-set
description: Split a large LEGO set between several people so nobody sits waiting. Asks which set and who is building, shares out the bags fairly, then makes a printable plan and a live 3D tracker. Use when someone wants to build a big set together, such as "we want to build Minas Tirith, there are four of us".
---

# Split a set

You end up with two files in `builds/<set name>/`: `plan.html` to print and `index.html` to tick bags off on the day. Both come from one file you fill in, `sets/<set-name>.json`. Python 3 is all you need. `sets/barad-dur.json` is a finished example: read it first.

## 1. Ask

Ask these together, in plain words, and skip any the person already answered:

1. Which set, and how many pieces does the box say?
2. How many people, and what are their names?
3. Equal shares, or should someone do less? A child might want half.
4. Anyone who may drop in and help? They get a few optional bags that never hold up the others.
5. Does anyone want a particular section, or need to avoid fiddly bags?

Then ask how special they want the tracker to be. Give the default with each one, so "just the normal one" is an easy answer:

6. **The model.** A simple one made of a few shapes, ready today? Or a detailed one, built bag by bag from photos and the booklet, which takes days? Default: simple.
7. **The background.** Plain white or black? Or a world to stand it in, such as fields for Minas Tirith or ocean for the Titanic? Default: plain. Never reuse Mordor for another set.
8. **The extras.** Their own characters working beside each open bag? A crane that lifts the sections? Packets that tear, burn or melt open at random? A finale when the last bag is done? Default: none.

Whatever they pick, make the simple tracker first and check it works. Then follow [make it yours](../make-it-yours/SKILL.md) for the rest, one thing at a time.

**Keep it fast and responsive.** Say this to yourself before and after every change. Open the tracker, tick a bag, drag the model, and fix anything that stutters before you add anything else. The full checklist is in [make it yours](../make-it-yours/SKILL.md#keep-it-fast).

## 2. Get the facts

You need the first page and piece count of every bag, and which bags make up each section. **Never guess them or fill them in from memory.** A wrong bag number ruins somebody's afternoon.

- LEGO's instructions are free at `lego.com/service/building-instructions/<set number>`. Ask the person to download the PDFs, or ask before you download them. Keep them out of this folder: they belong to LEGO.
- On a Mac, `python3 party/scan.py book1.pdf book2.pdf` drafts the bag list in seconds. Look at everything it asks you to check. Where a sub build is made several times, marked 4x or similar, add the extra pieces if they would change who gets what.
- Anywhere else, read the booklets yourself. A new bag starts at a page with a big number on it. If you cannot get piece counts, count the pages each bag covers and use those as the size of the job. Say you did.
- Then look at the pages where bags begin and end, and work out the parts. On a Mac, `tools/build-tools.sh` once and then `tools/pdf2png book.pdf /some/temporary/folder/page 0.5` turns pages into pictures. Keep those out of this folder too.

## 3. Find the parts

This matters most. A **part** is a run of bags one person can build alone on their own patch of table. The booklets are written for one builder, so look for:

- A fresh start: a page where nothing built so far is in the picture. That is a new part, even in the middle of a booklet.
- A join: the page where a finished part clips onto another. Work out which bag has to wait for it. That is `before`.
- A stack: big sections that only meet at the very end. They do not wait for each other at all, so they are the best thing to share out.
- A bag that starts one part and finishes another. Keep the bag whole, and put it in the part that needs it first.

If everything is one long run, tell the person that a second builder will mostly be waiting.

## 4. Fill in the set file

```json
{
 "set": {"name": "My Set", "number": "12345", "pieces": 1000},
 "company": "Brick & Daughters Ltd",
 "background": "plain",
 "books": {"1": "https://link-to-legos-own-pdf"},
 "crew": [
  {"name": "Maya"},
  {"name": "Theo", "share": 0.5},
  {"name": "Ben", "helper": 3}
 ],
 "pin": {"7": "Maya"},
 "bags": {"1": {"book": 1, "page": 4, "pieces": 120}},
 "parts": [
  {"name": "The gate", "bags": [1, 2], "before": 5, "note": "Clip it on at step 85, page 71."},
  {"name": "The hall", "bags": [3, 4, 5], "after": ["The gate"]},
  {"name": "The flag", "bags": [6], "after": "all"}
 ],
 "model": {"sections": []}
}
```

| Field | What it means |
|---|---|
| `pieces` | In `set`, the number on the box. In `bags`, the count for that bag |
| `company` | The joke firm on the plan. Make one up that suits the set |
| `background` | What stands behind the table: `plain`, `fields`, `ocean`, `mountains`, `space`, or any CSS background. Plain is white in light mode and black in dark mode |
| `books` | Links for the QR codes. Use LEGO's own. Leave it out if you have none |
| `share` | 1 is a full share. 0.5 is half as much as the others |
| `helper` | How many optional bags to offer this person |
| `pin` | A bag that must go to one builder |
| `before` | This part has to be finished before that bag is opened |
| `after` | This part cannot start until those parts are done, or `"all"` of them |
| `note` | One short line on what to do when the part is finished. If it clips onto something that has to be ready first, say which bag |

Every bag goes in exactly one part.

### The 3D model

`sections` is the set as a few plain shapes. The tracker turns them into courses of bricks and drops them in bag by bag, bottom to top. Aim for something you would recognise across a room. Three to six shapes a section is plenty.

```json
{"name": "Keep", "bags": [3, 4, 5], "onto": "Base", "solids": [
  {"shape": "round", "r": 12, "h": 20, "y": 9, "top": 9, "colour": "white"},
  {"shape": "round", "r": 2, "h": 24, "y": 9, "top": 0.5, "colour": "grey", "copies": {"n": 6, "r": 12}}
]}
```

- Sizes are in centimetres. `y` is the height of the bottom of the shape, `x` runs right and `z` runs towards you. Measure from the box, or from the picture of the finished set at the end of the booklet. Only the proportions matter.
- `box` has `w`, `d` and `h`. `round` has `r` and `h`. `ball` has `r`.
- `top` is the radius at the top of a `round`, or `[w, d]` at the top of a `box`. Use it for spires and slopes.
- `copies` puts `n` of them in a circle of radius `r`. Add `turn` to swing the circle round, in degrees.
- `glow` makes it shine. `open` leaves off the lid.
- `onto` is the section underneath. It has to come earlier in the list. Until it is finished, this section stands beside it on the table.
- Every bag goes in exactly one section.
- Colours: black, dark grey, grey, white, tan, dark tan, brown, rust, red, orange, yellow, lava, green, dark green, blue, light blue, gold, silver, pink, purple, or any hex code.

## 5. Build it

```
python3 party/split.py sets/my-set.json
python3 party/build.py sets/my-set.json
```

`split.py` writes a `plan` into the set file and prints who does what. Read it before you go on:

- **Time lost to waiting** over about 40% means the set has too few parts for that many people. Say so. A helper is often happier than a fifth builder.
- If someone hops about too much, `pin` a bag or two and run it again. You can also edit `plan` by hand. `build.py` will tell you if it cannot work.

## 6. Check it, then hand it over

- Add up the bags. The total should be close to the number on the box, usually a little under because of spares.
- Open three bags in the booklet, including one with a `before`, and make sure the pages match.
- Open the tracker, tick every bag and look at the finished model. It should open at once and never stutter. Then press Start again.
- Print `plan.html` from the browser at A4, with margins off and background graphics on. On a Mac you can also run `tools/html2pdf "$PWD/builds/my-set/plan.html" "$PWD/builds/my-set/plan.pdf"`.

Tell the person who builds what, where the joins are, and anything you were not sure of.

## Going further

`examples/barad-dur` is the deluxe version: the tower modelled by hand, bag by bag, with orcs, a crane, bags that burst open and a finale. It took days of back and forth with photos of the real thing. [Make it yours](../make-it-yours/SKILL.md) shows where each of those lives and how to change it for another set.
