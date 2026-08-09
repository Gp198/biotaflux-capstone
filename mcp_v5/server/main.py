from __future__ import annotations

import os
import threading
import time
from typing import Any

from fastmcp import FastMCP
from starlette.responses import JSONResponse

from server.repository import Repository
from server.search import semantic_search, warm_model


mcp = FastMCP(
    "BiotaFlux Biodiversity Intelligence",
    instructions=(
        "Use these tools to retrieve BiotaFlux biodiversity evidence and manage "
        "auditable human-review workflows. A Surprise Score is an observational "
        "anomaly ranking, not a probability of ecological range shift and not "
        "evidence of climate causation. Never invent evidence or identifiers."
    ),
)
repo = Repository()


def _failure(tool_name: str, inputs: dict[str, Any], exc: Exception) -> dict[str, Any]:
    output = {
        "ok": False,
        "error": str(exc),
        "error_type": type(exc).__name__,
    }
    repo.log(tool_name, inputs, output, False)
    return output


@mcp.custom_route("/health", methods=["GET"])
async def health(_request):
    """Lightweight process health. Does not block on Lakebase."""
    return JSONResponse(
        {
            "status": "ok",
            "service": "biotaflux-mcp",
            "build": "v5-pg8000-ready",
            "transport": "streamable-http",
            "mcp_path": "/mcp",
            "domain": "biodiversity-change-intelligence",
        },
        status_code=200,
    )


@mcp.custom_route("/ready", methods=["GET"])
async def ready(_request):
    """Deep readiness check for OAuth + Lakebase + vector model."""
    started = time.perf_counter()
    try:
        database = repo.health()
        database_ms = (time.perf_counter() - started) * 1000
        model_started = time.perf_counter()
        embedding = warm_model()
        model_ms = (time.perf_counter() - model_started) * 1000
        return JSONResponse(
            {
                "status": "ready",
                "service": "biotaflux-mcp",
                "build": "v5-pg8000-ready",
                "database": database,
                "embedding": embedding,
                "latency_ms": {
                    "database": round(database_ms),
                    "embedding_model": round(model_ms),
                    "total": round((time.perf_counter() - started) * 1000),
                },
            },
            status_code=200,
        )
    except Exception as exc:
        return JSONResponse(
            {
                "status": "degraded",
                "service": "biotaflux-mcp",
                "build": "v5-pg8000-ready",
                "error": str(exc),
                "error_type": type(exc).__name__,
                "latency_ms": round((time.perf_counter() - started) * 1000),
            },
            status_code=503,
        )


def _warm_dependencies() -> None:
    """Warm Lakebase and embeddings after app startup without delaying /health."""
    try:
        started = time.perf_counter()
        database = repo.health()
        print(
            f"[biotaflux-warmup] database ready in "
            f"{(time.perf_counter() - started) * 1000:.0f} ms: {database}",
            flush=True,
        )
    except Exception as exc:
        print(f"[biotaflux-warmup] database warmup failed: {exc}", flush=True)

    try:
        started = time.perf_counter()
        embedding = warm_model()
        print(
            f"[biotaflux-warmup] embedding ready in "
            f"{(time.perf_counter() - started) * 1000:.0f} ms: {embedding}",
            flush=True,
        )
    except Exception as exc:
        print(f"[biotaflux-warmup] embedding warmup failed: {exc}", flush=True)


@mcp.tool()
def search_species_knowledge(query: str, top_k: int = 5) -> dict[str, Any]:
    """Semantically search the BiotaFlux Stage 06 evidence corpus.

    Args:
        query: Natural-language biodiversity, species-context, or evidence question.
        top_k: Number of ranked evidence chunks to return, clamped to 1-20.

    Returns:
        Ranked semantic evidence chunks with source URLs and cosine similarity.
    """
    inputs = {"query": query, "top_k": top_k}
    try:
        if not query or not query.strip():
            raise ValueError("query cannot be empty")
        top_k = min(max(int(top_k), 1), 20)
        results = semantic_search(query, top_k)
        output = {
            "ok": True,
            "query": query.strip(),
            "count": len(results),
            "results": results,
            "interpretation": "retrieved context; not a causal biological conclusion",
        }
        repo.log("search_species_knowledge", inputs, output)
        return output
    except Exception as exc:
        return _failure("search_species_knowledge", inputs, exc)


