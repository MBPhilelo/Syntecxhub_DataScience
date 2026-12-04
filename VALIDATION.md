# Executed validation

Tested in the supplied Linux environment with Python 3.12, NumPy 2.3.5, Pandas 2.2.3, Streamlit 1.65.0 and Plotly 7.1.0.

`python -m unittest discover -s tests -v`: **17 tests passed** (16 numerical/input-output checks and one simulated interface workflow).

Coverage: sequence/zero/one creation; reproducible random generation; indexing and slicing; empty and invalid slices; known global and axis-wise statistics; mathematical operations and invalid/overflow cases; valid/invalid reshape; per-row/per-column broadcasting; numeric text input; finite real array validation; NPY shape/dtype/value round trips; object/invalid files; equal-output benchmark with positive recorded times; sample-file consistency and input preservation.

The UI workflow checks the sample, index lookup, reshape controls, broadcasting input, zero-divisor warning, benchmark button and upload waiting state using Streamlit AppTest. Server startup was also checked; its local health endpoint returned `ok`.

Rendered browser screenshot review and real browser upload/download clicks were not performed. The Windows setup commands were documented but not executed on Windows. Verify the README demonstration on your computer before submission.

No fixed performance ratio is asserted by the tests. The benchmark is validated for equal outputs and measurement structure, because actual speed depends on the execution environment.
