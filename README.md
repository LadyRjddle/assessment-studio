# ASSESS | Decision Studio

## Deploy to Streamlit Community Cloud

1. Upload `app.py`, `studio.html`, `requirements.txt`, and `.streamlit/config.toml` to the root of your GitHub repository, keeping the `.streamlit` folder.
2. In Streamlit Community Cloud, select your repository and set the entrypoint to `app.py`.
3. Deploy or reboot the existing app.

The app embeds a self-contained HTML/JavaScript frontend in Streamlit. The evaluation matrix, rationale editing, heatmap, ranking, process and findings are interactive. Data is stored in the browser's localStorage and can be exported as JSON. Browser-local changes are not shared between users or synchronized with Python or GitHub. The dataset is illustrative, not client-validated. No LLM backend is connected.

If your old app uses a different entrypoint (for example `streamlit_app.py`), either update the entrypoint in Streamlit settings or rename `app.py` to that filename.

## Local run

```bash
pip install -r requirements.txt
streamlit run app.py
```
