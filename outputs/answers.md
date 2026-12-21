# Answer table

## Q1 Delivered orders after cleaning
```
 delivered_orders
           316981
```
```sql
SELECT count(*) delivered_orders FROM orders;
```

## Q2 Net GMV by city since launch
```
     city     net_gmv
Bengaluru 32123771.74
   Mumbai 29164027.49
 Gurugram 17017372.66
Hyderabad 16815852.52
```
```sql
SELECT city, round(sum(gmv-refund_gmv),2) net_gmv FROM orders WHERE since_launch GROUP BY 1 ORDER BY 2 DESC;
```

## Q3 Night share of orders since launch
```
 night_pct
     16.89
```
```sql
SELECT round(100*avg(is_night::INT),2) night_pct FROM orders WHERE since_launch;
```

## Q4 AOV night vs day
```
 is_night    aov
     True 475.08
    False 575.30
```
```sql
SELECT is_night, round(avg(gmv),2) aov FROM orders WHERE since_launch GROUP BY 1 ORDER BY 1 DESC;
```

## Q5 On-time %
```
 is_night  on_time_pct
     True        80.31
    False        66.58
```
```sql
SELECT is_night, round(100*avg((delivered_minutes<=promised_minutes)::INT),2) on_time_pct FROM orders WHERE since_launch GROUP BY 1 ORDER BY 1 DESC;
```

## Q6 Contribution margin per order (all 896 store-nights are charged)
```
 is_night  cm_per_order
     True        -21.52
    False         97.17
```
```sql
SELECT is_night, round(sum(cm)/count(*),2) cm_per_order FROM orders WHERE since_launch GROUP BY 1 ORDER BY 1 DESC;
```

## Q7 City with most negative CM per night order
```
     city  cm_per_night_order
Hyderabad              -52.14
 Gurugram              -50.65
   Mumbai               -9.41
Bengaluru               -1.77
```
```sql
SELECT city, round(sum(cm)/count(*),2) cm_per_night_order FROM orders WHERE since_launch AND is_night GROUP BY 1 ORDER BY 2;
```

## Q8 Night repeat rate
```
 repeat_pct
      85.72
```
```sql
SELECT round(100*avg((n>=2)::INT),2) repeat_pct FROM (SELECT customer_id,count(*) n FROM orders WHERE since_launch AND is_night GROUP BY 1);
```

## Q9 Refund rate
```
 is_night  refund_pct
     True       2.719
    False       1.810
```
```sql
SELECT is_night, round(100*sum(refund_gmv)/sum(gmv),3) refund_pct FROM orders WHERE since_launch GROUP BY 1 ORDER BY 1 DESC;
```

## Q10 Duplicate rows removed
```
 duplicates_removed
               3702
```
```sql
SELECT (SELECT count(*) FROM raw)-(SELECT count(*) FROM dedup) duplicates_removed;
```

## Q11 Raw rows stamped in UTC
```
 utc_rows
   102224
```
```sql
SELECT count(*) utc_rows FROM raw WHERE created_at LIKE '%Z';
```

## Q12 Night orders per assigned user
```
 free_delivery  control  lift_pct
        0.7467   0.6501     14.85
```
```sql
WITH g AS (SELECT e.experiment_group grp, count(o.order_id)*1.0/count(DISTINCT e.customer_id) per_user
  FROM experiment e LEFT JOIN orders o ON o.customer_id=e.customer_id AND o.is_night AND o.since_launch GROUP BY 1)
SELECT round(f.per_user,4) free_delivery, round(c.per_user,4) control, round(100*(f.per_user/c.per_user-1),2) lift_pct
FROM g f, g c WHERE f.grp='free_delivery' AND c.grp='control';
```
