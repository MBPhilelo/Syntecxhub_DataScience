"""CSV and Excel input/output helpers."""
from io import BytesIO
from pathlib import Path
import pandas as pd


def load_dataset(content, filename, separator=',', encoding='utf-8-sig', sheet_name=0):
    """Read uploaded bytes; retain missing values and original column types."""
    suffix = Path(filename).suffix.lower()
    stream = BytesIO(content)
    if suffix == '.csv':
        frame = pd.read_csv(stream, sep=separator, encoding=encoding)
    elif suffix == '.xlsx':
        frame = pd.read_excel(stream, sheet_name=sheet_name, engine='openpyxl')
    else:
        raise ValueError('Please use a CSV or XLSX file.')
    if len(frame.columns) == 0:
        raise ValueError('The dataset needs at least one column.')
    return frame


def csv_bytes(frame):
    return frame.to_csv(index=False).encode('utf-8-sig')


def excel_bytes(frame):
    stream = BytesIO()
    with pd.ExcelWriter(stream, engine='openpyxl') as writer:
        frame.to_excel(writer, sheet_name='Selected data', index=False)
        # Keep text values literal, including strings starting with an equals sign.
        for row in writer.sheets['Selected data'].iter_rows():
            for cell in row:
                if isinstance(cell.value, str):
                    cell.data_type = 's'
    return stream.getvalue()
