import pandas as pd

df = pd.read_csv("Amazon Sale Report.csv", low_memory=False)

rto = ["Shipped - Returned to Seller",
       "Shipped - Returning to Seller",
       "Shipped - Rejected by Buyer"]
delivered = ["Shipped - Delivered to Buyer"]

data = df[df["Status"].isin(rto + delivered)].copy()
data["is_rto"] = data["Status"].isin(rto).astype(int)

data["state"] = data["ship-state"].str.strip().str.upper()
data["state"] = data["state"].replace({
    "NEW DELHI": "DELHI", "ORISSA": "ODISHA",
    "PONDICHERRY": "PUDUCHERRY", "RAJSHTHAN": "RAJASTHAN",
    "RAJSTHAN": "RAJASTHAN", "RJ": "RAJASTHAN", "PB": "PUNJAB"})

result = data.groupby("state")["is_rto"].agg(orders="count", returned="sum", rto_rate="mean")
result["rto_rate"] = (result["rto_rate"] * 100).round(1)

print(result.sort_values("rto_rate", ascending=False).to_string())
