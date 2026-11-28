import re
import time
import hashlib
import requests
from typing import Dict, Any, List, Optional


class ClearFlowSupervisor:
    """
    3-Tier Deterministic Multi-Agent Supervisor (C_Supervisor_ClearFlow)
    - Tier 1: Domain Guardrail + Entity/KPI Canonicalizer (<0.1s local Python)
    - Tier 2: Deterministic Unity Catalog Function Router (100% identical numbers)
    - Tier 3: Databricks Genie Space Analyst (C_Genie_Commercial_Analyst)
    """

    def __init__(
        self,
        databricks_host: str,
        databricks_token: str,
        warehouse_id: str,
        genie_space_id: str = "01f1eae0e66c109da5b7f3fc10295486",
    ):
        self.host = databricks_host.rstrip("/")
        self.token = databricks_token
        self.warehouse_id = warehouse_id
        self.genie_space_id = genie_space_id
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
        }
        self._response_cache: Dict[str, Dict[str, Any]] = {}

        # Canonical Brand Dictionary (eliminates casing/alias drift)
        self.brand_aliases = {
            "tata copper": "Tata Copper+",
            "tata copper+": "Tata Copper+",
            "tata": "Tata Copper+",
            "bailley": "Bailley",
            "bisleri": "Bisleri",
            "kinley": "Kinley",
            "aquafina": "Aquafina",
            "himalayan": "Himalayan",
            "vedica": "Vedica",
            "rail neer": "Rail Neer",
            "railneer": "Rail Neer",
            "clearflow reserve": "Clearflow Reserve",
            "clearflow": "Clearflow Reserve",
        }

        # Canonical Region Dictionary
        self.region_aliases = {
            "north": "North",
            "south": "South",
            "east": "East",
            "west": "West",
            "central": "Central",
        }

        # Business Glossary Synonym Map
        self.kpi_synonyms = {
            r"\bad spend\b": "marketing_spend",
            r"\bcampaign cost\b": "marketing_spend",
            r"\bturnover\b": "total_net_revenue",
            r"\bnet sales\b": "total_net_revenue",
            r"\breturn on ad spend\b": "roas",
            r"\bturnaround time\b": "avg_delivery_days",
            r"\bdelivery speed\b": "avg_delivery_days",
            r"\b1\s*liter\b|\b1l\b": "1000ml",
            r"\b2\s*liter\b|\b2l\b": "2000ml",
            r"\b500\s*ml\b": "500ml",
            r"\b20\s*liter\b|\b20l\b": "20000ml",
        }

        self.domain_keywords = {
            "water", "bottle", "brand", "bisleri", "kinley", "aquafina",
            "himalayan", "vedica", "bailley", "rail neer", "tata", "clearflow",
            "revenue", "profit", "margin", "roi", "roas", "campaign", "marketing",
            "spend", "sales", "units", "channel", "delivery", "sla", "logistics",
            "plant", "city", "region", "tier", "return", "rating", "price", "cogs",
        }

    # --------------------------------------------------------------------------
    # TIER 1: GUARDRAIL & CANONICALIZER
    # --------------------------------------------------------------------------
    def _is_in_domain(self, query: str) -> bool:
        q_lower = query.lower()
        return any(kw in q_lower for kw in self.domain_keywords)

    def _canonicalize(self, query: str) -> Dict[str, Any]:
        normalized = query.strip().lower()
        for pattern, replacement in self.kpi_synonyms.items():
            normalized = re.sub(pattern, replacement, normalized)

        detected_brand = "ALL"
        for alias, canonical_brand in sorted(
            self.brand_aliases.items(), key=lambda x: -len(x[0])
        ):
            if alias in normalized:
                detected_brand = canonical_brand
                break

        detected_region = "ALL"
        for alias, canonical_region in self.region_aliases.items():
            if re.search(rf"\b{alias}\b", normalized):
                detected_region = canonical_region
                break

        return {
            "normalized_text": normalized,
            "brand": detected_brand,
            "region": detected_region,
        }

    # --------------------------------------------------------------------------
    # TIER 2: DETERMINISTIC UNITY CATALOG FUNCTION EXECUTION
    # --------------------------------------------------------------------------
    def _execute_sql(self, statement: str) -> List[Dict[str, Any]]:
        url = f"{self.host}/api/2.0/sql/statements"
        payload = {
            "warehouse_id": self.warehouse_id,
            "statement": statement,
            "wait_timeout": "30s",
            "disposition": "INLINE",
            "format": "JSON_ARRAY",
        }
        resp = requests.post(url, headers=self.headers, json=payload, timeout=45)
        resp.raise_for_status()
        data = resp.json()

        state = data.get("status", {}).get("state")
        if state != "SUCCEEDED":
            err = data.get("status", {}).get("error", {}).get("message", state)
            raise RuntimeError(f"SQL execution failed: {err}")

        cols = [c["name"] for c in data.get("manifest", {}).get("schema", {}).get("columns", [])]
        rows = data.get("result", {}).get("data_array", [])
        return [dict(zip(cols, r)) for r in rows]

    def _route_tier2(self, canon: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        text = canon["normalized_text"]
        brand = canon["brand"].replace("'", "''")
        region = canon["region"].replace("'", "''")

        # Specialist 1: Campaign ROI & Hero Outlier Evaluator
        if any(k in text for k in ["campaign", "roi", "roas", "marketing_spend", "hero", "promotion", "ad "]):
            sql = f"SELECT * FROM clearflow.semantic_schema.fn_campaign_roi_tier('{brand}')"
            rows = self._execute_sql(sql)
            return {
                "agent": "C_Campaign_ROI_Evaluator",
                "tier": "Tier 2 (Deterministic UC Function)",
                "sql_used": sql,
                "records_evaluated": "60,000 raw / 58,913 governed operations",
                "rows": rows,
                "summary": self._format_campaign_summary(rows, canon["brand"]),
            }

        # Specialist 2: Bottle Unit Economics & Channel Margin Auditor
        if any(k in text for k in ["margin", "unit economics", "cogs", "selling price", "cost per bottle", "pack size", "profitability"]):
            sql = f"SELECT * FROM clearflow.semantic_schema.fn_unit_economics_audit('{brand}')"
            rows = self._execute_sql(sql)
            return {
                "agent": "C_Unit_Economics_Auditor",
                "tier": "Tier 2 (Deterministic UC Function)",
                "sql_used": sql,
                "records_evaluated": "60,000 raw / 58,913 governed operations",
                "rows": rows,
                "summary": self._format_unit_econ_summary(rows, canon["brand"]),
            }

        # Specialist 3: Plant-to-City Delivery SLA & Return Optimizer
        if any(k in text for k in ["sla", "delivery", "logistics", "delay", "bottling plant", "return rate", "avg_delivery_days"]):
            sql = f"SELECT * FROM clearflow.semantic_schema.fn_delivery_sla_audit('{region}')"
            rows = self._execute_sql(sql)
            return {
                "agent": "C_Logistics_SLA_Optimizer",
                "tier": "Tier 2 (Deterministic UC Function)",
                "sql_used": sql,
                "records_evaluated": "60,000 raw / 58,913 governed operations",
                "rows": rows,
                "summary": self._format_sla_summary(rows, canon["region"]),
            }

        return None

    # --------------------------------------------------------------------------
    # TIER 3: GENIE SPACE CONVERSATION API (OPEN-ENDED COMMERCIAL EXPLORATION)
    # --------------------------------------------------------------------------
    def _ask_genie(self, prompt: str) -> Dict[str, Any]:
        start_url = f"{self.host}/api/2.0/genie/spaces/{self.genie_space_id}/start-conversation"
        resp = requests.post(start_url, headers=self.headers, json={"content": prompt}, timeout=30)
        resp.raise_for_status()
        conv = resp.json()

        conv_id = conv["conversation_id"]
        msg_id = conv["message_id"]
        poll_url = f"{self.host}/api/2.0/genie/spaces/{self.genie_space_id}/conversations/{conv_id}/messages/{msg_id}"

        for _ in range(30):
            time.sleep(2)
            poll = requests.get(poll_url, headers=self.headers, timeout=30).json()
            status = poll.get("status")
            if status == "COMPLETED":
                attachments = poll.get("attachments", [])
                text_parts = []
                sql_used = ""
                rows = []
                for att in attachments:
                    if "text" in att:
                        text_parts.append(att["text"].get("content", ""))
                    if "query" in att:
                        sql_used = att["query"].get("query", "")
                        att_id = att.get("attachment_id")
                        if att_id:
                            res_url = f"{poll_url}/attachments/{att_id}/query-result"
                            qr = requests.get(res_url, headers=self.headers, timeout=30).json()
                            stmt_res = qr.get("statement_response", {})
                            cols = [c["name"] for c in stmt_res.get("manifest", {}).get("schema", {}).get("columns", [])]
                            data_arr = stmt_res.get("result", {}).get("data_array", [])
                            rows = [dict(zip(cols, r)) for r in data_arr]

                return {
                    "agent": "C_Genie_Commercial_Analyst",
                    "tier": "Tier 3 (Governed Genie Space)",
                    "sql_used": sql_used,
                    "records_evaluated": "clearflow.semantic_schema (Metric Views)",
                    "rows": rows,
                    "summary": "\n".join(text_parts) if text_parts else "Query completed via ClearFlow Commercial Intelligence.",
                }
            if status in {"FAILED", "CANCELLED"}:
                raise RuntimeError(f"Genie query failed with status: {status}")

        raise TimeoutError("Genie Space timed out waiting for SQL response.")

    # --------------------------------------------------------------------------
    # FORMATTING HELPERS (PLAIN-ENGLISH EXECUTIVE SUMMARIES)
    # --------------------------------------------------------------------------
    @staticmethod
    def _format_campaign_summary(rows: List[Dict[str, Any]], brand: str) -> str:
        if not rows:
            return f"No campaign records found for {brand}."
        top = rows[0]
        return (
            f"**Campaign ROI Audit ({brand}):** Evaluated **{len(rows)}** campaign segments. "
            f"Top performer is **{top.get('campaign_name')}** ({top.get('brand')} via {top.get('ad_channel')}), "
            f"classified as **{top.get('roi_tier')}** with **₹{float(top.get('total_net_profit', 0)):,.2f}** net profit, "
            f"**{top.get('campaign_roi_pct')}%** aggregate ROI (**{top.get('campaign_roas')}x** ROAS), "
            f"and a skew-protected median order revenue of **₹{float(top.get('median_order_revenue', 0)):,.2f}**."
        )

    @staticmethod
    def _format_unit_econ_summary(rows: List[Dict[str, Any]], brand: str) -> str:
        if not rows:
            return f"No unit economics records found for {brand}."
        top = rows[0]
        return (
            f"**Unit Economics Audit ({brand}):** Highest unit margin is **{top.get('brand')} "
            f"{top.get('bottle_size_ml')}ml ({top.get('packaging_type')})** on **{top.get('sales_channel')}**, "
            f"generating **₹{top.get('net_unit_margin_inr')}** net margin per bottle "
            f"(**{top.get('gross_margin_pct')}%** gross margin across **{int(float(top.get('total_units_sold', 0))):,}** units)."
        )

    @staticmethod
    def _format_sla_summary(rows: List[Dict[str, Any]], region: str) -> str:
        if not rows:
            return f"No logistics SLA records found for {region}."
        slowest = rows[0]
        return (
            f"**Logistics & Delivery SLA Audit ({region}):** Longest transit lane is "
            f"**{slowest.get('bottling_plant_city')} → {slowest.get('city')} ({slowest.get('region')})**, "
            f"averaging **{slowest.get('avg_delivery_days')} days** with **{slowest.get('sla_on_time_2d_pct')}%** 2-day SLA compliance, "
            f"**{slowest.get('return_rate_pct')}%** return rate, and **{slowest.get('avg_customer_rating')}/5.0** customer rating."
        )

    # --------------------------------------------------------------------------
    # PUBLIC ENTRY POINT
    # --------------------------------------------------------------------------
    def ask(self, user_query: str) -> Dict[str, Any]:
        if not self._is_in_domain(user_query):
            return {
                "agent": "C_Supervisor_Guardrail",
                "tier": "Tier 1 (<0.1s Domain Guardrail)",
                "sql_used": "N/A (Blocked out-of-scope query)",
                "records_evaluated": "0",
                "rows": [],
                "summary": (
                    "I am the **ClearFlow Commercial Intelligence Assistant**. I can help with packaged drinking water "
                    "brand performance, marketing campaign ROI, bottle unit economics, regional sales, and delivery SLAs."
                ),
            }

        canon = self._canonicalize(user_query)
        cache_key = hashlib.sha256(
            f"{canon['normalized_text']}|{canon['brand']}|{canon['region']}".encode()
        ).hexdigest()

        if cache_key in self._response_cache:
            cached = dict(self._response_cache[cache_key])
            cached["tier"] = f"{cached['tier']} [Deterministic Cache Hit]"
            return cached

        result = self._route_tier2(canon)
        if result is None:
            enriched_prompt = (
                f"{user_query} "
                f"[Canonical filters: brand={canon['brand']}, region={canon['region']}]"
            )
            result = self._ask_genie(enriched_prompt)

        self._response_cache[cache_key] = result
        return result