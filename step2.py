import pandas as pd

df = pd.read_csv("Amazon Sale Report.csv", low_memory=False)

rto = ["Shipped - Returned to Seller",
       "Shipped - Returning to Seller",
       "Shipped - Rejected by Buyer"]
delivered = ["Shipped - Delivered to Buyer"]

data = df[df["Status"].isin(rto + delivered)].copy()
data["is_rto"] = data["Status"].isin(rto).astype(int)

print(data.shape)
print("RTO rate %:", round(data["is_rto"].mean() * 100, 2))
print(pd.crosstab(df["Status"], df["Fulfilment"]))