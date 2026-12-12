# CF01 methodology

Annual nominal cash flows, end-of-year discounting, consistent currency and scale.

FCFF = EBIT × (1 − tax) + D&A − capex − change in operating NWC.
Operating NWC is modelled as a constant share of revenue. Forecast EBIT margin,
tax and reinvestment ratios are constant. The terminal year is explicitly
forecast at the perpetual growth rate rather than multiplying final FCFF by
one plus growth when working-capital investment changes.

CAPM: Ke = Rf + beta × ERP.
WACC = (1 − debt weight) × Ke + debt weight × Kd × (1 − tax).
Debt weight is a target market-value financing weight, not book leverage.

Enterprise value = discounted explicit FCFF + discounted Gordon terminal value.
Equity value = enterprise value − debt + excess cash.
Value per share = equity value / diluted shares.

FCFE is a separate API accepting externally forecast equity cash flows including
after-tax interest and net borrowing; it does not automatically derive a debt
schedule. Do not subtract debt again from FCFE valuation.

The example is synthetic, not a traded company. All monetary values are USD
millions and shares are millions. No third-party data is bundled. JSON inputs
can be prepared from legally reusable filings; automated filing ingestion is
not implemented. Cash is assumed excess, debt is assumed market value; leases,
minority interests, pensions and other non-operating assets require adjustments.
Tax shields assume full usability. Stable growth and reinvestment assumptions
require analyst review, including implied terminal return on capital. Negative
terminal cash flow is rejected. Sensitivities vary ERP and terminal growth;
scenarios shift forecast growth and EBIT margin by two percentage points.
No investment recommendation is implied.
