from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    catalog: str = os.getenv("BIOTAFLUX_CATALOG", "main")
    schema: str = os.getenv("BIOTAFLUX_SCHEMA", "biotaflux")
    bronze_path: str = os.getenv("BIOTAFLUX_BRONZE_PATH", "/Volumes/main/biotaflux/raw")
    baseline_start: int = int(os.getenv("BIOTAFLUX_BASELINE_START", "2010"))
    baseline_end: int = int(os.getenv("BIOTAFLUX_BASELINE_END", "2019"))
    recent_start: int = int(os.getenv("BIOTAFLUX_RECENT_START", "2024"))
    recent_end: int = int(os.getenv("BIOTAFLUX_RECENT_END", "2026"))
    gbif_page_size: int = int(os.getenv("BIOTAFLUX_GBIF_PAGE_SIZE", "300"))
    embedding_model: str = os.getenv("BIOTAFLUX_EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    demo_mode: bool = os.getenv("BIOTAFLUX_DEMO_MODE", "auto").lower() in {"1", "true", "yes"}


settings = Settings()
