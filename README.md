# RTO Risk Analytics: which online orders are worth checking before dispatch?

When a parcel is shipped but not delivered, it returns to the seller. This is called RTO (Return to Origin). The seller pays for shipping and earns nothing.

This project uses public Amazon.in sales data to answer two questions:

1. Where do orders come back most often?
2. Which orders are worth confirming with the customer before dispatch?

## Key findings

- **Region matters.** East and North-East states had an RTO rate of 11.3%, against 5.6% in West and South states. That is about 2x (chi-square = 159.3, p < 0.001).
- **State gaps are larger.** Assam was at 15.8% (68 of 431 items) and Gujarat at 4.5% (53 of 1,172).
- **A simple risk score finds the riskiest group.** On unseen data, the highest-risk 20% of items returned 10.2% of the time, against 5.3% for the lowest-risk 20%. The highest-risk group held 30% of all returns.
- **Checking everyone is not always best.** In a scenario where a check prevents 60% of returns, checking only risky items needed 45% fewer checks than checking everything and saved more.

## Data

- Source: [E-Commerce Sales Dataset, Kaggle](https://www.kaggle.com/datasets/thedevastator/unlock-profits-with-e-commerce-sales-data), file `Amazon Sale Report.csv`
- Full file: 128,975 rows and 24 columns
- Used for RTO analysis: 30,878 order items (28,558 orders) with a known result

| Group | Statuses | Items |
|---|---|---|
| RTO | Returned to Seller, Returning to Seller, Rejected by Buyer | 2,109 |
| Delivered | Delivered to Buyer | 28,769 |

Overall RTO rate: **6.83%**

Cancelled and pending orders were left out, and so were orders marked only "Shipped", because their final result is not known.

## Method

| File | What it does |
|---|---|
| `step1.py` | Loads the data and counts order statuses |
| `step2.py` | Defines RTO and calculates the overall rate |
| `step3.py` | Cleans state names and compares states |
| `step4.py` | Compares regions with a chi-square test |
| `step5.py` | Builds a logistic regression risk score and tests it on unseen data |
| `step6.py` | Compares checking risky items with checking everything |
| `step7.py` | Repeats the state analysis in SQL (CTEs, window function) with DuckDB |

The risk score uses state, category, size and amount. Data was split 70/30 by order ID, so items from one order never appear in both parts.

## When is a check worth it?

Break-even risk = cost of a check / (loss per return x share of returns prevented)

I assumed Rs 7 per check and Rs 200 lost per return. These are example costs, not values from the dataset. Results are for the 9,233 items in the test data, after paying for the checks.

| Returns prevented | Break-even risk | Items checked | Net saving, risky only | Net saving, check all |
|---|---|---|---|---|
| 30% | 11.7% | 540 | Rs 600 | Rs -27,371 |
| 50% | 7.0% | 3,087 | Rs 5,391 | Rs -2,531 |
| 60% | 5.8% | 5,120 | Rs 11,320 | Rs 9,889 |
| 80% | 4.4% | 8,745 | Rs 33,505 | Rs 34,729 |

The score helps most when checks do not always work. If checks prevent 80% of returns, checking everyone is slightly better.

## Limitations

- Every order with a known result was shipped by the seller. Orders fulfilled by Amazon stop at "Shipped", so these findings may not apply to them.
- The data has no payment method column. Cash on delivery is widely linked to RTO, so it is the first feature I would add.
- The score separates the riskiest group well, but the other four groups are close together (5.3% to 6.3%).
- The analysis shows where RTO is higher, not why.
- Some states have very few items, so their rates are not reliable.
- The rule has not been tested in a live business.

## How to run

1. Download `Amazon Sale Report.csv` from the Kaggle link above and place it in this folder.
2. Install the libraries:

```
pip install pandas scipy scikit-learn duckdb
```

3. Run the files in order, for example `python step1.py`. Run `step5.py` before `step6.py`, because it creates `scores.csv`.

## Author

Jeshika Shah, B.Tech CSE (Data Science), Jain (Deemed-to-be University), Bengaluru
[LinkedIn](https://linkedin.com/in/jeshika-shah-0b3a20344) | [GitHub](https://github.com/23btrdc022-sketch)
