# The score formula is our own design, not recovered from the original

The document says marks depend on hits taken, time taken and hints used, but gives no formula. The one screenshot shows a score of 1600. We chose:

`score = 500 + 50 × hits_left + 10 × seconds_left − 100 × hints_used`, never below 0, doubled for Expert. A game that ends in Hits Over or Time Over scores 0.

All numbers live in one settings file, so they can be tuned without code changes.
