import pandas as pd

sheets = pd.read_excel('data/online_retail_II.xlsx', sheet_name=None)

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