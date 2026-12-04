"""An explicit, repeatable cleaning pipeline. Never changes the input frame."""
import re
import unicodedata
import pandas as pd


def standardize_names(columns):
    """Convert names to ASCII snake_case and resolve collisions deterministically."""
    result, used = [], set()
    for position, name in enumerate(columns, start=1):
        ascii_name = unicodedata.normalize('NFKD', str(name)).encode('ascii', 'ignore').decode()
        base = re.sub(r'[^a-z0-9]+', '_', ascii_name.lower()).strip('_') or f'column_{position}'
        candidate, suffix = base, 2
        while candidate in used:
            candidate = f'{base}_{suffix}'
            suffix += 1
        result.append(candidate)
        used.add(candidate)
    return result


def missing_profile(frame):
    counts = frame.isna().sum()
    return pd.DataFrame({'Column':frame.columns, 'Data type':[str(d) for d in frame.dtypes],
                         'Missing cells':counts.to_numpy(),
                         'Missing %':(counts.to_numpy()/len(frame)*100) if len(frame) else 0})


def clean_dataset(frame, *, standardize=True, conversions=None, remove_duplicates=True,
                  missing_strategy='Keep missing', fill_methods=None, drop_columns=None,
                  date_format='%Y-%m-%d', dayfirst=False):
    """Order: names -> types -> duplicates -> missing data. Config keys use original names.

    conversions: {original_column: 'Number' | 'Date' | 'Text'}
    fill_methods: {original_column: {'method': 'Mean'|'Median'|'Mode'|'Constant', 'value': ...}}
    Invalid numeric/date strings become missing; each such conversion is reported.
    """
    conversions = conversions or {}
    fill_methods = fill_methods or {}
    original = frame.copy(deep=True)
    cleaned = frame.copy(deep=True)
    original_columns = list(frame.columns)
    if not frame.columns.is_unique:
        raise ValueError('Column labels must be unique before cleaning.')
    renamed = standardize_names(frame.columns) if standardize else original_columns
    mapping = dict(zip(original_columns, renamed))
    events = []
    warnings = []

    def event(step, column, changed, details):
        events.append({'Step':step, 'Column':str(column), 'Count':int(changed), 'Details':details})

    cleaned.columns = renamed
    name_changes = sum(a != b for a,b in zip(original_columns, renamed))
    event('Column names', 'All columns', name_changes,
          'Names standardised with unique suffixes.' if standardize else 'Original names retained.')

    for old_name, target in conversions.items():
        if old_name not in mapping:
            raise ValueError(f'Unknown column: {old_name}')
        col = mapping[old_name]
        source = cleaned[col]
        before_dtype = str(source.dtype)
        if target == 'Number':
            converted = pd.to_numeric(source, errors='coerce')
        elif target == 'Date':
            converted = pd.to_datetime(source, format=date_format or 'mixed', dayfirst=dayfirst, errors='coerce')
        elif target == 'Text':
            converted = source.astype('string')
        else:
            raise ValueError(f'Unknown conversion: {target}')
        invalid = int((source.notna() & converted.isna()).sum())
        cleaned[col] = converted
        event('Convert type', col, source.notna().sum(),
              f'{int(source.notna().sum())} non-missing values processed; {before_dtype} -> {converted.dtype}; {invalid} non-missing values could not be parsed and became missing.')
        if invalid:
            warnings.append(f'{col}: {invalid} values could not be parsed as {target.lower()}. Review the original data before accepting this preview.')

    duplicate_count = int(cleaned.duplicated().sum())
    if remove_duplicates:
        cleaned = cleaned.drop_duplicates().copy()
        event('Remove duplicates', 'All columns', duplicate_count,
              'Exact duplicate rows removed after type conversion; first occurrence retained.')
    else:
        event('Remove duplicates', 'All columns', 0, f'{duplicate_count} duplicates detected and retained.')

    if missing_strategy == 'Drop rows':
        names = drop_columns if drop_columns is not None else original_columns
        if not names:
            raise ValueError('Select at least one column for the missing-row check.')
        actual = [mapping[c] for c in names]
        before = len(cleaned)
        cleaned = cleaned.dropna(subset=actual).copy()
        event('Drop missing rows', ', '.join(map(str, actual)), before-len(cleaned),
              'Rows removed when any selected column was missing.')
    elif missing_strategy == 'Fill per column':
        for old_name, config in fill_methods.items():
            col = mapping[old_name]
            series = cleaned[col]
            count = int(series.isna().sum())
            method = config['method']
            if count == 0:
                event('Fill missing', col, 0, f'{method}: no missing values to fill.')
                continue
            if method in ['Mean', 'Median']:
                if not pd.api.types.is_numeric_dtype(series):
                    raise ValueError(f'{method} requires a numeric column: {col}')
                replacement = series.mean() if method == 'Mean' else series.median()
            elif method == 'Mode':
                modes = series.mode(dropna=True)
                replacement = modes.iloc[0] if len(modes) else pd.NA
            elif method == 'Constant':
                replacement = config.get('value')
                if pd.api.types.is_datetime64_any_dtype(series):
                    replacement = pd.to_datetime(replacement, format=date_format or 'mixed', dayfirst=dayfirst, errors='raise')
                elif pd.api.types.is_numeric_dtype(series):
                    replacement = pd.to_numeric(replacement, errors='raise')
            else:
                raise ValueError(f'Unknown fill method: {method}')
            if replacement is None or pd.isna(replacement):
                warnings.append(f'{col}: no usable replacement for {method}; missing values retained.')
                event('Fill missing', col, 0, f'{method}: no usable replacement.')
                continue
            if pd.api.types.is_integer_dtype(series) and method in ['Mean','Median']:
                series = series.astype('float64')
            try:
                cleaned[col] = series.fillna(replacement)
            except (TypeError, ValueError) as error:
                raise ValueError(f'Cannot fill {col} using {method}: {error}') from error
            filled = count - int(cleaned[col].isna().sum())
            event('Fill missing', col, filled, f'{method}; replacement={replacement}')
    elif missing_strategy == 'Keep missing':
        event('Missing values', 'All columns', 0, 'Missing values retained for review.')
    else:
        raise ValueError('Unknown missing-value strategy.')

    cleaned = cleaned.reset_index(drop=True)
    report = {
        'pipeline_order':['standardize_names','convert_types','remove_duplicates','handle_missing'],
        'rows_before':len(original), 'rows_after':len(cleaned),
        'rows_removed':len(original)-len(cleaned),
        'missing_before':int(original.isna().sum().sum()),
        'missing_after':int(cleaned.isna().sum().sum()),
        'duplicates_remaining':int(cleaned.duplicated().sum()),
        'column_mapping':[{'original':str(a),'cleaned':str(b)} for a,b in mapping.items()],
        'warnings':warnings, 'events':events,
    }
    return cleaned, report
