"""Charts for the language analysis (static PNG, matplotlib).

Every series is named in a legend or label, so color is never the only cue.
"""
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

from src.analysis.language import settings
from src.analysis.language.settings import COMPARED_GROUPS, GROUP_LABELS, MIN_DOCUMENTS, TONE_LABELS

FIGURES = settings.FIGURES
FIGURES.mkdir(parents=True, exist_ok=True)

GROUP_COLORS = {"internal": "#2a78d6", "public": "#eb6834", "news": "#1baf7a"}
TEXT, TEXT_MUTED, GRID, SURFACE = "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
LEGAL_AXIS = "Legal words per 10,000 words"
REASSURANCE_AXIS = "Reassuring phrases\nper 10,000 words"
TONE_AXIS = "Average tone of health sentences"
NOTE_RANGE = "Shaded bands and thin lines show the 95% range: where the true value most likely falls."
MIN_ROLLING_DOCUMENTS = 30    # monthly points built from fewer documents are left off the chart

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11, "text.color": TEXT,
    "axes.labelcolor": TEXT_MUTED, "axes.edgecolor": GRID, "axes.facecolor": SURFACE,
    "figure.facecolor": SURFACE, "xtick.color": TEXT_MUTED, "ytick.color": TEXT_MUTED,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "axes.grid.axis": "y", "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
})


def _title(fig, title: str, subtitle: str) -> None:
    """Bold title and grey subtitle at the top left; the subtitle moves down for a 2-line title."""
    line = 0.042 * 6 / fig.get_figheight()          # one title line, as a share of figure height
    fig.text(0.01, 0.97, title, fontsize=15, fontweight="bold", va="top", ha="left")
    fig.text(0.01, 0.97 - line * (title.count("\n") + 1) - 0.015, subtitle, fontsize=11,
             color=TEXT_MUTED, va="top", ha="left")


def _footnote(fig, text: str) -> None:
    fig.text(0.01, 0.015, text, fontsize=9, color=TEXT_MUTED, va="bottom", ha="left")


def _to_timestamp(periods: pd.Series) -> pd.Series:
    """'2002-03' or '2002Q1' strings -> the middle of that month or quarter, for plotting."""
    text = periods.astype(str)
    p = pd.PeriodIndex(text, freq="Q" if text.str.contains("Q").all() else "M")
    return pd.Series(p.start_time + (p.end_time - p.start_time) / 2, index=periods.index)


def legal_talk_over_time(monthly: pd.DataFrame, path: Path = FIGURES / "legal_talk_over_time.png"):
    """Legal attention in internal documents: 3-month windows, each drawn at its middle month."""
    data = monthly[monthly["documents"] >= MIN_ROLLING_DOCUMENTS].copy()
    data["when"] = _to_timestamp(data["month"])
    fig, ax = plt.subplots(figsize=(11.5, 6))
    color = GROUP_COLORS["internal"]
    ax.fill_between(data["when"], data["ci_low"], data["ci_high"], color=color, alpha=0.15, linewidth=0)
    ax.plot(data["when"], data["rate_per_10k"], color=color, linewidth=2.2, marker="o", markersize=7,
            markeredgecolor=SURFACE, markeredgewidth=1.5, label="Internal memos, emails and meeting notes")
    ax.axvspan(pd.Timestamp("2002-01-01"), pd.Timestamp("2002-12-31"), color=GRID, alpha=0.45, zorder=0)
    ax.text(pd.Timestamp("2002-07-01"), ax.get_ylim()[1] * 0.97, "2002", ha="center", va="top",
            color=TEXT_MUTED, fontsize=10)
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 4, 7, 10]))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b\n%Y"))
    ax.set_ylim(0, None)
    ax.set_ylabel(LEGAL_AXIS)
    ax.legend(loc="upper left", frameon=False, fontsize=10)
    _title(fig, "Legal words in internal documents, by month",
           "Each point covers three months")
    _footnote(fig, NOTE_RANGE + f" Months with fewer than {MIN_ROLLING_DOCUMENTS} documents "
              "are left out.")
    fig.subplots_adjust(top=0.84, bottom=0.16, left=0.07, right=0.98)
    fig.savefig(path, dpi=300)
    return fig


def legal_talk_by_group(by_group: pd.DataFrame, path: Path = FIGURES / "legal_talk_by_group.png"):
    """Legal words per 10,000 words, by type of document."""
    groups = COMPARED_GROUPS
    rows = by_group.set_index("group").loc[groups]
    fig, ax = plt.subplots(figsize=(8.5, 6))
    x = range(len(groups))
    ax.bar(x, rows["rate_per_10k"], width=0.62, color=[GROUP_COLORS[g] for g in groups],
           edgecolor=SURFACE, linewidth=2)
    ax.vlines(x, rows["ci_low"], rows["ci_high"], color=TEXT, linewidth=1.2)
    for i, (rate, high) in enumerate(zip(rows["rate_per_10k"], rows["ci_high"])):
        ax.text(i, high, f"{rate:.1f}", ha="center", va="bottom", fontsize=11, fontweight="bold")
    ax.set_xticks(list(x), [GROUP_LABELS[g].replace(" documents", "\ndocuments").replace(" articles", "\narticles")
                            for g in groups])
    ax.set_ylim(0, rows["ci_high"].max() * 1.2)
    ax.set_ylabel(LEGAL_AXIS)
    _title(fig, "Legal words by document group",
           "September 2001 – December 2003")
    _footnote(fig, "Thin lines show the 95% range: where the true value most likely falls.")
    fig.subplots_adjust(top=0.82, bottom=0.17, left=0.11, right=0.97)
    fig.savefig(path, dpi=300)
    return fig


