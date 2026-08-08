# Responsible AI and Scientific Integrity

BiotaFlux is intentionally conservative about interpretation.

## What the platform can say

- A set of occurrence records exists at specific locations/dates.
- Recent observations are geographically unusual relative to the configured observational baseline.
- A deterministic score ranks which cases deserve review first.
- Retrieved species text or external evidence may be consistent with a hypothesis.

## What the platform must not say without external validation

- A species has definitely expanded its ecological range.
- A population has increased or decreased.
- A species is invasive.
- Climate change caused the observed pattern.
- Lack of occurrence records means the species was absent.

## Main bias risks

1. **Sampling effort:** more observers can create apparent growth.
2. **Platform adoption:** newer citizen-science workflows can change record volume.
3. **Geospatial quality:** imprecise or incorrect coordinates create artificial outliers.
4. **Taxonomic drift:** synonym changes or misidentification can distort history.
5. **Historical incompleteness:** GBIF is an observation archive, not a complete occupancy census.
6. **Spatial aggregation:** one-degree cells are an engineering simplification.

## Human-in-the-loop

Every high-severity signal should be investigated. Final operational states distinguish `confirmed_shift`, `sampling_artifact`, `insufficient_evidence` and `monitor`. The Agent can help retrieve and persist evidence, but the system prompt explicitly prevents it from autonomously treating a score as ecological truth.
