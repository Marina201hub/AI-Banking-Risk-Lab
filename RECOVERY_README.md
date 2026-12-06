# Recovery Planning v0.6.0

Educational synthetic bank model, not a regulatory recovery plan or an overall recovery capacity (ORC) calculation. All monetary amounts are UAH millions, including foreign currency liquidity expressed in UAH equivalent.

## Run

From the repository root with the v0.5.0 modules installed:

```sh
python -m unittest discover -v
python recovery_planning.py
```

The latter generates `recovery_paths.csv` and `recovery_summary.csv` using the existing synthetic credit portfolio and integrated quarterly engine.

## Configurable measures

```python
from recovery_planning import Plan, Measure
from risk_engine import simulate, SCENARIOS
plan = Plan((Measure(1, funding=120), Measure(2, injection=150, savings=2)), funding_rate=0.13)
rows = simulate(SCENARIOS['Combined'], plan=plan)
```

The above example uses the engine's simpler credit-loss assumptions unless a credit_model callback is supplied; the CSV demonstration uses the detailed credit portfolio. Funding and injections occur in the specified quarter. Funding interest is charged from the quarter of receipt; funding remains outstanding throughout the horizon. Savings recur from the specified quarter and cannot exceed baseline operating costs. Injection is assumed to qualify fully as capital immediately, without execution uncertainty. The default plan preserves prior-version recovery behaviour.

## Indicators

Illustrative lower red thresholds and green thresholds respectively: capital 250/300, CAR 10/13%, all-currency and FX LCR 100/120%, NSFR 100/115%. Red is below the lower threshold, yellow is at or above the lower threshold but below green, and green includes its threshold. Missing or nonfinite values are Unknown. Red takes precedence over Unknown, which takes precedence over Yellow and Green. Overall green requires all five indicators green. All minima met includes yellow and green. The summary reports the first red quarter and whether all minima were met at every modelled observation, including T0.

## Recovery effects

Capital uplift = capital with measures minus capital without measures. CAR uplift is in percentage points. Residual gaps measure shortfalls versus the assumed minimum capital and liquidity targets, not amounts of independently executable financing. Liquidity gaps overlap and must not be summed. The analysis compares a fixed plan against no measures, not maximum feasible recovery capacity. The example does not optimize timing or amounts. Currency allocation of cash and securities remains an assumption inherited from v0.4. There is no explicit FX funding measure, no funding maturity ladder, no execution probability, no regulatory eligibility verification, no asset-sale recovery option, and no formal escalation workflow. The inherited NII approximation includes wholesale funding sensitivity alongside separately modelled funding interest; a refined instrument-level reconciliation is needed. No public-report numerical calibration or bank proprietary information is included. The scenario engine raises an exception on unfunded cash shortfall rather than modelling resolution.

Seven additional unit tests cover schedule, input validation, legacy compatibility, empty plans, thresholds, comparison and capital injections. All 32 tests passed locally. No GitHub Actions or deployed app test has been performed.
