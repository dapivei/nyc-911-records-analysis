"""Language analysis: how did the City talk about health and legal risk, in internal documents vs. in public?

"""
import re
import zlib

import numpy as np
import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

from src.analysis.language import settings


# --- loading ---------------------------------------------------------------------

def classify_documents(documents: pd.DataFrame) -> pd.Series:
    """Group name per document: internal / public / news / contract / legal / other."""
    about = (documents["title"].fillna("") + " " + documents["description"].fillna("")).str.lower()
    group = pd.Series("other", index=documents.index)
    title = documents["title"].fillna("").str.lower()
    not_public = title.str.contains(settings.NOT_PUBLIC_TITLE_PATTERN, regex=True)
    for name, pattern in reversed(list(settings.DOCUMENT_GROUP_PATTERNS.items())):   # first pattern wins
        match = about.str.contains(pattern, regex=True)
        if name == "public":
            match &= ~not_public
        group[match] = name
    group[title.str.contains(settings.LEGAL_TITLE_PATTERN, regex=True)] = "legal"
    return group


def load_pages() -> pd.DataFrame:
    """Readable pages of internal, public and news documents from Sept 11, 2001 to Dec 31, 2003,
    with document group, month and quarter."""
    documents = pd.read_parquet(settings.PROCESSED / "documents.parquet",
                                columns=["doc_id", "title", "description"])
    documents["group"] = classify_documents(documents)
    pages = pd.read_parquet(settings.PROCESSED / "pages.parquet",
                            columns=["doc_id", "page", "text", "has_usable_text", "date"])
    pages = pages[pages["has_usable_text"]
                  & pages["date"].between(pd.Timestamp(settings.WINDOW_START), pd.Timestamp(settings.WINDOW_END))]
    pages = pages.merge(documents[["doc_id", "group", "title"]], on="doc_id", how="left")
    pages = pages[pages["group"].isin(settings.COMPARED_GROUPS)].drop(columns=["has_usable_text"])
    pages["month"] = pages["date"].dt.to_period("M")
    pages["quarter"] = pages["date"].dt.to_period("Q")
    pages["text"] = pages["text"].str.lower()
    return pages.reset_index(drop=True)


# --- legal attention and reassurance counts -----------------------------------------

def _joined(patterns: list[str]) -> str:
    """Patterns as one regex; a space also matches a line break."""
    return "|".join(f"(?:{p})" for p in patterns).replace(" ", r"\s+")


REASSURANCE_REGEX = re.compile(r"\b(?:" + _joined(settings.REASSURANCE_PATTERNS) + r")\b")


def count_legal_words(pages: pd.DataFrame) -> pd.DataFrame:
    """Add n_words and legal (legal-word count), after removing settings.IGNORED_PHRASES."""
    out = pages.copy()
    out["n_words"] = out["text"].str.count(r"\b[a-z]{2,}\b")
    text = out["text"].str.replace(_joined(settings.IGNORED_PHRASES), " ", regex=True)
    out["legal"] = text.str.count(_joined(settings.LEGAL_PATTERNS))
    return out


def _is_negated(text: str, start: int) -> bool:
    """True if a negation or question word comes just before position `start`."""
    return bool(settings.NEGATED_BEFORE.search(text[max(0, start - 40): start]))


def count_reassurance(text: str) -> int:
    """Reassuring phrases in one page of text, skipping negated or questioned ones."""
    return sum(not _is_negated(text, match.start()) for match in REASSURANCE_REGEX.finditer(text))


def count_reassuring_phrases(pages: pd.DataFrame) -> pd.DataFrame:
    """Add reassuring (count of reassuring phrases) to each page."""
    return pages.assign(reassuring=pages["text"].map(count_reassurance))


# --- health tone -----------------------------------------------------------------

def make_analyzers() -> dict[str, SentimentIntensityAnalyzer]:
    """Standard VADER and VADER with settings.ARCHIVE_WORDS added."""
    adapted = SentimentIntensityAnalyzer()
    adapted.lexicon.update(settings.ARCHIVE_WORDS)
    return {"tone_standard": SentimentIntensityAnalyzer(), "tone_adapted": adapted}


def split_sentences(text: str) -> list[str]:
    """Join broken lines, then split into sentences."""
    text = re.sub(r"\s*\n\s*", " ", text)
    return [s.strip() for s in re.split(r"(?<=[.!?;])\s+", text) if s.strip()]


