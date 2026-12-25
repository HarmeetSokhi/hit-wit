# User stories: HIT-WIT

Status: DRAFT. Needs human approval.
Each acceptance criterion (AC) becomes at least one named test. Test names use the ID, for example `test_S3_AC2_...`.
"Seconds left" is a whole number, rounded down.

---

## U1 Settings and word data

### S1 Settings in one place
As the owner, I want every tunable number in one settings file, so I can change the game without touching rules.
| AC | Criterion | FR |
|---|---|---|
| S1-AC1 | Settings hold: clock seconds, hit margin for each level, base score, points for each hit left, points for each second left, hint cost, Expert multiplier, Expert window size. | FR-11, 12, 15 |
| S1-AC2 | Core code reads these values from settings only. No number from the table appears in core logic. | NFR-1 |
| S1-AC3 | A missing or invalid setting stops the game at start with a clear message. | |

### S2 Word data and no repeats
As a player, I want a fresh answer each game, so I do not see the same one twice in a row.
| AC | Criterion | FR |
|---|---|---|
| S2-AC1 | Each topic loads from `data/words/<topic>.json` with entries `{answer, hints[2]}`. | FR-18 |
| S2-AC2 | A file with a wrong shape, not exactly 2 hints, or an answer with no letters is rejected with the file name and entry in the message. | FR-18 |
| S2-AC3 | Drawing answers from a topic gives each one once before any repeats. | FR-6 |
| S2-AC4 | When the list is used up, it reshuffles. The first answer of the new cycle differs from the last of the old cycle when the topic has more than one answer. | FR-6 |
| S2-AC5 | A topic with one answer returns that answer every time, with no error. | FR-6 |
| S2-AC6 | A test checks all 12 shipped topic files and finds 15 answers in each. No answer appears in two topics. | FR-19 |

---

## U2 Game core

### S3 Blocks and guesses
As a player, I want to guess letters and see matches revealed.
| AC | Criterion | FR |
|---|---|---|
| S3-AC1 | A new game shows one hidden block for each letter. Spaces and non-letters are shown from the start. | FR-7 |
| S3-AC2 | A guess is case-insensitive. Only A-Z are accepted. Other input is rejected and uses no hit. | FR-7 |
| S3-AC3 | A guess reveals every matching block (a repeated letter reveals all its positions). | FR-9 |
| S3-AC4 | Guessing a letter already guessed is rejected and uses no hit. | FR-9 |
| S3-AC5 | A guess is rejected after the game has ended. | |

### S4 Hits and counters
As a player, I want to see how many guesses I have used and left.
| AC | Criterion | FR |
|---|---|---|
| S4-AC1 | Hits at the start = number of different A-Z letters in the answer + 6 (Novice) or + 3 (Expert). | FR-11 |
| S4-AC2 | Every accepted guess lowers Hits Left by 1, right or wrong. | FR-10 |
| S4-AC3 | Correct counts guesses that matched at least one block. Miss counts the others. Correct + Miss = hits used. | FR-10 |
| S4-AC4 | Repeated letters and non-letters add nothing: "Hit Wit" has 4 different letters (H, I, T, W), so it starts with 4 + 6 hits on Novice. | FR-7, 11 |

### S5 Results
As a player, I want the game to tell me clearly how it ended.
| AC | Criterion | FR |
|---|---|---|
| S5-AC1 | When the last hidden block is revealed, the result is Solved ("YOU DID IT"). | FR-14 |
| S5-AC2 | When Hits Left reaches 0 and blocks are still hidden, the result is Hits Over. | FR-14 |
| S5-AC3 | If the guess that uses the last hit also reveals the last block, the result is Solved. | FR-14 |
| S5-AC4 | When the clock reaches 0 and blocks are still hidden, the result is Time Over. | FR-14 |
| S5-AC5 | An answer whose letters are all guessed by one guess (for example "AAA") is Solved after that guess. | FR-14 |
| S5-AC6 | Once a result is set, it does not change. | |

---

## U3 Clock and score

### S6 Clock
As a player, I want a live countdown so I feel the pressure.
| AC | Criterion | FR |
|---|---|---|
| S6-AC1 | The clock starts at 120 seconds when the game starts and counts down from the time given to the core. | FR-12 |
| S6-AC2 | Seconds left never goes below 0. | FR-12 |
| S6-AC3 | A guess made when 0 seconds are left is rejected, and the result is Time Over. | FR-12, 14 |
| S6-AC4 | While the game runs, the clock depends only on the start timestamp and the current time. When the game ends, seconds left stays fixed at that moment. Rebuilding the game from the same start timestamp gives the same seconds left. Version 1 does not use this for refreshes (ADR 0007). | FR-12 |
| S6-AC5 | The clock cannot be paused or restarted in the same game. | FR-12 |

