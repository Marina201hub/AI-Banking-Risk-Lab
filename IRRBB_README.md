# IRRBB module v0.5.0

Educational synthetic bank model. All monetary amounts are UAH millions, including translated USD positions. Python 3.10+; standard library only.

## Run

- `python -m unittest discover -v` (from repository root with existing v0.4 files)
- `python credit_demo.py` for integrated paths
- `python -c "from irrbb import *; from risk_engine import Bank; print(evaluate(positions(Bank())))"` for standalone sensitivity

## Methods

`positions` allocates loans, securities, deposits and wholesale funding into assumed repricing/maturity buckets. Cash and non-interest-sensitive items are excluded. RSA and RSL are positive amounts; GAP = RSA - RSL. USD balances are translated at the opening exchange rate. Deposit beta is an assumed pass-through multiplier. NII sensitivity is signed principal times rate shock times beta times remaining horizon after repricing, with constant balances in the standalone calculation. EVE discounts signed coupon and principal flows using continuous discounting and assumed flat currency curves. Floating-rate positions use an effective principal flow at next reset, a simplified repricing proxy. EVE is a diagnostic and is not deducted from accounting capital or P&L. Integrated engine replaces the prior fixed-gap NII adjustment; it uses opening-quarter balances and original synthetic repricing allocations over successive portions of the annual horizon. Base quarterly NII remains a separate synthetic assumption of 12. Funding cost is separately accounted for as in v0.4; wholesale position includes recovery funding in sensitivity. This is a simplified dynamic approximation, not instrument-level tracking of repricing vintages.

Six illustrative shock shapes are provided. Amplitude, curves, coupons, deposit behaviour and allocation fractions are synthetic, not prescribed supervisory parameters. The standalone demonstration uses 400 bp. NII is shown for all six shapes as exploratory analytics. Negative changes mean losses relative to baseline. No EUR positions, derivatives, optionality, prepayments, detailed NMD modelling, rate floors or currency-specific supervisory shock calibration. Credit and liquidity models retain their earlier limitations. No bank proprietary data or public-report numerical calibration is included. The EVE figure covers only the modelled interest-sensitive positions, not all economic equity components.

Reference: Basel Framework SRP31, effective 2026-01-01: https://www.bis.org/committees/bcbs/basel-framework/standard/srp/31/inforce/2026-01-01/published/2024-07-16

## Files

- irrbb.py: standalone analytics
- risk_engine.py: updated integrated engine
- test_irrbb.py: six additional tests
- irrbb_gap.csv: initial GAP profile
- irrbb_results.csv: six sensitivities
- integrated_results_v05.csv: quarterly integrated credit/liquidity/capital paths

The previous example_results.csv, credit_results.csv and liquidity_results.csv are historical version outputs; use integrated_results_v05.csv for current integrated results. All 25 tests passed in the local environment; GitHub Actions and Streamlit deployment have not been verified.
