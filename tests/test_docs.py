import re
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
NUMBER = re.compile(r"[-+]?\d[\d,]*\.?\d*%?")


def numbers(text: str) -> set[str]:
    return {m.group(0).lstrip("+-").rstrip(".,") for m in NUMBER.finditer(text)}


@pytest.mark.skipif(not (ROOT / "outputs" / "key_findings.csv").exists(), reason="run analysis/run_all.py first")
def test_every_number_in_the_readme_findings_comes_from_the_scripts():
    findings = pd.read_csv(ROOT / "outputs" / "key_findings.csv")
    known = set()
    for text in findings.finding:
        known |= numbers(text)
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    section = readme.split("## What came out")[1].split("## How it was built")[0]
    section = re.sub(r"`[^`]*`", "", section)                       # script names
    unknown = [n for n in numbers(section) if n not in known and n not in {"2024", "2025", "2023", "3"}]
    assert not unknown, unknown


def test_readme_is_short_and_has_the_notice():
    lines = (ROOT / "README.md").read_text(encoding="utf-8").splitlines()
    assert len(lines) < 150
    assert "made up" in " ".join(lines[:6]).lower()


def output(name):
    return pd.read_csv(ROOT / "outputs" / name)


def test_limits_figures_in_the_readme_match_the_data_and_outputs():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    limits = readme.split("## Limits")[1].split("\n## ")[0]

    sales = pd.read_csv(ROOT / "data" / "sales_lines.csv")
    returns = pd.read_csv(ROOT / "data" / "returns.csv")
    returned = returns.groupby(["order_id", "line_no"]).return_qty.sum()
    lines = sales.join(returned, on=["order_id", "line_no"]).fillna({"return_qty": 0})
    month = lines.groupby(lines.order_date.str[:7])[["return_qty", "quantity"]].sum()
    rate = month.return_qty / month.quantity * 100
    assert f"December 2025 return rate is {rate['2025-12']:.2f}% of units" in limits
    # a typical month is the median of the other months
    assert f"about {rate.drop('2025-12').median():.1f}% in a typical month" in limits

    test = output("forecast_backtest.csv")
    code = {"Naive": "naive", "Moving average": "ma", "Seasonal naive": "snaive", "Seasonal index with trend": "index"}
    best = pd.Series([row[f"wape_{code[row.best_method]}_pct"] for _, row in test.iterrows()], index=test.category)
    assert f"from {best.min():.0f}% to {best.max():.0f}%, {best.mean():.1f}% on average" in limits
    apparel = test.set_index("category").loc["Apparel"]
    assert f"{best['Apparel']:.1f}% against {apparel.wape_naive_pct:.1f}%" in limits

    gain = output("promotions.csv").incr_gp.dropna()
    share = abs(gain.sum()) / output("kpis_by_year.csv").revenue.sum() * 100
    assert f"{gain.sum():,.0f} euros is small: about {share:.2f}% of revenue" in limits
    assert f"from {gain[gain > 0].sum():,.0f} euros of gains and {-gain[gain < 0].sum():,.0f} of losses" in limits

    assert f"were {returns.refund_amount.sum():,.0f} euros" in limits


def test_walkthrough_holding_costs_match_the_reorder_output():
    cost = output("reorder_points.csv").groupby("status").overstock_cost.sum()
    text = (ROOT / "docs" / "walkthrough.md").read_text(encoding="utf-8")
    assert f"holding cost of about {cost['Overstock']:,.0f} euros" in text
    assert f"another {cost['Obsolete stock']:,.0f} euros" in text
