# Databricks notebook source
# MAGIC %md
# MAGIC # BiotaFlux · 07 · Optional climate context
# MAGIC Fetch Open-Meteo historical weather around the latest high-priority signals. This is context only, never causal attribution.

# COMMAND ----------
import json
import os
import sys

repo_root = os.getenv("BIOTAFLUX_REPO_ROOT")
if repo_root and repo_root not in sys.path:
    sys.path.insert(0, repo_root)

from pyspark.sql import functions as F
from common.config import settings
from common.open_meteo_client import get_daily_climate_context

catalog = settings.catalog
schema = settings.schema
signals = spark.table(f"{catalog}.{schema}_gold.surprise_signals").where("surprise_score >= 65").orderBy(F.desc("surprise_score")).limit(20).collect()
rows = []
for s in signals:
    if not s["latest_event_date"]:
        continue
    payload = get_daily_climate_context(float(s["recent_latitude"]), float(s["recent_longitude"]), str(s["latest_event_date"]))
    rows.append({"signal_id": s["signal_id"], "provider": "Open-Meteo", "payload": json.dumps(payload), "context_only": True})

if rows:
    df = spark.createDataFrame(rows).withColumn("ingested_at", F.current_timestamp())
    df.write.format("delta").mode("overwrite").saveAsTable(f"{catalog}.{schema}_gold.climate_context")
    display(df)
else:
    print("No high-priority signals eligible for climate context.")
