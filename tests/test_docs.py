import re
import zipfile
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import openpyxl
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
NUMBER = re.compile(r"[-+]?\d[\d,]*\.?\d*%?")


def series_names(chart: int) -> list[str]:
    with zipfile.ZipFile(ROOT / "Excel_Retail_Operations_Dashboard_v2.xlsx") as book:
        xml = book.read(f"xl/charts/chart{chart}.xml").decode("utf-8")
    return re.findall(r"<c:ser>.*?<c:tx>\s*<c:v>(.*?)</c:v>", xml, re.S)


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


def test_the_holding_cost_cell_says_what_it_adds_up():
    book = openpyxl.load_workbook(ROOT / "Excel_Retail_Operations_Dashboard_v2.xlsx", read_only=True, data_only=True)
    sheet = book["Inventory"]
    label, value = sheet["D7"].value, sheet["G7"].value
    book.close()
    cost = output("reorder_points.csv").groupby("status").overstock_cost.sum()
    assert label == "Holding cost of overstock and obsolete stock"
    assert value == pytest.approx(cost["Overstock"] + cost["Obsolete stock"], abs=0.1)     # the csv is rounded per SKU
    assert cost.sum() == pytest.approx(value, abs=0.1)      # no other status carries a cost
    text = (ROOT / "docs" / "walkthrough.md").read_text(encoding="utf-8")
    assert f"shows the two together, {value:,.0f} euros" in text


def test_the_obsolete_holding_cost_is_for_the_excess_units_only():
    obsolete = output("reorder_points.csv").query("status == 'Obsolete stock'")
    text = (ROOT / "docs" / "walkthrough.md").read_text(encoding="utf-8")
    assert f"hold {obsolete.on_hand_end.sum():,.0f} units. About {obsolete.overstock_units.sum():,.0f} of them" in text


def test_the_workbook_headings_say_what_they_show():
    path = ROOT / "Excel_Retail_Operations_Dashboard_v2.xlsx"
    book = openpyxl.load_workbook(path, read_only=True)          # a full load takes minutes
    inventory = book["Inventory"]
    assert inventory["U35"].value == inventory["D7"].value
    assert inventory["T35"].value == "Units above ROP + EOQ"
    with zipfile.ZipFile(path) as parts:                          # read-only mode has no merged cells
        assert sum(b'<mergeCell ref="A14:I14"' in parts.read(n) for n in parts.namelist() if n.startswith("xl/worksheets/")) == 1
    for sheet, cell in [("Products", "A12"), ("Scenarios", "E25"), ("Customers", "C29"), ("Returns", "J6"),
                        ("Returns", "H18"), ("Returns", "J31"), ("Checks", "B7"), ("Checks", "B21"),
                        ("Checks", "B26"), ("Checks", "B33"), ("Calc_Customers", "E4"), ("Calc_Sku", "D4"),
                        ("Calc_Dashboard", "B41")]:
        assert "before returns" in book[sheet][cell].value, (sheet, cell)
    for sheet, cell in [("Start_Here", "C28"), ("Assumptions", "C9")]:
        assert "holding cost of overstock and obsolete stock" in book[sheet][cell].value, (sheet, cell)
    names = [series for chart in (1, 4, 7, 10, 11) for series in series_names(chart)]
    book.close()
    assert all("before returns" in name for name in names if "evenue" in name), names


def test_walkthrough_marketplace_costs_and_promotion_figures_match_the_data():
    text = (ROOT / "docs" / "walkthrough.md").read_text(encoding="utf-8")
    sales = pd.read_csv(ROOT / "data" / "sales_lines.csv")
    market = sales[sales.channel == "Marketplace"]
    for name, column in [("commission", "platform_fee"), ("shipping", "shipping_cost")]:
        assert f"{name} ({market[column].sum() / market.net_revenue.sum():.1%}" in text
    promos = output("promotions.csv")
    friday = promos[promos.campaign.str.contains("Black")]
    by_year = friday.groupby(friday.start_date.str[:4]).incr_gp.sum()
    assert f"lost {-by_year['2024']:,.0f} euros in 2024 and made {by_year['2025']:,.0f} euros in 2025" in text
    by_category = output("margin_bridge_by_category.csv").set_index("category")
    gains = [by_category.price[c] for c in ["Apparel", "Home & Kitchen", "Sports & Outdoor"]]
    assert all(by_category.price[c] > -by_category.cost[c] for c in ["Apparel", "Home & Kitchen", "Sports & Outdoor"])
    assert "added more ({:,.0f}, {:,.0f} and {:,.0f} euros)".format(*gains) in text


def test_the_bridge_chart_axis_is_not_fixed_and_checks_catch_missing_values():
    book_path = ROOT / "Excel_Retail_Operations_Dashboard_v2.xlsx"
    with zipfile.ZipFile(book_path) as parts:
        chart = parts.read("xl/charts/chart6.xml").decode("utf-8")
    assert "What changed contribution margin" in chart and "<c:min " not in chart
    assert "upDownBars" not in chart      # LibreOffice draws nothing for those on a line chart
    book = openpyxl.load_workbook(book_path, read_only=True)
    checks = [c for row in book["Checks"].iter_rows(min_col=3, max_col=3, values_only=True) for c in row if c and "--ISERR" in c]
    book.close()
    assert len(checks) == 13
    assert [c for c in checks if "ISERR(" in c] == [c for c in checks if "Calc_Dashboard!" in c]


def test_walkthrough_rounds_the_category_cost_drag_half_up():
    text = (ROOT / "docs" / "walkthrough.md").read_text(encoding="utf-8")
    cost = output("margin_bridge_by_category.csv").set_index("category").cost
    drag = [int(Decimal(str(-cost[c])).quantize(Decimal(1), ROUND_HALF_UP)) for c in ["Apparel", "Home & Kitchen", "Sports & Outdoor"]]
    assert "({:,}, {:,} and {:,} euros)".format(*drag) in text


def test_workbook_version_matches_the_changelog_and_no_earlier_year_shows_na():
    version = re.search(r"^## (\d+\.\d+),", (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"), re.M).group(1)
    book_path = ROOT / "Excel_Retail_Operations_Dashboard_v2.xlsx"
    formulas = openpyxl.load_workbook(book_path, read_only=True)
    assert formulas["Start_Here"]["C8"].value.startswith(version)
    assert formulas["Notes"]["B32"].value == version
    cells = [formulas["Profit_Margin"][f"{column}{row}"].value for column in "DE" for row in range(7, 19)]
    assert all(c.startswith("=IF(has_prior=1,") for c in cells)
    assert "stock on order" in formulas["Assumptions"]["C21"].value.lower()
    formulas.close()


def test_walkthrough_marketplace_returns_cost_share():
    text = (ROOT / "docs" / "walkthrough.md").read_text(encoding="utf-8")
    sales = pd.read_csv(ROOT / "data" / "sales_lines.csv")
    returns = pd.read_csv(ROOT / "data" / "returns.csv")
    lines = returns.merge(sales[["order_id", "line_no", "channel", "unit_cost"]], on=["order_id", "line_no"])
    lines = lines[lines.channel == "Marketplace"]
    cost = lines.refund_amount.sum() - (lines.restocked * lines.return_qty * lines.unit_cost).sum() + lines.return_shipping_cost.sum()
    market = sales[sales.channel == "Marketplace"]
    assert f"returns ({cost / market.net_revenue.sum():.1%}" in text
