from __future__ import annotations

import os
from typing import Any

from fastmcp import FastMCP
from starlette.responses import JSONResponse

from server.repository import Repository
from server.search import semantic_search


mcp = FastMCP(
    "BiotaFlux Biodiversity Intelligence",
    instructions=(
        "Use these tools to retrieve BiotaFlux biodiversity evidence and manage human-review workflows. "
        "A Surprise Score is an observation anomaly ranking, not proof of ecological range shift or climate causation."
    ),
)
repo = Repository()


@mcp.custom_route("/health", methods=["GET"])
async def health(_request):
    return JSONResponse({
        "status": "ok",
        "service": "biotaflux-mcp",
        "transport": "streamable-http",
        "mcp_path": "/mcp",
        "domain": "biodiversity-change-intelligence",
    })


@mcp.tool()
def search_species_knowledge(query: str, top_k: int = 5) -> dict[str, Any]:
    """Semantically search unstructured species and BiotaFlux evidence context.

    Args:
        query: Natural-language ecological/evidence question or concept to retrieve.
        top_k: Number of evidence documents to return, clamped to 1-20.

    Returns:
        A dictionary containing the query, result count and semantically ranked evidence documents.
    """
    inputs = {"query": query, "top_k": top_k}
    try:
        results = semantic_search(query, top_k)
        output = {"query": query, "count": len(results), "results": results}
        repo.log("search_species_knowledge", inputs, output)
        return output
    except Exception as exc:
        output = {"error": str(exc)}
        repo.log("search_species_knowledge", inputs, output, False)
        raise


@mcp.tool()
def list_surprise_signals(min_score: float = 45, limit: int = 10, status: str | None = None) -> dict[str, Any]:
    """List BiotaFlux observational-surprise signals ranked by score.

    Args:
        min_score: Minimum Surprise Score from 0 to 100.
        limit: Maximum number of signals to return, clamped to 1-50.
        status: Optional workflow status such as new, investigating, review or monitor.

    Returns:
        Ranked signals with evidence quality, counts, displacement and current review status.
    """
    min_score = min(max(float(min_score), 0), 100)
    limit = min(max(int(limit), 1), 50)
    inputs = {"min_score": min_score, "limit": limit, "status": status}
    try:
        rows = repo.list_signals(min_score, limit, status)
        output = {"count": len(rows), "signals": rows, "interpretation": "observational surprise only"}
        repo.log("list_surprise_signals", inputs, output)
        return output
    except Exception as exc:
        repo.log("list_surprise_signals", inputs, {"error": str(exc)}, False)
        raise


@mcp.tool()
def get_signal_evidence(signal_id: str, limit: int = 50) -> dict[str, Any]:
    """Retrieve occurrence-level evidence supporting a BiotaFlux signal.

    Args:
        signal_id: BiotaFlux signal identifier, for example BF-a1b2c3d4e5.
        limit: Maximum number of recent evidence rows to return, clamped to 1-200.

    Returns:
        GBIF-derived evidence rows including date, coordinates, locality, record basis and uncertainty.
    """
    if not signal_id or not signal_id.strip():
        raise ValueError("signal_id cannot be empty")
    limit = min(max(int(limit), 1), 200)
    inputs = {"signal_id": signal_id, "limit": limit}
    try:
        rows = repo.evidence(signal_id.strip(), limit)
        output = {"signal_id": signal_id, "count": len(rows), "evidence": rows}
        repo.log("get_signal_evidence", inputs, output)
        return output
    except Exception as exc:
        repo.log("get_signal_evidence", inputs, {"error": str(exc)}, False)
        raise


@mcp.tool()
def create_investigation(signal_id: str, title: str, rationale: str) -> dict[str, Any]:
    """Create an auditable human-review investigation for a biodiversity signal.

    Args:
        signal_id: Existing BiotaFlux signal identifier.
        title: Concise investigation title.
        rationale: Why the signal deserves review and what evidence should be checked.

    Returns:
        The created investigation identifier and timestamp. This is a real Lakebase write.
    """
    if len(title.strip()) < 5 or len(rationale.strip()) < 20:
        raise ValueError("Provide a meaningful title and rationale (rationale >= 20 characters).")
    inputs = {"signal_id": signal_id, "title": title, "rationale": rationale}
    try:
        created = repo.create_investigation(signal_id, title.strip(), rationale.strip())
        output = {"status": "created", **created, "human_review_required": True}
        repo.log("create_investigation", inputs, output)
        return output
    except Exception as exc:
        repo.log("create_investigation", inputs, {"error": str(exc)}, False)
        raise


