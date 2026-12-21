# Zippto Night Owl

**Decision in one line:** the current midnight to 4 AM service loses money on a fully loaded basis. Night orders average **Rs -21.52 contribution per order** versus **Rs 97.17 by day**; free delivery increases night frequency but reduces total variable contribution per assigned user.

This repository contains the analysis, source SQL, Streamlit dashboard, and generated report for the 16-week Night Owl dataset. The analysis window starts on **28 September 2026**; all night/day classification uses IST after timestamp normalization.

## Review the findings

- [Full report (PDF)](outputs/report.pdf): cleaning decisions, all 12 answers with SQL, unit economics, experiment readout, forecast, bonus analyses, and AI judgment.
- [One-page CFO memo (PDF)](outputs/cfo_memo.pdf): decision, evidence, scenarios, and risks.
- [12-answer table](outputs/answers.md)
- [Dashboard source](app.py). A live hosted dashboard link is not configured yet.

## Main results

| Measure | Result |
| --- | ---: |
| Clean delivered orders, all 16 weeks | 316,981 |
| Night share since launch | 16.89% |
| Night / day AOV | Rs 475.08 / Rs 575.30 |
| Night / day on-time | 80.31% / 66.58% |
| Night / day contribution per order | Rs -21.52 / Rs 97.17 |
| Night repeat rate | 85.72% |
| Night refunds as share of GMV | 2.719% |
| Free delivery effect on night orders per assigned user | +14.85% (95% CI for absolute difference: +0.067 to +0.126 orders/user) |

The experiment's free-delivery arm is not an unqualified win: total variable contribution is Rs 7.47 lower per assigned user (95% CI Rs -13.77 to Rs -1.16), while day-order frequency and night AOV show no clear change. See the report for the full experiment table, balance checks, adjusted estimates, and weekly novelty pattern.

## Reproduce locally

From this directory, install the packages in `requirements.txt`, then run:

```text
python analysis.py
python verify.py
python report.py
streamlit run app.py
```

`analysis.py` rebuilds the cleaned order file and tables under `outputs/`. `verify.py` independently recomputes a subset of the headline answers in pandas. `report.py` turns the generated tables into the two PDFs. The dashboard reads the cleaned Parquet file and generated experiment / forecast outputs.

## Definitions that matter

- Night is the half-open local-time window **00:00-04:00 IST**. UTC rows marked with a trailing `Z` are shifted by 5 hours 30 minutes before deriving hour, launch date, or week.
- A delivered order is the analysis unit. Duplicate `(order_id, status)` rows are collapsed, test rows are removed, and refund rows are linked back to their parent order.
- Contribution is `22% x (GMV - discount) + delivery fee - rider cost by hour - Rs 7 packaging - allocated night-store cost`. Refunds are separately reported; the headline contribution does not subtract refunded GMV. The report shows a conservative after-refund view as a sensitivity.
- Night store cost is allocated across each enabled store's orders for each launch-period night. The raw data check finds **all 16 enabled stores active on all 56 nights (896 store-nights)**, so there are no zero-order store-nights in this dataset to carry a standalone charge.
- The 4-week forecast is an operational baseline, not a causal estimate. It assumes the observed policy continues and does not model holidays or a policy change.

## Before sharing publicly

The project brief asks for a public GitHub repository and a public report URL. The report and code are ready in this folder, but no GitHub remote or hosted dashboard URL is set here. Publish this directory as the repository root and replace the dashboard note above with the deployed Streamlit / BI URL once hosted.
