# Requirements: HIT-WIT

Status: DRAFT. Needs human approval.
Source: `docs/original/hit-wit-design-doc.pdf`, plus the grilling session decisions.
Terms are defined in `GLOSSARY.md`. Decisions are in `docs/adr/`.

## Functional requirements

### Screens and flow
| ID | Requirement |
|---|---|
| FR-1 | The Intro screen is centred. It shows the title "HIT WIT", a dart target with an arrow that hits it, a one-line promise, and how many topics and levels there are. Start is the one highlighted button, and it opens the Main Menu. |
| FR-2 | The Main Menu groups the topics. **Entertainment** holds Serials, Advertisements (India, Australia, International) and Cricket (Terms, Players, International). **Movies** holds Hollywood and Bollywood. **More topics** holds Miscellaneous, Computers and Science. Help and Exit sit below. |
| FR-3 | The Main Menu also has Help and Exit. Exit returns to the Intro. |
| FR-4 | After the player picks a topic, the Level screen offers Novice and Expert. |
| FR-5 | The Help screen explains the goal, both levels, hits, hints, the clock and the score formula. |

### Playing a game
| ID | Requirement |
|---|---|
| FR-6 | A game picks a random answer from the chosen topic. Answers do not repeat until the topic's list is used up. |
| FR-7 | The display shows one block for each character of the answer. Spaces and non-letters are shown from the start. Only letters A-Z are guessed. |
| FR-8 | Novice shows all 26 letters in a grid. Expert shows a window of 6 letters with scroll buttons. |
| FR-9 | A guess reveals every matching block. A letter cannot be guessed twice. |
| FR-10 | Every guess uses one hit, right or wrong. The screen shows Correct, Miss and Hits Left. |
| FR-11 | Hits at the start: the number of different letters A-Z in the answer, plus 6 (Novice) or plus 3 (Expert). Spaces, punctuation and digits do not count (ADR 0003). |
| FR-12 | The clock starts when the puzzle appears and counts down from 120 seconds. It updates live and cannot be paused. A browser refresh ends the game (ADR 0007). |
| FR-13 | The hint button shows Hint 1, then Hint 2. A shown hint stays on screen. |

### Results and score
| ID | Requirement |
|---|---|
| FR-14 | The game ends as Solved ("YOU DID IT"), Hits Over, or Time Over. |
| FR-15 | Score for a Solved game: `500 + 50 × hits_left + 10 × seconds_left − 100 × hints_used`, never below 0. Expert doubles it. Other results score 0. |
| FR-16 | The result screen shows the result message and "SCORE: n". |
| FR-17 | The result screen offers Play again (same topic and level), Change topic or level, and Quit (back to the Intro). |
| FR-20 | The result screen shows the highest score the level allows ("Out of n possible"), so the score has context. |
| FR-21 | The result screen shows the best score for that topic and level so far in this visit, and "New best!" when a game beats it. Nothing is saved between visits (ADR 0007). |
| FR-22 | After a solved game, the result screen shows a ready-made sentence to copy and share, such as "I scored 1900 on HIT WIT: Cricket, Expert. Can you beat it?" |
| FR-23 | A long answer wraps onto several lines at word breaks (and after a hyphen), so its blocks stay readable on a phone. |

### Data
| ID | Requirement |
|---|---|
| FR-18 | Answers live in `data/words/<topic>.json`. Each entry has an `answer` and exactly 2 `hints`. |
| FR-19 | Version 1 has 12 topics (Serials; Indian, Australian and International ads; Cricket terms, Cricket players and International cricket; Hollywood; Bollywood; Miscellaneous; Computers; Science) with 15 answers each. The owner reviews and edits the drafts. |
| FR-24 | The game is written for friends and colleagues in India, Australia and the US (ADR 0009). Advertisements and cricket come in regional sections, and the screens name a topic in full, such as "Indian ads" or "International cricket". |

## Settings (one file, no magic numbers in code)
| Setting | Value |
|---|---|
| Clock seconds | 120 |
| Hit margin, Novice / Expert | 6 / 3 |
| Base score | 500 |
| Points for each hit left | 50 |
| Points for each second left | 10 |
| Hint cost | 100 |
| Expert multiplier | 2 |
| Expert window size | 6 |

## Non-functional requirements
| ID | Requirement |
|---|---|
| NFR-1 | Python. Streamlit UI. Rules live in a core package with no Streamlit imports (ADR 0002). |
| NFR-2 | The menus use grouped tiles from native Streamlit parts, with no custom CSS (ADR 0008), and work on a phone. The retro feel lives in the drawings: dart target, clock with pendulum, hint bulb, blocky answer letters. |
| NFR-3 | The core takes the current time as an input, so tests can control the clock. |
| NFR-4 | Tests are written first. Each acceptance criterion maps to a named test (ADR 0006). |
| NFR-5 | The game can be shared by URL on Streamlit Community Cloud. The owner does the push. |

## Out of scope for version 1
Keyboard hotkeys (Alt+F, Alt+E, arrows, Tab), accounts, high-score storage, multiplayer, mobile app, sound.

## Open items
| Item | Note |
|---|---|
| Word and hint content | I draft. The owner reviews. |
| Hotkeys | Deferred. Can be added later through a Streamlit component. |
| Exact retro artwork | Decided in the Construction phase, from the design doc screenshots. |
