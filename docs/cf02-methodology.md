# CF02 | Cost of capital methodology

All rates are decimals in code. CAPM: Ke = Rf + beta × ERP + exposure × country premium. WACC = (1-wD) × Ke + wD × Kd × (1-tax). The tax shield assumes full usability. Hamada unlevering assumes debt beta zero; peer asset betas are equally weighted. OLS uses paired simple returns with an intercept and classical t intervals; heteroskedasticity and serial dependence can invalidate these intervals. Use consistent frequency, currency and total-return definitions.

The official US Treasury daily par yield curve is retrieved on demand (10-year tenor), not bundled. Source: https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve . No API key. A Treasury par yield is a proxy for a nominal USD risk-free rate, not a local-currency rate. Uploaded return CSVs require date, market, stock columns; decimal simple returns, unique dates. Users must have rights to their input data. No commercial price history is redistributed.

Country premiums and exposure are analyst inputs, not estimated sovereign spreads. Do not combine a default-risk-bearing local government yield with an overlapping country premium. The synthetic spread grid is illustrative, not calibrated ratings. Interest expense / average carrying debt is backward-looking. Debt cost is held constant in leverage sensitivity; no claim of optimal leverage.

## Reproducible illustrative case

Rf 4%, beta 1.4, ERP 5%, debt cost 5%, tax 20%, debt weight 20% gives Ke 11%, after-tax debt 4%, WACC 9.6%. A 2% country premium at exposure 1 raises WACC to 11.2%. These are synthetic inputs, not a real company or country estimate. CF01 patch export rejects nonzero country adjustment because CF01 lacks a separate field.

## Dated empirical research extensions

Apple FY2024 Form 10-K, Item 5, https://www.sec.gov/Archives/edgar/data/320193/000032019324000123/aapl-20240928.htm : six rounded cumulative total return levels (2019–2024) produce five paired annual returns. This small-sample regression is exploratory; no claim of a reliable trading or valuation beta. The general CSV estimator retains its 12-observation minimum. No commercial daily price dataset is redistributed.

Aswath Damodaran, Country Default Spreads and Risk Premiums, January 5 2026, https://pages.stern.nyu.edu/~adamodar/New_Home_Page/datafile/ctryprem.html : selected numerical estimates only, mature ERP 4.23%, country premiums Brazil 3.24%, Russia 3.90%, India 2.85%, China 0.91%, South Africa 3.90%. Russia is unrated and its estimate particularly uncertain. These are attributed estimates, not observed returns. The comparison holds user financing assumptions fixed, including tax and debt cost, and uses a common nominal USD rate. It isolates the equity country-risk channel, not actual national corporate WACC. The 2026 premiums are not applied retroactively to the 2024 Apple case. The source notes US sovereign default risk; a Treasury yield must be adjusted if a strictly default-free USD rate is required.

SEC financing extraction uses the existing point-in-time annual fact selector. Strict debt scope: current and noncurrent term debt plus commercial paper; no missing value is silently zero-filled. Other borrowings and leases may require separate reconciliation. Interest expense may be absent from standard tags; cash interest paid is not substituted. Historical cost is only calculated when all components are available. Live retrieval requires an identifying contact; it is not exercised by offline CI.

Excel and printable HTML exports contain current assumptions, base results, BRICS scenarios, filing-based beta and source references. They do not include live SEC retrieval results or uploaded returns. Rates are decimals.


## Rolling beta extension

User-uploaded return CSVs can be analysed with trailing 24-observation OLS beta. Each estimate is dated at the final observation in its window and includes R-squared and observation count. The API permits window configuration; a minimum of 12 paired returns is enforced. Estimates are backward-looking and sensitive to window, benchmark, currency, frequency and outliers. Classical OLS intervals are not robust to heteroskedasticity or serial correlation. No third-party market data is redistributed.


## Historical SEC cost of debt

The series divides annual reported interest expense by average opening and closing gross debt. Gross debt includes current and noncurrent long-term debt and commercial paper. Missing facts are flagged incomplete, never imputed as zero. Facts are selected from annual 10-K/10-K-A filings available by the as-of cutoff. This is a backward-looking accounting proxy, not a quoted marginal borrowing rate; leases, discounts, capitalised interest and taxonomy coverage affect comparability.
