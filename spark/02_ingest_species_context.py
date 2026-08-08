# Databricks notebook source
# MAGIC %md
# MAGIC # BiotaFlux · 02 · Unstructured species context
# MAGIC Enrich taxa with Wikimedia text so the project has a semantic evidence corpus for RAG.

# COMMAND ----------
import os
import sys

repo_root = os.getenv("BIOTAFLUX_REPO_ROOT")
if repo_root and repo_root not in sys.path:
    sys.path.insert(0, repo_root)

from pyspark.sql import functions as F
from common.config import settings
from common.wikimedia_client import WikimediaClient

catalog = settings.catalog
schema = settings.schema
bronze_schema = f"{schema}_bronze"
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {catalog}.{bronze_schema}")

occ_table = f"{catalog}.{bronze_schema}.gbif_occurrences_raw"
taxa = (
    spark.table(occ_table)
    .groupBy(F.col("_requested_taxon_key").cast("long").alias("taxon_key"))
    .agg(
        F.first("_requested_scientific_name", ignorenulls=True).alias("scientific_name"),
        F.first("vernacularName", ignorenulls=True).alias("common_name"),
        F.first("kingdom", ignorenulls=True).alias("kingdom"),
        F.first("phylum", ignorenulls=True).alias("phylum"),
        F.first("class", ignorenulls=True).alias("class_name"),
        F.first("family", ignorenulls=True).alias("family"),
    )
    .collect()
)

wiki = WikimediaClient()
rows = []
for taxon_row in taxa:
    taxon = taxon_row.asDict(recursive=True)
    context = wiki.species_context(taxon["scientific_name"])
    if context:
        rows.append({
            "taxon_key": taxon["taxon_key"],
            "scientific_name": taxon["scientific_name"],
            "common_name": taxon.get("common_name"),
            "kingdom": taxon.get("kingdom"),
            "phylum": taxon.get("phylum"),
            "class_name": taxon.get("class_name"),
            "family": taxon.get("family"),
            "title": context.title,
            "description": context.description,
            "extract": context.extract,
            "page_url": context.page_url,
            "thumbnail_url": context.thumbnail_url,
            "source": "Wikimedia",
        })

if not rows:
    raise RuntimeError("No Wikimedia species context was retrieved.")

context_df = spark.createDataFrame(rows).withColumn("ingested_at", F.current_timestamp())
context_table = f"{catalog}.{bronze_schema}.species_context"
context_df.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(context_table)

display(context_df.select("taxon_key", "scientific_name", "title", F.length("extract").alias("text_chars")))
