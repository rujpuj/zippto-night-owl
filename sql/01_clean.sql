CREATE OR REPLACE TABLE raw AS SELECT * FROM read_csv('data/orders.csv', header=true, types={'created_at':'VARCHAR'});
CREATE OR REPLACE TABLE stores AS FROM 'data/stores.csv';
CREATE OR REPLACE TABLE customers AS FROM 'data/customers.csv';
CREATE OR REPLACE TABLE experiment AS FROM 'data/experiment_assignment.csv';
CREATE OR REPLACE TABLE rider_cost AS FROM 'data/cost_rider_by_hour.csv';
-- UTC (legacy_pos, trailing Z) -> IST = +05:30
CREATE OR REPLACE TABLE typed AS SELECT * EXCLUDE (created_at, city),
  CASE WHEN created_at LIKE '%Z' THEN strptime(created_at,'%Y-%m-%dT%H:%M:%SZ') + INTERVAL 330 MINUTE
       ELSE strptime(created_at,'%Y-%m-%d %H:%M:%S') END AS ts_ist, city AS city_raw FROM raw;
-- one row per (order_id, status); prefer the app copy (native IST)
CREATE OR REPLACE TABLE dedup AS SELECT * FROM typed
  QUALIFY row_number() OVER (PARTITION BY order_id, status ORDER BY source_system)=1;
CREATE OR REPLACE TABLE no_test AS SELECT * FROM dedup WHERE NOT is_test;
CREATE OR REPLACE TABLE refunds AS SELECT regexp_replace(order_id,'-R$','') order_id, -sum(gmv) refund_gmv
  FROM no_test WHERE status='REFUNDED' GROUP BY 1;
-- delivered orders; city comes from the store master; refunds joined to the ORIGINAL order
CREATE OR REPLACE TABLE orders AS
WITH b AS (
 SELECT o.order_id,o.customer_id,o.store_id,s.city,o.ts_ist,o.gmv,o.discount,o.delivery_fee,o.promo_code,
   o.promised_minutes,o.delivered_minutes, coalesce(r.refund_gmv,0) refund_gmv,
   hour(o.ts_ist) hr, hour(o.ts_ist)<4 is_night, o.ts_ist>=TIMESTAMP '2026-09-28' since_launch,
   CAST(floor(date_diff('day',DATE '2026-08-03',CAST(o.ts_ist AS DATE))/7) AS INT)+1 AS week,
   coalesce(e.experiment_group,'unassigned') experiment_group, s.night_enabled
 FROM no_test o JOIN stores s USING(store_id) LEFT JOIN refunds r USING(order_id)
 LEFT JOIN experiment e USING(customer_id) WHERE o.status='DELIVERED')
SELECT b.*, CASE WHEN hr<4 THEN '00-04 night' WHEN hr<6 THEN '04-06' WHEN hr<10 THEN '06-10'
   WHEN hr<16 THEN '10-16' WHEN hr<22 THEN '16-22' ELSE '22-24' END hour_band,
 0.22*(gmv-discount)+delivery_fee AS net_revenue, c.rider_cost_per_order rider_cost, 7.0 packaging,
 CASE WHEN is_night AND since_launch AND night_enabled
   THEN 2300.0/count(*) OVER (PARTITION BY store_id, CAST(ts_ist AS DATE), is_night) ELSE 0 END store_cost
FROM b JOIN rider_cost c ON c.hour=b.hr;
CREATE OR REPLACE TABLE orders AS SELECT *, net_revenue-rider_cost-packaging-store_cost AS cm FROM orders;
