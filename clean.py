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
print(f'Removed: {before - len(df)}, Left: {len(df)}')

customers = df.dropna(subset=['Customer ID'])
print(len(customers))