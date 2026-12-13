from core import initialize,load,workbook
from pathlib import Path
initialize(); df=load('2024-01-01','2026-12-31',['West','North','South','East']); Path('exports').mkdir(exist_ok=True); df.to_csv('exports/sales.csv',index=False); Path('exports/Executive_MIS.xlsx').write_bytes(workbook(df)); print('Exports ready')
