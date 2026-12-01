# Spatial analysis (RQ2): from `data/processed/` to `outputs/spatial/`

This step asks which Lower Manhattan buildings and tax blocks appear in the archive's environmental-testing records after 9/11, whether that depends on distance from the World Trade Center site, building type, size or age, and whether some buildings got testing records earlier than others.

The unit is one **BIN building in Lower Manhattan** (846 buildings in 125 tax blocks). Two measures of a "testing record" are kept apart:
1. **Testing presence**: the building is named on at least one page the site tags as environmental testing (`n_test_pages > 0`).
2. **First lab or sampling report**: the earliest dated document whose title marks it as a lab or sampling report and that has a page naming the building, 11 September 2001 – 31 December 2003 (timing only).

Both measure presence in the released archive, not whether a building was tested.

Results and their interpretation are in [`docs/03.spatial_analysis_report.md`](../../../docs/03.spatial_analysis_report.md). The step-by-step walkthrough is [`notebooks/03.spatial_testing_patterns.ipynb`](../../../notebooks/03.spatial_testing_patterns.ipynb).

## How to run

```bash
# after processing (data/processed/ exists), from the repo root:
python -m src.analysis.spatial.run       # tables -> outputs/spatial/, figures -> outputs/figures/spatial/
python -m src.analysis.spatial.verify    # checks on hand-made inputs, then on the real data
jupyter nbconvert --to notebook --execute --inplace notebooks/03.spatial_testing_patterns.ipynb   # walkthrough
```

The first run downloads two NYC Open Data tables (BIN → BBL crosswalk, tax-block polygons) and caches them in `data/raw/external/`; later runs work offline. A run takes about a minute, most of it reading `pages.parquet` for the timing step.

Every step is a plain function you can import in a notebook (`from src.analysis.spatial import buildings, geography, stats, timing, figures, settings`).

## Files

| File | Role |
| --- | --- |
| `settings.py` | Every threshold and list: paths, PLUTO code lists for building types, NYC Open Data URLs and cache files, WTC location and distance bands, landmarks, timing window and title patterns, map colour classes, seed |
| `buildings.py` | Study set (`load`, `study_set`), missing values, building types (`building_type`, `add_types`, `type_table`), distribution of testing pages (`distribution_summary`) |
| `geography.py` | BIN → BBL → tax block (`bin_to_bbl`, `add_tax_blocks`), block summary, block polygons, volume vs coverage, distance from the WTC site (`add_distance`, `distance_table`) |
| `stats.py` | Coverage and pages by building type (χ², Kruskal–Wallis, Dunn), tested vs not tested characteristics (Mann–Whitney, Welch, Spearman), correlation, logistic regression |
| `timing.py` | First lab or sampling report per building, date-proxy check, cumulative curves, log-rank tests, summary tables, size within paperwork thirds |
| `figures.py` | Figures 1–7 (static PNG, matplotlib) |
| `run.py` | `analyse()` returns every table in a dict; `main()` writes tables and figures |
| `verify.py` | Checks on hand-made inputs with known answers, then the notebook's checks on the real results |

## What the analysis does, in order

**1. Study set** (`buildings.study_set`). BIN rows with `in_lower_manhattan`, one per BIN. Lot-level (BBL) rows are left out, because some of them are the same place as a BIN building. `has_testing` = `n_test_pages > 0`.

**2. Building types** (`buildings.building_type`). PLUTO class codes grouped by their PLUTO meaning into six types and four groups: Office, Retail / Commercial and Hospitality (Commercial); Residential; Mixed-use (Mixed); Other. Condominium codes follow their use: `RB` office, `RK` / `RC` / `R5` / `R7` / `R8` commercial, `RH` hotel, `R1`–`R4` / `R6` / `R9` / `RD` / `RR` residential, `RM` / `RX` / `RZ` mixed. Buildings with no code are *Unknown* and left out of type comparisons.

**3. Tax blocks** (`geography.add_tax_blocks`, `block_summary`). BIN → BBL through NYC building footprints; tax block = borough + block (`1-00016`). The merge stops if a BIN maps to two parcels. Per block: study buildings, buildings with testing, testing-page associations (summed `n_test_pages`), coverage.

**4. Distance from the WTC site** (`geography.add_distance`, `distance_table`). Great-circle distance from each building's coordinates to the 9/11 Memorial, in bands (< ¼, ¼–½, ½–1, > 1 mile). χ² on coverage by band; Spearman between testing pages and distance.