def mark_phrases(sentence: str) -> str:
    """Drop agency names, then replace archive-specific phrases with marker words (adapted VADER)."""
    sentence = re.sub(_joined(settings.NAME_PHRASES), " ", sentence)
    for pattern, marker in settings.PHRASE_MARKERS:
        sentence = re.sub(r"\b(?:" + pattern.replace(" ", r"\s+") + r")\b", f" {marker} ", sentence)
    return sentence


def health_sentences(pages: pd.DataFrame) -> pd.DataFrame:
    """One row per sentence about a health hazard, scored by both VADER versions."""
    topic = re.compile(settings.HEALTH_TOPIC_PATTERN)
    analyzers = make_analyzers()
    rows = []
    for page in pages.itertuples():
        for sentence in split_sentences(page.text):
            n_words = len(re.findall(r"[a-z]{2,}", sentence))
            letters = len(re.findall(r"[a-z]", sentence)) / max(1, len(re.findall(r"\S", sentence)))
            if (not settings.MIN_SENTENCE_WORDS <= n_words <= settings.MAX_SENTENCE_WORDS or letters < settings.MIN_SENTENCE_LETTER_SHARE
                    or not topic.search(sentence)):
                continue
            rows.append({"doc_id": page.doc_id, "page": page.page, "group": page.group,
                         "month": page.month, "quarter": page.quarter, "sentence": sentence,
                         "tone_standard": analyzers["tone_standard"].polarity_scores(sentence)["compound"],
                         "tone_adapted": analyzers["tone_adapted"].polarity_scores(mark_phrases(sentence))["compound"]})
    return pd.DataFrame(rows)


# --- how sure we are (bootstrap by document) ----------------------------------------

def _bootstrap_ratio(numerator: np.ndarray, denominator: np.ndarray, rng: np.random.Generator,
                     scale: float = 1.0) -> tuple[float, float, float]:
    """sum(numerator) / sum(denominator) with a 95% range from resampling documents."""
    point = scale * numerator.sum() / denominator.sum()
    idx = rng.integers(0, len(numerator), size=(settings.N_BOOTSTRAP, len(numerator)))
    samples = scale * numerator[idx].sum(axis=1) / denominator[idx].sum(axis=1)
    low, high = np.percentile(samples, [2.5, 97.5])
    return point, low, high


def _cell_rng(seed: int, doc_ids) -> np.random.Generator:
    """Random generator for one cell, keyed on its documents, so the same documents always get
    the same 95% range, whichever table they appear in."""
    key = zlib.crc32(",".join(sorted(map(str, doc_ids))).encode())
    return np.random.default_rng([seed, key])


def rate_table(pages: pd.DataFrame, column: str, by: list[str], seed: int = settings.SEED,
               cap_words: int | None = None) -> pd.DataFrame:
    """Matches in `column` per 10,000 words for each combination of the `by` columns
    (e.g. each group, or each group and quarter), with a 95% range.

    cap_words: if set, a document longer than this is scaled down to this many words
    (its matches scaled by the same factor), so a few very long documents cannot dominate.
    """
    docs = pages.groupby(["doc_id", *by], observed=True)[[column, "n_words"]].sum().reset_index()
    if cap_words:
        scale = np.minimum(1.0, cap_words / docs["n_words"].clip(lower=1))
        docs[column] = docs[column] * scale
        docs["n_words"] = docs["n_words"] * scale
    rows = []
    for keys, chunk in docs.groupby(by, observed=True):
        keys = keys if isinstance(keys, tuple) else (keys,)
        rate, low, high = _bootstrap_ratio(chunk[column].to_numpy(float), chunk["n_words"].to_numpy(float),
                                           _cell_rng(seed, chunk["doc_id"]), settings.PER_WORDS)
        rows.append({**dict(zip(by, keys)), "documents": len(chunk), "words": int(chunk["n_words"].sum()),
                     "matches": round(float(chunk[column].sum()), 1), "rate_per_10k": rate, "ci_low": low, "ci_high": high})
    return pd.DataFrame(rows)


def legal_rate(pages: pd.DataFrame, by: list[str], seed: int = settings.SEED) -> pd.DataFrame:
    """Legal words per 10,000 words for each combination of the `by` columns, with a 95% range."""
    return rate_table(pages, "legal", by, seed).rename(columns={"matches": "legal_words"})


