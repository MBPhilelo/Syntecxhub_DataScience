"""Launch using python -m streamlit run app.py."""
from pathlib import Path
from io import StringIO
import json
import hashlib
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from array_operations import (create_array,parse_text,load_npy,save_npy,slice_array,
                              summary,mathematical_operation,reshape_array,broadcast_add,benchmark)

st.set_page_config(page_title='NumPy Data Explorer | Syntecxhub',page_icon='🔢',layout='wide')
st.markdown('''<style>
.block-container {padding-top:2rem;max-width:1450px;}
[data-testid="stMetric"] {background:#eef5ff;border:1px solid #dbe8fb;border-radius:12px;padding:16px;}
</style>''',unsafe_allow_html=True)
st.caption('SYNTECXHUB / DATA SCIENCE / WEEK 1 · PROJECT 1')
st.title('NumPy Data Explorer')
st.write('Build a numeric array, explore its structure, transform it and compare numerical computation methods.')

with st.sidebar:
    st.header('Your array')
    source=st.radio('Array source',['Sample array','Generate an array','Enter numbers','Upload NPY or CSV'],key='source')
    try:
        if source=='Sample array':
            array=load_npy((Path(__file__).parent/'data/sample_array.npy').read_bytes())
        elif source=='Generate an array':
            method=st.selectbox('Creation method',['Sequence','Zeros','Ones','Random integers'])
            rows=st.number_input('Rows',min_value=1,max_value=100,value=3)
            columns=st.number_input('Columns',min_value=1,max_value=100,value=4)
            start=1
            seed=42
            if method=='Sequence':
                start=st.number_input('First value',value=1.0)
            if method=='Random integers':
                seed=st.number_input('Random seed',min_value=0,max_value=2147483647,value=42)
                st.caption('Random values are integers from 0 to 99. A fixed seed reproduces the array.')
            array=create_array(method,rows,columns,start=start,seed=seed)
        elif source=='Enter numbers':
            text=st.text_area('Comma-separated numbers; one row per line','1,2,3,4\n5,6,7,8\n9,10,11,12',height=130)
            array=parse_text(text)
        else:
            upload=st.file_uploader('Numeric NPY or headerless CSV',type=['npy','csv'])
            if upload is None:
                st.info('Choose a file or select the sample array.')
                st.stop()
            if upload.name.lower().endswith('.npy'):
                array=load_npy(upload.getvalue())
            else:
                separator=st.selectbox('CSV separator',[',',';','\t','|'])
                array=parse_text(upload.getvalue().decode('utf-8-sig'),separator)
            st.caption('CSV must contain only numbers, without a header. A 1D NPY array is displayed as one row.')
    except (ValueError,TypeError,UnicodeError,OSError) as error:
        st.error(f'Cannot load this array: {error}')
        st.stop()
    st.divider()
    st.caption('This explorer uses finite real numeric matrices, up to 20,000 elements. It does not alter the original array.')

fingerprint=hashlib.sha256(array.tobytes()+str((array.shape,str(array.dtype))).encode()).hexdigest()
if st.session_state.get('array_id')!=fingerprint:
    for key in list(st.session_state):
        if key.startswith('op_') or key=='save_choice':
            del st.session_state[key]
    st.session_state.array_id=fingerprint

def show_array(values):
    if values.size==0:
        st.info('This selection is empty.')
        return
    st.caption(f'Shape: {values.shape} · dtype: {values.dtype}')
    st.dataframe(pd.DataFrame(values[:100,:100]),width='stretch')
    if values.shape[0]>100 or values.shape[1]>100:
        st.caption('Preview limited to the first 100 rows and 100 columns. Operations and downloads use the complete array.')

a,b,c,d=st.columns(4)
a.metric('Shape',str(array.shape));b.metric('Elements',array.size)
c.metric('Data type',str(array.dtype));d.metric('Array data bytes',f'{array.nbytes:,}')
st.caption('nbytes counts array element storage, not the total Python object or application memory.')
inspect,indexing,stats,transform,broadcast,performance,files=st.tabs([
    '1 · Array','2 · Index & slice','3 · Maths & statistics','4 · Reshape',
    '5 · Broadcasting','6 · Performance','7 · Save & load'])
