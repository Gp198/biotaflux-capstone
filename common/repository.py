from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from common.db import connection


class BiotaFluxRepository:
    def list_signals(self, min_score: float = 0, limit: int = 100, status: str | None = None) -> list[dict[str, Any]]:
        sql = """
        SELECT s.signal_id, s.taxon_key, s.scientific_name, s.common_name,
               s.surprise_score, s.severity, s.recent_latitude, s.recent_longitude,
               s.baseline_latitude, s.baseline_longitude, s.distance_km,
               s.recent_count, s.baseline_count, s.evidence_quality,
               s.latest_event_date, s.country_code, s.status,
               sp.thumbnail_url, sp.kingdom, sp.family
          FROM biotaflux.surprise_signals s
          LEFT JOIN biotaflux.species sp USING (taxon_key)
         WHERE s.surprise_score >= %s
        """
        params: list[Any] = [min_score]
        if status:
            sql += " AND s.status = %s"
            params.append(status)
        sql += " ORDER BY s.surprise_score DESC, s.latest_event_date DESC LIMIT %s"
        params.append(limit)
        with connection() as conn, conn.cursor() as cur:
            cur.execute(sql, params)
            return list(cur.fetchall())

    def get_signal(self, signal_id: str) -> dict[str, Any] | None:
        with connection() as conn, conn.cursor() as cur:
            cur.execute(
                """
                SELECT s.*, sp.description, sp.wikipedia_extract, sp.page_url, sp.thumbnail_url,
                       sp.kingdom, sp.phylum, sp.class_name, sp.family
                FROM biotaflux.surprise_signals s
                LEFT JOIN biotaflux.species sp USING (taxon_key)
                WHERE s.signal_id = %s
                """,
                (signal_id,),
            )
            return cur.fetchone()

    def get_signal_evidence(self, signal_id: str, limit: int = 200) -> list[dict[str, Any]]:
        with connection() as conn, conn.cursor() as cur:
            cur.execute(
                """
                SELECT evidence_id, event_date, latitude, longitude, locality,
                       basis_of_record, occurrence_url, source, coordinate_uncertainty_m
                  FROM biotaflux.signal_evidence
                 WHERE signal_id = %s
                 ORDER BY event_date DESC NULLS LAST
                 LIMIT %s
                """,
                (signal_id, limit),
            )
            return list(cur.fetchall())

    def list_investigations(self, limit: int = 100) -> list[dict[str, Any]]:
        with connection() as conn, conn.cursor() as cur:
            cur.execute(
                """
                SELECT i.*, s.scientific_name, s.common_name, s.surprise_score, s.severity
                  FROM biotaflux.investigations i
                  JOIN biotaflux.surprise_signals s USING (signal_id)
                 ORDER BY i.updated_at DESC
                 LIMIT %s
                """,
                (limit,),
            )
            return list(cur.fetchall())

    def create_investigation(self, signal_id: str, title: str, rationale: str, created_by: str = "human") -> str:
        with connection() as conn, conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO biotaflux.investigations(signal_id, title, rationale, status, created_by)
                VALUES (%s, %s, %s, 'open', %s)
                RETURNING investigation_id
                """,
                (signal_id, title, rationale, created_by),
            )
            investigation_id = str(cur.fetchone()["investigation_id"])
            cur.execute(
                "UPDATE biotaflux.surprise_signals SET status='investigating', updated_at=now() WHERE signal_id=%s",
                (signal_id,),
            )
            conn.commit()
            return investigation_id

    def add_note(self, investigation_id: str, note: str, evidence_type: str = "analysis", author: str = "human") -> str:
        with connection() as conn, conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO biotaflux.investigation_notes(investigation_id, note, evidence_type, author)
                VALUES (%s, %s, %s, %s)
                RETURNING note_id
                """,
                (investigation_id, note, evidence_type, author),
            )
            note_id = str(cur.fetchone()["note_id"])
            cur.execute(
                "UPDATE biotaflux.investigations SET updated_at=now() WHERE investigation_id=%s",
                (investigation_id,),
            )
            conn.commit()
            return note_id

    def update_investigation_status(self, investigation_id: str, status: str) -> None:
        allowed = {"open", "review", "confirmed_shift", "sampling_artifact", "insufficient_evidence", "closed"}
        if status not in allowed:
            raise ValueError(f"Invalid status. Choose one of: {', '.join(sorted(allowed))}")
        with connection() as conn, conn.cursor() as cur:
            cur.execute(
                "UPDATE biotaflux.investigations SET status=%s, updated_at=now() WHERE investigation_id=%s",
                (status, investigation_id),
            )
            conn.commit()

    def add_watchlist(self, taxon_key: int, scientific_name: str, note: str | None = None, created_by: str = "human") -> None:
        with connection() as conn, conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO biotaflux.watchlist(taxon_key, scientific_name, note, created_by)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (taxon_key) DO UPDATE SET note=EXCLUDED.note, updated_at=now()
                """,
                (taxon_key, scientific_name, note, created_by),
            )
            conn.commit()

    def resolve_signal(self, signal_id: str, resolution: str, reviewer_note: str, reviewer: str = "agent") -> None:
        allowed = {"confirmed_shift", "sampling_artifact", "insufficient_evidence", "monitor"}
        if resolution not in allowed:
            raise ValueError(f"Invalid resolution. Choose one of: {', '.join(sorted(allowed))}")
        with connection() as conn, conn.cursor() as cur:
            cur.execute(
                """
                UPDATE biotaflux.surprise_signals
                   SET status=%s, reviewer_note=%s, reviewed_by=%s, reviewed_at=now(), updated_at=now()
                 WHERE signal_id=%s
                """,
                (resolution, reviewer_note, reviewer, signal_id),
            )
            conn.commit()

    def log_agent_action(self, tool_name: str, input_payload: dict[str, Any], output_payload: dict[str, Any], success: bool = True) -> None:
        import json
        with connection() as conn, conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO biotaflux.agent_actions(tool_name, input_payload, output_payload, success)
                VALUES (%s, %s::jsonb, %s::jsonb, %s)
                """,
                (tool_name, json.dumps(input_payload), json.dumps(output_payload), success),
            )
            conn.commit()
