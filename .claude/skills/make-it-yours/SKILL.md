---
name: make-it-yours
description: Turn the plain build tracker into something special for one set. Covers a detailed model built bag by bag, a world behind the table, characters, a crane, bags that burst open and a finale. Use when someone wants more than the simple tracker, such as "make the background the Pelennor Fields and swap the orcs for Gondor soldiers".
---

# Make it yours

Do `split-a-set` first. The plan and the simple tracker have to work before any of this, because they are what people need on the day.

Then ask what they want from the list below. Do one thing, show it, and ask before starting the next. Say how long each is likely to take and never promise the big one for tonight.

| They want | Where to start | Size of the job |
|---|---|---|
| A different background | `background` in the set file | One line |
| Their own background | A CSS background, or a picture they own | Small |
| A joke company, builder titles | `company` in the set file, `TITLE={` in the example | Small |
| Bags that tear, burn or melt open | The example's packets | Medium |
| A finale | The example's finale | Medium |
| Characters by the open bags | The example's orcs | Medium |
| A crane that lifts sections into place | The example's crane | Medium, and it needs a model with sections |
| A detailed model, bag by bag | Photos and the booklet | Days |

## Keep it fast

This comes before every other rule here. A slow tracker gets closed. **Check it after every change, not at the end, and tell the person what you measured.**

- The page, the ticks and the clock work before the 3D arrives. Load the model after the first paint, and build it in steps with a pause between them.
- Turning the model, ticking a bag and dragging one must feel instant. Aim for a frame every 16 ms, and treat anything over 50 ms as a bug.
- Use one `InstancedMesh` for each shape of brick, never one mesh for each brick.
- Make nothing new inside the frame loop. Reuse vectors, colours and matrices.
- Draw pictures, prints and backgrounds once and keep them. Keep big pictures small: under 300 KB each.
- No shadows. They cost the most and add the least.
- Stop work nobody can see: hidden tabs, finished animations, characters who are off screen.
- Respect reduced motion, and give every long animation a Skip button.
- Test with every bag done, on the slowest laptop that will be in the room, with sound on. Then test on a phone.

If a new idea makes it slower and you cannot fix that, take the idea out and say so.

## Backgrounds

Plain white in light mode and plain black in dark mode is the default. Leave it there unless they ask.

In the set file, `"background"` can be `plain`, `fields`, `ocean`, `mountains` or `space`. Each has a day and a night version. It can also be any CSS background, such as `"linear-gradient(#9cc4e8, #f3e9d2)"`.

Suggest one that suits the set: fields for Minas Tirith, ocean for the Titanic, space for a star ship. To draw a new one, copy an entry in `SCENES` in `party/tracker.html` and change the colours and the height of the hills, and add its name to `SCENES` in `party/build.py`.

Draw it yourself or use a picture they own. Never use a film still.

`examples/barad-dur` goes further: `const mor=` is a single flat picture behind everything with moving lava, and `const erupt=` sets the volcano off. Copy that idea only if a still picture is not enough.

## A detailed model, bag by bag

Be honest first. Ours took days, thousands of bricks and a lot of photos.

1. **Ask for** the booklets as PDFs, photos of the real build as it grows, and one straight photo from the front, side and back. Use them to look at. Do not put them in this folder.
2. **Measure** the finished set in centimetres. Fix the big outline first: width, depth, height, and the height of each floor.
3. **Do one bag at a time**, in the order they are built. Look at the page before the bag starts and the page after it ends. What appeared in between is that bag. Place those pieces, compare with the picture, then move on.
4. **Get the outside right** before the inside. Silhouette, then colour, then texture. Nobody can see the back of the pantry.
5. **Show the person** every few bags, from the same angle as their photo.

In the example, every piece is one call: `add(shape, bag, x, y, z, turn, width, height, depth, colour)`. Search for `const add=(k,bag`. Helpers above and below it lay whole walls, rings, floors, posts and rocks. The shapes are listed at `const L={brick`. Every piece knows its bag, so ticking, unticking, highlighting a builder and the timelapse all work without extra code.

The set's own figures are one call each to `const figure=(`. True sizes, for a brick 0.8 cm wide: legs 1.6 cm wide, a head about 1 cm.

## Features to borrow from the example

`examples/barad-dur/index.html` is one long file. Search for these words to find each part. Copy what you need into your own tracker in `builds/`, and leave the example as it is.

| Feature | Search for | What to change |
|---|---|---|
| Bags, pages, pieces | `const BAGS=` | All of it |
| Who builds what, and the joins | `const FIRST=`, `const NEED=`, `const NOTE=` | All of it |
| Which bags make which section | `secOf=`, `HOME=` | All of it. Ours has four sections |
| Characters | `const KIT=` (colours and hats), `const orc=seed`, `const pose=(` (what they do all day) | Colours, faces and jobs. Gondor soldiers are the same bodies in silver and black |
| Folded place cards | `const card=(` | Nothing |
| Crane | `RIG={}` (ropes and beam), `const ways=` (what goes where), `const crane=(` | `ways` only. It works out a height that clears everything by itself |
| Packets | `const WAYS=` (the mix), `({burn(){` (one drawing for each), `const NOISE=` | Add your own: a wave for the Titanic, a horn blast for Gondor |
| Volcano and winged beast | `const erupt=`, `const beast=` | Swap for eagles, gulls or fireworks |
| Finale | `async function finale()` (the running order), `const act1=` (what the model does) | The story. Keep Skip |
| Extra bright light on HDR screens | `const HD=` | Where it sits. It does nothing on ordinary screens |
| Finished sheet | `async function drawSheet()` | Names, titles, crest |
| Sounds | `clicks(`, `const drum=` | All made in code, so there are no files to load |

Some of these lean on each other. The packets, characters and crane read the model's sections, so bring over the detailed model's section code first or write a small stand in.

## A finale worth waiting for

Ours goes dark, the drums start, the camera climbs the tower while each builder gets a credit, the crane lowers the last piece, there is a breath of silence, and then it lights. For another set, keep that shape and change the story:

1. Lights down, one sound.
2. Everyone's name, over the part they built.
3. The last piece goes on.
4. Silence.
5. The big moment. The beacons of Gondor. The Titanic's lights and horn.
6. The finished sheet with the names on it, ready to save.

Under forty seconds.

## Before the day

- Tick every bag, watch the finale, press Start again.
- Try it on the laptop that will be on the table, plugged in, on the screen it will use.
- Time how long it takes to open. Write the number down and tell them.
