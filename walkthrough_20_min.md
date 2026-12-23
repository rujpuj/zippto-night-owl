# Zippto Night Owl: 20-minute project walkthrough

A presenter-ready script covering the data model, cleaning logic, economics, experiment, dashboard, charts and AI panel.

## Data flow

```text
Raw CSVs -> DuckDB cleaning SQL -> delivered-order fact table -> analysis outputs -> dashboard and PDFs
```

## Run of show

- **00:00-01:30** Open with the decision - show the report cover and point at the four KPI cards.
- **01:30-03:30** Repository and data flow - trace source files -> DuckDB clean tables -> orders fact -> analysis outputs -> dashboard / PDF.
- **03:30-06:30** Cleaning: the midnight boundary is the hard part - show the quality audit and read the raw-to-delivered row counts.
- **06:30-09:00** How contribution is built - show the margin build table and city ranking; explain why store cost changes the sign.
- **09:00-11:00** The 12 business answers - briefly show answer-ledger pages 4-5; point out question, value, and SQL pairing.
- **11:00-14:30** Experiment: more orders, worse contribution - show experiment table and novelty chart; emphasize per-assigned-user denominator and CI crossing zero for conversion.
- **14:30-16:30** Dashboard and chart logic - demo overview filters, then experiment tab, then forecast/scenarios. Point out experiment is unfiltered by the sidebar.
- **16:30-18:00** Forecast and scenarios - point to forecast table and scenario chart; say exactly why WAPE may be optimistic.
- **18:00-19:20** AI panel and safety - show Ask the data code path; point at SELECT-only check and external access disabled.
- **19:20-20:00** Close with the decision and limits - finish on the one-page CFO memo. Invite questions on UTC cleanup, margin build, or randomization.

## Speaker script

### 00:00-01:30 | Open with the decision

**Say:** This project answers one practical question: after the 10-minute grocery app Zippto opened 00:00-04:00 delivery in four cities and made delivery free for a random half of users, did those night orders create a durable, profitable habit?
My short answer is: the offer created more night orders, but the night operation lost money. Night contribution was **-Rs 21.52 per delivered order** before refunds and **-Rs 34.44** when refunded GMV is fully charged. The free-delivery group made 14.9% more night orders per assigned user, yet its total variable contribution per user was Rs 7.47 lower. So I recommend stopping the current subsidy, exiting the two most negative cities, and testing a paid version in the healthier cities with a break-even gate.
The data covers 16 weeks and roughly 340 thousand raw order rows. The launch cutoff is 28 September 2026 at midnight IST. I will show how the raw files become a trusted order table, how each rupee of contribution is built, and why the experiment does not support paying for growth at any cost.

> **Demo cue:** show the report cover and point at the four KPI cards.

### 01:30-03:30 | Repository and data flow

**Say:** The project has three main layers. First, the source CSVs in data: orders, customers, stores, experiment assignment, and the rider cost sheet by hour. Second, sql/01_clean.sql builds a clean analytical table using DuckDB. Third, analysis.py runs the question queries and the additional economics, experiment, forecast and scenario calculations, then writes reusable CSVs and a clean Parquet file. The dashboard in app.py reads that Parquet file and the analysis outputs; report.py turns the outputs into the PDF report and CFO memo.
The central fact table is orders: one delivered order per row. Its keys link to stores by store_id and to customers and experiment assignment by customer_id. Rider cost joins by the local order hour. Refunds are aggregated by parent order_id before they are joined. That order matters: if I joined the raw refund rows directly, I could duplicate the delivered order and inflate order counts or revenue.
The clean table carries the timestamp in IST, city, GMV, discount, delivery fee, rider cost, packaging, night-store cost, refund amount, experiment group, night flag, launch flag, hour band, week and contribution margin. The CSV answer ledger preserves each answer beside the SQL that generated it, so results are reproducible and inspectable.

> **Demo cue:** trace source files -> DuckDB clean tables -> orders fact -> analysis outputs -> dashboard / PDF.

