"""Assertions behind the spatial analysis: run `python -m src.analysis.spatial.verify` (after processing).

On small hand-made inputs with known answers:
1. building types: every PLUTO rule, condominium codes, missing codes
2. study set: BIN rows only, Lower Manhattan only, one row per BIN, has_testing <=> n_test_pages > 0
3. tax blocks: block id from the BBL; a BIN with two BBLs stops the merge; block summary counts and coverage
4. distance: one degree of latitude is about 69 miles; bands are left-closed
5. coverage tables: Wilson intervals contain the estimate; counts add up
6. timing: first dates use only testing documents, only tagged study buildings, only dates in the window;
   cumulative curves start at 0 and end at the share with a record; identical groups give log-rank p = 1

On the real data (if data/processed/ exists), the same checks as the notebook's verification section.
"""
import numpy as np
import pandas as pd

from src.analysis.spatial import buildings, geography, settings, stats, timing


def check_types():
    cases = {"O4": "Office", "RB": "Office", "K2": "Retail / Commercial", "RC": "Retail / Commercial",
             "RK": "Retail / Commercial", "H1": "Hospitality", "RH": "Hospitality", "D4": "Residential",
             "A9": "Residential", "R4": "Residential", "RR": "Residential", "S3": "Mixed-use", "RM": "Mixed-use",
             "RX": "Mixed-use", "W1": "Other", "G1": "Other", "RG": "Other", None: "Unknown", "": "Unknown",
             " rm ": "Mixed-use"}
    for code, expected in cases.items():
        assert buildings.building_type(code) == expected, (code, buildings.building_type(code), expected)
    assert set(settings.TYPE_GROUP) == set(settings.TYPE_ORDER) | {"Unknown"}
    print("1. building types: every rule gives the expected type")


def toy_buildings() -> pd.DataFrame:
    raw = pd.DataFrame({
        "bin": ["1", "2", "2", "3", "4", "5", None],
        "kind": ["bin", "bin", "bin", "bin", "bin", "bin", "bbl"],
        "in_lower_manhattan": [True, True, True, True, False, True, True],
        "n_test_pages": [0, 5, 5, None, 9, 2, 3],
        "n_pages": [3, 10, 10, 1, 20, 4, 5],
        "building_class_code": ["O4", "D4", "D4", None, "K1", "RM", "O4"],
        "building_area_sqft": [100, 200, 200, 50, 10, 300, 1],
        "floors": [1, 2, 2, 1, 1, 3, 1], "year_built": [1900, 1910, 1910, 1920, 1930, 1940, 1950],
        "total_units": [1, 2, 2, 1, 1, 3, 1], "residential_units": [None, 2, 2, None, None, 3, None],
        "lat": [40.7115, 40.7120, 40.7120, 40.7300, 40.71, 40.7150, 40.71],
        "lon": [-74.0134, -74.0134, -74.0134, -74.0134, -74.0, -74.0134, -74.0],
    })
    return raw


def check_study_set():
    df, counts = buildings.study_set(toy_buildings())
    assert list(df["bin"]) == ["1", "2", "3", "5"], df["bin"].tolist()          # bbl row, outside-LM row, dup dropped
    assert counts["duplicate BINs dropped"] == 1 and counts["with ≥ 1 testing page"] == 2
    assert (df["has_testing"] == (df["n_test_pages"] > 0)).all() and df.loc[df["bin"] == "3", "n_test_pages"].item() == 0
    print("2. study set: BIN rows in Lower Manhattan, one per BIN, has_testing <=> n_test_pages > 0")
    return buildings.add_types(df)


def check_blocks(df):
    cw = pd.DataFrame({"bin": ["1", "2", "3", "5"], "verified_bbl": ["1000160001", "1000160002", "1000580001", "1000580002"]})
    out = geography.add_tax_blocks(df, cw)
    assert list(out["tax_block"]) == ["1-00016", "1-00016", "1-00058", "1-00058"]
    bad = pd.concat([cw, pd.DataFrame({"bin": ["1"], "verified_bbl": ["1000990001"]})])
    try:
        geography.add_tax_blocks(df, bad)
        raise AssertionError("a BIN with two BBLs must stop the merge")
    except ValueError:
        pass
    b = geography.block_summary(out).set_index("tax_block")
    assert b.loc["1-00016", "n_buildings"] == 2 and b.loc["1-00016", "test_pages"] == 5
    assert np.isclose(b.loc["1-00016", "coverage"], 0.5) and np.isclose(b.loc["1-00058", "coverage"], 0.5)
    assert b["n_buildings"].sum() == len(out) and b["test_pages"].sum() == out["n_test_pages"].sum()
    print("3. tax blocks: block ids, one BBL per BIN enforced, block counts and coverage")
    return out


def check_distance(df):
    assert abs(geography.haversine_miles(41.7115, -74.0134) - 69.09) < 0.05     # 1 degree of latitude
    assert geography.haversine_miles(*settings.WTC_LATLON) == 0
    out = geography.add_distance(df)
    assert out.loc[out["bin"] == "1", "dist_band"].item() == settings.DISTANCE_LABELS[0]   # at the memorial
    assert out.loc[out["bin"] == "5", "dist_band"].item() == settings.DISTANCE_LABELS[0]   # 0.24 mi north
    assert out.loc[out["bin"] == "3", "dist_band"].item() == settings.DISTANCE_LABELS[3]   # 1.28 mi north
    print("4. distance: haversine and left-closed bands")
    return out


