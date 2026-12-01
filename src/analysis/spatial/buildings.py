"""Study set and building types: one row per BIN building in Lower Manhattan."""
import numpy as np
import pandas as pd

from src.analysis.spatial import settings


def load(processed=settings.PROCESSED) -> tuple[pd.DataFrame, pd.Series]:
    """BIN buildings in Lower Manhattan, one row per BIN, with `has_testing`; plus the filtering counts."""
    raw = pd.read_parquet(processed / "buildings.parquet")
    df, counts = study_set(raw)
    return df, counts


def study_set(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """Keep BIN rows inside Lower Manhattan, one per BIN; numeric characteristics; testing presence."""
    lm = raw[(raw["kind"] == "bin") & (raw["in_lower_manhattan"] == True)]  # noqa: E712 (nullable booleans)
    df = lm.drop_duplicates(subset="bin").copy().reset_index(drop=True)
    df["bin"] = df["bin"].astype(str)
    df["n_test_pages"] = pd.to_numeric(df["n_test_pages"], errors="coerce").fillna(0).astype(int)
    df["has_testing"] = df["n_test_pages"] > 0
    for c in settings.CHARACTERISTICS:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    counts = pd.Series({
        "rows in buildings.parquet": len(raw),
        "BIN rows": int((raw["kind"] == "bin").sum()),
        "BIN rows in Lower Manhattan": len(lm),
        "duplicate BINs dropped": len(lm) - len(df),
        "buildings analysed": len(df),
        "with ≥ 1 testing page": int(df["has_testing"].sum()),
        "with no testing page": int((~df["has_testing"]).sum()),
    }, name="n")
    return df, counts


def missing_table(df: pd.DataFrame) -> pd.DataFrame:
    """Missing values per characteristic, overall and by testing presence."""
    cols = settings.CHARACTERISTICS + ["building_class_code"]
    return pd.DataFrame({"non-missing": df[cols].notna().sum(),
                         "missing (%)": df[cols].isna().mean() * 100,
                         "missing among tested (%)": df.loc[df["has_testing"], cols].isna().mean() * 100,
                         "missing among not tested (%)": df.loc[~df["has_testing"], cols].isna().mean() * 100})


def building_type(code) -> str:
    """PLUTO building-class code -> one of settings.TYPE_ORDER, or 'Unknown' when there is no code."""
    if pd.isna(code) or not str(code).strip():
        return "Unknown"
    code = str(code).strip().upper()
    if code[0] == "O" or code in settings.OFFICE_CONDO:
        return "Office"
    if code[0] == "K" or code in settings.COMMERCIAL_CONDO:
        return "Retail / Commercial"
    if code[0] == "H" or code in settings.HOTEL_CONDO:
        return "Hospitality"
    if code[0] in "ABCD" or code in settings.RESIDENTIAL_CONDO:
        return "Residential"
    if code[0] == "S" or code in settings.MIXED_CONDO:
        return "Mixed-use"
    return "Other"


def add_types(df: pd.DataFrame) -> pd.DataFrame:
    """Add `building_type` and its group `type_group` (Commercial / Residential / Mixed / Other / Unknown)."""
    df = df.copy()
    df["building_type"] = df["building_class_code"].map(building_type)
    df["type_group"] = df["building_type"].map(settings.TYPE_GROUP)
    return df


def type_table(df: pd.DataFrame) -> pd.DataFrame:
    """Buildings and PLUTO codes per type, largest first."""
    return (df.groupby(["type_group", "building_type"])["building_class_code"]
              .agg(buildings="size", codes=lambda s: ", ".join(sorted(s.dropna().astype(str).unique())))
              .sort_values("buildings", ascending=False))


def distribution_summary(df: pd.DataFrame) -> pd.Series:
    """Coverage and concentration of testing pages over buildings."""
    tested = df.loc[df["has_testing"], "n_test_pages"].sort_values(ascending=False)
    top10pct = int(np.ceil(0.10 * len(tested)))
    return pd.Series({
        "buildings": len(df),
        "with ≥ 1 testing page": int(df["has_testing"].sum()),
        "coverage (%)": round(df["has_testing"].mean() * 100, 1),
        "building–page links": int(df["n_test_pages"].sum()),
        "median pages, all buildings": df["n_test_pages"].median(),
        "median pages, tested buildings": tested.median(),
        "max pages, one building": int(tested.max()),
        "share of links on the 10 most-named buildings (%)": round(tested.head(10).sum() / tested.sum() * 100, 1),
        f"share on the top 10% of tested buildings ({top10pct}) (%)":
            round(tested.head(top10pct).sum() / tested.sum() * 100, 1),
    }, name="value")
