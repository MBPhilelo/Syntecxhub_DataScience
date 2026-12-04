# Data Cleaning Utility

Syntecxhub Data Science Internship - Week 1, Project 3. This is the second project completed in our sequence; its number in the task brief is **Project 3**.

A Python and Streamlit application that identifies missing values, converts column types, parses dates, removes duplicate rows, standardises column names and exports cleaned data with an operation log. The original DataFrame is preserved.

## Run in VS Code on Windows

Extract the ZIP and open **Syntecxhub_Data_Cleaning_Utility** in VS Code. Start a new terminal in that folder and execute these commands separately. Python 3.12 was used for testing.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the Local URL shown in the terminal. If your first project is still running on port 8501, Streamlit may choose a different port. You can stop the first app with Ctrl+C, or explicitly run this app on port 8502:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8502
```

The new project has its own `.venv`. It does not assume the first project's environment exists. In VS Code, select this project's `.venv` through **Ctrl+Shift+P > Python: Select Interpreter**.

Next time, use only the Streamlit launch command; do not run `cleaning.py` directly. On macOS/Linux, use `python3 -m venv .venv` and `.venv/bin/python` in place of the Windows executable path.

## Reproducible demonstration

1. Leave **Messy sample data** selected. Inspect original: **15 rows, 5 missing cells, 3 duplicate rows**.
2. In **Cleaning plan**, retain the default name-standardisation and duplicate-removal settings.
3. Convert **Sale Date** to **Date** and **Sale Amount (ZAR)** to **Number**. Retain the ISO date format `%Y-%m-%d`.
4. Select **Fill per column**. Choose **Sale Amount (ZAR)**, **Region** and **Rating**.
5. Use **Median** for the amount and rating, and **Mode** for region.
6. Open **Cleaned preview**. Expect **12 rows, 2 missing cells and 0 duplicate rows**. The invalid date and originally missing date remain missing. The invalid amount is replaced using the same median as the originally missing amount.
7. Open **Cleaning log**. Review the two parse warnings and operation records. Download the JSON log.
8. Download cleaned CSV or Excel. Example outputs from this exact plan are provided in `examples/`.

Column names become customer_id, sale_date, region, sale_amount_zar and rating. The amount replacement is **900**, rating replacement is **4**, and region replacement is **Gauteng**. The value `" Limpopo "` remains distinct from `"Limpopo"`: column-name standardisation does not trim cell contents.

## How to use your own data

Switch to **Upload a file**. CSV supports configurable separators and encodings. XLSX supports worksheet selection. In the plan, conversions are optional; every column starts at **Keep original**. Missing values default to **Keep missing**. The preview updates when controls change, and the original table remains visible.

Use **Drop rows** when removing records with missing selected values is justified. Use **Fill per column** when a stated replacement rule is appropriate. Filling missing data does not reconstruct the unknown true values.

## Requirement mapping

| Task requirement | Implemented feature |
| --- | --- |
| Detect missing values | Per-column counts, percentages, original/cleaned profiles |
| Drop/fill/impute | Drop rows based on selected columns; mean, median, mode or constant replacement |
| Fix data types and parse dates | Explicit Number, Date and Text conversions; configurable date format |
| Remove duplicates | Exact row duplicates, with first occurrence retained |
| Standardise column names | ASCII lowercase snake_case, unique suffixes and fallback names |
| Output cleaned dataset and brief cleaning log | CSV/XLSX data exports and downloadable JSON log |

## Pipeline order and important behaviour

1. Standardise names.
2. Convert selected types. Invalid values become missing and trigger warnings.
3. Remove exact duplicate rows.
4. Handle missing data.

This order matters. For example, `01` and `1` may become the same numeric value and therefore duplicate rows after conversion. Mean/median/mode are calculated after duplicate removal. Filling can introduce new duplicate rows; the final duplicate count reports them rather than silently removing them in a second pass.

Missing-cell totals need not always decrease: parsing invalid strings can create missing values. The log states conversion attempts and parse failures separately. CSV defaults treat some strings such as `NA` as missing; blank lines are skipped. An empty string used as a text replacement may be interpreted as missing if the exported file is read again.

## Project files

- `app.py`: interface, original/cleaned comparison, controls and downloads.
- `cleaning.py`: name handling, missing profile and cleaning pipeline.
- `io_utils.py`: CSV/XLSX reading and exports.
- `data/`: fictional messy CSV and XLSX samples.
- `examples/`: cleaned CSV and JSON log from the documented demonstration.
- `LEARNING_GUIDE.md`: explanations, worked examples and practice questions.
- `PROJECT_REPORT.md`: objective, method, reproducible results and limitations.
- `SUBMISSION_GUIDE.md`: submission steps.
- `VALIDATION.md`: executed checks and limits of verification.
- `tests/`: cleaning, input/output and simulated interface checks.

## Checks

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Limits

This project uses simple statistical imputation, not predictive imputation. Numeric conversion does not strip currency symbols or thousands separators inside strings: normalise those explicitly in a future extension, or review them when they fail to parse. Mixed date parsing can be ambiguous; explicit formats are preferred. Column-name cleaning does not correct spelling, capitalisation or whitespace in cell values. Upload size is limited to 20 MB; use small datasets because processing and exports occur in memory. XLSX exports do not preserve source formatting or formulas, and reading can omit completely blank trailing rows. Review parse failures and row removals before using the output.

## Documentation

- Pandas missing data: https://pandas.pydata.org/docs/user_guide/missing_data.html
- Number conversion: https://pandas.pydata.org/docs/reference/api/pandas.to_numeric.html
- Date conversion: https://pandas.pydata.org/docs/reference/api/pandas.to_datetime.html
- Duplicates: https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.drop_duplicates.html
- Streamlit: https://docs.streamlit.io/

Read and practise the project before submitting; follow the programme's assistance and authorship rules.
