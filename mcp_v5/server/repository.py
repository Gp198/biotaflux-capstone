from __future__ import annotations

import json
import os
import threading
from typing import Any

from server.db import cursor, fetchall_dict, fetchone_dict


def _actor() -> str:
    app_name = os.getenv("DATABRICKS_APP_NAME", "mcp-biotaflux")
    return f"agent:{app_name}"


class Repository:
    def health(self) -> dict[str, Any]:
        from server.db import healthcheck
        return healthcheck()

    def list_signals(
        self,
        min_score: float,
        limit: int,
        status: str | None = None,
    ) -> list[dict[str, Any]]:
        sql = """
        SELECT
            signal_id,
            taxon_key,
            scientific_name,
            common_name,
            surprise_score,
            severity,
            distance_km,
            recent_count,
            baseline_count,
            novel_cell_ratio,
            evidence_quality,
            latest_event_date,
            country_code,
            status,
            reviewer_note,
            reviewed_by,
            reviewed_at
        FROM biotaflux.surprise_signals
        WHERE surprise_score >= %s
        """
        params: list[Any] = [min_score]

        if status:
            sql += " AND status = %s"
            params.append(status)

        sql += " ORDER BY surprise_score DESC, signal_id LIMIT %s"
        params.append(limit)

        with cursor() as (_, cur):
            cur.execute(sql, tuple(params))
            return fetchall_dict(cur)

    def evidence(self, signal_id: str, limit: int) -> list[dict[str, Any]]:
        with cursor() as (_, cur):
            cur.execute(
                """
                SELECT
                    evidence_id,
                    occurrence_key,
                    event_date,
                    latitude,
                    longitude,
                    locality,
                    basis_of_record,
                    occurrence_url,
                    source,
                    coordinate_uncertainty_m,
                    created_at
                FROM biotaflux.signal_evidence
                WHERE signal_id = %s
                ORDER BY event_date DESC NULLS LAST, evidence_id DESC
                LIMIT %s
                """,
                (signal_id, limit),
            )
            return fetchall_dict(cur)

    def create_investigation(
        self,
        signal_id: str,
        title: str,
        rationale: str,
    ) -> dict[str, Any]:
        with cursor(commit=True) as (_, cur):
            cur.execute(
                "SELECT signal_id FROM biotaflux.surprise_signals WHERE signal_id = %s",
                (signal_id,),
            )
            if not cur.fetchone():
                raise ValueError(f"Unknown signal_id: {signal_id}")

            cur.execute(
                """
                INSERT INTO biotaflux.investigations(
                    signal_id, title, rationale, status, created_by
                )
                VALUES (%s, %s, %s, 'open', %s)
                RETURNING investigation_id, signal_id, status, created_at
                """,
                (signal_id, title, rationale, _actor()),
            )
            created = fetchone_dict(cur)

            cur.execute(
                """
                UPDATE biotaflux.surprise_signals
                SET status = 'investigating', updated_at = now()
                WHERE signal_id = %s
                """,
                (signal_id,),
            )

            return created or {}

    def add_note(
        self,
        investigation_id: int,
        note: str,
        evidence_type: str,
    ) -> dict[str, Any]:
        with cursor(commit=True) as (_, cur):
            cur.execute(
                "SELECT investigation_id FROM biotaflux.investigations WHERE investigation_id = %s",
                (investigation_id,),
            )
            if not cur.fetchone():
                raise ValueError(f"Unknown investigation_id: {investigation_id}")

            cur.execute(
                """
                INSERT INTO biotaflux.investigation_notes(
                    investigation_id, note, evidence_type, author
                )
                VALUES (%s, %s, %s, %s)
                RETURNING note_id, investigation_id, evidence_type, author, created_at
                """,
                (investigation_id, note, evidence_type, _actor()),
            )
            created = fetchone_dict(cur)

            cur.execute(
                """
                UPDATE biotaflux.investigations
                SET updated_at = now()
                WHERE investigation_id = %s
                """,
                (investigation_id,),
            )

            return created or {}

    def update_status(self, investigation_id: int, status: str) -> dict[str, Any]:
        allowed = {
            "open",
            "review",
            "confirmed_shift",
            "sampling_artifact",
            "insufficient_evidence",
            "closed",
        }
        if status not in allowed:
            raise ValueError(f"Invalid status. Allowed: {', '.join(sorted(allowed))}")

        with cursor(commit=True) as (_, cur):
            cur.execute(
                """
                UPDATE biotaflux.investigations
                SET status = %s, updated_at = now()
                WHERE investigation_id = %s
                RETURNING investigation_id, signal_id, status, updated_at
                """,
                (status, investigation_id),
            )
            row = fetchone_dict(cur)
            if row is None:
                raise ValueError(f"Unknown investigation_id: {investigation_id}")
            return row

    def add_watchlist(
        self,
        taxon_key: int,
        scientific_name: str,
        note: str | None,
    ) -> dict[str, Any]:
        with cursor(commit=True) as (_, cur):
            cur.execute(
                "SELECT taxon_key, scientific_name FROM biotaflux.species WHERE taxon_key = %s",
                (taxon_key,),
            )
            species = fetchone_dict(cur)
            if species is None:
                raise ValueError(f"Unknown taxon_key: {taxon_key}")

            cur.execute(
                """
                INSERT INTO biotaflux.watchlist(
                    taxon_key, scientific_name, note, created_by
                )
                VALUES (%s, %s, %s, %s)
                ON CONFLICT(taxon_key)
                DO UPDATE SET
                    scientific_name = EXCLUDED.scientific_name,
                    note = EXCLUDED.note,
                    updated_at = now()
                RETURNING watchlist_id, taxon_key, scientific_name, note, updated_at
                """,
                (taxon_key, scientific_name, note, _actor()),
            )
            return fetchone_dict(cur) or {}

    def resolve_signal(
        self,
        signal_id: str,
        resolution: str,
        reviewer_note: str,
    ) -> dict[str, Any]:
        allowed = {
            "confirmed_shift",
            "sampling_artifact",
            "insufficient_evidence",
            "monitor",
        }
        if resolution not in allowed:
            raise ValueError(f"Invalid resolution. Allowed: {', '.join(sorted(allowed))}")

        with cursor(commit=True) as (_, cur):
            cur.execute(
                """
                UPDATE biotaflux.surprise_signals
                SET
                    status = %s,
                    reviewer_note = %s,
                    reviewed_by = %s,
                    reviewed_at = now(),
                    updated_at = now()
                WHERE signal_id = %s
                RETURNING signal_id, status, reviewer_note, reviewed_by, reviewed_at
                """,
                (resolution, reviewer_note, _actor(), signal_id),
            )
            row = fetchone_dict(cur)
            if row is None:
                raise ValueError(f"Unknown signal_id: {signal_id}")
            return row

    def _write_log(
        self,
        tool_name: str,
        inputs: dict[str, Any],
        outputs: dict[str, Any],
        success: bool,
    ) -> None:
        """Persist one audit row. Intended to run outside the request critical path."""
        try:
            with cursor(commit=True) as (_, cur):
                cur.execute(
                    """
                    INSERT INTO biotaflux.agent_actions(
                        tool_name, input_payload, output_payload, success
                    )
                    VALUES (%s, %s::jsonb, %s::jsonb, %s)
                    """,
                    (
                        tool_name,
                        json.dumps(inputs, default=str),
                        json.dumps(outputs, default=str),
                        success,
                    ),
                )
        except Exception as exc:
            print(f"[biotaflux-audit] best-effort log failed: {exc}", flush=True)

    def log(
        self,
        tool_name: str,
        inputs: dict[str, Any],
        outputs: dict[str, Any],
        success: bool = True,
    ) -> None:
        """Queue best-effort audit logging without delaying the MCP tool response.

        The previous implementation opened a second Lakebase connection before
        returning every tool result. In the Playground that could consume most
        of the tool-call time budget. Audit persistence is still performed, but
        it is no longer on the synchronous response path.
        """
        threading.Thread(
            target=self._write_log,
            args=(tool_name, inputs, outputs, success),
            daemon=True,
            name=f"biotaflux-audit-{tool_name}",
        ).start()
