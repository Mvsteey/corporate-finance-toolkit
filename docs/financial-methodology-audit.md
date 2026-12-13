# Financial methodology review
Reference case (synthetic, not market data): risk-free 4%, beta 1.2, mature ERP 5%, CRP 3%, exposure 0.5, debt cost 6%, tax 25%, debt weight 30%. Equity cost = 4% + 1.2 × 5% + 0.5 × 3% = 11.5%; after-tax debt = 4.5%; WACC = 0.7 × 11.5% + 0.3 × 4.5% = 9.4%.

Hamada unlevering assumes debt beta zero and a tax shield consistent with the formula. Beta 1.4, D/E 0.5 and tax 20% give asset beta 1.0; target D/E 0.75 gives equity beta 1.6. Peer aggregation is equally weighted. Use market value capital weights and currency-consistent risk-free rates and cash flows. Country exposure is a separate assumption, not necessarily equal to domicile; avoid double-counting CRP in ERP or risk-free rate.

Historical interest expense / average debt (6 / 100 = 6%) is a backward-looking accounting proxy, not marginal borrowing cost. Tax shield assumes deductibility and sufficient taxable income. OLS beta uses paired simple returns; classical confidence intervals do not correct for heteroskedasticity or serial dependence. Rolling windows have an expanding warm-up. Synthetic credit spreads are illustrative only. CF01 export rejects nonzero country adjustments rather than silently changing risk-free rates.

Regression tests use synthetic independently calculated examples. This is a formula review, not an independent audit of historical source observations or live SEC data. Release gates remain source audit, historical population, browser and export acceptance, and user approval.
