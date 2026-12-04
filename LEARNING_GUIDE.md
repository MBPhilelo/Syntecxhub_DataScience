# Understanding the Data Cleaning Utility

## What is this project about?

The first project helped you inspect a dataset. This one helps you prepare a dataset for later analysis. Messy data can contain missing entries, repeated rows, numbers stored as text and dates that cannot be read consistently. This application provides explicit cleaning choices and records their effects.

A cleaner table is not automatically a more truthful table. For example, replacing a missing rating with the median is an estimate based on a rule; it is not the customer's actual rating. That is why the application keeps the original and provides a log.

## Learn the files in this order

1. `io_utils.py`: how a file becomes a Pandas DataFrame and how exports are produced.
2. `cleaning.py`: the operations that transform a copy of the table.
3. `app.py`: how interface selections become arguments passed to those operations.

A DataFrame is a table. Its columns hold Series objects. Pandas methods operate on these columns and rows without requiring a manual loop through every cell for each calculation.

## 1. Detect missing values

```python
frame.isna().sum()
```

`isna()` returns True for missing cells. Summing those True values gives the number missing in each column. For a column with two missing values among ten rows, the missing percentage is `(2 / 10) * 100 = 20%`.

The string `unknown` is not automatically missing. If you ask to convert that column to numbers, it cannot be parsed and becomes missing with a warning.

## 2. Standardise column names

`standardize_names()` converts names such as `Sale Amount (ZAR)` to `sale_amount_zar`. It removes unsuitable separators, lowercases names and resolves collisions with suffixes. Two names that would both become `sale_amount` become `sale_amount` and `sale_amount_2`.

This affects column labels only. It does not modify the text inside cells.

## 3. Convert data types

```python
pd.to_numeric(series, errors='coerce')
pd.to_datetime(series, format='%Y-%m-%d', errors='coerce')
```

Number conversion turns a text value like `"1200"` into a number. Date conversion parses an ISO string like `2026-01-01`. `errors='coerce'` turns unparseable values into missing values rather than stopping the whole operation.

The application counts newly missing values using:

```python
(source.notna() & converted.isna()).sum()
```

This identifies cells that existed before conversion but failed parsing. The count is recorded in the log. `%Y` means four-digit year, `%m` month and `%d` day. Use `%d/%m/%Y` for a value such as `31/01/2026`.

## 4. Remove duplicate rows

```python
cleaned = cleaned.drop_duplicates()
```

Rows are compared across all columns. The first copy is retained. Two records with the same customer ID but different dates are not exact duplicates and remain.

Type conversion happens first, so text values `01` and `1` may both become numeric 1. If their other columns also match, one row can then be removed. Review whether this rule fits the meaning of your data.

## 5. Choose a missing-value rule

| Rule | What it does | Example |
| --- | --- | --- |
| Keep missing | Makes no replacement | Leave a date unknown when it cannot be established |
| Drop rows | Removes rows missing any selected column | Remove records without a required identifier |
| Mean | Replaces numeric missing values with the arithmetic average | Mean of 10, 20, 30 is 20 |
| Median | Uses the middle observed value | Median of 10, 20, 100 is 20 |
| Mode | Uses the most frequent observed value | Mode of A, A, B is A |
| Constant | Uses the value you specify | Replace missing category with Unknown |

The correct choice depends on the data and purpose. The mean is more sensitive to extreme values than the median. A mode replacement can overrepresent a common category. Dropping rows can lose information and alter the sample. There is no universally correct option.

Mean/median are available only for numeric columns. A column with every value missing cannot supply a mean, median or mode; the app retains those missing values and logs a warning. A meaningful constant may be supplied instead.

## 6. Follow the sample demonstration

The raw sample contains 15 rows, including three redundant copies, and five missing cells. Remove duplicates to obtain 12 rows. Request Number for the amount and Date for the sale date. One invalid amount and one invalid date become missing.

Fill the amount using median, region using mode and rating using median. The result contains 12 rows and two missing date entries. These remaining dates are intentionally kept unknown.

The observed valid amount values after duplicate removal and conversion are:

`1200, 850, 400, 950, 1500, 600, 750, 1100, 500, 1300`

Sorted:

`400, 500, 600, 750, 850, 950, 1100, 1200, 1300, 1500`

There are ten values, so median = `(850 + 950) / 2 = 900`. Both missing amount cells receive 900. The rating median is 4. Gauteng is the most frequent observed region, so it supplies the mode replacement.

Exact accounting in implemented order:

- Original missing cells: **5**.
- Conversion creates **2** missing cells: subtotal **7**.
- Duplicate removal eliminates **1** missing cell belonging to a repeated row: subtotal **6**.
- Filling replaces **4** cells: **2** missing dates remain.

This illustrates why counts must be tracked at each stage rather than assumed to decrease automatically.

## 7. The cleaning log

The JSON file contains original and resulting row/missing counts, remaining duplicates, column-name mappings, parsing warnings, operation records and the chosen configuration. Each operation's Count has a stated meaning in Details: renamed columns, conversion attempts, removed rows or filled cells.

The log records rules and counts, not a full cell-by-cell edit history. Keep the source dataset so you can investigate individual records.

## 8. Practice questions and answers

1. **Why preserve the original table?** To compare changes and investigate values that failed conversion or were removed.
2. **Is a missing value the same as zero?** No; zero is an observed value, while missing means the value is unavailable.
3. **Does changing a column label to snake_case clean cell values?** No.
4. **What happens to `bad-date` during Date conversion?** It becomes missing and a parse warning is recorded.
5. **What happens to an all-missing column when Mode is selected?** Missing values remain because there is no observed mode.
6. **Why remove duplicates before computing replacement statistics?** Duplicate observations can change the mean or frequency counts. This app defines its replacement statistics after deduplication.
7. **What are the documented sample results?** 12 rows, 2 missing dates, 0 duplicate rows.
8. **Can filling create duplicates?** Yes. The app reports the final duplicate count but does not perform an unrequested second deduplication pass.
9. **Is this a prediction model?** No; it is a data-preparation utility with simple statistical imputation.
10. **Can the application prove a replacement is the true value?** No. It records the rule used to estimate it.

## 9. Explain the project

Practise saying: “My application detects common data-quality issues and lets the user choose cleaning rules. Pandas transforms a copy of the dataset, and Streamlit displays the original, cleaned preview and operation log. The user can export the cleaned table and review what changed.”

Then demonstrate a conversion failure, explain why it became missing and justify the replacement rule you choose.
