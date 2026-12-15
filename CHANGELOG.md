# Changelog

## 2.1, December 2026

- XYZ classes now count only the whole months in which a SKU was on sale. Launches and discontinuations had looked like erratic demand. Three SKUs change class: `SKU-2004` is CX (was CZ), `SKU-2013` is CY (was CZ) and `SKU-2007` is AX (was AY).
- The limits of the results are written down in the README.
- Version 1 is labelled as superseded by version 2, and its unsupported note on the dashboard is gone.
- Every input on the Assumptions sheet now rejects values outside its range. Pasting over a cell still gets past this.
- Removed the crowded value axis from the top five products chart.
- `tools/build_workbook.py` now writes to its own file name and no longer overwrites the shipped workbook.
- The walkthrough gave 5,904 euros as the holding cost of the ten overstocked SKUs. That figure included three obsolete SKUs. The ten cost 3,288 euros and the three 2,616.
- Revenue figures on the report sheets are now labelled as before returns. No formula changed.
- The README Limits figures and the walkthrough holding costs now have tests.
- The function list in the manual steps now includes `EOMONTH`, 48 functions in all, and the promotion result is described as not tested against noise.
- The 5,904 euros on the Inventory sheet is now labelled as the holding cost of overstock and obsolete stock together, and has a test.
- More headings and chart titles that show revenue now say before returns.
- Correction: the 2,616 euros for the three discontinued SKUs is the yearly holding cost of about 361 units above the reorder point plus one order quantity, not of all 690 units.
- The note under the RFM segments and a few cut-off names and labels now show in full, more revenue headings and chart legends say before returns, and two Inventory column headings now say what they add up.
- The Start_Here and Assumptions sheets now describe that holding cost as covering overstock and obsolete stock.
- Version 2 was built in November 2026, and the repository was set up again in December 2026.
- The margin bridge chart was empty as soon as a region, channel or category was picked, because its axis started at 300,000. It now shows the changes from zero and works for every selection.
- The error checks now also catch `#N/A`, and the one on `Calc_SkuMonth` covers the whole sheet.
- Corrected some statements in the walkthrough, the README and two sheets: what to look at on the marketplace and in the margin bridge, the Black Friday figures, the discontinued product among the AX SKUs, the data used for reordering, and which cells are typed inputs.
- The walkthrough gave 2,417 euros for a cost effect of exactly 2,417.5, which rounds to 2,418.
- When there is no earlier year, the profit and loss table now shows n/a instead of zero and the full amount as the change.
- The Assumptions and Scenarios sheets now say that the stock-out risk counts stock on order whenever it arrives.
- The Start_Here and Notes sheets now name version 2.1.
- The Inventory sheet now says that for obsolete SKUs only the units above the reorder point plus one order quantity are in the holding cost, and the walkthrough's marketplace returns figure has a test.

## 2.0, November 2026

A new workbook on a new, larger data set, plus Python scripts that rebuild the numbers. Version 1 is kept in `v1/`, with the same data and formulas.

What is new:

- Three years of synthetic daily data, with promotions, returns, fees, supplier delays and stock-outs.
- A messy sales export, a cleaning script and a log of every change.
- A new workbook. The script builds most sheets. `Pivot_Revenue` and `Power_Query` were added by hand in Excel.
- Python versions of the calculations in `analysis/`, plus tests.

### What was wrong in version 1

Version 1 was checked again with `analysis/v1_review.py`. The results are in `outputs/v1_review.csv`.

The ABC analysis worked out cumulative share in product-code order, not revenue order. The workbook showed 13 A, 3 B and 2 C SKUs. Sorted by revenue it is 11, 4 and 3, so four of the 18 SKUs were in the wrong class.

The dashboard text said margin pressure showed in heavy-discount months. It didn't. Monthly gross margin ran from 60.05% in November to 60.51% in January, a spread of 0.46 points, and the average discount stayed between 5.4% and 5.8%. The small drift was mix: Electronics, which has a 56.9% margin, grew from 21.5% of revenue in January to 28.6% in December.

98 of the 2,592 sales rows had an order date in a different month from their Month label, and the earliest date was 31 December 2024. In the workbook every date was a day later than in the CSV.

The reorder rule could not fire. In all 54 warehouse rows the reorder point was below demand over the lead time plus safety stock, by 50.7 units on average, and no row was flagged Reorder Now.

The forecast looked better than it was. Its three-month average included the month being forecast (error 2.8%). Forecasting April to December from the three months before gives 5.2%, against 3.7% for just repeating last month. Twelve months of data is also too short to show seasonality.

Smaller things: the Assumptions sheet called stock above the upper cover limit healthy while the formula called it Overstock Watch, and the dashboard counted warehouse rows as SKUs.

### Still open in 2.0

- The workbook was recalculated and compared in LibreOffice, and opened in desktop Excel 16 on Windows, where all 42 checks pass. Mac Excel, Excel for the web and Google Sheets were not tried. Opening it in Excel did turn up one bug LibreOffice had hidden: the month-on-month text on the dashboard used `TEXT()` format codes that fail under some regional settings. It is fixed.
- Building the workbook again with the script drops `Pivot_Revenue` and `Power_Query`. `docs/manual-steps.md` shows how to add them.
- The promotion baseline and the elasticity estimates do not remove seasonality.
- About three quarters of sales lines have no customer id, so customer figures cover identified customers only.
- The data is synthetic and the analysis finds rules the generator put there. It shows the method works, not that the findings hold for a real business.
