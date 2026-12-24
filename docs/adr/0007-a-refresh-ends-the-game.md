# A browser refresh ends the game in version 1

Streamlit starts a new session when the browser refreshes, so the game in memory is lost. Keeping it would mean storing the topic, level, answer number, start time and every guess in the page URL. Anyone could then edit the URL to see which answer is next or to restart the clock, unless we signed the URL with a secret. For a casual game this was not worth the extra code and risk, so a refresh returns to the Intro.

The core can still rebuild a game from a start time (`Game(..., started_at=...)`). That ability stays, tested, in case a later version stores games safely on the server.

## Considered Options

- **Game in the URL, unsigned**: keeps the game, but is easy to cheat.
- **Game in the URL, signed with a secret**: safe, but needs secret handling on the host and more tests.
