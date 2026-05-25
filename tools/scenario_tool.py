"""
ScenarioTool — Layer 3 / Paper Table 2.

Builds the three canonical intervention scenarios and computes the
5-dimensional indicator matrix used for the radar chart comparison.
The LLM decides *which* neighbourhoods go into each scenario and
*why*; this tool computes the quantitative indicators from that choice.

The three scenarios (hard requirement — see CLAUDE.md):
  A — Maximum climate / flood risk reduction
  B — Maximum sociospatial equity
  C — Best cost-benefit + mobility
"""

from datetime import datetime
from pathlib import Path
import json

# ---------------------------------------------------------------------------
# Neighbourhood attribute lookup (mirrors GeoJSON + tool data)
# ---------------------------------------------------------------------------

_NB: dict[str, dict] = {
    "NB01": {"name": "Jardim das Palmeiras",  "flood_risk": 0.88, "vulnerability": 0.81,
              "congestion": 0.71, "infrastructure_deficit": 0.74, "drainage_pct": 28,
              "population": 12400, "area_km2": 2.1, "zoning": "ZEIS-1"},
    "NB02": {"name": "Vila Nova Santos",       "flood_risk": 0.47, "vulnerability": 0.44,
              "congestion": 0.48, "infrastructure_deficit": 0.38, "drainage_pct": 62,
              "population": 8900,  "area_km2": 1.7, "zoning": "ZM-2"},
    "NB03": {"name": "Bairro do Pinheiro",     "flood_risk": 0.18, "vulnerability": 0.14,
              "congestion": 0.31, "infrastructure_deficit": 0.09, "drainage_pct": 91,
              "population": 6200,  "area_km2": 3.4, "zoning": "ZR-2"},
    "NB04": {"name": "Conj. Hab. Central",     "flood_risk": 0.65, "vulnerability": 0.87,
              "congestion": 0.82, "infrastructure_deficit": 0.82, "drainage_pct": 21,
              "population": 18700, "area_km2": 1.9, "zoning": "ZEIS-2"},
    "NB05": {"name": "Parque Industrial",      "flood_risk": 0.52, "vulnerability": 0.31,
              "congestion": 0.55, "infrastructure_deficit": 0.22, "drainage_pct": 55,
              "population": 4100,  "area_km2": 5.2, "zoning": "ZI"},
    "NB06": {"name": "Alto da Boa Vista",      "flood_risk": 0.12, "vulnerability": 0.09,
              "congestion": 0.22, "infrastructure_deficit": 0.05, "drainage_pct": 97,
              "population": 5500,  "area_km2": 4.1, "zoning": "ZR-1"},
    "NB07": {"name": "Baixada dos Rios",        "flood_risk": 0.97, "vulnerability": 0.91,
              "congestion": 0.91, "infrastructure_deficit": 0.89, "drainage_pct": 8,
              "population": 15200, "area_km2": 2.8, "zoning": "ZEIS-1"},
    "NB08": {"name": "Centro Histórico",        "flood_risk": 0.41, "vulnerability": 0.35,
              "congestion": 0.69, "infrastructure_deficit": 0.28, "drainage_pct": 74,
              "population": 9800,  "area_km2": 1.2, "zoning": "ZC"},
    "NB09": {"name": "Vila Esperança",          "flood_risk": 0.79, "vulnerability": 0.83,
              "congestion": 0.78, "infrastructure_deficit": 0.77, "drainage_pct": 19,
              "population": 13600, "area_km2": 2.0, "zoning": "ZEIS-1"},
    "NB10": {"name": "Morro do Cruzeiro",       "flood_risk": 0.58, "vulnerability": 0.72,
              "congestion": 0.61, "infrastructure_deficit": 0.68, "drainage_pct": 33,
              "population": 10300, "area_km2": 3.6, "zoning": "ZEIS-3"},
}

# Cost reference: R$ 280,000 per linear km of drainage works (SINAPI)
_COST_PER_KM_BRL = 280_000
# Estimate: drainage length ≈ 1.2 × sqrt(area_km2) × (1 - drainage_pct/100)
def _estimate_cost_brl(nb: dict) -> int:
    import math
    length_km = 1.2 * math.sqrt(nb["area_km2"]) * (1 - nb["drainage_pct"] / 100)
    return int(length_km * _COST_PER_KM_BRL)


