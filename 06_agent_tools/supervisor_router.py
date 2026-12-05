import re
import json
import time
import hashlib
import difflib
from concurrent.futures import ThreadPoolExecutor
import requests


class ClearFlowSupervisor:
    """
    C_Supervisor_ClearFlow: Multi-Agent Supervisor for CLEARFLOW Packaged Drinking Water.
    - Multi-Turn Follow-Up Memory: Resolves pronouns/follow-ups using recent conversation turns.
    - Parallel Multi-Agent Router: Dispatches to the 3 physical Databricks Genie Sub-Agents.
    - One-Click Executive Briefing: Audits all 3 domains concurrently into a boardroom memo.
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
    # LLM HELPER (DATABRICKS FOUNDATION MODEL ENDPOINTS)
    # ------------------------------------------------------------------
    def _call_llm(self, system_prompt: str, user_prompt: str, max_tokens: int = 450) -> str | None:
        for model_name in ["databricks-meta-llama-3-3-70b-instruct", "databricks-gpt-oss-120b"]:
            try:
                url = f"{self.host}/serving-endpoints/{model_name}/invocations"
                payload = {
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    "temperature": 0.0,
                    "max_tokens": max_tokens,
                }
                resp = requests.post(url, headers=self.headers, json=payload, timeout=18)
                if resp.status_code == 200:
                    return resp.json()["choices"][0]["message"]["content"].strip()
            except Exception:
                continue
        return None

    # ------------------------------------------------------------------
    # MULTI-TURN CONTEXT FORMATTER
    # ------------------------------------------------------------------
    def _format_history_context(self, chat_history: list[dict] | None) -> str:
        if not chat_history:
            return "None (First turn in session)."
        # chat_history is passed oldest -> newest (last 3 turns)
        recent = chat_history[-3:]
        lines = []
        for idx, turn in enumerate(recent, 1):
            q = turn.get("question", "")
            ans = (turn.get("summary") or "")[:240].replace("\n", " ")
            lines.append(f"Turn {idx} User: {q}\nTurn {idx} Assistant Summary: {ans}")
        return "\n".join(lines)

    # ------------------------------------------------------------------
    # STEP 1: CONTEXT-AWARE SEMANTIC SUPERVISOR ROUTER
    # ------------------------------------------------------------------
    def _plan_routing(self, user_prompt: str, chat_history: list[dict] | None = None) -> dict:
        history_block = self._format_history_context(chat_history)
        system_prompt = (
            "You are C_Supervisor_ClearFlow, the master router for CLEARFLOW Packaged Drinking Water in India "
            "(brands: Bisleri, Kinley, Aquafina, Himalayan, Vedica, Bailley, Rail Neer, Tata Copper+, Clearflow Reserve).\n"
            "You manage 3 specialized sub-agents:\n"
            "1. 'campaign': marketing campaigns, ads, ROI, ROAS, ad spend, promotions, best or worst/losing campaigns to stop/scale.\n"
            "2. 'unit_econ': brand revenue, net profit, margins, bottle pack sizes (200ml-20L), COGS, selling price, sales channels.\n"
            "3. 'logistics': delivery time, shipping delays, 2-day SLA, bottling plants, return rates, customer ratings, regions/cities.\n\n"
            "Multi-Turn Follow-Up Rules:\n"
            "- Use the Recent Conversation Context below to resolve follow-ups like 'now break that down by region', "
            "'what about its profit margin?', 'compare that with Bisleri', or 'which ones should we stop?'.\n"
            "- Rewrite each sub-agent's 'refined_query' into a fully standalone, self-contained question carrying over "
            "the active brand, campaign, pack size, or region from prior turns.\n"
            "- If the question (even considering history) is unrelated to packaged water commercial data, "
            'return {"in_scope": false, "standalone_query": "", "tasks": []}.\n'
            "Respond ONLY with valid JSON:\n"
            '{"in_scope": true, "standalone_query": "resolved standalone question", '
            '"tasks": [{"agent": "campaign|unit_econ|logistics", "refined_query": "self-contained question for sub-agent"}]}'
        )

        combined_user_msg = (
            f"Recent Conversation Context:\n{history_block}\n\n"
            f"Current User Message: {user_prompt}"
        )

        raw = self._call_llm(system_prompt, combined_user_msg, max_tokens=280)
        if raw:
            match = re.search(r"\{.*\}", raw, re.DOTALL)
            if match:
                try:
                    parsed = json.loads(match.group(0))
                    if parsed.get("in_scope") is False:
                        return {"in_scope": False, "standalone_query": user_prompt, "tasks": []}
                    valid_tasks = [
                        t for t in (parsed.get("tasks") or [])
                        if t.get("agent") in self.SUB_AGENT_SPACES and t.get("refined_query")
                    ]
                    if valid_tasks:
                        return {
                            "in_scope": True,
                            "standalone_query": parsed.get("standalone_query") or user_prompt,
                            "tasks": valid_tasks[:2],
                        }
                except Exception:
                    pass

        # Fuzzy offline fallback (checks current prompt + previous user turn for follow-ups)
        prev_q = chat_history[-1]["question"] if chat_history else ""
        merged_text = f"{prev_q} {user_prompt}".strip()
        tokens = re.findall(r"[a-z0-9+]+", merged_text.lower())
        has_word = lambda targets: any(difflib.get_close_matches(w, targets, n=1, cutoff=0.78) for w in tokens)

        if has_word(["campaign", "marketing", "promotion", "roi", "roas", "advert", "spend"]):
            return {"in_scope": True, "standalone_query": merged_text, "tasks": [{"agent": "campaign", "refined_query": merged_text}]}
        if has_word(["delivery", "logistics", "shipping", "transit", "delay", "sla", "plant", "return"]):
            return {"in_scope": True, "standalone_query": merged_text, "tasks": [{"agent": "logistics", "refined_query": merged_text}]}
        if has_word(["water", "bottle", "brand", "revenue", "profit", "margin", "sales", "price", "channel", "pack", "units",
                     "bisleri", "kinley", "aquafina", "himalayan", "vedica", "bailley", "tata", "clearflow", "rail"]):
            return {"in_scope": True, "standalone_query": merged_text, "tasks": [{"agent": "unit_econ", "refined_query": merged_text}]}

        return {"in_scope": False, "standalone_query": user_prompt, "tasks": []}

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
    # STEP 2: EXECUTE SPECIALIZED GENIE SUB-AGENT
    # ------------------------------------------------------------------
    def _query_genie_sub_agent(self, agent_key: str, refined_query: str) -> dict:
        sub = self.SUB_AGENT_SPACES[agent_key]
        space_id = sub["space_id"]
        agent_name = sub["name"]

        start_url = f"{self.host}/api/2.0/genie/spaces/{space_id}/start-conversation"
        r = requests.post(start_url, headers=self.headers, json={"content": refined_query}, timeout=30)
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

        return {
            "agent_key": agent_key,
            "agent_name": agent_name,
            "space_id": space_id,
            "refined_query": refined_query,
            "genie_text": "\n\n".join(text_parts),
            "sql_used": sql_used,
            "rows": rows,
        }

    # ------------------------------------------------------------------
    # STEP 3: EXECUTIVE SYNTHESIZER
    # ------------------------------------------------------------------
    def _synthesize_answer(self, resolved_prompt: str, sub_results: list[dict], briefing_mode: bool = False) -> str:
        evidence_blocks = []
        for res in sub_results:
            sample_rows = res["rows"][:12]
            evidence_blocks.append(
                f"Sub-Agent: {res['agent_name']}\n"
                f"Sub-Agent Note: {res['genie_text']}\n"
                f"Verified Data Rows (JSON): {json.dumps(sample_rows, default=str)}"
            )

        if briefing_mode:
            system_prompt = (
                "You are C_Supervisor_ClearFlow preparing a boardroom Executive Commercial Briefing for CLEARFLOW Packaged Drinking Water. "
                "Using ONLY the verified data from all 3 sub-agents below, structure the briefing into 4 crisp sections with bold bullet points:\n"
                "1. **Commercial & Margin Leaders** (top revenue/margin brands & bottle formats)\n"
                "2. **Marketing ROI & Watchlist** (Hero campaigns to scale vs. negative/low-ROI campaigns to pause)\n"
                "3. **Supply Chain & Regional SLA Risks** (regions lagging the 2-day on-time delivery SLA)\n"
                "4. **Immediate Executive Recommendations** (3 concrete commercial actions)\n"
                "Format currency in ₹ with commas. Never invent numbers."
            )
        else:
            system_prompt = (
                "You are C_Supervisor_ClearFlow, an executive commercial analyst for CLEARFLOW Packaged Drinking Water. "
                "Answer the user's exact question directly, concisely, and thoroughly using ONLY the verified data rows provided. "
                "If the user asks what to stop, discontinue, fix, or avoid, explicitly list those exact underperforming items first with their numbers. "
                "Format currency in ₹ with commas. Never invent numbers not present in the verified data."
            )

        user_msg = f"Question / Objective: {resolved_prompt}\n\nVerified Sub-Agent Evidence:\n" + "\n\n---\n\n".join(evidence_blocks)
        synthesized = self._call_llm(system_prompt, user_msg, max_tokens=650 if briefing_mode else 450)
        if synthesized:
            return synthesized

        fallback_parts = [r["genie_text"] for r in sub_results if r["genie_text"]]
        return "\n\n".join(fallback_parts) if fallback_parts else "Verified data retrieved below."

    # ------------------------------------------------------------------
    # ONE-CLICK EXECUTIVE BRIEFING (ALL 3 SUB-AGENTS IN PARALLEL)
    # ------------------------------------------------------------------
    def generate_executive_briefing(self) -> dict:
        cache_key = "executive_briefing_v1"
        if cache_key in self._cache:
            cached = dict(self._cache[cache_key])
            cached["tier"] = f"{cached['tier']} • Cached"
            return cached

        briefing_tasks = [
            ("unit_econ", "Show total net revenue, net profit, and net margin percentage across all water brands and top bottle pack sizes."),
            ("campaign", "Audit all marketing campaigns showing highest ROI performers and any loss-making or negative-ROI campaigns."),
            ("logistics", "Compare regional average delivery days, 2-day on-time SLA compliance percentage, and return rates across all regions."),
        ]

        with ThreadPoolExecutor(max_workers=3) as pool:
            futures = [pool.submit(self._query_genie_sub_agent, agent_k, q) for agent_k, q in briefing_tasks]
            sub_results = [f.result() for f in futures]

        briefing_md = self._synthesize_answer(
            "Generate a complete C-suite commercial briefing across Brand Unit Economics, Campaign ROI, and Regional Delivery SLAs.",
            sub_results,
            briefing_mode=True,
        )

        primary_rows = next((r["rows"] for r in sub_results if r["rows"]), [])
        sql_blocks = "\n\n-- Next Sub-Agent Query --\n\n".join(r["sql_used"] for r in sub_results if r["sql_used"])

        result = {
            "summary": briefing_md,
            "resolved_query": "Full 3-Domain Executive Commercial Briefing",
            "agent": "All 3 Sub-Agents (Unit Econ + Campaign ROI + Logistics SLA)",
            "tier": "One-Click Executive Briefing • 3 Sub-Agents Parallel",
            "records_evaluated": ", ".join(f"{r['agent_name']} ({r['space_id']})" for r in sub_results),
            "sql_used": sql_blocks or "Executed across all 3 Genie Sub-Agents",
            "rows": primary_rows,
        }
        self._cache[cache_key] = result
        return result

    # ------------------------------------------------------------------
    # MASTER ENTRYPOINT (WITH MULTI-TURN FOLLOW-UP MEMORY)
    # ------------------------------------------------------------------
    def ask(self, user_prompt: str, chat_history: list[dict] | None = None) -> dict:
        plan = self._plan_routing(user_prompt, chat_history=chat_history)
        resolved_query = plan.get("standalone_query") or user_prompt

        if not plan.get("in_scope"):
            return {
                "summary": (
                    "I am **C_Supervisor_ClearFlow**, the ClearFlow Commercial & Hydration Supervisor. "
                    "That question is outside our packaged drinking water dataset—ask me about **brand revenue, "
                    "marketing campaign ROI, bottle pack-size margins, or regional delivery SLAs**."
                ),
                "resolved_query": user_prompt,
                "agent": "C_Supervisor_ClearFlow (Semantic Domain Guardrail)",
                "tier": "Tier 1 • Instant Guardrail (<0.5s)",
                "records_evaluated": "0 records (Out-of-scope blocked)",
                "sql_used": "N/A",
                "rows": [],
            }

        cache_key = hashlib.sha256(resolved_query.strip().lower().encode()).hexdigest()
        if cache_key in self._cache:
            cached = dict(self._cache[cache_key])
            cached["tier"] = f"{cached['tier']} • Cached"
            cached["resolved_query"] = resolved_query
            return cached

        tasks = plan["tasks"]
        if len(tasks) == 1:
            sub_results = [self._query_genie_sub_agent(tasks[0]["agent"], tasks[0]["refined_query"])]
        else:
            with ThreadPoolExecutor(max_workers=2) as pool:
                futures = [pool.submit(self._query_genie_sub_agent, t["agent"], t["refined_query"]) for t in tasks]
                sub_results = [f.result() for f in futures]

        final_summary = self._synthesize_answer(resolved_query, sub_results, briefing_mode=False)
        agent_names = " + ".join(r["agent_name"] for r in sub_results)
        sql_blocks = "\n\n-- Next Sub-Agent Query --\n\n".join(r["sql_used"] for r in sub_results if r["sql_used"])
        primary_rows = next((r["rows"] for r in sub_results if r["rows"]), [])

        is_followup = bool(chat_history) and (resolved_query.strip().lower() != user_prompt.strip().lower())
        tier_label = f"Supervisor Multi-Agent • {len(sub_results)} Sub-Agent(s)"
        if is_followup:
            tier_label += " • Memory Resolved"

        result = {
            "summary": final_summary,
            "resolved_query": resolved_query,
            "agent": f"{agent_names} (Genie Space)",
            "tier": tier_label,
            "records_evaluated": ", ".join(f"{r['agent_name']} ({r['space_id']})" for r in sub_results),
            "sql_used": sql_blocks or "Executed via Genie Sub-Agent",
            "rows": primary_rows,
        }
        self._cache[cache_key] = result
        return result