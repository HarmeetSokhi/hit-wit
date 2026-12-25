# The menus use grouped tiles built from native Streamlit parts, with no custom CSS

The owner first chose a compact list from three mockups. Built with plain Streamlit buttons, the rows looked wrong: Streamlit centres a button's label, so the label sat in the middle with the chevron beside it, and an expander for Entertainment looked like a row but hid its four sub-topics. A true left-aligned list needs CSS aimed at Streamlit's markup, which Streamlit's own guidance advises against and which an upgrade can break.

So the menu is two open groups with headings, Entertainment and More topics, each holding tile buttons with a Material icon. A grid reflows the tiles from one column on a phone to several on a laptop. The level screen uses the same tiles. This stays compact and phone-safe, and uses only Streamlit features. The retro feel lives in the drawings (ADR 0002 keeps them in `art.py` and `ui.py`).

## Considered Options

- **True list with small CSS**: closest to the mockup, but depends on `.st-key-<key>` selectors and cannot be checked without looking at the page.
- **Retro tab bar**: closest to the original, but its tabs wrap badly on a phone.
