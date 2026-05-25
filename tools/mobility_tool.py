"""
MobilityTool — Layer 3 / Paper Table 2.

Simulates traffic flow model and evacuation route analysis that would come
from a municipal traffic management system or ANTP/EMBARQ datasets.
"""

from datetime import datetime

# ---------------------------------------------------------------------------
# Synthetic mobility dataset
# ---------------------------------------------------------------------------

_MOBILITY_DB: dict[str, dict] = {
    "NB01": {
        "name": "Jardim das Palmeiras",
        "road_capacity_vehicles_h": 1200,
        "avg_congestion_index": 0.71,       # 0=free, 1=gridlock
        "evacuation_route_access": "limited",  # free | limited | blocked
        "critical_bottlenecks": ["Ponte das Palmeiras (single lane)"],
        "public_transit_coverage": 0.45,    # fraction of area within 400m of stop
        "pedestrian_infrastructure": 0.28,
        "avg_travel_time_to_hospital_min": 28,
        "flood_impact_on_roads": "severe",  # none | moderate | severe
    },
    "NB02": {
        "name": "Vila Nova Santos",
        "road_capacity_vehicles_h": 2800,
        "avg_congestion_index": 0.48,
        "evacuation_route_access": "free",
        "critical_bottlenecks": [],
        "public_transit_coverage": 0.72,
        "pedestrian_infrastructure": 0.61,
        "avg_travel_time_to_hospital_min": 14,
        "flood_impact_on_roads": "moderate",
    },
    "NB03": {
        "name": "Bairro do Pinheiro",
        "road_capacity_vehicles_h": 3500,
        "avg_congestion_index": 0.31,
        "evacuation_route_access": "free",
        "critical_bottlenecks": [],
        "public_transit_coverage": 0.88,
        "pedestrian_infrastructure": 0.85,
        "avg_travel_time_to_hospital_min": 8,
        "flood_impact_on_roads": "none",
    },
    "NB04": {
        "name": "Conjunto Habitacional Central",
        "road_capacity_vehicles_h": 900,
        "avg_congestion_index": 0.82,
        "evacuation_route_access": "limited",
        "critical_bottlenecks": ["Viaduto Central (overloaded)", "Rua das Mangueiras (unpaved)"],
        "public_transit_coverage": 0.38,
        "pedestrian_infrastructure": 0.22,
        "avg_travel_time_to_hospital_min": 35,
        "flood_impact_on_roads": "severe",
    },
    "NB05": {
        "name": "Parque Industrial",
        "road_capacity_vehicles_h": 4200,
        "avg_congestion_index": 0.55,
        "evacuation_route_access": "free",
        "critical_bottlenecks": ["Av. Industrial (peak hours)"],
        "public_transit_coverage": 0.42,
        "pedestrian_infrastructure": 0.30,
        "avg_travel_time_to_hospital_min": 18,
        "flood_impact_on_roads": "moderate",
    },
    "NB06": {
        "name": "Alto da Boa Vista",
        "road_capacity_vehicles_h": 2200,
        "avg_congestion_index": 0.22,
        "evacuation_route_access": "free",
        "critical_bottlenecks": [],
        "public_transit_coverage": 0.65,
        "pedestrian_infrastructure": 0.78,
        "avg_travel_time_to_hospital_min": 12,
        "flood_impact_on_roads": "none",
    },
    "NB07": {
        "name": "Baixada dos Rios",
        "road_capacity_vehicles_h": 700,
        "avg_congestion_index": 0.91,
        "evacuation_route_access": "blocked",
        "critical_bottlenecks": [
            "Rua do Rio (floods seasonally)",
            "Passarela dos Rios (pedestrian only)",
        ],
        "public_transit_coverage": 0.29,
        "pedestrian_infrastructure": 0.15,
        "avg_travel_time_to_hospital_min": 52,
        "flood_impact_on_roads": "severe",
    },
    "NB08": {
        "name": "Centro Histórico",
        "road_capacity_vehicles_h": 3100,
        "avg_congestion_index": 0.69,
        "evacuation_route_access": "free",
        "critical_bottlenecks": ["Praça Central (one-way)"],
        "public_transit_coverage": 0.95,
        "pedestrian_infrastructure": 0.82,
        "avg_travel_time_to_hospital_min": 6,
        "flood_impact_on_roads": "moderate",
    },
    "NB09": {
        "name": "Vila Esperança",
        "road_capacity_vehicles_h": 850,
        "avg_congestion_index": 0.78,
        "evacuation_route_access": "limited",
        "critical_bottlenecks": ["Rua Esperança (narrow + unpaved)"],
        "public_transit_coverage": 0.33,
        "pedestrian_infrastructure": 0.20,
        "avg_travel_time_to_hospital_min": 41,
        "flood_impact_on_roads": "severe",
    },
    "NB10": {
        "name": "Morro do Cruzeiro",
        "road_capacity_vehicles_h": 1100,
        "avg_congestion_index": 0.61,
        "evacuation_route_access": "limited",
        "critical_bottlenecks": ["Estrada do Morro (single-lane mountain road)"],
        "public_transit_coverage": 0.41,
        "pedestrian_infrastructure": 0.35,
        "avg_travel_time_to_hospital_min": 33,
        "flood_impact_on_roads": "moderate",
    },
}

