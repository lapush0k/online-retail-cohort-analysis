from pathlib import Path

import pandas as pd
import os
import matplotlib.pyplot as plt
import seaborn as sns

SOURCE = Path('data/online_retail_II.xlsx')
CACHE = Path('data/online_retail_II.pkl')

if CACHE.exists() and CACHE.stat().st_mtime > SOURCE.stat().st_mtime:
    sheets = pd.read_pickle(CACHE)
else:
    sheets = pd.read_excel(SOURCE, sheet_name=None)
    pd.to_pickle(sheets, CACHE)

df = pd.concat(sheets.values(), ignore_index=True)

for name, data in sheets.items():
    print(f'Sheet name: {name}')
    print(data.duplicated().sum())
print(df.duplicated().sum())
before = len(df)
df = df.drop_duplicates()
print(f'Before: {before}, After: {len(df)}')
is_cancel = df['Invoice'].astype(str).str.startswith('C')
print(is_cancel.sum())
print((df['Quantity'] <= 0).sum())
print((df['Price'] <= 0).sum())

weird = df[~is_cancel & (df['Quantity'] <= 0)]  
print(len(weird))
print(weird.head(10))

print((weird['Price'] == 0).sum())
print(weird['Customer ID'].notnull().sum())

before = len(df)
df = df[~is_cancel & (df['Quantity'] > 0) & (df['Price'] > 0)]
df = df[~df['Invoice'].isin([581483, 541431])]
print(f'Removed: {before - len(df)}, Left: {len(df)}')

customers = df.dropna(subset=['Customer ID'])
print(len(customers))

df['Revenue'] = df['Quantity'] * df['Price']

print(df['Revenue'].sum())
customers = df.dropna(subset=['Customer ID'])
print(len(customers))

orders = df ['Invoice'].nunique()
print(f'Orders: {orders}')

n_customers = df['Customer ID'].nunique()
print(f'Customers: {n_customers}')

print(f'Revenue per Order: {df["Revenue"].sum()/orders:.2f}')

top_products = df.groupby('Description')['Revenue'].sum().sort_values(ascending=False).head(10)
print(top_products)

not_products = ['Manual', 'DOTCOM POSTAGE', 'POSTAGE']
print(df[df['Description'].isin(not_products)]['StockCode'].unique())

not_products =  ['POST', 'DOT', 'M', 'm']

products = df[~df['StockCode'].isin(not_products)]

top_products = products.groupby('Description')['Revenue'].sum().sort_values(ascending=False).head(10)
print(top_products)

jar = df[df['Description'] == 'MEDIUM CERAMIC TOP STORAGE JAR']
print(jar.sort_values('Quantity', ascending=False)[['Invoice', 'Quantity', 'Customer ID']].head())

raw = pd.concat(sheets.values(), ignore_index=True)
print(raw[raw['Quantity'] == -74215][['Invoice', 'Customer ID']])

customers = customers.copy()
customers['InvoiceMonth'] = customers['InvoiceDate'].dt.to_period('M')

customers['CohortMonth'] = customers.groupby('Customer ID')['InvoiceMonth'].transform('min')
print(customers[['Customer ID', 'InvoiceMonth', 'CohortMonth']].head(10))
    
customers['CohortIndex'] = (customers['InvoiceMonth'] - customers['CohortMonth']).apply(lambda x: x.n)
print(customers[['Customer ID', 'InvoiceMonth', 'CohortMonth', 'CohortIndex']].sample(10))

cohort_table = customers.groupby(['CohortMonth', 'CohortIndex'])['Customer ID'].nunique().unstack()
print(cohort_table.iloc[:5, :6])

retention = cohort_table.divide(cohort_table[0], axis=0) * 100
print(retention.iloc[:5, :6].round(1))

os.makedirs('images', exist_ok=True)
plt.figure(figsize=(16, 10))
sns.heatmap(retention, annot=True, fmt='.0f', cmap='Blues', vmax=50)
plt.title('Monthly customer retention by cohort, %')
plt.tight_layout()
plt.savefig('images/retention_heatmap.png', dpi=150)

snapshot_date = customers['InvoiceDate'].max() + pd.Timedelta(days=1)

rfm = customers.groupby('Customer ID').agg(
    Recency=('InvoiceDate', lambda x: (snapshot_date - x.max()).days),
    Frequency=('Invoice', 'nunique'),
    Monetary=('Revenue', 'sum'),
)
print(rfm.shape)
print(rfm.head())

rfm['R'] = pd.qcut(rfm['Recency'], 5, labels=[5, 4, 3, 2, 1]).astype(int)
rfm['F'] = pd.qcut(rfm['Frequency'].rank(method='first'), 5, labels=[1, 2, 3, 4, 5]).astype(int)
rfm['M'] = pd.qcut(rfm['Monetary'].rank(method='first'), 5, labels=[1, 2, 3, 4, 5]).astype(int)
print(rfm.head())

def segment(row):
    if row['R'] >= 4 and row['F'] >= 4:
        return 'Champions'
    elif row['R'] >= 3 and row['F'] >= 3:
        return 'Loyal'
    elif row['R'] >= 4:
        return 'Recent'
    elif row['R'] <= 4 and row['F'] >= 3:
        return 'At Risk'
    elif row['R'] <=2:
      return 'Lost'
    else:
        return 'Need Attention'

rfm['Segment'] = rfm.apply(segment, axis=1)
print(rfm['Segment'].value_counts())

summary = rfm.groupby('Segment').agg(
    Customers=('Monetary', 'count'),
    Revenue=('Monetary', 'sum'),
)
summary['Revenue_share'] = summary['Revenue'] / summary['Revenue'].sum() * 100
print(summary.sort_values('Revenue', ascending=False).round(1))