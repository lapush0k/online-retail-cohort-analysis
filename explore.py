import pandas as pd

sheets = pd.read_excel('data/online_retail_II.xlsx', sheet_name=None)
print(sheets.keys())


for name, data in sheets.items():
    print (f'Sheet name: {name}')
    print (f'Shape: {data.shape}')
    print (f'Dates: {data["InvoiceDate"].min()} - {data["InvoiceDate"].max()}')

df = pd.concat(sheets.values(), ignore_index=True)
print(df.shape)
df.info()
print(df.isnull().sum())
print(df.duplicated().sum())