outputs={'Original array':array}
with inspect:
    st.subheader('Your numeric matrix')
    show_array(array)
    st.plotly_chart(px.imshow(array[:100,:100],color_continuous_scale='Blues',labels={'x':'Column position','y':'Row position','color':'Value'},title='Array values · preview'),width='stretch')
    st.code('import numpy as np\na = np.arange(1, 13).reshape(3, 4)\nprint(a.shape, a.ndim, a.size, a.dtype)',language='python')
    st.caption('The default example has 3 rows, 4 columns and 12 elements. All positions are zero-based.')
with indexing:
    st.subheader('Read a single element')
    left,right=st.columns(2)
    row=left.number_input('Row position',min_value=0,max_value=array.shape[0]-1,value=0,key='op_row')
    column=right.number_input('Column position',min_value=0,max_value=array.shape[1]-1,value=0,key='op_col')
    st.metric(f'array[{row}, {column}]',str(array[row,column]))
    st.subheader('Slice a rectangular subset')
    left,right=st.columns(2)
    with left:
        rs=st.number_input('Row start',min_value=0,max_value=array.shape[0],value=0,key='op_rs')
        re=st.number_input('Row stop (excluded)',min_value=0,max_value=array.shape[0],value=array.shape[0],key='op_re')
        rstep=st.number_input('Row step',min_value=1,max_value=100,value=1,key='op_rstep')
    with right:
        cs=st.number_input('Column start',min_value=0,max_value=array.shape[1],value=0,key='op_cs')
        ce=st.number_input('Column stop (excluded)',min_value=0,max_value=array.shape[1],value=array.shape[1],key='op_ce')
        cstep=st.number_input('Column step',min_value=1,max_value=100,value=1,key='op_cstep')
    st.code(f'array[{rs}:{re}:{rstep}, {cs}:{ce}:{cstep}]',language='python')
    try:
        sliced=slice_array(array,rs,re,rstep,cs,ce,cstep)
        show_array(sliced)
        if sliced.size:
            outputs['Sliced array']=sliced
    except ValueError as error:
        st.warning(str(error))
    st.caption('NumPy basic slices are usually views. This app explicitly copies the result so editing a derived array would not modify the original.')
with stats:
    st.subheader('Statistics of the original array')
    mode=st.selectbox('Aggregation direction',['All elements','Per column · axis 0','Per row · axis 1'],key='op_axis')
    axis={'All elements':None,'Per column · axis 0':0,'Per row · axis 1':1}[mode]
    result=summary(array,axis)
    table=pd.DataFrame([result]) if axis is None else pd.DataFrame(result)
    table.index.name='Result' if axis is None else ('Column position' if axis==0 else 'Row position')
    st.dataframe(table,width='stretch')
    st.caption('axis 0 reduces across rows and returns one result per column. axis 1 reduces across columns and returns one result per row. Standard deviation uses the population formula (ddof=0).')
    st.subheader('Element-wise mathematical operations')
    operation=st.selectbox('Operation',['Add scalar','Multiply by scalar','Divide by scalar','Square','Square root'],key='op_math')
    value=1.0
    if operation in ['Add scalar','Multiply by scalar','Divide by scalar']:
        value=st.number_input('Scalar value',value=2.0,key='op_scalar')
    try:
        math_result=mathematical_operation(array,operation,value)
        show_array(math_result)
        outputs['Mathematical result']=math_result
    except ValueError as error:
        st.warning(str(error))
    st.caption('These operations act on each element; they are not matrix multiplication. The result is calculated as float64.')
with transform:
    st.subheader('Same values, different shape')
    left,right=st.columns(2)
    new_rows=left.number_input('New rows',min_value=1,max_value=20000,value=1,key='op_new_rows')
    new_columns=right.number_input('New columns',min_value=1,max_value=20000,value=int(array.size),key='op_new_cols')
    st.write(f'The new dimensions must multiply to **{array.size}**.')
    try:
        reshaped=reshape_array(array,new_rows,new_columns)
        show_array(reshaped)
        outputs['Reshaped array']=reshaped
    except ValueError as error:
        st.warning(str(error))
    st.code(f'array.reshape({new_rows}, {new_columns})',language='python')
    st.caption('Reshape follows C order (row-major order) here. It does not calculate new values or transpose the data.')
