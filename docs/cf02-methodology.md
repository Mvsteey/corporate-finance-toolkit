# CF02 | Cost of capital methodology

All rates are decimals in code. CAPM: Ke = Rf + beta × ERP + exposure × country premium. WACC = (1-wD) × Ke + wD × Kd × (1-tax). The tax shield assumes full usability. Hamada unlevering assumes debt beta zero; peer asset betas are equally weighted. OLS uses paired simple returns with an intercept and classical t intervals; heteroskedasticity and serial dependence can invalidate these intervals. Use consistent frequency, currency and total-return definitions.

The official US Treasury daily par yield curve is retrieved on demand (10-year tenor), not bundled. Source: https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve . No API key. A Treasury par yield is a proxy for a nominal USD risk-free rate, not a local-currency rate. Uploaded return CSVs require date, market, stock columns; decimal simple returns, unique dates. Users must have rights to their input data. No commercial price history is redistributed.

Country premiums and exposure are analyst inputs, not estimated sovereign spreads. Do not combine a default-risk-bearing local government yield with an overlapping country premium. The synthetic spread grid is illustrative, not calibrated ratings. Interest expense / average carrying debt is backward-looking. Debt cost is held constant in leverage sensitivity; no claim of optimal leverage.

## Reproducible illustrative case

Rf 4%, beta 1.4, ERP 5%, debt cost 5%, tax 20%, debt weight 20% gives Ke 11%, after-tax debt 4%, WACC 9.6%. A 2% country premium at exposure 1 raises WACC to 11.2%. These are synthetic inputs, not a real company or country estimate. CF01 patch export rejects nonzero country adjustment because CF01 lacks a separate field.
