from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any, Iterable

import requests


GBIF_BASE = "https://api.gbif.org/v1"


class GBIFError(RuntimeError):
    pass


@dataclass(frozen=True)
class TaxonMatch:
    key: int
    scientific_name: str
    canonical_name: str
    rank: str | None
    confidence: int | None


class GBIFClient:
    """Thin client around GBIF public APIs used by the Spark ingestion pipeline."""

    def __init__(self, timeout: int = 30, user_agent: str = "BiotaFlux/1.0 educational-capstone"):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": user_agent, "Accept": "application/json"})

    def _get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        try:
            response = self.session.get(f"{GBIF_BASE}{path}", params=params or {}, timeout=self.timeout)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as exc:
            raise GBIFError(f"GBIF request failed: {exc}") from exc
        except ValueError as exc:
            raise GBIFError("GBIF returned invalid JSON") from exc

    def match_species(self, scientific_name: str) -> TaxonMatch:
        data = self._get("/species/match", {"name": scientific_name})
        key = data.get("usageKey")
        if not key:
            raise GBIFError(f"GBIF could not match species '{scientific_name}'")
        return TaxonMatch(
            key=int(key),
            scientific_name=data.get("scientificName") or scientific_name,
            canonical_name=data.get("canonicalName") or scientific_name,
            rank=data.get("rank"),
            confidence=data.get("confidence"),
        )

    def iter_occurrences(
        self,
        taxon_key: int,
        year_range: tuple[int, int],
        countries: Iterable[str] | None = None,
        page_size: int = 300,
        max_records: int = 3000,
    ):
        offset = 0
        while offset < max_records:
            params: dict[str, Any] = {
                "taxon_key": taxon_key,
                "year": f"{year_range[0]},{year_range[1]}",
                "has_coordinate": "true",
                "has_geospatial_issue": "false",
                "limit": min(page_size, 300),
                "offset": offset,
            }
            if countries:
                params["country"] = list(countries)
            payload = self._get("/occurrence/search", params)
            rows = payload.get("results", [])
            if not rows:
                break
            yield from rows
            offset += len(rows)
            if payload.get("endOfRecords") or len(rows) < params["limit"]:
                break
            time.sleep(0.15)
