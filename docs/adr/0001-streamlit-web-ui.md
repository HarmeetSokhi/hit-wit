# Use Streamlit for the UI so the game can be shared by URL

The owner wants others to play by link, which rules out a desktop-only Pygame build. Streamlit keeps everything in Python and deploys from a GitHub repo. We lose native key events and smooth animation. Keyboard hotkeys are deferred and may need an add-on component.

## Considered Options

- **Pygame**: best fidelity (keys, animation), but desktop only.
- **FastAPI plus JavaScript front end**: full control, but more code and a second language.
