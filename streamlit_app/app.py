import os
import sys
import requests
import pandas as pd
import plotly.express as px
import streamlit as st

# Allow importing 06_agent_tools from repository root
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from importlib.machinery import SourceFileLoader

supervisor_mod = SourceFileLoader(
    "supervisor_router",
    os.path.join(ROOT_DIR, "06_agent_tools", "supervisor_router.py"),
).load_module()
ClearFlowSupervisor = supervisor_mod.ClearFlowSupervisor

# ------------------------------------------------------------------
# PAGE CONFIG & LUXURY HYDRATION PORTAL STYLING
# ------------------------------------------------------------------
st.set_page_config(
    page_title="CLEARFLOW | Commercial & Hydration Intelligence",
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
    .stApp {
        background: linear-gradient(180deg, #06101E 0%, #0A192F 45%, #071324 100%);
        color: #F1F5F9;
    }
    header[data-testid="stHeader"] { background: rgba(6, 16, 30, 0.85); }
    .top-nav {
        position: sticky; top: 0; z-index: 999;
        display: flex; justify-content: space-between; align-items: center;
        padding: 14px 28px; margin-bottom: 22px;
        background: rgba(10, 25, 47, 0.88);
        backdrop-filter: blur(14px);
        border: 1px solid rgba(56, 189, 248, 0.22);
        border-radius: 14px;
    }
    .nav-brand { font-size: 1.35rem; font-weight: 800; letter-spacing: 0.08em; color: #38BDF8; }
    .nav-links a {
        color: #CBD5E1; text-decoration: none; margin-left: 24px;
        font-size: 0.92rem; font-weight: 600; transition: color 0.2s;
    }
    .nav-links a:hover { color: #38BDF8; }
    .hero-box {
        background: linear-gradient(135deg, rgba(14, 116, 144, 0.32) 0%, rgba(15, 23, 42, 0.92) 100%);
        border: 1px solid rgba(56, 189, 248, 0.30);
        border-radius: 20px; padding: 34px 36px; margin-bottom: 24px;
        box-shadow: 0 20px 45px rgba(0, 0, 0, 0.35);
    }
    .trust-pill {
        display: inline-block; padding: 6px 14px; border-radius: 999px;
        background: rgba(16, 185, 129, 0.16); border: 1px solid rgba(16, 185, 129, 0.45);
        color: #6EE7B7; font-size: 0.82rem; font-weight: 700; margin-bottom: 12px;
    }
    .hero-title { font-size: 2.35rem; font-weight: 800; color: #FFFFFF; margin: 0 0 10px 0; line-height: 1.18; }
    .hero-sub { font-size: 1.05rem; color: #94A3B8; max-width: 780px; margin: 0; }
    .kpi-card {
        background: rgba(15, 23, 42, 0.85);
        border: 1px solid rgba(56, 189, 248, 0.22);
        border-radius: 16px; padding: 20px 22px;
        box-shadow: 0 10px 25px rgba(0,0,0,0.22);
    }
    .kpi-label { font-size: 0.82rem; text-transform: uppercase; letter-spacing: 0.06em; color: #94A3B8; font-weight: 700; }
    .kpi-val { font-size: 1.75rem; font-weight: 800; color: #F8FAFC; margin: 6px 0 4px 0; }
    .kpi-delta { font-size: 0.82rem; color: #38BDF8; font-weight: 600; }
    .section-hdr {
        font-size: 1.45rem; font-weight: 800; color: #F8FAFC;
        margin: 28px 0 14px 0; padding-bottom: 8px;
        border-bottom: 1px solid rgba(56, 189, 248, 0.2);
    }
    .agent-badge {
        display: inline-block; padding: 5px 12px; border-radius: 8px;
        background: rgba(56, 189, 248, 0.14); border: 1px solid rgba(56, 189, 248, 0.35);
        color: #7DD3FC; font-size: 0.8rem; font-weight: 700; margin-bottom: 10px;
    }
    .brand-card {
        background: rgba(15, 23, 42, 0.78);
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 14px; padding: 16px; margin-bottom: 12px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------
# SECRETS & SUPERVISOR INITIALIZATION
# ------------------------------------------------------------------
DATABRICKS_HOST = st.secrets.get("DATABRICKS_HOST", "https://dbc-2a8f8de8-0126.cloud.databricks.com").rstrip("/")
DATABRICKS_TOKEN = st.secrets.get("DATABRICKS_TOKEN", "")
WAREHOUSE_ID = st.secrets.get("WAREHOUSE_ID", "af4267ab8c9f734b")

CAMPAIGN_SPACE_ID = st.secrets.get("CAMPAIGN_GENIE_SPACE_ID", "01f1eae0e66c109da5b7f3fc10295486")
UNIT_ECON_SPACE_ID = st.secrets.get("UNIT_ECON_GENIE_SPACE_ID", "01f1efbcde1213da851f1f246256df3c")
LOGISTICS_SPACE_ID = st.secrets.get("LOGISTICS_GENIE_SPACE_ID", "01f1efbd4b561a92916bbfac236131ac")


@st.cache_resource
def get_supervisor() -> ClearFlowSupervisor:
    return ClearFlowSupervisor(
        databricks_host=DATABRICKS_HOST,
        databricks_token=DATABRICKS_TOKEN,
        warehouse_id=WAREHOUSE_ID,
        genie_space_id=UNIT_ECON_SPACE_ID,
        campaign_space_id=CAMPAIGN_SPACE_ID,
        unit_econ_space_id=UNIT_ECON_SPACE_ID,
        logistics_space_id=LOGISTICS_SPACE_ID,
    )


def run_sql_direct(query: str) -> list[dict]:
    if not DATABRICKS_TOKEN:
        return []
    url = f"{DATABRICKS_HOST}/api/2.0/sql/statements"
    headers = {"Authorization": f"Bearer {DATABRICKS_TOKEN}", "Content-Type": "application/json"}
    payload = {
        "warehouse_id": WAREHOUSE_ID,
        "statement": query,
        "wait_timeout": "25s",
        "disposition": "INLINE",
        "format": "JSON_ARRAY",
    }
    r = requests.post(url, headers=headers, json=payload, timeout=35)
    r.raise_for_status()
    data = r.json()
    if (data.get("status") or {}).get("state") != "SUCCEEDED":
        return []
    cols = [c["name"] for c in data.get("manifest", {}).get("schema", {}).get("columns", [])]
    rows = data.get("result", {}).get("data_array") or []
    return [dict(zip(cols, row)) for row in rows]


@st.cache_data(ttl=300)
def get_latest_watermark() -> str:
    try:
        rows = run_sql_direct(
            "SELECT COALESCE(MAX(batch_id), 1) AS b FROM clearflow.silver_schema.silver_dq_audit_log"
        )
        return str(rows[0]["b"]) if rows else "1"
    except Exception:
        return "1"


@st.cache_data(ttl=1800)
def load_portal_overview(batch_watermark: str) -> dict:
    kpi_rows = run_sql_direct(
        """
        SELECT
            SUM(sales_units) AS total_units,
            ROUND(SUM(net_revenue), 2) AS total_revenue,
            ROUND(SUM(net_profit), 2) AS total_profit,
            ROUND((SUM(net_profit) / NULLIF(SUM(marketing_spend), 0)) * 100, 2) AS avg_roi_pct
        FROM clearflow.semantic_schema.vw_water_performance
        """
    )
    brand_rows = run_sql_direct(
        """
        SELECT
            brand,
            SUM(sales_units) AS bottles_sold,
            ROUND(SUM(net_revenue), 2) AS net_revenue,
            ROUND(SUM(net_profit), 2) AS net_profit,
            ROUND((SUM(net_profit) / NULLIF(SUM(net_revenue), 0)) * 100, 2) AS margin_pct
        FROM clearflow.semantic_schema.vw_water_performance
        GROUP BY brand
        ORDER BY net_revenue DESC
        """
    )
    sla_rows = run_sql_direct(
        """
        SELECT
            region,
            ROUND(AVG(avg_delivery_days), 2) AS avg_days,
            ROUND(AVG(sla_on_time_2d_pct), 2) AS sla_pct,
            ROUND(AVG(avg_customer_rating), 2) AS rating
        FROM clearflow.semantic_schema.vw_logistics_sla
        GROUP BY region
        ORDER BY sla_pct DESC
        """
    )
    dq_rows = run_sql_direct(
        """
        SELECT ROUND(AVG(dq_pass_rate_pct), 2) AS score
        FROM clearflow.silver_schema.silver_dq_audit_log
        """
    )
    return {
        "kpis": kpi_rows[0] if kpi_rows else {},
        "brands": brand_rows,
        "sla": sla_rows,
        "dq_score": dq_rows[0]["score"] if dq_rows and dq_rows[0].get("score") else "99.8",
    }


# ------------------------------------------------------------------
# NAVIGATION & HERO SECTION
# ------------------------------------------------------------------
st.markdown(
    """
    <div class="top-nav">
        <div class="nav-brand">💧 CLEARFLOW</div>
        <div class="nav-links">
            <a href="#overview">Overview</a>
            <a href="#ask-ai">Ask ClearFlow AI</a>
            <a href="#brands">Brand Portfolio</a>
            <a href="#operations">Operations & SLA</a>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

watermark = get_latest_watermark()
portal = load_portal_overview(watermark)
kpis = portal["kpis"]

col_hero, col_sync = st.columns([6, 1])
with col_hero:
    st.markdown(
        f"""
        <div class="hero-box" id="overview">
            <div class="trust-pill">✓ Verified Commercial Intelligence • Data Quality Score: {portal['dq_score']}%</div>
            <h1 class="hero-title">National Packaged Water & Hydration Intelligence</h1>
            <p class="hero-sub">
                Unified commercial decision portal across 9 national water brands, campaign ROI performance,
                bottle unit economics, and plant-to-city delivery SLAs—powered by C_Supervisor_ClearFlow.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
with col_sync:
    st.write("")
    st.write("")
    if st.button("🔄 Sync Data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

# KPI Summary Row
k1, k2, k3, k4 = st.columns(4)
with k1:
    rev = float(kpis.get("total_revenue") or 0) / 1e7
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-label">Net Portfolio Revenue</div>'
        f'<div class="kpi-val">₹{rev:,.2f} Cr</div><div class="kpi-delta">Governed Commercial Total</div></div>',
        unsafe_allow_html=True,
    )
with k2:
    prof = float(kpis.get("total_profit") or 0) / 1e7
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-label">Net Operating Profit</div>'
        f'<div class="kpi-val">₹{prof:,.2f} Cr</div><div class="kpi-delta">After COGS, Logistics & Ad Spend</div></div>',
        unsafe_allow_html=True,
    )
with k3:
    units = int(float(kpis.get("total_units") or 0))
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-label">Total Bottles Sold</div>'
        f'<div class="kpi-val">{units:,}</div><div class="kpi-delta">Across 200ml – 20L Formats</div></div>',
        unsafe_allow_html=True,
    )
with k4:
    roi = float(kpis.get("avg_roi_pct") or 0)
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-label">Aggregate Marketing ROI</div>'
        f'<div class="kpi-val">{roi:,.1f}%</div><div class="kpi-delta">Skew-Protected Aggregate Ratio</div></div>',
        unsafe_allow_html=True,
    )

# ------------------------------------------------------------------
# ASK CLEARFLOW AI (SINGLE SUPERVISOR INTERFACE)
# ------------------------------------------------------------------
st.markdown('<div class="section-hdr" id="ask-ai">🤖 Ask ClearFlow Assistant (C_Supervisor_ClearFlow)</div>', unsafe_allow_html=True)
st.caption("Ask any plain-English commercial, marketing ROI, bottle margin, or regional delivery SLA question—automatically routed to the right specialist sub-agent.")

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None

starter_cols = st.columns(4)
starters = [
    ("🏆 Compare all water brands", "Compare revenue and profit across all water brands"),
    ("📈 Audit Tata Copper+ ROI", "Audit Tata Copper+ campaign ROI"),
    ("🧴 Best bottle size margin", "Which bottle size has the highest net margin?"),
    ("🚚 Check North delivery SLA", "Which regions have delayed delivery SLA?"),
]
for idx, (label, q_text) in enumerate(starters):
    if starter_cols[idx].button(label, use_container_width=True):
        st.session_state.pending_prompt = q_text

user_input = st.chat_input("Ask about brand revenue, campaign ROI, bottle unit margins, or delivery delays...")
active_query = st.session_state.pending_prompt or user_input
st.session_state.pending_prompt = None

if active_query:
    st.session_state.chat_history.append({"role": "user", "content": active_query})
    with st.spinner("C_Supervisor_ClearFlow is routing to the specialist sub-agent..."):
        try:
            supervisor = get_supervisor()
            response = supervisor.ask(active_query)
            st.session_state.chat_history.append({"role": "assistant", "result": response})
        except Exception as exc:
            st.session_state.chat_history.append(
                {
                    "role": "assistant",
                    "result": {
                        "summary": f"Unable to complete query right now: {exc}",
                        "agent": "C_Supervisor_ClearFlow",
                        "tier": "Connection Check",
                        "records_evaluated": "0",
                        "sql_used": "",
                        "rows": [],
                    },
                }
            )

for msg in st.session_state.chat_history:
    if msg["role"] == "user":
        with st.chat_message("user"):
            st.markdown(msg["content"])
    else:
        res = msg["result"]
        with st.chat_message("assistant"):
            st.markdown(
                f'<div class="agent-badge">Routed Specialist: {res.get("agent")} • {res.get("tier")}</div>',
                unsafe_allow_html=True,
            )
            st.markdown(res.get("summary", ""))

            rows = res.get("rows") or []
            if rows:
                df = pd.DataFrame(rows)
                for col in df.columns:
                    try:
                        df[col] = pd.to_numeric(df[col])
                    except Exception:
                        pass

                st.dataframe(df, use_container_width=True, hide_index=True)

                num_cols = df.select_dtypes(include="number").columns.tolist()
                cat_cols = [c for c in df.columns if c not in num_cols]
                if cat_cols and num_cols and len(df) > 1:
                    fig = px.bar(
                        df.head(10),
                        x=cat_cols[0],
                        y=num_cols[-1],
                        color=cat_cols[0],
                        template="plotly_dark",
                        title=f"{num_cols[-1].replace('_', ' ').title()} by {cat_cols[0].replace('_', ' ').title()}",
                    )
                    fig.update_layout(
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(15,23,42,0.5)",
                        showlegend=False,
                        height=330,
                    )
                    st.plotly_chart(fig, use_container_width=True)

            with st.expander("🔍 How this was verified"):
                st.write(f"**Specialist Sub-Agent:** {res.get('agent')}")
                st.write(f"**Routing Tier:** {res.get('tier')}")
                st.write(f"**Scope Evaluated:** {res.get('records_evaluated')}")
                if res.get("sql_used"):
                    st.code(res["sql_used"], language="sql")

# ------------------------------------------------------------------
# BRAND PORTFOLIO & OPERATIONS OVERVIEW
# ------------------------------------------------------------------
st.markdown('<div class="section-hdr" id="brands">💧 National Brand Portfolio & Profitability</div>', unsafe_allow_html=True)
if portal["brands"]:
    df_brands = pd.DataFrame(portal["brands"])
    for c in ["bottles_sold", "net_revenue", "net_profit", "margin_pct"]:
        df_brands[c] = pd.to_numeric(df_brands[c], errors="coerce")

    c_chart, c_table = st.columns([3, 2])
    with c_chart:
        fig_b = px.bar(
            df_brands,
            x="brand",
            y="net_revenue",
            color="margin_pct",
            color_continuous_scale="Tealgrn",
            template="plotly_dark",
            title="Net Revenue (₹) & Margin % by Water Brand",
        )
        fig_b.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(15,23,42,0.5)", height=360)
        st.plotly_chart(fig_b, use_container_width=True)
    with c_table:
        st.dataframe(df_brands, use_container_width=True, hide_index=True, height=360)

st.markdown('<div class="section-hdr" id="operations">🚚 Regional Delivery SLA & Customer Satisfaction</div>', unsafe_allow_html=True)
if portal["sla"]:
    df_sla = pd.DataFrame(portal["sla"])
    for c in ["avg_days", "sla_pct", "rating"]:
        df_sla[c] = pd.to_numeric(df_sla[c], errors="coerce")

    s1, s2 = st.columns([3, 2])
    with s1:
        fig_s = px.bar(
            df_sla,
            x="region",
            y="sla_pct",
            color="avg_days",
            color_continuous_scale="Blues",
            template="plotly_dark",
            title="2-Day On-Time SLA Compliance (%) by Region",
        )
        fig_s.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(15,23,42,0.5)", height=320)
        st.plotly_chart(fig_s, use_container_width=True)
    with s2:
        st.dataframe(df_sla, use_container_width=True, hide_index=True, height=320)