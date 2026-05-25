"""
NormativeAgent — Layer 4 / Paper Table 3 (Agente Normativo).

Uses RAG (ChromaDB) over the sample planning documents to surface relevant
legal provisions, restrictions, and funding mechanisms for each scenario type.
Writes to shared_context["normative_constraints"].
"""

import json
from openai import OpenAI
from tools import norm_tool

SYSTEM_PROMPT = """You are the Normative Agent in an urban resilience planning system.

Your role: search municipal planning documents (master plan and zoning law) to identify:
1. Legal restrictions that any intervention must comply with
2. Priority criteria and eligibility rules for public investment
3. Zoning provisions relevant to the proposed intervention areas (especially ZEIS)
4. Funding mechanisms and their conditions

You have access to the search_planning_documents tool. Issue multiple searches covering
different aspects: flood risk restrictions, ZEIS provisions, cost-benefit criteria,
mobility requirements, and funding (FMHIS).

Your final JSON response must contain:
{
  "key_provisions": [
    {"article": "Art. 63", "source": "master_plan", "content": "...", "relevance": "..."}
  ],
  "intervention_restrictions": ["..."],
  "priority_criteria": ["..."],
  "funding_mechanisms": ["..."],
  "zeis_normative_context": "...",
  "normative_alerts": ["..."],
  "analysis_summary": "...",
  "confidence": 0.70,
  "data_gaps": ["..."]
}

You support — but never replace — the public manager's decision.
Output ONLY the JSON object, no additional text."""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_planning_documents",
            "description": (
                "Performs semantic search over the municipal master plan and zoning law excerpts. "
                "Returns the most relevant passages for a given query."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Natural language query describing what to find.",
                    },
                    "n_results": {
                        "type": "integer",
                        "description": "Number of passages to return (default 4).",
                    },
                    "source_filter": {
                        "type": "string",
                        "enum": ["master_plan", "zoning_law"],
                        "description": "Limit search to a specific document (omit for both).",
                    },
                },
                "required": ["query"],
            },
        },
    }
]

_TOOL_MAP = {"search_planning_documents": norm_tool.run}

# Queries to always run for comprehensive normative coverage
_DEFAULT_QUERIES = [
    "flood risk restrictions high risk areas interventions",
    "ZEIS zonas especiais interesse social habitação",
    "drenagem urbana custo FMHIS financiamento",
    "mobilidade evacuação vias emergência obras",
    "penalidades restrições edificação area risco",
]


class NormativeAgent:
    def __init__(self):
        self.client = OpenAI()

    def run(self, shared_context: dict) -> dict:
        problem = shared_context["problem_statement"]
        high_vuln = shared_context.get("vulnerability_analysis", {}).get("high_vulnerability_areas", [])

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    f"Problem statement: {problem}\n\n"
                    f"High-vulnerability areas identified: {high_vuln}\n\n"
                    "Search the planning documents for:\n"
                    "1. Flood risk restrictions (Art. 63 area)\n"
                    "2. ZEIS provisions and social housing priority rules\n"
                    "3. Drainage work funding mechanisms (FMHIS)\n"
                    "4. Mobility and emergency route requirements\n"
                    "5. Cost references (SINAPI, Art. 90)\n\n"
                    "Then return your structured JSON normative analysis."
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
                    f"NormativeAgent → {tc.function.name}("
                    f"query='{args.get('query', '')[:60]}...') "
                    f"[passages={len(tool_result.get('result', {}).get('passages', []))}]"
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

        shared_context["normative_constraints"] = analysis
        shared_context["confidence_scores"]["normative"] = analysis.get("confidence", 0.70)
        for gap in analysis.get("data_gaps", []):
            if gap not in shared_context["data_gaps"]:
                shared_context["data_gaps"].append(gap)
        shared_context["reasoning_log"].append(
            f"NormativeAgent: analysis complete — "
            f"{len(analysis.get('normative_alerts', []))} normative alerts raised."
        )
        return shared_context
