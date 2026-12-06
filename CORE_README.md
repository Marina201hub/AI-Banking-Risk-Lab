# AI Banking Risk Lab — v0.2.0 calculation core

Independent educational prototype. All input amounts are independently chosen synthetic values in UAH millions unless specified. No employer data or internal models are included. The uploaded public reports have not been used to calibrate this version.

## Run (Python 3.10+; standard library only)

```sh
python -m unittest -v test_risk_engine
python risk_engine.py
```

The second command produces `example_results.csv` with T0 and four quarterly observations per path (baseline and three stresses with/without recovery). T0 is intended as 2026-11-01; periods are relative, not calendar-quarter ends.

## Method

The balance sheet is translated using quarter-end USD/UAH; FX income uses the opening net USD position. EUR is a scenario reference rate only; the synthetic balance has no EUR positions. Rates are hypothetical, not NBU observations. Deposit and wholesale runoff are distributed over four quarters using original balances. Securities are sold at book value to cover cash withdrawals if needed. Incremental credit loss is a PD/LGD proxy plus an assumed separate default-cohort loss. Allowances reduce net assets. Property impairment reduces other assets. Income uses a stylised repricing gap. Recovery assumes UAH 120m funding at 13% in Q1, UAH 150m equity injection in Q2 and lower operating costs from Q2. No assurance of feasibility. Equity is derived from assets minus liabilities; its movement is independently reconciled to profit and capital injection. Capital, RWA, concentration, NPL, leverage, LCR and NSFR are illustrative proxies; thresholds 250m and 10% are model assumptions, not verified current rules.

## Limits and next steps

No actual IFRS 9 staging, NBU 351 class migration, regulatory RWA/LCR/NSFR, currency-specific LCR, EVE, NBU API, public report import, early-warning framework or formal recovery capacity calculation yet. Concentration exposure is fixed. Credit loss and default-cohort inputs are stylised and not a borrower-level model. There is no tax, amortisation, new lending, securities valuation shock or separate FX cash account. Liquidity shortfalls beyond available securities raise an error rather than simulating insolvency. This is not an official regulatory calculator, a bank forecast or an investment recommendation. Six unit tests verify accounting bridges, sample FX, gap logic and basic scenario behaviour; they do not constitute model validation.
