# Data Cleaning Utility: project report

**Programme:** Syntecxhub Data Science Internship  
**Task:** Week 1, Project 3  
**Implementation:** Python, Pandas, Streamlit, Plotly and openpyxl

## Objective

Create a utility that identifies and handles missing data, converts column types, parses dates, removes duplicate rows and standardises column names. Produce a cleaned dataset and a brief cleaning log.

## Dataset

The bundled CSV and XLSX contain the same fictional sales records. The raw sample has 15 rows, five columns, five missing cells and three duplicate copies. It includes numeric text, one invalid amount, one invalid date, a missing date and an inconsistent region value with surrounding spaces. This is synthetic demonstration data, not evidence of real sales.

## Method

The application reads one dataset or worksheet into a Pandas DataFrame. It profiles missing values and column types. The user explicitly selects type conversions and a missing-value approach. A separate copy passes through name standardisation, type conversion, exact duplicate removal and missing-value handling, in that order. Number/date parsing failures are coerced to missing with warnings. Mean, median, mode and constant replacements are supported; users may also drop rows based on selected columns or keep missing values unchanged.

The preview compares original and cleaned tables. CSV/XLSX downloads contain the output; a JSON download records the settings, name mapping, warnings and operation counts. The original table is not mutated by the cleaning function.

## Reproducible outcome

With Sale Date converted to Date and Sale Amount (ZAR) to Number, names standardised, duplicates removed, amounts/ratings filled with their medians and region with its mode, the result has 12 rows, two missing dates and zero duplicate rows. Amount replacement is 900; rating replacement is 4; region replacement is Gauteng. These are rule-based estimates, not verified missing observations. Details are in README.md and LEARNING_GUIDE.md.

## Limitations

The app uses simple statistical imputation, not learned predictions. It does not correct spelling or whitespace inside cells, strip currency symbols automatically, detect fuzzy duplicates or infer the true missing values. Dropping records and filling values may alter the dataset's distribution. Type conversion can cause distinct text representations to become equivalent. A log provides transparency about the rules but is not a full cell-level change history. User review is required before using the resulting data.

## Validation

See VALIDATION.md for executed tests covering cleaning rules, input preservation, parse failures, duplicate ordering, edge cases, exports and a simulated UI workflow.
