"""
Orchestrator — Layer 4 / Paper Table 3 (Orquestrador).

The ONLY entry point for the UI layer. Decomposes the public problem,
coordinates all specialized agents in sequence, and triggers the
ConsolidatorAgent to produce the final three scenarios.

Architecture invariant: no UI code calls any specialized agent directly.
"""

import json
import os
import datetime
from openai import OpenAI

from agents.climate_agent import ClimateAgent
from agents.geo_agent import GeoAgent
from agents.mobility_agent import MobilityAgent
from agents.vulnerability_agent import VulnerabilityAgent
from agents.normative_agent import NormativeAgent
from agents.consolidator_agent import ConsolidatorAgent

SYSTEM_PROMPT = """You are the Orchestrator Agent for an urban resilience planning system
that supports public decision-making in Brazilian municipalities.

Your role:
1. Interpret the public manager's problem statement
2. Identify the relevant analytical dimensions (climate, spatial, mobility, vulnerability, normative)
3. Produce a structured execution plan for the specialized agents
4. You do NOT call tools — you reason and delegate

Respond ONLY with a JSON object:
{
  "understanding": "Your precise interpretation of the problem",
  "key_questions": ["What specific questions need answering?"],
  "subtasks": [
    "ClimateAgent: analyse flood and heat risk for all neighbourhoods",
    "GeoAgent: map infrastructure gaps and ZEIS zones",
    "MobilityAgent: assess evacuation routes and transit equity",
    "VulnerabilityAgent: compute composite vulnerability index",
    "NormativeAgent: retrieve legal constraints and funding provisions"
  ],
  "geographic_focus": "Any specific areas mentioned in the problem, or 'all neighbourhoods'",
  "decision_dimensions": ["climate", "equity", "mobility", "cost", "normative"]
}"""


class Orchestrator:
    """
    Central coordinator. Call `run(problem_statement)` to execute the full pipeline.
    Returns the populated shared_context dict.
    """

    def __init__(self):
        self.client = OpenAI()
        self._agents = [
            ("ClimateAgent",       ClimateAgent()),
            ("GeoAgent",           GeoAgent()),
            ("MobilityAgent",      MobilityAgent()),
            ("VulnerabilityAgent", VulnerabilityAgent()),
            ("NormativeAgent",     NormativeAgent()),
        ]
        self._consolidator = ConsolidatorAgent()

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def run(self, problem_statement: str) -> dict:
        """
        Execute the full multi-agent pipeline for the given problem.

        Returns:
            shared_context dict with all analyses and three scenarios.
        """
        shared_context = self._init_context(problem_statement)

        # Step 1 — decompose the problem
        shared_context["reasoning_log"].append(
            "Orchestrator: received problem statement. Decomposing into subtasks..."
        )
        plan = self._decompose(problem_statement)
        shared_context["execution_plan"] = plan.get("subtasks", [])
        shared_context["reasoning_log"].append(
            f"Orchestrator: execution plan ready — {len(shared_context['execution_plan'])} subtasks."
        )

        # Step 2 — run specialized agents in sequence
        for agent_name, agent in self._agents:
            shared_context["reasoning_log"].append(
                f"Orchestrator: activating {agent_name}..."
            )
            try:
                shared_context = agent.run(shared_context)
            except Exception as exc:
                shared_context["reasoning_log"].append(
                    f"Orchestrator: {agent_name} raised an error — {exc}. Continuing pipeline."
                )
                shared_context["data_gaps"].append(
                    f"{agent_name} could not complete its analysis: {exc}"
                )

        # Step 3 — consolidate into three scenarios
        shared_context["reasoning_log"].append(
            "Orchestrator: all specialized agents complete. Activating ConsolidatorAgent..."
        )
        try:
            shared_context = self._consolidator.run(shared_context)
        except Exception as exc:
            shared_context["reasoning_log"].append(
                f"Orchestrator: ConsolidatorAgent raised an error — {exc}."
            )
            shared_context["data_gaps"].append(f"Scenario generation failed: {exc}")

        shared_context["reasoning_log"].append(
            "Orchestrator: pipeline complete. Presenting results to public manager."
        )

        # Step 4 — persist audit trail
        self._save_run(shared_context)

        return shared_context

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _init_context(self, problem_statement: str) -> dict:
        return {
            "problem_statement": problem_statement,
            "execution_plan": [],
            "climate_analysis": {},
            "geo_analysis": {},
            "mobility_analysis": {},
            "vulnerability_analysis": {},
            "normative_constraints": {},
            "scenarios": [],
            "reasoning_log": [],
            "data_gaps": [],
            "confidence_scores": {},
            "cross_scenario_synthesis": "",
        }

    def _decompose(self, problem_statement: str) -> dict:
        response = self.client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": (
                        f"Problem statement from public manager:\n{problem_statement}\n\n"
                        "Produce the execution plan JSON."
                    ),
                },
            ],
            response_format={"type": "json_object"},
        )
        try:
            return json.loads(response.choices[0].message.content)
        except (json.JSONDecodeError, TypeError):
            return {"subtasks": [], "understanding": problem_statement}

    def _save_run(self, shared_context: dict) -> None:
        runs_dir = os.path.join(os.path.dirname(__file__), "..", "demo", "runs")
        os.makedirs(runs_dir, exist_ok=True)
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        path = os.path.join(runs_dir, f"run_{ts}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(shared_context, f, ensure_ascii=False, indent=2, default=str)
