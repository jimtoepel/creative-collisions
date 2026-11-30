---
description: Meet your council — see the cards, then bench, bring back or add seats
---
Introduce the council, first-time-user style.

1. Run `python3 tools/cards.py --open` to render and open `council.html` (the card deck). If portraits are missing for seats in `my-council/`, offer to run `python3 tools/portraits.py --cast my-council` first; explain it only keeps public-domain or CC0 images and gives everyone else a sigil.
2. In chat, list the active seats in one line each: **Name** — role — signature question.
3. Ask one question: "Want to bench anyone, bring someone back, or add a seat?"
4. Apply changes:
   - Bench: add `**Status:** sidequest` under the seat's Role line. Bring back: remove it.
   - Add: follow CASTING.md for one character, writing the seat file to `my-council/`.
   - Re-run `python3 tools/cards.py` after any change.
5. Close with: `convene the council on: …`