### 03:30-06:30 | Cleaning: the midnight boundary is the hard part

**Say:** I clean timestamps before applying any time window. Legacy rows ending in Z are parsed as UTC and shifted forward 330 minutes to IST. Other rows are parsed as local IST. This is essential because an order at 19:00 UTC is already after midnight in India. If I classified night before conversion, I would put orders on the wrong side of midnight and potentially the wrong launch date.
Next, I deduplicate by order_id and status, keeping one canonical source row using the source_system ordering. That removes **3,702 rows**. A full-row exact-match check only finds 1,133, so matching every column would miss many duplicated business events. I remove test orders using the is_test flag: 917 raw rows, or 900 after deduplication. After these steps, the sequence is 340,249 raw rows, 336,547 after deduplication, and 335,647 after test removal.
City strings are not trusted as a dimension. I use store_id to join the store master, resolving 102,359 noncanonical city strings. Refund rows have an order suffix and negative GMV. I remove the refund suffix, aggregate those rows to a positive refunded amount, and attach that amount to the original delivered order. Their event timestamp is six hours later, so using that timestamp for the night flag would misclassify some refunds. Cancelled rows are excluded. The final delivered table has **316,981 orders**.
A key limitation to say clearly: store cost is allocated across order rows for each enabled store-night. The brief calls for charging store-nights with no orders; in this dataset all 896 enabled store-nights had orders, so the full fixed cost is represented. If a future period has zero-order store-nights, the pipeline must build an explicit store-by-date grid to retain those costs.

> **Demo cue:** show the quality audit and read the raw-to-delivered row counts.

### 06:30-09:00 | How contribution is built

**Say:** The headline margin is not GMV minus a single delivery charge. I calculate net revenue as 22% of GMV after discount, plus delivery fee. Then I subtract the rider cost for that order's hour, Rs 7 packaging, and an allocated Rs 2,300 cost for an enabled store-night. The formula is: **CM = 0.22 x (GMV - discount) + delivery fee - rider - packaging - store cost.**
The rider cost changes by hour, which is why the cost sheet joins on hour. The store-night cost is shared among that store's orders on that night. There are 16 enabled stores across 56 launch nights, or 896 store-nights; total cost is Rs 2,060,800. Dividing by the night orders gives Rs 70.23 store cost per night order on average.
Night AOV is Rs 475.08 versus Rs 575.30 by day. Night contribution is -Rs 21.52 per order; day contribution is +Rs 97.17. If we conservatively subtract the full refunded GMV, those become -Rs 34.44 and +Rs 86.76. The city ranking shows Hyderabad at -Rs 52.14 per night order and Gurugram at -Rs 50.65. Mumbai is -Rs 9.41 and Bengaluru -Rs 1.77 before refunds.
The chart on the report cover is deliberately a before-and-after-refunds comparison. It makes the sign of the economics visible at a glance. Night orders have positive contribution before store cost, but the allocated store cost changes the result to a loss. The all-city night loss is about Rs 6.3 lakh across eight weeks before refunds.

> **Demo cue:** show the margin build table and city ranking; explain why store cost changes the sign.

### 09:00-11:00 | The 12 business answers

**Say:** sql/02_questions.sql contains one SELECT for each requested question. Q1 counts delivered rows after cleaning. Q2 sums GMV less refunds by city since launch. Q3 uses the night flag to calculate the share of launch-period orders in the 00:00-04:00 window. Q4 averages GMV separately for night and day. Q5 tests delivered_minutes less than or equal to promised_minutes. Q6 averages the contribution field after all 896 store-night costs are allocated.
Q7 groups night margin by city and sorts from most negative. Q8 groups night orders by customer and measures the share with two or more. Q9 sums attached refunded GMV over GMV. Q10 compares raw and deduplicated row counts. Q11 counts the raw timestamps ending in Z. Q12 left-joins all assigned users to night orders and divides order count by assigned users, including people with zero orders. That last denominator is what makes it an intention-to-treat frequency measure rather than a per-converter average.
The report ledger shows the result and SQL together. For example, night repeat rate is 85.72% under the project's definition: among customers with a night order, the percentage with two or more night orders. This is a conditional repeat measure, not the share of all assigned users who repeated.

