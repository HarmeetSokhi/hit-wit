# Every guess uses one hit, and the hit limit depends on answer length

The original shows Correct, Miss and Left counters, and says a win needs "less hits than available". So we count every guess, right or wrong, against Hits Left. This differs from hangman, where only wrong guesses count. A fixed limit is unfair for long answers, so the limit is the answer length plus a margin: 6 for Novice, 3 for Expert.

Answer length counts the letters A-Z only. Spaces and other characters that are shown from the start do not count.
