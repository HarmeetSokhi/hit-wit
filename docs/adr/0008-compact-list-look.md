# The menus use a compact list, with retro art kept for the drawings

The owner compared three Main Menu mockups (retro tab bar, card grid, compact list) and chose the compact list. It fits a phone, needs almost no custom CSS, and so should survive Streamlit upgrades. Menus, level choice and Help use plain full-width rows, with Entertainment as an expander that opens by default. The retro feel stays in the drawings: the dart target, the clock with its pendulum, the hint bulb and the answer blocks (ADR 0002 keeps all of it in `art.py` and `ui.py`).

## Considered Options

- **Retro tab bar**: closest to the original, but its tabs wrap badly on a phone and need custom CSS tied to Streamlit's markup.
- **Card grid with icons**: friendly, but the least like the original.
