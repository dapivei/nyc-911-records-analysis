"""Tax blocks and distance: BIN -> BBL -> tax block, block polygons, block summaries, distance from the WTC site.

The two NYC Open Data tables are downloaded once and cached in settings.EXTERNAL; later runs work offline.
"""
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency, spearmanr
from statsmodels.stats.proportion import proportion_confint

from src.analysis.spatial import settings


# --- BIN -> BBL -> tax block --------------------------------------------------------------------------------

def fetch_bin_to_bbl(bins, url=settings.FOOTPRINTS_URL, batch=200) -> pd.DataFrame:
    """Download (bin, verified_bbl) for these BINs from the NYC building-footprints table."""
    import requests
    rows = []
    for i in range(0, len(bins), batch):
        r = requests.get(url, params={"$select": "bin,base_bbl", "$where": f"bin in ({','.join(bins[i:i + batch])})",
                                      "$limit": 50000}, timeout=60)
        r.raise_for_status()
        rows += r.json()
    cw = pd.DataFrame(rows, columns=["bin", "base_bbl"])
    cw["bin"] = cw["bin"].astype(str)
    cw["verified_bbl"] = cw["base_bbl"].astype(str).str.extract(r"(\d{10})")[0]
    return cw.dropna(subset=["verified_bbl"])[["bin", "verified_bbl"]].drop_duplicates()


def bin_to_bbl(bins, path=settings.CROSSWALK_FILE) -> pd.DataFrame:
    """The BIN -> BBL crosswalk, from the cache if present, else downloaded and cached."""
    if path.exists():
        return pd.read_csv(path, dtype=str)
    cw = fetch_bin_to_bbl(sorted(set(bins)))
    path.parent.mkdir(parents=True, exist_ok=True)
    cw.to_csv(path, index=False)
    return cw


def add_tax_blocks(df: pd.DataFrame, crosswalk: pd.DataFrame) -> pd.DataFrame:
    """Add `verified_bbl` and `tax_block` ('1-00016'); fails if a BIN maps to more than one BBL."""
    multi = crosswalk.groupby("bin")["verified_bbl"].nunique()
    if (multi > 1).any():
        raise ValueError(f"{int((multi > 1).sum())} BINs map to more than one BBL: inspect before merging")
    out = (df.drop(columns=["verified_bbl", "tax_block"], errors="ignore")
             .merge(crosswalk, on="bin", how="left", validate="one_to_one"))
    out["tax_block"] = out["verified_bbl"].str[0] + "-" + out["verified_bbl"].str[1:6]
    return out


def bbl_counts(df: pd.DataFrame) -> pd.Series:
    return pd.Series({"buildings": len(df), "with a BBL": int(df["verified_bbl"].notna().sum()),
                      "without a BBL": int(df["verified_bbl"].isna().sum()),
                      "tax blocks": df["tax_block"].nunique()}, name="n")


