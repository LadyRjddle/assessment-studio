# ASSESS | Flexible Process Studio

Replace the corresponding files in your GitHub repository and preserve the `.streamlit` folder. Set the Streamlit Community Cloud entrypoint to `app.py` (or rename the entrypoint to match your existing deployment).

Files: `app.py`, `studio.html`, `app.js`, `requirements.txt`, `.streamlit/config.toml`.

## What changed
- Free positioning of process nodes by pointer drag, including cross-lane moves.
- Visible directional SVG arrows; create/remove links and automatically connect by horizontal stage order.
- Editable activity labels, actor, system and node type (activity/decision).
- Drag pain point badges onto activities; change associations from Findings; use heuristic suggestions.
- Findings cards have dedicated spacing, no overlapping labels.
- Existing editable scenario scoring, rationale editor and live heatmap retained.

## Limitations
- The offline suggestion engine is **keyword-based**, not an LLM. Confirm all placements manually.
- The canvas is 1550 x 650 with horizontal scrolling and a fixed set of background lane bands. Nodes can move freely within it, but this is not a full BPMN editor.
- Browser `localStorage` retains changes per browser only. Data is not shared across users or saved to GitHub. Export JSON to back up your edits.
- Illustrative data only, not client assessment results.

## Local launch
`pip install -r requirements.txt` then `streamlit run app.py`.
