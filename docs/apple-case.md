# Apple Inc. | FY2024 historical valuation case

Fiscal year ended 28 September 2024; information cutoff 1 November 2024.
Source: [Form 10-K, accession 0000320193-24-000123](https://www.sec.gov/Archives/edgar/data/320193/000032019324000123/aapl-20240928.htm), statements of operations, balance sheets, cash flows and note 4.

Reported USD millions: revenue 391,035; operating income 123,216; D&A 11,445; PP&E purchases 9,447; commercial paper 9,967; current term debt 10,912; noncurrent term debt 85,750. Weighted average diluted shares 15,408.095 million. Cash and securities 156,650 less restricted escrow 15,800 = 140,850. Debt carrying amount 106,629 proxies market value. All unrestricted cash and securities are treated as excess for illustration; operating cash needs are not separately estimated.

Forecast assumptions (not observed market inputs): growth 6%, 5.5%, 5%, 4%, 3.5%; constant historical EBIT margin and D&A ratio; capex 3.5% of revenue (above historical 2.42%); marginal tax 21%; incremental NWC 1% of revenue growth; risk-free 4%, beta 1.2, ERP 5%, debt cost 4.5%, target debt weight 4%, perpetual growth 2.5%. Positive net reinvestment is assumed. Weighted-average diluted shares proxy the valuation-date diluted count. No separate lease, tax liability or option adjustment. The escrow liability is assumed settled by excluded escrow assets. This is a historical teaching case, not a current price target or backtest.

The JSON is a manually transcribed and analyst-adjusted snapshot, not an API response. The live SEC panel retrieves operating facts for review; balance sheet adjustments and forward assumptions remain analyst decisions.

Monte Carlo uses independent normal shocks to margin, ERP and terminal growth, plus a common growth shock across forecast years. Invalid draws are rejected and counted; percentiles are conditional on admissibility. Distributions are illustrative, not statistically calibrated, and do not imply confidence intervals.

Historical comparison: data/apple_history.csv contains selected FY2022–2024 consolidated figures transcribed from the FY2024 filing and [FY2023 filing](https://www.sec.gov/Archives/edgar/data/320193/000032019323000106/aapl-20230930.htm) for FY2022 balance sheet. Amounts in USD millions. Historical margins and balance sheet residuals are computed in src/analytics.py. No market-price comparison is made.
