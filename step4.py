import pandas as pd
from scipy.stats import chi2_contingency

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

east_ne = ["WEST BENGAL", "ODISHA", "BIHAR", "JHARKHAND", "ASSAM",
           "SIKKIM", "TRIPURA", "NAGALAND", "MIZORAM", "MANIPUR",
           "MEGHALAYA", "ARUNACHAL PRADESH"]
west_south = ["MAHARASHTRA", "GUJARAT", "GOA", "DADRA AND NAGAR",
              "KARNATAKA", "KERALA", "TAMIL NADU", "TELANGANA",
              "ANDHRA PRADESH", "PUDUCHERRY", "LAKSHADWEEP"]

data["region"] = "Other"
data.loc[data["state"].isin(east_ne), "region"] = "East+NE"
data.loc[data["state"].isin(west_south), "region"] = "West+South"

print((data.groupby("region")["is_rto"].mean() * 100).round(1))

two = data[data["region"] != "Other"]
table = pd.crosstab(two["region"], two["is_rto"])
chi2, p, dof, expected = chi2_contingency(table)

print("chi2:", round(chi2, 1), " p-value:", p)
print("rows:", len(data), " unique orders:", data["Order ID"].nunique())