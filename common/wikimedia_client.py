from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import requests


WIKI_API = "https://en.wikipedia.org/w/api.php"


class WikimediaError(RuntimeError):
    pass


@dataclass(frozen=True)
class SpeciesContext:
    title: str
    extract: str
    description: str | None
    page_url: str | None
    thumbnail_url: str | None


class WikimediaClient:
    """Retrieves unstructured species context from the MediaWiki REST-compatible API."""

    def __init__(self, timeout: int = 25):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "BiotaFlux/1.0 educational-capstone"})

    def _query(self, params: dict[str, Any]) -> dict[str, Any]:
        try:
            r = self.session.get(WIKI_API, params=params, timeout=self.timeout)
            r.raise_for_status()
            return r.json()
        except requests.RequestException as exc:
            raise WikimediaError(f"Wikimedia request failed: {exc}") from exc
        except ValueError as exc:
            raise WikimediaError("Wikimedia returned invalid JSON") from exc

    def species_context(self, scientific_name: str) -> SpeciesContext | None:
        search = self._query({
            "action": "query",
            "list": "search",
            "srsearch": scientific_name,
            "srlimit": 1,
            "format": "json",
            "origin": "*",
        })
        hits = search.get("query", {}).get("search", [])
        if not hits:
            return None
        title = hits[0]["title"]
        page = self._query({
            "action": "query",
            "prop": "extracts|description|pageimages|info",
            "exintro": 1,
            "explaintext": 1,
            "inprop": "url",
            "piprop": "thumbnail",
            "pithumbsize": 1000,
            "titles": title,
            "format": "json",
            "origin": "*",
        })
        pages = page.get("query", {}).get("pages", {})
        if not pages:
            return None
        value = next(iter(pages.values()))
        return SpeciesContext(
            title=value.get("title") or title,
            extract=value.get("extract") or "",
            description=value.get("description"),
            page_url=value.get("fullurl"),
            thumbnail_url=(value.get("thumbnail") or {}).get("source"),
        )
