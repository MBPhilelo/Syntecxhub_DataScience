# Understanding NumPy Data Explorer

## Purpose

This project demonstrates NumPy fundamentals through an interactive application. Instead of inspecting a table with named columns as in the Pandas project, you work with a numeric array and its positions, shape and axes. You can perform calculations on many values together and inspect what changes when the shape or broadcasting operand changes.

It is a numerical exploration project. It does not clean messy text data or train a prediction model.

## 1. Create an array

```python
import numpy as np
a = np.arange(1, 13).reshape(3, 4)
```

`arange(1, 13)` generates integers from 1 through 12; 13 is excluded. `reshape(3, 4)` arranges those 12 elements into three rows and four columns.

| Row position | Column 0 | Column 1 | Column 2 | Column 3 |
| --- | --- | --- | --- | --- |
| 0 | 1 | 2 | 3 | 4 |
| 1 | 5 | 6 | 7 | 8 |
| 2 | 9 | 10 | 11 | 12 |

`shape` is (3, 4); `ndim` is 2; `size` is 12. `dtype` describes how each element is stored. The bundled sample is float64, so its storage uses `12 * 8 = 96` data bytes. This excludes Python object and application overhead.

Other creation methods include `np.zeros((3, 4))`, `np.ones((3, 4))` and `np.random.default_rng(42).integers(0, 100, size=(3, 4))`. The last expression uses a fixed seed and generates integers from 0 through 99.

## 2. Index one value

```python
a[1, 2]
```

The first position is the row; the second is the column. Positions start at zero, so row 1 is the second row and column 2 is the third column. The result is **7**.

## 3. Slice a subset

```python
a[0:2, 1:4]
```

This keeps rows 0 and 1 and columns 1, 2 and 3. Stop positions are excluded. The result contains rows `[2, 3, 4]` and `[6, 7, 8]`.

A third value specifies the step: `a[0:3:2, 0:4:2]` selects rows 0 and 2 and columns 0 and 2, giving `[1, 3]` and `[9, 11]`.

NumPy basic slices usually share memory with the source. This app returns a copy so a later change to a derived result cannot overwrite the original matrix.

## 4. Element-wise maths

```python
a + 2
np.square(a)
```

These expressions add 2 to each element or square each element. They are not matrix multiplication. Division by zero is rejected by the app. Square root of negative input is rejected because this explorer uses real values rather than complex numbers.

A Python list behaves differently for some operators: `[1, 2] * 2` repeats the list, producing `[1, 2, 1, 2]`; `np.array([1, 2]) * 2` produces numerical values `[2, 4]`.

## 5. Statistics and axes

For the sample:

- Sum = `1 + 2 + ... + 12 = 78`.
- Mean = `78 / 12 = 6.5`.
- Median = `(6 + 7) / 2 = 6.5`.
- Minimum = 1; maximum = 12.
- Population variance = `sum((x - 6.5)**2) / 12 = 143 / 12`.
- Population standard deviation = `sqrt(143 / 12)`, approximately 3.4521.

| Expression | What it reduces | Output |
| --- | --- | --- |
| `np.sum(a)` | All elements | 78 |
| `np.sum(a, axis=0)` | Rows, leaving one result per column | 15, 18, 21, 24 |
| `np.sum(a, axis=1)` | Columns, leaving one result per row | 10, 26, 42 |

For the first column, `1 + 5 + 9 = 15`. For the first row, `1 + 2 + 3 + 4 = 10`. These concrete calculations help explain which direction each axis reduces.

The app uses population standard deviation with `ddof=0`, not sample standard deviation with `ddof=1`.

## 6. Reshape

```python
a.reshape(4, 3)
```

The values are arranged into four rows and three columns without changing their order. The new shape is valid because `4 * 3 = 12`. A shape (5, 3) fails because it requires 15 elements.

Reshape is different from transpose. A transpose exchanges axes; reshape reinterprets the sequence in another shape. This app uses row-major C order and copies the result.

## 7. Broadcasting

```python
vector = np.array([10, 20, 30, 40])
a + vector
```

The vector contains one adjustment per column. NumPy applies those four adjustments to every row, giving `[11, 22, 33, 44]` for the first row.

For one adjustment per row:

```python
vector = np.array([10, 20, 30])
a + vector[:, None]
```

`[:, None]` changes vector shape from (3,) to (3, 1). The middle row becomes `[25, 26, 27, 28]` because 20 is added to each value in `[5, 6, 7, 8]`.

Compatibility is checked from the rightmost dimension: each pair must match or one dimension must be 1. A (3, 4) matrix and a (4,) vector are compatible. A (3, 4) matrix and a (3,) vector are not; the per-row case needs shape (3, 1).

Broadcasting does not require making a physical repeated copy of the smaller vector, although the operation's output still occupies storage.

## 8. Save and load

```python
np.save('array.npy', a, allow_pickle=False)
loaded = np.load('array.npy', allow_pickle=False)
```

NPY stores shape, dtype and array values. The app lets you download this file and upload it again. Its supported current 2D shape and dtype should be retained. A source 1D NPY array is intentionally normalised to one row by this explorer.

CSV stores textual numeric rows without dtype metadata. The app loads CSV as float64. Do not add column headers to these numeric CSV files.

## 9. Compare performance honestly

Both methods calculate the same expression:

```python
numpy_result = array * array + 1.0
list_result = [x * x + 1.0 for x in values]
```

The app creates matching float inputs, warms up both methods, checks output equality and records multiple runs with `time.perf_counter()`. It alternates which method runs first and reports the median time.

The ratio is `Python list median time / NumPy median time`. If the recorded times were 10 ms and 2 ms respectively, the ratio would be `10 / 2 = 5`. That is a hypothetical calculation, not a claimed result from your computer. A ratio greater than 1 means NumPy was faster in that run; less than 1 means the list was faster.

Creating inputs and converting lists/arrays are excluded from the timing. Allocating the operation's output is included. Results vary and should be described with the measured input size and repeat count. A local experiment does not prove a universal speed advantage.

## 10. Understand the code

`array_operations.py` holds array validation, creation, slicing, statistics, transformations, input/output and timing. `app.py` calls those functions and displays the results using Streamlit and Plotly. Its sidebar supplies input data. Each tab's operation uses the original array independently.

Streamlit reruns the script when a control changes. The benchmark runs only when its button is clicked and keeps its last result in session state. The Save & load options include only nonempty, valid transformation results.

## 11. Practice with answers

1. **What does shape (3, 4) mean?** Three rows and four columns.
2. **How many elements does that array contain?** `3 * 4 = 12`.
3. **What is the sample value at [1, 2]?** 7.
4. **Does a slice 0:2 include position 2?** No; it includes positions 0 and 1.
5. **What are the sample column sums?** 15, 18, 21, 24.
6. **Why does reshape(5, 3) fail?** It needs 15 elements, but only 12 exist.
7. **How many values does per-column broadcasting need?** Four for this sample.
8. **Why add `[:, None]` for per-row adjustments?** It creates the compatible (3, 1) operand shape.
9. **Does NPY preserve dtype?** Yes, for the supported numeric array saved here.
10. **Does CSV preserve dtype metadata?** No; this app parses it as float64.
11. **What does a benchmark ratio of 0.8 mean?** The Python list took 0.8 times the NumPy time, so the list was faster in that measured run.
12. **Is this machine learning?** No; it demonstrates numerical array operations and a timing experiment.

Practise each operation and explain why its output has the observed values and shape.
