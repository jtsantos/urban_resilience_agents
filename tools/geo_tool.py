"""
GeoTool — Layer 3 / Paper Table 2.

Provides spatial analysis using GeoPandas over the synthetic neighborhoods
GeoJSON. Simulates IBGE shapefile operations and land-use layer queries.
"""

from datetime import datetime
from pathlib import Path
import json

# Lazy-import GeoPandas to keep import time down when not needed
def _load_gdf():
    import geopandas as gpd
    geojson_path = Path(__file__).parent.parent / "data" / "sample" / "neighborhoods.geojson"
    return gpd.read_file(geojson_path)


def run(input: dict) -> dict:
    """
    Returns spatial attributes and derived metrics for neighborhoods.

    Args:
        input: {
            "query_type": str  -- one of: "all_neighborhoods", "high_risk_areas",
                                  "zeis_zones", "infrastructure_gaps", "spatial_summary"
            "risk_threshold": float  -- flood_risk threshold (default 0.60)
            "vulnerability_threshold": float  -- vulnerability_index threshold (default 0.70)
        }
    Returns:
        Standard tool contract: result, metadata, confidence, data_gaps.
    """
    query_type: str = input.get("query_type", "all_neighborhoods")
    risk_threshold: float = float(input.get("risk_threshold", 0.60))
    vuln_threshold: float = float(input.get("vulnerability_threshold", 0.70))

    try:
        gdf = _load_gdf()
    except Exception as e:
        return {
            "result": {},
            "metadata": {"error": str(e)},
            "confidence": 0.0,
            "data_gaps": ["GeoJSON file could not be loaded"],
        }

    if query_type == "all_neighborhoods":
        features = _serialize_gdf(gdf)
        result = {"neighborhoods": features, "count": len(features)}

    elif query_type == "high_risk_areas":
        filtered = gdf[gdf["flood_risk"] >= risk_threshold]
        features = _serialize_gdf(filtered)
        result = {
            "high_risk_neighborhoods": features,
            "count": len(features),
            "threshold_used": risk_threshold,
            "total_population_at_risk": int(filtered["population"].sum()),
        }

    elif query_type == "zeis_zones":
        zeis = gdf[gdf["zoning"].str.startswith("ZEIS")]
        features = _serialize_gdf(zeis)
        result = {
            "zeis_neighborhoods": features,
            "count": len(features),
            "total_population": int(zeis["population"].sum()),
            "avg_vulnerability": round(float(zeis["vulnerability_index"].mean()), 3),
        }

    elif query_type == "infrastructure_gaps":
        gaps = gdf[(gdf["drainage_coverage_pct"] < 40) | (gdf["infrastructure_deficit"] >= 0.60)]
        features = _serialize_gdf(gaps)
        result = {
            "infrastructure_gap_neighborhoods": features,
            "count": len(features),
            "avg_drainage_coverage_pct": round(float(gaps["drainage_coverage_pct"].mean()), 1),
            "total_population_affected": int(gaps["population"].sum()),
        }

    elif query_type == "spatial_summary":
        result = {
            "total_neighborhoods": len(gdf),
            "total_population": int(gdf["population"].sum()),
            "total_area_km2": round(float(gdf["area_km2"].sum()), 1),
            "avg_flood_risk": round(float(gdf["flood_risk"].mean()), 3),
            "avg_vulnerability_index": round(float(gdf["vulnerability_index"].mean()), 3),
            "avg_drainage_coverage_pct": round(float(gdf["drainage_coverage_pct"].mean()), 1),
            "neighborhoods_high_flood_risk": int((gdf["flood_risk"] >= risk_threshold).sum()),
            "neighborhoods_high_vulnerability": int((gdf["vulnerability_index"] >= vuln_threshold).sum()),
            "population_in_zeis": int(gdf[gdf["zoning"].str.startswith("ZEIS")]["population"].sum()),
        }
    else:
        result = {"error": f"Unknown query_type: {query_type}"}

    return {
        "result": result,
        "metadata": {
            "source": "Synthetic IBGE/municipal GIS data (demonstration only)",
            "timestamp": datetime.now().isoformat(),
            "crs": "WGS84 (EPSG:4326)",
            "data_vintage": "2024 (synthetic)",
        },
        "confidence": 0.85,
        "data_gaps": [
            "Actual cadastral parcel data not available (neighborhood-level aggregates only)",
            "Topographic slope data not included in this dataset",
        ],
    }


def _serialize_gdf(gdf) -> list[dict]:
    """Convert GeoDataFrame rows to plain dicts (drop geometry for JSON)."""
    records = []
    for _, row in gdf.iterrows():
        rec = {col: row[col] for col in gdf.columns if col != "geometry"}
        # Convert numpy types to Python native for JSON serialisation
        for k, v in rec.items():
            if hasattr(v, "item"):
                rec[k] = v.item()
        records.append(rec)
    return records