def inside_vs_public_by_quarter(pages: pd.DataFrame, seed: int = settings.SEED) -> pd.DataFrame:
    """Per quarter: legal attention in the City's internal documents next to reassuring phrases in each group."""
    legal = rate_table(pages[pages["group"] == "internal"], "legal", ["quarter"], seed).assign(
        measure="legal words", group="internal")
    reassuring = rate_table(pages, "reassuring", ["group", "quarter"], seed).assign(measure="reassuring phrases")
    out = pd.concat([legal, reassuring], ignore_index=True)
    out["quarter"] = out["quarter"].astype(str)
    return out[["measure", "group", "quarter", "documents", "words", "matches", "rate_per_10k", "ci_low", "ci_high"]]


def public_reassurance_checks(pages: pd.DataFrame, seed: int = settings.SEED) -> pd.DataFrame:
    """Reassuring phrases in public documents per quarter, three ways: as measured, with long
    documents capped at settings.CAPPED_WORDS, and City-written documents only."""
    public = pages[pages["group"] == "public"]
    city = public[~public["title"].str.lower().str.contains(settings.NON_CITY_AUTHOR_PATTERN, regex=True)]
    versions = {"all public documents": rate_table(public, "reassuring", ["quarter"], seed),
                f"long documents capped at {settings.CAPPED_WORDS:,} words": rate_table(
                    public, "reassuring", ["quarter"], seed, cap_words=settings.CAPPED_WORDS),
                "City-written documents only": rate_table(city, "reassuring", ["quarter"], seed)}
    out = pd.concat([t.assign(version=v) for v, t in versions.items()], ignore_index=True)
    out["quarter"] = out["quarter"].astype(str)
    return out[["version", "quarter", "documents", "rate_per_10k", "ci_low", "ci_high"]]


