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

Automated filing ingestion, detailed debt schedules, Monte Carlo simulation and
comparable valuation are future extensions. This is a research and modelling
tool, not investment advice.
