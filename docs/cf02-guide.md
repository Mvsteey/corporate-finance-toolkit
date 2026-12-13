# CF02 — Cost of Capital Analytics

Development branch: develop/cf02. CF01 remains separate.

## Local setup
From the repository root, create a Python virtual environment, activate it, and install requirements.txt and requirements-capital-api.txt. Start the API with `python -m uvicorn capital_api:app --host 127.0.0.1 --port 8000`. In another terminal, enter frontend, run `npm install` then `npm run dev`. Open the URL printed by Vite (normally http://localhost:5173).

## Research workflow
Dashboard is an overview. Calculator edits assumptions and imports market research. Scenarios compares controlled capital structures and country exposure. Reports exports Excel and PDF with current scenario calculations and research snapshots. HTML and JSON are legacy exports.

## Financial methodology
Cost of equity = risk-free rate + levered beta × mature-market ERP + country exposure × CRP. WACC uses market-value capital weights and marginal tax shield. Historical accounting borrowing cost is not a marginal debt quote. Keep currency, observation dates and risk premium methodology consistent.

## Release gates
- Historical ERP series verified against January 2026 NYU Stern table (13 observations).
- Country catalog transcription checked against published table (28 rows).
- Import and audit dated historical CRP and industry beta datasets.
- Run automated tests and browser acceptance checks.
- Inspect PDF pagination and Excel formula recalculation.
- Confirm source provenance and snapshot freshness.
- Obtain owner approval before merging or releasing.

See [market data](market-data.md) for country audit and archive instructions.
