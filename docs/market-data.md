# Historical market data

Official archives: https://pages.stern.nyu.edu/~adamodar/New_Home_Page/dataarchived.html

Download the dated country risk or regional industry beta workbook. Convert each observation to CSV columns date,market,value,source,method. Use ISO dates and decimal premiums, not percentages. For industry data include region in market and select levered or unlevered beta explicitly. Do not mix methodologies or silently substitute missing countries. Preserve source vintage and workbook URL in source. The application does not verify uploaded observations. Historical CRP and industry workbooks are not bundled. All 28 catalog rows (rating, adjusted default spread and CRP) were compared with the January 5, 2026 published table on December 13, 2026: https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/ctryprem.html. All matched. Russia and Iran are unrated estimates; no CDS-based ERP is published for them in that table. The mature-market ERP is 4.23%. This is a fixed vintage, not current market data.

Unlevered beta is relevered using beta_L = beta_U * (1 + (1-tax)*D/E), assuming negligible debt beta. D/E uses market-value debt weight divided by equity weight. Financial firms may require a different approach.

The 2013–2025 US implied ERP values require a separate row-level audit against https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histimpl.html. US ERP and mature-market ERP are not necessarily interchangeable after a US sovereign downgrade.
