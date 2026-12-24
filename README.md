# Interview Studio

A multipage Streamlit practice application for UPSC, Army/Air Force/Navy SSB, Banking, Corporate, and Legal interviews. Uses Pydantic v2 models to validate interview turns, scores, search results, settings, and ledger events.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Select a track and one of three board personas in the sidebar, start a session, and submit responses. The scorecard updates after every response. Session history downloads as JSON and PDF, and ledger events export as CSV.

## Optional live search

Configure one provider in the Streamlit app environment or a local `.env` file:

```dotenv
TAVILY_API_KEY=...
# Or use SerpAPI:
SERPAPI_API_KEY=...
# Or Google Programmable Search:
GOOGLE_API_KEY=...
GOOGLE_CSE_ID=...
```

The router prefers Tavily, then SerpAPI, then Google when `SEARCH_PROVIDER=auto`. Search is optional: the platform reports when keys are not configured and does not present sample content as live search. API keys must only be set in deployment secrets, never committed.

## Scoring and fee behavior

Scores are transparent coaching heuristics for competency evidence, domain keyword alignment, response composure, and source grounding. They are not hiring decisions, legal advice, or psychological assessments. A ₹2,000 amount is recorded as a **simulation ledger metric only**; this app does not collect or process payments.

Sessions and ledger events persist in Streamlit's session state for the current browser session. They are not a production database.

## Verification

```bash
pytest -q
```

## Streamlit Community Cloud

Connect the repository, select `app.py` as the entry point, and deploy. Add optional search credentials under the app's secrets settings to enable live search. No credentials are required to run the interview practice flow.