@mcp.tool()
def add_investigation_note(investigation_id: int, note: str, evidence_type: str = "analysis") -> dict[str, Any]:
    """Attach an auditable note or evidence interpretation to an investigation.

    Args:
        investigation_id: Existing Lakebase investigation identifier.
        note: The note to persist; do not present hypotheses as facts.
        evidence_type: Label such as analysis, literature, sampling_bias, taxonomy or field_evidence.

    Returns:
        Persisted note identifier and creation timestamp. This is a real Lakebase write.
    """
    if len(note.strip()) < 10:
        raise ValueError("note must contain at least 10 characters")
    inputs = {"investigation_id": investigation_id, "note": note, "evidence_type": evidence_type}
    try:
        row = repo.add_note(investigation_id, note.strip(), evidence_type.strip() or "analysis")
        output = {"status": "saved", **row}
        repo.log("add_investigation_note", inputs, output)
        return output
    except Exception as exc:
        repo.log("add_investigation_note", inputs, {"error": str(exc)}, False)
        raise


@mcp.tool()
def update_investigation_status(investigation_id: int, status: str) -> dict[str, Any]:
    """Move an investigation through the governed review workflow.

    Args:
        investigation_id: Existing investigation identifier.
        status: One of open, review, confirmed_shift, sampling_artifact, insufficient_evidence, closed.

    Returns:
        Confirmation of the persisted workflow status. This is a real Lakebase write.
    """
    inputs = {"investigation_id": investigation_id, "status": status}
    try:
        repo.update_status(investigation_id, status)
        output = {"investigation_id": investigation_id, "status": status, "persisted": True}
        repo.log("update_investigation_status", inputs, output)
        return output
    except Exception as exc:
        repo.log("update_investigation_status", inputs, {"error": str(exc)}, False)
        raise


@mcp.tool()
def add_species_to_watchlist(taxon_key: int, scientific_name: str, note: str | None = None) -> dict[str, Any]:
    """Add or update a species in the BiotaFlux monitoring watchlist.

    Args:
        taxon_key: GBIF taxon key already present in BiotaFlux.
        scientific_name: Scientific name shown to reviewers.
        note: Optional monitoring rationale.

    Returns:
        Confirmation that monitoring intent was persisted to Lakebase.
    """
    if not scientific_name.strip():
        raise ValueError("scientific_name cannot be empty")
    inputs = {"taxon_key": taxon_key, "scientific_name": scientific_name, "note": note}
    try:
        repo.add_watchlist(taxon_key, scientific_name.strip(), note)
        output = {"taxon_key": taxon_key, "scientific_name": scientific_name, "watchlisted": True}
        repo.log("add_species_to_watchlist", inputs, output)
        return output
    except Exception as exc:
        repo.log("add_species_to_watchlist", inputs, {"error": str(exc)}, False)
        raise


@mcp.tool()
def resolve_signal(signal_id: str, resolution: str, reviewer_note: str) -> dict[str, Any]:
    """Record a reviewed resolution for a BiotaFlux signal.

    Args:
        signal_id: Existing BiotaFlux signal identifier.
        resolution: confirmed_shift, sampling_artifact, insufficient_evidence, or monitor.
        reviewer_note: Evidence-grounded rationale for the resolution.

    Returns:
        Confirmation of the persisted resolution. Use only after evidence review; this is a real Lakebase write.
    """
    if len(reviewer_note.strip()) < 20:
        raise ValueError("reviewer_note must contain at least 20 characters")
    inputs = {"signal_id": signal_id, "resolution": resolution, "reviewer_note": reviewer_note}
    try:
        repo.resolve_signal(signal_id, resolution, reviewer_note.strip())
        output = {"signal_id": signal_id, "resolution": resolution, "persisted": True, "human_review_required": True}
        repo.log("resolve_signal", inputs, output)
        return output
    except Exception as exc:
        repo.log("resolve_signal", inputs, {"error": str(exc)}, False)
        raise


def main():
    port = int(os.getenv("DATABRICKS_APP_PORT", os.getenv("PORT", "8000")))
    mcp.run(transport="http", host="0.0.0.0", port=port)


if __name__ == "__main__":
    main()
