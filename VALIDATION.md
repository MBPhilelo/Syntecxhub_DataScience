# Executed validation

Tested using Python 3.12, Pandas 2.2.3, Streamlit 1.65.0, Plotly 7.1.0 and openpyxl 3.1.5 in the supplied Linux environment.

`python -m unittest discover -s tests -v`: **13 tests passed** (12 cleaning/input-output tests and one simulated interface workflow).

Covered:

- Unique snake_case names, including name collisions and empty labels.
- Number and date conversions with failed-parse accounting.
- Original input preservation.
- Duplicate detection after type conversion.
- Mean, median, mode and constant replacement.
- All-missing columns with no available replacement statistic.
- Dropping rows based on selected columns.
- Explicit date formats and date constants.
- Invalid plans, unchanged output and zero-row data.
- Documented sample outcomes and cleaned CSV/XLSX exports.
- UI sample loading, type selection, fill settings, final counts, invalid-plan messages and upload waiting state.

Additional checks: sample CSV/XLSX DataFrames agree; local Streamlit server health returned `ok`.

The UI was exercised using Streamlit AppTest. A rendered browser screenshot review and real browser upload/download click test were not performed. The Windows commands were documented but not executed on Windows. Reproduce the README demonstration on your own machine before submitting.
