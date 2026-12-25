import duckdb

query = """
WITH clean AS (
    SELECT
        CASE UPPER(TRIM("ship-state"))
            WHEN 'NEW DELHI' THEN 'DELHI'
            WHEN 'ORISSA' THEN 'ODISHA'
            WHEN 'PONDICHERRY' THEN 'PUDUCHERRY'
            WHEN 'RAJSHTHAN' THEN 'RAJASTHAN'
            WHEN 'RAJSTHAN' THEN 'RAJASTHAN'
            WHEN 'RJ' THEN 'RAJASTHAN'
            WHEN 'PB' THEN 'PUNJAB'
            ELSE UPPER(TRIM("ship-state"))
        END AS state,
        CASE WHEN Status = 'Shipped - Delivered to Buyer'
             THEN 0 ELSE 1 END AS is_rto
    FROM read_csv('Amazon Sale Report.csv', header=true, all_varchar=true)
    WHERE Status IN ('Shipped - Delivered to Buyer',
                     'Shipped - Returned to Seller',
                     'Shipped - Returning to Seller',
                     'Shipped - Rejected by Buyer')
),
by_state AS (
    SELECT state,
           COUNT(*) AS items,
           CAST(SUM(is_rto) AS INTEGER) AS returned,
           ROUND(100.0 * AVG(is_rto), 1) AS rto_rate
    FROM clean
    GROUP BY state
)
SELECT RANK() OVER (ORDER BY rto_rate DESC) AS rank_no,
       state, items, returned, rto_rate
FROM by_state
WHERE items >= 100
ORDER BY rank_no, state
LIMIT 10
"""

print(duckdb.sql(query).df().to_string(index=False))