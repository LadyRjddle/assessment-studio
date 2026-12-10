# Assessment Studio
## Run locally
    pip install -r requirements.txt
    export ANTHROPIC_API_KEY=your-key   # Windows: set ANTHROPIC_API_KEY=your-key
    streamlit run app.py
The demo case works without a key; "Generate assessment" needs one.

## Deploy
Push this folder to a **private** GitHub repository. GitHub stores the code but does not run Python apps:
use Streamlit Community Cloud (add ANTHROPIC_API_KEY under Secrets) or a company server.
Restrict who can open the app, and do not process client minutes until your company has approved the hosting and the AI provider.
