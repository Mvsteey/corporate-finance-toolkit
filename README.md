# Corporate Finance Toolkit

## CF01 — Discounted cash flow valuation

A Python research application for estimating enterprise and equity value from operating forecasts. The calculation engine is independent of the interface, and the historical Apple case can be reproduced without network access.

### Historical case: Apple Inc., FY2024

| Measure | Base case |
| --- | ---: |
| Enterprise value | USD 1,487.13bn |
| Equity value | USD 1,521.35bn |
| Value per share | USD 98.74 |
| WACC | 9.7422% |
| Terminal growth | 2.50% |

Fiscal year-end anchor: 28 September 2024; filing information cutoff: 1 November 2024. The estimates use illustrative forward assumptions, not calibrated market inputs. They are not a current price target.

[Research notebook](notebooks/apple_dcf.ipynb) · [Source data and assumptions](docs/apple-case.md) · [Methodology](docs/cf01-methodology.md)

### Run locally

Python 3.10 or 3.12 recommended.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
streamlit run app.py
```

Select the synthetic example or Apple FY2024, or upload a JSON assumptions file following [the example schema](data/dcf_example.json). Rates are decimals in JSON; monetary inputs and share counts must use consistent scales. The dashboard provides operating forecasts, a WACC/growth heatmap, valuation bridge, scenarios, seeded Monte Carlo analysis and Excel export (calculated values, not spreadsheet formulas).

### Data and methodology

Annual FCFF is discounted at CAPM-based WACC; terminal cash flow is explicitly forecast. A separate FCFE function accepts externally prepared equity cash flows. SEC Company Facts retrieval covers standard consolidated US GAAP concepts across the three statements, retaining filing dates and accession identifiers. Missing or ambiguous facts are flagged. The live importer is a review tool, not an automatic conversion into valuation assumptions. It requires a name and contact email for SEC fair access, not an API key.

Bundled Apple figures are manually transcribed from the [2024 Form 10-K](https://www.sec.gov/Archives/edgar/data/320193/000032019324000123/aapl-20240928.htm) and [2023 Form 10-K](https://www.sec.gov/Archives/edgar/data/320193/000032019323000106/aapl-20230930.htm). No third-party market-price dataset is redistributed.

### Repository layout

| Path | Purpose |
| --- | --- |
| src/dcf.py | Forecast and valuation engine |
| src/sec.py | Annual XBRL fact extraction |
| src/analytics.py | Sensitivity and historical diagnostics |
| src/simulation.py | Monte Carlo valuation |
| app.py | Streamlit research interface |
| notebooks/apple_dcf.ipynb | Reproducible case study |
| tests/ | Financial, data and application regression tests |

### Validation

GitHub Actions runs the offline test suite, application interaction tests, compilation and notebook execution on Python 3.10 and 3.12. [Workflow history](../../actions). Execute the notebook locally with:

```bash
jupyter nbconvert --to notebook --execute notebooks/apple_dcf.ipynb --output /tmp/apple_dcf.executed.ipynb
```

### Limitations

The model assumes constant operating and reinvestment ratios, target financing weights and full tax-shield usability. The Apple case uses carrying debt, weighted-average diluted shares and unrestricted cash as proxies; implied terminal incremental returns are high. Monte Carlo distributions are illustrative and conditional on accepted draws. Historical facts share a filing cutoff rather than separate annual vintages. Custom XBRL tags, full debt schedules, footnote adjustments and market-calibrated inputs are outside scope. Live SEC connectivity and browser visual review are not covered by offline CI.

Research software, not investment advice. Repository publication and licensing are subject to owner approval.

### Dashboard navigation

Five tabs separate the overview, financial statements, valuation, risk analysis and data provenance. The valuation tab exports an Excel workbook and a self-contained printable HTML report. Apple values use USD billions/trillions where appropriate; uploaded inputs retain their original units. Simulation results persist across reruns while assumptions and draw count remain unchanged. Browser layout and print rendering require local visual acceptance.