def inside_vs_public(by_quarter: pd.DataFrame, path: Path = FIGURES / "inside_vs_public.png"):
    """Two panels on one time axis: legal attention in internal documents (top) and reassuring phrases (bottom).

    Two panels instead of one chart with two y-axes: a second axis lets the scale
    choice decide how related the lines look.
    """
    data = by_quarter.copy()
    keep = data[data["measure"] == "reassuring phrases"].pivot(index="quarter", columns="group", values="documents").fillna(0)
    both = sorted(q for q in keep.index if keep.loc[q, ["internal", "public"]].min() >= MIN_DOCUMENTS)
    legal_ok = data[(data["measure"] == "legal words") & (data["documents"] >= MIN_DOCUMENTS)]["quarter"]
    data = data[((data["measure"] == "legal words") & data["quarter"].isin(legal_ok))
                | ((data["measure"] == "reassuring phrases") & data["quarter"].isin(both))]
    data["when"] = _to_timestamp(data["quarter"])
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(11.5, 8.2), sharex=True,
                                      gridspec_kw={"height_ratios": [1, 1.15], "hspace": 0.32})
    offsets = {"internal": -10, "public": 10}                      # days, so ranges don't overlap

    def draw(ax, rows, group, label, offset=0):
        when = rows["when"] + pd.to_timedelta(offset, unit="D")
        ax.vlines(when, rows["ci_low"], rows["ci_high"], color=GROUP_COLORS[group], linewidth=1.2, alpha=0.7)
        ax.plot(when, rows["rate_per_10k"], color=GROUP_COLORS[group], linewidth=2.2, marker="o", markersize=7,
                markeredgecolor=SURFACE, markeredgewidth=1.5, label=label, zorder=3)

    legal = data[data["measure"] == "legal words"]
    draw(top, legal, "internal", "Internal documents")
    top.set_ylabel("Legal words\nper 10,000 words")
    top.set_title("Legal words in internal documents", loc="left", fontsize=11.5,
                  color=TEXT, fontweight="bold")
    top.legend(loc="upper right", frameon=False, fontsize=10)

    reassuring = data[data["measure"] == "reassuring phrases"]
    for group in ["public", "internal"]:
        draw(bottom, reassuring[reassuring["group"] == group], group, GROUP_LABELS[group], offsets[group])
    bottom.set_ylabel(REASSURANCE_AXIS)
    bottom.set_title("Reassuring phrases", loc="left", fontsize=11.5,
                     color=TEXT, fontweight="bold")
    bottom.legend(loc="upper right", frameon=False, fontsize=10)

    for ax in (top, bottom):
        ax.axvspan(pd.Timestamp("2002-04-01"), pd.Timestamp("2002-09-30"), color=GRID, alpha=0.5, zorder=0)
        ax.set_ylim(0, None)
    bottom.text(pd.Timestamp("2002-07-01"), bottom.get_ylim()[1] * 0.6,
                "Public material is mostly about\nthe apartment cleanup program", ha="center", va="top",
                fontsize=9.5, color=TEXT_MUTED)
    bottom.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 4, 7, 10]))
    bottom.xaxis.set_major_formatter(mdates.DateFormatter("%b\n%Y"))
    _title(fig, "Legal words and reassuring phrases, by quarter",
           "Per 10,000 words, with 95% ranges")
    _footnote(fig, f"Quarters with fewer than {MIN_DOCUMENTS} documents in a group are left out. "
              "There are no public documents after March 2003.")
    fig.subplots_adjust(top=0.86, bottom=0.11, left=0.1, right=0.97)
    fig.savefig(path, dpi=300)
    return fig


def archive_document_types(kinds: pd.DataFrame, path: Path = FIGURES / "archive_document_types.png"):
    """All cleaned documents by kind; the three groups compared in this analysis are colored."""
    rows = kinds.iloc[::-1]
    fig, ax = plt.subplots(figsize=(10, 6.2))
    y = range(len(rows))
    colors = [GROUP_COLORS.get(g, "#b9b8b3") for g in rows["group"]]
    ax.barh(y, rows["documents"], height=0.66, color=colors, edgecolor=SURFACE, linewidth=2)
    total = kinds["documents"].sum()
    for yi, (n, g) in enumerate(zip(rows["documents"], rows["group"])):
        ax.text(n + total * 0.008, yi, f"{n:,}  ({100 * n / total:.1f}%)", va="center", fontsize=10,
                fontweight="bold" if g in GROUP_COLORS else "normal", color=TEXT)
    ax.set_yticks(list(y), rows["kind"])
    for tick, g in zip(ax.get_yticklabels(), rows["group"]):
        if g in GROUP_COLORS:
            tick.set_fontweight("bold"); tick.set_color(TEXT)
    ax.set_xlim(0, kinds["documents"].max() * 1.25)
    ax.grid(axis="x"); ax.grid(axis="y", visible=False)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.set_xlabel("Number of documents")
    _title(fig, "Documents in the archive, by type",
           "Colored bars are the three groups compared in this analysis")
    _footnote(fig, "Lab results, forms, fax sheets, letters and reports are a rough keyword sort of the titles; "
              "they are not used in this analysis.")
    fig.subplots_adjust(top=0.83, bottom=0.14, left=0.31, right=0.97)
    fig.savefig(path, dpi=300)
    return fig


