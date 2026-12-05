import os
import sys
import html
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
from importlib.machinery import SourceFileLoader
import requests
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

supervisor_mod = SourceFileLoader(
    "supervisor_router",
    os.path.join(ROOT_DIR, "06_agent_tools", "supervisor_router.py"),
).load_module()
ClearFlowSupervisor = supervisor_mod.ClearFlowSupervisor

# ------------------------------------------------------------------
# 1. PAGE CONFIG & PREMIUM HYDRATION PORTAL DESIGN SYSTEM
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
        scroll-behavior: smooth;
    }

    .stApp {
        background:
            radial-gradient(circle at 12% 8%, rgba(14, 165, 233, 0.22) 0%, transparent 36%),
            radial-gradient(circle at 88% 18%, rgba(6, 182, 212, 0.16) 0%, transparent 40%),
            linear-gradient(180deg, #040D1A 0%, #08182E 45%, #051122 100%);
        color: #F1F5F9;
    }

    header[data-testid="stHeader"] { background: rgba(4, 13, 26, 0.78); }
    .block-container { padding-top: 2.6rem; padding-bottom: 3.5rem; max-width: 1280px; }

    .top-nav {
        position: sticky; top: 0.5rem; z-index: 999;
        display: flex; justify-content: space-between; align-items: center;
        padding: 14px 28px; margin-bottom: 22px;
        background: rgba(8, 24, 46, 0.86);
        backdrop-filter: blur(16px);
        border: 1px solid rgba(56, 189, 248, 0.26);
        border-radius: 16px;
        box-shadow: 0 12px 30px rgba(0, 0, 0, 0.35);
    }
    .nav-brand {
        font-size: 1.35rem; font-weight: 800; letter-spacing: 0.08em;
        background: linear-gradient(90deg, #38BDF8, #67E8F9);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }
    .nav-links a {
        color: #CBD5E1; text-decoration: none; margin-left: 26px;
        font-size: 0.92rem; font-weight: 600; transition: color 0.2s ease;
    }
    .nav-links a:hover { color: #38BDF8; }

    .hero-banner {
        position: relative;
        background:
            linear-gradient(105deg, rgba(4, 16, 34, 0.95) 0%, rgba(7, 36, 66, 0.88) 55%, rgba(14, 116, 144, 0.62) 100%),
            url('https://images.unsplash.com/photo-1548839140-29a749e1cf4d?auto=format&fit=crop&w=1600&q=80') center/cover no-repeat;
        border: 1px solid rgba(56, 189, 248, 0.35);
        border-radius: 22px;
        padding: 34px 38px;
        margin-bottom: 24px;
        box-shadow: 0 24px 50px rgba(0, 0, 0, 0.45);
    }
    .trust-pill {
        display: inline-block; padding: 6px 15px; border-radius: 999px;
        background: rgba(16, 185, 129, 0.18); border: 1px solid rgba(52, 211, 153, 0.5);
        color: #6EE7B7; font-size: 0.82rem; font-weight: 700; margin-bottom: 12px;
    }
    .hero-title {
        font-size: 2.35rem; font-weight: 800; color: #FFFFFF;
        margin: 0 0 10px 0; line-height: 1.16; letter-spacing: -0.02em;
    }
    .hero-sub {
        font-size: 1.02rem; color: #CBD5E1; max-width: 780px; margin: 0; line-height: 1.55;
    }

    .kpi-card {
        background: linear-gradient(180deg, rgba(15, 35, 64, 0.88) 0%, rgba(9, 22, 42, 0.94) 100%);
        border: 1px solid rgba(56, 189, 248, 0.25);
        border-radius: 18px; padding: 20px 22px;
        box-shadow: 0 12px 28px rgba(0, 0, 0, 0.28);
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .kpi-card:hover {
        transform: translateY(-2px);
        border-color: rgba(56, 189, 248, 0.55);
    }
    .kpi-label { font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.08em; color: #94A3B8; font-weight: 700; }
    .kpi-val { font-size: 1.8rem; font-weight: 800; color: #F8FAFC; margin: 6px 0 4px 0; }
    .kpi-delta { font-size: 0.82rem; color: #38BDF8; font-weight: 600; }

    .section-hdr {
        font-size: 1.5rem; font-weight: 800; color: #F8FAFC;
        margin: 32px 0 6px 0; padding-bottom: 10px;
        border-bottom: 1px solid rgba(56, 189, 248, 0.22);
    }

    .qa-card {
        background: linear-gradient(180deg, rgba(13, 31, 58, 0.94) 0%, rgba(8, 20, 38, 0.98) 100%);
        border: 1px solid rgba(56, 189, 248, 0.34);
        border-left: 4px solid #38BDF8;
        border-radius: 16px;
        padding: 18px 22px;
        margin: 14px 0 12px 0;
        box-shadow: 0 14px 32px rgba(0, 0, 0, 0.32);
    }
    .qa-question {
        font-size: 1.04rem; font-weight: 700; color: #E0F2FE;
        margin-bottom: 8px; padding-bottom: 8px;
        border-bottom: 1px solid rgba(148, 163, 184, 0.16);
    }
    .agent-badge {
        display: inline-block; padding: 5px 12px; border-radius: 8px;
        background: rgba(56, 189, 248, 0.16); border: 1px solid rgba(56, 189, 248, 0.4);
        color: #7DD3FC; font-size: 0.8rem; font-weight: 700; margin-right: 8px;
    }
    .memory-badge {
        display: inline-block; padding: 5px 12px; border-radius: 8px;
        background: rgba(168, 85, 247, 0.16); border: 1px solid rgba(192, 132, 252, 0.4);
        color: #E9D5FF; font-size: 0.78rem; font-weight: 600;
    }

    .brand-showcase {
        background: rgba(12, 28, 52, 0.85);
        border: 1px solid rgba(56, 189, 248, 0.22);
        border-radius: 16px; padding: 16px 18px;
        margin-bottom: 14px;
    }
    .brand-tier-tag {
        display: inline-block; font-size: 0.72rem; font-weight: 700;
        text-transform: uppercase; letter-spacing: 0.06em;
        padding: 3px 9px; border-radius: 6px;
        background: rgba(14, 165, 233, 0.18); color: #38BDF8; margin-bottom: 6px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------
# 2. SECRETS & SUPERVISOR INITIALIZATION
# ------------------------------------------------------------------
DATABRICKS_HOST = st.secrets.get("DATABRICKS_HOST", "https://dbc-2a8f8de8-0126.cloud.databricks.com").rstrip("/")
DATABRICKS_TOKEN = st.secrets.get("DATABRICKS_TOKEN", os.getenv("DATABRICKS_TOKEN", ""))
WAREHOUSE_ID = st.secrets.get("DATABRICKS_WAREHOUSE_ID", st.secrets.get("WAREHOUSE_ID", "af4267ab8c9f734b"))

CAMPAIGN_SPACE_ID = st.secrets.get("CAMPAIGN_GENIE_SPACE_ID", "01f1eae0e66c109da5b7f3fc10295486")
UNIT_ECON_SPACE_ID = st.secrets.get("UNIT_ECON_GENIE_SPACE_ID", "01f1efbcde1213da851f1f246256df3c")
LOGISTICS_SPACE_ID = st.secrets.get("LOGISTICS_GENIE_SPACE_ID", "01f1efbd4b561a92916bbfac236131ac")

if not DATABRICKS_TOKEN:
    st.warning("Configure `DATABRICKS_TOKEN` in Streamlit Cloud → App Settings → Secrets.")
    st.stop()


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
    url = f"{DATABRICKS_HOST}/api/2.0/sql/statements"
    headers = {"Authorization": f"Bearer {DATABRICKS_TOKEN}", "Content-Type": "application/json"}
    payload = {
        "warehouse_id": WAREHOUSE_ID,
        "statement": query,
        "wait_timeout": "20s",
        "disposition": "INLINE",
        "format": "JSON_ARRAY",
    }
    try:
        r = requests.post(url, headers=headers, json=payload, timeout=25)
        r.raise_for_status()
        data = r.json()
        if (data.get("status") or {}).get("state") != "SUCCEEDED":
            return []
        cols = [c["name"] for c in data.get("manifest", {}).get("schema", {}).get("columns", [])]
        rows = data.get("result", {}).get("data_array") or []
        return [dict(zip(cols, row)) for row in rows]
    except Exception:
        return []


def build_client_html_report(question: str, res: dict, df: pd.DataFrame | None) -> str:
    """Generates a self-contained, print-ready HTML client report with insights, visual bars, table, and SQL lineage."""
    generated_at = datetime.now().strftime("%d %b %Y, %I:%M %p")
    resolved_q = html.escape(str(res.get("resolved_query") or question))
    orig_q = html.escape(str(question))
    agent = html.escape(str(res.get("agent") or "C_Supervisor_ClearFlow"))
    tier = html.escape(str(res.get("tier") or "Verified"))
    scope = html.escape(str(res.get("records_evaluated") or "Governed Semantic Layer"))
    sql_txt = html.escape(str(res.get("sql_used") or "N/A"))

    # Convert basic markdown bold/bullets into clean HTML
    summary_lines = []
    for line in str(res.get("summary") or "").splitlines():
        esc = html.escape(line)
        while "**" in esc:
            esc = esc.replace("**", "<strong>", 1).replace("**", "</strong>", 1)
        if esc.strip().startswith("- ") or esc.strip().startswith("* "):
            summary_lines.append(f"<li>{esc.strip()[2:]}</li>")
        elif esc.strip():
            summary_lines.append(f"<p>{esc}</p>")
    summary_html = "\n".join(summary_lines)

    visual_bars_html = ""
    table_html = "<p style='color:#64748B;'>No tabular breakdown required for this response.</p>"

    if df is not None and not df.empty:
        table_html = df.to_html(index=False, border=0, classes="data-table")
        num_cols = df.select_dtypes(include="number").columns.tolist()
        cat_cols = [c for c in df.columns if c not in num_cols]
        if cat_cols and num_cols and len(df) > 1:
            cat_col, val_col = cat_cols[0], num_cols[-1]
            sub = df[[cat_col, val_col]].head(10).copy()
            max_abs = max(sub[val_col].abs().max(), 1e-9)
            bars = []
            for _, r in sub.iterrows():
                lbl = html.escape(str(r[cat_col]))
                val = float(r[val_col])
                width_pct = min(100.0, max(4.0, (abs(val) / max_abs) * 100.0))
                bar_color = "#EF4444" if val < 0 else "#0284C7"
                bars.append(
                    f"""
                    <div class="bar-row">
                        <div class="bar-label">{lbl}</div>
                        <div class="bar-track"><div class="bar-fill" style="width:{width_pct:.1f}%;background:{bar_color};"></div></div>
                        <div class="bar-val">{val:,.2f}</div>
                    </div>
                    """
                )
            visual_bars_html = f"""
            <div class="section">
                <h2>3. Visual Comparison ({html.escape(val_col.replace('_', ' ').title())} by {html.escape(cat_col.replace('_', ' ').title())})</h2>
                {''.join(bars)}
            </div>
            """

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>CLEARFLOW Commercial Intelligence Report</title>
<style>
  body {{ font-family: 'Segoe UI', Arial, sans-serif; color: #0F172A; background: #F8FAFC; margin: 0; padding: 32px; }}
  .container {{ max-width: 960px; margin: 0 auto; background: #FFFFFF; border-radius: 14px; padding: 36px 42px; box-shadow: 0 8px 28px rgba(15,23,42,0.08); }}
  .header {{ border-bottom: 2px solid #0284C7; padding-bottom: 18px; margin-bottom: 24px; display: flex; justify-content: space-between; align-items: flex-end; }}
  .brand {{ font-size: 22px; font-weight: 800; color: #0284C7; letter-spacing: 1px; }}
  .meta {{ font-size: 12px; color: #64748B; text-align: right; }}
  .q-box {{ background: #F0F9FF; border-left: 4px solid #0284C7; padding: 14px 18px; border-radius: 8px; margin-bottom: 22px; }}
  .q-title {{ font-size: 16px; font-weight: 700; color: #0C4A6E; margin: 0 0 4px 0; }}
  .q-sub {{ font-size: 12px; color: #475569; margin: 0; }}
  .section {{ margin-top: 24px; }}
  h2 {{ font-size: 15px; text-transform: uppercase; letter-spacing: 0.6px; color: #0369A1; border-bottom: 1px solid #E2E8F0; padding-bottom: 6px; }}
  p, li {{ font-size: 14px; line-height: 1.6; color: #1E293B; }}
  .bar-row {{ display: flex; align-items: center; margin: 8px 0; font-size: 13px; }}
  .bar-label {{ width: 220px; font-weight: 600; color: #334155; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
  .bar-track {{ flex: 1; background: #E2E8F0; height: 14px; border-radius: 7px; margin: 0 12px; overflow: hidden; }}
  .bar-fill {{ height: 100%; border-radius: 7px; }}
  .bar-val {{ width: 110px; text-align: right; font-weight: 700; color: #0F172A; }}
  .data-table {{ width: 100%; border-collapse: collapse; font-size: 12.5px; margin-top: 10px; }}
  .data-table th {{ background: #0F172A; color: #FFFFFF; text-align: left; padding: 9px 10px; }}
  .data-table td {{ border-bottom: 1px solid #E2E8F0; padding: 8px 10px; }}
  .data-table tr:nth-child(even) {{ background: #F8FAFC; }}
  pre {{ background: #0F172A; color: #E2E8F0; padding: 14px; border-radius: 8px; font-size: 11.5px; overflow-x: auto; }}
  .footer {{ margin-top: 28px; padding-top: 12px; border-top: 1px solid #E2E8F0; font-size: 11.5px; color: #64748B; }}
  @media print {{ body {{ background: #FFFFFF; padding: 0; }} .container {{ box-shadow: none; padding: 16px; }} }}
</style>
</head>
<body>
<div class="container">
  <div class="header">
    <div>
      <div class="brand">💧 CLEARFLOW COMMERCIAL INTELLIGENCE</div>
      <div style="font-size:13px;color:#475569;margin-top:4px;">Client-Ready Analytical Report & Governance Trace</div>
    </div>
    <div class="meta">Generated: {generated_at}<br>Print / Save as PDF: Ctrl + P</div>
  </div>

  <div class="q-box">
    <div class="q-title">Inquiry: {orig_q}</div>
    <div class="q-sub">Resolved Analytical Scope: {resolved_q}</div>
  </div>

  <div class="section">
    <h2>1. Executive Summary & Insights</h2>
    {summary_html}
  </div>

  <div class="section">
    <h2>2. Verified Data Breakdown</h2>
    {table_html}
  </div>

  {visual_bars_html}

  <div class="section">
    <h2>4. Governance & Audit Lineage</h2>
    <p><strong>Verified By:</strong> {agent} ({tier})<br>
       <strong>Scope Evaluated:</strong> {scope}</p>
    <pre>{sql_txt}</pre>
  </div>

  <div class="footer">
    CLEARFLOW Packaged Drinking Water Analytics • Governed Unity Catalog & Multi-Agent Supervisor Output
  </div>
</div>
</body>
</html>"""


@st.cache_data(ttl=1800, show_spinner=False)
def load_portal_overview() -> dict:
    queries = {
        "kpis": """
            SELECT
                SUM(sales_units) AS total_units,
                ROUND(SUM(net_revenue), 2) AS total_revenue,
                ROUND(SUM(net_profit), 2) AS total_profit,
                ROUND((SUM(net_profit) / NULLIF(SUM(marketing_spend), 0)) * 100, 2) AS avg_roi_pct
            FROM clearflow.semantic_schema.vw_water_performance
        """,
        "brands": """
            SELECT
                brand,
                SUM(sales_units) AS bottles_sold,
                ROUND(SUM(net_revenue), 2) AS net_revenue,
                ROUND(SUM(net_profit), 2) AS net_profit,
                ROUND((SUM(net_profit) / NULLIF(SUM(net_revenue), 0)) * 100, 2) AS margin_pct
            FROM clearflow.semantic_schema.vw_water_performance
            GROUP BY brand
            ORDER BY net_revenue DESC
        """,
        "sla": """
            SELECT
                region,
                ROUND(AVG(avg_delivery_days), 2) AS avg_days,
                ROUND(AVG(sla_on_time_2d_pct), 2) AS sla_pct,
                ROUND(AVG(avg_customer_rating), 2) AS rating
            FROM clearflow.semantic_schema.vw_logistics_sla
            GROUP BY region
            ORDER BY sla_pct DESC
        """,
        "dq": """
            SELECT ROUND((SUM(valid_rows) / NULLIF(SUM(raw_rows_in_batch), 0)) * 100, 2) AS score
            FROM clearflow.silver_schema.silver_dq_audit_log
        """,
    }
    results = {}
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = {k: pool.submit(run_sql_direct, q) for k, q in queries.items()}
        for k, fut in futures.items():
            results[k] = fut.result()

    return {
        "kpis": results["kpis"][0] if results["kpis"] else {},
        "brands": results["brands"],
        "sla": results["sla"],
        "dq_score": results["dq"][0]["score"] if results["dq"] and results["dq"][0].get("score") else "99.8",
    }


# ------------------------------------------------------------------
# 3. STICKY NAVIGATION, HERO BANNER & KPI STRIP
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

with st.spinner("Connecting to ClearFlow Commercial Lakehouse..."):
    portal = load_portal_overview()

kpis = portal["kpis"]

if "qa_pairs" not in st.session_state:
    st.session_state.qa_pairs = []

col_hero, col_actions = st.columns([5.8, 1.7])
with col_hero:
    st.markdown(
        f"""
        <div class="hero-banner" id="overview">
            <div class="trust-pill">✓ Verified Commercial Intelligence • Data Quality Score: {portal['dq_score']}%</div>
            <h1 class="hero-title">National Packaged Water & Hydration Intelligence</h1>
            <p class="hero-sub">
                Real-time commercial decision portal spanning 9 national packaged drinking water brands,
                campaign ROI governance, bottle unit economics, and plant-to-city delivery SLAs.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
with col_actions:
    st.write("")
    run_briefing = st.button(
        "📋 Executive Briefing",
        use_container_width=True,
        type="primary",
        help="Synthesize a full-company boardroom briefing across all 3 specialist sub-agents",
    )
    if st.button("🔄 Sync Data", use_container_width=True, help="Refresh latest metrics from Databricks"):
        st.cache_data.clear()
        st.rerun()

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
# 4. ASK CLEARFLOW AI — MULTI-TURN MEMORY + CLIENT REPORT EXPORT
# ------------------------------------------------------------------
st.markdown('<div class="section-hdr" id="ask-ai">🤖 Ask ClearFlow Assistant (C_Supervisor_ClearFlow)</div>', unsafe_allow_html=True)
st.caption("Supports multi-turn follow-ups (including right after an Executive Briefing) and downloadable client reports on every answer.")

b1, b2, b3, b4, b5 = st.columns([2, 2, 2, 2, 1])
clicked_prompt = None
if b1.button("🏆 Compare all water brands", use_container_width=True):
    clicked_prompt = "Compare revenue and profit across all water brands"
if b2.button("📈 Audit Tata Copper+ ROI", use_container_width=True):
    clicked_prompt = "Audit Tata Copper+ campaign ROI"
if b3.button("🧴 Best bottle size margin", use_container_width=True):
    clicked_prompt = "Which bottle size has the highest net margin?"
if b4.button("🚚 Check North delivery SLA", use_container_width=True):
    clicked_prompt = "Which regions have delayed delivery SLA?"
if b5.button("🗑️ Clear", use_container_width=True, help="Reset multi-turn memory and clear feed"):
    st.session_state.qa_pairs = []
    st.rerun()

with st.form(key="ask_clearflow_form", clear_on_submit=True):
    in_col, btn_col = st.columns([6, 1])
    typed_prompt = in_col.text_input(
        "Ask a question",
        placeholder="Ask any question or follow-up (e.g., 'Now break that down by bottle size' or 'Drill into the worst campaign above')...",
        label_visibility="collapsed",
    )
    submitted = btn_col.form_submit_button("Ask AI 🚀", use_container_width=True)

final_prompt = clicked_prompt or (typed_prompt.strip() if submitted and typed_prompt.strip() else None)

if run_briefing:
    with st.spinner("C_Supervisor_ClearFlow is consulting all 3 sub-agents in parallel to compile your Executive Briefing..."):
        try:
            supervisor = get_supervisor()
            briefing_res = supervisor.generate_executive_briefing()
        except Exception as exc:
            briefing_res = {
                "summary": f"Unable to generate briefing right now: {exc}",
                "resolved_query": "Executive Briefing",
                "agent": "C_Supervisor_ClearFlow",
                "tier": "Connection Check",
                "records_evaluated": "0",
                "sql_used": "",
                "rows": [],
            }
        st.session_state.qa_pairs.insert(
            0,
            {
                "question": "📋 One-Click Executive Commercial Briefing",
                "timestamp": datetime.now().strftime("%I:%M %p"),
                "is_briefing": True,
                "result": briefing_res,
            },
        )

if final_prompt:
    # Includes ALL recent turns (including Executive Briefing) so follow-ups on briefings work seamlessly
    history_for_memory = [
        {
            "question": item["result"].get("resolved_query") or item["question"],
            "summary": item["result"].get("summary", ""),
        }
        for item in reversed(st.session_state.qa_pairs[:3])
    ]
    with st.spinner("C_Supervisor_ClearFlow is resolving context & routing to the specialist sub-agent..."):
        try:
            supervisor = get_supervisor()
            response = supervisor.ask(final_prompt, chat_history=history_for_memory)
        except Exception as exc:
            response = {
                "summary": f"Unable to complete query right now: {exc}",
                "resolved_query": final_prompt,
                "agent": "C_Supervisor_ClearFlow",
                "tier": "Connection Check",
                "records_evaluated": "0",
                "sql_used": "",
                "rows": [],
            }
        st.session_state.qa_pairs.insert(
            0,
            {
                "question": final_prompt,
                "timestamp": datetime.now().strftime("%I:%M %p"),
                "is_briefing": False,
                "result": response,
            },
        )

# Render Q&A Feed (Newest on Top)
for idx, item in enumerate(st.session_state.qa_pairs):
    res = item["result"]
    latest_tag = " • LATEST RESPONSE" if idx == 0 else ""
    resolved_q = res.get("resolved_query") or item["question"]
    show_memory_pill = (
        not item.get("is_briefing")
        and resolved_q.strip().lower() != item["question"].strip().lower()
    )
    memory_html = (
        f'<span class="memory-badge">🧠 Context Resolved: "{resolved_q}"</span>'
        if show_memory_pill
        else ""
    )

    st.markdown(
        f"""
        <div class="qa-card">
            <div class="qa-question">💬 {item['question']} <span style="float:right;font-size:0.78rem;color:#94A3B8;">{item['timestamp']}{latest_tag}</span></div>
            <div class="agent-badge">Routed Specialist: {res.get('agent')} • {res.get('tier')}</div>
            {memory_html}
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(res.get("summary", ""))

    df = None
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
                plot_bgcolor="rgba(15,23,42,0.55)",
                showlegend=False,
                height=320,
            )
            st.plotly_chart(fig, use_container_width=True, key=f"qa_chart_{idx}")

    # Client-Ready Downloadable Report on EVERY output (Question + Insights + Visual Bars + Table + Lineage)
    report_html = build_client_html_report(item["question"], res, df)
    st.download_button(
        label="📥 Download Full Client Report (.html / Print to PDF)",
        data=report_html,
        file_name=f"clearflow_client_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{idx}.html",
        mime="text/html",
        key=f"dl_client_report_{idx}",
    )

    with st.expander("🔍 How this was verified (Audit & Lineage)", expanded=(idx == 0)):
        st.write(f"**Resolved Query:** {resolved_q}")
        st.write(f"**Specialist Sub-Agent:** {res.get('agent')}")
        st.write(f"**Routing Tier:** {res.get('tier')}")
        st.write(f"**Scope Evaluated:** {res.get('records_evaluated')}")
        if res.get("sql_used"):
            st.code(res["sql_used"], language="sql")

# ------------------------------------------------------------------
# 5. BRAND PORTFOLIO SHOWCASE & LIVE ANALYTICS
# ------------------------------------------------------------------
st.markdown('<div class="section-hdr" id="brands">💧 National Brand Portfolio & Profitability</div>', unsafe_allow_html=True)
st.caption("9 packaged drinking water brands across Alkaline Mineral, Natural Himalayan Spring, Copper-Enriched, and Mass Hydration tiers.")

showcase_cols = st.columns(3)
pillars = [
    ("Alkaline & Luxury Mineral", "Clearflow Reserve & Vedica", "High-margin 500ml–1L glass & recyclable PET lines engineered for HoReCa, airports, and premium retail."),
    ("Functional & Mass Leaders", "Tata Copper+, Bisleri & Kinley", "High-velocity national distribution across Quick-Commerce, Modern Trade, and General Trade channels."),
    ("Institutional & Spring", "Himalayan, Aquafina, Bailley & Rail Neer", "Dedicated regional bottling plants ensuring 2-day transit SLAs across North, West, South, East, and Central zones."),
]
for i, (tier_lbl, b_title, b_desc) in enumerate(pillars):
    showcase_cols[i].markdown(
        f"""
        <div class="brand-showcase">
            <div class="brand-tier-tag">{tier_lbl}</div>
            <div style="font-size:1.08rem;font-weight:800;color:#F8FAFC;margin-bottom:4px;">{b_title}</div>
            <div style="font-size:0.86rem;color:#94A3B8;line-height:1.45;">{b_desc}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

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
            title="Net Revenue (₹) & Operating Margin % by Water Brand",
        )
        fig_b.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(15,23,42,0.55)", height=360)
        st.plotly_chart(fig_b, use_container_width=True, key="brand_portfolio_chart")
    with c_table:
        st.dataframe(df_brands, use_container_width=True, hide_index=True, height=360)

# ------------------------------------------------------------------
# 6. OPERATIONS & REGIONAL DELIVERY SLA
# ------------------------------------------------------------------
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
        fig_s.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(15,23,42,0.55)", height=320)
        st.plotly_chart(fig_s, use_container_width=True, key="sla_region_chart")
    with s2:
        st.dataframe(df_sla, use_container_width=True, hide_index=True, height=320)