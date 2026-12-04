"""Launch: python -m streamlit run app.py"""
from pathlib import Path
from io import BytesIO
import hashlib
import json
import pandas as pd
import plotly.express as px
import streamlit as st
from cleaning import clean_dataset, missing_profile
from io_utils import load_dataset, csv_bytes, excel_bytes

st.set_page_config(page_title='Data Cleaning Utility | Syntecxhub',page_icon='🧹',layout='wide')
st.markdown('''<style>
.block-container {padding-top:2rem;max-width:1450px;}
[data-testid="stMetric"] {background:#eef5ff;border:1px solid #dbe8fb;border-radius:12px;padding:16px;}
</style>''',unsafe_allow_html=True)
st.caption('SYNTECXHUB / DATA SCIENCE / WEEK 1 · PROJECT 3')
st.title('Data Cleaning Utility')
st.write('Inspect the problems. Choose the changes. Compare the result and export a cleaning log.')
with st.sidebar:
    st.header('Load your data')
    source=st.radio('Data source',['Messy sample data','Upload a file'],key='data_source')
    content=None
    separator,encoding,sheet=',','utf-8-sig',0
    if source=='Messy sample data':
        filename='messy_sales.csv'
        content=(Path(__file__).parent/'data'/filename).read_bytes()
    else:
        upload=st.file_uploader('CSV or Excel workbook',type=['csv','xlsx'])
        if upload is not None:
            filename,content=upload.name,upload.getvalue()
            if filename.lower().endswith('.csv'):
                separator=st.selectbox('CSV separator',[',',';','\t','|'])
                encoding=st.selectbox('CSV encoding',['utf-8-sig','utf-8','cp1252','latin1'])
            else:
                try:
                    with pd.ExcelFile(BytesIO(content),engine='openpyxl') as book:
                        sheet=st.selectbox('Worksheet',book.sheet_names)
                except Exception:
                    st.error('Cannot open this file as an XLSX workbook.')
                    st.stop()
    st.divider()
    st.caption('The sample is fictional. Changes create a separate preview; the original table remains available.')
if content is None:
    st.info('Upload a file or choose the sample dataset in the sidebar.')
    st.stop()
try:
    frame=load_dataset(content,filename,separator,encoding,sheet)
except Exception as error:
    st.error(f'Cannot read this dataset: {error}')
    st.stop()

fingerprint=hashlib.sha256(content+str((separator,encoding,sheet)).encode()).hexdigest()
if st.session_state.get('dataset_id')!=fingerprint:
    for key in list(st.session_state):
        if key.startswith('plan_'):
            del st.session_state[key]
    st.session_state.dataset_id=fingerprint

st.caption(f'File: {filename} · {len(frame)} original rows · {len(frame.columns)} columns')
inspect,plan,preview,audit=st.tabs(['1 · Inspect original','2 · Cleaning plan','3 · Cleaned preview','4 · Cleaning log'])
with inspect:
    a,b,c=st.columns(3)
    a.metric('Original rows',len(frame))
    b.metric('Original missing cells',int(frame.isna().sum().sum()))
    c.metric('Original duplicate rows',int(frame.duplicated().sum()))
    st.dataframe(frame,width='stretch',hide_index=True)
    profile=missing_profile(frame)
    st.subheader('Data types and missing values')
    st.dataframe(profile,width='stretch',hide_index=True)
    st.plotly_chart(px.bar(profile,x='Column',y='Missing cells',title='Missing values before cleaning',color_discrete_sequence=['#2563eb']),width='stretch')
    st.caption('Duplicate count excludes the first occurrence. Invalid text such as "unknown" is not missing until a numeric conversion is requested.')

