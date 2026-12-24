# Build party

Splits big LEGO sets between people. When someone names a set or says how many are building, follow `.claude/skills/split-a-set/SKILL.md`. When they want their own model, background, characters or finale, follow `.claude/skills/make-it-yours/SKILL.md`.

- Always ask about the model, the background and the extras. Plain and simple is the default.
- Keep it fast and responsive. Check after every change that the tracker opens at once and never stutters, and fix that before adding anything else.
- Never invent bag numbers, pages or piece counts. They come from LEGO's booklets.
- Never put LEGO's PDFs or pictures in this folder.
- Python 3 standard library only. The Swift tools are optional and Mac only: `tools/build-tools.sh`.
- `examples/barad-dur` is finished. Leave it alone unless asked.
