"""Timing: when did each building get its first lab or sampling report after 9/11?

A building's first testing record is the earliest document date of a testing document (found by title) with
a page tagged to the building, between settings.TIMING_START and settings.TIMING_END. Buildings without one
stay in every denominator as "no record by the end of the window".
"""
import re

import pandas as pd
from statsmodels.duration.survfunc import survdiff

from src.analysis.spatial import settings

START, END = pd.Timestamp(settings.TIMING_START), pd.Timestamp(settings.TIMING_END)


def add_size_and_paperwork(df: pd.DataFrame) -> pd.DataFrame:
    """Add `size` (thirds of floor area) and `paperwork` (thirds of all pages naming the building)."""
    df = df.copy()
    df["size"] = pd.qcut(df["building_area_sqft"], 3, labels=settings.SIZE_LABELS)
    df["paperwork"] = pd.qcut(df["n_pages"].rank(method="first"), 3, labels=settings.PAPERWORK_LABELS)
    return df


def testing_documents(documents: pd.DataFrame) -> tuple[set, set]:
    """doc_ids of lab / sampling reports and of inspection / survey / assessment forms, by title."""
    title = documents.set_index("doc_id")["title"].fillna("").str.lower()
    return (set(title.index[title.str.contains(settings.LAB_TITLE)]),
            set(title.index[title.str.contains(settings.INSPECTION_TITLE)]))


def tagged_pages(pages: pd.DataFrame, bins) -> pd.DataFrame:
    """(doc_id, page, date, bin) for every page tagged to a study building, dated inside the window."""
    tagged = (pages[pages["building_bins"].map(lambda v: v is not None and len(v) > 0)]
              .explode("building_bins").rename(columns={"building_bins": "bin"}))
    tagged["bin"] = tagged["bin"].astype(str)
    return tagged[tagged["bin"].isin(set(bins)) & tagged["date"].between(START, END)]


def first_dates(tagged: pd.DataFrame, doc_ids: set) -> pd.Series:
    """Earliest date per building among pages of these documents."""
    return tagged[tagged["doc_id"].isin(doc_ids)].groupby("bin")["date"].min()


def add_first_records(df: pd.DataFrame, processed=settings.PROCESSED) -> pd.DataFrame:
    """Add `first_lab` (main measure) and `first_broad` (lab + inspection / survey forms)."""
    docs = pd.read_parquet(processed / "documents.parquet", columns=["doc_id", "title"])
    pages = pd.read_parquet(processed / "pages.parquet", columns=["doc_id", "page", "date", "building_bins"])
    lab, inspection = testing_documents(docs)
    tagged = tagged_pages(pages, df["bin"])
    df = df.copy()
    df["first_lab"] = df["bin"].map(first_dates(tagged, lab))
    df["first_broad"] = df["bin"].map(first_dates(tagged, lab | inspection))
    return df


def record_counts(df: pd.DataFrame) -> pd.DataFrame:
    """Buildings with a first record on each measure, and how many of them the site also tags as tested."""
    return pd.DataFrame({
        "with a record (n)": [df["first_lab"].notna().sum(), df["first_broad"].notna().sum()],
        "also tagged as tested by the site (n)": [(df["first_lab"].notna() & df["has_testing"]).sum(),
                                                  (df["first_broad"].notna() & df["has_testing"]).sum()],
    }, index=["Main: lab and sampling reports", "Broader: + inspection / survey forms"]).assign(buildings=len(df))


def date_proxy(processed=settings.PROCESSED) -> pd.Series:
    """Where a page prints a sampling date, how close is the document date to it?"""
    text = pd.read_parquet(processed / "pages.parquet", columns=["doc_id", "text", "date"])
    pattern = re.compile(settings.SAMPLE_DATE_LABEL + r"[\s\S]{0,60}?" + settings.DATE_PATTERN, re.I)
    return proxy_summary(text, pattern)


