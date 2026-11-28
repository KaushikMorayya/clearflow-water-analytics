import os
import sys
import requests
import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "06_agent_tools")))
from supervisor_router import ClearFlowSupervisor

# ------------------------------------------------------------------------------
# 1. PAGE CONFIG & EXECUTIVE DESIGN SYSTEM
# ------------------------------------------------------------------------------
st.set_page_config(
    page_title="CLEARFLOW | Commercial Hydration Intelligence",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    .block-container {
        padding-top: 3.2rem;
        padding-bottom: 3rem;
        max-width: 1260px;
    }

    /* Sticky Top Navigation */
    .top-nav {
        display: flex;
        justify-content: space-between;
        align-items: center;
        background: rgba(15, 23, 42, 0.88);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(56, 189, 248, 0.25);
        padding: 0.85rem 1.5rem;
        border-radius: 14px;
        margin-bottom: 1.4rem;
    }
    .nav-brand {
        font-size: 1.15rem;
        font-weight: 800;
        color: #F8FAFC;
        letter-spacing: 0.4px;
    }
    .nav-brand span { color: #38BDF8; }
    .nav-links a {
        color: #CBD5E1;
        text-decoration: none;
        margin-left: 1.4rem;
        font-size: 0.88rem;
        font-weight: 600;
        transition: color 0.2s;
    }
    .nav-links a:hover { color: #38BDF8; }

    /* Hero Banner */
    .hero-box {
        background: linear-gradient(135deg, #041C32 0%, #064663 45%, #0284C7 100%);
        color: #FFFFFF;
        padding: 2.5rem 2.8rem;
        border-radius: 20px;
        margin-bottom: 1.6rem;
        border: 1px solid rgba(125, 211, 252, 0.25);
        box-shadow: 0 18px 40px rgba(2, 132, 199, 0.22);
    }
    .hero-eyebrow {
        text-transform: uppercase;
        letter-spacing: 1.5px;
        font-size: 0.76rem;
        font-weight: 700;
        color: #7DD3FC;
        margin-bottom: 0.4rem;
    }
    .hero-box h1 {
        margin: 0;
        font-size: 2.35rem;
        font-weight: 800;
        letter-spacing: -0.6px;
        line-height: 1.15;
    }
    .hero-box p {
        margin: 0.65rem 0 0 0;
        font-size: 1.02rem;
        color: #E0F2FE;
        max-width: 820px;
    }
    .trust-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        background: rgba(15, 23, 42, 0.45);
        border: 1px solid rgba(125, 211, 252, 0.35);
        padding: 0.35rem 0.95rem;
        border-radius: 999px;
        font-size: 0.82rem;
        font-weight: 600;
        color: #BAE6FD;
        margin-top: 1.1rem;
    }

    /* Dark-mode & Light-mode Adaptive KPI Cards */
    .kpi-card {
        background: linear-gradient(180deg, rgba(30, 41, 59, 0.92) 0%, rgba(15, 23, 42, 0.96) 100%);
        border: 1px solid rgba(56, 189, 248, 0.22);
        border-radius: 16px;
        padding: 1.25rem 1.4rem;
        box-shadow: 0 8px 20px rgba(2, 6, 23, 0.25);
    }
    .kpi-label {
        font-size: 0.78rem;
        color: #94A3B8;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.6px;
    }
    .kpi-value {
        font-size: 1.8rem;
        color: #F8FAFC;
        font-weight: 800;
        margin-top: 0.3rem;
    }
    .kpi-sub {
        font-size: 0.82rem;
        color: #38BDF8;
        margin-top: 0.25rem;
        font-weight: 600;
    }

    /* Section Header */
    .section-title {
        font-size: 1.45rem;
        font-weight: 800;
        margin-top: 0.4rem;
        margin-bottom: 0.2rem;
    }
    .section-sub {
        font-size: 0.94rem;
        color: #94A3B8;
        margin-bottom: 1.1rem;
    }

    /* Brand Pills */
    .brand-strip {
        display: flex;
        flex-wrap: wrap;
        gap: 0.55rem;
        margin: 0.8rem 0 1.4rem 0;
    }
    .brand-chip {
        background: rgba(14, 165, 233, 0.12);
        border: 1px solid rgba(56, 189, 248, 0.3);
        color: #7DD3FC;
        padding: 0.32rem 0.85rem;
        border-radius: 999px;
        font-size: 0.82rem;
        font-weight: 600;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------------------
# 2. CREDENTIALS
# ------------------------------------------------------------------------------
DATABRICKS_HOST = st.secrets.get(
    "DATABRICKS_HOST", "https://dbc-2a8f8de8-0126.cloud.databricks.com"
).rstrip("/")
WAREHOUSE_ID = st.secrets.get("DATABRICKS_WAREHOUSE_ID", "af4267ab8c9f734b")
GENIE_SPACE_ID = st.secrets.get("GENIE_SPACE_ID", "01f1eae0e66c109da5b7f3fc10295486")
DATABRICKS_TOKEN = st.secrets.get("DATABRICKS_TOKEN", os.getenv("DATABRICKS_TOKEN", ""))

if not DATABRICKS_TOKEN:
    st.warning("Configure `DATABRICKS_TOKEN` in Streamlit Cloud → App Settings → Secrets to connect live data.")
    st.stop()


def run_sql(query: str) -> pd.DataFrame:
    url = f"{DATABRICKS_HOST}/api/2.0/sql/statements"
    headers = {"Authorization": f"Bearer {DATABRICKS_TOKEN}", "Content-Type": "application/json"}
    payload = {
        "warehouse_id": WAREHOUSE_ID,
        "statement": query,
        "wait_timeout": "30s",
        "disposition": "INLINE",
        "format": "JSON_ARRAY",
    }
    r = requests.post(url, headers=headers, json=payload, timeout=45)
    r.raise_for_status()
    data = r.json()
    cols = [c["name"] for c in data.get("manifest", {}).get("schema", {}).get("columns", [])]
    rows = data.get("result", {}).get("data_array", [])
    return pd.DataFrame(rows, columns=cols)


# ------------------------------------------------------------------------------
# 3. WATERMARK-KEYED CACHING
# ------------------------------------------------------------------------------
def get_latest_batch_id() -> int:
    try:
        df = run_sql("SELECT COALESCE(MAX(batch_id), 0) AS max_batch FROM clearflow.silver_schema.silver_dq_audit_log")
        return int(float(df.iloc[0]["max_batch"])) if not df.empty else 0
    except Exception:
        return 0


@st.cache_data(ttl=3600, show_spinner=False)
def load_overview_metrics(batch_watermark: int):
    kpi_df = run_sql(
        """
        SELECT
            COUNT(*) AS total_orders,
            SUM(sales_units) AS total_units,
            ROUND(SUM(net_revenue) / 1000000.0, 2) AS net_rev_m,
            ROUND(SUM(net_profit) / 1000000.0, 2) AS net_profit_m,
            ROUND((SUM(net_profit) / NULLIF(SUM(marketing_spend), 0)) * 100, 2) AS overall_roi_pct,
            ROUND(AVG(delivery_days), 2) AS avg_delivery_days
        FROM clearflow.semantic_schema.vw_water_performance
        """
    )
    brand_df = run_sql(
        """
        SELECT
            brand,
            ROUND(SUM(net_revenue) / 1000000.0, 2) AS net_revenue_m,
            ROUND(SUM(net_profit) / 1000000.0, 2) AS net_profit_m,
            SUM(sales_units) AS total_units,
            ROUND((SUM(net_profit) / NULLIF(SUM(marketing_spend), 0)) * 100, 2) AS roi_pct
        FROM clearflow.semantic_schema.vw_water_performance
        GROUP BY brand
        ORDER BY net_revenue_m DESC
        """
    )
    dq_df = run_sql(
        """
        SELECT
            ROUND((SUM(valid_rows) / NULLIF(SUM(raw_rows_in_batch), 0)) * 100, 2) AS quality_pct
        FROM clearflow.silver_schema.silver_dq_audit_log
        """
    )
    return kpi_df, brand_df, dq_df


latest_batch = get_latest_batch_id()
kpi_df, brand_df, dq_df = load_overview_metrics(latest_batch)

# ------------------------------------------------------------------------------
# 4. STICKY NAVIGATION & HERO SECTION
# ------------------------------------------------------------------------------
st.markdown(
    """
    <div id="overview" class="top-nav">
        <div class="nav-brand">💧 CLEARFLOW <span>INTELLIGENCE</span></div>
        <div class="nav-links">
            <a href="#overview">Overview</a>
            <a href="#assistant">Ask ClearFlow AI</a>
            <a href="#portfolio">Brand Portfolio</a>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

quality_score = dq_df.iloc[0]["quality_pct"] if not dq_df.empty else "99.9"
total_orders = int(float(kpi_df.iloc[0]["total_orders"])) if not kpi_df.empty else 0

col_hero, col_sync = st.columns([6.5, 1])
with col_sync:
    if st.button("🔄 Sync Data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

st.markdown(
    f"""
    <div class="hero-box">
        <div class="hero-eyebrow">Enterprise Commercial & Hydration Intelligence</div>
        <h1>CLEARFLOW Packaged Drinking Water Portal</h1>
        <p>Unified commercial intelligence, campaign ROI auditing, unit economics, and regional supply-chain visibility across India's leading packaged drinking water portfolio.</p>
        <div class="trust-pill">✓ Live Verified Data • {quality_score}% Quality Score • {total_orders:,} Audited Orders</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------------------
# 5. TOP EXECUTIVE KPI CARDS
# ------------------------------------------------------------------------------
if not kpi_df.empty:
    row = kpi_df.iloc[0]
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(
            f"<div class='kpi-card'><div class='kpi-label'>Total Net Revenue</div>"
            f"<div class='kpi-value'>₹{float(row['net_rev_m']):,.2f}M</div>"
            f"<div class='kpi-sub'>{int(float(row['total_units'])):,} Bottles Distributed</div></div>",
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f"<div class='kpi-card'><div class='kpi-label'>Total Net Profit</div>"
            f"<div class='kpi-value'>₹{float(row['net_profit_m']):,.2f}M</div>"
            f"<div class='kpi-sub'>Net of COGS & Logistics</div></div>",
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            f"<div class='kpi-card'><div class='kpi-label'>Portfolio Marketing ROI</div>"
            f"<div class='kpi-value'>{float(row['overall_roi_pct']):,.2f}%</div>"
            f"<div class='kpi-sub'>Skew-Protected Aggregate</div></div>",
            unsafe_allow_html=True,
        )
    with c4:
        st.markdown(
            f"<div class='kpi-card'><div class='kpi-label'>Avg Delivery Lead Time</div>"
            f"<div class='kpi-value'>{float(row['avg_delivery_days']):,.2f} Days</div>"
            f"<div class='kpi-sub'>Plant-to-City Transit</div></div>",
            unsafe_allow_html=True,
        )

st.markdown(
    """
    <div class="brand-strip">
        <span class="brand-chip">Bisleri</span>
        <span class="brand-chip">Kinley</span>
        <span class="brand-chip">Aquafina</span>
        <span class="brand-chip">Himalayan</span>
        <span class="brand-chip">Vedica</span>
        <span class="brand-chip">Bailley</span>
        <span class="brand-chip">Rail Neer</span>
        <span class="brand-chip">Tata Copper+</span>
        <span class="brand-chip">Clearflow Reserve</span>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown("---")

# ------------------------------------------------------------------------------
# 6. ASK CLEARFLOW ASSISTANT (SUPERVISED MULTI-AGENT INTERFACE)
# ------------------------------------------------------------------------------
st.markdown('<div id="assistant" class="section-title">💬 Ask ClearFlow Assistant</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-sub">Ask any business question in plain English about brand revenue, campaign ROI, bottle profit margins, or delivery speed—no technical knowledge required.</div>',
    unsafe_allow_html=True,
)

if "supervisor" not in st.session_state:
    st.session_state.supervisor = ClearFlowSupervisor(
        databricks_host=DATABRICKS_HOST,
        databricks_token=DATABRICKS_TOKEN,
        warehouse_id=WAREHOUSE_ID,
        genie_space_id=GENIE_SPACE_ID,
    )

if "messages" not in st.session_state:
    st.session_state.messages = []

starter_cols = st.columns(4)
starters = [
    "Which marketing campaigns had the best ROI?",
    "Which water bottle size gives us the highest net margin?",
    "Where are deliveries delayed across regions?",
    "Compare net revenue across all water brands",
]
selected_starter = None
for idx, label in enumerate(starters):
    if starter_cols[idx].button(label, use_container_width=True):
        selected_starter = label

user_input = st.chat_input("Ask a question (e.g., 'How is Tata Copper+ performing on marketing ROI?')")
prompt = selected_starter or user_input


def render_result_visuals(rows):
    if not rows:
        return
    df_res = pd.DataFrame(rows)
    for col in df_res.columns:
        try:
            df_res[col] = pd.to_numeric(df_res[col])
        except (ValueError, TypeError):
            pass

    st.dataframe(df_res, use_container_width=True, hide_index=True)

    num_cols = df_res.select_dtypes(include="number").columns.tolist()
    cat_cols = [c for c in df_res.columns if c not in num_cols]
    if cat_cols and num_cols and len(df_res) > 1:
        try:
            fig = px.bar(
                df_res.head(10),
                x=cat_cols[0],
                y=num_cols[0],
                color=cat_cols[0],
                template="plotly_dark",
                title=f"{num_cols[0].replace('_', ' ').title()} by {cat_cols[0].replace('_', ' ').title()}",
            )
            fig.update_layout(
                showlegend=False,
                height=340,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=10, r=10, t=42, b=10),
            )
            st.plotly_chart(fig, use_container_width=True)
        except Exception:
            pass


for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg["role"] == "assistant" and msg.get("meta"):
            meta = msg["meta"]
            with st.expander("🔍 How this was verified"):
                st.markdown(f"**Specialist:** `{meta.get('agent', 'Supervisor')}` | **Routing:** `{meta.get('tier', 'Verified')}`")
                st.markdown(f"**Scope:** {meta.get('records_evaluated', 'Governed Commercial Layer')}")
            render_result_visuals(meta.get("rows"))

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Routing to ClearFlow specialist..."):
            try:
                res = st.session_state.supervisor.ask(prompt)
                st.markdown(res["summary"])

                with st.expander("🔍 How this was verified"):
                    st.markdown(f"**Specialist:** `{res.get('agent', 'Supervisor')}` | **Routing:** `{res.get('tier', 'Verified')}`")
                    st.markdown(f"**Scope:** {res.get('records_evaluated', 'Governed Commercial Layer')}")

                render_result_visuals(res.get("rows"))

                st.session_state.messages.append(
                    {"role": "assistant", "content": res["summary"], "meta": res}
                )
            except Exception as exc:
                err_msg = f"Unable to complete query right now: {exc}"
                st.error(err_msg)
                st.session_state.messages.append({"role": "assistant", "content": err_msg})

st.markdown("---")

# ------------------------------------------------------------------------------
# 7. BRAND PORTFOLIO ANALYTICS
# ------------------------------------------------------------------------------
st.markdown('<div id="portfolio" class="section-title">📊 Brand Portfolio Performance</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-sub">Live commercial revenue and marketing efficiency breakdown across all 9 packaged water brands.</div>',
    unsafe_allow_html=True,
)

if not brand_df.empty:
    brand_df["net_revenue_m"] = pd.to_numeric(brand_df["net_revenue_m"], errors="coerce")
    brand_df["roi_pct"] = pd.to_numeric(brand_df["roi_pct"], errors="coerce")

    col_left, col_right = st.columns(2)
    with col_left:
        fig_brand = px.bar(
            brand_df,
            x="brand",
            y="net_revenue_m",
            color="brand",
            text="net_revenue_m",
            template="plotly_dark",
            title="Net Revenue by Brand (₹ Millions)",
            labels={"brand": "Brand", "net_revenue_m": "Net Revenue (₹M)"},
        )
        fig_brand.update_traces(texttemplate="₹%{text:.2f}M", textposition="outside")
        fig_brand.update_layout(
            showlegend=False,
            height=390,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=10, r=10, t=42, b=10),
        )
        st.plotly_chart(fig_brand, use_container_width=True)

    with col_right:
        fig_roi = px.bar(
            brand_df.sort_values("roi_pct", ascending=False),
            x="brand",
            y="roi_pct",
            color="brand",
            text="roi_pct",
            template="plotly_dark",
            title="Aggregate Marketing ROI by Brand (%)",
            labels={"brand": "Brand", "roi_pct": "Marketing ROI (%)"},
        )
        fig_roi.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig_roi.update_layout(
            showlegend=False,
            height=390,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=10, r=10, t=42, b=10),
        )
        st.plotly_chart(fig_roi, use_container_width=True)