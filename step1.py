import pandas as pd

df = pd.read_csv("Amazon Sale Report.csv", low_memory=False)
print(df.shape)
print(df["Status"].value_counts())