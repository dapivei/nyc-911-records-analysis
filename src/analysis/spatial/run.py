"""RQ2 spatial analysis: run everything and write outputs.

    python -m src.processing.clean          # once: data/final -> data/processed
    python -m src.analysis.spatial.run      # tables -> outputs/spatial/, figures -> outputs/figures/spatial/
    python -m src.analysis.spatial.verify   # checks

Steps: study set (BIN buildings in Lower Manhattan) -> building types -> BIN -> BBL -> tax blocks -> distance
from the WTC site -> building types and characteristics (tests, logistic model) -> first lab or sampling report
per building (timing) -> figures. The first run downloads two NYC Open Data tables into data/raw/external/
(about a minute); later runs work offline. Reading pages.parquet for the timing step takes most of the time.
"""
import pandas as pd

from src.analysis.spatial import buildings, figures, geography, settings, stats, timing


def analyse(processed=settings.PROCESSED) -> dict:
    """Compute every table of the analysis; returns them in a dict (no files written)."""
    r = {}
    df, r["study_set"] = buildings.load(processed)
    df = buildings.add_types(df)
    r["missing"] = buildings.missing_table(df)
    r["types"] = buildings.type_table(df)
    r["distribution"] = buildings.distribution_summary(df)

    df = geography.add_tax_blocks(df, geography.bin_to_bbl(df["bin"]))
    r["bbl_counts"] = geography.bbl_counts(df)
    r["blocks"] = geography.block_summary(df)
    r["geo"] = geography.block_polygons()
    r["research"] = geography.match_blocks(r["geo"], r["blocks"])
    r["volume_vs_coverage"] = geography.volume_vs_coverage(r["blocks"])
    df = geography.add_distance(df)
    r["distance"], r["distance_tests"] = geography.distance_table(df)

    r["coverage_by_type"], r["coverage_tests"] = stats.coverage_by_type(df)
    r["pages_by_type"], r["pages_tests"], r["dunn"] = stats.pages_by_type(df)
    r["characteristics"] = stats.characteristic_tests(df)
    r["correlation"] = stats.characteristic_correlation(df)
    r["logit"], r["odds_ratios"] = stats.logistic_model(df)

    df = timing.add_first_records(timing.add_size_and_paperwork(df), processed)
    r["record_counts"] = timing.record_counts(df)
    r["date_proxy"] = timing.date_proxy(processed)
    r["logrank"] = timing.logrank_tests(df)
    r["timing_main"], r["timing_broader"] = timing.summary_tables(df).values()
    r["within_paperwork"] = timing.size_within_paperwork(df)
    r["df"] = df
    return r


def make_figures(r: dict) -> list:
    """Write the seven figures; returns their paths."""
    df = r["df"]
    ctx = figures.map_context(r["geo"], r["research"])
    return [
        figures.testing_pages_distribution(df),
        figures.map_testing_pages(ctx, r["blocks"], len(df)),
        figures.map_coverage(ctx, r["blocks"], r["distance"], r["distance_tests"], df["has_testing"].mean()),
        figures.block_volume_vs_coverage(r["blocks"], r["volume_vs_coverage"]),
        figures.coverage_by_type(r["coverage_by_type"], r["coverage_tests"], int((df["building_type"] == "Unknown").sum())),
        figures.characteristic_correlation(r["correlation"]),
        figures.testing_timing(df, r["logrank"]),
    ]


TABLES = {  # name in r -> csv in outputs/spatial/ (index kept)
    "study_set": "study_set.csv", "missing": "missing_values.csv", "types": "building_types.csv",
    "distribution": "testing_pages_distribution.csv", "blocks": "tax_blocks.csv",
    "volume_vs_coverage": "block_volume_vs_coverage.csv", "distance": "coverage_by_distance.csv",
    "coverage_by_type": "coverage_by_type.csv", "pages_by_type": "pages_by_type.csv", "dunn": "dunn_pairwise.csv",
    "characteristics": "characteristic_tests.csv", "correlation": "characteristic_correlation.csv",
    "odds_ratios": "logit_odds_ratios.csv", "record_counts": "first_record_counts.csv",
    "date_proxy": "date_proxy_check.csv", "logrank": "logrank_tests.csv", "timing_main": "timing_main.csv",
    "timing_broader": "timing_broader.csv", "within_paperwork": "size_within_paperwork.csv",
}


def write_tables(r: dict):
    """Write every table to settings.OUT, plus the test statistics as one small csv."""
    settings.OUT.mkdir(parents=True, exist_ok=True)
    for key, name in TABLES.items():
        r[key].to_csv(settings.OUT / name)
    tests = {f"coverage_by_type_{k}": v for k, v in r["coverage_tests"].items()}
    tests.update({f"pages_by_type_{k}": v for k, v in r["pages_tests"].items()})
    tests.update({f"distance_{k}": v for k, v in r["distance_tests"].items()})
    tests.update({"logit_n": int(r["logit"].nobs), "logit_pseudo_r2": r["logit"].prsquared,
                  "logit_llr_p": r["logit"].llr_pvalue})
    pd.Series(tests, name="value").to_csv(settings.OUT / "tests.csv")


def main():
    r = analyse()
    write_tables(r)
    make_figures(r)
    df, cov, pt, dt = r["df"], r["coverage_tests"], r["pages_tests"], r["distance_tests"]
    print(f"{len(df)} buildings, {int(df['has_testing'].sum())} with testing ({df['has_testing'].mean():.1%}); "
          f"{len(r['blocks'])} tax blocks")
    print(f"coverage by type: chi2 = {cov['chi2']:.2f}, p = {cov['p']:.3f}; pages by type: Kruskal-Wallis p = {pt['p']:.4f}")
    print(f"coverage by distance from the WTC site: chi2 = {dt['chi2']:.2f}, p = {dt['p']:.2g}")
    print(f"logit n = {int(r['logit'].nobs)}, pseudo R2 = {r['logit'].prsquared:.3f}")
    print(r["logrank"].round(4).to_string())
    print(f"tables -> {settings.OUT}/, figures -> {settings.FIGURES}/")


if __name__ == "__main__":
    main()