with broadcast:
    st.subheader('Add a smaller vector to a matrix')
    orientation=st.radio('Vector applies',['Per column','Per row'],key='op_orientation')
    count=array.shape[1] if orientation=='Per column' else array.shape[0]
    vector_text=st.text_input(f'Enter {count} comma-separated values',value=', '.join(['10']*count),key=f'op_vector_{orientation}')
    try:
        vector=np.asarray([float(part.strip()) for part in vector_text.split(',')])
        broadcasted,operand_shape=broadcast_add(array,vector,orientation)
        st.caption(f'Matrix shape {array.shape} + operand shape {operand_shape} → result shape {broadcasted.shape}')
        st.code('array + vector' if orientation=='Per column' else 'array + vector[:, None]',language='python')
        show_array(broadcasted)
        outputs['Broadcast result']=broadcasted
    except ValueError as error:
        st.warning(str(error))
    st.caption('Shapes are compared from the right: each aligned dimension must be equal or one must be 1. Per-row addition makes a column vector with shape (rows, 1).')
with performance:
    st.subheader('NumPy versus a Python list')
    st.write('Compare the same expression, **x*x + 1.0**, using pre-built numeric arrays and Python lists.')
    left,right=st.columns(2)
    size=left.selectbox('Benchmark elements',[1000,10000,100000,500000],index=2,key='bench_size')
    repeats=right.number_input('Repeats',min_value=3,max_value=10,value=5,key='bench_repeats')
    if st.button('Run comparison',key='run_benchmark'):
        with st.spinner('Timing both methods...'):
            st.session_state.benchmark_result=benchmark(size,int(repeats))
    record=st.session_state.get('benchmark_result')
    if record:
        st.caption(f"Last run: {record['elements']:,} elements · {record['repeats']} repeats · outputs equal: {record['outputs_equal']}")
        a,b,c=st.columns(3)
        a.metric('NumPy median',f"{record['numpy_median_seconds']*1000:.3f} ms")
        b.metric('List median',f"{record['python_list_median_seconds']*1000:.3f} ms")
        ratio=record['list_time_divided_by_numpy_time']
        c.metric('List time / NumPy time',f'{ratio:.2f}×' if ratio is not None else 'Unavailable')
        times=pd.DataFrame({'Repeat':range(1,record['repeats']+1),
                            'NumPy ms':np.asarray(record['numpy_seconds'])*1000,
                            'Python list ms':np.asarray(record['python_list_seconds'])*1000})
        st.dataframe(times,width='stretch',hide_index=True)
        chart=pd.DataFrame({'Method':['NumPy','Python list'],'Median milliseconds':[record['numpy_median_seconds']*1000,record['python_list_median_seconds']*1000]})
        st.plotly_chart(px.bar(chart,x='Method',y='Median milliseconds',color='Method'),width='stretch')
        st.download_button('Download benchmark results',json.dumps(record,indent=2),'benchmark_results.json','application/json')
    st.caption('A ratio above 1 means the NumPy run was faster; below 1 means the list run was faster. Timings vary with hardware, size and system load. Setup and conversion are excluded; result allocation is included. The measurement is a local demonstration, not a guarantee that NumPy always wins.')
    st.code('numpy_result = array * array + 1.0\nlist_result = [x * x + 1.0 for x in values]',language='python')
with files:
    st.subheader('Save an original or derived array')
    choice=st.selectbox('Array to download',list(outputs),key='save_choice')
    selected=outputs[choice]
    st.caption(f'{choice} · shape {selected.shape} · dtype {selected.dtype}')
    left,right=st.columns(2)
    left.download_button('Download NPY',save_npy(selected),'array.npy','application/octet-stream',width='stretch')
    stream=StringIO();np.savetxt(stream,selected,delimiter=',',fmt='%.18g')
    right.download_button('Download numeric CSV',stream.getvalue(),'array.csv','text/csv',width='stretch')
    st.markdown('**Round-trip exercise:** download NPY, choose Upload NPY or CSV in the sidebar, and upload the saved file. Its 2D shape, dtype and values should match.')
    st.caption('NPY stores array shape and dtype. Headerless CSV stores text values and is read back as float64 here. NPY loading uses allow_pickle=False; this numeric app does not accept object arrays or NPZ archives.')
    st.code('np.save("array.npy", array, allow_pickle=False)\nloaded = np.load("array.npy", allow_pickle=False)',language='python')
    st.markdown('Read **LEARNING_GUIDE.md** for worked examples, axis explanations and practice answers.')
