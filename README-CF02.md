# CF02 — Advanced WACC & Cost of Capital Engine

A corporate finance research application for estimating required returns, evaluating financing assumptions and comparing country risk. BRICS is the priority benchmark, with global custom comparisons.

## Workspaces
| Workspace | Capabilities |
|---|---|
| Dashboard | WACC, cost of equity, capital structure and contribution analysis |
| Calculator | CAPM, country exposure, peer and rolling beta, SEC historical debt cost, research imports |
| Scenarios | Sensitivity grid, configurable scenarios, BRICS and global comparisons |
| Reports | Formula-driven Excel, PDF, printable HTML and compatible DCF assumptions |

## Architecture
React, TypeScript, Vite, Recharts and FastAPI; pandas, SciPy, openpyxl and ReportLab. GitHub Actions validates Python and browser workflows.

## Run locally
```bash
git switch develop/cf02
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-capital-api.txt
python -m uvicorn capital_api:app --host 127.0.0.1 --port 8000
```
In a second terminal:
```bash
cd frontend
npm install
npm run dev
```
Open the URL printed by Vite. API documentation: http://127.0.0.1:8000/docs.

## Reference case
Risk-free 4%, beta 1.4, ERP 5%, debt cost 5%, tax 20%, debt weight 20%, zero CRP: cost of equity 11%, after-tax debt 4%, WACC 9.60%. Changing beta to 1.8 yields WACC 11.20%.

## Validation
[Python CI](https://github.com/Mvsteey/corporate-finance-toolkit/actions/runs/49141385139) and [browser CI](https://github.com/Mvsteey/corporate-finance-toolkit/actions/runs/49141385147) passed at 5f164fa. Local screenshots confirmed baseline calculations, scenario values and cross-page synchronization.

## Data limitations
Built-in country, ERP and industry benchmarks are provisional transcriptions, not independently verified or live quotes. Historical panels require local imports. SEC retrieval requires a compliant contact and network access; live acceptance remains outstanding. Historical accounting debt cost is not marginal borrowing cost. Excel desktop recalculation and final PDF visual acceptance remain outstanding.

[Methodology](docs/financial-methodology-audit.md) · [Data guide](docs/market-data.md) · [Release gates](docs/cf02-release-checklist.md) · [Changelog](CHANGELOG-CF02.md)

Release candidate only; no tag or merge approved. Educational research software, not investment advice.

## Historical sovereign research
The Scenarios workspace prioritizes exact-date imported country risk premiums. Select a date and up to 50 countries; unavailable observations remain N/A. Apply a selected CRP to the Calculator; Excel and PDF exports revalidate its provenance against the installed library. Legacy benchmarks are illustrative and unverified.

Local research inventory reported by the project owner: 65 US implied ERP, 1,542 CRP, 96 levered beta, 96 unlevered beta and 479 cash-adjusted beta observations (2,278 total). These are local imports, not a bundled or live data feed. Structural validation does not establish source accuracy or redistribution rights. Use a separately justified mature-market ERP for sovereign comparisons; historical US ERP is not automatically equivalent.

Release gate: do not distribute third-party workbooks or derived datasets without confirming applicable permissions. Local application operation has been reported successful by the owner; individual desktop export and live SEC acceptance evidence remains to be recorded.
