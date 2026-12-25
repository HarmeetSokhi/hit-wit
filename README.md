# HIT WIT

A Hangman-style word puzzle. Guess the hidden word before your hits or your time run out.

**Play it:** https://hit-wit.streamlit.app/

HIT WIT started as a school project, built years ago in Pascal by six students over about six months. This repo is a rebuild of it in Python and Streamlit. It is a nostalgia project, and a way to learn **AI-DLC** (the AI-Driven Development Lifecycle).

This is a basic first version. There is room to grow it.

## How to play

1. Press **Start**, pick a topic, then pick a level.
2. Guess letters. Each wrong guess costs a hit. You win when the word is complete.
3. You have **120 seconds**. A hint reveals a letter but costs 100 points.
4. Your score is shown at the end, with a sentence you can copy to share.

| | Novice | Expert |
|---|---|---|
| Alphabet | All 26 letters on screen | A sliding box of 6 letters |
| Hits | One per different letter in the answer, plus 6 spare | The same, plus 3 spare |
| Score | Base score, plus bonuses for hits and seconds left | Doubled |

Score = 500 + 50 per hit left + 10 per second left - 100 per hint. It never goes below 0.

There are 12 topics with 15 answers each: Serials, Indian, Australian and international ads, Cricket terms, Cricket players, International cricket, Hollywood, Bollywood, Miscellaneous, Computers and Science.

Your best scores last only for your visit. A browser refresh ends the game ([ADR 0007](docs/adr/0007-a-refresh-ends-the-game.md)).

## Run it on your machine

You need Python 3.11 or newer and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run streamlit run app.py
```

Run the tests:

```bash
uv run pytest
```

## How it is built

- **Pure core, thin UI.** The game rules live in `src/hitwit/` with no Streamlit imports. Only `ui.py` talks to Streamlit, and a test enforces that ([ADR 0002](docs/adr/0002-pure-core-thin-ui.md)).
- **Every number is a setting.** Clock, margins and score values are in `settings.toml`. A test fails if a magic number appears in the code.
- **Word lists** are plain JSON in `data/words/`, one file per topic.
- **Artwork** (the target, the arrow, the hint bulb, the clock) is generated as SVG in `art.py`.
- **Tests first.** 454 automated tests. Each acceptance criterion in the user stories has a test named after it (`S<story>-AC<n>`). Mutation testing with `mutmut` killed 246 of 251 mutants. The quality goal is a well-tested game, not a coverage number ([ADR 0006](docs/adr/0006-test-quality-over-coverage-gate.md)).

| Folder | What is in it |
|---|---|
| `src/hitwit/` | The game: rules, deck, score, clock, flow and UI |
| `data/words/` | The word lists |
| `tests/` | Unit tests, property tests and app smoke tests |
| `docs/inception/` | Intent, requirements, units and user stories |
| `docs/adr/` | Nine decision records, with the options that were rejected |
| `docs/original/` | The scanned report of the original school project |
| `GLOSSARY.md` | The shared words for the project |

## How it was made: AI-DLC

The rebuild followed AI-DLC, with a human approval at the end of each phase.

1. **Intent.** One page on what to rebuild and why, from screenshots of the original report ([intent](docs/inception/intent.md)).
2. **Grilling.** Claude asked 15 questions in 3 rounds until nothing was assumed.
3. **Requirements.** 24 functional and 5 quality requirements ([requirements](docs/inception/requirements.md)).
4. **User stories.** 84 acceptance criteria, each one becoming a test ([stories](docs/inception/stories.md)).
5. **Decisions.** Nine ADRs in [`docs/adr/`](docs/adr/).
6. **Build, test first.** Ten small units, each as a failing test and then the code ([units](docs/inception/units.md)).
7. **Review.** Code review, security review and mutation testing.
8. **Ship.** Deployed on Streamlit Community Cloud.

`CLAUDE.md` holds the working rules used during the build.