### S7 Score
As a player, I want a score that rewards speed, few hits and few hints.
| AC | Criterion | FR |
|---|---|---|
| S7-AC1 | Solved Novice, 4 hits left, 60 seconds left, 1 hint: score is 1200. | FR-15 |
| S7-AC2 | The same game on Expert scores 2400. | FR-15 |
| S7-AC3 | Hits Over and Time Over score 0. | FR-15 |
| S7-AC4 | A score is never below 0, even with many hints and little else. | FR-15 |
| S7-AC5 | Solved with 0 hits left, 1 second left and 2 hints scores 310 on Novice. (A game at 0 seconds left is Time Over, so 1 second is the lowest solved state.) | FR-15 |
| S7-AC6 | Score is an integer. | |
| S7-AC7 | Property: for any valid game state, the score is between 0 and the maximum possible score. | |

---

## U4 Hints

### S8 Hints
As a player, I want hints when I am stuck, and I accept a score cost.
| AC | Criterion | FR |
|---|---|---|
| S8-AC1 | The first request returns Hint 1. The second returns Hint 2. | FR-13 |
| S8-AC2 | A third request returns nothing and costs nothing. | FR-13 |
| S8-AC3 | Hints used = number of hints shown, and each costs 100 points in the score. | FR-13, 15 |
| S8-AC4 | Shown hints stay available to the display for the rest of the game. | FR-13 |
| S8-AC5 | A hint request after the game has ended returns nothing and changes nothing. A request at 0 seconds ends the game as Time Over. | |

---

## U5 Alphabet Box

### S9 Alphabet Box
As a player, I want to choose letters in a way that fits my level.
| AC | Criterion | FR |
|---|---|---|
| S9-AC1 | Novice shows all 26 letters. Guessed letters are marked and cannot be chosen again. | FR-8, 9 |
| S9-AC2 | Expert shows 6 consecutive letters, starting at A to F. | FR-8 |
| S9-AC3 | Scroll right moves the window by 1 letter. It stops when the window ends at Z. | FR-8 |
| S9-AC4 | Scroll left moves the window by 1 letter. It stops when the window starts at A. | FR-8 |
| S9-AC5 | In Expert, guessed letters inside and outside the window are marked and cannot be chosen again. | FR-8, 9 |
| S9-AC6 | Window size comes from settings. | S1 |

---

## U6 Screens: Intro, Menu, Level, Help

### S10 Intro and Exit
As a player, I want a welcoming start and a clean way out.
| AC | Criterion | FR |
|---|---|---|
| S10-AC1 | The Intro shows "HIT WIT", the dart target and arrow, the line "Guess the hidden word before your hits or your time run out.", and the topic and level counts taken from the data. Start is the only button, and it is the highlighted (primary) one. | FR-1 |
| S10-AC2 | Start opens the Main Menu. | FR-1 |
| S10-AC3 | Exit in the Main Menu returns to the Intro and clears any game in progress. | FR-3 |

### S11 Menu and Level
As a player, I want to pick a topic and a level.
| AC | Criterion | FR |
|---|---|---|
| S11-AC1 | The Main Menu shows the groups Entertainment, Movies and More topics, then Help and Exit. | FR-2, 3 |
| S11-AC2 | Entertainment shows Serials, then Advertisements (India, Australia, International) and Cricket (Terms, Players, International). Movies shows Hollywood and Bollywood. More topics shows Miscellaneous, Computers and Science. | FR-2 |
| S11-AC3 | Picking a topic opens the Level screen with Novice and Expert. | FR-4 |
| S11-AC4 | Picking a level starts a game for that topic and level. | FR-4 |
| S11-AC5 | A smoke test visits every topic and level and starts a game without error. | FR-2, 4 |

### S12 Help
As a player, I want to learn the rules quickly.
| AC | Criterion | FR |
|---|---|---|
| S12-AC1 | Help explains the goal, both levels, hits, hints, the clock and the score formula. | FR-5 |
| S12-AC2 | The numbers shown in Help come from settings, so they cannot drift from the rules. | FR-5 |
| S12-AC3 | Help has a way back to the Main Menu. | |

---

## U7 Screens: Game and Result