> **Demo cue:** briefly show answer-ledger pages 4-5; point out question, value, and SQL pairing.

### 11:00-14:30 | Experiment: more orders, worse contribution

**Say:** For the experiment, I begin from the assignment table, not from people who ordered. There are 21,098 free-delivery users and 20,902 control users. I aggregate outcomes to one row per assigned customer and fill missing order outcomes with zero. That preserves random assignment and includes non-converters.
I check balance before interpreting effects. The sample-ratio check is p=0.34; city mix p=0.49; pre-launch orders p=0.83; pre-launch GMV p=0.53. One imbalance remains: free-group users signed up about three days later on average, p=0.009. Because signup date can affect experience length, I report both unadjusted and covariate-adjusted estimates. The adjusted model controls for signup date, city and pre-launch order count, with robust standard errors.
Night conversion is 21.53% versus 21.18%, a +0.35 percentage-point difference. Its 95% confidence interval runs from -0.43 to +1.14 points, so conversion is inconclusive. Night orders per assigned user are 0.747 versus 0.650, a +0.097 difference, or +14.9%. The adjusted lift is about +0.097 with a 95% interval of +0.067 to +0.127. This says the perk increased order frequency in this sample.
But frequency is not the same as value. Total variable contribution per assigned user is Rs 364.37 in free delivery versus Rs 371.84 in control: a -Rs 7.47 effect, with 95% interval -Rs 13.77 to -Rs 1.16. The adjusted estimate is -Rs 7.12, interval -Rs 12.29 to -Rs 1.95. Night AOV barely moves, about +Rs 0.99 with an interval spanning zero. So the evidence is more orders, not better economics.
For weekly novelty, I count each user's night orders in each study week, compare arm means, and plot the difference with 95% intervals. It declines toward zero by week eight; the slope test is p<0.001. That pattern is consistent with novelty, but a short eight-week window cannot rule out seasonality or other week effects. These are multiple metrics, so I show intervals and avoid claiming each comparison is a definitive causal win or loss.

> **Demo cue:** show experiment table and novelty chart; emphasize per-assigned-user denominator and CI crossing zero for conversion.

### 14:30-16:30 | Dashboard and chart logic

**Say:** The Streamlit app loads the clean Parquet once through a cached loader. Sidebar filters create a filtered copy for the overview: launch period, city, hour band, week and experiment group. The overview KPIs are recalculated from those selected rows: order count, summed GMV, GMV per order, average contribution, on-time percentage and repeat rate. The weekly chart groups those rows by study week and day/night; the city table and order-level drill-down use the same selected slice.
There are two intentional exceptions. The experiment tab uses the full assigned-user experiment outputs rather than the sidebar-filtered order set, because filtering to observed orders or one city can break the assignment-level comparison. The forecast and scenario tabs read precomputed files made by analysis.py, so the live dashboard does not rerun the full statistical pipeline on every interaction.
The visuals answer different questions. The overview trend shows operational volume or value over time. The experiment chart shows treatment-control lift with an uncertainty band. The forecast chart gives daily city-level demand for four weeks. The scenario chart compares eight-week contribution under fee and footprint choices. The CFO memo compresses the decision into one page; the long report keeps the audit trail and queries.

> **Demo cue:** demo overview filters, then experiment tab, then forecast/scenarios. Point out experiment is unfiltered by the sidebar.

### 16:30-18:00 | Forecast and scenarios

