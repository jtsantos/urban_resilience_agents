"""
ClimaTool — Layer 3 / Paper Table 2.

Simulates climate risk data that would come from INMET historical series and
ERA5 reanalysis. All data is synthetic but structurally realistic for a
mid-size city in the state of São Paulo.
"""

from datetime import datetime

# ---------------------------------------------------------------------------
# Synthetic climate dataset (deterministic — no random seeds needed)
# ---------------------------------------------------------------------------

_CLIMATE_DB: dict[str, dict] = {
    "NB01": {
        "name": "Jardim das Palmeiras",
        "flood_risk": 0.88,
        "heat_index": 0.62,
        "annual_precipitation_anomaly_mm": 245,
        "flood_events_10y": 9,
        "avg_temp_increase_c": 1.4,
        "drought_risk": 0.22,
        "critical_infrastructure_at_risk": ["UBS Jardim das Palmeiras", "EMEF São Jorge"],
    },
    "NB02": {
        "name": "Vila Nova Santos",
        "flood_risk": 0.47,
        "heat_index": 0.71,
        "annual_precipitation_anomaly_mm": 180,
        "flood_events_10y": 3,
        "avg_temp_increase_c": 1.5,
        "drought_risk": 0.18,
        "critical_infrastructure_at_risk": ["EMEF Vila Nova"],
    },
    "NB03": {
        "name": "Bairro do Pinheiro",
        "flood_risk": 0.18,
        "heat_index": 0.31,
        "annual_precipitation_anomaly_mm": 95,
        "flood_events_10y": 0,
        "avg_temp_increase_c": 1.1,
        "drought_risk": 0.12,
        "critical_infrastructure_at_risk": ["Hospital Regional"],
    },
    "NB04": {
        "name": "Conjunto Habitacional Central",
        "flood_risk": 0.65,
        "heat_index": 0.79,
        "annual_precipitation_anomaly_mm": 210,
        "flood_events_10y": 6,
        "avg_temp_increase_c": 1.6,
        "drought_risk": 0.15,
        "critical_infrastructure_at_risk": ["UBS Central", "EMEI Girassol", "EMEF 1º de Maio"],
    },
    "NB05": {
        "name": "Parque Industrial",
        "flood_risk": 0.52,
        "heat_index": 0.83,
        "annual_precipitation_anomaly_mm": 190,
        "flood_events_10y": 4,
        "avg_temp_increase_c": 1.7,
        "drought_risk": 0.10,
        "critical_infrastructure_at_risk": [],
    },
    "NB06": {
        "name": "Alto da Boa Vista",
        "flood_risk": 0.12,
        "heat_index": 0.22,
        "annual_precipitation_anomaly_mm": 70,
        "flood_events_10y": 0,
        "avg_temp_increase_c": 0.9,
        "drought_risk": 0.08,
        "critical_infrastructure_at_risk": [],
    },
    "NB07": {
        "name": "Baixada dos Rios",
        "flood_risk": 0.97,
        "heat_index": 0.55,
        "annual_precipitation_anomaly_mm": 310,
        "flood_events_10y": 12,
        "avg_temp_increase_c": 1.3,
        "drought_risk": 0.05,
        "critical_infrastructure_at_risk": ["UBS Baixada", "EMEF Rio Verde"],
    },
    "NB08": {
        "name": "Centro Histórico",
        "flood_risk": 0.41,
        "heat_index": 0.67,
        "annual_precipitation_anomaly_mm": 155,
        "flood_events_10y": 2,
        "avg_temp_increase_c": 1.5,
        "drought_risk": 0.14,
        "critical_infrastructure_at_risk": ["Hospital Central", "Prefeitura Municipal"],
    },
    "NB09": {
        "name": "Vila Esperança",
        "flood_risk": 0.79,
        "heat_index": 0.73,
        "annual_precipitation_anomaly_mm": 260,
        "flood_events_10y": 8,
        "avg_temp_increase_c": 1.5,
        "drought_risk": 0.19,
        "critical_infrastructure_at_risk": ["UBS Esperança", "EMEF Paulo Freire"],
    },
    "NB10": {
        "name": "Morro do Cruzeiro",
        "flood_risk": 0.58,
        "heat_index": 0.48,
        "annual_precipitation_anomaly_mm": 200,
        "flood_events_10y": 5,
        "avg_temp_increase_c": 1.3,
        "drought_risk": 0.20,
        "critical_infrastructure_at_risk": ["UBS Cruzeiro"],
    },
}

_ALL_IDS = list(_CLIMATE_DB.keys())


def run(input: dict) -> dict:
    """
    Returns climate risk data for one or more neighborhoods.

    Args:
        input: {
            "neighborhood_ids": list[str] | ["all"],
            "risk_types": list[str]  -- subset of: flood, heat, precipitation, drought
        }
    Returns:
        Standard tool contract: result, metadata, confidence, data_gaps.
    """
    neighborhood_ids: list[str] = input.get("neighborhood_ids", ["all"])
    risk_types: list[str] = input.get("risk_types", ["flood", "heat", "precipitation", "drought"])

    if "all" in neighborhood_ids:
        ids_to_query = _ALL_IDS
    else:
        ids_to_query = [i for i in neighborhood_ids if i in _CLIMATE_DB]

    results: dict[str, dict] = {}
    for nb_id in ids_to_query:
        raw = _CLIMATE_DB[nb_id]
        entry: dict = {"name": raw["name"]}

        if "flood" in risk_types:
            entry["flood_risk"] = raw["flood_risk"]
            entry["flood_events_10y"] = raw["flood_events_10y"]

        if "heat" in risk_types:
            entry["heat_index"] = raw["heat_index"]
            entry["avg_temp_increase_c"] = raw["avg_temp_increase_c"]

        if "precipitation" in risk_types:
            entry["annual_precipitation_anomaly_mm"] = raw["annual_precipitation_anomaly_mm"]

        if "drought" in risk_types:
            entry["drought_risk"] = raw["drought_risk"]

        entry["critical_infrastructure_at_risk"] = raw["critical_infrastructure_at_risk"]
        results[nb_id] = entry

    return {
        "result": results,
        "metadata": {
            "source": "Synthetic INMET/ERA5 data (demonstration only — not real measurements)",
            "reference_period": "2014–2024",
            "timestamp": datetime.now().isoformat(),
            "coverage": f"{len(results)} neighborhoods",
            "spatial_resolution": "neighborhood-level aggregate",
        },
        "confidence": 0.80,
        "data_gaps": [
            "Real-time sensor data not available (synthetic values used)",
            "Sub-neighborhood spatial variation not captured",
            "Climate projection scenarios (SSP2/SSP5) not included in this dataset",
        ],
    }
