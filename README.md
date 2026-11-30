# creative-collisions

**A board of fictional advisors you can download.** Ten characters who argue in character, so your AI stops agreeing with you.

![The Council: cards for Hermes, Athena, Orpheus and Hephaestus](docs/council.jpg)

Talk to an LLM by yourself and it converges: "Yes." "Exactly right." "That's a load-bearing idea." This repo gives Claude a cast instead. Each seat shows up with a worldview the model already knows, and the seats are picked because they disagree. You bring a problem. They collide. You decide.

The story behind it: [Fake Collaborators, Real Results](https://www.funderdevelopment.com/blog/fake-collaborators/).

## Try it in two minutes

1. **Get it.** `git clone https://github.com/jimtoepel/creative-collisions` (or download the ZIP).
2. **Open it with Claude.**
   - **Claude Code:** `cd creative-collisions` and run `claude`. It reads `CLAUDE.md` on its own.
   - **Claude app:** make a Project, upload this folder's files, and paste `CLAUDE.md` into the project instructions. (Slash commands are Claude Code only; in the app, just type the phrases.)
3. **Meet them.** Say `meet the council`. Claude opens a deck of cards (or run `python3 tools/cards.py --open` yourself). Bench anyone, add anyone.
4. **Convene.** Say: `convene the council on: should I turn my side project into a company?`
5. **Push back.** Answer a seat, call one by name ("Cassandra, say more"), or send someone on sidequest.

In Claude Code you also get slash commands: `/meet` (see the cards), `/convene`, `/cast`, `/margin`.

Want to see one first? Read [an unedited session](examples/first-collision.md).

## The starter council

Every seat comes from Greek myth, so everyone is public domain.

| Seat | Character | Their question |
|---|---|---|
| The stupid idea that's right | **Hermes** | "What if we did the dumbest version first?" |
| The cross-examiner | **Athena** | "What exactly did you promise?" |
| The groove | **Orpheus** | "Does it make anyone feel anything?" |
| The maker | **Hephaestus** | "What does it take to build, and who swings the hammer?" |
| The quiet part | **Cassandra** | "What are we all pretending not to see?" |
| The bold bet | **Icarus** | "What's the version worth the fall?" |
| The cut | **Atropos** | "What dies so this can live?" |
| The plan | **Ariadne** | "What's the next actual step?" |
| The audience | **The Chorus** | "Who's watching, and what will they hear?" |
| The fellow mortal | **Odysseus** | "Is this the way home, and what will it cost us?" |

Profiles live in [`council/`](council/). Each one has what they bring, their blind spots, how they talk, and who they fight with.

The portraits are public-domain paintings, vases and mosaics, each credited on its card and in [`portraits/CREDITS.md`](portraits/CREDITS.md).

## Cast your own

Say `cast my own council`. Name five characters you respect who wouldn't agree with each other. Claude reads them, writes their seats in the same format, shows you what your cast is missing, and fills the gaps. Your cast goes in `my-council/`, which git ignores, so it stays on your machine. See [`CASTING.md`](CASTING.md).

Want faces for your cast? `python3 tools/portraits.py --cast my-council` looks up each character on Wikipedia and Wikimedia Commons and keeps an image only if it's public domain or CC0, with credit written down. Film and TV stills never pass that check, so most modern characters get a generated sigil card instead. Drop in your own image if you have the rights to one.

## How it works (the short version)

- **Speedrunning Aristotle.** Persuasion runs on ethos. A well-known character arrives with theirs pre-loaded, so you skip months of learning how a teammate argues.
- **Lenses, not spokespeople.** Nobody here is pretending to be a real person. Each seat is a way of attacking a problem.
- **Collisions, not consensus.** Every voice has to carry something you can use: a question, a risk, a test, an idea. At least one seat has to disagree with you.
- **You decide.** Ariadne closes every session with a menu, not homework.

## Rules this repo keeps

- Only public-domain characters ship here. No copyrighted characters, no real people.
- No flattery. A seat can *recognize* good work. It doesn't cheerlead.
- Nobody gets fired. Seats go on sidequest and can come back.

MIT licensed. Take it, fork it, make your own room.

*Made by [Jim Toepel](https://www.funderdevelopment.com) and his board.*