with plan:
    st.subheader('Choose your cleaning operations')
    st.caption('Changes refresh the preview automatically. Order: names → data types → duplicate rows → missing values.')
    a,b=st.columns(2)
    standardize=a.checkbox('Standardise column names',value=True,key='plan_names')
    remove_duplicates=b.checkbox('Remove exact duplicate rows',value=True,key='plan_duplicates')
    st.subheader('Convert data types')
    st.info('Unparseable numbers or dates become missing and are reported. Review them before downloading.')
    conversions={}
    with st.expander('Column conversion controls',expanded=True):
        for index,column in enumerate(frame.columns):
            target=st.selectbox(f'{column} · currently {frame[column].dtype}',
                                ['Keep original','Number','Date','Text'],key=f'plan_type_{index}')
            if target!='Keep original':
                conversions[column]=target
    date_format='%Y-%m-%d'
    dayfirst=False
    if 'Date' in conversions.values():
        date_format=st.text_input('Date format',value='%Y-%m-%d',key='plan_date_format',
                                  help='Example: %Y-%m-%d for 2026-01-31, or %d/%m/%Y for 31/01/2026. Blank enables mixed-format parsing.')
        if not date_format:
            st.warning('Mixed date formats can be ambiguous. Check every inferred date before accepting it.')
            dayfirst=st.checkbox('Prefer day first for ambiguous dates',key='plan_dayfirst')
    st.subheader('Handle missing values')
    strategy=st.radio('Missing-value approach',['Keep missing','Drop rows','Fill per column'],key='plan_missing')
    fill_methods={}
    drop_columns=None
    if strategy=='Drop rows':
        drop_columns=st.multiselect('Remove rows missing any of these columns',frame.columns.tolist(),default=frame.columns.tolist(),key='plan_drop_columns')
        st.caption('Only the selected columns determine whether a row is dropped.')
    elif strategy=='Fill per column':
        fill_columns=st.multiselect('Columns to fill',frame.columns.tolist(),key='plan_fill_columns')
        if not fill_columns:
            st.info('Choose columns to fill. Other columns retain their missing values.')
        for column in fill_columns:
            index=list(frame.columns).index(column)
            target=conversions.get(column)
            numeric=(target=='Number' or (target not in ['Date','Text'] and pd.api.types.is_numeric_dtype(frame[column])))
            choices=['Median','Mean','Mode','Constant'] if numeric else ['Mode','Constant']
            method=st.selectbox(f'Fill method · {column}',choices,key=f'plan_method_{index}_{numeric}')
            value=None
            if method=='Constant':
                value=st.text_input(f'Replacement value · {column}',key=f'plan_constant_{index}')
            fill_methods[column]={'method':method,'value':value}
        st.caption('Mean/median use observed numeric values after duplicate removal. Mode uses the first value returned by Pandas when tied. All-missing columns cannot supply a mean, median or mode.')
    st.caption('Filling estimates missing information. Choose a method you can justify; it can change the distribution of the data.')

try:
    cleaned,report=clean_dataset(frame,standardize=standardize,conversions=conversions,
                                remove_duplicates=remove_duplicates,missing_strategy=strategy,
                                fill_methods=fill_methods,drop_columns=drop_columns,
                                date_format=date_format,dayfirst=dayfirst)
    valid=True
except (ValueError,TypeError) as error:
    cleaned,report=None,None
    valid=False
    with preview:
        st.error(f'Cannot apply this cleaning plan: {error}')
        st.info('Adjust the plan. Downloads are unavailable until it is valid.')
with preview:
    if valid:
        st.subheader('Before and after')
        a,b,c=st.columns(3)
        a.metric('Rows after cleaning',len(cleaned),delta=f'{len(cleaned)-len(frame)} rows',delta_color='off')
        b.metric('Missing cells after cleaning',report['missing_after'],delta=f"{report['missing_after']-report['missing_before']} cells",delta_color='off')
        c.metric('Duplicate rows remaining',report['duplicates_remaining'])
        for warning in report['warnings']:
            st.warning(warning)
        if cleaned.empty:
            st.warning('The cleaning plan removed all rows. Review the rules before exporting.')
        left,right=st.columns(2)
        with left:
            st.caption('Original data')
            st.dataframe(frame,width='stretch',hide_index=True)
        with right:
            st.caption('Cleaned data')
            st.dataframe(cleaned,width='stretch',hide_index=True)
        st.subheader('Resulting column types and missing values')
        st.dataframe(missing_profile(cleaned),width='stretch',hide_index=True)
        stem=Path(filename).stem
        a,b=st.columns(2)
        a.download_button('Download cleaned CSV',csv_bytes(cleaned),f'{stem}_cleaned.csv','text/csv',width='stretch')
        if len(cleaned)<=1048575 and len(cleaned.columns)<=16384:
            try:
                excel=excel_bytes(cleaned)
                b.download_button('Download cleaned Excel',excel,f'{stem}_cleaned.xlsx','application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',width='stretch')
            except Exception as error:
                b.warning(f'Excel export unavailable: {error}. CSV is still available.')
        else:
            b.info('Selection exceeds Excel worksheet limits. Use CSV.')
with audit:
    st.subheader('What changed?')
    if valid:
        st.caption('Count is specific to each step: renamed columns, conversion attempts, removed rows or filled cells. See Details for its meaning.')
        st.dataframe(pd.DataFrame(report['events']),width='stretch',hide_index=True)
        st.subheader('Column name mapping')
        st.dataframe(pd.DataFrame(report['column_mapping']),width='stretch',hide_index=True)
        configuration={'standardize_names':standardize,'conversions':{str(k):v for k,v in conversions.items()},
                       'remove_duplicates':remove_duplicates,'missing_strategy':strategy,
                       'fill_methods':{str(k):v for k,v in fill_methods.items()},
                       'drop_columns':None if drop_columns is None else list(map(str,drop_columns)),
                       'date_format':date_format,'dayfirst':dayfirst}
        report['configuration']=configuration
        report['source_filename']=filename
        log=json.dumps(report,indent=2,ensure_ascii=False,default=str)
        st.download_button('Download cleaning log (JSON)',log,f'{Path(filename).stem}_cleaning_log.json','application/json',width='stretch')
        st.code(log,language='json')
    else:
        st.info('Fix the cleaning plan to produce a log.')
    st.markdown('**Learn the code:** Read `LEARNING_GUIDE.md`. This app prepares data; it does not train a prediction model.')
