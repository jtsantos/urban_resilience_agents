"""
ClimateAgent — Layer 4 / Paper Table 3 (Agente Climático).

Analyses climate risks for all neighbourhoods by calling ClimaTool through
OpenAI function calling. Writes its output to shared_context["climate_analysis"].
"""

import json
from openai import OpenAI
from tools import clima_tool

SYSTEM_PROMPT = """You are the Climate Agent in an urban resilience planning system.

Your role: analyse climate risks — flood frequency, extreme heat, precipitation anomalies,
and drought — for the city neighbourhoods under study.

You have access to the get_climate_risk_data tool. Always call it for ALL risk types
before writing your analysis.

Your final JSON response must contain:
{
  "risk_ranking": [{"rank": 1, "id": "NB07", "name": "...", "flood_risk": 0.97, "key_stressor": "..."}],
  "critical_stressors": ["..."],
  "high_priority_neighborhoods": ["NB07", "NB01", ...],
  "analysis_summary": "...",
  "confidence": 0.80,
  "data_gaps": ["..."]
}

You support — but never replace — the public manager's decision.
Output ONLY the JSON object, no additional text."""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_climate_risk_data",
            "description": (
                "Retrieves synthetic climate risk data for city neighbourhoods, including "
                "flood risk index, heat index, precipitation anomaly, and drought risk."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "neighborhood_ids": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of neighbourhood IDs (e.g. ['NB01','NB07']) or ['all'].",
                    },
                    "risk_types": {
                        "type": "array",
                        "items": {
                            "type": "string",
                            "enum": ["flood", "heat", "precipitation", "drought"],
                        },
                        "description": "Climate risk dimensions to retrieve.",
                    },
                },
                "required": ["neighborhood_ids", "risk_types"],
            },
        },
    }
]

_TOOL_MAP = {"get_climate_risk_data": clima_tool.run}


class ClimateAgent:
    def __init__(self):
        self.client = OpenAI()

    def run(self, shared_context: dict) -> dict:
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    f"Problem statement: {shared_context['problem_statement']}\n\n"
                    f"Execution plan: {shared_context['execution_plan']}\n\n"
                    "Analyse climate risks for ALL neighbourhoods and return your structured JSON analysis."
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
                    f"ClimateAgent → {tc.function.name}("
                    f"risk_types={args.get('risk_types', [])}) "
                    f"[confidence={tool_result.get('confidence', '?')}]"
                )
                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": json.dumps(tool_result, ensure_ascii=False, default=str),
                })

        try:
            analysis = json.loads(msg.content)
        except (json.JSONDecodeError, TypeError):
            analysis = {"raw_response": msg.content, "confidence": 0.5, "data_gaps": []}

        shared_context["climate_analysis"] = analysis
        shared_context["confidence_scores"]["climate"] = analysis.get("confidence", 0.75)
        for gap in analysis.get("data_gaps", []):
            if gap not in shared_context["data_gaps"]:
                shared_context["data_gaps"].append(gap)
        shared_context["reasoning_log"].append(
            f"ClimateAgent: analysis complete — "
            f"{len(analysis.get('high_priority_neighborhoods', []))} high-priority neighbourhoods identified."
        )
        return shared_context
