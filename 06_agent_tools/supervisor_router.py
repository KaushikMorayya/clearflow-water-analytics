import re
import time
import requests


class ClearFlowSupervisor:
    """
    3-Tier Deterministic Multi-Agent Supervisor for CLEARFLOW Packaged Drinking Water.
    Tier 1: Entity & KPI Canonicalizer + <0.1s Out-of-Scope Guardrail
    Tier 2: Deterministic UC Function / Semantic View Fast-Path Router
    Tier 3: Databricks Genie Space Conversation API Fallback
    """

    BRAND_ALIASES = {
        "bisleri": "Bisleri",
        "kinley": "Kinley",
        "aquafina": "Aquafina",
        "himalayan": "Himalayan",
        "vedica": "Vedica",
        "bailley": "Bailley",
        "rail neer": "Rail Neer",
        "railneer": "Rail Neer",
        "tata copper": "Tata Copper+",
        "tata copper+": "Tata Copper+",
        "clearflow": "Clearflow Reserve",
        "clearflow reserve": "Clearflow Reserve",
    }

    OUT_OF_SCOPE_PATTERNS = [
        r"\b(poem|joke|story|song|lyrics|recipe|weather|cricket|movie|stock price|bitcoin|crypto)\b",
        r"\b(write code|python script|java|html|css|translate)\b",
    ]

    def __init__(self, databricks_host: str, databricks_token: str, warehouse_id: str, genie_space_id: str):
        self.host = databricks_host.rstrip("/")
        self.token = databricks_token
        self.warehouse_id = warehouse_id
        self.genie_space_id = genie_space_id
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
        }

    # ------------------------------------------------------------------
    # TIER 1: CANONICALIZER & GUARDRAIL
    # ------------------------------------------------------------------
    def _normalize_prompt(self, prompt: str) -> tuple[str, str | None]:
        clean = prompt.strip()
        lower = clean.lower()

        detected_brand = None
        for alias, canonical in sorted(self.BRAND_ALIASES.items(), key=lambda x: -len(x[0])):
            if alias in lower:
                detected_brand = canonical
                clean = re.sub(re.escape(alias), canonical, clean, flags=re.IGNORECASE)
                break

        # Canonicalize business synonyms
        synonyms = {
            r"\bad spend\b": "marketing_spend",
            r"\bturnover\b": "net_revenue",
            r"\bsales revenue\b": "net_revenue",
            r"\bprofit margin\b": "net_profit",
            r"\bturnaround time\b": "delivery_days",
            r"\bshipping time\b": "delivery_days",
        }
        for pattern, replacement in synonyms.items():
            clean = re.sub(pattern, replacement, clean, flags=re.IGNORECASE)

        return clean, detected_brand

    def _is_out_of_scope(self, prompt: str) -> bool:
        lower = prompt.lower()
        domain_terms = [
            "water", "bottle", "brand", "campaign", "roi", "roas", "revenue", "profit",
            "margin", "delivery", "delay", "sla", "region", "city", "state", "channel",
            "sales", "units", "marketing", "spend", "cost", "price", "rating", "return",
            "bisleri", "kinley", "aquafina", "himalayan", "vedica", "bailley", "rail neer",
            "tata", "clearflow", "200ml", "500ml", "1000ml", "2000ml", "1l", "2l", "pack"
        ]
        if any(term in lower for term in domain_terms):
            return False
        return any(re.search(pat, lower) for pat in self.OUT_OF_SCOPE_PATTERNS)

    # ------------------------------------------------------------------
    # SAFE DATABRICKS SQL EXECUTION HELPER
    # ------------------------------------------------------------------
    def _execute_sql(self, sql_query: str) -> list[dict]:
        url = f"{self.host}/api/2.0/sql/statements"
        payload = {
            "warehouse_id": self.warehouse_id,
            "statement": sql_query,
            "wait_timeout": "30s",
            "disposition": "INLINE",
            "format": "JSON_ARRAY",
        }
        resp = requests.post(url, headers=self.headers, json=payload, timeout=45)
        resp.raise_for_status()
        data = resp.json()

        status = data.get("status", {})
        state = status.get("state")

        # Poll if statement is still running
        statement_id = data.get("statement_id")
        attempts = 0
        while state in ("PENDING", "RUNNING") and attempts < 15:
            time.sleep(1.5)
            poll = requests.get(f"{url}/{statement_id}", headers=self.headers, timeout=30)
            poll.raise_for_status()
            data = poll.json()
            status = data.get("status", {})
            state = status.get("state")
            attempts += 1

        if state != "SUCCEEDED":
            err_obj = status.get("error") or {}
            err_msg = err_obj.get("message") or f"SQL execution ended in state: {state}"
            raise RuntimeError(err_msg)

        cols = [c["name"] for c in data.get("manifest", {}).get("schema", {}).get("columns", [])]
        raw_rows = data.get("result", {}).get("data_array") or []
        return [dict(zip(cols, row)) for row in raw_rows]

    # ------------------------------------------------------------------
    # TIER 2: DETERMINISTIC SPECIALIST SUB-AGENTS
    # ------------------------------------------------------------------
    def _run_campaign_roi_agent(self, brand: str | None) -> dict:
        brand_filter = f"WHERE brand = '{brand}'" if brand else ""
        sql = f"""
        SELECT
            campaign_name,
            brand,
            sales_channel,
            ROUND(SUM(net_revenue), 2) AS net_revenue,
            ROUND(SUM(net_profit), 2) AS net_profit,
            ROUND(SUM(marketing_spend), 2) AS marketing_spend,
            ROUND((SUM(net_profit) / NULLIF(SUM(marketing_spend), 0)) * 100, 2) AS roi_pct,
            ROUND(SUM(net_revenue) / NULLIF(SUM(marketing_spend), 0), 2) AS roas_x,
            ROUND(PERCENTILE_APPROX(net_revenue, 0.5), 2) AS median_order_revenue
        FROM clearflow.semantic_schema.vw_water_performance
        {brand_filter}
        GROUP BY campaign_name, brand, sales_channel
        ORDER BY roi_pct DESC
        LIMIT 10
        """
        rows = self._execute_sql(sql)
        if not rows:
            return {
                "summary": "No campaign performance records matched your filter.",
                "agent": "Campaign ROI Evaluator",
                "tier": "Tier 2 • Deterministic Semantic Engine",
                "records_evaluated": "0 segments",
                "rows": [],
            }

        top = rows[0]
        scope_label = brand if brand else "All Portfolio Brands"
        summary = (
            f"**Campaign ROI Audit ({scope_label}):** Evaluated top **{len(rows)}** campaign segments. "
            f"The top performer is **{top['campaign_name']}** (**{top['brand']}** via {top['sales_channel']}) "
            f"generating **₹{float(top['net_profit']):,.2f}** in net profit at **{float(top['roi_pct']):,.2f}% ROI** "
            f"(**{float(top['roas_x']):,.2f}x ROAS**), with a skew-protected median order revenue of **₹{float(top['median_order_revenue']):,.2f}**."
        )
        return {
            "summary": summary,
            "agent": "Campaign ROI Evaluator",
            "tier": "Tier 2 • Deterministic Semantic Engine",
            "records_evaluated": f"Top {len(rows)} campaign segments across {scope_label}",
            "rows": rows,
        }

    def _run_unit_economics_agent(self, brand: str | None) -> dict:
        brand_filter = f"WHERE brand = '{brand}'" if brand else ""
        sql = f"""
        SELECT
            bottle_size_ml,
            COUNT(*) AS order_count,
            SUM(sales_units) AS total_bottles_sold,
            ROUND(SUM(net_revenue), 2) AS total_net_revenue,
            ROUND(SUM(net_profit), 2) AS total_net_profit,
            ROUND((SUM(net_profit) / NULLIF(SUM(net_revenue), 0)) * 100, 2) AS net_margin_pct,
            ROUND(SUM(net_profit) / NULLIF(SUM(sales_units), 0), 2) AS profit_per_bottle_inr
        FROM clearflow.semantic_schema.vw_water_performance
        {brand_filter}
        GROUP BY bottle_size_ml
        ORDER BY net_margin_pct DESC
        """
        rows = self._execute_sql(sql)
        top = rows[0]
        scope_label = brand if brand else "All Portfolio Brands"
        summary = (
            f"**Bottle Pack-Size Unit Economics ({scope_label}):** Across all pack formats, the **{top['bottle_size_ml']}ml** bottle delivers "
            f"the strongest net margin at **{float(top['net_margin_pct']):,.2f}%** (**₹{float(top['profit_per_bottle_inr']):,.2f}** profit per bottle), "
            f"generating **₹{float(top['total_net_profit']):,.2f}** in total net profit across **{int(float(top['total_bottles_sold'])):,}** units sold."
        )
        return {
            "summary": summary,
            "agent": "Unit Economics & Margin Auditor",
            "tier": "Tier 2 • Deterministic Semantic Engine",
            "records_evaluated": f"{len(rows)} pack formats across {scope_label}",
            "rows": rows,
        }

    def _run_logistics_sla_agent(self, brand: str | None) -> dict:
        brand_filter = f"WHERE brand = '{brand}'" if brand else ""
        sql = f"""
        SELECT
            region,
            state,
            COUNT(*) AS total_shipments,
            ROUND(AVG(delivery_days), 2) AS avg_delivery_days,
            ROUND(SUM(CASE WHEN delivery_days <= 3 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS on_time_sla_pct,
            ROUND(SUM(net_revenue), 2) AS region_net_revenue
        FROM clearflow.semantic_schema.vw_water_performance
        {brand_filter}
        GROUP BY region, state
        ORDER BY avg_delivery_days DESC
        LIMIT 10
        """
        rows = self._execute_sql(sql)
        slowest = rows[0]
        summary = (
            f"**Supply Chain & Delivery SLA Audit:** Highest transit delays occur in **{slowest['state']} ({slowest['region']})** "
            f"with an average lead time of **{float(slowest['avg_delivery_days']):,.2f} days** and an on-time SLA rate of "
            f"**{float(slowest['on_time_sla_pct']):,.2f}%** across **{int(float(slowest['total_shipments'])):,}** shipments."
        )
        return {
            "summary": summary,
            "agent": "Logistics & SLA Optimizer",
            "tier": "Tier 2 • Deterministic Semantic Engine",
            "records_evaluated": f"Top {len(rows)} regional transit corridors",
            "rows": rows,
        }

    def _run_brand_leaderboard_agent(self) -> dict:
        sql = """
        SELECT
            brand,
            SUM(sales_units) AS total_bottles_sold,
            ROUND(SUM(net_revenue), 2) AS net_revenue,
            ROUND(SUM(net_profit), 2) AS net_profit,
            ROUND((SUM(net_profit) / NULLIF(SUM(net_revenue), 0)) * 100, 2) AS net_margin_pct,
            ROUND((SUM(net_profit) / NULLIF(SUM(marketing_spend), 0)) * 100, 2) AS marketing_roi_pct
        FROM clearflow.semantic_schema.vw_water_performance
        GROUP BY brand
        ORDER BY net_revenue DESC
        """
        rows = self._execute_sql(sql)
        leader = rows[0]
        summary = (
            f"**National Brand Performance Leaderboard:** **{leader['brand']}** leads the ClearFlow portfolio with "
            f"**₹{float(leader['net_revenue']):,.2f}** in net revenue and **₹{float(leader['net_profit']):,.2f}** in net profit "
            f"(**{float(leader['net_margin_pct']):,.2f}%** net margin across **{int(float(leader['total_bottles_sold'])):,}** bottles sold)."
        )
        return {
            "summary": summary,
            "agent": "Commercial Brand Analyst",
            "tier": "Tier 2 • Deterministic Semantic Engine",
            "records_evaluated": f"All {len(rows)} active water brands",
            "rows": rows,
        }

    # ------------------------------------------------------------------
    # TIER 3: GENIE CONVERSATION API FALLBACK
    # ------------------------------------------------------------------
    def _run_genie_fallback(self, normalized_prompt: str) -> dict:
        start_url = f"{self.host}/api/2.0/genie/spaces/{self.genie_space_id}/start-conversation"
        r = requests.post(start_url, headers=self.headers, json={"content": normalized_prompt}, timeout=30)
        r.raise_for_status()
        payload = r.json()

        conv_id = payload["conversation"]["id"]
        msg_id = payload["message"]["id"]
        poll_url = f"{self.host}/api/2.0/genie/spaces/{self.genie_space_id}/conversations/{conv_id}/messages/{msg_id}"

        msg_data = payload["message"]
        for _ in range(25):
            status = msg_data.get("status")
            if status == "COMPLETED":
                break
            if status in ("FAILED", "CANCELLED"):
                err = msg_data.get("error", {}).get("message", "Genie could not complete the query.")
                raise RuntimeError(err)
            time.sleep(2.0)
            poll = requests.get(poll_url, headers=self.headers, timeout=30)
            poll.raise_for_status()
            msg_data = poll.json()

        attachments = msg_data.get("attachments") or []
        text_parts = []
        rows = []
        for att in attachments:
            if att.get("text", {}).get("content"):
                text_parts.append(att["text"]["content"])
            if att.get("query", {}).get("query"):
                try:
                    rows = self._execute_sql(att["query"]["query"])
                except Exception:
                    rows = []

        summary = "\n\n".join(text_parts) if text_parts else "Commercial analysis completed from ClearFlow governed records."
        return {
            "summary": summary,
            "agent": "ClearFlow Commercial Intelligence Analyst",
            "tier": "Tier 3 • Governed Genie Reasoning",
            "records_evaluated": "Governed ClearFlow Semantic Layer",
            "rows": rows,
        }

    # ------------------------------------------------------------------
    # MASTER ENTRYPOINT
    # ------------------------------------------------------------------
    def ask(self, user_prompt: str) -> dict:
        if self._is_out_of_scope(user_prompt):
            return {
                "summary": (
                    "I am the **ClearFlow Commercial & Hydration Assistant**. I can help with questions about "
                    "**water brand revenue, marketing campaign ROI, bottle pack-size margins, and regional delivery performance**."
                ),
                "agent": "Domain Guardrail",
                "tier": "Tier 1 • Instant Guardrail (<0.1s)",
                "records_evaluated": "0 records (Out-of-scope blocked)",
                "rows": [],
            }

        normalized, brand = self._normalize_prompt(user_prompt)
        lower = normalized.lower()

        if any(k in lower for k in ["roi", "roas", "campaign", "marketing_spend", "ad ", "promotion"]):
            return self._run_campaign_roi_agent(brand)

        if any(k in lower for k in ["bottle", "size", "ml", "margin", "unit", "profit per", "pack"]):
            return self._run_unit_economics_agent(brand)

        if any(k in lower for k in ["delivery", "delay", "sla", "shipping", "transit", "late", "logistics"]):
            return self._run_logistics_sla_agent(brand)

        if any(k in lower for k in ["compare", "all brand", "leaderboard", "ranking", "top brand", "best brand"]):
            return self._run_brand_leaderboard_agent()

        return self._run_genie_fallback(normalized)