def _score_scenario(neighborhood_ids: list[str]) -> dict:
    """
    Compute 5-dimensional indicator scores (0–1, higher = better outcome)
    for a given set of neighbourhood IDs.
    """
    if not neighborhood_ids:
        return {d: 0.0 for d in ["climate_risk_reduction", "social_equity",
                                   "mobility_improvement", "cost_efficiency", "normative_compliance"]}

    nbs = [_NB[i] for i in neighborhood_ids if i in _NB]
    if not nbs:
        return {d: 0.0 for d in ["climate_risk_reduction", "social_equity",
                                   "mobility_improvement", "cost_efficiency", "normative_compliance"]}

    # Climate risk reduction — weighted by population exposed
    total_pop = sum(n["population"] for n in nbs)
    weighted_flood = sum(n["flood_risk"] * n["population"] for n in nbs) / max(total_pop, 1)
    climate_score = round(weighted_flood, 3)  # higher flood_risk → more reduction potential

    # Social equity — avg vulnerability of targeted neighbourhoods
    equity_score = round(sum(n["vulnerability"] for n in nbs) / len(nbs), 3)

    # Mobility improvement — reduction in congestion and infra deficit
    mobility_score = round(sum(n["congestion"] * n["infrastructure_deficit"] for n in nbs) / len(nbs), 3)

    # Cost efficiency — inverse of total estimated cost (normalised)
    total_cost = sum(_estimate_cost_brl(n) for n in nbs)
    # Max possible cost across all neighbourhoods for normalisation
    max_cost = sum(_estimate_cost_brl(_NB[i]) for i in _NB)
    cost_efficiency = round(1.0 - (total_cost / max_cost), 3)

    # Normative compliance — fraction of ZEIS (Art. 47 of master plan)
    zeis_count = sum(1 for n in nbs if n["zoning"].startswith("ZEIS"))
    normative_score = round(zeis_count / len(nbs), 3)

    return {
        "climate_risk_reduction": climate_score,
        "social_equity": equity_score,
        "mobility_improvement": mobility_score,
        "cost_efficiency": cost_efficiency,
        "normative_compliance": normative_score,
    }


def run(input: dict) -> dict:
    """
    Computes quantitative indicators for three predefined scenarios.

    Args:
        input: {
            "scenario_a_neighborhoods": list[str],  -- IDs for Scenario A
            "scenario_b_neighborhoods": list[str],  -- IDs for Scenario B
            "scenario_c_neighborhoods": list[str],  -- IDs for Scenario C
        }
    Returns:
        Standard tool contract: result (three scored scenarios), metadata,
        confidence, data_gaps.
    """
    scenario_a_ids: list[str] = input.get("scenario_a_neighborhoods", [])
    scenario_b_ids: list[str] = input.get("scenario_b_neighborhoods", [])
    scenario_c_ids: list[str] = input.get("scenario_c_neighborhoods", [])

    def _build_scenario(label: str, focus: str, ids: list[str]) -> dict:
        scores = _score_scenario(ids)
        nbs_detail = [
            {
                "id": i,
                "name": _NB[i]["name"],
                "estimated_cost_brl": _estimate_cost_brl(_NB[i]),
                "population_benefited": _NB[i]["population"],
                "flood_risk": _NB[i]["flood_risk"],
                "vulnerability": _NB[i]["vulnerability"],
            }
            for i in ids if i in _NB
        ]
        total_cost = sum(n["estimated_cost_brl"] for n in nbs_detail)
        total_pop = sum(n["population_benefited"] for n in nbs_detail)
        return {
            "label": label,
            "focus": focus,
            "neighborhoods": nbs_detail,
            "total_estimated_cost_brl": total_cost,
            "total_population_benefited": total_pop,
            "indicators": scores,
        }

    scenario_a = _build_scenario(
        "A", "Máxima redução de risco climático", scenario_a_ids
    )
    scenario_b = _build_scenario(
        "B", "Máxima equidade socioespacial", scenario_b_ids
    )
    scenario_c = _build_scenario(
        "C", "Melhor relação custo-benefício e mobilidade", scenario_c_ids
    )

    return {
        "result": {
            "scenarios": [scenario_a, scenario_b, scenario_c],
            "radar_dimensions": [
                "climate_risk_reduction",
                "social_equity",
                "mobility_improvement",
                "cost_efficiency",
                "normative_compliance",
            ],
            "cost_reference_note": (
                f"Cost estimated at R$ {_COST_PER_KM_BRL:,}/km linear of drainage works "
                "(SINAPI reference, ±25% actual variation)"
            ),
        },
        "metadata": {
            "source": "ScenarioTool — indicator computation over synthetic data",
            "timestamp": datetime.now().isoformat(),
            "scenarios_generated": 3,
        },
        "confidence": 0.75,
        "data_gaps": [
            "Detailed engineering cost estimates not available (SINAPI proxy used)",
            "Social co-benefit multipliers not modelled",
            "Climate projections (2030/2050) not factored into cost-benefit",
        ],
    }
