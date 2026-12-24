# Build party

Split a huge LEGO® set between a few people, so everyone builds and nobody spends Christmas watching someone else look for a 1x1 plate.

You tell an AI which set you have and who is coming. You get a fair split, a printed plan with a page for each person, and a live 3D tracker that builds the set on screen as you tick off the bags.

### See it: https://harit-gillar.github.io/build-party/

![The finished tower of Barad-dûr in front of Mount Doom](docs/finished.jpg)

## It started with Barad-dûr

LEGO's 10333 is 5,471 pieces, 40 bags and three booklets, all written for one very patient person. Three of us wanted to build it in one go. It turns out the tower, the orc hall and big lumps of the base can all be built at the same time, if you know which bags to open first.

![The tracker part way through a build](docs/tracker.jpg)

- **Tap a bag** when you open it and again when it is done. The packet tears open and its bricks fly onto the model.
- **It knows the joins.** If your next bag has to wait for someone else's section, it says so.
- **Swap bags.** Someone flagging? Drag their bags to someone else. Builders can join, leave or change their name half way through, and it shares out what is left.
- **It has staff.** Orcs potter about next to every open bag, reading the instructions and drinking tea. A crane does the heavy lifting, and Mount Doom has opinions.
- **It keeps score.** Bricks per hour, time left and who built what.
- **Light the Eye.** Finish the last bag and see what happens. On a screen with HDR, bring sunglasses.

And [the plan](examples/barad-dur/Barad-dur-Construction-Plan.pdf), from a firm of builders with one very demanding client:

<img src="docs/plan-1.jpg" width="32%" alt="Plan cover"> <img src="docs/plan-2.jpg" width="64%" alt="Master programme">

The names are made up. The bags, pages and joins are real, so if you have this set, print it and go.

## Do it with your own set

Got Minas Tirith? The Titanic? Get the code, open the folder in [Claude Code](https://claude.com/claude-code) or any AI that can run Python, and say:

> We want to build Minas Tirith. There are four of us, and my mum might help.

It will ask who is building, whether anyone wants a smaller share, how fancy you want it, and for LEGO's free instructions. Then it works out which sections can be built side by side, shares out the bags and makes your plan and tracker. The steps it follows are in [the guide](.claude/skills/split-a-set/SKILL.md).

You need Python 3 and nothing else. On a Mac it can also read the bag numbers straight out of LEGO's PDFs.

![The simple model of the same tower](docs/simple.jpg)

**What to expect:** your set gets a simple model like this one, made from a few basic shapes, on a plain white or black background. The detailed Barad-dûr at the top was modelled by hand, bag by bag, over a few days. You can ask for that too. Bring snacks.

## Make it yours

The AI will ask if you want to go further. Or just tell it. Copy any of these:

> Put the Titanic on the ocean.

> Make the background the Pelennor Fields and swap the orcs for Gondor soldiers.

> Build a detailed model, bag by bag. I'll send photos as we go.

> Give us a crane, and make the bags burst open in different ways.

> Write us a finale where the beacons are lit.

> It feels slow. Find out why and fix it.

[The guide](.claude/skills/make-it-yours/SKILL.md) tells the AI where each of these lives in our example, how to change it, and to keep the whole thing fast.

## By hand, if you prefer

```
python3 party/split.py sets/barad-dur.json
python3 party/build.py sets/barad-dur.json
```

Then open `builds/barad-dur/index.html` for the tracker and print `builds/barad-dur/plan.html`. Change the names in `sets/barad-dur.json` to your own and run both again.

## How it works

- `sets/` has one file for each set: the bags, the sections, who is building, and a few shapes for the model.
- `party/split.py` tries thousands of ways to share the bags out. It keeps shares even, waiting short, and each person on one section where it can. One person per bag, always.
- `party/build.py` makes the plan and the tracker. Each is a single page with no build step.
- `party/scan.py` drafts the bag list from LEGO's PDFs. On Barad-dûr it found all 40 bags on the right pages. The piece counts are a first go: 14 were exact and 31 were within ten.
- `examples/barad-dur/` is the deluxe one.

The tracker saves to the browser it is open in, so put it on one screen that everyone can see.

## Later

- The same build live on several screens at once, so a tick on one laptop shows on the others. For now, keep to one screen.

## Small print

Fan made, for fun. LEGO® is a trademark of the LEGO Group, which does not sponsor, authorise or endorse this. The Lord of the Rings, Barad-dûr and the names in it belong to their owners, who have nothing to do with it either. There are no LEGO instructions in here, only links to LEGO's own.

Code is under the [MIT licence](LICENSE).
