#  Cost of Capital Analytics

A financial research workspace for estimating required returns, evaluating capital structure and comparing country risk, with BRICS as a priority and global coverage through custom inputs.

## Features
- CAPM and market-value WACC, scenario analysis and sensitivity grids.
- Regression and rolling beta, industry beta relevering, SEC accounting debt cost.
- Historical US implied ERP (2013–2025), custom CSV research and country comparisons.
- React/TypeScript interface, FastAPI backend, formula-driven Excel and PDF reports.

## Run locally
```bash
git switch develop/cf02
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-capital-api.txt
python -m uvicorn capital_api:app --host 127.0.0.1 --port 8000
```
In another terminal:
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173. API documentation: http://127.0.0.1:8000/docs.

## Validation
Both CI workflows passed on 8e5d407, including browser navigation, report downloads and the high-severity npm audit gate. See [QA run](https://github.com/Mvsteey/corporate-finance-toolkit/actions/runs/49104268013).

## Data and limitations
All 13 annual US implied ERP observations were matched to the January 2026 NYU Stern historical FCFE table on December 13, 2026. This is a fixed vintage, not a live feed. All 28 country catalog rows match the published January 5, 2026 table; historical CRP and industry datasets require user import. SEC live retrieval depends on availability and contact identification. Excel application recalculation and revised PDF visual inspection remain pending. Research snapshots are not live formulas.

See [methodology and setup](docs/cf02-guide.md), [market data](docs/market-data.md), and [QA notes](docs/cf02-qa.md).

## Release status
Development candidate; not merged or released. No investment advice.
