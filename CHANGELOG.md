# Release notes

## v1.0.0 — Initial release

- Modular FCFF valuation engine, standalone FCFE calculation, CAPM and WACC.
- Historical Apple FY2024 case and FY2022–2024 operating history, with filing references and explicit assumptions.
- SEC Company Facts ingestion with annual-period and filing-cutoff controls.
- Five-tab Streamlit research interface, sensitivity heatmap, valuation waterfall and scenario analysis.
- Seeded Monte Carlo simulation, percentile markers and Spearman driver analysis.
- Excel workbook and printable HTML report exports.
- Reproducible Jupyter research notebook and financial methodology documentation.
- Automated financial, ingestion, presentation and application tests on Python 3.10 and 3.12.

### Validation and limitations

The application code at commit 89af411 passed both CI environments. Local operation was confirmed by the maintainer; dashboard screenshots were visually reviewed. Live SEC access is not part of offline CI. The Apple case is illustrative, not a market-calibrated price target; terminal reinvestment and cash classification require analyst judgement. See README and docs/apple-case.md.

Owner approved publication following visual review of the local application.
