from __future__ import annotations

import json
from typing import Any

from server.db import connection


class Repository:
    def list_signals(self, min_score: float, limit: int, status: str | None = None) -> list[dict[str, Any]]:
        sql = """
        SELECT signal_id,taxon_key,scientific_name,common_name,surprise_score,severity,
               distance_km,recent_count,baseline_count,evidence_quality,latest_event_date,country_code,status
        FROM biotaflux.surprise_signals
        WHERE surprise_score >= %s
        """
        params: list[Any] = [min_score]
        if status:
            sql += " AND status=%s"
            params.append(status)
        sql += " ORDER BY surprise_score DESC LIMIT %s"
        params.append(limit)
        with connection() as conn, conn.cursor() as cur:
            cur.execute(sql, params)
            return list(cur.fetchall())

    def evidence(self, signal_id: str, limit: int) -> list[dict[str, Any]]:
        with connection() as conn, conn.cursor() as cur:
            cur.execute(
                """
                SELECT occurrence_key,event_date,latitude,longitude,locality,basis_of_record,
                       occurrence_url,source,coordinate_uncertainty_m
                FROM biotaflux.signal_evidence
                WHERE signal_id=%s
                ORDER BY event_date DESC NULLS LAST
                LIMIT %s
                """,
                (signal_id, limit),
            )
            return list(cur.fetchall())

    def create_investigation(self, signal_id: str, title: str, rationale: str) -> dict[str, Any]:
        with connection() as conn, conn.cursor() as cur:
            cur.execute("SELECT 1 FROM biotaflux.surprise_signals WHERE signal_id=%s", (signal_id,))
            if not cur.fetchone():
                raise ValueError(f"Unknown signal_id: {signal_id}")
            cur.execute(
                """
                INSERT INTO biotaflux.investigations(signal_id,title,rationale,status,created_by)
                VALUES (%s,%s,%s,'open','agent') RETURNING investigation_id,created_at
                """,
                (signal_id, title, rationale),
            )
            row = cur.fetchone()
            cur.execute("UPDATE biotaflux.surprise_signals SET status='investigating',updated_at=now() WHERE signal_id=%s", (signal_id,))
            conn.commit()
            return {"investigation_id": row["investigation_id"], "created_at": row["created_at"]}

    def add_note(self, investigation_id: int, note: str, evidence_type: str) -> dict[str, Any]:
        with connection() as conn, conn.cursor() as cur:
            cur.execute("SELECT 1 FROM biotaflux.investigations WHERE investigation_id=%s", (investigation_id,))
            if not cur.fetchone():
                raise ValueError(f"Unknown investigation_id: {investigation_id}")
            cur.execute(
                """
                INSERT INTO biotaflux.investigation_notes(investigation_id,note,evidence_type,author)
                VALUES (%s,%s,%s,'agent') RETURNING note_id,created_at
                """,
                (investigation_id, note, evidence_type),
            )
            row = cur.fetchone()
            cur.execute("UPDATE biotaflux.investigations SET updated_at=now() WHERE investigation_id=%s", (investigation_id,))
            conn.commit()
            return dict(row)

    def update_status(self, investigation_id: int, status: str) -> None:
        allowed = {"open", "review", "confirmed_shift", "sampling_artifact", "insufficient_evidence", "closed"}
        if status not in allowed:
            raise ValueError(f"Invalid status. Allowed: {', '.join(sorted(allowed))}")
        with connection() as conn, conn.cursor() as cur:
            cur.execute("UPDATE biotaflux.investigations SET status=%s,updated_at=now() WHERE investigation_id=%s", (status, investigation_id))
            if cur.rowcount != 1:
                raise ValueError(f"Unknown investigation_id: {investigation_id}")
            conn.commit()

    def add_watchlist(self, taxon_key: int, scientific_name: str, note: str | None) -> None:
        with connection() as conn, conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO biotaflux.watchlist(taxon_key,scientific_name,note,created_by)
                VALUES (%s,%s,%s,'agent')
                ON CONFLICT(taxon_key) DO UPDATE SET note=EXCLUDED.note,updated_at=now()
                """,
                (taxon_key, scientific_name, note),
            )
            conn.commit()

    def resolve_signal(self, signal_id: str, resolution: str, reviewer_note: str) -> None:
        allowed = {"confirmed_shift", "sampling_artifact", "insufficient_evidence", "monitor"}
        if resolution not in allowed:
            raise ValueError(f"Invalid resolution. Allowed: {', '.join(sorted(allowed))}")
        with connection() as conn, conn.cursor() as cur:
            cur.execute(
                """
                UPDATE biotaflux.surprise_signals
                SET status=%s,reviewer_note=%s,reviewed_by='agent-assisted-human-review',reviewed_at=now(),updated_at=now()
                WHERE signal_id=%s
                """,
                (resolution, reviewer_note, signal_id),
            )
            if cur.rowcount != 1:
                raise ValueError(f"Unknown signal_id: {signal_id}")
            conn.commit()

    def log(self, tool_name: str, inputs: dict[str, Any], outputs: dict[str, Any], success: bool = True) -> None:
        try:
            with connection() as conn, conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO biotaflux.agent_actions(tool_name,input_payload,output_payload,success) VALUES (%s,%s::jsonb,%s::jsonb,%s)",
                    (tool_name, json.dumps(inputs, default=str), json.dumps(outputs, default=str), success),
                )
                conn.commit()
        except Exception:
            pass
