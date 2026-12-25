import pandas as pd
from sklearn.model_selection import GroupShuffleSplit
from sklearn.compose import make_column_transformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression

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

text_cols = ["state", "Category", "Size"]
data[text_cols] = data[text_cols].fillna("UNKNOWN").astype(str)

# 70% to learn from, 30% kept hidden; one order never sits in both
split = GroupShuffleSplit(n_splits=1, test_size=0.3, random_state=42)
train_rows, test_rows = next(split.split(data, groups=data["Order ID"]))
train = data.iloc[train_rows].copy()
test = data.iloc[test_rows].copy()

middle = train["Amount"].median()
train["Amount"] = train["Amount"].fillna(middle)
test["Amount"] = test["Amount"].fillna(middle)

prepare = make_column_transformer(
    (OneHotEncoder(handle_unknown="ignore", min_frequency=50), text_cols),
    (StandardScaler(), ["Amount"]))
model = make_pipeline(prepare, LogisticRegression(max_iter=1000))
model.fit(train[text_cols + ["Amount"]], train["is_rto"])

test["risk"] = model.predict_proba(test[text_cols + ["Amount"]])[:, 1]
test["group"] = pd.qcut(test["risk"].rank(method="first"), 5,
                       labels=["1 lowest", "2", "3", "4", "5 highest"])

result = test.groupby("group", observed=True)["is_rto"].agg(
    items="count", returned="sum", rto_rate="mean")
result["rto_rate"] = (result["rto_rate"] * 100).round(1)

print("train:", len(train), " test:", len(test))
print("test RTO rate %:", round(test["is_rto"].mean() * 100, 1))
print(result)
test[["risk", "is_rto"]].to_csv("scores.csv", index=False)