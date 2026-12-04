# NumPy Data Explorer

Syntecxhub Data Science Internship - Week 1, **Project 1: NumPy Data Explorer**. This is the third project completed in our work sequence; its number in the brief remains Project 1.

A Python application with a Streamlit interface for array creation, indexing, slicing, mathematical and axis-wise statistics, reshaping, broadcasting, NumPy save/load operations and a measured performance comparison with Python lists.

## Start in VS Code on Windows

Extract the ZIP. Open the **Syntecxhub_NumPy_Data_Explorer** folder in VS Code, then open its terminal. Use Python 3.12, which was used for testing.

Run the following commands **one at a time**. Press Enter after each command and wait for it to finish before entering the next.

**1. Create the environment:**

```powershell
python -m venv .venv
```

**2. Install packages:**

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**3. Start the dashboard:**

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8503
```

Open **http://localhost:8503**. Keep the terminal running; Ctrl+C stops the app. On later runs, use only command 3. This project has its own environment, separate from the other two projects. Select its `.venv` using **Ctrl+Shift+P > Python: Select Interpreter** in VS Code.

On macOS/Linux, create the environment with `python3 -m venv .venv`, then use `.venv/bin/python` instead of the Windows executable path.

## Requirement mapping

| Brief requirement | Application feature |
| --- | --- |
| Array creation | Sequence, zeros, ones, reproducible random integers, manual numeric entry |
| Indexing and slicing | Element lookup by row/column; rectangular slices with configurable start, stop and step |
| Mathematical operations | Scalar addition, multiplication, division, square and square root |
| Axis-wise and statistical operations | Sum, mean, median, minimum, maximum and population standard deviation over all values or axis 0/1 |
| Reshaping | Change rows and columns while preserving element count and order |
| Broadcasting | Add one value per column or per row using shape-compatible vectors |
| Save/load | NPY download/upload plus headerless numeric CSV |
| Compare with Python lists | Repeated timings of the same expression, equality check, medians and recorded results |

## Demonstration

1. Keep **Sample array** selected. It contains values 1 through 12 in shape **(3, 4)**.
2. In **Index & slice**, use row 1 and column 2. Expect **7**.
3. Set row start 0, row stop 2, column start 1, column stop 4, both steps 1. Expect rows `[2, 3, 4]` and `[6, 7, 8]`.
4. In **Maths & statistics**, select All elements. Sum is **78**, mean and median are **6.5**, minimum is **1**, maximum is **12**.
5. Choose **Per column · axis 0**. Column sums are **15, 18, 21, 24**. Choose **Per row · axis 1** for **10, 26, 42**.
6. In **Reshape**, enter 4 rows and 3 columns. The values retain their order. A 5-by-3 reshape is rejected because 15 does not equal 12.
7. In **Broadcasting**, choose Per column and enter `10,20,30,40`. The first output row is **11, 22, 33, 44**.
8. Choose Per row and enter `10,20,30`. The middle output row is **25, 26, 27, 28**.
9. In **Performance**, click **Run comparison**. Review medians, individual repeats and output equality. Download the benchmark report if needed. Times are measured on the machine running the app, so no speed ratio is pre-assumed.
10. In **Save & load**, choose Original array and download NPY. Upload it through the sidebar. Verify shape, dtype and values match.

Each transformation starts from the original loaded/generated matrix, not from the previous tab's result. The Save & load tab lets you choose which valid result to export. Download and reload a derived result if you want to use it as the input to another operation.

## Files

- `app.py`: Streamlit controls, array tables, charts and downloads.
- `array_operations.py`: independently testable NumPy operations and benchmark.
- `data/sample_array.npy`: the default 3-by-4 float64 array.
- `data/sample_array.csv`: equivalent headerless numeric CSV.
- `LEARNING_GUIDE.md`: concepts, code examples, calculations and practice answers.
- `PROJECT_REPORT.md`: purpose, implementation and results.
- `SUBMISSION_GUIDE.md`: submission steps.
- `VALIDATION.md`: executed checks and verification limits.
- `tests/`: NumPy operation and simulated UI checks.

## Run checks

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Supported data and limits

- The app works with nonempty finite real numeric arrays, represented internally as 2D matrices. A loaded 1D array becomes one row. Text, booleans, complex arrays, NaN and infinity are rejected. Missing-data cleaning belongs to the previous project.
- At most 20,000 elements are accepted; generated arrays are limited to 100 rows and 100 columns. Tables and heatmaps preview at most 100-by-100 cells. Calculations and exports still use all accepted elements.
- Uploads are limited to 2 MB. NPY version 1 or 2 is supported, with numeric dtype checks and `allow_pickle=False`; NPZ archives and object arrays are not supported.
- CSV must have no header and contain only numeric values. It is loaded as float64. NPY preserves the current 2D shape and dtype. CSV does not carry dtype metadata.
- Arithmetic and broadcasting use float64 to avoid ordinary integer overflow; very large integers can lose precision when converted. Extremely large finite numbers can also overflow reductions such as standard deviation. Use ordinary numerical learning datasets and inspect results.
- Reshaping uses C order (row-major order); it is not transposition. Basic slicing results are copied in this app to preserve the original.
- Benchmark setup and conversion are excluded; output allocation is included. Repeated trials alternate execution order. Results depend on array size, hardware, implementation and current system load. The benchmark does not establish that NumPy always outperforms every list operation.
- `nbytes` reports numeric buffer storage, not total application memory.

## Documentation

- NumPy array creation: https://numpy.org/doc/stable/user/basics.creation.html
- Indexing: https://numpy.org/doc/stable/user/basics.indexing.html
- Broadcasting: https://numpy.org/doc/stable/user/basics.broadcasting.html
- Reshape: https://numpy.org/doc/stable/reference/generated/numpy.reshape.html
- Save: https://numpy.org/doc/stable/reference/generated/numpy.save.html
- Load: https://numpy.org/doc/stable/reference/generated/numpy.load.html
- Streamlit: https://docs.streamlit.io/

Practise the demonstration and read the code before submission. Follow the programme's requirements about assistance and authorship.