**Say:** The forecast starts with daily night orders by city. A flat baseline uses the historical average for each weekday. The trend candidates add either a linear trend or a log trend to seven weekday indicators. They fit on log orders and convert predictions back with the exponential function. I backtest using the final 14 and 28 days, calculate WAPE as total absolute error divided by total actual orders, and select the model with the lowest average WAPE across those holdouts. Then I predict 28 days and roll the daily outputs into four weekly totals.
The reported WAPE is 7.8% at 14 days and 8.3% at 28 days. This is not a guarantee: the same holdout windows helped select the model, which makes the error optimistic. There are no holiday, New Year, price-change or store-closure features, and the forecast assumes the current policy continues.
Scenarios scale control-like variable contribution to all users for the fee cases and subtract store costs for the chosen city footprint. As-is is about -Rs 6.3 lakh over eight weeks. A Rs 25 fee in Bengaluru and Mumbai only is about +Rs 0.64 lakh before refunds, but that assumes demand behaves like control. The three-store-per-city sensitivity falls to around zero after refunds if 90% of demand remains. It is a decision scenario, not a causal forecast of what a fee change will do.

> **Demo cue:** point to forecast table and scenario chart; say exactly why WAPE may be optimistic.

### 18:00-19:20 | AI panel and safety

**Say:** Ask the data is an optional natural-language interface. The app sends the question and the cleaned orders schema to the chosen model, asking it to return one DuckDB SELECT. It strips code fences, opens an in-memory DuckDB connection with external file access disabled, registers the cleaned dataframe as orders, parses the result, and accepts only one statement whose type is SELECT. It then displays the SQL and the result table.
The model does not replace the answer ledger or the experiment analysis. Generated SQL can still be logically wrong even when it passes the read-only check, so I inspect the SQL and compare important answers with known definitions. The Google Gemini option uses a free-tier API key where available; quotas and account eligibility vary. The Anthropic option may require paid API credits. Neither key belongs in source control.
AI helped draft analysis code, SQL, charts and narrative. I checked the five headline figures in verify.py using a separate pandas path. One mistake I caught was a lift formula dividing by a negative control margin: worsening economics looked like a large positive lift. I corrected the denominator to its absolute value for descriptive magnitude and report the negative contribution difference directly.

> **Demo cue:** show Ask the data code path; point at SELECT-only check and external access disabled.

### 19:20-20:00 | Close with the decision and limits

**Say:** My decision is to stop the current free-delivery night model, close Hyderabad and Gurugram for night operations, and run an eight-week paid test in Bengaluru and Mumbai only if the business can measure contribution after refunds and hold service to a pre-agreed target. The test should protect a control group and judge total contribution, not order lift alone.
The biggest uncertainty is long-term habit value: eight weeks cannot tell us whether night customers later become more valuable daytime customers. We also do not observe behavior after a real fee withdrawal, and store cost avoidability is an assumption. Those are the reasons for a capped experiment, not reasons to call the current model profitable. Thank you - I am happy to open the cleaning SQL or the experiment table for questions.

> **Demo cue:** finish on the one-page CFO memo. Invite questions on UTC cleanup, margin build, or randomization.

## Walkthrough checklist

- Open the report cover and the economics page.
- Trace `sql/01_clean.sql` from timestamp conversion through `orders` and `cm`.
- Show `sql/02_questions.sql` and the answer ledger.
- Show experiment table, confidence intervals and novelty chart.
- Demonstrate overview filters, the intentionally unfiltered experiment tab, then forecast/scenarios.
- Finish with the read-only Ask the data guard and one concrete limitation.

## Backup questions for the discussion

**Why use order_id plus status for deduplication?** It matches repeated versions of the same business event while preserving different lifecycle states. A full-row duplicate check would miss records whose source or fields differ.

**How do you know the experiment was randomized?** The assigned groups are close on sample ratio, city and pre-period behavior. Signup timing is imbalanced, so the report includes covariate-adjusted effects. Balance checks support the design but cannot prove it was implemented perfectly.

**Why show two contribution numbers?** The official build follows the cost sheet and attaches a refund rate separately. The second subtracts refunded GMV in full as a conservative sensitivity; the business should confirm the accounting treatment before a live decision.

**What is the biggest reason your conclusion could be wrong?** Eight weeks may miss longer-term habit value, and the experiment does not measure behavior after a real fee withdrawal. That is why the next step is a capped paid test with a control and break-even gate.
