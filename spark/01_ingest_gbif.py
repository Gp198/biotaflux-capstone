# Databricks notebook source
# MAGIC %md
# MAGIC # BiotaFlux · 01 · GBIF ingestion
# MAGIC Pull occurrence records from the GBIF public API and persist them as Bronze Delta.

# COMMAND ----------
import json
import os
import sys
from pathlib import Path

repo_root = os.getenv("BIOTAFLUX_REPO_ROOT")
if repo_root and repo_root not in sys.path:
    sys.path.insert(0, repo_root)

from delta.tables import DeltaTable
from common.config import settings
from common.gbif_client import GBIFClient

catalog = settings.catalog
schema = settings.schema
bronze_schema = f"{schema}_bronze"
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {catalog}.{bronze_schema}")

taxa = [x.strip() for x in os.getenv(
    "BIOTAFLUX_TAXA",
    "Merops apiaster,Genetta genetta,Argiope bruennichi,Carpobrotus edulis,Upupa epops"
).split(",") if x.strip()]

client = GBIFClient()
raw_rows = []

for name in taxa:
    match = client.match_species(name)
    for window_name, years in [
        ("baseline", (settings.baseline_start, settings.baseline_end)),
        ("recent", (settings.recent_start, settings.recent_end)),
    ]:
        for occurrence in client.iter_occurrences(
            match.key,
            years,
            page_size=settings.gbif_page_size,
            max_records=int(os.getenv("BIOTAFLUX_MAX_RECORDS_PER_WINDOW", "3000")),
        ):
            occurrence["_biotaflux_window"] = window_name
            occurrence["_requested_taxon_key"] = match.key
            occurrence["_requested_scientific_name"] = match.scientific_name
            raw_rows.append(json.dumps(occurrence, ensure_ascii=False))

if not raw_rows:
    raise RuntimeError("GBIF ingestion returned zero records. Check outbound network access and taxon configuration.")

bronze_df = spark.read.json(spark.sparkContext.parallelize(raw_rows))
from pyspark.sql import functions as F
bronze_df = bronze_df.withColumn("_ingested_at", F.current_timestamp())

bronze_table = f"{catalog}.{bronze_schema}.gbif_occurrences_raw"
if spark.catalog.tableExists(bronze_table):
    target = DeltaTable.forName(spark, bronze_table)
    (target.alias("t")
        .merge(bronze_df.alias("s"), "t.key = s.key")
        .whenMatchedUpdateAll()
        .whenNotMatchedInsertAll()
        .execute())
else:
    bronze_df.write.format("delta").mode("overwrite").saveAsTable(bronze_table)

print(f"Bronze table: {bronze_table}")
print(f"Rows fetched this run: {len(raw_rows):,}")
display(spark.table(bronze_table).groupBy("_biotaflux_window").count())
