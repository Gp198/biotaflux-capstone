# Databricks notebook source
# MAGIC %md
# MAGIC # BiotaFlux · 03 · Silver occurrence quality layer
# MAGIC Normalize types, derive grid cells, deduplicate records and keep provenance/quality fields.

# COMMAND ----------
import os
import sys

repo_root = os.getenv("BIOTAFLUX_REPO_ROOT")
if repo_root and repo_root not in sys.path:
    sys.path.insert(0, repo_root)

from pyspark.sql import functions as F
from common.config import settings

catalog = settings.catalog
schema = settings.schema
bronze_schema = f"{schema}_bronze"
silver_schema = f"{schema}_silver"
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {catalog}.{silver_schema}")

raw = spark.table(f"{catalog}.{bronze_schema}.gbif_occurrences_raw")

silver = (
    raw.select(
        F.col("key").cast("long").alias("occurrence_key"),
        F.col("_requested_taxon_key").cast("long").alias("taxon_key"),
        F.col("_requested_scientific_name").alias("requested_scientific_name"),
        F.coalesce(F.col("species"), F.col("scientificName"), F.col("_requested_scientific_name")).alias("scientific_name"),
        F.col("vernacularName").alias("common_name"),
        F.col("decimalLatitude").cast("double").alias("latitude"),
        F.col("decimalLongitude").cast("double").alias("longitude"),
        F.to_date(F.coalesce(F.col("eventDate"), F.col("dateIdentified"))).alias("event_date"),
        F.col("year").cast("int").alias("year"),
        F.upper(F.col("countryCode")).alias("country_code"),
        F.col("locality"),
        F.col("basisOfRecord").alias("basis_of_record"),
        F.col("coordinateUncertaintyInMeters").cast("double").alias("coordinate_uncertainty_m"),
        F.col("issues"),
        F.col("occurrenceID").alias("occurrence_id"),
        F.col("references").alias("occurrence_url"),
        F.col("_biotaflux_window").alias("analysis_window"),
        F.col("_ingested_at").alias("ingested_at"),
    )
    .where(F.col("latitude").between(-90, 90) & F.col("longitude").between(-180, 180))
    .withColumn("grid_lat", F.floor("latitude").cast("int"))
    .withColumn("grid_lon", F.floor("longitude").cast("int"))
    .withColumn("grid_cell", F.concat_ws(":", F.col("grid_lat"), F.col("grid_lon")))
    .withColumn("issue_count", F.when(F.col("issues").isNull(), F.lit(0)).otherwise(F.size("issues")))
    .dropDuplicates(["occurrence_key"])
)

silver_table = f"{catalog}.{silver_schema}.occurrences"
silver.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(silver_table)

print(f"Silver table: {silver_table}")
display(silver.groupBy("analysis_window").agg(F.count("*").alias("records"), F.countDistinct("taxon_key").alias("taxa")))
