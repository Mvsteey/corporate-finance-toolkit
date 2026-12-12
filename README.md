# Corporate Finance Toolkit

A collection of reproducible corporate finance models.

## CF01 | Discounted cash flow valuation

The initial release provides an annual FCFF valuation engine, CAPM and WACC,
explicit terminal-year forecast, enterprise-to-equity bridge, a separate FCFE
valuation function, sensitivity and scenario analysis, and Excel export through
a Streamlit interface.

### Run locally

Requires Python 3.10 or later.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
streamlit run app.py
```

The example is a synthetic company, not a market valuation. Upload a JSON file
using the schema in [data/dcf_example.json](data/dcf_example.json) to analyse
another company. Rates are decimals; revenue, debt, cash and shares must use
consistent units. See [methodology and limitations](docs/cf01-methodology.md).

### Layout

- `src/dcf.py`: dependency-free valuation calculations
- `app.py`: interactive analyst interface and Excel export
- `tests/test_dcf.py`: financial calculation regression tests
- `data/dcf_example.json`: synthetic assumptions

### Scope

Detailed debt schedules, custom XBRL tags and comparable valuation are future extensions. This is a research and modelling
tool, not investment advice.

## Historical case and uncertainty

Select Apple FY2024 in the sidebar for a historical case based on its annual filing. See [source and assumptions](docs/apple-case.md). The SEC panel retrieves annual operating facts by CIK, fiscal end and filing cutoff; supply your own identifying contact email in the session. No API key is required. The simulation panel reports seeded conditional percentiles and rejected draws. GitHub Actions runs offline tests on pushes and pull requests.

## Research workflow

The SEC importer covers standard consolidated US GAAP income statement, balance sheet and cash flow concepts. Missing or ambiguous facts are flagged, not imputed. Company-specific extensions and footnote adjustments require manual review. Historical facts use the selected filing cutoff, not separate vintage cutoffs for each year. The Apple case includes a three-year manually transcribed history from the FY2024 filing and FY2023 filing (balance sheet FY2022). See [research notebook](notebooks/apple_dcf.ipynb). Run with Jupyter or execute using `jupyter nbconvert --to notebook --execute notebooks/apple_dcf.ipynb --output /tmp/apple_dcf.executed.ipynb`. CI includes Streamlit interaction tests and notebook execution. Live SEC access requires a contact email and network access; tests use offline fixtures.
