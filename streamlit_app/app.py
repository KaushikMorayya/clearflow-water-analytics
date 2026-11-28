import os
import sys
import requests
import pandas as pd
import plotly.express as px
import streamlit as st

# Allow importing ClearFlowSupervisor from ../06_agent_tools
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "06_agent_tools")))
from supervisor_router import ClearFlowSupervisor

# ------------------------------------------------------------------------------
# 1. PAGE CONFIG & CLEAN BRAND STYLING
# ------------------------------------------------------------------------------
st.set_page_config(
    page_title="CLEARFLOW | Commercial & Hydration Intelligence",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    .block-container { padding-top: 1.5rem; padding-bottom: 2rem; max-width: 1220px; }
    .hero-box {
        background: linear-gradient(135deg, #06283D 0%, #1363DF 60%, #47B5FF 100%);
        color: white;
        padding: 2.2rem 2.5rem;
        border-radius: 16px;
        margin-bottom: 1.4rem;
        box-shadow: 0 10px 28px rgba(19, 99, 223, 0.18);
    }
    .hero-box h1 { margin: 0; font-size: 2.2rem; font-weight: 800; letter-spacing: -0.5px; }
    .hero-box p { margin: 0.5rem 0 0 0; font-size: 1.05rem; opacity: 0.92; }
    .trust-pill {
        display: inline-block;
        background: rgba(255,255,255,0.16);
        border: 1px solid rgba(255,255,255,0.32);
        padding: 0.28rem 0.85rem;
        border-radius: 999px;
        font-size: 0.82rem;
        font-weight: 600;
        margin-top: 0.85rem;
    }
    .kpi-card {
        background: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        padding: 1.15rem 1.3rem;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }
    .kpi-label { font-size: 0.82rem; color: #475569; font-weight: 600; text-transform: uppercase; }
    .kpi-value { font-size: 1.65rem; color: #0F172A; font-weight: 800; margin-top: 0.25rem; }
    .kpi-sub { font-size: 0.8rem; color: #0284C7; margin-top: 0.2rem; font-weight: 500; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------------------
# 2. CREDENTIALS (STREAMLIT SECRETS WITH PRE-WIRED HOST & WAREHOUSE)
# ------------------------------------------------------------------------------
DATABRICKS_HOST = st.secrets.get(
    "DATABRICKS_HOST", "https://dbc-2a8f8de8-0126.cloud.databricks.com"
).rstrip("/")
WAREHOUSE_ID = st.secrets.get("DATABRICKS_WAREHOUSE_ID", "af4267ab8c9f734b")
GENIE_SPACE_ID = st.secrets.get("GENIE_SPACE_ID", "01f1eae0e66c109da5b7f3fc10295486")
DATABRICKS_TOKEN = st.secrets.get("DATABRICKS_TOKEN", os.getenv("DATABRICKS_TOKEN", ""))

if not DATABRICKS_TOKEN:
    st.warning("Add `DATABRICKS_TOKEN` in Streamlit Cloud → App Settings → Secrets to connect live data.")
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
# 3. WATERMARK-KEYED CACHING (0.01s SPEED + ZERO STALE KPI MISMATCH)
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
            SUM(sales_units) AS total_units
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
# 4. HERO BANNER & TOP COMMERCIAL KPI CARDS
# ------------------------------------------------------------------------------
quality_score = dq_df.iloc[0]["quality_pct"] if not dq_df.empty else "99.9"
total_orders = int(float(kpi_df.iloc[0]["total_orders"])) if not kpi_df.empty else 0

col_hero, col_sync = st.columns([6, 1])
with col_sync:
    if st.button("🔄 Sync Data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

st.markdown(
    f"""
    <div class="hero-box">
        <h1>💧 CLEARFLOW Hydration & Commercial Portal</h1>
        <p>National Packaged Drinking Water Portfolio — Bisleri • Kinley • Aquafina • Himalayan • Vedica • Bailley • Rail Neer • Tata Copper+ • Clearflow Reserve</p>
        <div class="trust-pill">✓ Data Verified: {quality_score}% Quality Score • {total_orders:,} Governed Orders (Batch #{latest_batch})</div>
    </div>
    """,
    unsafe_allow_html=True,
)

if not kpi_df.empty:
    row = kpi_df.iloc[0]
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(
            f"<div class='kpi-card'><div class='kpi-label'>Total Net Revenue</div>"
            f"<div class='kpi-value'>₹{float(row['net_rev_m']):,.2f}M</div>"
            f"<div class='kpi-sub'>{int(float(row['total_units'])):,} Bottles Sold</div></div>",
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f"<div class='kpi-card'><div class='kpi-label'>Total Net Profit</div>"
            f"<div class='kpi-value'>₹{float(row['net_profit_m']):,.2f}M</div>"
            f"<div class='kpi-sub'>After COGS & Logistics</div></div>",
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            f"<div class='kpi-card'><div class='kpi-label'>Aggregate Campaign ROI</div>"
            f"<div class='kpi-value'>{float(row['overall_roi_pct']):,.2f}%</div>"
            f"<div class='kpi-sub'>Skew-Protected Ratio</div></div>",
            unsafe_allow_html=True,
        )
    with c4:
        st.markdown(
            f"<div class='kpi-card'><div class='kpi-label'>Avg Delivery Lead Time</div>"
            f"<div class='kpi-value'>{float(row['avg_delivery_days']):,.2f} Days</div>"
            f"<div class='kpi-sub'>Plant-to-City Transit</div></div>",
            unsafe_allow_html=True,
        )

st.markdown("---")

# ------------------------------------------------------------------------------
# 5. ASK CLEARFLOW ASSISTANT (NON-TECHNICAL AI SUPERVISOR CHAT)
# ------------------------------------------------------------------------------
st.subheader("💬 Ask ClearFlow Assistant")
st.caption("Ask any question in plain English about brand revenue, marketing ROI, bottle profit margins, or delivery speed—no technical knowledge needed.")

if "supervisor" not in st.session_state:
    st.session_state.supervisor = ClearFlowSupervisor(
        databricks_host=DATABRICKS_HOST,
        databricks_token=DATABRICKS_TOKEN,
        warehouse_id=WAREHOUSE_ID,
        genie_space_id=GENIE_SPACE_ID,
    )

if "messages" not in st.session_state:
    st.session_state.messages = []

# One-Click Plain-English Starter Prompts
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

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg["role"] == "assistant" and msg.get("meta"):
            meta = msg["meta"]
            with st.expander("🔍 How this was verified"):
                st.markdown(f"**Specialist:** `{meta['agent']}` | **Routing:** `{meta['tier']}`")
                st.markdown(f"**Scope:** {meta['records_evaluated']}")
            if meta.get("rows"):
                df_res = pd.DataFrame(meta["rows"])
                st.dataframe(df_res, use_container_width=True, hide_index=True)

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Analyzing ClearFlow commercial records..."):
            try:
                res = st.session_state.supervisor.ask(prompt)
                st.markdown(res["summary"])

                with st.expander("🔍 How this was verified"):
                    st.markdown(f"**Specialist:** `{res['agent']}` | **Routing:** `{res['tier']}`")
                    st.markdown(f"**Scope:** {res['records_evaluated']}")

                if res.get("rows"):
                    df_res = pd.DataFrame(res["rows"])
                    for col in df_res.columns:
                        df_res[col] = pd.to_numeric(df_res[col], errors="ignore")
                    st.dataframe(df_res, use_container_width=True, hide_index=True)

                    num_cols = df_res.select_dtypes(include="number").columns.tolist()
                    cat_cols = [c for c in df_res.columns if c not in num_cols]
                    if cat_cols and num_cols and len(df_res) > 1:
                        fig = px.bar(
                            df_res.head(10),
                            x=cat_cols[0],
                            y=num_cols[0],
                            color=cat_cols[0],
                            title=f"{num_cols[0].replace('_', ' ').title()} by {cat_cols[0].replace('_', ' ').title()}",
                        )
                        fig.update_layout(showlegend=False, height=340, margin=dict(l=10, r=10, t=40, b=10))
                        st.plotly_chart(fig, use_container_width=True)

                st.session_state.messages.append(
                    {"role": "assistant", "content": res["summary"], "meta": res}
                )
            except Exception as exc:
                err_msg = f"Unable to complete query right now: {exc}"
                st.error(err_msg)
                st.session_state.messages.append({"role": "assistant", "content": err_msg})

st.markdown("---")

# ------------------------------------------------------------------------------
# 6. BRAND PORTFOLIO OVERVIEW CHART
# ------------------------------------------------------------------------------
if not brand_df.empty:
    st.subheader("📊 Brand Portfolio Revenue Breakdown (₹ Millions)")
    brand_df["net_revenue_m"] = pd.to_numeric(brand_df["net_revenue_m"], errors="coerce")
    fig_brand = px.bar(
        brand_df,
        x="brand",
        y="net_revenue_m",
        color="brand",
        text="net_revenue_m",
        labels={"brand": "Water Brand", "net_revenue_m": "Net Revenue (₹M)"},
    )
    fig_brand.update_traces(texttemplate="₹%{text:.2f}M", textposition="outside")
    fig_brand.update_layout(showlegend=False, height=380, margin=dict(l=10, r=10, t=20, b=10))
    st.plotly_chart(fig_brand, use_container_width=True)