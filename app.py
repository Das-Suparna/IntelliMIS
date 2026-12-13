import streamlit as st
import pandas as pd
import plotly.express as px
from core import initialize,load,summarize,quality,forecast,workbook
st.set_page_config(page_title='IntelliMIS',page_icon='📊',layout='wide')
@st.cache_resource
def setup(): initialize(); return True
setup()
@st.cache_data(max_entries=8)
def data(start,end,regions): return load(start,end,regions)
st.sidebar.title('IntelliMIS'); st.sidebar.caption('Enterprise intelligence • Synthetic data')
start=st.sidebar.date_input('From',pd.Timestamp('2024-01-01')); end=st.sidebar.date_input('To',pd.Timestamp('2026-12-31')); regions=st.sidebar.multiselect('Regions',['West','North','South','East'],default=['West','North','South','East'])
page=st.sidebar.radio('Workspace',['Executive','Sales & finance','Customers','Forecast','Data quality','Reports'])
if start>end: st.error('Start date must precede end date.'); st.stop()
df=data(start,end,tuple(regions)); st.title(page); st.caption('IntelliMIS / Retail analytics / INR / simulated transactions')
if df.empty: st.warning('No matching transactions.'); st.stop()
monthly=summarize(df,['month']); revenue=df.revenue.sum(); profit=df.profit.sum()
for col,(label,value) in zip(st.columns(4),[('Revenue',f'₹{revenue:,.0f}'),('Gross profit',f'₹{profit:,.0f}'),('Orders',f'{len(df):,}'),('Gross margin',f'{profit/revenue:.1%}')]): col.metric(label,value)
if page=='Executive':
    st.plotly_chart(px.line(monthly,x='month',y=['revenue','profit'],title='Monthly performance'),use_container_width=True)
    a,b=st.columns(2); a.plotly_chart(px.bar(summarize(df,['region']),x='region',y='revenue'),use_container_width=True); b.plotly_chart(px.pie(summarize(df,['category']),names='category',values='revenue'),use_container_width=True)
elif page=='Sales & finance':
    table=summarize(df,['category','product']); table['margin']=table.profit/table.revenue; st.dataframe(table.sort_values('revenue',ascending=False),use_container_width=True); st.plotly_chart(px.bar(summarize(df,['category']),x='category',y=['revenue','profit'],barmode='group'),use_container_width=True)
    monthly['mom_growth']=monthly.revenue.pct_change(); st.dataframe(monthly)
elif page=='Customers':
    r=df.groupby('customer_id').agg(last_purchase=('date','max'),frequency=('order_id','nunique'),monetary=('revenue','sum')).reset_index(); r['recency']=(pd.Timestamp(end)-pd.to_datetime(r.last_purchase)).dt.days; r['segment']=pd.cut(r.monetary,[-1,r.monetary.quantile(.5),r.monetary.quantile(.9),float('inf')],labels=['Standard','Growth','High value'],duplicates='drop') if r.monetary.nunique()>2 and r.monetary.quantile(.5)<r.monetary.quantile(.9) else 'Standard'; st.dataframe(r); st.plotly_chart(px.histogram(r,x='segment'))
elif page=='Forecast':
    f=forecast(monthly); st.caption('Linear trend baseline; last three observed months held out for MAE. Partial months can distort estimates.'); st.dataframe(f); st.plotly_chart(px.line(monthly,x='month',y='revenue')); 
    if not f.empty: st.plotly_chart(px.line(f,x='month',y='forecast',markers=True))
elif page=='Data quality': st.dataframe(quality(df)); st.caption('Checks apply to the selected joined dataset, not source ingestion completeness.')
else:
    st.download_button('Download Excel MIS',workbook(df),'IntelliMIS.xlsx'); st.download_button('Download filtered transactions CSV',df.to_csv(index=False),'sales.csv'); st.download_button('Download monthly summary',monthly.to_csv(index=False),'monthly.csv'); st.dataframe(monthly)