### S13 Game screen
As a player, I want a clear screen to play on.
| AC | Criterion | FR |
|---|---|---|
| S13-AC1 | The screen shows the topic, the level, the blocks, the Alphabet Box, the clock, the hint bulb and the Correct, Miss and Hits Left counters. | FR-7 to 13 |
| S13-AC2 | The clock updates about once a second without the player doing anything. | FR-12 |
| S13-AC3 | A browser refresh ends the game and returns to the Intro. The game is not kept in the URL (ADR 0007). | FR-12 |
| S13-AC4 | Pressing the hint bulb shows the next hint and the screen shows the hint cost. | FR-13 |
| S13-AC5 | When the clock reaches 0, the screen moves to the Result without any click. | FR-14 |

### S14 Result and play again
As a player, I want to see how I did and play again easily.
| AC | Criterion | FR |
|---|---|---|
| S14-AC1 | The Result shows the message ("YOU DID IT", "HITS OVER" or "TIME OVER"), the answer, and "SCORE: n". | FR-16 |
| S14-AC2 | Play again starts a new game with the same topic and level and a different answer. | FR-17 |
| S14-AC3 | Change topic or level opens the Main Menu. | FR-17 |
| S14-AC4 | Quit opens the Intro. | FR-17 |
| S14-AC5 | A full game from Intro to Result runs in an `AppTest` smoke test for a Solved case and a Hits Over case. | FR-14 |

---

## U10 Deploy (Operations phase)

### S15 Share by URL
As the owner, I want a link to give to friends.
| AC | Criterion | FR |
|---|---|---|
| S15-AC1 | The app starts with one command from a clean checkout and `requirements.txt`. | NFR-5 |
| S15-AC2 | The app runs on Streamlit Community Cloud from the personal repo. | NFR-5 |
| S15-AC3 | The owner does the push. Claude does not push. | NFR-5 |

---

## Assumptions I made that you did not decide

| # | Assumption | Where |
|---|---|---|
| A1 | Seconds left is rounded down to a whole number. | S6, S7 |
| A2 | If the last guess both uses the last hit and finishes the answer, the player wins. | S5-AC3 |
| A3 | A guess at exactly 0 seconds left is rejected as Time Over. | S6-AC3 |
| A4 | Invalid or repeated guesses cost no hit. | S3-AC2, AC4 |
| A5 | Expert scrolls 1 letter at a time. | S9 |
| A6 | Hint requests after both hints are used cost nothing. | S8-AC2 |
| A7 | Answers need at least one letter A-Z. | S2-AC2 |

## Added: fairness of the hit rule

| AC | Criterion | FR |
|---|---|---|
| S4-AC5 | A perfect game (no misses, no hints) ends with the same hits left on every answer: the margin for the level. | FR-11 |
| S4-AC6 | A repeated letter does not add hits: "Banana" and "Ban" start with the same hits. | FR-11 |

## Added: wrapping long answers and giving the score a purpose

| AC | Criterion | FR |
|---|---|---|
| S13-AC6 | An answer too long for one line wraps onto several lines at spaces. A hyphen may also end a line. A word longer than a line is split. No line is wider than the limit, and no line starts or ends with a space. | FR-23 |
| S13-AC7 | Wrapping keeps every character in order, shows hidden letters as empty blocks, and never leaks a hidden letter. | FR-23 |
| S14-AC6 | The result shows "Out of n possible", where n is the highest score the level allows: (base + points for each hit left x the margin + points for each second x the clock) x the level multiplier. No score can be higher. | FR-20 |
| S14-AC7 | The result shows "Best on <topic>, <level>: n" for solved games, kept for this visit only. | FR-21 |
| S14-AC8 | A solved game that beats the best (or is the first) shows "New best!". A lower or equal score does not. | FR-21 |
| S14-AC9 | A game that is not solved never becomes a best and never shows "New best!". | FR-21 |
| S14-AC10 | Bests are kept for each topic and level separately. | FR-21 |
| S14-AC11 | A solved game shows a sentence to copy: "I scored n on HIT WIT: <topic>, <level>. Can you beat it?" A game that is not solved shows none. | FR-22 |

## Added: regional sections for the game's audience

| AC | Criterion | FR |
|---|---|---|
| S11-AC6 | A section heading such as "India" or "Terms" is a button label only. The game and result screens, the best score and the share line use the full topic name: "Indian ads", "Australian ads", "International ads", "Cricket terms", "Cricket players" or "International cricket". | FR-24 |
| S11-AC7 | A heading that groups topics (Entertainment, Advertisements, Cricket, Movies) cannot be picked as a topic. | FR-2 |
| S11-AC8 | No two tiles on the menu lead to the same topic, and no two topics share a full name. | FR-2 |
