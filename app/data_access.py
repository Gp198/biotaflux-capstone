from __future__ import annotations

import pandas as pd

from app import mock_data


class DataAccess:
    def __init__(self):
        self.mode = "DEMO"
        self.repo = None
        try:
            from common.db import db_available
            if db_available():
                from common.repository import BiotaFluxRepository
                candidate = BiotaFluxRepository()
                candidate.list_signals(min_score=0, limit=1)
                self.repo = candidate
                self.mode = "LIVE"
        except Exception:
            self.repo = None
            self.mode = "DEMO"

    def signals(self, min_score: float = 0, limit: int = 100) -> pd.DataFrame:
        if self.repo:
            try:
                return pd.DataFrame(self.repo.list_signals(min_score=min_score, limit=limit))
            except Exception:
                pass
        df = mock_data.SIGNALS.copy()
        return df[df["surprise_score"] >= min_score].head(limit)

    def evidence(self, signal_id: str) -> pd.DataFrame:
        if self.repo:
            try:
                return pd.DataFrame(self.repo.get_signal_evidence(signal_id))
            except Exception:
                pass
        return mock_data.EVIDENCE[mock_data.EVIDENCE["signal_id"] == signal_id].copy()

    def investigations(self) -> pd.DataFrame:
        if self.repo:
            try:
                return pd.DataFrame(self.repo.list_investigations())
            except Exception:
                pass
        return mock_data.INVESTIGATIONS.copy()

    def create_investigation(self, signal_id: str, title: str, rationale: str) -> tuple[bool, str]:
        if self.repo:
            try:
                return True, self.repo.create_investigation(signal_id, title, rationale, created_by="app-user")
            except Exception as exc:
                return False, str(exc)
        return True, "DEMO-INV"

    def add_watchlist(self, taxon_key: int, scientific_name: str) -> tuple[bool, str]:
        if self.repo:
            try:
                self.repo.add_watchlist(taxon_key, scientific_name, created_by="app-user")
                return True, "Added to watchlist"
            except Exception as exc:
                return False, str(exc)
        return True, "Demo mode: watchlist action simulated"
