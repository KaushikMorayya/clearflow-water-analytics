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
import streamlit.components.v1 as components

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

supervisor_mod = SourceFileLoader(
    "supervisor_router",
    os.path.join(ROOT_DIR, "06_agent_tools", "supervisor_router.py"),
).load_module()
ClearFlowSupervisor = supervisor_mod.ClearFlowSupervisor

# ------------------------------------------------------------------
# 1. PAGE CONFIG & ENTERPRISE CORPORATE PORTAL DESIGN SYSTEM
# ------------------------------------------------------------------
st.set_page_config(
    page_title="CLEARFLOW | Packaged Drinking Water & Hydration Intelligence",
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

    /* Hide Streamlit Default Top Chrome & Footer for True Website Look */
    #MainMenu, footer, header[data-testid="stHeader"] {
        visibility: hidden;
        height: 0;
    }

    .stApp {
        background:
            radial-gradient(circle at 10% 5%, rgba(14, 165, 233, 0.20) 0%, transparent 38%),
            radial-gradient(circle at 90% 15%, rgba(6, 182, 212, 0.14) 0%, transparent 42%),
            linear-gradient(180deg, #030B17 0%, #07162B 45%, #040E1D 100%);
        color: #F1F5F9;
    }

    .block-container {
        padding-top: 1.1rem;
        padding-bottom: 3rem;
        max-width: 1280px;
    }

    /* Sticky Corporate Top Navigation Bar */
    .top-nav {
        position: sticky;
        top: 0.5rem;
        z-index: 999;
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 14px 28px;
        margin-bottom: 18px;
        background: rgba(6, 20, 40, 0.90);
        backdrop-filter: blur(18px);
        border: 1px solid rgba(56, 189, 248, 0.28);
        border-radius: 16px;
        box-shadow: 0 12px 32px rgba(0, 0, 0, 0.42);
    }
    .nav-brand {
        display: flex;
        align-items: center;
        gap: 10px;
        font-size: 1.38rem;
        font-weight: 800;
        letter-spacing: 0.08em;
        background: linear-gradient(90deg, #38BDF8, #67E8F9);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .nav-sub-tag {
        font-size: 0.72rem;
        color: #94A3B8;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        font-weight: 700;
        -webkit-text-fill-color: #94A3B8;
    }
    .nav-links {
        display: flex;
        align-items: center;
        gap: 24px;
    }
    .nav-links a {
        color: #CBD5E1;
        text-decoration: none;
        font-size: 0.92rem;
        font-weight: 600;
        transition: color 0.2s ease;
    }
    .nav-links a:hover {
        color: #38BDF8;
    }
    .nav-cta {
        background: linear-gradient(135deg, #0284C7 0%, #06B6D4 100%);
        color: #FFFFFF !important;
        padding: 8px 18px;
        border-radius: 999px;
        font-weight: 700 !important;
        box-shadow: 0 4px 14px rgba(6, 182, 212, 0.35);
    }

    /* Section Headings */
    .section-eyebrow {
        font-size: 0.78rem;
        font-weight: 800;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        color: #38BDF8;
        margin-top: 38px;
        margin-bottom: 4px;
    }
    .section-hdr {
        font-size: 1.75rem;
        font-weight: 800;
        color: #F8FAFC;
        margin: 0 0 8px 0;
        padding-bottom: 12px;
        border-bottom: 1px solid rgba(56, 189, 248, 0.22);
    }

    /* About Section & Quality Cards */
    .about-card {
        background: linear-gradient(145deg, rgba(11, 28, 52, 0.90) 0%, rgba(6, 17, 34, 0.95) 100%);
        border: 1px solid rgba(56, 189, 248, 0.24);
        border-radius: 20px;
        padding: 28px 32px;
        box-shadow: 0 16px 36px rgba(0, 0, 0, 0.30);
        height: 100%;
    }
    .cert-card {
        background: rgba(12, 30, 56, 0.85);
        border: 1px solid rgba(56, 189, 248, 0.22);
        border-radius: 16px;
        padding: 18px 20px;
        text-align: left;
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .cert-card:hover {
        transform: translateY(-2px);
        border-color: rgba(56, 189, 248, 0.55);
    }
    .cert-icon { font-size: 1.55rem; margin-bottom: 8px; }
    .cert-title { font-size: 0.98rem; font-weight: 800; color: #F8FAFC; margin-bottom: 4px; }
    .cert-desc { font-size: 0.82rem; color: #94A3B8; line-height: 1.45; }

    /* Brand Showcase Cards */
    .brand-card {
        background: linear-gradient(180deg, rgba(13, 32, 60, 0.88) 0%, rgba(7, 19, 38, 0.96) 100%);
        border: 1px solid rgba(56, 189, 248, 0.22);
        border-radius: 18px;
        padding: 20px 22px;
        margin-bottom: 16px;
        box-shadow: 0 10px 24px rgba(0, 0, 0, 0.25);
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .brand-card:hover {
        transform: translateY(-3px);
        border-color: rgba(56, 189, 248, 0.55);
    }
    .brand-pill {
        display: inline-block;
        font-size: 0.72rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        padding: 4px 10px;
        border-radius: 999px;
        background: rgba(14, 165, 233, 0.16);
        color: #38BDF8;
        margin-bottom: 8px;
    }
    .brand-name { font-size: 1.15rem; font-weight: 800; color: #FFFFFF; margin-bottom: 4px; }
    .brand-meta { font-size: 0.80rem; color: #67E8F9; font-weight: 600; margin-bottom: 8px; }
    .brand-desc { font-size: 0.85rem; color: #94A3B8; line-height: 1.48; }

    /* Ask ClearFlow AI Spotlight Box */
    .ai-spotlight {
        background: linear-gradient(135deg, rgba(10, 34, 64, 0.94) 0%, rgba(6, 20, 40, 0.98) 100%);
        border: 1px solid rgba(56, 189, 248, 0.38);
        border-radius: 22px;
        padding: 24px 28px 18px 28px;
        margin-top: 12px;
        margin-bottom: 16px;
        box-shadow: 0 20px 44px rgba(0, 0, 0, 0.38);
    }

    /* AI Response Cards */
    .qa-card {
        background: linear-gradient(180deg, rgba(13, 31, 58, 0.95) 0%, rgba(8, 20, 38, 0.98) 100%);
        border: 1px solid rgba(56, 189, 248, 0.34);
        border-left: 4px solid #38BDF8;
        border-radius: 16px;
        padding: 18px 22px;
        margin: 14px 0 12px 0;
        box-shadow: 0 14px 32px rgba(0, 0, 0, 0.32);
    }
    .qa-question {
        font-size: 1.04rem;
        font-weight: 700;
        color: #E0F2FE;
        margin-bottom: 8px;
        padding-bottom: 8px;
        border-bottom: 1px solid rgba(148, 163, 184, 0.16);
    }
    .agent-badge {
        display: inline-block;
        padding: 5px 12px;
        border-radius: 8px;
        background: rgba(56, 189, 248, 0.16);
        border: 1px solid rgba(56, 189, 248, 0.4);
        color: #7DD3FC;
        font-size: 0.8rem;
        font-weight: 700;
        margin-right: 8px;
    }
    .memory-badge {
        display: inline-block;
        padding: 5px 12px;
        border-radius: 8px;
        background: rgba(168, 85, 247, 0.16);
        border: 1px solid rgba(192, 132, 252, 0.4);
        color: #E9D5FF;
        font-size: 0.78rem;
        font-weight: 600;
    }

    /* KPI Impact Counters */
    .kpi-card {
        background: linear-gradient(180deg, rgba(15, 35, 64, 0.88) 0%, rgba(9, 22, 42, 0.94) 100%);
        border: 1px solid rgba(56, 189, 248, 0.25);
        border-radius: 18px;
        padding: 20px 22px;
        box-shadow: 0 12px 28px rgba(0, 0, 0, 0.28);
    }
    .kpi-label { font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.08em; color: #94A3B8; font-weight: 700; }
    .kpi-val { font-size: 1.8rem; font-weight: 800; color: #F8FAFC; margin: 6px 0 4px 0; }
    .kpi-delta { font-size: 0.82rem; color: #38BDF8; font-weight: 600; }

    /* Corporate Footer */
    .corp-footer {
        margin-top: 48px;
        padding: 28px 32px;
        background: rgba(5, 15, 30, 0.92);
        border: 1px solid rgba(56, 189, 248, 0.20);
        border-radius: 18px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 16px;
        font-size: 0.84rem;
        color: #94A3B8;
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
      <div class="brand">💧 CLEARFLOW HYDRATION ENTERPRISE</div>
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
    CLEARFLOW Packaged Drinking Water Corp • Enterprise Multi-Agent Intelligence Output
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


with st.spinner("Loading ClearFlow Corporate Portal..."):
    portal = load_portal_overview()

kpis = portal["kpis"]

if "qa_pairs" not in st.session_state:
    st.session_state.qa_pairs = []

# ------------------------------------------------------------------
# 3. STICKY CORPORATE NAVIGATION BAR
# ------------------------------------------------------------------
st.markdown(
    """
    <div class="top-nav" id="home">
        <div class="nav-brand">💧 CLEARFLOW <span class="nav-sub-tag">| Hydration Corp</span></div>
        <div class="nav-links">
            <a href="#home">Home</a>
            <a href="#about">About Us</a>
            <a href="#brands">Our Brands</a>
            <a href="#reach">National Reach</a>
            <a href="#ask-ai" class="nav-cta">🤖 Ask ClearFlow AI</a>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------
# 4. INTERACTIVE HERO IMAGE CAROUSEL (AUTO-SLIDING CORPORATE BANNER)
# ------------------------------------------------------------------
carousel_html = f"""
<!DOCTYPE html>
<html>
<head>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif; }}
  .carousel-wrap {{
      position: relative;
      width: 100%;
      height: 410px;
      border-radius: 22px;
      overflow: hidden;
      border: 1px solid rgba(56, 189, 248, 0.35);
      box-shadow: 0 24px 50px rgba(0, 0, 0, 0.45);
  }}
  .slide {{
      position: absolute;
      inset: 0;
      opacity: 0;
      transition: opacity 0.75s ease-in-out;
      background-size: cover;
      background-position: center;
      display: flex;
      align-items: center;
      padding: 0 64px;
      pointer-events: none;
  }}
  .slide.active {{
      opacity: 1;
      pointer-events: auto;
  }}
  .slide-1 {{
      background-image:
          linear-gradient(100deg, rgba(3, 13, 28, 0.94) 0%, rgba(7, 34, 62, 0.82) 55%, rgba(14, 116, 144, 0.38) 100%),
          url('https://images.unsplash.com/photo-1548839140-29a749e1cf4d?auto=format&fit=crop&w=1600&q=85');
  }}
  .slide-2 {{
      background-image:
          linear-gradient(100deg, rgba(3, 13, 28, 0.94) 0%, rgba(7, 34, 62, 0.84) 55%, rgba(6, 182, 212, 0.38) 100%),
          url('https://images.unsplash.com/photo-1523362628745-0c100150b504?auto=format&fit=crop&w=1600&q=85');
  }}
  .slide-3 {{
      background-image:
          linear-gradient(100deg, rgba(3, 13, 28, 0.94) 0%, rgba(7, 34, 62, 0.84) 55%, rgba(2, 132, 199, 0.42) 100%),
          url('https://images.unsplash.com/photo-1586528116311-ad8dd3c8310d?auto=format&fit=crop&w=1600&q=85');
  }}
  .content {{ max-width: 720px; color: #FFFFFF; }}
  .pill {{
      display: inline-block;
      padding: 6px 15px;
      border-radius: 999px;
      background: rgba(16, 185, 129, 0.20);
      border: 1px solid rgba(52, 211, 153, 0.55);
      color: #6EE7B7;
      font-size: 12.5px;
      font-weight: 700;
      margin-bottom: 14px;
      letter-spacing: 0.03em;
  }}
  h1 {{
      font-size: 38px;
      font-weight: 800;
      line-height: 1.15;
      margin-bottom: 12px;
      letter-spacing: -0.02em;
  }}
  p {{
      font-size: 16px;
      color: #CBD5E1;
      line-height: 1.55;
      margin-bottom: 24px;
  }}
  .btn-row {{ display: flex; gap: 14px; }}
  .btn-primary {{
      background: linear-gradient(135deg, #0284C7 0%, #06B6D4 100%);
      color: #FFFFFF;
      text-decoration: none;
      padding: 12px 24px;
      border-radius: 12px;
      font-weight: 700;
      font-size: 14px;
      box-shadow: 0 8px 20px rgba(6, 182, 212, 0.35);
  }}
  .btn-secondary {{
      background: rgba(255, 255, 255, 0.10);
      border: 1px solid rgba(255, 255, 255, 0.28);
      color: #F8FAFC;
      text-decoration: none;
      padding: 12px 22px;
      border-radius: 12px;
      font-weight: 600;
      font-size: 14px;
  }}
  .arrow {{
      position: absolute;
      top: 50%;
      transform: translateY(-50%);
      background: rgba(8, 24, 46, 0.72);
      border: 1px solid rgba(56, 189, 248, 0.35);
      color: #FFFFFF;
      width: 40px;
      height: 40px;
      border-radius: 50%;
      cursor: pointer;
      font-size: 18px;
      display: flex;
      align-items: center;
      justify-content: center;
      transition: background 0.2s;
  }}
  .arrow:hover {{ background: rgba(2, 132, 199, 0.85); }}
  .prev {{ left: 16px; }}
  .next {{ right: 16px; }}
  .dots {{
      position: absolute;
      bottom: 18px;
      left: 64px;
      display: flex;
      gap: 8px;
  }}
  .dot {{
      width: 26px;
      height: 5px;
      border-radius: 4px;
      background: rgba(255, 255, 255, 0.28);
      cursor: pointer;
      transition: all 0.3s;
  }}
  .dot.active {{
      width: 44px;
      background: #38BDF8;
  }}
</style>
</head>
<body>
<div class="carousel-wrap">
  <div class="slide slide-1 active">
    <div class="content">
      <div class="pill">✓ BIS / ISI Certified • {portal['dq_score']}% Verified Quality Governance</div>
      <h1>Pure Hydration, Engineered at National Scale</h1>
      <p>From Himalayan natural mineral springs to high-velocity retail hydration across 9 flagship brands—delivering safe, mineral-balanced water to millions every day.</p>
      <div class="btn-row">
        <a href="#ask-ai" target="_top" class="btn-primary">🤖 Launch Ask ClearFlow AI</a>
        <a href="#brands" target="_top" class="btn-secondary">Explore Our 9 Brands</a>
      </div>
    </div>
  </div>

  <div class="slide slide-2">
    <div class="content">
      <div class="pill">💧 200ml to 20L Formats • Retail, HoReCa & Institutional</div>
      <h1>India’s Most Trusted Multi-Tier Water Portfolio</h1>
      <p>Serving airports, luxury hospitality, railways, quick-commerce, and household hydration with dedicated mineral, alkaline, and copper-enriched product lines.</p>
      <div class="btn-row">
        <a href="#brands" target="_top" class="btn-primary">View Brand Portfolio</a>
        <a href="#about" target="_top" class="btn-secondary">Our Purification Standards</a>
      </div>
    </div>
  </div>

  <div class="slide slide-3">
    <div class="content">
      <div class="pill">⚡ Powered by C_Supervisor_ClearFlow Multi-Agent AI</div>
      <h1>Instant Commercial & Supply Chain Intelligence</h1>
      <p>Ask plain-English questions on brand profitability, campaign ROI, bottle unit margins, and regional plant-to-city delivery SLAs—verified in seconds.</p>
      <div class="btn-row">
        <a href="#ask-ai" target="_top" class="btn-primary">Ask a Business Question</a>
        <a href="#reach" target="_top" class="btn-secondary">View National Footprint</a>
      </div>
    </div>
  </div>

  <button class="arrow prev" onclick="moveSlide(-1)">&#10094;</button>
  <button class="arrow next" onclick="moveSlide(1)">&#10095;</button>

  <div class="dots">
    <div class="dot active" onclick="goSlide(0)"></div>
    <div class="dot" onclick="goSlide(1)"></div>
    <div class="dot" onclick="goSlide(2)"></div>
  </div>
</div>

<script>
  let idx = 0;
  const slides = document.querySelectorAll('.slide');
  const dots = document.querySelectorAll('.dot');

  function showSlide(n) {{
    idx = (n + slides.length) % slides.length;
    slides.forEach((s, i) => s.classList.toggle('active', i === idx));
    dots.forEach((d, i) => d.classList.toggle('active', i === idx));
  }}
  function moveSlide(step) {{ showSlide(idx + step); }}
  function goSlide(n) {{ showSlide(n); }}
  setInterval(() => moveSlide(1), 5500);
</script>
</body>
</html>
"""
components.html(carousel_html, height=425)

# ------------------------------------------------------------------
# 5. ABOUT CLEARFLOW & QUALITY CERTIFICATIONS SECTION
# ------------------------------------------------------------------
st.markdown('<div class="section-eyebrow" id="about">WHO WE ARE</div>', unsafe_allow_html=True)
st.markdown('<div class="section-hdr">About ClearFlow Hydration Enterprise</div>', unsafe_allow_html=True)

ab_left, ab_right = st.columns([1.35, 1])
with ab_left:
    st.markdown(
        """
        <div class="about-card">
            <h3 style="color:#FFFFFF;font-size:1.35rem;font-weight:800;margin-top:0;">
                Setting the Benchmark in Packaged Drinking Water & Smart Distribution
            </h3>
            <p style="color:#CBD5E1;font-size:0.95rem;line-height:1.68;">
                ClearFlow Hydration Enterprise operates an integrated national network of automated bottling plants,
                regional distribution hubs, and cold-chain logistics corridors across North, West, South, East, and Central India.
            </p>
            <p style="color:#94A3B8;font-size:0.92rem;line-height:1.65;margin-bottom:0;">
                Every batch undergoes rigorous multi-stage purification and automated quality telemetry before dispatch—ensuring
                consistent mineral balance, rapid 2-day regional fulfillment, and transparent commercial governance across all 9 portfolio brands.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with ab_right:
    c_top1, c_top2 = st.columns(2)
    with c_top1:
        st.markdown(
            """
            <div class="cert-card" style="margin-bottom:14px;">
                <div class="cert-icon">🛡️</div>
                <div class="cert-title">BIS & FSSAI Certified</div>
                <div class="cert-desc">100% compliance with IS:14543 & IS:13428 natural mineral water standards.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c_top2:
        st.markdown(
            """
            <div class="cert-card" style="margin-bottom:14px;">
                <div class="cert-icon">🔬</div>
                <div class="cert-title">10-Stage Purification</div>
                <div class="cert-desc">Sand filtration, activated carbon, RO, UV sterilization & ozonation.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    c_bot1, c_bot2 = st.columns(2)
    with c_bot1:
        st.markdown(
            """
            <div class="cert-card">
                <div class="cert-icon">♻️</div>
                <div class="cert-title">100% Recyclable PET</div>
                <div class="cert-desc">Food-grade BPA-free packaging & circular bottle recovery initiatives.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c_bot2:
        st.markdown(
            """
            <div class="cert-card">
                <div class="cert-icon">🚛</div>
                <div class="cert-title">Pan-India SLA Grid</div>
                <div class="cert-desc">High-speed plant-to-city dispatch serving retail, railways & hospitality.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

# ------------------------------------------------------------------
# 6. PRODUCT & BRAND PORTFOLIO SHOWCASE
# ------------------------------------------------------------------
st.markdown('<div class="section-eyebrow" id="brands">PRODUCT PORTFOLIO</div>', unsafe_allow_html=True)
st.markdown('<div class="section-hdr">Our 9 Packaged Drinking Water Brands</div>', unsafe_allow_html=True)

brand_catalog = [
    ("Luxury & Alkaline", "Clearflow Reserve & Vedica", "500ml • 750ml • 1L Glass & PET", "Naturally alkaline Himalayan spring & ultra-pure reserve hydration curated for fine dining, luxury hotels, and airport lounges."),
    ("Natural Mineral", "Himalayan", "500ml • 1L • 1.5L", "Unprocessed natural mineral water sourced from protected Himalayan aquifers rich in essential electrolytes."),
    ("Functional Wellness", "Tata Copper+", "250ml • 500ml • 1L", "Copper-infused packaged drinking water combining traditional wellness benefits with modern microbiological safety."),
    ("National Market Leaders", "Bisleri & Kinley", "200ml • 500ml • 1L • 2L • 5L • 20L", "India’s highest-velocity household and retail hydration staples trusted across general trade, modern trade, and quick-commerce."),
    ("Youth & On-the-Go", "Aquafina & Bailley", "250ml • 500ml • 1L • 2L", "Crisp, purified refreshment engineered for high-footfall urban retail, QSR chains, and event hydration."),
    ("Public Transit & Rail", "Rail Neer", "500ml • 1L", "Dedicated institutional hydration network delivering safe, affordable drinking water across major railway corridors."),
]

b_row1 = st.columns(3)
for i in range(3):
    tier_tag, b_name, b_sizes, b_desc = brand_catalog[i]
    b_row1[i].markdown(
        f"""
        <div class="brand-card">
            <div class="brand-pill">{tier_tag}</div>
            <div class="brand-name">{b_name}</div>
            <div class="brand-meta">Formats: {b_sizes}</div>
            <div class="brand-desc">{b_desc}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

b_row2 = st.columns(3)
for i in range(3, 6):
    tier_tag, b_name, b_sizes, b_desc = brand_catalog[i]
    b_row2[i - 3].markdown(
        f"""
        <div class="brand-card">
            <div class="brand-pill">{tier_tag}</div>
            <div class="brand-name">{b_name}</div>
            <div class="brand-meta">Formats: {b_sizes}</div>
            <div class="brand-desc">{b_desc}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ------------------------------------------------------------------
# 7. THE CENTERPIECE FEATURE: ASK CLEARFLOW AI (SUPERVISED AGENT)
# ------------------------------------------------------------------
st.markdown('<div class="section-eyebrow" id="ask-ai">ENTERPRISE AI COPILOT</div>', unsafe_allow_html=True)
st.markdown('<div class="section-hdr">🤖 Ask ClearFlow AI — Commercial & Operations Assistant</div>', unsafe_allow_html=True)

st.markdown(
    """
    <div class="ai-spotlight">
        <div style="font-size:1.05rem;font-weight:700;color:#E0F2FE;margin-bottom:4px;">
            Instant Answers Across Brands, Marketing ROI, Bottle Margins & Delivery SLAs
        </div>
        <div style="font-size:0.88rem;color:#94A3B8;">
            Powered by <strong>C_Supervisor_ClearFlow</strong>—automatically routing your question to specialist sub-agents with multi-turn follow-up memory and downloadable client reports.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Starter Prompt Pills + Executive Briefing + Clear
p1, p2, p3, p4, p5, p6 = st.columns([1.8, 1.8, 1.8, 1.8, 1.7, 0.8])
clicked_prompt = None
if p1.button("🏆 Compare All Brands", use_container_width=True):
    clicked_prompt = "Compare revenue and profit across all water brands"
if p2.button("📈 Tata Copper+ ROI", use_container_width=True):
    clicked_prompt = "Audit Tata Copper+ campaign ROI"
if p3.button("🧴 Bottle Size Margins", use_container_width=True):
    clicked_prompt = "Which bottle size has the highest net margin?"
if p4.button("🚚 Regional Delivery SLA", use_container_width=True):
    clicked_prompt = "Which regions have delayed delivery SLA?"
run_briefing = p5.button("📋 Executive Briefing", use_container_width=True, type="primary")
if p6.button("🗑️", use_container_width=True, help="Clear conversation & reset memory"):
    st.session_state.qa_pairs = []
    st.rerun()

with st.form(key="ask_clearflow_form", clear_on_submit=True):
    in_col, btn_col = st.columns([6, 1.1])
    typed_prompt = in_col.text_input(
        "Ask ClearFlow AI",
        placeholder="Ask any business question or follow-up (e.g., 'Compare all brands' then 'Now break that down by bottle size')...",
        label_visibility="collapsed",
    )
    submitted = btn_col.form_submit_button("Ask AI 🚀", use_container_width=True)

final_prompt = clicked_prompt or (typed_prompt.strip() if submitted and typed_prompt.strip() else None)

if run_briefing:
    with st.spinner("C_Supervisor_ClearFlow is consulting all 3 specialist sub-agents in parallel..."):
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

# Render Q&A Feed (Newest Response Always on Top)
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

    dl_col, aud_col = st.columns([1.6, 3.4])
    with dl_col:
        report_html = build_client_html_report(item["question"], res, df)
        st.download_button(
            label="📥 Download Client Report (.html / PDF)",
            data=report_html,
            file_name=f"clearflow_client_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{idx}.html",
            mime="text/html",
            use_container_width=True,
            key=f"dl_client_report_{idx}",
        )
    with aud_col:
        with st.expander("🔍 Audit & Verification Details", expanded=False):
            st.write(f"**Resolved Query:** {resolved_q}")
            st.write(f"**Specialist Sub-Agent:** {res.get('agent')}")
            st.write(f"**Routing Tier:** {res.get('tier')}")
            st.write(f"**Scope Evaluated:** {res.get('records_evaluated')}")
            if res.get("sql_used"):
                st.code(res["sql_used"], language="sql")

# ------------------------------------------------------------------
# 8. NATIONAL FOOTPRINT & KEY IMPACT NUMBERS
# ------------------------------------------------------------------
st.markdown('<div class="section-eyebrow" id="reach">NATIONAL FOOTPRINT</div>', unsafe_allow_html=True)
st.markdown('<div class="section-hdr">Scale & Operational Excellence</div>', unsafe_allow_html=True)

k1, k2, k3, k4 = st.columns(4)
with k1:
    units = int(float(kpis.get("total_units") or 0))
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-label">Bottles Delivered</div>'
        f'<div class="kpi-val">{units:,}</div><div class="kpi-delta">200ml to 20L Formats</div></div>',
        unsafe_allow_html=True,
    )
with k2:
    rev = float(kpis.get("total_revenue") or 0) / 1e7
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-label">National Commercial Scale</div>'
        f'<div class="kpi-val">₹{rev:,.2f} Cr</div><div class="kpi-delta">Across 9 Flagship Brands</div></div>',
        unsafe_allow_html=True,
    )
with k3:
    avg_sla = (
        sum(float(r.get("sla_pct") or 0) for r in portal["sla"]) / max(len(portal["sla"]), 1)
        if portal["sla"]
        else 94.5
    )
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-label">2-Day On-Time SLA</div>'
        f'<div class="kpi-val">{avg_sla:,.1f}%</div><div class="kpi-delta">5 Regional Distribution Zones</div></div>',
        unsafe_allow_html=True,
    )
with k4:
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-label">Quality Governance</div>'
        f'<div class="kpi-val">{portal["dq_score"]}%</div><div class="kpi-delta">BIS & Automated Audit Verified</div></div>',
        unsafe_allow_html=True,
    )

# ------------------------------------------------------------------
# 9. CORPORATE ENTERPRISE FOOTER
# ------------------------------------------------------------------
st.markdown(
    """
    <div class="corp-footer">
        <div>
            <strong style="color:#F8FAFC;font-size:0.95rem;">💧 CLEARFLOW HYDRATION ENTERPRISE</strong><br>
            <span>BIS / ISI Certified Packaged Drinking Water • Pan-India Bottling & Cold-Chain Distribution</span>
        </div>
        <div style="text-align:right;">
            <span>Powered by <strong>C_Supervisor_ClearFlow</strong> Multi-Agent Intelligence</span><br>
            <span style="font-size:0.78rem;color:#64748B;">© 2026 ClearFlow Hydration Corp. All Rights Reserved.</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)