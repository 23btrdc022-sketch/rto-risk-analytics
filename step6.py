import pandas as pd

s = pd.read_csv("scores.csv")

# My assumptions, not from the dataset
check_cost = 7    # rupees to call or message one customer
rto_loss = 200    # rupees lost on each return

def net(rows, prevented):
    return round(rows["is_rto"].sum() * rto_loss * prevented - len(rows) * check_cost)

for prevented in [0.3, 0.5, 0.6, 0.8]:
    limit = check_cost / (rto_loss * prevented)
    risky = s[s["risk"] >= limit]
    print(f"prevents {prevented:.0%} | limit {limit:.1%} | "
          f"check {len(risky)} of {len(s)} | "
          f"saves Rs {net(risky, prevented)} | "
          f"check all: Rs {net(s, prevented)}")