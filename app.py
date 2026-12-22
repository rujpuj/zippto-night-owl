import duckdb
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


st.set_page_config(page_title="Night Owl | Zippto", page_icon="🌙", layout="wide")

INK = "#111827"
PANEL = "#1b2433"
PANEL_2 = "#222e40"
CREAM = "#f7f3ea"
MUTED = "#aab6c8"
CORAL = "#ff796c"
GOLD = "#f4c96b"
CYAN = "#72d6e8"
GREEN = "#8bd6ad"

st.markdown(
    f"""
    <style>
      @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
      :root {{ --night-ink:{INK}; --night-panel:{PANEL}; --night-coral:{CORAL}; }}
      html, body, [class*="css"] {{ font-family:'DM Sans',sans-serif; }}
      .stApp {{ background:radial-gradient(ellipse at 77% 0%, #273349 0%, #171f2d 37%, #111827 78%); color:{CREAM}; }}
      [data-testid="stHeader"] {{ background:rgba(17,24,39,.72); }}
      [data-testid="stSidebar"] {{ background:linear-gradient(180deg,#171f2d,#131923); border-right:1px solid #303b4b; }}
      [data-testid="stSidebar"] > div:first-child {{ padding-top:1.5rem; }}
      h1,h2,h3 {{ font-family:'Manrope',sans-serif !important; letter-spacing:-.035em; color:{CREAM}; }}
      h1 {{ font-size:2.6rem !important; }}
      h2 {{ font-size:1.55rem !important; }}
      p, label, span {{ color:inherit; }}
      [data-testid="stMetric"] {{ background:linear-gradient(145deg,#222e40,#1a2432); padding:1.15rem 1.25rem; border:1px solid #344254; border-radius:16px; box-shadow:0 10px 24px #080d1660; min-height:122px; }}
      [data-testid="stMetricLabel"] {{ color:{MUTED} !important; font-weight:600; font-size:.78rem; text-transform:uppercase; letter-spacing:.075em; }}
      [data-testid="stMetricValue"] {{ color:{CREAM} !important; font-family:'Manrope',sans-serif; font-size:1.75rem; }}
      [data-testid="stTabs"] [role="tab"] {{ font-weight:600; padding:0.7rem 1rem; }}
      [data-testid="stTabs"] [aria-selected="true"] {{ color:{CORAL} !important; }}
      [data-testid="stTabs"] [data-baseweb="tab-highlight"] {{ background:{CORAL}; }}
      [data-testid="stSelectbox"], [data-testid="stMultiSelect"] {{ margin-bottom:.65rem; }}
      div[data-testid="stDataFrame"] {{ border:1px solid #344254; border-radius:12px; overflow:hidden; }}
      .hero {{ background:linear-gradient(112deg,#263349 0%,#202b3b 58%,#402b35 100%); border:1px solid #3b4859; border-radius:22px; padding:1.7rem 2rem; margin:.2rem 0 1.2rem; box-shadow:0 18px 42px #070b1280; position:relative; overflow:hidden; }}
      .hero:after {{ content:'✦'; position:absolute; right:5%; top:-22px; font-size:8rem; color:#f4c96b18; transform:rotate(12deg); }}
      .eyebrow {{ color:{GOLD}; text-transform:uppercase; letter-spacing:.17em; font-size:.72rem; font-weight:700; }}
      .hero-title {{ font-family:'Manrope',sans-serif; font-size:2.55rem; line-height:1.12; font-weight:800; letter-spacing:-.05em; color:{CREAM}; margin:.35rem 0 .45rem; }}
      .hero-sub {{ color:#c2cbd6; max-width:780px; font-size:1.02rem; }}
      .status-pill {{ display:inline-block; border-radius:999px; padding:.38rem .8rem; background:#ff796c20; border:1px solid #ff796c70; color:#ffb0a7; font-size:.76rem; font-weight:700; margin-top:.7rem; }}
      .section-kicker {{ color:{GOLD}; text-transform:uppercase; letter-spacing:.14em; font-size:.72rem; font-weight:700; margin-bottom:.15rem; }}
      .note-card {{ background:#202b3b; border-left:3px solid {CYAN}; border-radius:0 12px 12px 0; padding:.8rem 1rem; color:#c2cbd6; margin:.65rem 0 1rem; }}
      .decision-card {{ background:linear-gradient(120deg,#2b2432,#202b3b); border:1px solid #514151; border-radius:16px; padding:1rem 1.2rem; }}
      .stButton button {{ background:{CORAL}; color:#171923; border:0; border-radius:10px; font-weight:700; }}
      .stButton button:hover {{ background:#ff978b; color:#111827; border:0; }}
      hr {{ border-color:#334155; }}
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load():
    return pd.read_parquet("data/clean_orders.parquet")


def chart_style(fig, height=390):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans, sans-serif", color=CREAM, size=12),
        margin=dict(l=12, r=18, t=42, b=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        hoverlabel=dict(bgcolor=PANEL, bordercolor="#46566b", font_color=CREAM),
    )
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor="#465366", tickfont_color=MUTED)
    fig.update_yaxes(gridcolor="#303b4b", zerolinecolor="#667085", tickfont_color=MUTED)
    return fig


def kpi(d):
    n = len(d)
    per = d.customer_id.value_counts()
    return {
        "Orders": n,
        "GMV (Rs)": d.gmv.sum(),
        "AOV (Rs)": d.gmv.sum() / n if n else 0,
        "Margin / order (Rs)": d.cm.sum() / n if n else 0,
        "On-time %": 100 * (d.delivered_minutes <= d.promised_minutes).mean() if n else 0,
        "Repeat rate %": 100 * (per >= 2).mean() if n else 0,
    }


o = load()
f = o.copy()

st.sidebar.markdown(
    "<div class='eyebrow'>Zippto / night operations</div><h2 style='margin:.2rem 0 .2rem'>Your lens</h2><div style='color:#aab6c8;font-size:.9rem'>Choose the slice to explore.</div>",
    unsafe_allow_html=True,
)
st.sidebar.markdown("<hr>", unsafe_allow_html=True)
since = st.sidebar.toggle("Since launch only", True)
if since:
    f = f[f.since_launch]
for label, col in [("City", "city"), ("Hour band", "hour_band"), ("Week", "week"), ("Experiment group", "experiment_group")]:
    pick = st.sidebar.multiselect(label, sorted(o[col].unique()))
    if pick:
        f = f[f[col].isin(pick)]
st.sidebar.markdown(
    "<div style='margin-top:1.5rem;color:#718096;font-size:.78rem'>NIGHT = 00:00-04:00 IST<br>Contribution includes rider, packaging and allocated store cost.</div>",
    unsafe_allow_html=True,
)

st.markdown(
    """<div class="hero"><div class="eyebrow">8 weeks after launch &nbsp;·&nbsp; 4 cities &nbsp;·&nbsp; 24/7 decisions</div>
    <div class="hero-title">Zippto Night Owl <span style="color:#f4c96b">☾</span></div>
    <div class="hero-sub">Do midnight orders build a habit or burn cash? Follow the demand, the delivery promise and the rupees behind every order.</div>
    <div class="status-pill">CURRENT READ &nbsp; Night contribution is Rs -21.52 per order</div></div>""",
    unsafe_allow_html=True,
)

t1, t2, t3, t4 = st.tabs(["✦  Overview", "◉  Experiment", "↗  Forecast & scenarios", "⌕  Ask the data"])

with t1:
    if f.empty:
        st.info("No orders match these filters. Try widening the selection in the left panel.")
    else:
        st.markdown("<div class='section-kicker'>The pulse</div>", unsafe_allow_html=True)
        values = kpi(f)
        cols = st.columns(6, gap="small")
        for c, (name, value) in zip(cols, values.items()):
            formatted = f"{value:,.0f}" if name == "Orders" else f"{value:,.0f}" if name == "GMV (Rs)" else f"{value:,.2f}"
            c.metric(name, formatted)
        st.markdown(
            "<div class='note-card'>Repeat rate is the share of customers in this selection with 2+ orders. Contribution is shown after allocated night-store costs. The charts and table follow the filters at left.</div>",
            unsafe_allow_html=True,
        )

        st.markdown("<div class='section-kicker'>Demand, week by week</div>", unsafe_allow_html=True)
        left, right = st.columns([1, 2.3], vertical_alignment="bottom")
        metric = left.selectbox("Trend metric", list(values), label_visibility="collapsed")
        left.caption("Choose what the weekly lines measure.")
        weekly = pd.DataFrame(
            [{**kpi(group), "week": week, "day/night": "Night · 00–04" if night else "Day · 04–24"}
             for (week, night), group in f.groupby(["week", "is_night"], observed=True)]
        )
        fig = px.line(
            weekly, x="week", y=metric, color="day/night", markers=True,
            color_discrete_map={"Day · 04–24": CYAN, "Night · 00–04": CORAL},
            labels={"week": "Week of study", metric: metric, "day/night": "Window"},
        )
        fig.update_traces(line_width=3, marker_size=7, hovertemplate="Week %{x}<br>%{y:,.2f}<extra>%{fullData.name}</extra>")
        right.plotly_chart(chart_style(fig, 350), use_container_width=True, config={"displayModeBar": False})

        st.markdown("<div class='section-kicker'>Drill into the operation</div>", unsafe_allow_html=True)
        city_roll = f.groupby("city", observed=True).agg(
            Orders=("order_id", "count"), GMV=("gmv", "sum"),
            **{"Margin / order": ("cm", "mean"), "On-time %": ("delivered_minutes", lambda x: 100 * (x <= f.loc[x.index, "promised_minutes"]).mean())},
        ).round(2).reset_index()
        st.dataframe(
            city_roll, use_container_width=True, hide_index=True,
            column_config={"GMV": st.column_config.NumberColumn(format="Rs %.0f"), "Margin / order": st.column_config.NumberColumn(format="Rs %.2f"), "On-time %": st.column_config.NumberColumn(format="%.1f%%")},
        )
        with st.expander("Open order-level detail"):
            detail = f.copy()
            detail["Date"] = detail.ts_ist.dt.date
            st.dataframe(
                detail[["order_id", "ts_ist", "city", "store_id", "is_night", "gmv", "discount", "delivery_fee", "delivered_minutes", "promised_minutes", "cm"]],
                use_container_width=True, hide_index=True, height=360,
                column_config={"is_night": st.column_config.CheckboxColumn("Night order"), "gmv": st.column_config.NumberColumn(format="Rs %.2f"), "discount": st.column_config.NumberColumn(format="Rs %.2f"), "delivery_fee": st.column_config.NumberColumn(format="Rs %.2f"), "cm": st.column_config.NumberColumn("Contribution (Rs)", format="Rs %.2f")},
            )

with t2:
    st.markdown("<div class='section-kicker'>Randomized free-delivery test</div><h2>Did the perk create better customers—or just more orders?</h2>", unsafe_allow_html=True)
    st.markdown("<div class='note-card'>All assigned users since launch; sidebar filters do not apply. Frequency and margin are measured per assigned user unless the metric says per order.</div>", unsafe_allow_html=True)
    exp = pd.read_csv("outputs/experiment.csv")
    order_row = exp.loc[exp.metric == "night orders / user"]
    margin_row = exp.loc[exp.metric == "total variable CM / user (Rs)"]
    a, b, c = st.columns(3)
    if not order_row.empty:
        a.metric("Night orders / user", f"{order_row.iloc[0]['free']:.3f}", f"+{order_row.iloc[0]['diff']:.3f} vs control")
    if not margin_row.empty:
        b.metric("Variable CM / user", f"Rs {margin_row.iloc[0]['free']:.2f}", f"Rs {margin_row.iloc[0]['diff']:.2f} vs control")
    conv = exp.loc[exp.metric == "night conversion"]
    if not conv.empty:
        c.metric("Night conversion", f"{100*conv.iloc[0]['free']:.1f}%", f"{100*conv.iloc[0]['diff']:+.2f} pp vs control")
    st.markdown("#### The full readout")
    st.dataframe(exp.round(4), use_container_width=True, hide_index=True, height=360)
    nov = pd.read_csv("outputs/novelty.csv")
    nov["week"] = nov.metric.str.extract(r"(\d+)").astype(int) - 8
    nov = nov.sort_values("week")
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=nov.week, y=nov.hi, mode="lines", line=dict(width=0), showlegend=False, hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=nov.week, y=nov.lo, mode="lines", line=dict(width=0), fill="tonexty", fillcolor="rgba(255,121,108,.18)", name="95% confidence interval", hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=nov.week, y=nov["diff"], mode="lines+markers", line=dict(color=CORAL, width=3), marker=dict(size=7), name="Extra orders / user"))
    fig.add_hline(y=0, line_dash="dash", line_color=MUTED)
    fig.update_layout(title="Free-delivery lift fades across the launch weeks", xaxis_title="Week since study start", yaxis_title="Difference in night orders per assigned user")
    st.plotly_chart(chart_style(fig, 360), use_container_width=True, config={"displayModeBar": False})

with t3:
    st.markdown("<div class='section-kicker'>Plan the next four weeks</div><h2>Demand outlook and decision scenarios</h2>", unsafe_allow_html=True)
    st.markdown("<div class='note-card'>The forecast extends the observed policy and day-of-week pattern. It does not model holidays, a pricing change or a store closure.</div>", unsafe_allow_html=True)
    forecast = pd.read_csv("outputs/forecast_daily.csv", index_col=0, parse_dates=True).rename_axis("Date").reset_index().melt(id_vars="Date", var_name="City", value_name="Forecast orders")
    fig = px.line(forecast, x="Date", y="Forecast orders", color="City", markers=False, color_discrete_sequence=[CYAN, CORAL, GOLD, GREEN])
    fig.update_traces(line_width=2.5, hovertemplate="%{x|%a, %d %b}<br>%{y:.0f} orders<extra>%{fullData.name}</extra>")
    fig.update_layout(title="Night orders per day · forecast by city")
    st.plotly_chart(chart_style(fig, 400), use_container_width=True, config={"displayModeBar": False})
    st.markdown("#### Eight-week contribution scenarios")
    scenarios = pd.read_csv("outputs/scenarios.csv")
    scenarios["night_cm_lakh"] = scenarios.night_cm / 100000
    bar = px.bar(scenarios, x="night_cm_lakh", y="scenario", orientation="h", color="night_cm_lakh", color_continuous_scale=[CORAL, "#5a4050", GREEN], color_continuous_midpoint=0, text="night_cm_lakh")
    bar.update_traces(texttemplate="Rs %{x:.2f} lakh", textposition="outside", cliponaxis=False)
    bar.update_layout(title="Contribution after store cost · before refunds", coloraxis_showscale=False, xaxis_title="Contribution (Rs lakh)", yaxis_title="", yaxis=dict(categoryorder="total ascending"))
    st.plotly_chart(chart_style(bar, 330), use_container_width=True, config={"displayModeBar": False})
    st.dataframe(scenarios.drop(columns="night_cm_lakh"), use_container_width=True, hide_index=True)

with t4:
    st.markdown("<div class='section-kicker'>A careful analyst, on call</div><h2>Ask the data</h2>", unsafe_allow_html=True)
    st.markdown("<div class='note-card'>Ask a question about cleaned, delivered orders. The answer includes the SQL used, so you can inspect the logic.</div>", unsafe_allow_html=True)
    provider = st.selectbox("AI model", ["Gemini Flash · free tier", "Claude Sonnet · Anthropic"])
    secret_name = "GEMINI_API_KEY" if provider.startswith("Gemini") else "ANTHROPIC_API_KEY"
    try:
        key = st.secrets.get(secret_name)
    except (FileNotFoundError, KeyError):
        key = None
    provider_label = "Google AI Studio" if provider.startswith("Gemini") else "Anthropic"
    key = key or st.text_input(f"{provider_label} API key", type="password", help="Used for this request only; add it to Streamlit secrets when deploying.")
    if provider.startswith("Gemini"):
        st.caption("Gemini’s free tier has usage limits. Google’s free-tier terms may use submitted content to improve its services.")
    q = st.text_input("Question", "Which city has the weakest night contribution per order?")
    if st.button("Ask Night Owl", type="primary"):
        try:
            if not key:
                st.error(f"Add a {provider_label} API key in Streamlit Secrets or the password field above.")
                st.stop()
            schema = ", ".join(f"{c} {t}" for c, t in o.dtypes.astype(str).items())
            system_prompt = f"Return only one DuckDB SELECT, no markdown. Table orders({schema}). Delivered, cleaned orders; times IST; night=is_night; launch=since_launch; cm=contribution margin in Rs; refund_gmv=refunded value. Never use external files or functions."
            if provider.startswith("Gemini"):
                from google import genai
                from google.genai import types
                with genai.Client(api_key=key) as client:
                    response = client.models.generate_content(
                        model="gemini-3.8-flash",
                        contents=f"{system_prompt}\n\nQuestion: {q}",
                        config=types.GenerateContentConfig(max_output_tokens=1200),
                    )
                sql = (response.text or "").replace("```sql", "").replace("```", "").strip()
            else:
                import anthropic
                response = anthropic.Anthropic(api_key=key).messages.create(
                    model="claude-sonnet-5", max_tokens=1200,
                    system=system_prompt,
                    messages=[{"role": "user", "content": q}],
                )
                sql = "".join(b.text for b in response.content if b.type == "text").replace("```sql", "").replace("```", "").strip()
            con = duckdb.connect(config={"enable_external_access": False})
            con.register("orders", o)
            statements = con.extract_statements(sql)
            if len(statements) != 1 or statements[0].type != duckdb.StatementType.SELECT:
                st.error("I could not safely turn that into a read-only query. Try asking about orders, cities, margin, timing or refunds.")
            else:
                st.code(sql, language="sql")
                st.dataframe(con.execute(sql).df(), use_container_width=True, hide_index=True)
        except Exception as exc:
            st.error(f"The question could not be answered: {exc}")
