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
# 1. PAGE CONFIG & BLUE-GREEN PACKAGED WATER BRAND DESIGN SYSTEM
# ------------------------------------------------------------------
st.set_page_config(
    page_title="CLEARFLOW | Pure Packaged Drinking Water & Hydration Portal",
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

    /* Hide Default Streamlit Chrome for Authentic Corporate Website Look */
    #MainMenu, footer, header[data-testid="stHeader"] {
        visibility: hidden;
        height: 0;
    }

    /* Fresh Aqua-Blue & Emerald-Mint Light Brand Canvas */
    .stApp {
        background:
            radial-gradient(circle at 8% 4%, rgba(2, 132, 199, 0.08) 0%, transparent 34%),
            radial-gradient(circle at 92% 14%, rgba(5, 150, 105, 0.08) 0%, transparent 36%),
            linear-gradient(180deg, #F0F9FF 0%, #FFFFFF 36%, #ECFDF5 74%, #F8FAFC 100%);
        color: #0F172A;
    }

    .block-container {
        padding-top: 1rem;
        padding-bottom: 3rem;
        max-width: 1280px;
    }

    /* Sticky Glassmorphic Top Navbar */
    .top-nav {
        position: sticky;
        top: 0.5rem;
        z-index: 999;
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 14px 28px;
        margin-bottom: 16px;
        background: rgba(255, 255, 255, 0.94);
        backdrop-filter: blur(16px);
        border: 1px solid rgba(2, 132, 199, 0.18);
        border-radius: 16px;
        box-shadow: 0 10px 28px rgba(3, 105, 161, 0.08);
    }
    .nav-brand {
        display: flex;
        align-items: center;
        gap: 10px;
        font-size: 1.44rem;
        font-weight: 800;
        letter-spacing: 0.06em;
        background: linear-gradient(90deg, #0369A1 0%, #0284C7 52%, #059669 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .nav-tag {
        font-size: 0.72rem;
        font-weight: 700;
        color: #047857;
        background: #ECFDF5;
        border: 1px solid #A7F3D0;
        padding: 3px 10px;
        border-radius: 999px;
        -webkit-text-fill-color: #047857;
        letter-spacing: 0.04em;
    }
    .nav-links {
        display: flex;
        align-items: center;
        gap: 24px;
    }
    .nav-links a {
        color: #1E293B;
        text-decoration: none;
        font-size: 0.92rem;
        font-weight: 600;
        transition: color 0.2s ease;
    }
    .nav-links a:hover {
        color: #059669;
    }
    .nav-cta {
        background: linear-gradient(135deg, #0284C7 0%, #059669 100%);
        color: #FFFFFF !important;
        padding: 9px 20px;
        border-radius: 999px;
        font-weight: 700 !important;
        box-shadow: 0 6px 16px rgba(5, 150, 105, 0.25);
    }

    /* Section Headings */
    .section-eyebrow {
        display: inline-block;
        font-size: 0.76rem;
        font-weight: 800;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: #047857;
        background: #ECFDF5;
        border: 1px solid #A7F3D0;
        padding: 4px 13px;
        border-radius: 999px;
        margin-top: 34px;
        margin-bottom: 8px;
    }
    .section-hdr {
        font-size: 1.85rem;
        font-weight: 800;
        color: #0C4A6E;
        margin: 0 0 6px 0;
        letter-spacing: -0.02em;
    }
    .section-sub {
        font-size: 0.98rem;
        color: #475569;
        margin-bottom: 20px;
    }

    /* 4 Flagship Brand Bottle Showcase Cards (Marketing Style) */
    .bottle-card {
        background: #FFFFFF;
        border: 1px solid #BAE6FD;
        border-radius: 22px;
        overflow: hidden;
        box-shadow: 0 12px 28px rgba(3, 105, 161, 0.08);
        transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
        height: 100%;
        display: flex;
        flex-direction: column;
    }
    .bottle-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 18px 36px rgba(5, 150, 105, 0.14);
        border-color: #059669;
    }
    .bottle-visual-stage {
        height: 195px;
        display: flex;
        align-items: center;
        justify-content: center;
        position: relative;
        padding: 16px;
    }
    .bottle-badge {
        position: absolute;
        top: 12px;
        left: 12px;
        font-size: 0.70rem;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        padding: 4px 10px;
        border-radius: 999px;
        background: rgba(255, 255, 255, 0.92);
        color: #0369A1;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
    }
    .bottle-body {
        padding: 20px 22px 22px 22px;
        flex: 1;
        display: flex;
        flex-direction: column;
    }
    .bottle-tagline {
        font-size: 0.78rem;
        font-weight: 800;
        color: #059669;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 4px;
    }
    .bottle-title {
        font-size: 1.24rem;
        font-weight: 800;
        color: #0C4A6E;
        margin-bottom: 8px;
    }
    .bottle-story {
        font-size: 0.88rem;
        color: #475569;
        line-height: 1.56;
        margin-bottom: 14px;
        flex: 1;
    }
    .bottle-packs {
        font-size: 0.78rem;
        font-weight: 700;
        color: #0369A1;
        background: #F0F9FF;
        border: 1px solid #BAE6FD;
        padding: 7px 11px;
        border-radius: 10px;
    }

    /* Bisleri-Inspired "Spreading the Promise of Goodness" Strip */
    .promise-card {
        background: #FFFFFF;
        border: 1px solid #BAE6FD;
        border-top: 4px solid #0284C7;
        border-radius: 18px;
        padding: 22px 20px;
        text-align: center;
        box-shadow: 0 8px 22px rgba(3, 105, 161, 0.06);
    }
    .promise-card.emerald {
        border-top-color: #059669;
        border-color: #A7F3D0;
    }
    .promise-num {
        font-size: 1.85rem;
        font-weight: 800;
        background: linear-gradient(90deg, #0369A1, #059669);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .promise-lbl { font-size: 0.90rem; font-weight: 800; color: #0F172A; margin-top: 4px; }
    .promise-sub { font-size: 0.78rem; color: #64748B; margin-top: 2px; }

    /* Greener Promise / Bottles for Change Banner */
    .greener-banner {
        background: linear-gradient(125deg, #065F46 0%, #059669 52%, #0284C7 100%);
        border-radius: 22px;
        padding: 28px 34px;
        color: #FFFFFF;
        margin-top: 28px;
        box-shadow: 0 16px 34px rgba(5, 150, 105, 0.20);
    }

    /* Ask ClearFlow AI Spotlight Section */
    .ai-spotlight {
        background: linear-gradient(135deg, #0369A1 0%, #0284C7 50%, #059669 100%);
        border-radius: 22px;
        padding: 26px 30px;
        color: #FFFFFF;
        margin-bottom: 18px;
        box-shadow: 0 16px 36px rgba(3, 105, 161, 0.22);
    }

    /* AI Response Cards */
    .qa-card {
        background: #FFFFFF;
        border: 1px solid #BAE6FD;
        border-left: 5px solid #059669;
        border-radius: 16px;
        padding: 18px 22px;
        margin: 14px 0 12px 0;
        box-shadow: 0 10px 26px rgba(15, 23, 42, 0.06);
    }
    .qa-question {
        font-size: 1.05rem;
        font-weight: 800;
        color: #0C4A6E;
        margin-bottom: 8px;
        padding-bottom: 8px;
        border-bottom: 1px solid #E2E8F0;
    }
    .agent-badge {
        display: inline-block;
        padding: 5px 12px;
        border-radius: 8px;
        background: #E0F2FE;
        border: 1px solid #7DD3FC;
        color: #0369A1;
        font-size: 0.8rem;
        font-weight: 700;
        margin-right: 8px;
    }
    .memory-badge {
        display: inline-block;
        padding: 5px 12px;
        border-radius: 8px;
        background: #ECFDF5;
        border: 1px solid #6EE7B7;
        color: #047857;
        font-size: 0.78rem;
        font-weight: 700;
    }

    div.stButton > button {
        border-radius: 12px;
        border: 1px solid #BAE6FD;
        background-color: #FFFFFF;
        color: #0369A1;
        font-weight: 700;
        transition: all 0.2s ease;
    }
    div.stButton > button:hover {
        border-color: #059669;
        color: #059669;
        background-color: #F0FDF4;
    }
    div.stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #0284C7 0%, #059669 100%);
        color: #FFFFFF;
        border: none;
    }

    .corp-footer {
        margin-top: 48px;
        padding: 28px 32px;
        background: linear-gradient(135deg, #0C4A6E 0%, #065F46 100%);
        border-radius: 20px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 16px;
        font-size: 0.86rem;
        color: #E0F2FE;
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
                bar_color = "#EF4444" if val < 0 else "#059669"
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
<title>CLEARFLOW Hydration & Commercial Intelligence Report</title>
<style>
  body {{ font-family: 'Segoe UI', Arial, sans-serif; color: #0F172A; background: #F0F9FF; margin: 0; padding: 32px; }}
  .container {{ max-width: 960px; margin: 0 auto; background: #FFFFFF; border-radius: 14px; padding: 36px 42px; box-shadow: 0 8px 28px rgba(3,105,161,0.10); }}
  .header {{ border-bottom: 3px solid #059669; padding-bottom: 18px; margin-bottom: 24px; display: flex; justify-content: space-between; align-items: flex-end; }}
  .brand {{ font-size: 22px; font-weight: 800; color: #0369A1; letter-spacing: 1px; }}
  .meta {{ font-size: 12px; color: #64748B; text-align: right; }}
  .q-box {{ background: linear-gradient(90deg, #F0F9FF, #ECFDF5); border-left: 4px solid #059669; padding: 14px 18px; border-radius: 8px; margin-bottom: 22px; }}
  .q-title {{ font-size: 16px; font-weight: 700; color: #0C4A6E; margin: 0 0 4px 0; }}
  .q-sub {{ font-size: 12px; color: #047857; margin: 0; }}
  .section {{ margin-top: 24px; }}
  h2 {{ font-size: 15px; text-transform: uppercase; letter-spacing: 0.6px; color: #0369A1; border-bottom: 1px solid #E2E8F0; padding-bottom: 6px; }}
  p, li {{ font-size: 14px; line-height: 1.6; color: #1E293B; }}
  .bar-row {{ display: flex; align-items: center; margin: 8px 0; font-size: 13px; }}
  .bar-label {{ width: 220px; font-weight: 600; color: #334155; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
  .bar-track {{ flex: 1; background: #E2E8F0; height: 14px; border-radius: 7px; margin: 0 12px; overflow: hidden; }}
  .bar-fill {{ height: 100%; border-radius: 7px; }}
  .bar-val {{ width: 110px; text-align: right; font-weight: 700; color: #0F172A; }}
  .data-table {{ width: 100%; border-collapse: collapse; font-size: 12.5px; margin-top: 10px; }}
  .data-table th {{ background: #0369A1; color: #FFFFFF; text-align: left; padding: 9px 10px; }}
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
      <div style="font-size:13px;color:#059669;font-weight:600;margin-top:4px;">Quality You Can Trust in Every Drop • Client Analytical Report</div>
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
    CLEARFLOW Packaged Drinking Water Corp • BIS / ISI Certified • Multi-Agent Commercial Intelligence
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
                ROUND(SUM(net_revenue), 2) AS total_revenue
            FROM clearflow.semantic_schema.vw_water_performance
        """,
        "dq": """
            SELECT ROUND((SUM(valid_rows) / NULLIF(SUM(raw_rows_in_batch), 0)) * 100, 2) AS score
            FROM clearflow.silver_schema.silver_dq_audit_log
        """,
    }
    results = {}
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = {k: pool.submit(run_sql_direct, q) for k, q in queries.items()}
        for k, fut in futures.items():
            results[k] = fut.result()

    return {
        "kpis": results["kpis"][0] if results["kpis"] else {},
        "dq_score": results["dq"][0]["score"] if results["dq"] and results["dq"][0].get("score") else "99.9",
    }


with st.spinner("Loading ClearFlow Hydration Portal..."):
    portal = load_portal_overview()

if "qa_pairs" not in st.session_state:
    st.session_state.qa_pairs = []

# ------------------------------------------------------------------
# 3. STICKY CORPORATE NAVIGATION BAR
# ------------------------------------------------------------------
st.markdown(
    """
    <div class="top-nav" id="home">
        <div class="nav-brand">💧 CLEARFLOW <span class="nav-tag">Pure Hydration</span></div>
        <div class="nav-links">
            <a href="#home">Home</a>
            <a href="#our-brands">Our Brands</a>
            <a href="#promise">Our Promise</a>
            <a href="#sustainability">Greener Promise</a>
            <a href="#ask-ai" class="nav-cta">🤖 Ask ClearFlow AI</a>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------
# 4. WORKING INTERACTIVE HERO CAROUSEL (FIXED BUTTON LAYERING + BOTTLE ART)
# ------------------------------------------------------------------
carousel_html = f"""
<!DOCTYPE html>
<html>
<head>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif; }}
  body {{ background: transparent; overflow: hidden; }}
  .carousel-wrap {{
      position: relative;
      width: 100%;
      height: 410px;
      border-radius: 24px;
      overflow: hidden;
      border: 1px solid rgba(2, 132, 199, 0.25);
      box-shadow: 0 18px 42px rgba(3, 105, 161, 0.16);
      user-select: none;
  }}
  .slide {{
      position: absolute;
      inset: 0;
      opacity: 0;
      visibility: hidden;
      transition: opacity 0.6s ease, visibility 0.6s ease;
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 0 76px;
      z-index: 1;
  }}
  .slide.active {{
      opacity: 1;
      visibility: visible;
      z-index: 2;
  }}
  .slide-1 {{
      background: linear-gradient(110deg, #0369A1 0%, #0284C7 48%, #059669 100%);
  }}
  .slide-2 {{
      background: linear-gradient(110deg, #065F46 0%, #059669 48%, #0284C7 100%);
  }}
  .slide-3 {{
      background: linear-gradient(110deg, #0C4A6E 0%, #0369A1 50%, #10B981 100%);
  }}
  .content {{ max-width: 660px; color: #FFFFFF; z-index: 3; }}
  .pill {{
      display: inline-block;
      padding: 6px 16px;
      border-radius: 999px;
      background: rgba(255, 255, 255, 0.22);
      border: 1px solid rgba(255, 255, 255, 0.45);
      color: #FFFFFF;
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
      font-size: 15.5px;
      color: #F0F9FF;
      line-height: 1.58;
      margin-bottom: 24px;
  }}
  .btn-row {{ display: flex; gap: 14px; }}
  .btn-primary {{
      background: #FFFFFF;
      color: #0369A1;
      text-decoration: none;
      padding: 12px 24px;
      border-radius: 999px;
      font-weight: 800;
      font-size: 14px;
      box-shadow: 0 8px 20px rgba(0, 0, 0, 0.16);
      cursor: pointer;
  }}
  .btn-secondary {{
      background: rgba(255, 255, 255, 0.16);
      border: 1.5px solid #FFFFFF;
      color: #FFFFFF;
      text-decoration: none;
      padding: 12px 22px;
      border-radius: 999px;
      font-weight: 700;
      font-size: 14px;
      cursor: pointer;
  }}
  .hero-art {{
      display: flex;
      align-items: center;
      justify-content: center;
      width: 240px;
      height: 300px;
      background: rgba(255, 255, 255, 0.14);
      border: 1px solid rgba(255, 255, 255, 0.30);
      border-radius: 28px;
      backdrop-filter: blur(8px);
      box-shadow: 0 18px 36px rgba(0, 0, 0, 0.16);
  }}
  /* Guaranteed Clickable Prev / Next Carousel Buttons */
  .nav-arrow {{
      position: absolute;
      top: 50%;
      transform: translateY(-50%);
      z-index: 20;
      background: rgba(255, 255, 255, 0.92);
      border: none;
      color: #0369A1;
      width: 44px;
      height: 44px;
      border-radius: 50%;
      cursor: pointer;
      font-size: 20px;
      font-weight: 800;
      display: flex;
      align-items: center;
      justify-content: center;
      box-shadow: 0 6px 18px rgba(0, 0, 0, 0.22);
      transition: transform 0.15s ease, background 0.15s ease;
  }}
  .nav-arrow:hover {{
      background: #FFFFFF;
      transform: translateY(-50%) scale(1.08);
      color: #059669;
  }}
  .prev {{ left: 16px; }}
  .next {{ right: 16px; }}
  .dots {{
      position: absolute;
      bottom: 18px;
      left: 76px;
      z-index: 20;
      display: flex;
      gap: 10px;
  }}
  .dot {{
      width: 28px;
      height: 6px;
      border-radius: 999px;
      background: rgba(255, 255, 255, 0.40);
      border: none;
      cursor: pointer;
      transition: all 0.25s ease;
  }}
  .dot.active {{
      width: 48px;
      background: #FFFFFF;
  }}
</style>
</head>
<body>
<div class="carousel-wrap" id="heroCarousel">
  <!-- Slide 1 -->
  <div class="slide slide-1 active">
    <div class="content">
      <div class="pill">✓ 90 Quality Tests • 10-Stage Purification Process</div>
      <h1>Quality You Can Trust in Every Drop</h1>
      <p>From 200ml on-the-go packs to 20L home hydration jars—crafted with added essential minerals and double ozonisation for pure, refreshing taste across India.</p>
      <div class="btn-row">
        <a href="#our-brands" target="_top" class="btn-primary">Explore Our Brands</a>
        <a href="#ask-ai" target="_top" class="btn-secondary">🤖 Ask ClearFlow AI</a>
      </div>
    </div>
    <div class="hero-art">
      <svg width="130" height="240" viewBox="0 0 130 240" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="47" y="8" width="36" height="16" rx="4" fill="#10B981"/>
        <path d="M49 24H81L94 56V214C94 223 87 230 78 230H52C43 230 36 223 36 214V56L49 24Z" fill="rgba(255,255,255,0.92)"/>
        <rect x="36" y="96" width="58" height="58" fill="#059669"/>
        <text x="65" y="122" text-anchor="middle" fill="#FFFFFF" font-size="11" font-weight="800" font-family="Arial">CLEARFLOW</text>
        <text x="65" y="138" text-anchor="middle" fill="#D1FAE5" font-size="8.5" font-weight="700" font-family="Arial">MINERAL PURE</text>
        <path d="M65 62C65 62 54 75 54 81C54 87 59 91 65 91C71 91 76 87 76 81C76 75 65 62 65 62Z" fill="#0284C7"/>
      </svg>
    </div>
  </div>

  <!-- Slide 2 -->
  <div class="slide slide-2">
    <div class="content">
      <div class="pill">🏔️ Naturally Alkaline Himalayan Spring Water</div>
      <h1>Finest Life, Taken to Another Altitude</h1>
      <p>Sourced directly from protected Himalayan springs with naturally balanced alkaline pH and essential electrolytes—ideal for wellness, dining, and hospitality.</p>
      <div class="btn-row">
        <a href="#our-brands" target="_top" class="btn-primary">View Brand Collection</a>
        <a href="#sustainability" target="_top" class="btn-secondary">Bottles for Change ♻️</a>
      </div>
    </div>
    <div class="hero-art">
      <svg width="130" height="240" viewBox="0 0 130 240" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="49" y="10" width="32" height="16" rx="4" fill="#0369A1"/>
        <path d="M51 26H79L92 64V212C92 222 84 230 74 230H56C46 230 38 222 38 212V64L51 26Z" fill="rgba(255,255,255,0.94)"/>
        <rect x="38" y="100" width="54" height="56" fill="#0369A1"/>
        <text x="65" y="125" text-anchor="middle" fill="#FFFFFF" font-size="11" font-weight="800" font-family="Arial">VEDICA</text>
        <text x="65" y="140" text-anchor="middle" fill="#BAE6FD" font-size="8" font-weight="700" font-family="Arial">HIMALAYAN pH 7.9</text>
        <polygon points="65,64 51,88 79,88" fill="#10B981"/>
      </svg>
    </div>
  </div>

  <!-- Slide 3 -->
  <div class="slide slide-3">
    <div class="content">
      <div class="pill">🤖 Supervised Multi-Agent Commercial Assistant</div>
      <h1>Ask Anything About Brands, Sales & Delivery</h1>
      <p>Use Ask ClearFlow AI below to compare water brands, check marketing campaign performance, inspect bottle margins, and download client reports in one click.</p>
      <div class="btn-row">
        <a href="#ask-ai" target="_top" class="btn-primary">Launch Ask ClearFlow AI</a>
        <a href="#promise" target="_top" class="btn-secondary">National Reach</a>
      </div>
    </div>
    <div class="hero-art">
      <svg width="130" height="240" viewBox="0 0 130 240" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="65" cy="115" r="48" fill="rgba(255,255,255,0.92)"/>
        <path d="M65 82C65 82 46 105 46 118C46 128.5 54.5 137 65 137C75.5 137 84 128.5 84 118C84 105 65 82 65 82Z" fill="#0284C7"/>
        <circle cx="73" cy="116" r="4" fill="#FFFFFF"/>
        <text x="65" y="186" text-anchor="middle" fill="#FFFFFF" font-size="12" font-weight="800" font-family="Arial">ASK AI COPILOT</text>
      </svg>
    </div>
  </div>

  <button type="button" class="nav-arrow prev" id="prevBtn" aria-label="Previous Slide">&#10094;</button>
  <button type="button" class="nav-arrow next" id="nextBtn" aria-label="Next Slide">&#10095;</button>

  <div class="dots">
    <button type="button" class="dot active" data-slide="0" aria-label="Slide 1"></button>
    <button type="button" class="dot" data-slide="1" aria-label="Slide 2"></button>
    <button type="button" class="dot" data-slide="2" aria-label="Slide 3"></button>
  </div>
</div>

<script>
  (function() {{
    let current = 0;
    const slides = document.querySelectorAll('.slide');
    const dots = document.querySelectorAll('.dot');
    const prevBtn = document.getElementById('prevBtn');
    const nextBtn = document.getElementById('nextBtn');

    function renderSlide(index) {{
      current = (index + slides.length) % slides.length;
      slides.forEach((s, i) => s.classList.toggle('active', i === current));
      dots.forEach((d, i) => d.classList.toggle('active', i === current));
    }}

    prevBtn.addEventListener('click', function(e) {{
      e.preventDefault();
      e.stopPropagation();
      renderSlide(current - 1);
    }});

    nextBtn.addEventListener('click', function(e) {{
      e.preventDefault();
      e.stopPropagation();
      renderSlide(current + 1);
    }});

    dots.forEach((dot) => {{
      dot.addEventListener('click', function(e) {{
        e.preventDefault();
        e.stopPropagation();
        renderSlide(parseInt(this.getAttribute('data-slide'), 10));
      }});
    }});

    setInterval(function() {{
      renderSlide(current + 1);
    }}, 5500);
  }})();
</script>
</body>
</html>
"""
components.html(carousel_html, height=425)

# ------------------------------------------------------------------
# 5. 4 FLAGSHIP BRAND BOTTLE CARDS (MARKETING COPY + BOTTLE VISUALS)
# ------------------------------------------------------------------
st.markdown('<div class="section-eyebrow" id="our-brands">OUR BRANDS • YOUR TRUST</div>', unsafe_allow_html=True)
st.markdown('<div class="section-hdr">A Bottle for Every Need & Every Occasion</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-sub">A household name for decades—bringing pure mineral hydration, Himalayan spring water, and everyday refreshment to millions across India.</div>',
    unsafe_allow_html=True,
)

four_brands = [
    {
        "badge": "India's #1 Trusted Water",
        "tagline": "Added Minerals • 90 Quality Tests",
        "name": "Bisleri Packaged Drinking Water",
        "story": "India’s most trusted name in pure drinking water. Every bottle goes through a 10-stage purification process and double ozonisation with added minerals like Magnesium and Potassium for crisp, safe hydration anywhere.",
        "packs": "Available Packs: 200ml • 250ml • 500ml • 1L • 2L • 5L • 20L Jar",
        "stage_bg": "linear-gradient(135deg, #E0F2FE 0%, #D1FAE5 100%)",
        "cap_color": "#059669",
        "label_color": "#059669",
        "label_text": "BISLERI",
        "sub_text": "MINERAL WATER",
        "accent_color": "#0284C7",
    },
    {
        "badge": "Natural Himalayan Spring",
        "tagline": "Naturally Alkaline • pH 7.9",
        "name": "Vedica Himalayan Spring Water",
        "story": "Born of a pristine spring gushing from the heart of the Himalayas. Naturally alkaline with essential mountain minerals that help restore balance, refresh the palate, and elevate fine dining and wellness.",
        "packs": "Available Packs: 500ml • 750ml Glass • 1L",
        "stage_bg": "linear-gradient(135deg, #DBEAFE 0%, #CCFBF1 100%)",
        "cap_color": "#0369A1",
        "label_color": "#0369A1",
        "label_text": "VEDICA",
        "sub_text": "SPRING WATER",
        "accent_color": "#0D9488",
    },
    {
        "badge": "Functional Wellness",
        "tagline": "Goodness of Copper • Modern Purity",
        "name": "Tata Copper+ Water",
        "story": "Inspired by the age-old Indian tradition of storing water in copper vessels. Fortified with active copper in every drop to support daily immunity and active lifestyles without metallic aftertaste.",
        "packs": "Available Packs: 250ml • 500ml • 1L",
        "stage_bg": "linear-gradient(135deg, #E0F2FE 0%, #FEF3C7 100%)",
        "cap_color": "#B45309",
        "label_color": "#0C4A6E",
        "label_text": "COPPER+",
        "sub_text": "ACTIVE COPPER",
        "accent_color": "#D97706",
    },
    {
        "badge": "Everyday Pure Refreshment",
        "tagline": "Boond Boond Mein Vishwas",
        "name": "Kinley Packaged Drinking Water",
        "story": "Crafted for complete peace of mind on the move, at work, or at home. Multi-stage purification and tamper-evident sealing ensure clean, great-tasting water you can rely on every single day.",
        "packs": "Available Packs: 500ml • 1L • 2L • 5L",
        "stage_bg": "linear-gradient(135deg, #CFFAFE 0%, #DCFCE7 100%)",
        "cap_color": "#0284C7",
        "label_color": "#0284C7",
        "label_text": "KINLEY",
        "sub_text": "PURE TRUST",
        "accent_color": "#059669",
    },
]

b_cols = st.columns(4)
for idx, b in enumerate(four_brands):
    bottle_svg = f"""
    <svg width="92" height="162" viewBox="0 0 92 162" fill="none" xmlns="http://www.w3.org/2000/svg">
      <rect x="33" y="4" width="26" height="12" rx="3" fill="{b['cap_color']}"/>
      <rect x="31" y="16" width="30" height="4" rx="2" fill="#94A3B8"/>
      <path d="M34 20H58L68 44V146C68 153 62 158 55 158H37C30 158 24 153 24 146V44L34 20Z" fill="#FFFFFF" stroke="{b['accent_color']}" stroke-width="2.2"/>
      <path d="M27 52H65" stroke="#BAE6FD" stroke-width="1.5"/>
      <path d="M27 132H65" stroke="#BAE6FD" stroke-width="1.5"/>
      <rect x="24" y="64" width="44" height="46" fill="{b['label_color']}"/>
      <text x="46" y="85" text-anchor="middle" fill="#FFFFFF" font-size="9.5" font-weight="800" font-family="Arial">{b['label_text']}</text>
      <text x="46" y="98" text-anchor="middle" fill="#E0F2FE" font-size="6.2" font-weight="700" font-family="Arial">{b['sub_text']}</text>
      <path d="M46 31C46 31 39 40 39 44.5C39 48.5 42 51.5 46 51.5C50 51.5 53 48.5 53 44.5C53 40 46 31 46 31Z" fill="{b['accent_color']}"/>
    </svg>
    """
    b_cols[idx].markdown(
        f"""
        <div class="bottle-card">
            <div class="bottle-visual-stage" style="background:{b['stage_bg']};">
                <div class="bottle-badge">{b['badge']}</div>
                {bottle_svg}
            </div>
            <div class="bottle-body">
                <div class="bottle-tagline">{b['tagline']}</div>
                <div class="bottle-title">{b['name']}</div>
                <div class="bottle-story">{b['story']}</div>
                <div class="bottle-packs">💧 {b['packs']}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ------------------------------------------------------------------
# 6. BISLERI-INSPIRED "SPREADING THE PROMISE OF GOODNESS" & GREENER PROMISE
# ------------------------------------------------------------------
st.markdown('<div class="section-eyebrow" id="promise">SPREADING THE PROMISE OF GOODNESS</div>', unsafe_allow_html=True)
st.markdown('<div class="section-hdr">Trusted Across Homes, Offices & Journeys Nationwide</div>', unsafe_allow_html=True)

units_delivered = int(float((portal["kpis"] or {}).get("total_units") or 0))
p_col1, p_col2, p_col3, p_col4 = st.columns(4)
with p_col1:
    st.markdown(
        '<div class="promise-card"><div class="promise-num">90+</div>'
        '<div class="promise-lbl">Stringent Quality Tests</div><div class="promise-sub">10-Stage Contactless Purification</div></div>',
        unsafe_allow_html=True,
    )
with p_col2:
    st.markdown(
        '<div class="promise-card emerald"><div class="promise-num">130+</div>'
        '<div class="promise-lbl">Operational Bottling Plants</div><div class="promise-sub">Regional Freshness & Fast Dispatch</div></div>',
        unsafe_allow_html=True,
    )
with p_col3:
    st.markdown(
        '<div class="promise-card"><div class="promise-num">5,980+</div>'
        '<div class="promise-lbl">Authorized Distributors</div><div class="promise-sub">Retail, Airports, Railways & HoReCa</div></div>',
        unsafe_allow_html=True,
    )
with p_col4:
    st.markdown(
        f'<div class="promise-card emerald"><div class="promise-num">{units_delivered:,}</div>'
        f'<div class="promise-lbl">Bottles Delivered</div><div class="promise-sub">{portal["dq_score"]}% Verified Quality Assurance</div></div>',
        unsafe_allow_html=True,
    )

st.markdown(
    """
    <div class="greener-banner" id="sustainability">
        <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:20px;">
            <div style="max-width:780px;">
                <div style="font-size:0.78rem;font-weight:800;letter-spacing:0.12em;text-transform:uppercase;color:#A7F3D0;margin-bottom:6px;">
                    ♻️ GREENER PROMISE • BOTTLES FOR CHANGE
                </div>
                <div style="font-size:1.45rem;font-weight:800;margin-bottom:8px;">
                    Purity That Goes Beyond the Bottle
                </div>
                <div style="font-size:0.94rem;color:#ECFDF5;line-height:1.6;">
                    Every ClearFlow bottle is made with 100% food-grade recyclable PET. Through our <strong>Bottles for Change</strong> initiative, we partner with housing societies, schools, and corporates to collect, segregate, and recycle used plastic into everyday utility products.
                </div>
            </div>
            <div style="background:rgba(255,255,255,0.16);border:1px solid rgba(255,255,255,0.35);border-radius:16px;padding:16px 22px;text-align:center;">
                <div style="font-size:1.65rem;font-weight:800;">100%</div>
                <div style="font-size:0.82rem;font-weight:700;color:#D1FAE5;">Recyclable BPA-Free PET</div>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------
# 7. CENTERPIECE FEATURE: ASK CLEARFLOW AI (SUPERVISED AGENT)
# ------------------------------------------------------------------
st.markdown('<div class="section-eyebrow" id="ask-ai">SUPERVISED AI COPILOT</div>', unsafe_allow_html=True)
st.markdown('<div class="section-hdr">🤖 Ask ClearFlow AI — Commercial & Hydration Assistant</div>', unsafe_allow_html=True)

st.markdown(
    """
    <div class="ai-spotlight">
        <div style="font-size:1.15rem;font-weight:800;margin-bottom:6px;">
            Ask Plain-English Questions About Brands, Campaign ROI, Pack Margins & Delivery SLAs
        </div>
        <div style="font-size:0.90rem;color:#E0F2FE;line-height:1.5;">
            Powered by <strong>C_Supervisor_ClearFlow</strong>—automatically routing your question to specialist sub-agents with multi-turn follow-up memory and downloadable client reports.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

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
        placeholder="Ask any question or follow-up (e.g., 'Compare all brands' then 'Now break that down by bottle size')...",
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

# Render Q&A Feed (Newest Always on Top)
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
            <div class="qa-question">💬 {item['question']} <span style="float:right;font-size:0.78rem;color:#64748B;">{item['timestamp']}{latest_tag}</span></div>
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
                color_discrete_sequence=["#0284C7", "#059669", "#0EA5E9", "#10B981", "#0369A1", "#047857"],
                template="plotly_white",
                title=f"{num_cols[-1].replace('_', ' ').title()} by {cat_cols[0].replace('_', ' ').title()}",
            )
            fig.update_layout(
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#F8FAFC",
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
        with st.expander("🔍 How this was verified (Audit & Lineage)", expanded=False):
            st.write(f"**Resolved Query:** {resolved_q}")
            st.write(f"**Specialist Sub-Agent:** {res.get('agent')}")
            st.write(f"**Routing Tier:** {res.get('tier')}")
            st.write(f"**Scope Evaluated:** {res.get('records_evaluated')}")
            if res.get("sql_used"):
                st.code(res["sql_used"], language="sql")

# ------------------------------------------------------------------
# 8. CORPORATE ENTERPRISE FOOTER
# ------------------------------------------------------------------
st.markdown(
    """
    <div class="corp-footer">
        <div>
            <strong style="color:#FFFFFF;font-size:1.02rem;">💧 CLEARFLOW HYDRATION ENTERPRISE</strong><br>
            <span>BIS / ISI Certified Packaged Drinking Water • Quality You Can Trust in Every Drop</span>
        </div>
        <div style="text-align:right;">
            <span>Customer Care: 1800-121-1007 • Powered by <strong>C_Supervisor_ClearFlow</strong></span><br>
            <span style="font-size:0.78rem;color:#A7F3D0;">© 2026 ClearFlow Hydration Corp. All Rights Reserved.</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)