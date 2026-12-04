# NumPy Data Explorer: project report

**Programme:** Syntecxhub Data Science Internship  
**Task:** Week 1, Project 1  
**Tools:** Python, NumPy, Streamlit, Pandas for table display, Plotly for visualisation

## Objective

Demonstrate NumPy array creation, indexing, slicing, mathematical and axis-wise statistics, reshaping, broadcasting and array persistence. Compare a numerical operation against a standard Python list using measured timings and equal outputs.

## Approach

The application accepts a sample, generated matrix, manually entered numbers or supported numeric NPY/CSV file. Inputs are validated as finite real numeric matrices. The original array remains available while independent controls select indices, slices, aggregate axes, mathematical transformations, reshape dimensions and broadcast operands.

Statistics include sum, mean, median, minimum, maximum and population standard deviation. Reshape preserves the number and order of elements. Broadcasting uses per-column vectors or per-row column vectors. Valid original or derived arrays can be exported to NPY or numeric CSV and loaded through the interface.

## Worked outcome

The default matrix has values 1 through 12 arranged in shape (3, 4). Position [1, 2] contains 7. The total is 78, mean and median are 6.5, column totals are 15/18/21/24 and row totals are 10/26/42. Reshaping to (4, 3) retains all 12 values. Adding [10, 20, 30, 40] across columns yields first row [11, 22, 33, 44]. These are mathematical demonstration data, not measurements from an external dataset.

## Performance experiment

A pre-built float64 array and an equivalent list calculate x*x+1.0. Equality is verified before timing. Both methods are warmed up and measured repeatedly, alternating execution order. Individual timings, median timings and list/NumPy time ratio are displayed and downloadable. No fixed speed advantage is claimed; the report must use the measurements recorded on the machine running the experiment. Input setup and conversion are excluded; output allocation is included.

## Limitations

The app supports finite real numeric matrices, not arbitrary multidimensional or object data. It is a teaching utility, not a machine-learning model or production benchmark. Float64 transformations can lose precision for sufficiently large integers. Preview dimensions and upload size are limited. NPY preserves the current supported shape and dtype, while CSV does not store dtype metadata. A timing ratio depends on input size, hardware and load.

## Validation

See VALIDATION.md for executed checks of known calculations, axes, transformations, persistence, invalid inputs, input preservation, benchmark validity and simulated UI interactions.