**5. Building types** (`stats.coverage_by_type`, `pages_by_type`). Coverage by type with Wilson 95 % intervals and a χ² test (Cramér's V). Among tested buildings, testing pages by type: Kruskal–Wallis (ε²), then Dunn's pairwise tests with Holm adjustment.

**6. Building characteristics** (`stats.characteristic_tests`, `logistic_model`). Tested vs not tested: Mann–Whitney U with rank-biserial r, Welch's t, Spearman with testing pages, each family Holm-adjusted. Logistic regression of testing presence on standardized log floor area, floors and year built (units left out: they correlate 0.6–0.95 with area), with odds ratios per SD and variance inflation factors.

**7. Timing** (`timing.add_first_records`, `logrank_tests`). First lab or sampling report per building (main measure), and lab reports plus inspection / survey / assessment forms (broader measure), found by title. The document date stands in for the testing date (`date_proxy` checks it against printed sampling dates). Cumulative share with a first report by month; log-rank tests for commercial vs residential and large vs small, overall and within thirds of `n_pages` ("paperwork").

## Outputs

**`outputs/spatial/`** (tables, csv; gitignored, regenerated by `run.py`).

| File | Content |
| --- | --- |
| `study_set.csv`, `missing_values.csv` | Filtering counts; missing values per characteristic, by testing presence |
| `building_types.csv` | Buildings and PLUTO codes per type |
| `testing_pages_distribution.csv` | Coverage and concentration of testing pages over buildings |
| `tax_blocks.csv` | Per block: buildings, tested buildings, testing-page associations, coverage |
| `block_volume_vs_coverage.csv` | Spearman ρ between associations and coverage (top 20 blocks; all blocks with ≥ 3 buildings) |
| `coverage_by_distance.csv` | Coverage and associations per distance band from the WTC site |
| `coverage_by_type.csv`, `pages_by_type.csv`, `dunn_pairwise.csv` | Building types: coverage, pages among tested buildings, pairwise tests |
| `characteristic_tests.csv`, `characteristic_correlation.csv`, `logit_odds_ratios.csv` | Building characteristics |
| `first_record_counts.csv`, `date_proxy_check.csv`, `logrank_tests.csv`, `timing_main.csv`, `timing_broader.csv`, `size_within_paperwork.csv` | Timing |
| `tests.csv` | Test statistics in one place (χ², Kruskal–Wallis, Dunn summary, distance tests, logit fit) |

**`outputs/figures/spatial/`**

| Figure | Shows |
| --- | --- |
| `rq2_fig1_testing_pages_distribution` | Testing pages per building (histogram) |
| `rq2_fig2_map_testing_pages` | Testing-page associations per tax block, WTC rings, locator, top 10 blocks |
| `rq2_fig3_map_coverage` | Coverage per tax block, and coverage by distance from the WTC site |
| `rq2_fig4_block_volume_vs_coverage` | Associations vs coverage, top 20 blocks |
| `rq2_fig5_coverage_by_type` | Coverage by building type |
| `rq2_fig6_characteristics_correlation` | Correlation between building characteristics |
| `rq2_fig7_testing_timing` | Share with a first lab report by month, by building group and by size |

## Changing things

| To change | Edit |
| --- | --- |
| Which PLUTO codes belong to which building type | `settings.OFFICE_CONDO`, `COMMERCIAL_CONDO`, `HOTEL_CONDO`, `RESIDENTIAL_CONDO`, `MIXED_CONDO`, and `buildings.building_type` for first-letter rules |
| Which titles count as lab reports or inspection forms | `settings.LAB_TITLE`, `INSPECTION_TITLE` |
| The timing window | `settings.TIMING_START`, `TIMING_END` |
| The WTC point, distance bands or map landmarks | `settings.WTC_LATLON`, `WTC_BLOCK`, `DISTANCE_BINS`, `DISTANCE_LABELS`, `LANDMARKS` |
| The minimum buildings for a stable block rate, or the number of blocks in the scatter and ranking | `settings.MIN_BLOCK_BUILDINGS`, `TOP_BLOCKS`, `TOP_RANKED` |
| Map colour classes | `settings.COUNT_BINS`, `COUNT_LABELS`, `COVERAGE_BINS`, `COVERAGE_LABELS` |
| Refresh the NYC Open Data downloads | delete `data/raw/external/bin_to_bbl_lower_manhattan.csv` or `manhattan_tax_blocks.geojson` |

Then re-run `run.py` and the notebook. If you change a list or threshold, say so in the report.

## Full pipeline at a glance

```
scrape_site → scrape_docs → get_pdfs → extract_text → build_tables → verify → figures   (src/ingestion → data/final/)
          → clean → verify → figures                                                    (src/processing → data/processed/)
          → run → verify                                                                (src/analysis/spatial → outputs/spatial/, outputs/figures/spatial/)
```