_ALL_IDS = list(_MOBILITY_DB.keys())


def run(input: dict) -> dict:
    """
    Returns mobility and accessibility data for one or more neighborhoods.

    Args:
        input: {
            "neighborhood_ids": list[str] | ["all"],
            "analysis_type": str  -- "general" | "evacuation" | "transit_equity"
        }
    Returns:
        Standard tool contract: result, metadata, confidence, data_gaps.
    """
    neighborhood_ids: list[str] = input.get("neighborhood_ids", ["all"])
    analysis_type: str = input.get("analysis_type", "general")

    if "all" in neighborhood_ids:
        ids_to_query = _ALL_IDS
    else:
        ids_to_query = [i for i in neighborhood_ids if i in _MOBILITY_DB]

    results: dict[str, dict] = {}
    for nb_id in ids_to_query:
        raw = _MOBILITY_DB[nb_id]

        if analysis_type == "evacuation":
            results[nb_id] = {
                "name": raw["name"],
                "evacuation_route_access": raw["evacuation_route_access"],
                "critical_bottlenecks": raw["critical_bottlenecks"],
                "avg_travel_time_to_hospital_min": raw["avg_travel_time_to_hospital_min"],
                "flood_impact_on_roads": raw["flood_impact_on_roads"],
            }
        elif analysis_type == "transit_equity":
            results[nb_id] = {
                "name": raw["name"],
                "public_transit_coverage": raw["public_transit_coverage"],
                "pedestrian_infrastructure": raw["pedestrian_infrastructure"],
                "avg_travel_time_to_hospital_min": raw["avg_travel_time_to_hospital_min"],
            }
        else:  # general
            results[nb_id] = {k: v for k, v in raw.items()}

    # Summary metrics
    if ids_to_query:
        blocked_count = sum(
            1 for nb_id in ids_to_query
            if _MOBILITY_DB[nb_id]["evacuation_route_access"] == "blocked"
        )
        severe_flood_impact = sum(
            1 for nb_id in ids_to_query
            if _MOBILITY_DB[nb_id]["flood_impact_on_roads"] == "severe"
        )
        summary = {
            "neighborhoods_with_blocked_evacuation": blocked_count,
            "neighborhoods_with_severe_flood_road_impact": severe_flood_impact,
            "avg_congestion_index": round(
                sum(_MOBILITY_DB[i]["avg_congestion_index"] for i in ids_to_query) / len(ids_to_query), 3
            ),
        }
    else:
        summary = {}

    return {
        "result": {"neighborhoods": results, "summary": summary},
        "metadata": {
            "source": "Synthetic traffic model (demonstration only — not real traffic counts)",
            "timestamp": datetime.now().isoformat(),
            "model": "Static capacity model (does not include dynamic routing)",
        },
        "confidence": 0.72,
        "data_gaps": [
            "Real-time traffic telemetry not available",
            "Dynamic flood road-closure simulation not included",
            "Freight and emergency-vehicle priority lanes not modelled",
        ],
    }
