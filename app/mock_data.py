from __future__ import annotations

from datetime import date

import pandas as pd


SIGNALS = pd.DataFrame([
    {
        "signal_id": "BF-2041", "taxon_key": 2480487, "scientific_name": "Merops apiaster",
        "common_name": "European bee-eater", "surprise_score": 91.4, "severity": "exceptional",
        "recent_latitude": 52.486, "recent_longitude": 13.367, "baseline_latitude": 41.158,
        "baseline_longitude": -8.629, "distance_km": 2080.0, "recent_count": 17,
        "baseline_count": 132, "evidence_quality": 0.93, "latest_event_date": "2026-07-29",
        "country_code": "DE", "status": "investigating", "family": "Meropidae", "kingdom": "Animalia",
        "thumbnail_url": "", "description": "Long-distance migratory bird associated with warm open habitats.",
    },
    {
        "signal_id": "BF-1988", "taxon_key": 2434519, "scientific_name": "Genetta genetta",
        "common_name": "Common genet", "surprise_score": 84.7, "severity": "exceptional",
        "recent_latitude": 47.218, "recent_longitude": -1.553, "baseline_latitude": 39.400,
        "baseline_longitude": -6.100, "distance_km": 960.0, "recent_count": 9,
        "baseline_count": 88, "evidence_quality": 0.89, "latest_event_date": "2026-06-18",
        "country_code": "FR", "status": "new", "family": "Viverridae", "kingdom": "Animalia",
        "thumbnail_url": "", "description": "Small carnivoran with a historically southwestern European distribution.",
    },
    {
        "signal_id": "BF-1872", "taxon_key": 2441041, "scientific_name": "Argiope bruennichi",
        "common_name": "Wasp spider", "surprise_score": 76.8, "severity": "high",
        "recent_latitude": 55.676, "recent_longitude": 12.568, "baseline_latitude": 48.856,
        "baseline_longitude": 2.352, "distance_km": 1026.0, "recent_count": 21,
        "baseline_count": 204, "evidence_quality": 0.91, "latest_event_date": "2026-08-02",
        "country_code": "DK", "status": "new", "family": "Araneidae", "kingdom": "Animalia",
        "thumbnail_url": "", "description": "Orb-weaving spider known for conspicuous yellow-and-black abdominal markings.",
    },
    {
        "signal_id": "BF-1765", "taxon_key": 5229208, "scientific_name": "Carpobrotus edulis",
        "common_name": "Hottentot fig", "surprise_score": 69.2, "severity": "high",
        "recent_latitude": 50.820, "recent_longitude": -0.137, "baseline_latitude": 38.716,
        "baseline_longitude": -9.139, "distance_km": 1580.0, "recent_count": 14,
        "baseline_count": 166, "evidence_quality": 0.86, "latest_event_date": "2026-07-12",
        "country_code": "GB", "status": "review", "family": "Aizoaceae", "kingdom": "Plantae",
        "thumbnail_url": "", "description": "Succulent coastal plant recorded widely outside its native southern African range.",
    },
    {
        "signal_id": "BF-1643", "taxon_key": 2493341, "scientific_name": "Upupa epops",
        "common_name": "Eurasian hoopoe", "surprise_score": 58.5, "severity": "emerging",
        "recent_latitude": 53.480, "recent_longitude": -2.242, "baseline_latitude": 40.416,
        "baseline_longitude": -3.703, "distance_km": 1460.0, "recent_count": 7,
        "baseline_count": 98, "evidence_quality": 0.81, "latest_event_date": "2026-05-30",
        "country_code": "GB", "status": "monitor", "family": "Upupidae", "kingdom": "Animalia",
        "thumbnail_url": "", "description": "Distinctive migratory bird of warm open country and grassland.",
    },
])

EVIDENCE = pd.DataFrame([
    {"signal_id": "BF-2041", "event_date": "2026-07-29", "latitude": 52.486, "longitude": 13.367, "locality": "Berlin", "basis_of_record": "HUMAN_OBSERVATION", "source": "GBIF", "coordinate_uncertainty_m": 40},
    {"signal_id": "BF-2041", "event_date": "2026-07-23", "latitude": 52.541, "longitude": 13.401, "locality": "Berlin", "basis_of_record": "HUMAN_OBSERVATION", "source": "GBIF", "coordinate_uncertainty_m": 80},
    {"signal_id": "BF-2041", "event_date": "2026-07-14", "latitude": 52.402, "longitude": 13.218, "locality": "Potsdam", "basis_of_record": "HUMAN_OBSERVATION", "source": "GBIF", "coordinate_uncertainty_m": 65},
    {"signal_id": "BF-1988", "event_date": "2026-06-18", "latitude": 47.218, "longitude": -1.553, "locality": "Nantes", "basis_of_record": "HUMAN_OBSERVATION", "source": "GBIF", "coordinate_uncertainty_m": 120},
    {"signal_id": "BF-1872", "event_date": "2026-08-02", "latitude": 55.676, "longitude": 12.568, "locality": "Copenhagen", "basis_of_record": "HUMAN_OBSERVATION", "source": "GBIF", "coordinate_uncertainty_m": 30},
])

INVESTIGATIONS = pd.DataFrame([
    {"investigation_id": "INV-0091", "signal_id": "BF-2041", "title": "Northern bee-eater observations", "status": "review", "scientific_name": "Merops apiaster", "common_name": "European bee-eater", "surprise_score": 91.4, "severity": "exceptional", "updated_at": "2026-08-08 21:16"},
    {"investigation_id": "INV-0084", "signal_id": "BF-1765", "title": "Coastal plant range evidence", "status": "open", "scientific_name": "Carpobrotus edulis", "common_name": "Hottentot fig", "surprise_score": 69.2, "severity": "high", "updated_at": "2026-08-08 18:42"},
    {"investigation_id": "INV-0077", "signal_id": "BF-1643", "title": "Hoopoe northern sightings", "status": "insufficient_evidence", "scientific_name": "Upupa epops", "common_name": "Eurasian hoopoe", "surprise_score": 58.5, "severity": "emerging", "updated_at": "2026-08-07 09:10"},
])

TIMELINE = pd.DataFrame([
    {"year": y, "observations": v}
    for y, v in zip(range(2010, 2027), [8, 12, 10, 14, 11, 15, 13, 18, 17, 14, 16, 19, 22, 24, 31, 44, 57])
])
