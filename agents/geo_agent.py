"""
GeoAgent — Layer 4 / Paper Table 3 (Agente Geoespacial).

Performs spatial analysis via GeoTool and VulnerabilityTool to identify
land-use patterns, ZEIS zones, and infrastructure gaps.
Writes to shared_context["geo_analysis"].
"""

import json
from openai import OpenAI
from tools import geo_tool, vulnerability_tool

SYSTEM_PROMPT = """You are the Geospatial Agent in an urban resilience planning system.

Your role: interpret spatial patterns — which neighbourhoods have the worst infrastructure
gaps, which are ZEIS (protected social housing zones), and how land use interacts with risk.

You have access to:
- get_spatial_data: spatial attributes and queries over the neighbourhood GeoJSON
- get_vulnerability_index: composite sociospatial vulnerability scores

Call both tools before writing your analysis.

Your final JSON response must contain:
{
  "spatial_patterns": "...",
  "zeis_analysis": {"count": N, "total_population": X, "key_findings": "..."},
  "infrastructure_gap_areas": ["NB07", "NB04", ...],
  "land_use_risk_interactions": "...",
  "high_priority_areas": ["NB07", ...],
  "analysis_summary": "...",
  "confidence": 0.85,
  "data_gaps": ["..."]
}

You support — but never replace — the public manager's decision.
Output ONLY the JSON object, no additional text."""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_spatial_data",
            "description": "Returns spatial attributes for neighbourhoods from the GeoJSON dataset.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query_type": {
                        "type": "string",
                        "enum": [
                            "all_neighborhoods",
                            "high_risk_areas",
                            "zeis_zones",
                            "infrastructure_gaps",
                            "spatial_summary",
                        ],
                        "description": "Type of spatial query to run.",
                    },
                    "risk_threshold": {
                        "type": "number",
                        "description": "Flood risk threshold for high_risk_areas query (0–1, default 0.60).",
                    },
                    "vulnerability_threshold": {
                        "type": "number",
                        "description": "Vulnerability threshold for spatial_summary (0–1, default 0.70).",
                    },
                },
                "required": ["query_type"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_vulnerability_index",
            "description": "Computes composite sociospatial vulnerability index for neighbourhoods.",
            "parameters": {
                "type": "object",
                "properties": {
                    "neighborhood_ids": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "IDs to compute index for, or ['all'].",
                    },
                    "include_breakdown": {
                        "type": "boolean",
                        "description": "Whether to include sub-index scores (default true).",
                    },
                },
                "required": ["neighborhood_ids"],
            },
        },
    },
]

_TOOL_MAP = {
    "get_spatial_data": geo_tool.run,
    "get_vulnerability_index": vulnerability_tool.run,
}


class GeoAgent:
    def __init__(self):
        self.client = OpenAI()

    def run(self, shared_context: dict) -> dict:
        climate_hint = ""
        if shared_context.get("climate_analysis"):
            hp = shared_context["climate_analysis"].get("high_priority_neighborhoods", [])
            climate_hint = f"\nClimate agent flagged these as high-priority: {hp}"

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    f"Problem statement: {shared_context['problem_statement']}\n"
                    f"{climate_hint}\n\n"
                    "Run spatial analysis (all_neighborhoods, zeis_zones, infrastructure_gaps, spatial_summary) "
                    "and vulnerability index for all neighbourhoods. Then return your structured JSON analysis."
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
                    f"GeoAgent → {tc.function.name}(query={args.get('query_type', args.get('neighborhood_ids', '?'))}) "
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

        shared_context["geo_analysis"] = analysis
        shared_context["confidence_scores"]["geo"] = analysis.get("confidence", 0.85)
        for gap in analysis.get("data_gaps", []):
            if gap not in shared_context["data_gaps"]:
                shared_context["data_gaps"].append(gap)
        shared_context["reasoning_log"].append(
            f"GeoAgent: analysis complete — "
            f"{len(analysis.get('infrastructure_gap_areas', []))} infrastructure gap areas identified."
        )
        return shared_context
