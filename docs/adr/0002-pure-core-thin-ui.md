# Keep the game rules in a pure-Python core with no Streamlit imports

All rules (hits, hints, clock, score, results) live in a package that never imports Streamlit. The UI only calls it. This makes the rules fully testable, and lets us swap the UI later (for example to Pygame) without rewriting the rules. The core takes the current time as an input, so tests control the clock.
