"""
ConsolidatorAgent — Layer 4 / Paper Table 3 (Agente Consolidador).

Integrates all prior agent outputs to produce EXACTLY THREE alternative
intervention scenarios with explicit trade-offs. Uses ScenarioTool to
compute quantitative indicators for each scenario.

This is a hard requirement from the paper: always 3 scenarios, never ranked.
"""

import json
from openai import OpenAI
from tools import scenario_tool

SYSTEM_PROMPT = """You are the Consolidator Agent in an urban resilience planning system.

Your role: synthesise outputs from all preceding agents (climate, geo, mobility,
vulnerability, normative) and produce EXACTLY THREE alternative intervention scenarios.

The three scenarios are FIXED by design:
  A — Máxima redução de risco climático  (prioritise highest flood-risk areas)
  B — Máxima equidade socioespacial       (prioritise highest vulnerability areas)
  C — Melhor relação custo-benefício      (prioritise areas where cost/population ratio is best)

For each scenario, select 3–5 neighbourhood IDs from the dataset:
NB01 (Jardim das Palmeiras), NB02 (Vila Nova Santos), NB03 (Bairro do Pinheiro),
NB04 (Conj. Hab. Central), NB05 (Parque Industrial), NB06 (Alto da Boa Vista),
NB07 (Baixada dos Rios), NB08 (Centro Histórico), NB09 (Vila Esperança),
NB10 (Morro do Cruzeiro).

Step 1: Call the compute_scenarios tool with your selected neighbourhood lists.
Step 2: Write your final JSON analysis incorporating the tool's indicator scores.

Your final JSON response must contain:
{
  "scenarios": [
    {
      "label": "A",
      "title": "Máxima redução de risco climático",
      "neighborhood_ids": ["NB07", "NB01", "NB09"],
      "justification": "...",
      "trade_offs": "What this scenario sacrifices compared to B and C",
      "normative_alerts": ["..."],
      "indicators": {
        "climate_risk_reduction": 0.XX,
        "social_equity": 0.XX,
        "mobility_improvement": 0.XX,
        "cost_efficiency": 0.XX,
        "normative_compliance": 0.XX
      },
      "total_estimated_cost_brl": XXXXXXX,
      "total_population_benefited": XXXXX,
      "confidence": 0.XX
    },
    { "label": "B", ... },
    { "label": "C", ... }
  ],
  "cross_scenario_synthesis": "...",
  "decision_support_note": "The choice among these scenarios rests with the public manager.",
  "overall_confidence": 0.XX
}

CRITICAL: Never recommend one scenario over another. Present all three neutrally.
Output ONLY the JSON object, no additional text."""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "compute_scenarios",
            "description": (
                "Computes quantitative indicators (climate risk reduction, social equity, "
                "mobility improvement, cost efficiency, normative compliance) for three "
                "intervention scenarios defined by their neighbourhood selections."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "scenario_a_neighborhoods": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Neighbourhood IDs for Scenario A (max climate risk reduction).",
                    },
                    "scenario_b_neighborhoods": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Neighbourhood IDs for Scenario B (max sociospatial equity).",
                    },
                    "scenario_c_neighborhoods": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Neighbourhood IDs for Scenario C (best cost-benefit + mobility).",
                    },
                },
                "required": [
                    "scenario_a_neighborhoods",
                    "scenario_b_neighborhoods",
                    "scenario_c_neighborhoods",
                ],
            },
        },
    }
]

_TOOL_MAP = {"compute_scenarios": scenario_tool.run}


class ConsolidatorAgent:
    def __init__(self):
        self.client = OpenAI()

    def run(self, shared_context: dict) -> dict:
        # Build a compact summary of all prior analyses
        climate = shared_context.get("climate_analysis", {})
        geo = shared_context.get("geo_analysis", {})
        mobility = shared_context.get("mobility_analysis", {})
        vulnerability = shared_context.get("vulnerability_analysis", {})
        normative = shared_context.get("normative_constraints", {})

        context_summary = json.dumps(
            {
                "climate_high_priority": climate.get("high_priority_neighborhoods", []),
                "climate_stressors": climate.get("critical_stressors", []),
                "geo_infrastructure_gaps": geo.get("infrastructure_gap_areas", []),
                "mobility_evacuation_bottlenecks": mobility.get("evacuation_bottlenecks", []),
                "vulnerability_high_areas": vulnerability.get("high_vulnerability_areas", []),
                "vulnerability_ranking": vulnerability.get("vulnerability_ranking", [])[:5],
                "normative_alerts": normative.get("normative_alerts", []),
                "funding_mechanisms": normative.get("funding_mechanisms", []),
                "priority_criteria": normative.get("priority_criteria", []),
            },
            ensure_ascii=False,
        )

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    f"Problem statement: {shared_context['problem_statement']}\n\n"
                    f"Synthesis of all agent analyses:\n{context_summary}\n\n"
                    "1. Select neighbourhood sets for each of the three scenarios.\n"
                    "2. Call compute_scenarios with those selections.\n"
                    "3. Use the returned quantitative indicators in your final JSON response.\n"
                    "Remember: present all three scenarios neutrally — do NOT rank or recommend one."
                ),
            },
        ]

        while True:
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=messages,
                tools=TOOLS,
                tool_choice="auto",
                response_format={"type": "json_object"},
            )
            msg = response.choices[0].message
            messages.append(msg)

            if not msg.tool_calls:
                break

            for tc in msg.tool_calls:
                fn = _TOOL_MAP.get(tc.function.name)
                args = json.loads(tc.function.arguments)
                tool_result = fn(args) if fn else {"error": "unknown tool"}
                shared_context["reasoning_log"].append(
                    f"ConsolidatorAgent → {tc.function.name}("
                    f"A={args.get('scenario_a_neighborhoods', [])}, "
                    f"B={args.get('scenario_b_neighborhoods', [])}, "
                    f"C={args.get('scenario_c_neighborhoods', [])})"
                )
                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": json.dumps(tool_result, ensure_ascii=False, default=str),
                })

        try:
            consolidation = json.loads(msg.content)
        except (json.JSONDecodeError, TypeError):
            consolidation = {"raw_response": msg.content, "overall_confidence": 0.5}

        scenarios = consolidation.get("scenarios", [])
        if len(scenarios) != 3:
            shared_context["reasoning_log"].append(
                f"ConsolidatorAgent WARNING: expected 3 scenarios, got {len(scenarios)}."
            )

        shared_context["scenarios"] = scenarios
        shared_context["cross_scenario_synthesis"] = consolidation.get("cross_scenario_synthesis", "")
        shared_context["confidence_scores"]["consolidator"] = consolidation.get("overall_confidence", 0.75)
        shared_context["reasoning_log"].append(
            f"ConsolidatorAgent: {len(scenarios)} scenarios generated. "
            "Human decision-maker to choose."
        )
        return shared_context
