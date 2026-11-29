from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st
from analytics import clean_data, sqlite_filter, summarize, breakdown, monthly

st.set_page_config(page_title='Retail Sales Analytics',page_icon='📊',layout='wide')
st.title('Retail Sales Analytics')
st.caption('Explore revenue, profit and product performance with interactive filters.')
source = st.sidebar.file_uploader('Upload a sales CSV',type=['csv'])
try:
    raw = pd.read_csv(source if source is not None else Path(__file__).with_name('sample_sales.csv'), dtype={'order_id':str})
    df = clean_data(raw)
except (ValueError, OSError, TypeError) as exc:
    st.error(str(exc)); st.stop()
if source is None:
    st.info('Using synthetic sample transactions. These are not real business records.')
if len(df) != len(raw):
    st.warning(f'{len(raw)-len(df)} invalid or duplicate rows were excluded.')
if df.empty:
    st.warning('No valid sales records.'); st.stop()
start,end = df.date.min().date(),df.date.max().date()
dates = st.sidebar.date_input('Date range',value=(start,end),min_value=start,max_value=end)
regions = sorted(df.region.unique().tolist()); categories = sorted(df.category.unique().tolist())
selected_regions = st.sidebar.multiselect('Region',regions,default=regions)
selected_categories = st.sidebar.multiselect('Category',categories,default=categories)
if not isinstance(dates,(list,tuple)) or len(dates)!=2:
    st.info('Select both start and end dates.'); st.stop()
filtered = sqlite_filter(df,*dates,selected_regions,selected_categories)
if filtered.empty:
    st.warning('No sales match the filters.'); st.stop()
s = summarize(filtered)
cols = st.columns(5)
for col,label,value in zip(cols,['Revenue','Profit','Orders','Units sold','Profit margin'],[f'₹{s["revenue"]:,.0f}',f'₹{s["profit"]:,.0f}',f'{s["orders"]:,}',f'{s["units"]:,}',f'{s["margin"]:.1f}%']):
    col.metric(label,value)
st.subheader('Monthly performance')
st.plotly_chart(px.line(monthly(filtered),x='month',y=['revenue','profit'],markers=True,labels={'month':'Month','value':'INR','variable':'Metric'}),use_container_width=True)
left,right=st.columns(2)
with left:
    st.subheader('Top products by revenue')
    st.plotly_chart(px.bar(breakdown(filtered,'product').head(10).sort_values('revenue'),x='revenue',y='product',orientation='h',labels={'revenue':'Revenue (INR)','product':'Product'}),use_container_width=True)
with right:
    st.subheader('Sales by region')
    st.plotly_chart(px.bar(breakdown(filtered,'region'),x='region',y='revenue',color='region',labels={'revenue':'Revenue (INR)'}),use_container_width=True)
st.subheader('Category breakdown')
st.dataframe(breakdown(filtered,'category'),use_container_width=True,hide_index=True)
st.subheader('Filtered transactions')
st.dataframe(filtered,use_container_width=True,hide_index=True)
st.download_button('Download filtered CSV',filtered.to_csv(index=False).encode('utf-8'),'filtered_sales.csv','text/csv')