@mcp.tool()
def list_surprise_signals(
    min_score: float = 45,
    limit: int = 10,
    status: str | None = None,
) -> dict[str, Any]:
    """List current BiotaFlux observational-surprise signals ranked by score.

    Args:
        min_score: Minimum Surprise Score from 0 to 100.
        limit: Maximum signals to return, clamped to 1-50.
        status: Optional workflow status such as new, investigating, review or monitor.

    Returns:
        Ranked signals with evidence quality, observation counts, displacement and workflow status.
    """
    inputs = {"min_score": min_score, "limit": limit, "status": status}
    try:
        min_score = min(max(float(min_score), 0), 100)
        limit = min(max(int(limit), 1), 50)
        if status is not None:
            status = status.strip()
            allowed = {
                "new", "monitor", "investigating", "review", "confirmed_shift",
                "sampling_artifact", "insufficient_evidence", "closed",
            }
            if status not in allowed:
                raise ValueError(f"Invalid status. Allowed: {', '.join(sorted(allowed))}")

        rows = repo.list_signals(min_score, limit, status)
        output = {
            "ok": True,
            "count": len(rows),
            "signals": rows,
            "interpretation": "observational surprise only; Surprise Score is not a probability",
        }
        repo.log("list_surprise_signals", inputs, output)
        return output
    except Exception as exc:
        return _failure("list_surprise_signals", inputs, exc)


@mcp.tool()
def get_signal_evidence(signal_id: str, limit: int = 50) -> dict[str, Any]:
    """Retrieve occurrence-level GBIF evidence supporting a BiotaFlux signal.

    Args:
        signal_id: Existing BiotaFlux signal identifier, for example BF-a1b2c3d4e5.
        limit: Maximum evidence rows to return, clamped to 1-200.

    Returns:
        Evidence rows with event date, coordinates, locality, basis of record, URL and uncertainty.
    """
    inputs = {"signal_id": signal_id, "limit": limit}
    try:
        if not signal_id or not signal_id.strip():
            raise ValueError("signal_id cannot be empty")
        signal_id = signal_id.strip()
        limit = min(max(int(limit), 1), 200)
        rows = repo.evidence(signal_id, limit)
        output = {
            "ok": True,
            "signal_id": signal_id,
            "count": len(rows),
            "evidence": rows,
            "caveat": "absence of GBIF records is not evidence of species absence",
        }
        repo.log("get_signal_evidence", inputs, output)
        return output
    except Exception as exc:
        return _failure("get_signal_evidence", inputs, exc)


@mcp.tool()
def create_investigation(signal_id: str, title: str, rationale: str) -> dict[str, Any]:
    """Create an auditable human-review investigation for a BiotaFlux signal.

    Args:
        signal_id: Existing BiotaFlux signal identifier.
        title: Concise investigation title.
        rationale: Evidence-grounded reason for review and what should be checked.

    Returns:
        Persisted investigation identifier, workflow status and creation timestamp.
    """
    inputs = {"signal_id": signal_id, "title": title, "rationale": rationale}
    try:
        signal_id = (signal_id or "").strip()
        title = (title or "").strip()
        rationale = (rationale or "").strip()
        if not signal_id:
            raise ValueError("signal_id cannot be empty")
        if len(title) < 5:
            raise ValueError("title must contain at least 5 characters")
        if len(rationale) < 20:
            raise ValueError("rationale must contain at least 20 characters")

        created = repo.create_investigation(signal_id, title, rationale)
        output = {
            "ok": True,
            "persisted": True,
            **created,
            "human_review_required": True,
        }
        repo.log("create_investigation", inputs, output)
        return output
    except Exception as exc:
        return _failure("create_investigation", inputs, exc)