def proxy_summary(text: pd.DataFrame, pattern) -> pd.Series:
    found = text["text"].fillna("").str.extract(pattern)[0]
    sampled = text.loc[found.notna(), ["doc_id", "date"]].assign(
        sample_date=pd.to_datetime(found.dropna(), errors="coerce", format="mixed"))
    sampled = sampled[sampled["sample_date"].between(START, END) & sampled["date"].notna()]
    per_doc = sampled.groupby("doc_id").agg(sample_date=("sample_date", "min"), doc_date=("date", "min"))
    gap = (per_doc["doc_date"] - per_doc["sample_date"]).dt.days.abs()
    same_month = per_doc["doc_date"].dt.to_period("M") == per_doc["sample_date"].dt.to_period("M")
    return pd.Series({"documents with both dates": len(per_doc),
                      "same day (%)": round((gap == 0).mean() * 100, 1),
                      "within 30 days (%)": round((gap <= 30).mean() * 100, 1),
                      "same month (%)": round(same_month.mean() * 100, 1)}, name="value")


def month_ends() -> pd.DatetimeIndex:
    return pd.period_range(START.to_period("M"), END.to_period("M"), freq="M").to_timestamp(how="end").normalize()


def cumulative_share(d: pd.DataFrame, by: str, column: str) -> pd.DataFrame:
    """Share (%) of each group's buildings with a first record on or before each month end (starts at 0)."""
    ends = month_ends()
    out = {name: [(g[column] <= m).mean() * 100 for m in ends] for name, g in d.groupby(by, observed=True)}
    curves = pd.DataFrame(out, index=ends)
    return pd.concat([pd.DataFrame(0.0, index=[START], columns=curves.columns), curves])


def logrank(d: pd.DataFrame, by: str, a: str, c: str, column: str, strata: str | None = None) -> float:
    """Log-rank p comparing groups a and c; no record by END = censored at END."""
    d = d[d[by].isin([a, c])]
    days = (d[column].fillna(END) - START).dt.days
    extra = {"strata": d[strata].astype(str).to_numpy()} if strata else {}
    _, p = survdiff(days.to_numpy(), d[column].notna().astype(int).to_numpy(), d[by].astype(str).to_numpy(), **extra)
    return p


def logrank_tests(df: pd.DataFrame) -> pd.DataFrame:
    """Commercial vs Residential and Large vs Small, overall and within paperwork thirds, on both measures."""
    d_size = df.dropna(subset=["size"])
    tests = pd.DataFrame({
        label: {
            "Commercial vs Residential": logrank(df, "type_group", "Commercial", "Residential", column),
            "Commercial vs Residential, within paperwork thirds":
                logrank(df, "type_group", "Commercial", "Residential", column, "paperwork"),
            "Large vs Small": logrank(d_size, "size", "Large", "Small", column),
            "Large vs Small, within paperwork thirds": logrank(d_size, "size", "Large", "Small", column, "paperwork"),
        } for column, label in [("first_lab", "main measure"), ("first_broad", "broader measure")]
    })
    tests.columns = [f"log-rank p, {c}" for c in tests.columns]
    return tests


def timing_summary(d: pd.DataFrame, by: str, column: str) -> pd.DataFrame:
    rows = {}
    for name, g in d.groupby(by, observed=True):
        first = g[column]
        rows[name] = {"buildings": len(g),
                      "by Dec 2001 (%)": round((first <= "2001-12-31").mean() * 100, 1),
                      "by Jun 2002 (%)": round((first <= "2002-06-30").mean() * 100, 1),
                      f"by {END:%b %Y} (%)": round(first.notna().mean() * 100, 1),
                      "median first record": first.median().strftime("%b %Y") if first.notna().any() else ""}
    return pd.DataFrame(rows).T


def summary_tables(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Timing summary by building group and by size, for each measure."""
    known = df[df["type_group"] != "Unknown"]
    d_size = df.dropna(subset=["size"])
    return {label: pd.concat([timing_summary(known, "type_group", column), timing_summary(d_size, "size", column)])
            for column, label in [("first_lab", "main"), ("first_broad", "broader")]}


def size_within_paperwork(df: pd.DataFrame) -> pd.DataFrame:
    """Share with a first lab report by Dec 2001 and by END, per paperwork third x size third."""
    return (df.dropna(subset=["size"]).groupby(["paperwork", "size"], observed=True)["first_lab"]
              .agg(buildings="size",
                   record_by_Dec_2001=lambda s: round((s <= "2001-12-31").mean() * 100, 1),
                   record_by_Dec_2003=lambda s: round(s.notna().mean() * 100, 1))
              .unstack("size"))
