<p align="center">
  <img src="assets/night-owl-cover.svg" alt="Zippto Night Owl: a 16-week, four-city analysis of the midnight shift" width="100%">
</p>

<p align="center">
  <a href="https://zippto-night-owl-2.streamlit.app/"><strong>OPEN THE LIVE DASHBOARD ↗</strong></a>
  &nbsp; · &nbsp;
  <a href="outputs/report.pdf">Read the full report</a>
  &nbsp; · &nbsp;
  <a href="outputs/cfo_memo.pdf">Read the CFO memo</a>
  &nbsp; · &nbsp;
  <a href="outputs/20_minute_walkthrough.pdf">20-minute walkthrough</a>
</p>

## The decision, in one minute

**Night Owl is buying demand at a loss.** Since launch, each 00:00–04:00 order contributes **Rs -21.52**, while a day order contributes **Rs 97.17** after rider, packaging and allocated night-store costs.

Growth has a point: free delivery lifted night orders per assigned user by **14.85%**. But the perk did not produce a clear conversion or AOV lift, and total variable contribution fell **Rs 7.47 per assigned user**. More orders arrived; better economics did not.

> **Recommendation:** stop blanket free delivery. Test a paid night offer in Bengaluru and Mumbai, and use a hard after-refund break-even gate before expanding. Hyderabad and Gurugram have the weakest night contribution per order.

| Night orders / user | Night conversion | Night CM / order | Day CM / order |
|:---:|:---:|:---:|:---:|
| **0.747** free vs **0.650** control | **21.5%** free vs **21.2%** control | **Rs -21.52** | **Rs 97.17** |