def legal_rate_rolling(pages: pd.DataFrame, group: str = "internal", window: int = 3,
                       seed: int = settings.SEED) -> pd.DataFrame:
    """Legal-word rate for one group over each run of `window` consecutive months, labeled by
    its middle month. Only full windows are used."""
    data = pages[pages["group"] == group]
    months = pd.period_range(settings.WINDOW_START, settings.WINDOW_END, freq="M")
    rows = []
    for i in range(window - 1, len(months)):
        in_window = data["month"].isin(months[i - window + 1: i + 1])
        docs = data[in_window].groupby("doc_id")[["legal", "n_words"]].sum()
        if len(docs) < settings.MIN_DOCUMENTS:
            continue
        rate, low, high = _bootstrap_ratio(docs["legal"].to_numpy(float), docs["n_words"].to_numpy(float),
                                           _cell_rng(seed, docs.index), settings.PER_WORDS)
        rows.append({"month": months[i - window // 2], "documents": len(docs), "rate_per_10k": rate, "ci_low": low, "ci_high": high})
    return pd.DataFrame(rows)


def compare_legal(pages: pd.DataFrame, seed: int = settings.SEED) -> pd.DataFrame:
    """How many times more often internal documents mention legal matters than public ones."""
    rng = np.random.default_rng(seed)
    docs = pages.groupby(["doc_id", "group"])[["legal", "n_words"]].sum().reset_index()
    a, b = docs[docs["group"] == "internal"], docs[docs["group"] == "public"]
    ia = rng.integers(0, len(a), size=(settings.N_BOOTSTRAP, len(a)))
    ib = rng.integers(0, len(b), size=(settings.N_BOOTSTRAP, len(b)))
    ra = a["legal"].to_numpy(float)[ia].sum(1) / a["n_words"].to_numpy(float)[ia].sum(1)
    rb = b["legal"].to_numpy(float)[ib].sum(1) / b["n_words"].to_numpy(float)[ib].sum(1)
    ratios = ra[rb > 0] / rb[rb > 0]
    point = (a["legal"].sum() / a["n_words"].sum()) / (b["legal"].sum() / b["n_words"].sum())
    low, high = np.percentile(ratios, [2.5, 97.5])
    return pd.DataFrame([{"comparison": "internal ÷ public", "times_higher": point, "ci_low": low,
                          "ci_high": high, "internal_documents": len(a), "public_documents": len(b)}])


def legal_words_by_theme(pages: pd.DataFrame) -> pd.DataFrame:
    """Legal words in internal documents per quarter, split by what the document is about."""
    documents = pd.read_parquet(settings.PROCESSED / "documents.parquet", columns=["doc_id", "title", "description"])
    internal = pages[(pages["group"] == "internal") & (pages["legal"] > 0)]
    docs = (internal.groupby(["doc_id", "quarter"], observed=True)
            .agg(legal=("legal", "sum"), text=("text", " ".join)).reset_index().merge(documents, on="doc_id"))
    about = (docs["title"].fillna("") + " " + docs["description"].fillna("") + " " + docs["text"]).str.lower()
    theme = pd.Series(settings.LEGAL_THEME_OTHER, index=docs.index)
    for name, pattern in reversed(list(settings.LEGAL_THEME_PATTERNS.items())):    # first pattern wins
        theme[about.str.contains(pattern, regex=True)] = name
    out = (docs.assign(theme=theme, quarter=docs["quarter"].astype(str))
           .groupby(["quarter", "theme"])["legal"].sum().unstack(fill_value=0))
    return out.reset_index()


def archive_overview() -> pd.DataFrame:
    """All cleaned documents by kind (the compared groups first, then a rough title sort of the rest)."""
    documents = pd.read_parquet(settings.PROCESSED / "documents.parquet", columns=["doc_id", "title", "description"])
    group = classify_documents(documents)
    about = (documents["title"].fillna("") + " " + documents["description"].fillna("")).str.lower()
    kind = group.map(settings.GROUP_KIND_LABELS)
    for name, pattern in settings.ARCHIVE_KINDS.items():
        kind[kind.isna() & about.str.contains(pattern, regex=True)] = name
    kind = kind.fillna("Other or no clear type")
    out = pd.DataFrame({"kind": kind, "group": group}).groupby(["kind", "group"]).size().rename("documents").reset_index()
    out = out.groupby("kind").agg(documents=("documents", "sum"),
                                  group=("group", lambda g: g.iloc[0] if g.nunique() == 1 else "other")).reset_index()
    return out.sort_values("documents", ascending=False).reset_index(drop=True)


def tone_table(sentences: pd.DataFrame, by: list[str], seed: int = settings.SEED) -> pd.DataFrame:
    """Average tone of health sentences for each combination of the `by` columns, for both VADER
    versions, with 95% ranges."""
    docs = (sentences.assign(n=1).groupby(["doc_id", *by], observed=True)
            [["tone_standard", "tone_adapted", "n"]].sum().reset_index())
    rows = []
    for keys, chunk in docs.groupby(by, observed=True):
        keys = keys if isinstance(keys, tuple) else (keys,)
        for version in settings.TONE_LABELS:
            tone, low, high = _bootstrap_ratio(chunk[version].to_numpy(float), chunk["n"].to_numpy(float),
                                               _cell_rng(seed, chunk["doc_id"]))
            rows.append({**dict(zip(by, keys)), "version": version, "documents": len(chunk),
                         "sentences": int(chunk["n"].sum()), "average_tone": tone, "ci_low": low, "ci_high": high})
    return pd.DataFrame(rows)


def compare_tone(sentences: pd.DataFrame, version: str = "tone_adapted", seed: int = settings.SEED) -> pd.DataFrame:
    """Public minus internal average tone, with a 95% range (above 0 = public sounds safer)."""
    rng = np.random.default_rng(seed)
    docs = sentences.assign(n=1).groupby(["doc_id", "group"])[[version, "n"]].sum().reset_index()
    a, b = docs[docs["group"] == "public"], docs[docs["group"] == "internal"]
    ia = rng.integers(0, len(a), size=(settings.N_BOOTSTRAP, len(a)))
    ib = rng.integers(0, len(b), size=(settings.N_BOOTSTRAP, len(b)))
    diff = (a[version].to_numpy()[ia].sum(1) / a["n"].to_numpy()[ia].sum(1)
            - b[version].to_numpy()[ib].sum(1) / b["n"].to_numpy()[ib].sum(1))
    point = a[version].sum() / a["n"].sum() - b[version].sum() / b["n"].sum()
    low, high = np.percentile(diff, [2.5, 97.5])
    return pd.DataFrame([{"version": version, "comparison": "public − internal", "difference": point,
                          "ci_low": low, "ci_high": high, "public_documents": len(a), "internal_documents": len(b)}])


def example_sentences(sentences: pd.DataFrame, n: int = 4, version: str = "tone_adapted",
                      cutoff: float = 0.5, seed: int = settings.SEED) -> pd.DataFrame:
    """A random sample of clearly safe-sounding and clearly dangerous-sounding sentences per group.

    Random rather than the most extreme, so readers see what typical scores look like.
    """
    picks = []
    for group, chunk in sentences.drop_duplicates("sentence").groupby("group"):
        for label, side in [("sounds dangerous", chunk[chunk[version] <= -cutoff]),
                            ("sounds safe", chunk[chunk[version] >= cutoff])]:
            picks.append(side.sample(min(n, len(side)), random_state=seed).assign(tone=label))
    return pd.concat(picks)[["group", "tone", version, "doc_id", "sentence"]]


# --- checking legal matches by hand --------------------------------------------------

def legal_matches_in_context(pages: pd.DataFrame, n: int = 30, width: int = 90, seed: int = settings.SEED) -> pd.DataFrame:
    """A random sample of legal-word matches with the text around them, for reading."""
    return _matches_in_context(pages, "legal", re.compile(_joined(settings.LEGAL_PATTERNS)),
                               re.compile(_joined(settings.IGNORED_PHRASES)), n, width, seed)


def reassuring_matches_in_context(pages: pd.DataFrame, n: int = 30, width: int = 90, seed: int = settings.SEED) -> pd.DataFrame:
    """A random sample of reassuring-phrase matches with the text around them, for reading."""
    return _matches_in_context(pages, "reassuring", REASSURANCE_REGEX, None, n, width, seed)


def _matches_in_context(pages, column, pattern, ignored, n, width, seed) -> pd.DataFrame:
    """Up to n random pages with a match in `column`, one random match each, with `width` characters
    of text on each side. Negated reassuring phrases are skipped, as in the counts."""
    rng = np.random.default_rng(seed)
    rows = []
    for page in pages[pages[column] > 0].sample(frac=1, random_state=seed).itertuples():
        text = ignored.sub(" ", page.text) if ignored else page.text
        matches = [m for m in pattern.finditer(text)
                   if column != "reassuring" or not _is_negated(text, m.start())]
        if not matches:
            continue
        match = matches[rng.integers(len(matches))]
        start, end = match.span()
        rows.append({"doc_id": page.doc_id, "page": page.page, "group": page.group, "matched": match.group(0),
                     "context": text[max(0, start - width): end + width].replace("\n", " ")})
        if len(rows) == n:
            break
    return pd.DataFrame(rows)


# --- run -------------------------------------------------------------------------

def run():
    """Count, score and write every table to outputs/language/; returns pages, sentences and the tables."""
    pages = count_reassuring_phrases(count_legal_words(load_pages()))
    sentences = health_sentences(pages)
    settings.OUT.mkdir(parents=True, exist_ok=True)
    outputs = {
        "legal_by_group": legal_rate(pages, ["group"]),
        "h1_legal_internal_vs_public": compare_legal(pages),
        "h2_legal_internal_monthly": legal_rate_rolling(pages, "internal"),
        "tone_by_group": tone_table(sentences, ["group"]),
        "tone_by_quarter": tone_table(sentences, ["group", "quarter"]),
        "h3_tone_public_vs_internal": pd.concat([compare_tone(sentences, v) for v in settings.TONE_LABELS]),
        "tone_examples": example_sentences(sentences),
        "reassuring_by_group": rate_table(pages, "reassuring", ["group"]),
        "inside_vs_public_by_quarter": inside_vs_public_by_quarter(pages),
        "public_reassurance_checks": public_reassurance_checks(pages),
        "legal_internal_quarterly": legal_rate(pages[pages["group"] == "internal"], ["quarter"]),
        "legal_words_by_theme": legal_words_by_theme(pages),
        "archive_overview": archive_overview(),
    }
    for name, table in outputs.items():
        table.to_csv(settings.OUT / f"{name}.csv", index=False)
        print(f"wrote {(settings.OUT / name).relative_to(settings.ROOT)}.csv")
    return pages, sentences, outputs


if __name__ == "__main__":
    run()
