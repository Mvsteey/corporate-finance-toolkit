# Historical market data

Official archives: https://pages.stern.nyu.edu/~adamodar/New_Home_Page/dataarchived.html

Download the dated country risk or regional industry beta workbook. Convert each observation to CSV columns date,market,value,source,method. Use ISO dates and decimal premiums, not percentages. For industry data include region in market and select levered or unlevered beta explicitly. Do not mix methodologies or silently substitute missing countries. Preserve source vintage and workbook URL in source. The application does not verify uploaded observations. Historical CRP and industry workbooks are not bundled. The 28 catalog rows are labelled January 5, 2026, but independent row-level source verification has not been established. Treat them as provisional, not current market data.

Unlevered beta is relevered using beta_L = beta_U * (1 + (1-tax)*D/E), assuming negligible debt beta. D/E uses market-value debt weight divided by equity weight. Financial firms may require a different approach.

All 13 annual 2013–2025 US implied ERP (FCFE) observations were matched on December 13, 2026 against the January 2026 table at https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histimpl.html. US ERP and mature-market ERP are not necessarily interchangeable after a US sovereign downgrade.
