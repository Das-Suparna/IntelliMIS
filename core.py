import sqlite3, os, io
from pathlib import Path
import numpy as np
import pandas as pd
DB=Path(os.getenv('MIS_DB','data/mis.db'))
def initialize(n=500000):
    DB.parent.mkdir(parents=True,exist_ok=True)
    with sqlite3.connect(DB) as c:
        if c.execute("SELECT name FROM sqlite_master WHERE name='sales'").fetchone(): return
        r=np.random.default_rng(42)
        dates=pd.date_range('2024-01-01','2026-12-31')
        products=pd.DataFrame({'product_id':range(1,101),'product':['Product %03d'%i for i in range(1,101)],'category':np.resize(['Electronics','Home','Fashion','Grocery','Office'],100),'price':r.integers(200,15000,100)})
        customers=pd.DataFrame({'customer_id':range(1,20001),'region':r.choice(['West','North','South','East'],20000)})
        sales=pd.DataFrame({'order_id':range(1,n+1),'date':r.choice(dates,n),'product_id':r.integers(1,101,n),'customer_id':r.integers(1,20001,n),'quantity':r.integers(1,6,n),'discount':r.choice([0,.05,.1,.15],n),'cost_ratio':r.uniform(.55,.85,n)})
        sales['date']=sales.date.dt.strftime('%Y-%m-%d')
        for name,df in [('products',products),('customers',customers),('sales',sales)]: df.to_sql(name,c,index=False,if_exists='replace')
        c.executescript('CREATE UNIQUE INDEX sales_pk ON sales(order_id); CREATE UNIQUE INDEX product_pk ON products(product_id); CREATE UNIQUE INDEX customer_pk ON customers(customer_id); CREATE INDEX sales_date ON sales(date);')
        c.executescript(Path(__file__).with_name('database').joinpath('views.sql').read_text())
def query(sql,params=()):
    with sqlite3.connect(DB) as c: return pd.read_sql_query(sql,c,params=params)
def load(start,end,regions):
    if not regions: return query('SELECT * FROM sales_detail WHERE 1=0')
    return query('SELECT * FROM sales_detail WHERE date BETWEEN ? AND ? AND region IN ('+','.join('?' for _ in regions)+')',[str(start),str(end),*regions])
def summarize(df,keys):
    return df.groupby(keys,as_index=False).agg(revenue=('revenue','sum'),profit=('profit','sum'),orders=('order_id','nunique'),units=('quantity','sum'))
def quality(df):
    return pd.DataFrame({'check':['Duplicate orders','Missing cells','Nonpositive quantities','Negative revenue'],'failures':[int(df.order_id.duplicated().sum()),int(df.isna().sum().sum()),int((df.quantity<=0).sum()),int((df.revenue<0).sum())]})
def forecast(monthly):
    s=monthly.copy().sort_values('month'); s['month']=pd.to_datetime(s.month); s=s.set_index('month').asfreq('MS',fill_value=0).reset_index()
    if len(s)<4: return pd.DataFrame()
    y=s.revenue.to_numpy(); x=np.arange(len(y)); split=max(2,len(y)-3); a,b=np.polyfit(x[:split],y[:split],1); mae=float(np.mean(abs(y[split:]-np.maximum(0,a*x[split:]+b)))); a,b=np.polyfit(x,y,1)
    return pd.DataFrame({'month':pd.date_range(s.month.iloc[-1]+pd.offsets.MonthBegin(),periods=3,freq='MS'),'forecast':np.maximum(0,a*np.arange(len(y),len(y)+3)+b),'holdout_mae':mae})
def workbook(df):
    out=io.BytesIO(); monthly=summarize(df,['month']); region=summarize(df,['region']); category=summarize(df,['category']);
    with pd.ExcelWriter(out,engine='xlsxwriter') as w:
        for name,table in [('Monthly',monthly),('Region',region),('Category',category),('Quality',quality(df))]:
            table.to_excel(w,sheet_name=name,index=False); ws=w.sheets[name]; ws.freeze_panes(1,0); ws.set_column(0,len(table.columns)-1,20); ws.autofilter(0,0,len(table),len(table.columns)-1)
        book=w.book; ws=book.add_worksheet('Executive'); fmt=book.add_format({'bold':True,'font_size':18,'font_color':'#17365D'}); money=book.add_format({'num_format':'#,##0.00'}); ws.write('A1','IntelliMIS | Executive report',fmt); ws.set_column('A:B',24)
        for i,(label,col) in enumerate([('Revenue','B'),('Profit','C'),('Orders','D')],3): ws.write(i,0,label); ws.write_formula(i,1,f'=SUM(Monthly!{col}2:{col}{len(monthly)+1})',money,float(monthly.iloc[:,ord(col)-65].sum()))
        if len(monthly):
            chart=book.add_chart({'type':'line'}); chart.add_series({'name':'Revenue','categories':['Monthly',1,0,len(monthly),0],'values':['Monthly',1,1,len(monthly),1]}); ws.insert_chart('D3',chart)
    return out.getvalue()
