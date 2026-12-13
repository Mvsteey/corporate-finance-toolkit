# Historical market data

Official archives: https://pages.stern.nyu.edu/~adamodar/New_Home_Page/dataarchived.html

Download the dated country risk or regional industry beta workbook. Convert each observation to CSV columns date,market,value,source,method. Use ISO dates and decimal premiums, not percentages. For industry data include region in market and select levered or unlevered beta explicitly. Do not mix methodologies or silently substitute missing countries. Preserve source vintage and workbook URL in source. The application does not verify uploaded observations. Historical CRP and industry workbooks are not bundled. Full country catalog audit has not been established. This verifies transcription, not the economic validity of the estimates. Russia and Iran are unrated; no sovereign CDS estimate is published for either.

Unlevered beta is relevered using beta_L = beta_U * (1 + (1-tax)*D/E), assuming negligible debt beta. D/E uses market-value debt weight divided by equity weight. Financial firms may require a different approach.

Historical ERP transcription has not been independently established.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histimpl.html. US ERP and mature-market ERP are not necessarily interchangeable after a US sovereign downgrade.

Ten industry benchmark pairs are provisional; independent transcription audit pending.html and BetasGlobal.html are included. Historical panels remain import-only.

## Coverage diagnostics
POST /api/market-series/{kind}/coverage accepts csv, start_year, end_year and markets. Reports missing years, multiple observations per year, source and method sets. Structural validation does not establish source accuracy. No missing observations are imputed.

## Source audit, 2026-12-13
All 13 existing 2013–2025 ERP values were compared against the last column (Implied ERP FCFE) of https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histimpl.html, January 2026 vintage; all matched. This audit does not cover country or industry values. The archive index lists annual country workbooks 2001–2025 and regional industry workbooks 2012–2025; the individual files have not yet been ingested.