@mcp.tool()
def add_investigation_note(
    investigation_id: int,
    note: str,
    evidence_type: str = "analysis",
) -> dict[str, Any]:
    """Attach an auditable evidence, hypothesis, caveat or analysis note to an investigation.

    Args:
        investigation_id: Existing Lakebase investigation identifier.
        note: Text to persist; hypotheses must not be presented as established facts.
        evidence_type: Label such as analysis, literature, sampling_bias, taxonomy or field_evidence.

    Returns:
        Persisted note identifier, evidence type, author and creation timestamp.
    """
    inputs = {
        "investigation_id": investigation_id,
        "note": note,
        "evidence_type": evidence_type,
    }
    try:
        investigation_id = int(investigation_id)
        note = (note or "").strip()
        evidence_type = (evidence_type or "analysis").strip() or "analysis"
        if len(note) < 10:
            raise ValueError("note must contain at least 10 characters")

        created = repo.add_note(investigation_id, note, evidence_type)
        output = {"ok": True, "persisted": True, **created}
        repo.log("add_investigation_note", inputs, output)
        return output
    except Exception as exc:
        return _failure("add_investigation_note", inputs, exc)


@mcp.tool()
def update_investigation_status(investigation_id: int, status: str) -> dict[str, Any]:
    """Move an investigation through the governed human-review workflow.

    Args:
        investigation_id: Existing investigation identifier.
        status: One of open, review, confirmed_shift, sampling_artifact, insufficient_evidence or closed.

    Returns:
        Persisted investigation workflow state and update timestamp.
    """
    inputs = {"investigation_id": investigation_id, "status": status}
    try:
        row = repo.update_status(int(investigation_id), (status or "").strip())
        output = {"ok": True, "persisted": True, **row}
        repo.log("update_investigation_status", inputs, output)
        return output
    except Exception as exc:
        return _failure("update_investigation_status", inputs, exc)


@mcp.tool()
def add_species_to_watchlist(
    taxon_key: int,
    scientific_name: str,
    note: str | None = None,
) -> dict[str, Any]:
    """Add or update a species in the BiotaFlux monitoring watchlist.

    Args:
        taxon_key: GBIF taxon key already present in BiotaFlux.
        scientific_name: Scientific name presented to reviewers.
        note: Optional monitoring rationale or caveat.

    Returns:
        Persisted watchlist record for the species.
    """
    inputs = {
        "taxon_key": taxon_key,
        "scientific_name": scientific_name,
        "note": note,
    }
    try:
        taxon_key = int(taxon_key)
        scientific_name = (scientific_name or "").strip()
        note = note.strip() if isinstance(note, str) else note
        if not scientific_name:
            raise ValueError("scientific_name cannot be empty")

        row = repo.add_watchlist(taxon_key, scientific_name, note)
        output = {"ok": True, "persisted": True, "watchlisted": True, **row}
        repo.log("add_species_to_watchlist", inputs, output)
        return output
    except Exception as exc:
        return _failure("add_species_to_watchlist", inputs, exc)


@mcp.tool()
def resolve_signal(signal_id: str, resolution: str, reviewer_note: str) -> dict[str, Any]:
    """Record an explicitly authorized reviewed resolution for a BiotaFlux signal.

    Args:
        signal_id: Existing BiotaFlux signal identifier.
        resolution: confirmed_shift, sampling_artifact, insufficient_evidence, or monitor.
        reviewer_note: Evidence-grounded rationale for the requested resolution.

    Returns:
        Persisted signal resolution, reviewer metadata and review timestamp.
    """
    inputs = {
        "signal_id": signal_id,
        "resolution": resolution,
        "reviewer_note": reviewer_note,
    }
    try:
        signal_id = (signal_id or "").strip()
        resolution = (resolution or "").strip()
        reviewer_note = (reviewer_note or "").strip()
        if not signal_id:
            raise ValueError("signal_id cannot be empty")
        if len(reviewer_note) < 20:
            raise ValueError("reviewer_note must contain at least 20 characters")

        row = repo.resolve_signal(signal_id, resolution, reviewer_note)
        output = {
            "ok": True,
            "persisted": True,
            **row,
            "human_review_required": True,
        }
        repo.log("resolve_signal", inputs, output)
        return output
    except Exception as exc:
        return _failure("resolve_signal", inputs, exc)


def main():
    # Warm dependencies in the background so the first Playground tool call
    # does not pay database/model initialization cost.
    threading.Thread(
        target=_warm_dependencies,
        daemon=True,
        name="biotaflux-warmup",
    ).start()

    port = int(os.getenv("DATABRICKS_APP_PORT", os.getenv("PORT", "8000")))
    mcp.run(transport="http", host="0.0.0.0", port=port)


if __name__ == "__main__":
    main()
