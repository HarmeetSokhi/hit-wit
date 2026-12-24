# Units of work: HIT-WIT

Status: DRAFT. Needs human approval.
Each unit is built in one or more bolts (short cycles: design, test, code, review).
Core units (U1-U5) have no Streamlit imports (ADR 0002).

## Units

| Unit | Name | Responsibility | Stories | Original Pascal unit |
|---|---|---|---|---|
| U1 | Settings and word data | One settings file. Load and validate topic JSON files. Word deck that does not repeat. | S1, S2 | BGROUND1 (`selectfromfile`) |
| U2 | Game core | Blocks, guesses, hits, counters, results. | S3, S4, S5 | SCR, BGROUND2 |
| U3 | Clock and score | Countdown from an injected time. Score formula. | S6, S7 | CLOCK |
| U4 | Hints | Two hints in order, with the cost. | S8 | HINT, BGROUND1 (`hint1`, `hint2`) |
| U5 | Alphabet Box | Novice grid state. Expert 6-letter window and scrolling. | S9 | SCR (`abar`), BGROUND2 (`movealph*`) |
| U6 | Screens: Intro, Menu, Level, Help | Streamlit pages and navigation. | S10, S11, S12 | HITWIT, LEVELBAR |
| U7 | Screen: Game and Result | Streamlit game page, live clock, result and play-again buttons. | S13, S14 | SCR, BGROUND2 |
| U8 | Retro artwork | SVG and CSS: dart target, clock, bulb, blocks. | used by U6, U7 | HITWIT, CLOCK, HINT |
| U9 | Word content | About 15 answers with 2 hints for each of 8 topics. Owner reviews. | S2 | WDS file |
| U10 | Deploy | Streamlit Community Cloud. Owner pushes. Operations phase. | S15 | none |

## Dependencies and build order

| Order | Unit | Needs |
|---|---|---|
| 1 | U1 | none |
| 2 | U2 | U1 |
| 3 | U3 | U2 |
| 4 | U4 | U2, U3 |
| 5 | U5 | U2 |
| 6 | U6 | U1 |
| 7 | U8 | none (can run in parallel with U2-U5) |
| 8 | U7 | U2-U5, U8 |
| 9 | U9 | U1 (can run any time after U1) |
| 10 | U10 | all |

Approval gate after U1-U5 (core complete), and after U7 (playable game).
