"""NumPy operations kept separate from the user interface."""
from io import BytesIO, StringIO
import time
import statistics
import numpy as np

MAX_ELEMENTS = 20000


def validate_array(array):
    """The explorer uses nonempty, finite, real 2D numeric arrays."""
    array = np.asarray(array)
    if array.ndim == 1:
        array = array.reshape(1, -1)
    if array.ndim != 2 or array.size == 0:
        raise ValueError('Use a nonempty 1D or 2D numeric array.')
    if array.size > MAX_ELEMENTS:
        raise ValueError(f'Use at most {MAX_ELEMENTS:,} elements.')
    if array.dtype.kind not in 'iuf':
        raise ValueError('Use real integer or floating-point values; text, booleans and complex values are not supported.')
    if not np.isfinite(array).all():
        raise ValueError('The array contains missing or infinite values. Use finite numbers.')
    return array.copy()


def create_array(method, rows, columns, start=1, seed=42):
    if rows < 1 or columns < 1 or rows*columns > MAX_ELEMENTS:
        raise ValueError('Choose positive dimensions within the element limit.')
    shape = (int(rows), int(columns))
    if method == 'Sequence':
        array = np.arange(start, start+rows*columns, dtype=np.float64).reshape(shape)
    elif method == 'Zeros':
        array = np.zeros(shape)
    elif method == 'Ones':
        array = np.ones(shape)
    elif method == 'Random integers':
        array = np.random.default_rng(seed).integers(0, 100, size=shape)
    else:
        raise ValueError('Unknown creation method.')
    return validate_array(array)


def parse_text(text, separator=','):
    return validate_array(np.loadtxt(StringIO(text), delimiter=separator, ndmin=2))


def save_npy(array):
    stream = BytesIO()
    np.save(stream, validate_array(array), allow_pickle=False)
    return stream.getvalue()


def load_npy(content):
    if len(content) > 2*1024*1024:
        raise ValueError('Use an NPY file smaller than 2 MB.')
    # Check metadata before allocating array storage; use public NumPy format readers.
    stream = BytesIO(content)
    version = np.lib.format.read_magic(stream)
    if version == (1,0):
        shape, _, dtype = np.lib.format.read_array_header_1_0(stream)
    elif version == (2,0):
        shape, _, dtype = np.lib.format.read_array_header_2_0(stream)
    else:
        raise ValueError('Use NPY format version 1 or 2 for this numeric explorer.')
    if len(shape) not in (1,2) or not shape or any(d < 1 for d in shape):
        raise ValueError('Use a nonempty 1D or 2D NPY array.')
    elements = 1
    for dimension in shape:
        elements *= dimension
    if elements > MAX_ELEMENTS or dtype.kind not in 'iuf':
        raise ValueError('The file must contain at most 20,000 real numeric elements.')
    return validate_array(np.load(BytesIO(content), allow_pickle=False))


def slice_array(array, row_start, row_stop, row_step, col_start, col_stop, col_step):
    if row_step < 1 or col_step < 1:
        raise ValueError('Slice steps must be positive.')
    if row_start < 0 or col_start < 0 or row_stop < row_start or col_stop < col_start:
        raise ValueError('Use nonnegative positions with stop >= start.')
    return array[row_start:row_stop:row_step, col_start:col_stop:col_step].copy()


def summary(array, axis=None):
    if array.size == 0:
        raise ValueError('Statistics need at least one element.')
    return {'sum':np.sum(array,axis=axis), 'mean':np.mean(array,axis=axis),
            'median':np.median(array,axis=axis), 'min':np.min(array,axis=axis),
            'max':np.max(array,axis=axis), 'std (population)':np.std(array,axis=axis,ddof=0)}


def mathematical_operation(array, operation, value=1):
    numeric = array.astype(np.float64)
    with np.errstate(over='raise',invalid='raise',divide='raise'):
        try:
            if operation == 'Add scalar':
                result = numeric + value
            elif operation == 'Multiply by scalar':
                result = numeric * value
            elif operation == 'Divide by scalar':
                if value == 0:
                    raise ValueError('The divisor must not be zero.')
                result = numeric / value
            elif operation == 'Square':
                result = np.square(numeric)
            elif operation == 'Square root':
                if np.any(numeric < 0):
                    raise ValueError('Square root needs nonnegative values in this real-number explorer.')
                result = np.sqrt(numeric)
            else:
                raise ValueError('Unknown mathematical operation.')
        except FloatingPointError as error:
            raise ValueError('The operation produced a value outside the supported finite range.') from error
    return result


def reshape_array(array, rows, columns):
    if rows < 1 or columns < 1 or rows*columns != array.size:
        raise ValueError(f'The dimensions must multiply to {array.size}.')
    return np.reshape(array,(rows,columns)).copy()


def broadcast_add(array, vector, orientation):
    vector = np.asarray(vector,dtype=np.float64)
    if vector.ndim != 1 or not np.isfinite(vector).all():
        raise ValueError('Use a finite one-dimensional vector.')
    if orientation == 'Per column':
        if len(vector) != array.shape[1]:
            raise ValueError(f'Provide {array.shape[1]} values, one for each column.')
        operand = vector
    elif orientation == 'Per row':
        if len(vector) != array.shape[0]:
            raise ValueError(f'Provide {array.shape[0]} values, one for each row.')
        operand = vector[:,None]
    else:
        raise ValueError('Choose Per column or Per row.')
    with np.errstate(over='raise',invalid='raise'):
        try:
            result = array.astype(np.float64) + operand
        except FloatingPointError as error:
            raise ValueError('Broadcasting exceeded the supported finite range.') from error
    return result, operand.shape


def benchmark(size=100000, repeats=5):
    """Time x*x+1 for pre-built float data; exclude setup, include output allocation."""
    if not 100 <= size <= 500000 or not 3 <= repeats <= 10:
        raise ValueError('Use 100–500,000 elements and 3–10 repeats.')
    array = np.arange(size,dtype=np.float64)
    values = array.tolist()
    def numpy_operation():
        return array*array + 1.0
    def list_operation():
        return [x*x + 1.0 for x in values]
    expected_list = list_operation()
    expected_numpy = numpy_operation()
    if not np.array_equal(expected_numpy,np.asarray(expected_list)):
        raise ValueError('Outputs differed; comparison is invalid.')
    numpy_times, list_times = [], []
    for repeat in range(repeats):
        # Alternate order to reduce a fixed order advantage. This is a local demo, not a rigorous hardware benchmark.
        operations = [('numpy',numpy_operation),('list',list_operation)]
        if repeat % 2:
            operations.reverse()
        for name,operation in operations:
            start = time.perf_counter()
            result = operation()
            elapsed = time.perf_counter() - start
            (numpy_times if name == 'numpy' else list_times).append(elapsed)
            del result
    numpy_median = statistics.median(numpy_times)
    list_median = statistics.median(list_times)
    return {'elements':size,'repeats':repeats,'expression':'x*x + 1.0',
            'numpy_seconds':numpy_times,'python_list_seconds':list_times,
            'numpy_median_seconds':numpy_median,'python_list_median_seconds':list_median,
            'list_time_divided_by_numpy_time':list_median/numpy_median if numpy_median else None,
            'outputs_equal':True,'setup_included':False,'output_allocation_included':True}
