# CLAUDE.md

This file provides guidance to Claude Code when working in this repository.

## Project Overview

Stock Analysis Tool — a web application for screening stocks against a custom checklist, fetching financial data from Yahoo Finance, and projecting future stock values using DCF, regression, and comparable company analysis.

## Build & Run

### Backend (Python/Flask)

```bash
cd backend
pip install -r requirements.txt
python app.py              # Runs on http://localhost:5000
```

### Frontend (React)

```bash
cd frontend
npm install
npm start                  # Runs on http://localhost:3000, proxies API to :5000
```

Run both simultaneously for full functionality.

## Testing

No test framework configured yet. Tests should be added alongside new functionality.

## Code Style

- Write clear, readable code with meaningful variable and function names
- Keep functions focused and small
- Add comments only where the logic is not self-evident
- Backend: Python 3.11+, type hints where helpful
- Frontend: React functional components with hooks, no class components

## Project Structure

```
Stock-analysis-tool/
├── CLAUDE.md
├── backend/
│   ├── requirements.txt     # Python dependencies
│   ├── app.py               # Flask API entry point and routes
│   ├── config.py            # Screening criteria definitions
│   ├── data_fetcher.py      # yfinance data fetching layer
│   ├── screener.py          # Scoring engine (qualitative + quantitative)
│   └── projections.py       # DCF, regression, comparable company models
└── frontend/
    ├── package.json
    ├── public/index.html
    └── src/
        ├── index.js
        ├── App.js             # Main app with tab navigation
        ├── App.css            # Global styles (dark theme)
        ├── api/client.js      # API client functions
        └── components/
            ├── StockSearch.js        # Ticker search + stock info
            ├── ScreenerDashboard.js  # Qualitative toggles + scoring
            ├── ProjectionView.js     # All projection models display
            └── PriceChart.js         # Recharts price trend chart

```

## API Endpoints

- `GET /api/search?q=<query>` — Search tickers
- `GET /api/stock/<ticker>` — Basic stock info
- `GET /api/stock/<ticker>/metrics` — Quantitative screening metrics
- `GET /api/screener/template` — Full screening criteria template
- `POST /api/screener/score` — Score a single stock
- `POST /api/screener/rank` — Score and rank multiple stocks
- `GET /api/projection/<ticker>/dcf` — DCF valuation
- `GET /api/projection/<ticker>/regression` — Regression projection
- `GET /api/projection/<ticker>/comparable` — Comparable company analysis
- `GET /api/projection/<ticker>/all` — All projections combined

## Screening Criteria

**Qualitative (Yes/No, user-assessed):** Retail love, Customer love & loyalty, Real world experience, Moat/scarcity, Leadership, Optionality/spawner potential, Lack of consensus, False narrative, Wave to surf, Key partnerships.

**Quantitative (numeric, API-fetched):** Revenue Growth, FCF per share growth, EPS Growth, PEG Ratio, Price/Cash flow, Customer/user growth, Insider Ownership %, Institutional ownership %.

Criteria are defined in `backend/config.py` and can be adjusted there.