def health_tone_over_time(by_quarter: pd.DataFrame, version: str = "tone_adapted",
                          path: Path = FIGURES / "health_tone_over_time.png"):
    """Average tone of health sentences per quarter: internal vs public vs news."""
    data = by_quarter[(by_quarter["version"] == version) & (by_quarter["documents"] >= MIN_DOCUMENTS)].copy()
    data["when"] = _to_timestamp(data["quarter"])
    fig, ax = plt.subplots(figsize=(11.5, 6.2))
    offsets = {"internal": -12, "public": 0, "news": 12}            # days, so ranges don't overlap
    for group in COMPARED_GROUPS:
        rows = data[data["group"] == group]
        when = rows["when"] + pd.to_timedelta(offsets[group], unit="D")
        ax.plot(when, rows["average_tone"], color=GROUP_COLORS[group], linewidth=2.2, marker="o",
                markersize=7, markeredgecolor=SURFACE, markeredgewidth=1.5, label=GROUP_LABELS[group], zorder=3)
        ax.vlines(when, rows["ci_low"], rows["ci_high"], color=GROUP_COLORS[group], linewidth=1.2, alpha=0.7)
    ax.axhline(0, color=TEXT_MUTED, linewidth=1)
    ax.text(1.0, 0, " neutral", transform=ax.get_yaxis_transform(), va="center", ha="left",
            fontsize=9.5, color=TEXT_MUTED)
    ax.text(0.005, 0.98, "▲ sounds safer", transform=ax.transAxes, va="top", fontsize=9.5, color=TEXT_MUTED)
    ax.text(0.005, 0.02, "▼ sounds more dangerous", transform=ax.transAxes, va="bottom", fontsize=9.5,
            color=TEXT_MUTED)
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 4, 7, 10]))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b\n%Y"))
    ax.set_ylabel(TONE_AXIS)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.09), frameon=False, fontsize=10, ncol=3)
    _title(fig, "Tone of health sentences, by quarter",
           f"{TONE_LABELS[version]}, from −1 (sounds dangerous) to +1 (sounds safe)")
    _footnote(fig, "Thin lines show the 95% range. Quarters with fewer than "
              f"{MIN_DOCUMENTS} documents in a group are left out (no public documents after March 2003).")
    fig.subplots_adjust(top=0.76, bottom=0.16, left=0.08, right=0.94)
    fig.savefig(path, dpi=300)
    return fig


def tone_check(comparison: pd.DataFrame, path: Path = FIGURES / "tone_check.png"):
    """Public minus internal tone, with standard and adapted VADER: does the answer depend on our changes?"""
    rows = comparison.set_index("version").loc[list(TONE_LABELS)]
    fig, ax = plt.subplots(figsize=(10.5, 3.8))
    y = range(len(rows))[::-1]
    ax.hlines(y, rows["ci_low"], rows["ci_high"], color=GROUP_COLORS["public"], linewidth=2.5)
    ax.plot(rows["difference"], y, "o", color=GROUP_COLORS["public"], markersize=10,
            markeredgecolor=SURFACE, markeredgewidth=2)
    for yi, diff in zip(y, rows["difference"]):
        ax.text(diff, yi + 0.22, f"{diff:+.3f}", ha="center", va="bottom", fontsize=10.5, fontweight="bold")
    ax.axvline(0, color=TEXT_MUTED, linewidth=1)
    ax.set_yticks(list(y), [TONE_LABELS[v].replace(" adapted", "\nadapted") for v in rows.index])
    ax.set_ylim(-0.6, len(rows) - 0.2)
    ax.grid(axis="x", color=GRID); ax.grid(axis="y", visible=False)
    lim = max(abs(rows["ci_low"].min()), abs(rows["ci_high"].max())) * 1.6
    ax.set_xlim(-lim, lim)
    ax.set_xlabel("Difference in average tone   (left = public sounds more dangerous,  right = public sounds safer)")
    _title(fig, "Tone difference between public and internal documents",
           "Health sentences, scored with standard and adapted VADER, with 95% ranges")
    _footnote(fig, "If a range crosses the 0 line, we cannot tell the two groups apart.")
    fig.subplots_adjust(top=0.78, bottom=0.27, left=0.2, right=0.97)
    fig.savefig(path, dpi=300)
    return fig
