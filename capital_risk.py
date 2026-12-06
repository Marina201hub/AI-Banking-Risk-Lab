"""Illustrative bank capital stress test using synthetic data only."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Scenario:
    name: str
    credit_losses: float
    market_losses: float
    operating_losses: float
    rwa_growth: float


def stress_test(capital: float, rwa: float, scenario: Scenario,
                target_ratio: float = 0.10,
                capital_floor: float = 250.0) -> dict:
    """Amounts in UAH millions; ratios as decimals. No regulatory certification."""
    if rwa <= 0 or scenario.rwa_growth <= -1:
        raise ValueError("Risk-weighted assets must remain positive")
    if not 0 <= target_ratio <= 1 or capital_floor < 0:
        raise ValueError("Invalid capital thresholds")
    if min(scenario.credit_losses, scenario.market_losses,
           scenario.operating_losses) < 0:
        raise ValueError("Losses must be non-negative")
    total_losses = (scenario.credit_losses + scenario.market_losses
                    + scenario.operating_losses)
    stressed_capital = capital - total_losses
    stressed_rwa = rwa * (1 + scenario.rwa_growth)
    ratio = stressed_capital / stressed_rwa
    required_capital = max(capital_floor, target_ratio * stressed_rwa)
    shortfall = max(0.0, required_capital - stressed_capital)
    return {
        "scenario": scenario.name,
        "capital": stressed_capital,
        "rwa": stressed_rwa,
        "ratio": ratio,
        "shortfall": shortfall,
        "status": "PASS" if shortfall == 0 else "BREACH",
    }


SCENARIOS = (
    Scenario("Baseline", 0, 0, 0, 0),
    Scenario("Idiosyncratic", 100, 10, 20, 0.05),
    Scenario("Market-wide", 90, 60, 15, 0.15),
    Scenario("Combined", 170, 70, 30, 0.20),
)


if __name__ == "__main__":
    print("Synthetic bank capital stress test (UAH million)")
    print(f"{'Scenario':<16}{'Capital':>10}{'RWA':>10}"
          f"{'CAR':>10}{'Shortfall':>12}{'Status':>10}")
    for scenario in SCENARIOS:
        r = stress_test(500, 3000, scenario)
        print(f"{r['scenario']:<16}{r['capital']:>10.1f}"
              f"{r['rwa']:>10.1f}{r['ratio']:>10.2%}"
              f"{r['shortfall']:>12.1f}{r['status']:>10}")
