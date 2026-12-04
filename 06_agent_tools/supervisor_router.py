import re
import json
import time
import hashlib
import difflib
import requests


class ClearFlowSupervisor:
    """
    C_Supervisor_ClearFlow: Semantic LLM-Routed Multi-Agent Supervisor for CLEARFLOW.
    Uses Databricks Foundation Model intent classification (with fuzzy fallback) to route
    across 3 physical Genie Sub-Agents + 3 deterministic Unity Catalog Functions:
      - Sub-Agent 1: ClearFlow_Campaign_ROI_Agent (01f1eae0e66c109da5b7f3fc10295486)
      - Sub-Agent 2: ClearFlow_Unit_Economics_Agent (01f1efbcde1213da851f1f246256df3c)
      - Sub-Agent 3: ClearFlow_Logistics_SLA_Agent (01f1efbd4b561a92916bbfac236131ac)
    """

    SUB_AGENT_SPACES = {
        "campaign": {
            "name": "ClearFlow_Campaign_ROI_Agent",
            "space_id": "01f1eae0e66c109da5b7f3fc10295486",
        },
        "unit_econ": {
            "name": "ClearFlow_Unit_Economics_Agent",
            "space_id": "01f1efbcde1213da851f1f246256df3c",
        },
        "logistics": {
            "name": "ClearFlow_Logistics_SLA_Agent",
            "space_id": "01f1efbd4b561a92916bbfac236131ac",
        },
    }

    BRAND_ALIASES = {
        "tata copper+": "Tata Copper+",
        "tata copper": "Tata Copper+",
        "tata": "Tata Copper+",
        "clearflow reserve": "Clearflow Reserve",
        "clearflow": "Clearflow Reserve",
        "rail neer": "Rail Neer",
        "railneer": "Rail Neer",
        "bisleri": "Bisleri",
        "kinley": "Kinley",
        "aquafina": "Aquafina",
        "himalayan": "Himalayan",
        "vedica": "Vedica",
        "bailley": "Bailley",
    }

    REGION_ALIASES = {
        "north": "North",
        "south": "South",
        "east": "East",
        "west": "West",
        "central": "Central",
    }

    def __init__(
        self,
        databricks_host: str,
        databricks_token: str,
        warehouse_id: str,
        genie_space_id: str = "01f1efbcde1213da851f1f246256df3c",
        campaign_space_id: str = "01f1eae0e66c109da5b7f3fc10295486",
        unit_econ_space_id: str = "01f1efbcde1213da851f1f246256df3c",
        logistics_space_id: str = "01f1efbd4b561a92916bbfac236131ac",
    ):
        self.host = databricks_host.rstrip("/")
        self.token = databricks_token
        self.warehouse_id = warehouse_id
        self.genie_space_id = genie_space_id
        self.SUB_AGENT_SPACES["campaign"]["space_id"] = campaign_space_id
        self.SUB_AGENT_SPACES["unit_econ"]["space_id"] = unit_econ_space_id
        self.SUB_AGENT_SPACES["logistics"]["space_id"] = logistics_space_id
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
        }
        self._cache: dict[str, dict] = {}

    # ------------------------------------------------------------------
    # TIER 1: SEMANTIC LLM INTENT ROUTER + FUZZY FALLBACK
    # ------------------------------------------------------------------
    def _fuzzy_has_word(self, words: list[str], targets: list[str], cutoff: float = 0.78) -> bool:
        for w in words:
            if difflib.get_close_matches(w, targets, n=1, cutoff=cutoff):
                return True
        return False

    def _classify_intent_semantic(self, user_prompt: str) -> dict:
        """
        Uses Databricks Foundation Model (temperature=0) to classify natural language,
        typos, and business intent into structured JSON routing.
        """
        system_prompt = (
            "You are the intent router for CLEARFLOW, a packaged drinking water analytics system in India "
            "(brands: Bisleri, Kinley, Aquafina, Himalayan, Vedica, Bailley, Rail Neer, Tata Copper+, Clearflow Reserve). "
            "Classify the user's message into EXACTLY ONE intent:\n"
            "- 'campaign': marketing campaigns, ads, ROI, ROAS, ad spend, promotions, which campaigns to stop/continue/scale.\n"
            "- 'unit_econ': product revenue, profit, margins, bottle pack sizes (200ml-20L), COGS, pricing, sales channels, brand comparisons.\n"
            "- 'logistics': delivery time, shipping delays, SLA, bottling plants, returns, customer ratings, regional supply chain.\n"
            "- 'out_of_scope': anything unrelated to packaged water business data (e.g., room colors, jokes, weather, general trivia, coding).\n"
            "Respond ONLY with valid JSON: "
            '{"intent": "campaign|unit_econ|logistics|out_of_scope", "brand": "Exact Brand or null", '
            '"region": "North|South|East|West|Central or null"}'
        )

        for model_name in ["databricks-meta-llama-3-3-70b-instruct", "databricks-gpt-oss-120b"]:
            try:
                url = f"{self.host}/serving-endpoints/{model_name}/invocations"
                payload = {
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    "temperature": 0.0,
                    "max_tokens": 120,
                }
                resp = requests.post(url, headers=self.headers, json=payload, timeout=10)
                if resp.status_code == 200:
                    raw = resp.json()["choices"][0]["message"]["content"].strip()
                    match = re.search(r"\{.*\}", raw, re.DOTALL)
                    if match:
                        parsed = json.loads(match.group(0))
                        if parsed.get("intent") in {"campaign", "unit_econ", "logistics", "out_of_scope"}:
                            return parsed
            except Exception:
                continue

        # Deterministic Fuzzy Fallback if Foundation Model endpoint is unavailable
        lower = user_prompt.lower()
        tokens = re.findall(r"[a-z0-9+]+", lower)

        detected_brand = None
        for alias, canonical in sorted(self.BRAND_ALIASES.items(), key=lambda x: -len(x[0])):
            if alias in lower:
                detected_brand = canonical
                break

        detected_region = None
        for alias, canonical in self.REGION_ALIASES.items():
            if re.search(rf"\b{alias}\b", lower):
                detected_region = canonical
                break

        if self._fuzzy_has_word(tokens, ["campaign", "marketing", "promotion", "roi", "roas", "advert", "spend"]):
            return {"intent": "campaign", "brand": detected_brand, "region": detected_region}

        if self._fuzzy_has_word(tokens, ["delivery", "logistics", "shipping", "transit", "delay", "sla", "plant", "return"]):
            return {"intent": "logistics", "brand": detected_brand, "region": detected_region}

        if detected_brand or detected_region or self._fuzzy_has_word(
            tokens, ["water", "bottle", "brand", "revenue", "profit", "margin", "sales", "price", "channel", "pack", "units"]
        ):
            return {"intent": "unit_econ", "brand": detected_brand, "region": detected_region}

        return {"intent": "out_of_scope", "brand": None, "region": None}

    # ------------------------------------------------------------------
    # SAFE DATABRICKS SQL EXECUTION HELPER
    # ------------------------------------------------------------------
    def _execute_sql(self, sql_query: str) -> list[dict]:
        url = f"{self.host}/api/2.0/sql/statements"
        payload = {
            "warehouse_id": self.warehouse_id,
            "statement": sql_query,
            "wait_timeout": "25s",
            "disposition": "INLINE",
            "format": "JSON_ARRAY",
        }
        resp = requests.post(url, headers=self.headers, json=payload, timeout=35)
        resp.raise_for_status()
        data = resp.json()

        status = data.get("status") or {}
        state = status.get("state")
        statement_id = data.get("statement_id")
        attempts = 0
        while state in ("PENDING", "RUNNING") and attempts < 15:
            time.sleep(1.5)
            poll = requests.get(f"{url}/{statement_id}", headers=self.headers, timeout=25)
            poll.raise_for_status()
            data = poll.json()
            status = data.get("status") or {}
            state = status.get("state")
            attempts += 1

        if state != "SUCCEEDED":
            err_obj = status.get("error") or {}
            raise RuntimeError(err_obj.get("message") or f"SQL execution ended in state: {state}")

        cols = [c["name"] for c in data.get("manifest", {}).get("schema", {}).get("columns", [])]
        raw_rows = data.get("result", {}).get("data_array") or []
        return [dict(zip(cols, row)) for row in raw_rows]

    # ------------------------------------------------------------------
    # TIER 2: DETERMINISTIC SUB-AGENT UC FUNCTION FAST-PATHS
    # ------------------------------------------------------------------
    def _run_campaign_roi_agent(self, brand: str | None) -> dict:
        safe_brand = (brand or "ALL").replace("'", "''")
        sql = f"SELECT * FROM clearflow.semantic_schema.fn_campaign_roi_tier('{safe_brand}') LIMIT 15"
        rows = self._execute_sql(sql)
        if not rows:
            return {
                "summary": "No campaign performance records matched your filter.",
                "agent": "ClearFlow_Campaign_ROI_Agent (fn_campaign_roi_tier)",
                "tier": "Tier 2 • Deterministic Sub-Agent Function",
                "records_evaluated": "0 campaign segments",
                "sql_used": sql,
                "rows": [],
            }

        top = rows[0]
        weak = [r for r in rows if float(r.get("total_net_profit") or 0) < 0 or "Loss" in str(r.get("roi_tier"))]
        scope_label = brand if brand else "All Portfolio Brands"

        weak_note = ""
        if weak:
            worst = weak[-1]
            weak_note = (
                f"\n\n**Action Recommendation (Campaigns to Pause / Restructure):** **{len(weak)}** campaign segment(s) are unprofitable—"
                f"most notably **{worst['campaign_name']}** (**{worst['brand']}** via {worst['ad_channel']}, **{worst['roi_tier']}**) "
                f"with **₹{float(worst['total_net_profit']):,.2f}** net loss (**{float(worst['campaign_roi_pct'] or 0):,.2f}% ROI**)."
            )

        summary = (
            f"**Campaign ROI & Portfolio Audit ({scope_label}):** Routed to **ClearFlow_Campaign_ROI_Agent**. "
            f"Top performer is **{top['campaign_name']}** (**{top['brand']}** via {top['ad_channel']}, **{top['roi_tier']}**) "
            f"generating **₹{float(top['total_net_profit']):,.2f}** net profit at **{float(top['campaign_roi_pct'] or 0):,.2f}% ROI** "
            f"(**{float(top['campaign_roas'] or 0):,.2f}x ROAS**).{weak_note}"
        )
        return {
            "summary": summary,
            "agent": "ClearFlow_Campaign_ROI_Agent (fn_campaign_roi_tier)",
            "tier": "Tier 2 • Deterministic Sub-Agent Function",
            "records_evaluated": f"{len(rows)} campaign segments across {scope_label}",
            "sql_used": sql,
            "rows": rows,
        }

    def _run_unit_economics_agent(self, brand: str | None) -> dict:
        safe_brand = (brand or "ALL").replace("'", "''")
        sql = f"SELECT * FROM clearflow.semantic_schema.fn_unit_economics_audit('{safe_brand}') LIMIT 12"
        rows = self._execute_sql(sql)
        top = rows[0]
        scope_label = brand if brand else "All Portfolio Brands"
        summary = (
            f"**Unit Economics & Margin Audit ({scope_label}):** Routed to **ClearFlow_Unit_Economics_Agent**. "
            f"The **{top['brand']} {top['bottle_size_ml']}ml ({top['packaging_type']})** via **{top['sales_channel']}** leads "
            f"with **₹{float(top['net_unit_margin_inr']):,.2f}** net margin per bottle (**{float(top['gross_margin_pct']):,.2f}%** gross margin) "
            f"and **₹{float(top['total_net_profit']):,.2f}** total net profit."
        )
        return {
            "summary": summary,
            "agent": "ClearFlow_Unit_Economics_Agent (fn_unit_economics_audit)",
            "tier": "Tier 2 • Deterministic Sub-Agent Function",
            "records_evaluated": f"{len(rows)} SKU-channel segments across {scope_label}",
            "sql_used": sql,
            "rows": rows,
        }

    def _run_logistics_sla_agent(self, region: str | None) -> dict:
        safe_region = (region or "ALL").replace("'", "''")
        sql = f"SELECT * FROM clearflow.semantic_schema.fn_delivery_sla_audit('{safe_region}') LIMIT 12"
        rows = self._execute_sql(sql)
        slowest = rows[0]
        scope_label = region if region else "All India Regions"
        summary = (
            f"**Supply Chain & Delivery SLA Audit ({scope_label}):** Routed to **ClearFlow_Logistics_SLA_Agent**. "
            f"Longest transit corridor is **{slowest['bottling_plant_city']} → {slowest['city']} ({slowest['region']})** "
            f"averaging **{float(slowest['avg_delivery_days']):,.2f} days** with **{float(slowest['sla_on_time_2d_pct']):,.2f}%** 2-day on-time SLA "
            f"and **{float(slowest['return_rate_pct']):,.2f}%** return rate across **{int(float(slowest['total_shipments'])):,}** shipments."
        )
        return {
            "summary": summary,
            "agent": "ClearFlow_Logistics_SLA_Agent (fn_delivery_sla_audit)",
            "tier": "Tier 2 • Deterministic Sub-Agent Function",
            "records_evaluated": f"{len(rows)} plant-to-city corridors ({scope_label})",
            "sql_used": sql,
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
            f"**National Brand Performance Leaderboard:** Routed to **ClearFlow_Unit_Economics_Agent**. "
            f"**{leader['brand']}** leads the portfolio with **₹{float(leader['net_revenue']):,.2f}** net revenue and "
            f"**₹{float(leader['net_profit']):,.2f}** net profit (**{float(leader['net_margin_pct']):,.2f}%** margin)."
        )
        return {
            "summary": summary,
            "agent": "ClearFlow_Unit_Economics_Agent (vw_water_performance)",
            "tier": "Tier 2 • Deterministic Semantic View",
            "records_evaluated": f"All {len(rows)} active water brands",
            "sql_used": sql.strip(),
            "rows": rows,
        }

    # ------------------------------------------------------------------
    # TIER 3: SPECIALIZED GENIE SUB-AGENT CONVERSATION API ROUTER
    # ------------------------------------------------------------------
    def _run_genie_sub_agent(self, user_prompt: str, domain_key: str) -> dict:
        sub_agent = self.SUB_AGENT_SPACES[domain_key]
        space_id = sub_agent["space_id"]
        agent_name = sub_agent["name"]

        start_url = f"{self.host}/api/2.0/genie/spaces/{space_id}/start-conversation"
        r = requests.post(start_url, headers=self.headers, json={"content": user_prompt}, timeout=30)
        r.raise_for_status()
        payload = r.json()

        conv_obj = payload.get("conversation") or {}
        msg_obj = payload.get("message") or {}
        conv_id = conv_obj.get("id") or payload.get("conversation_id")
        msg_id = msg_obj.get("id") or payload.get("message_id")
        poll_url = f"{self.host}/api/2.0/genie/spaces/{space_id}/conversations/{conv_id}/messages/{msg_id}"

        msg_data = msg_obj
        for _ in range(25):
            status = msg_data.get("status")
            if status == "COMPLETED":
                break
            if status in ("FAILED", "CANCELLED"):
                err = (msg_data.get("error") or {}).get("message", "Sub-agent could not complete the query.")
                raise RuntimeError(err)
            time.sleep(2.0)
            poll = requests.get(poll_url, headers=self.headers, timeout=30)
            poll.raise_for_status()
            msg_data = poll.json()

        attachments = msg_data.get("attachments") or []
        text_parts = []
        sql_used = ""
        rows = []
        for att in attachments:
            if (att.get("text") or {}).get("content"):
                text_parts.append(att["text"]["content"])
            if (att.get("query") or {}).get("query"):
                sql_used = att["query"]["query"]
                try:
                    rows = self._execute_sql(sql_used)
                except Exception:
                    rows = []

        summary = "\n\n".join(text_parts) if text_parts else f"Analysis completed by **{agent_name}**."
        return {
            "summary": summary,
            "agent": f"{agent_name} (Genie Space)",
            "tier": "Tier 3 • Specialized Genie Sub-Agent",
            "records_evaluated": f"Routed to {agent_name} ({space_id})",
            "sql_used": sql_used,
            "rows": rows,
        }

    # ------------------------------------------------------------------
    # MASTER ENTRYPOINT (SINGLE SUPERVISOR INTERFACE)
    # ------------------------------------------------------------------
    def ask(self, user_prompt: str) -> dict:
        routing = self._classify_intent_semantic(user_prompt)
        intent = routing.get("intent", "out_of_scope")
        brand = routing.get("brand") if routing.get("brand") not in (None, "null", "ALL") else None
        region = routing.get("region") if routing.get("region") not in (None, "null", "ALL") else None

        if intent == "out_of_scope":
            return {
                "summary": (
                    "I am **C_Supervisor_ClearFlow**, the ClearFlow Commercial & Hydration Supervisor. "
                    "That question is outside our packaged drinking water dataset—ask me about **brand revenue, "
                    "marketing campaign ROI, bottle pack-size margins, or regional delivery SLAs**."
                ),
                "agent": "C_Supervisor_ClearFlow (Semantic Domain Guardrail)",
                "tier": "Tier 1 • Instant Guardrail (<0.5s)",
                "records_evaluated": "0 records (Out-of-scope blocked)",
                "sql_used": "N/A",
                "rows": [],
            }

        lower = user_prompt.lower()
        cache_key = hashlib.sha256(f"{intent}|{brand}|{region}|{lower}".encode()).hexdigest()
        if cache_key in self._cache:
            cached = dict(self._cache[cache_key])
            cached["tier"] = f"{cached['tier']} • Cached"
            return cached

        if intent == "campaign":
            res = self._run_campaign_roi_agent(brand)
        elif intent == "logistics":
            res = self._run_logistics_sla_agent(region)
        elif any(k in lower for k in ["compare", "all brand", "leaderboard", "ranking", "top brand", "best brand"]):
            res = self._run_brand_leaderboard_agent()
        elif any(k in lower for k in ["bottle size", "unit margin", "unit economics", "highest net margin", "profit per", "margin"]):
            res = self._run_unit_economics_agent(brand)
        else:
            res = self._run_genie_sub_agent(user_prompt, intent)

        self._cache[cache_key] = res
        return res