def block_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Per tax block: study buildings, buildings with testing, testing-page associations, coverage."""
    return (df.dropna(subset=["tax_block"]).groupby("tax_block")
              .agg(n_buildings=("bin", "nunique"), n_tested=("has_testing", "sum"), test_pages=("n_test_pages", "sum"))
              .assign(coverage=lambda d: d["n_tested"] / d["n_buildings"])
              .sort_values("test_pages", ascending=False).reset_index())


def block_polygons(path=settings.TAX_BLOCKS_FILE):
    """Manhattan tax-block polygons, one shape per block, in settings.CRS_FEET (from the cache if present)."""
    import geopandas as gpd
    if path.exists():
        geo = gpd.read_file(path)
    else:
        geo = gpd.read_file(settings.TAX_BLOCKS_URL)
        geo = geo[geo["boro"].astype(str) == "1"].copy()
        path.parent.mkdir(parents=True, exist_ok=True)
        geo.to_file(path, driver="GeoJSON")
    geo["tax_block"] = (geo["boro"].astype(str) + "-"
                        + pd.to_numeric(geo["block"]).astype("Int64").astype(str).str.zfill(5))
    return geo[["tax_block", "geometry"]].dissolve(by="tax_block").reset_index().to_crs(settings.CRS_FEET)


def match_blocks(geo, blocks: pd.DataFrame):
    """Study blocks with their polygon; raises if any study block has no polygon."""
    research = geo.merge(blocks, on="tax_block", how="inner")
    missing = sorted(set(blocks["tax_block"]) - set(research["tax_block"]))
    if missing:
        raise ValueError(f"{len(missing)} study blocks have no polygon: {missing[:10]}")
    return research


def volume_vs_coverage(blocks: pd.DataFrame) -> pd.DataFrame:
    """Spearman rho between testing-page associations and coverage: top blocks, and all eligible blocks."""
    top = blocks.nlargest(settings.TOP_BLOCKS, "test_pages")
    elig = blocks[(blocks["n_buildings"] >= settings.MIN_BLOCK_BUILDINGS) & (blocks["test_pages"] > 0)]
    rows = []
    for name, d in [(f"top {settings.TOP_BLOCKS} blocks by associations", top),
                    (f"blocks with ≥ {settings.MIN_BLOCK_BUILDINGS} buildings and ≥ 1 association", elig)]:
        rho, p = spearmanr(d["test_pages"], d["coverage"])
        rows.append({"blocks": name, "n": len(d), "spearman_rho": rho, "p": p})
    return pd.DataFrame(rows).set_index("blocks")


# --- distance from the WTC site ----------------------------------------------------------------------------------

def haversine_miles(lat, lon, lat0=settings.WTC_LATLON[0], lon0=settings.WTC_LATLON[1]):
    """Great-circle distance in miles from (lat0, lon0)."""
    lat, lon = np.radians(np.asarray(lat, float)), np.radians(np.asarray(lon, float))
    lat0, lon0 = np.radians(lat0), np.radians(lon0)
    h = np.sin((lat - lat0) / 2) ** 2 + np.cos(lat0) * np.cos(lat) * np.sin((lon - lon0) / 2) ** 2
    return 2 * settings.EARTH_RADIUS_MI * np.arcsin(np.sqrt(h))


def add_distance(df: pd.DataFrame) -> pd.DataFrame:
    """Add `dist_wtc_mi` (building coordinates to the 9/11 Memorial) and its band `dist_band`."""
    df = df.copy()
    df["dist_wtc_mi"] = haversine_miles(df["lat"], df["lon"])
    df["dist_band"] = pd.cut(df["dist_wtc_mi"], settings.DISTANCE_BINS, labels=settings.DISTANCE_LABELS, right=False)
    return df


def distance_table(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Coverage and associations by distance band (Wilson 95% intervals); chi-square and Spearman tests."""
    tab = (df.dropna(subset=["dist_band"]).groupby("dist_band", observed=True)
             .agg(buildings=("bin", "size"), tested=("has_testing", "sum"), links=("n_test_pages", "sum")))
    lo, hi = proportion_confint(tab["tested"], tab["buildings"], method="wilson")
    tab = tab.assign(coverage=tab["tested"] / tab["buildings"], ci_low=lo, ci_high=hi,
                     links_per_building=tab["links"] / tab["buildings"])
    ct = pd.crosstab(df["dist_band"], df["has_testing"])
    ct = ct[ct.sum(axis=1) > 0]
    chi2, p, dof, _ = chi2_contingency(ct)
    rho, p_rho = spearmanr(df["dist_wtc_mi"], df["n_test_pages"], nan_policy="omit")
    tests = {"with_coordinates": int(df["dist_wtc_mi"].notna().sum()), "chi2": chi2, "dof": dof, "p": p,
             "spearman_rho_pages": rho, "spearman_p_pages": p_rho}
    return tab, tests
