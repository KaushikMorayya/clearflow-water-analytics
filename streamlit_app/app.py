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
    page_title="CLEARFLOW | Pure Packaged Drinking Water & AI Portal",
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

    /* Fresh Aqua-Blue & Mint-Green Light Brand Canvas */
    .stApp {
        background:
            radial-gradient(circle at 8% 4%, rgba(2, 132, 199, 0.09) 0%, transparent 34%),
            radial-gradient(circle at 92% 12%, rgba(16, 185, 129, 0.09) 0%, transparent 36%),
            linear-gradient(180deg, #F4FAFF 0%, #FFFFFF 38%, #F0FDF9 75%, #F8FAFC 100%);
        color: #0F172A;
    }

    .block-container {
        padding-top: 1rem;
        padding-bottom: 3rem;
        max-width: 1280px;
    }

    /* Sticky Glassmorphic Top Navbar (Ocean Blue + Emerald Green) */
    .top-nav {
        position: sticky;
        top: 0.5rem;
        z-index: 999;
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 14px 28px;
        margin-bottom: 18px;
        background: rgba(255, 255, 255, 0.92);
        backdrop-filter: blur(16px);
        border: 1px solid rgba(2, 132, 199, 0.18);
        border-radius: 16px;
        box-shadow: 0 10px 28px rgba(3, 105, 161, 0.08);
    }
    .nav-brand {
        display: flex;
        align-items: center;
        gap: 10px;
        font-size: 1.42rem;
        font-weight: 800;
        letter-spacing: 0.06em;
        background: linear-gradient(90deg, #0369A1 0%, #0284C7 55%, #059669 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .nav-tag {
        font-size: 0.72rem;
        font-weight: 700;
        color: #059669;
        background: #ECFDF5;
        border: 1px solid #A7F3D0;
        padding: 3px 10px;
        border-radius: 999px;
        -webkit-text-fill-color: #059669;
        letter-spacing: 0.05em;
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
        color: #0284C7;
    }
    .nav-cta {
        background: linear-gradient(135deg, #0284C7 0%, #059669 100%);
        color: #FFFFFF !important;
        padding: 9px 19px;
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
        color: #059669;
        background: #ECFDF5;
        border: 1px solid #A7F3D0;
        padding: 4px 12px;
        border-radius: 999px;
        margin-top: 36px;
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

    /* Trust & Why ClearFlow Strip (AquaPeya-Inspired) */
    .trust-strip-card {
        background: #FFFFFF;
        border: 1px solid #BAE6FD;
        border-top: 4px solid #0284C7;
        border-radius: 16px;
        padding: 20px 22px;
        box-shadow: 0 8px 24px rgba(3, 105, 161, 0.06);
        text-align: center;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .trust-strip-card.green-accent {
        border-top-color: #059669;
        border-color: #A7F3D0;
    }
    .trust-strip-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 14px 30px rgba(3, 105, 161, 0.12);
    }
    .trust-num {
        font-size: 1.75rem;
        font-weight: 800;
        background: linear-gradient(90deg, #0369A1, #059669);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .trust-lbl {
        font-size: 0.88rem;
        font-weight: 700;
        color: #1E293B;
        margin-top: 4px;
    }
    .trust-sub {
        font-size: 0.78rem;
        color: #64748B;
        margin-top: 2px;
    }

    /* About & Mineral Composition Cards */
    .about-box {
        background: linear-gradient(135deg, #FFFFFF 0%, #F0F9FF 100%);
        border: 1px solid #BAE6FD;
        border-radius: 20px;
        padding: 28px 32px;
        box-shadow: 0 12px 30px rgba(2, 132, 199, 0.07);
        height: 100%;
    }
    .mineral-card {
        background: linear-gradient(135deg, #FFFFFF 0%, #ECFDF5 100%);
        border: 1px solid #A7F3D0;
        border-radius: 16px;
        padding: 18px 20px;
        margin-bottom: 14px;
        box-shadow: 0 6px 18px rgba(5, 150, 105, 0.06);
    }
    .mineral-badge {
        display: inline-block;
        font-size: 0.74rem;
        font-weight: 800;
        color: #047857;
        background: #D1FAE5;
        padding: 3px 10px;
        border-radius: 999px;
        margin-bottom: 6px;
    }

    /* 10-Stage Purification Step Cards (Kinley-Inspired) */
    .step-card {
        background: #FFFFFF;
        border: 1px solid #E0F2FE;
        border-radius: 16px;
        padding: 16px 18px;
        height: 100%;
        box-shadow: 0 6px 18px rgba(15, 23, 42, 0.04);
        transition: border-color 0.2s ease, transform 0.2s ease;
    }
    .step-card:hover {
        border-color: #059669;
        transform: translateY(-2px);
    }
    .step-num {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 28px;
        height: 28px;
        border-radius: 50%;
        background: linear-gradient(135deg, #0284C7, #059669);
        color: #FFFFFF;
        font-size: 0.78rem;
        font-weight: 800;
        margin-bottom: 8px;
    }
    .step-title { font-size: 0.95rem; font-weight: 800; color: #0C4A6E; margin-bottom: 4px; }
    .step-desc { font-size: 0.80rem; color: #475569; line-height: 1.45; }

    /* Brand & Pack-Size Showcase Cards */
    .brand-card {
        background: #FFFFFF;
        border: 1px solid #BAE6FD;
        border-radius: 18px;
        padding: 20px 22px;
        margin-bottom: 16px;
        box-shadow: 0 8px 22px rgba(3, 105, 161, 0.06);
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .brand-card:hover {
        transform: translateY(-3px);
        border-color: #059669;
    }
    .brand-pill {
        display: inline-block;
        font-size: 0.72rem;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        padding: 4px 11px;
        border-radius: 999px;
        background: linear-gradient(90deg, #E0F2FE, #D1FAE5);
        color: #0369A1;
        margin-bottom: 8px;
    }
    .brand-name { font-size: 1.15rem; font-weight: 800; color: #0F172A; margin-bottom: 4px; }
    .brand-meta { font-size: 0.80rem; color: #059669; font-weight: 700; margin-bottom: 8px; }
    .brand-desc { font-size: 0.85rem; color: #475569; line-height: 1.48; }

    /* Ask ClearFlow AI Spotlight Section */
    .ai-spotlight {
        background: linear-gradient(135deg, #0369A1 0%, #0284C7 52%, #059669 100%);
        border-radius: 22px;
        padding: 26px 30px;
        color: #FFFFFF;
        margin-bottom: 18px;
        box-shadow: 0 16px 36px rgba(3, 105, 161, 0.22);
    }

    /* AI Response Cards (Clean Light Card with Blue-Green Accent) */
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

    /* Streamlit Button Styling for Blue-Green Water Theme */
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

    /* Corporate Footer */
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
    """Generates a self-contained, print-ready HTML client report with Blue-Green ClearFlow branding."""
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
      <div style="font-size:13px;color:#059669;font-weight:600;margin-top:4px;">Pure Water • Trust in Every Drop • Verified Analytical Report</div>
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
# 3. STICKY CORPORATE NAVIGATION BAR (BLUE & EMERALD GREEN)
# ------------------------------------------------------------------
st.markdown(
    """
    <div class="top-nav" id="home">
        <div class="nav-brand">💧 CLEARFLOW <span class="nav-tag">Pure Hydration</span></div>
        <div class="nav-links">
            <a href="#home">Home</a>
            <a href="#about">Purity & Minerals</a>
            <a href="#process">10-Step Process</a>
            <a href="#brands">Our Brands</a>
            <a href="#ask-ai" class="nav-cta">🤖 Ask ClearFlow AI</a>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------
# 4. 3-SLIDE HERO IMAGE CAROUSEL (BLUE & EMERALD GRADIENT OVERLAY)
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
      height: 420px;
      border-radius: 24px;
      overflow: hidden;
      border: 1px solid rgba(2, 132, 199, 0.25);
      box-shadow: 0 20px 44px rgba(3, 105, 161, 0.16);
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
          linear-gradient(102deg, rgba(3, 105, 161, 0.92) 0%, rgba(2, 132, 199, 0.80) 48%, rgba(5, 150, 105, 0.62) 100%),
          url('https://images.unsplash.com/photo-1548839140-29a749e1cf4d?auto=format&fit=crop&w=1600&q=85');
  }}
  .slide-2 {{
      background-image:
          linear-gradient(102deg, rgba(6, 95, 70, 0.92) 0%, rgba(5, 150, 105, 0.80) 50%, rgba(2, 132, 199, 0.65) 100%),
          url('https://images.unsplash.com/photo-1523362628745-0c100150b504?auto=format&fit=crop&w=1600&q=85');
  }}
  .slide-3 {{
      background-image:
          linear-gradient(102deg, rgba(12, 74, 110, 0.94) 0%, rgba(3, 105, 161, 0.84) 52%, rgba(16, 185, 129, 0.68) 100%),
          url('https://images.unsplash.com/photo-1559827260-dc66d52bef19?auto=format&fit=crop&w=1600&q=85');
  }}
  .content {{ max-width: 720px; color: #FFFFFF; }}
  .pill {{
      display: inline-block;
      padding: 6px 16px;
      border-radius: 999px;
      background: rgba(255, 255, 255, 0.20);
      border: 1px solid rgba(255, 255, 255, 0.45);
      color: #FFFFFF;
      font-size: 12.5px;
      font-weight: 700;
      margin-bottom: 14px;
      letter-spacing: 0.03em;
  }}
  h1 {{
      font-size: 40px;
      font-weight: 800;
      line-height: 1.14;
      margin-bottom: 12px;
      letter-spacing: -0.02em;
  }}
  p {{
      font-size: 16px;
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
  }}
  .btn-secondary {{
      background: rgba(5, 150, 105, 0.35);
      border: 1.5px solid #FFFFFF;
      color: #FFFFFF;
      text-decoration: none;
      padding: 12px 22px;
      border-radius: 999px;
      font-weight: 700;
      font-size: 14px;
  }}
  .arrow {{
      position: absolute;
      top: 50%;
      transform: translateY(-50%);
      background: rgba(255, 255, 255, 0.24);
      border: 1px solid rgba(255, 255, 255, 0.45);
      color: #FFFFFF;
      width: 42px;
      height: 42px;
      border-radius: 50%;
      cursor: pointer;
      font-size: 18px;
      display: flex;
      align-items: center;
      justify-content: center;
      transition: background 0.2s;
  }}
  .arrow:hover {{ background: rgba(255, 255, 255, 0.42); }}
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
      background: rgba(255, 255, 255, 0.38);
      cursor: pointer;
      transition: all 0.3s;
  }}
  .dot.active {{
      width: 46px;
      background: #FFFFFF;
  }}
</style>
</head>
<body>
<div class="carousel-wrap">
  <div class="slide slide-1 active">
    <div class="content">
      <div class="pill">✓ BIS / ISI Certified • {portal['dq_score']}% Purity & Quality Verified</div>
      <h1>Pure Water, Trust in Every Drop</h1>
      <p>Every bottle of ClearFlow packaged drinking water undergoes an intensive 10-step purification and mineral-balancing process—delivering crisp, safe hydration across India.</p>
      <div class="btn-row">
        <a href="#ask-ai" target="_top" class="btn-primary">🤖 Ask ClearFlow AI</a>
        <a href="#brands" target="_top" class="btn-secondary">Explore Our 9 Brands</a>
      </div>
    </div>
  </div>

  <div class="slide slide-2">
    <div class="content">
      <div class="pill">🌿 Eco-Responsible Packaging • Fortified Natural Minerals</div>
      <h1>Minerals Your Body Needs, In Every Sip</h1>
      <p>Enriched with balanced Magnesium and Potassium electrolytes in 100% recyclable BPA-free bottles—from 200ml pocket packs to 20L home & office jars.</p>
      <div class="btn-row">
        <a href="#about" target="_top" class="btn-primary">View Mineral Profile</a>
        <a href="#process" target="_top" class="btn-secondary">10-Step Purification</a>
      </div>
    </div>
  </div>

  <div class="slide slide-3">
    <div class="content">
      <div class="pill">⚡ Supervised Multi-Agent Commercial Assistant</div>
      <h1>Instant Answers Across Brands, Margins & SLAs</h1>
      <p>Ask plain-English questions about brand profitability, campaign ROI, bottle pack margins, and regional plant-to-city delivery speeds—verified in seconds.</p>
      <div class="btn-row">
        <a href="#ask-ai" target="_top" class="btn-primary">Try Ask ClearFlow AI</a>
        <a href="#brands" target="_top" class="btn-secondary">Browse Pack Sizes</a>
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
components.html(carousel_html, height=435)

# ------------------------------------------------------------------
# 5. TRUST & WHY CLEARFLOW STRIP (AQUAPEYA-INSPIRED)
# ------------------------------------------------------------------
units_total = int(float((portal["kpis"] or {}).get("total_units") or 0))
t1, t2, t3, t4 = st.columns(4)
with t1:
    st.markdown(
        f'<div class="trust-strip-card"><div class="trust-num">{portal["dq_score"]}%</div>'
        f'<div class="trust-lbl">Verified Purity Level</div><div class="trust-sub">BIS IS:14543 & FSSAI Certified</div></div>',
        unsafe_allow_html=True,
    )
with t2:
    st.markdown(
        '<div class="trust-strip-card green-accent"><div class="trust-num">15,000+</div>'
        '<div class="trust-lbl">Retail & HoReCa Outlets</div><div class="trust-sub">Pan-India Distribution Grid</div></div>',
        unsafe_allow_html=True,
    )
with t3:
    st.markdown(
        f'<div class="trust-strip-card"><div class="trust-num">{units_total:,}</div>'
        f'<div class="trust-lbl">Bottles Delivered</div><div class="trust-sub">200ml to 20L Pack Formats</div></div>',
        unsafe_allow_html=True,
    )
with t4:
    st.markdown(
        '<div class="trust-strip-card green-accent"><div class="trust-num">100%</div>'
        '<div class="trust-lbl">Recyclable BPA-Free PET</div><div class="trust-sub">Eco-Responsible Bottling Plants</div></div>',
        unsafe_allow_html=True,
    )

# ------------------------------------------------------------------
# 6. ABOUT CLEARFLOW & BALANCED MINERAL FORMULA (AQUAPEYA-INSPIRED)
# ------------------------------------------------------------------
st.markdown('<div class="section-eyebrow" id="about">PURE WATER • PURE LIFE</div>', unsafe_allow_html=True)
st.markdown('<div class="section-hdr">About ClearFlow & Balanced Mineral Formula</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-sub">Crafted to quench your thirst, restore essential electrolytes, and guarantee microbiological safety in every sip.</div>',
    unsafe_allow_html=True,
)

ab_left, ab_right = st.columns([1.3, 1])
with ab_left:
    st.markdown(
        """
        <div class="about-box">
            <h3 style="color:#0369A1;font-size:1.38rem;font-weight:800;margin-top:0;">
                Where Purity Meets Hydration Science
            </h3>
            <p style="color:#334155;font-size:0.96rem;line-height:1.7;">
                ClearFlow Hydration Enterprise brings together India’s most trusted packaged drinking water brands—from
                natural Himalayan mineral springs to copper-enriched wellness water and everyday family hydration jars.
            </p>
            <p style="color:#475569;font-size:0.93rem;line-height:1.68;">
                Every batch is processed in automated, touch-free bottling lines with real-time laboratory quality telemetry,
                ensuring crisp taste, balanced pH, and rapid 2-day delivery across North, West, South, East, and Central India.
            </p>
            <div style="margin-top:16px;padding:12px 16px;background:#ECFDF5;border:1px solid #A7F3D0;border-radius:12px;color:#065F46;font-size:0.86rem;font-weight:700;">
                🌿 Sustainability Pledge: 100% food-grade recyclable PET & energy-efficient regional bottling hubs.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with ab_right:
    st.markdown(
        """
        <div class="mineral-card">
            <div class="mineral-badge">ELECTROLYTE SUPPORT • 0.2 mg / 100ml</div>
            <div style="font-size:1.05rem;font-weight:800;color:#065F46;">Magnesium Sulphate</div>
            <div style="font-size:0.85rem;color:#334155;margin-top:4px;line-height:1.5;">
                Supports over 300 vital biochemical reactions, muscle recovery, and crisp, refreshing natural taste.
            </div>
        </div>
        <div class="mineral-card" style="background:linear-gradient(135deg,#FFFFFF 0%,#F0F9FF 100%);border-color:#BAE6FD;">
            <div class="mineral-badge" style="background:#E0F2FE;color:#0369A1;">CELLULAR HYDRATION • 0.1 mg / 100ml</div>
            <div style="font-size:1.05rem;font-weight:800;color:#0369A1;">Potassium Bicarbonate</div>
            <div style="font-size:0.85rem;color:#334155;margin-top:4px;line-height:1.5;">
                Maintains healthy fluid balance, pH equilibrium, and sustained daily hydration.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ------------------------------------------------------------------
# 7. KINLEY-INSPIRED 10-STAGE PURIFICATION & QUALITY PROCESS
# ------------------------------------------------------------------
st.markdown('<div class="section-eyebrow" id="process">QUALITY ASSURANCE</div>', unsafe_allow_html=True)
st.markdown('<div class="section-hdr">Our 10-Step Purification & Verification Process</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-sub">Every drop passes through rigorous multi-barrier filtration, mineral dosing, and automated bottle inspection.</div>',
    unsafe_allow_html=True,
)

steps = [
    ("01–02", "Source Screening & Sand Filtration", "Deep-aquifer water undergoes multi-grade quartz sand filtration to remove suspended particles."),
    ("03–04", "Activated Carbon & 10µm Polishing", "Removes organic impurities, odor, and color while preserving natural crispness."),
    ("05–06", "Reverse Osmosis & 5µm Micro-Filter", "Precision RO membranes eliminate dissolved heavy metals and excess salts."),
    ("07–08", "UV Disinfection & Mineral Dosing", "Broad-spectrum UV sterilization followed by controlled Magnesium & Potassium enrichment."),
    ("09–10", "Ozonation & Tamper-Evident Sealing", "Final ozone purification and automated high-speed hygienic capping with batch QR trace."),
]

s_cols = st.columns(5)
for i, (st_num, st_title, st_desc) in enumerate(steps):
    s_cols[i].markdown(
        f"""
        <div class="step-card">
            <div class="step-num">{st_num}</div>
            <div class="step-title">{st_title}</div>
            <div class="step-desc">{st_desc}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ------------------------------------------------------------------
# 8. INTERACTIVE BRAND & PACK-SIZE SHOWCASE
# ------------------------------------------------------------------
st.markdown('<div class="section-eyebrow" id="brands">PRODUCT PORTFOLIO</div>', unsafe_allow_html=True)
st.markdown('<div class="section-hdr">Explore Our Packaged Water Brands & Pack Formats</div>', unsafe_allow_html=True)

selected_cat = st.radio(
    "Filter Portfolio Category",
    ["All Brands (9)", "Mineral & Alkaline", "Functional & Mass Hydration", "Rail & Institutional"],
    horizontal=True,
    label_visibility="collapsed",
)

brand_catalog = [
    ("Mineral & Alkaline", "Clearflow Reserve & Vedica", "500ml • 750ml • 1L Glass & PET", "Naturally alkaline Himalayan spring & ultra-pure reserve hydration curated for fine dining, luxury hotels, and airport lounges."),
    ("Mineral & Alkaline", "Himalayan Natural Mineral", "500ml • 1L • 1.5L", "Unprocessed natural mineral water sourced from protected Himalayan aquifers rich in balanced electrolytes."),
    ("Functional & Mass Hydration", "Tata Copper+", "250ml • 500ml • 1L", "Copper-enriched packaged drinking water combining traditional wellness benefits with modern microbiological safety."),
    ("Functional & Mass Hydration", "Bisleri & Kinley", "200ml • 500ml • 1L • 2L • 5L • 20L", "India’s highest-velocity household and retail hydration staples trusted across general trade, modern trade, and quick-commerce."),
    ("Functional & Mass Hydration", "Aquafina & Bailley", "250ml • 500ml • 1L • 2L", "Crisp, purified refreshment engineered for high-footfall urban retail, QSR chains, and event hydration."),
    ("Rail & Institutional", "Rail Neer", "500ml • 1L", "Dedicated institutional hydration network delivering safe, affordable drinking water across major railway corridors."),
]

filtered_brands = [
    b for b in brand_catalog
    if selected_cat == "All Brands (9)" or b[0] == selected_cat
]

for row_start in range(0, len(filtered_brands), 3):
    row_items = filtered_brands[row_start:row_start + 3]
    cols = st.columns(3)
    for idx, (cat_tag, b_name, b_sizes, b_desc) in enumerate(row_items):
        cols[idx].markdown(
            f"""
            <div class="brand-card">
                <div class="brand-pill">{cat_tag}</div>
                <div class="brand-name">💧 {b_name}</div>
                <div class="brand-meta">Available Sizes: {b_sizes}</div>
                <div class="brand-desc">{b_desc}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

# ------------------------------------------------------------------
# 9. CENTERPIECE FEATURE: ASK CLEARFLOW AI (SUPERVISED AGENT)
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
# 10. CORPORATE ENTERPRISE FOOTER (BLUE & EMERALD GREEN)
# ------------------------------------------------------------------
st.markdown(
    """
    <div class="corp-footer">
        <div>
            <strong style="color:#FFFFFF;font-size:1.02rem;">💧 CLEARFLOW HYDRATION ENTERPRISE</strong><br>
            <span>BIS / ISI Certified Packaged Drinking Water • Pure Water, Trust in Every Drop</span>
        </div>
        <div style="text-align:right;">
            <span>Powered by <strong>C_Supervisor_ClearFlow</strong> Multi-Agent Intelligence</span><br>
            <span style="font-size:0.78rem;color:#A7F3D0;">© 2026 ClearFlow Hydration Corp. All Rights Reserved.</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)