def check_tables(df):
    cov, tests = stats.coverage_by_type(df.assign(building_type=["Office", "Residential", "Unknown", "Office"]))
    assert cov["buildings"].sum() == len(df)
    assert ((cov["ci_low"] <= cov["coverage"]) & (cov["coverage"] <= cov["ci_high"])).all()
    tab, _ = geography.distance_table(df)
    assert tab["buildings"].sum() == df["dist_band"].notna().sum()
    print("5. coverage tables: Wilson intervals contain the estimate, counts add up")


def check_timing():
    docs = pd.DataFrame({"doc_id": ["L1", "L2", "I1", "X1"],
                         "title": ["Asbestos sampling results", "Laboratory analysis", "Exterior inspection", "Contract"]})
    lab, insp = timing.testing_documents(docs)
    assert lab == {"L1", "L2"} and insp == {"I1"}
    pages = pd.DataFrame({
        "doc_id": ["L1", "L2", "I1", "X1", "L1"],
        "page": [1, 1, 1, 1, 2],
        "date": pd.to_datetime(["2002-03-01", "2001-08-01", "2001-10-01", "2001-09-20", "2004-06-01"]),
        "building_bins": [["1", "2"], ["1"], ["1"], ["2"], ["3"]],
    })
    tagged = timing.tagged_pages(pages, ["1", "2", "3"])
    first_lab = timing.first_dates(tagged, lab)
    first_broad = timing.first_dates(tagged, lab | insp)
    assert first_lab.to_dict() == {"1": pd.Timestamp("2002-03-01"), "2": pd.Timestamp("2002-03-01")}  # L2 before 9/11; 2004 out
    assert first_broad["1"] == pd.Timestamp("2001-10-01") and "3" not in first_broad
    d = pd.DataFrame({"g": ["a", "a", "b", "b"],
                      "first": pd.to_datetime(["2001-10-05", None, "2002-01-10", "2001-10-20"])})
    c = timing.cumulative_share(d, "g", "first")
    assert (c.iloc[0] == 0).all() and np.isclose(c["a"].iloc[-1], 50) and np.isclose(c["b"].iloc[-1], 100)
    same = pd.DataFrame({"g": ["a", "b"] * 6, "first": pd.to_datetime(["2001-10-01", "2001-10-01", None, None] * 3)})
    assert np.isclose(timing.logrank(same, "g", "a", "b", "first"), 1.0)
    print("6. timing: testing documents by title, window, tagged buildings; cumulative curves; log-rank")


def check_results(r: dict):
    """The notebook's verification checks on the full results of run.analyse()."""
    df, blocks, research, cov = r["df"], r["blocks"], r["research"], r["coverage_by_type"]
    missing_code = df["building_class_code"].astype("string").str.strip().fillna("").eq("")
    d_type = df[df["type_group"].isin(settings.TIMING_GROUPS)]
    curves = timing.cumulative_share(d_type, "type_group", "first_lab")
    checks = {
        "one row per BIN": df["bin"].is_unique,
        "has_testing <=> n_test_pages > 0": (df["has_testing"] == (df["n_test_pages"] > 0)).all(),
        "every building has a type; Unknown <=> no class code":
            df["building_type"].notna().all() and (df["building_type"].eq("Unknown") == missing_code).all(),
        "type table covers every building": cov["buildings"].sum() == len(df),
        "Wilson interval contains each coverage": ((cov["ci_low"] <= cov["coverage"]) & (cov["coverage"] <= cov["ci_high"])).all(),
        "block buildings sum to buildings with a block": blocks["n_buildings"].sum() == df["tax_block"].notna().sum(),
        "block links sum to building links": blocks["test_pages"].sum() == df.loc[df["tax_block"].notna(), "n_test_pages"].sum(),
        "one polygon per matched block": research["tax_block"].is_unique and len(research) == len(blocks),
        "logit uses every complete case": int(r["logit"].nobs) == len(df[settings.MODEL_VARIABLES].dropna()),
        "distance bands cover every building with coordinates": r["distance"]["buildings"].sum() == df["dist_band"].notna().sum(),
        "broader first date <= main first date": (df["first_broad"] <= df["first_lab"]).where(df["first_lab"].notna(), True).all(),
        "every main-measure building has a broader date": df.loc[df["first_lab"].notna(), "first_broad"].notna().all(),
        "first dates inside the window": pd.concat([df["first_lab"].dropna(), df["first_broad"].dropna()])
                                           .between(timing.START, timing.END).all(),
        "timing curves end at the share with a record": np.allclose(
            curves.iloc[-1], d_type.groupby("type_group")["first_lab"].apply(lambda s: s.notna().mean() * 100)[curves.columns]),
    }
    for blk in blocks["tax_block"].sample(min(5, len(blocks)), random_state=settings.SEED):
        sub = df[df["tax_block"] == blk]
        checks[f"coverage of {blk} recounted"] = np.isclose(blocks.set_index("tax_block").at[blk, "coverage"],
                                                            sub["has_testing"].mean())
    failed = [k for k, ok in checks.items() if not ok]
    assert not failed, f"failed: {failed}"
    print(f"7. real data: all {len(checks)} checks pass")


def main():
    check_types()
    df = check_study_set()
    df = check_blocks(df)
    df = check_distance(df)
    check_tables(df)
    check_timing()
    if (settings.PROCESSED / "buildings.parquet").exists():
        from src.analysis.spatial import run
        check_results(run.analyse())
    else:
        print(f"7. real data: skipped ({settings.PROCESSED}/ not found; run `python -m src.processing.clean`)")
    print("all checks passed")


if __name__ == "__main__":
    main()
