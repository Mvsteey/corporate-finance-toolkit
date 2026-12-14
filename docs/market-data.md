# Historical market data

Source references (not evidence of completed transcription audit):
- https://pages.stern.nyu.edu/~adamodar/New_Home_Page/dataarchived.html
- https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/ctryprem.html
- https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/histimpl.html
- https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/Betas.html
- https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/BetasGlobal.html

Built-in country, historical ERP and industry observations remain provisional. No independent row-level source audit is established. Do not treat rating or proxy labels as verified. US ERP and mature-market ERP need not be interchangeable.

Normalize dated workbooks to CSV columns date,market,value,source,method. Use ISO dates, decimal premiums and explicit regional industry labels. Preserve methodology and vintage. Do not impute missing observations. Excel percentage cells may already contain decimal values.

Use python -m src.archive_normalizer --help and python -m src.archive_batch --help. Inspect original worksheet names, headers and units before mapping. Install xlrd for legacy XLS. Acquisition manifest example is in data/research/archive-manifest.example.json. Verify archive links and usage permissions before redistribution.

Coverage and inventory diagnostics establish structural completeness, not source accuracy. Historical panels are not bundled. Hamada relevering assumes negligible debt beta and market-value D/E.

## Cash-adjusted beta
Separate research-only category: data/research/cash_adjusted_beta. Historical year-end dates are normalized labels, not confirmed observation dates. January 2025 snapshot uses workbook update date. Do not directly apply these operating asset betas to equity WACC without a separate cash and leverage adjustment. User reported 479 local observations from betaGlobal24.xls; source reconciliation remains outstanding. No third-party data bundled.
