# AI Banking Risk Lab
## Live Demo

🚀 **[Launch AI Banking Risk Lab](https://ai-banking-risk-lab.streamlit.app)**

An interactive open-source Python platform for banking
risk management, stress testing and recovery planning.

### Key Features

- Integrated quarterly stress testing
- Capital adequacy and credit risk analysis
- FX risk, LCR and NSFR modeling
- IRRBB: Repricing GAP, NII and EVE
- Recovery planning and early warning indicators
- Interactive dashboards and CSV export
## Dashboard Screenshots

### Integrated Stress Testing

![Stress Testing Dashboard](overview.png)

### Interest Rate Risk (IRRBB)

![IRRBB and Repricing GAP](irrbb.png)

### Recovery Planning

![Recovery Planning Dashboard](recovery.png)

All screenshots demonstrate the research prototype
using synthetic banking data.


### AI Integration Roadmap

Planned integration with xAI Grok API for:

- AI-assisted financial risk analysis
- Stress testing interpretation
- Recovery planning recommendations
- Regulatory analysis and model validation

The current version (v0.7.0) uses a deterministic
Python risk engine. Grok integration is planned
for the next development stage.


![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Research%20Prototype-orange)

An independent open-source research project focused on banking risk management, financial stress testing and recovery planning. Current development milestone: **v0.7.0**.

## Quick start

Python 3.10+ is sufficient for the current calculation engine; no external libraries are required.

```sh
python -m unittest discover -v
python recovery_planning.py
```

The recovery demonstration generates quarterly and terminal results in CSV format. Use the latest recovery outputs for recovery analysis; earlier version CSVs are historical snapshots.

## Interactive dashboard

```sh
pip install -r requirements.txt
streamlit run app.py
```

The dashboard calls the integrated engine directly. Adjust the scenario and recovery actions, inspect risk indicators and export CSV results.

## Modules

| Module | Development status | Documentation |
|---|---|---|
| Capital and quarterly balance engine | Prototype | [Core](CORE_README.md) |
| Credit risk and ECL | Prototype | [Credit](CREDIT_README.md) |
| Liquidity risk | Prototype | [Liquidity](LIQUIDITY_README.md) |
| IRRBB: GAP, NII, EVE | Prototype | [IRRBB](IRRBB_README.md) |
| Recovery planning and indicators | Prototype | [Recovery](RECOVERY_README.md) |
| Dedicated FX API and EUR balance integration | Planned | — |
| Regulatory calibration and public data import | Planned | — |
| Interactive dashboard | Prototype | `app.py` |
| AI-assisted analysis | Planned | — |

## Research scope

The framework compares baseline, idiosyncratic, market-wide and combined stress scenarios over four quarters. It models synthetic credit losses, FX revaluation, interest-rate sensitivity, liquidity and capital. Recovery analysis compares paths with and without configurable measures, tracks indicator zones and reports residual shortfalls. It does not establish regulatory overall recovery capacity or verify feasibility of recovery actions.

## Author and data policy

Independent project by Marina Bogdanenko, Ukraine, a banking risk management professional with academic research experience in Python-based financial risk stress testing. All current model inputs are synthetic. No confidential bank or customer data or proprietary institutional models are included. Public data calibration is planned, not implemented.

## Validation and limitations

36 automated unit tests passed locally for the v0.7.0 development update.

The Streamlit dashboard has been successfully tested locally and deployed to Streamlit Community Cloud. Public access, interactive scenario controls, charts and CSV exports have been verified.

This is an educational research prototype using synthetic data, not a regulatory reporting calculator, official bank forecast or substitute for independent model validation.

See module documentation for assumptions and limitations.


## History and license

See [CHANGELOG.md](CHANGELOG.md). Licensed under [MIT](LICENSE).