The experiment is randomized. Its conversion difference is small and uncertain; the frequency lift is statistically clear, but it fades through the launch weeks. See the [experiment readout](#the-experiment-demand-is-up-margin-is-down) for confidence intervals and balance checks.

## Explore the work

| Start here | What you get |
|---|---|
| [Live dashboard](https://zippto-night-owl-2.streamlit.app/) | Filter orders by city, hour band, week and experiment group; open order-level detail. |
| [Full analysis (PDF)](outputs/report.pdf) | Data-quality audit, all 12 answers with SQL, unit economics, experiment, forecast and AI judgment. |
| [CFO memo (PDF)](outputs/cfo_memo.pdf) | One-page decision, evidence, scenarios and risks. |
| [20-minute walkthrough (PDF)](outputs/20_minute_walkthrough.pdf) | Timed presenter script covering the code, data model, cleaning, economics, experiment, charts and AI panel. Includes demo cues and backup questions. |
| [Walkthrough script (Markdown)](walkthrough_20_min.md) | Editable talk track and run of show. |
| [12 questions and queries](outputs/answers.md) | Every requested answer paired with the SQL that produced it. |
| [SQL source](sql/) · [Dashboard source](app.py) · [Analysis source](analysis.py) | The work behind the outputs. |

## The economics

The headline margin uses the cost-sheet definition:

```text
Contribution per order
= 22% × (GMV − discount) + delivery fee
  − rider cost by hour − Rs 7 packaging − allocated night-store cost
```

Store cost is Rs 2,300 for each night-enabled store per night, allocated over that store-night's orders. The data contains **16 enabled stores × 56 launch nights = 896 active store-nights**; all 896 had orders. Refunds are shown separately, not deducted in the headline margin. A conservative after-refund sensitivity is included in the report.

| Since launch | Night | Day |
|---|---:|---:|
| Share of delivered orders | 16.89% | 83.11% |
| Average GMV / order | Rs 475.08 | Rs 575.30 |
| On-time | 80.31% | 66.58% |
| Refunds / GMV | 2.719% | 1.810% |
| Contribution / order | **Rs -21.52** | **Rs 97.17** |

On-time rates use each order's own promised minutes. Night promises are shorter, so the raw percentages are not a like-for-like speed comparison.

## Data quality, made visible

The cleaning rules are explicit and the counts are reproducible in `sql/01_clean.sql`.

| Planted issue | Rows affected | Treatment |
|---|---:|---|
| Duplicate `(order_id, status)` rows | 3,702 removed | Keep one row per order and status. |
| UTC timestamps marked with `Z` | 102,224 | Add 5h30m before assigning IST hour, day or launch window. |
| Non-canonical city labels | 102,359 | Resolve city through the store master using `store_id`. |
| Test orders | 917 raw; 900 after deduplication | Exclude from customer economics. |
| Refund rows | 10,005 clean rows | Join refunded value back to the parent order; do not treat a refund as demand. |
| Cancelled rows | 8,661 clean rows | Exclude; the analysis unit is a delivered order. |

The final clean file has **316,981 delivered orders** across all 16 weeks. Night is the half-open window **00:00–04:00 IST**. Launch analysis begins **28 September 2026 at 00:00 IST**.

## The experiment: demand is up, margin is down

Users were randomly assigned to free night delivery or control. Assignment counts are balanced (21,098 vs 20,902); city mix is balanced. Pre-launch ordering is also similar, though signup date has a small imbalance, so the report includes adjusted estimates.

- **Night orders per assigned user:** +0.0966 (95% CI 0.0670 to 0.1262), or **+14.85%** vs control.
- **Night conversion:** +0.35 percentage points (95% CI -0.43 to +1.14 pp); not statistically clear.
- **Night AOV:** no clear difference.
- **Total variable contribution per user:** **Rs -7.47** vs control (95% CI Rs -13.77 to Rs -1.16).
- **Novelty:** the extra-order lift declines week by week and is near zero by week 8.

Per-order and per-converter figures are conditional on ordering, so treat them as descriptive. The experiment table reports p-values and 95% confidence intervals; the adjusted readout accounts for signup date, city and pre-launch orders.

## Forecast and extra questions

The bonus analysis asks whether night users also order more during the day: the observational comparison finds no persuasive spillover. The four-week daily forecast uses a day-of-week pattern and log trend; its 28-day holdout WAPE is **8.3%**. Because that same holdout helped choose the model, the reported error is optimistic. Holidays and policy changes are not modeled.

## Reproduce it

Python 3.11 or newer is recommended. From the repository root:

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS / Linux:      source .venv/bin/activate
python -m pip install -r requirements.txt
python analysis.py
python verify.py
python report.py
streamlit run app.py
```

`analysis.py` rebuilds the clean Parquet file and analysis tables. `verify.py` independently recomputes five headline answers in pandas. `report.py` generates the report and memo PDFs. The dashboard reads the included clean data and generated experiment / forecast outputs.

### Enable “Ask the data”

The chat panel can use Google Gemini Flash or Anthropic Claude to draft a single read-only DuckDB query over the cleaned orders table. The query is checked before execution, and DuckDB external file access is disabled. **Gemini Flash is selected by default** and Google currently lists it in the Gemini API free tier. Free-tier quotas apply and may vary by account or location. Google’s free-tier terms say submitted content may be used to improve its services, so avoid sending sensitive data. The Anthropic option still requires available API credits.

**Get a Gemini key:** create an API key in [Google AI Studio](https://aistudio.google.com/app/apikey). Choose an eligible free-tier project; free access and quotas can vary. The app uses `gemini-3.8-flash`.

**Run locally:** copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`, add your key, then start the app with `streamlit run app.py`. The local secrets file is ignored by Git. You can instead enter a key in the password field inside the chat tab; that value is used only for that session.

**Enable on Streamlit Community Cloud:** open the app’s settings, choose **Secrets**, and add the provider you plan to use:

```toml
GEMINI_API_KEY = "your-google-ai-studio-key"
# Optional if you also want to use the paid Anthropic choice:
ANTHROPIC_API_KEY = "sk-ant-your-real-key"
```

Save the setting and restart/reboot the app if prompted. Do not put a real key in this repository, README, screenshots, or issue reports. The dashboard and other tabs work without either key.

## Repository map

| Path | Contents |
|---|---|
| `data/` | Raw assignment data, cost sheets and cleaned orders. |
| `sql/` | Cleaning pipeline and the 12 answer queries. |
| `outputs/` | Answer table, audit tables, economics, experiment, forecast, charts and PDFs. |
| `app.py` | Filterable Streamlit dashboard, drill-down and Gemini / Anthropic “Ask the data” panel. |
| `analysis.py` | Reproducible analysis and bonus work. |
| `verify.py` | Independent arithmetic check of selected headline results. |
| `report.py` | Styled PDF report and one-page memo builder. |
| `walkthrough_20_min.py` | Builds the timed walkthrough PDF and editable script. |

## AI judgment

AI helped draft SQL, analysis code, charts and the dashboard. The numbers were checked against an independent pandas recomputation and against the data definitions. One real mistake caught during review: a lift calculation divided by a negative control margin, making a large deterioration look like a positive lift. The sign convention was corrected and documented in the report.

---

<p align="center"><sub>Zippto Night Owl · 16 weeks · 4 cities · all amounts in Indian rupees</sub></p>
