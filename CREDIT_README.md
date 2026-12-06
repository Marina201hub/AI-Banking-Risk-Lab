# Credit Risk Module — v0.3.0 prototype

## Run
Python 3.10+; standard library only.

```sh
python -m unittest -v
python credit_demo.py
```

`credit_demo.py` writes `credit_results.csv` (quarterly integrated results) and `credit_exposures.csv` (400 borrower/scenario records at Q4). Amounts are UAH millions except original-currency principal. Dates are relative quarters from the illustrative T0 of 2026-11-01. All exposures and parameters are fictional and reproducible (seed 42); no bank records are included. Existing `risk_engine.py` callers retain their legacy behavior; `credit_demo.py` opts into the new credit model. The legacy `example_results.csv` describes v0.2, not this version.

## Methodology
100 fictional corporate borrowers, one facility each. The integrated demo retains 1,000m UAH and 15m USD of loans; EUR is supported by the standalone portfolio generator, not yet by the integrated balance sheet. Sector labels are descriptive, not sector-specific stress calibration. The opening allowance is recalculated from the synthetic portfolio, so opening equity and capital differ from v0.2. All loans have constant principal and no contractual amortization over the projection. The remaining lifetime is held constant for the simplified ECL calculation. Stage assignment is a stylized SICR rule based on grade migration; initial stage 2 and stage 3 persist. The class-to-PD curve is invented and is not an NBU-prescribed range. Migration is capped at grade 9 for performing loans; the two largest initially performing exposures are explicitly defaulted in Q1 under idiosyncratic/combined scenarios and remain in default. Rankings use T0 UAH equivalents. Collateral is denominated in UAH with a scenario haircut and an illustrative 80% recovery factor; accounting recoveries are discounted by one year at a fixed illustrative EIR. No collateral eligibility assessment is performed.

Prudential-style proxy: EAD × annual PD × LGD. This is not an implementation of Resolution 351. Accounting proxy: stage 1 uses first-year default probability, stage 2 sums survival-adjusted marginal default probabilities over assumed lifetime; stage 3 assumes immediate default. Losses are discounted at EIR. Each output is conditional on one scenario; no scenario-weighted booked IFRS 9 allowance, full contractual cash flows, off-balance-sheet EAD, or supervisory adjustments are implemented. NPL proxy uses stage 3, not the official NPL definition. Concentration proxy uses largest single gross exposure / illustrative capital, not regulatory H7 (undefined for non-positive capital).

The integrated engine uses the change in the model allowance as the credit-related P&L charge, including FX translation of the allowance. Gross FX revaluation is computed separately; legacy additive default losses are bypassed. The prudential proxy is reported separately, not deducted again from profit or capital. Any regulatory shortfall deduction is not yet implemented. Recovery measures affect funding, operating costs and equity only, not borrower risk. Negative capital is retained; no insolvency resolution mechanics are included. Liquidity and capital ratios remain illustrative proxies from v0.2. Scenario severity and recovery capacity are not calibrated to actual bank data or regulatory requirements.

## References / further implementation
- NBU, Resolution 351: https://bank.gov.ua/ua/legislation/Resolution_30062016_351
- BIS, IFRS 9 and expected loss provisioning: https://www.bis.org/publications/fsi-summary-ifrs-9-and-expected-loss-provisioning-executive-summary
- Public reporting was identified as a potential calibration source but is not used in this version. No source bank spreadsheets are redistributed.

Educational research prototype under the repository MIT license; not a certified regulatory calculator or a forecast of any actual institution.
