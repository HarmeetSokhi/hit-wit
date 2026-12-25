# Intent: HIT-WIT

Status: DRAFT. Needs human approval.

## Why
Recreate "HIT-WIT", a school project originally written in Turbo Pascal.
This is a nostalgia project and a way to learn AI-DLC. The result must be playable by others through a URL.

## What the original did
A computerised word puzzle across different fields of interest. The player guesses a hidden word letter by letter.
Source: `docs/original/hit-wit-design-doc.pdf`. The PDF has a design doc and screenshots. It has no source code.

## Goals (from the original problem statement)
1. Keep different screens for each difficulty level.
2. Keep data for different fields (topics).
3. Process things at the same time for better presentation (for example the clock runs while the player plays).
4. Validate parts of the game and judge the software.

## Scope (from the design doc)
| Area | Original behaviour |
|---|---|
| Intro | Dart target logo. An arrow hits the target. Title "HIT WIT". |
| Main menu | Topics: Entertainment (Serials, Advertisements, Cricket, Players), Miscellaneous, Computers, Science, Movies. Also Help and Exit. |
| Levels | Novice and Expert. |
| Words | Random word per topic from the `WDS` file. Blank blocks show the word length. |
| Letter pick | Novice: letter grid. Expert: A-Z bar, 6 letters visible, scrolls left and right. |
| Hints | Bulb shows Hint 1 and Hint 2. Hints reduce the score. |
| Counters | Correct, Miss, Left. |
| Limits | Maximum hits (guesses) and a clock (design doc says 120 minutes). |
| End states | "YOU DID IT", "HITS OVER", "TIME OVER". Then "SCORE: n". |
| Continue | "Do you want to continue? Y/N". |
| Keys | Arrows, Tab, Enter, Esc, Alt+F, Alt+E, F1/Alt+H. |

## Decisions so far
| Decision | Choice |
|---|---|
| Language | Python |
| UI | Streamlit, shared by URL |
| Architecture | Pure-Python game core (no UI imports) plus a thin Streamlit UI |
| Keyboard hotkeys | Letter buttons first. Hotkeys later, as an optional extra. |
| Movies | Split into Hollywood and Bollywood, at the owner's request after version 1 was playable. |
| Audience | Friends and colleagues in India, Australia and the US. Advertisements gets India, Australia and International sections, and Cricket gets Terms, Players and International (ADR 0009). |
| Repo | Personal GitHub, private. Pushes done by the owner. |

## Open questions (for the grilling session)
1. Score formula (uses hits, time, hints used). Screenshot shows a score of 1600.
2. Hit limit for Novice and for Expert.
3. Is the clock 120 minutes or 120 seconds?
4. Word lists and hints: who writes them, how many per topic?
5. Faithful copy or improved version?
6. Expert A-Z bar: keep the 6-letter scroll or show the full alphabet?
7. Retro look (Turbo Pascal style) or a modern look?

## Not in scope (for now)
Accounts, high-score storage, multiplayer, mobile app.
