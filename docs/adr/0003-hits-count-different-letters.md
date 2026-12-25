# Every guess uses one hit, and you start with one hit for each different letter plus a margin

The original shows Correct, Miss and Left counters, and says a win needs "less hits than available". So every guess, right or wrong, uses one hit.

We first set the starting hits to the answer's letter count plus a margin. That rewarded repeated letters: a correct guess reveals every copy of a letter, so "Mississippi" (11 letters, 4 different) left 13 hits after a perfect game and "Ab" left only 6, and the same perfect play scored 2350 against 2000. A score that depends on spelling is unfair.

So the starting hits are the number of different letters A-Z in the answer plus a margin: 6 on Novice, 3 on Expert. Finishing needs exactly one correct guess for each different letter, so a perfect game always ends with the margin left over, on every word. In plain words, a player can miss 6 times on Novice and 3 times on Expert. Spaces, punctuation and digits are shown from the start and count for nothing. Time still favours short answers a little, because longer ones need more guesses. That is natural and stays.

The margins stay in `settings.toml` as `hit_margin_novice` and `hit_margin_expert`.

## Considered Options

- **Answer length plus a margin** (the first rule): simple to say, but unfair between words.
- **A fixed number of hits for every answer**: fair, but too tight on long answers and too loose on short ones.
