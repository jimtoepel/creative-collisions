# Casting your own council

Your own cast works better than the starter council, because the shorthand is yours. Here's the flow Claude follows when you say **"cast my own council"** (or run `/cast`).

## 1. Name five

Name five characters you **respect** and who **would not agree with each other**. Fictional characters work best: a show, a film, a book, a game. Each needs a page Claude can read (Wikipedia is perfect).

Good casts mix registers: someone who builds, someone who doubts, someone who plays, someone who counts the money, someone who says the quiet part.

> Use them as lenses. Your seats are ways of thinking, not impersonations. If you pick a real public figure, the seat argues from the ideas they're known for and never speaks *as* them.

## 2. Claude reads them

For each name, Claude reads the page and writes a seat file in the same shape as `council/`:

- **Archetype**: one line
- **Brings**: what this lens sees that others miss
- **Blind spots**: what it reliably gets wrong
- **Speech**: how they talk, with two sample lines
- **Tensions**: who in the room they fight with, and why
- **Signature question**: the one question they always ask

## 3. Find the gaps

A working room covers most of these functions. Claude maps your five onto them and names what's missing:

| Function | Starter seat |
|---|---|
| Spark: the stupid idea that's right | Hermes |
| Interrogate: precision, promises, loopholes | Athena |
| Feel: does it move anyone | Orpheus |
| Build: what it takes to make it real | Hephaestus |
| Truth: the thing nobody says | Cassandra |
| Dare: the bold bet | Icarus |
| Cut: scope, deadlines, what dies | Atropos |
| Plan: the next actual step | Ariadne |
| Audience: how it lands with the crowd | The Chorus |
| Mortal stakes: what it costs a life, what episode this is | Odysseus |

Claude suggests 2–3 characters to fill the gaps, or keeps a starter seat in that chair. You pick.

## 4. Tell it what you're working on

One paragraph: the project, what's stuck, and what kind of help you usually ignore. That last part tells the room where to push.

## 5. Go

Seat files land in `my-council/` (git ignores it, so your cast stays private). Then: `convene the council on: …`

## Swapping seats later

Casts should change. When a seat stops surprising you, or starts sounding like a parent you didn't ask for, send it on sidequest and cast someone new. The gap the old seat leaves is part of the room.
