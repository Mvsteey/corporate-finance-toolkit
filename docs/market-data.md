# Historical market data

Official archives: https://pages.stern.nyu.edu/~adamodar/New_Home_Page/dataarchived.html

Download the dated country risk or regional industry beta workbook. Convert each observation to CSV columns date,market,value,source,method. Use ISO dates and decimal premiums, not percentages. For industry data include region in market and select levered or unlevered beta explicitly. Do not mix methodologies or silently substitute missing countries. Preserve source vintage and workbook URL in source. The application does not verify uploaded observations. Historical CRP and industry workbooks are not bundled. Full country catalog audit has not been established. This verifies transcription, not the economic validity of the estimates. Russia and Iran are unrated; no sovereign CDS estimate is published for either.

Unlevered beta is relevered using beta_L = beta_U * (1 + (1-tax)*D/E), assuming negligible debt beta. D/E uses market-value debt weight divided by equity weight. Financial firms may require a different approach.

Historical ERP transcription has not been independently established.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histimpl.html. US ERP and mature-market ERP are not necessarily interchangeable after a US sovereign downgrade.

Ten industry benchmark pairs are provisional; independent transcription audit pending.html and BetasGlobal.html are included. Historical panels remain import-only.

## Coverage diagnostics
POST /api/market-series/{kind}/coverage accepts csv, start_year, end_year and markets. Reports missing years, multiple observations per year, source and method sets. Structural validation does not establish source accuracy. No missing observations are imputed.

## Archive extraction
Independent ERP source audit remains outstanding. Archive index inspected; individual workbook downloads blocked in current environment.

Use python -m src.archive_normalizer --help. Explicitly map the worksheet, zero-based header row, exact columns, date and numeric unit. Excel numeric percentage cells are stored as decimals; choose decimal for these. Install xlrd for legacy .xls files. Each CSV has a JSON manifest with SHA256 and missing observations. No source values have been acquired in this phase.
January 2025 archive links:
- https://pages.stern.nyu.edu/~adamodar/pc/archives/ctryprem24.xlsx
- https://pages.stern.nyu.edu/~adamodar/pc/archives/betaGlobal24.xls

## Local archive processing
Install requirements.txt (includes xlrd for legacy .xls). Run python -m src.archive_normalizer --help. Inspect workbook sheet names and columns with pandas.ExcelFile and read_excel before selecting mappings. For the country workbook, separate rating and proxy sections to preserve methodologies. Upload normalized CSV via Calculator > Historical market intelligence; select CRP or beta as appropriate. Do not treat vintage as current data.
