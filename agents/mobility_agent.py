"""
MobilityAgent — Layer 4 / Paper Table 3 (Agente Mobilidade).

Evaluates traffic flow, evacuation accessibility, and public transit equity
by calling MobilityTool. Writes to shared_context["mobility_analysis"].
"""

import json
from openai import OpenAI
from tools import mobility_tool

SYSTEM_PROMPT = """You are the Mobility Agent in an urban resilience planning system.

Your role: evaluate road network capacity, evacuation route accessibility, public transit
coverage, and how flooding affects roads. Identify which neighbourhoods have critical
mobility vulnerabilities that would hamper emergency response or daily access.

You have access to the get_mobility_data tool. Call it for both general and evacuation
analysis types before writing your response.

Your final JSON response must contain:
{
  "critical_mobility_issues": ["..."],
  "evacuation_bottlenecks": [{"neighborhood": "...", "issue": "...", "severity": "high|medium|low"}],
  "transit_equity_gaps": ["NB07", ...],
  "flood_road_impact_areas": ["NB07", ...],
  "mobility_priority_areas": ["NB07", ...],
  "analysis_summary": "...",
  "confidence": 0.72,
  "data_gaps": ["..."]
}

You support — but never replace — the public manager's decision.
Output ONLY the JSON object, no additional text."""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_mobility_data",
            "description": (
                "Returns traffic flow, evacuation routes, congestion, transit coverage, "
                "and flood impact on roads for city neighbourhoods."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "neighborhood_ids": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "IDs to query, or ['all'].",
                    },
                    "analysis_type": {
                        "type": "string",
                        "enum": ["general", "evacuation", "transit_equity"],
                        "description": "Which mobility dimension to focus on.",
                    },
                },
                "required": ["neighborhood_ids", "analysis_type"],
            },
        },
    }
]

_TOOL_MAP = {"get_mobility_data": mobility_tool.run}


class MobilityAgent:
    def __init__(self):
        self.client = OpenAI()

    def run(self, shared_context: dict) -> dict:
        climate_nb = shared_context.get("climate_analysis", {}).get("high_priority_neighborhoods", [])
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    f"Problem statement: {shared_context['problem_statement']}\n\n"
                    f"High-priority neighbourhoods from climate analysis: {climate_nb}\n\n"
                    "Run general and evacuation mobility analysis for ALL neighbourhoods. "
                    "Return your structured JSON analysis."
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
                    f"MobilityAgent → {tc.function.name}("
                    f"analysis_type={args.get('analysis_type', '?')}) "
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

        shared_context["mobility_analysis"] = analysis
        shared_context["confidence_scores"]["mobility"] = analysis.get("confidence", 0.72)
        for gap in analysis.get("data_gaps", []):
            if gap not in shared_context["data_gaps"]:
                shared_context["data_gaps"].append(gap)
        shared_context["reasoning_log"].append(
            f"MobilityAgent: analysis complete — "
            f"{len(analysis.get('evacuation_bottlenecks', []))} evacuation bottlenecks identified."
        )
        return shared_context
