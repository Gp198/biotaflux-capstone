# Databricks notebook source
# MAGIC %md
# MAGIC # BiotaFlux · 04 · Gold Surprise Signals
# MAGIC Build historical baselines and rank observational anomalies. The score is a triage heuristic, not ecological causality.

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
silver_schema = f"{schema}_silver"
gold_schema = f"{schema}_gold"
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {catalog}.{gold_schema}")

occ = spark.table(f"{catalog}.{silver_schema}.occurrences")
baseline = occ.where(F.col("analysis_window") == "baseline")
recent = occ.where(F.col("analysis_window") == "recent")

base_stats = baseline.groupBy("taxon_key").agg(
    F.first("scientific_name", ignorenulls=True).alias("scientific_name"),
    F.first("common_name", ignorenulls=True).alias("common_name"),
    F.avg("latitude").alias("baseline_latitude"),
    F.avg("longitude").alias("baseline_longitude"),
    F.count("*").alias("baseline_count"),
    F.collect_set("grid_cell").alias("baseline_cells"),
)

recent_stats = recent.groupBy("taxon_key").agg(
    F.avg("latitude").alias("recent_latitude"),
    F.avg("longitude").alias("recent_longitude"),
    F.count("*").alias("recent_count"),
    F.max("event_date").alias("latest_event_date"),
    F.first("country_code", ignorenulls=True).alias("country_code"),
    F.avg(F.coalesce("coordinate_uncertainty_m", F.lit(5000.0))).alias("avg_coordinate_uncertainty_m"),
)

recent_cell = recent.groupBy("taxon_key", "grid_cell").agg(F.count("*").alias("cell_recent_count"))
cell_join = recent_cell.join(base_stats.select("taxon_key", "baseline_cells"), "taxon_key")
novelty = cell_join.groupBy("taxon_key").agg(
    F.avg(F.when(~F.array_contains("baseline_cells", F.col("grid_cell")), 1.0).otherwise(0.0)).alias("novel_cell_ratio")
)

signals = base_stats.join(recent_stats, "taxon_key", "inner").join(novelty, "taxon_key", "left")

# Haversine distance between the two observed centroids.
lat1 = F.radians("baseline_latitude")
lat2 = F.radians("recent_latitude")
dlat = F.radians(F.col("recent_latitude") - F.col("baseline_latitude"))
dlon = F.radians(F.col("recent_longitude") - F.col("baseline_longitude"))
a = F.pow(F.sin(dlat / 2), 2) + F.cos(lat1) * F.cos(lat2) * F.pow(F.sin(dlon / 2), 2)
signals = signals.withColumn("distance_km", 2 * F.lit(6371.0088) * F.asin(F.sqrt(a)))

signals = signals.withColumn(
    "evidence_quality",
    F.least(
        F.lit(1.0),
        F.lit(0.55) * (F.log1p("recent_count") / F.log(F.lit(31.0)))
        + F.lit(0.45) * F.when(F.col("avg_coordinate_uncertainty_m") <= 100, 1.0)
            .when(F.col("avg_coordinate_uncertainty_m") <= 1000, 0.85)
            .when(F.col("avg_coordinate_uncertainty_m") <= 10000, 0.65)
            .otherwise(0.4)
    )
)

signals = signals.withColumn("distance_component", F.least(F.col("distance_km") / F.lit(500.0), F.lit(1.0)))
signals = signals.withColumn("volume_component", F.least(F.log1p("recent_count") / F.log(F.lit(21.0)), F.lit(1.0)))
signals = signals.withColumn(
    "surprise_score",
    F.round(100 * (
        F.lit(0.45) * F.col("distance_component")
        + F.lit(0.25) * F.coalesce("novel_cell_ratio", F.lit(0.0))
        + F.lit(0.20) * F.col("volume_component")
        + F.lit(0.10) * F.col("evidence_quality")
    ), 1)
)
signals = signals.withColumn(
    "severity",
    F.when(F.col("surprise_score") >= 80, "exceptional")
     .when(F.col("surprise_score") >= 65, "high")
     .when(F.col("surprise_score") >= 45, "emerging")
     .when(F.col("surprise_score") >= 25, "watch")
     .otherwise("stable")
)
signals = signals.withColumn(
    "signal_id",
    F.concat(F.lit("BF-"), F.substring(F.sha2(F.concat_ws("|", F.col("taxon_key"), F.lit(str(settings.recent_start))), 256), 1, 10))
).withColumn("computed_at", F.current_timestamp())

output = signals.select(
    "signal_id", "taxon_key", "scientific_name", "common_name", "surprise_score", "severity",
    "baseline_latitude", "baseline_longitude", "recent_latitude", "recent_longitude", "distance_km",
    "baseline_count", "recent_count", "novel_cell_ratio", "evidence_quality", "latest_event_date",
    "country_code", "computed_at"
)

gold_table = f"{catalog}.{gold_schema}.surprise_signals"
output.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(gold_table)

display(output.orderBy(F.desc("surprise_score")))
