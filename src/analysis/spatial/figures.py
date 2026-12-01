"""Figures for the RQ2 spatial analysis (static PNG, matplotlib), written to settings.FIGURES.

The same seven plots as the original 03.1-03.4 notebooks, restyled like the network figures: warm off-white
surface, recessive axes, left-aligned titles that state the result, a caption under each figure. The maps keep
03.1's colour maps (YlOrRd for testing pages, YlGnBu for coverage); building types use group colours (commercial
= blues, residential = orange, mixed = green, other = gray); sizes keep 03.4's colours.

Each function takes tables computed elsewhere, writes one PNG and returns its path.
"""
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.patheffects as pe  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker as mticker  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import BoundaryNorm, ListedColormap, to_hex  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Circle, Patch, Rectangle  # noqa: E402

from src.analysis.spatial import settings, timing  # noqa: E402

SURFACE, INK, INK2, GRID, MUTED = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df", "#a9a8a2"
BLUE, ORANGE, GREEN = "#2a78d6", "#eb6834", "#1baf7a"
TESTED = BLUE
TYPE_COLOR = {"Office": "#1d5aa8", "Retail / Commercial": BLUE, "Hospitality": "#7aaeea",
              "Residential": ORANGE, "Mixed-use": GREEN, "Other": MUTED}
GROUP_COLOR = {"Commercial": BLUE, "Residential": ORANGE, "Mixed": GREEN, "Other": MUTED}
SIZE_COLOR = {"Large": BLUE, "Medium": MUTED, "Small": ORANGE}
LAND, CONTEXT = "#efeee9", "#d9d8d3"
MILE = 5280                                          # settings.CRS_FEET is in US feet
HALO = [pe.withStroke(linewidth=2.6, foreground="white")]
PCT = mticker.PercentFormatter(1.0, decimals=0)
NUM = mticker.FuncFormatter(lambda v, _: (f"{v / 1e6:g}M" if abs(v) >= 1e6 else
                                          f"{v / 1e3:g}k" if abs(v) >= 1e3 else f"{v:g}"))

plt.rcParams.update({
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
    "font.size": 9, "axes.titlesize": 9.5, "axes.labelsize": 9, "xtick.labelsize": 8, "ytick.labelsize": 8,
    "legend.fontsize": 8, "legend.title_fontsize": 8, "legend.frameon": False,
    "axes.edgecolor": GRID, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2, "text.color": INK,
    "axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left", "axes.titlecolor": INK,
    "axes.axisbelow": True, "xtick.major.size": 3, "ytick.major.size": 3,
    "xtick.major.width": 0.6, "ytick.major.width": 0.6, "axes.linewidth": 0.8,
    "figure.dpi": 110, "savefig.dpi": 200, "savefig.bbox": "tight", "savefig.pad_inches": 0.15,
})


# --- helpers ------------------------------------------------------------------------------------------------

def fmt_p(p: float) -> str:
    return "p < 0.001" if p < 0.001 else f"p = {p:.3f}"


def _style(ax, grid="y"):
    """Recessive axes: light spines, light grid on one axis."""
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID)
    ax.tick_params(colors=INK2, length=3, color=GRID)
    if grid:
        ax.grid(axis=grid, color=GRID, linewidth=0.6)


def _save(fig, name: str, title: str, caption: str | None = None):
    """Figure title top-left, caption bottom-left; write to settings.FIGURES and close."""
    fig.suptitle(title, x=0.01, ha="left", fontsize=12, color=INK)
    if caption:
        fig.text(0.01, -0.01, textwrap.fill(caption, int(fig.get_figwidth() * 17)), fontsize=7.5, color=INK2,
                 ha="left", va="top")
    settings.FIGURES.mkdir(parents=True, exist_ok=True)
    path = settings.FIGURES / name
    fig.savefig(path)
    plt.close(fig)
    return path


def _spread(values, min_gap):
    """Nudge label positions apart by at least min_gap, keeping their order."""
    order = np.argsort(values)
    out = np.array(values, dtype=float)
    for k in range(1, len(order)):
        a, b = order[k - 1], order[k]
        out[b] = max(out[b], out[a] + min_gap)
    return out


def _label_points(ax, xs, ys, texts, fontsize=7.5, step=1.5, iters=300):
    """Label each point; nudge overlapping labels apart vertically, with a thin leader when a label moved."""
    renderer = ax.figure.canvas.get_renderer()
    anns = [ax.annotate(t, (x, y), xytext=(6, 4), textcoords="offset points", fontsize=fontsize, color=INK,
                        path_effects=HALO) for x, y, t in zip(xs, ys, texts)]
    off = [[6.0, 4.0] for _ in anns]
    for _ in range(iters):
        boxes = [a.get_window_extent(renderer).expanded(1.04, 1.2) for a in anns]
        moved = False
        for i in range(len(anns)):
            for j in range(i + 1, len(anns)):
                if boxes[i].overlaps(boxes[j]):
                    up, dn = (i, j) if boxes[i].y0 >= boxes[j].y0 else (j, i)
                    off[up][1] += step
                    off[dn][1] -= step
                    moved = True
        for a, o in zip(anns, off):
            a.xyann = tuple(o)
        if not moved:
            break
    for a, o in zip(anns, off):
        if abs(o[1] - 4) > 6:
            ax.annotate("", a.xy, xytext=tuple(o), textcoords="offset points",
                        arrowprops=dict(arrowstyle="-", color=INK2, lw=0.5, shrinkA=0, shrinkB=2))


# --- fig 1: distribution over buildings (03.1) ------------------------------------------------------------------

def testing_pages_distribution(df: pd.DataFrame):
    """Fig 1: histogram of testing pages per building (all buildings, 30 equal-width bins)."""
    fig, ax = plt.subplots(figsize=(9.5, 4.6), layout="constrained")
    counts, edges, _ = ax.hist(df["n_test_pages"], bins=30, color=TESTED, edgecolor=SURFACE, linewidth=0.8)
    for c, lo, hi in zip(counts, edges[:-1], edges[1:]):
        if c > 0:   # print every bar's count: the tail bars are too short to read off the axis
            ax.text((lo + hi) / 2, c + counts.max() * 0.01, f"{int(c)}", ha="center", va="bottom", fontsize=7.5, color=INK2)
    n0 = int((~df["has_testing"]).sum())
    ax.text(0.98, 0.94, f"{n0} of {len(df)} buildings have no testing page\n"
            f"median {df['n_test_pages'].median():g} · mean {df['n_test_pages'].mean():.2f} · max {df['n_test_pages'].max()}",
            transform=ax.transAxes, ha="right", va="top", fontsize=8.5, color=INK2, linespacing=1.6)
    ax.set_xlim(0, edges[-1]); ax.set_ylim(0, counts.max() * 1.08)
    ax.set_xlabel("Testing-related pages naming the building"); ax.set_ylabel("Number of buildings")
    _style(ax, "y")
    return _save(fig, "rq2_fig1_testing_pages_distribution.png",
                 f"Testing pages are right-skewed: {n0 / len(df):.0%} of buildings have none; "
                 f"the most-named has {df['n_test_pages'].max()}",
                 f"n = {len(df)} BIN buildings in Lower Manhattan; 30 equal-width bins of {edges[1] - edges[0]:.1f} pages "
                 "(the first bar includes the buildings with 0). Number above each bar = buildings. A page naming "
                 "3 buildings counts once for each.")


# --- maps (03.1) ------------------------------------------------------------------------------------------------

def map_context(geo, research) -> dict:
    """Shared map layers: view window (03.1's 12% margins), gray blocks, land shape, landmark and WTC points."""
    import geopandas as gpd
    to_ft = lambda latlons: gpd.GeoSeries(gpd.points_from_xy([v[1] for v in latlons], [v[0] for v in latlons]),
                                          crs=4326).to_crs(settings.CRS_FEET)
    x0, y0, x1, y1 = research.total_bounds
    mx, my = 0.12 * (x1 - x0), 0.12 * (y1 - y0)
    view = (x0 - mx, x1 + mx, y0 - my, y1 + my)
    context = geo.cx[view[0]:view[1], view[2]:view[3]]
    grown = context.geometry.buffer(60)            # close the streets to get one land shape
    land = gpd.GeoSeries([(grown.union_all() if hasattr(grown, "union_all") else grown.unary_union).buffer(-30)],
                         crs=context.crs)
    return {"geo": geo, "research": research, "view": view, "context": context, "land": land,
            "landmarks": to_ft(list(settings.LANDMARKS.values())), "wtc": to_ft([settings.WTC_LATLON]).iloc[0]}


def _draw_base(ax, ctx):
    ctx["land"].plot(ax=ax, color=LAND, linewidth=0)
    ctx["context"].plot(ax=ax, color=CONTEXT, edgecolor="none")
    v = ctx["view"]
    ax.set_xlim(v[0], v[1]); ax.set_ylim(v[2], v[3])
    ax.set_aspect("equal"); ax.set_axis_off()


def _draw_wtc(ax, ctx, rings=(0.25, 0.5, 1.0)):
    """WTC block outline, dashed distance rings, label."""
    hit = ctx["context"][ctx["context"]["tax_block"] == settings.WTC_BLOCK]
    if len(hit):
        hit.boundary.plot(ax=ax, color=INK, linewidth=1.6, zorder=5)
    w, names = ctx["wtc"], {0.25: "¼ mi", 0.5: "½ mi", 1.0: "1 mi"}
    for r in rings:
        ax.add_patch(Circle((w.x, w.y), r * MILE, fill=False, ls=(0, (4, 3)), lw=0.8, color=INK2, zorder=4))
        ax.text(w.x, w.y + r * MILE, names.get(r, f"{r:g} mi"), ha="center", va="center", fontsize=7.5,
                color=INK2, path_effects=HALO, zorder=6, clip_on=True)
    ax.text(w.x, w.y, "WTC\nsite", ha="center", va="center", fontsize=8, fontweight="bold", color=INK,
            path_effects=HALO, zorder=6, linespacing=0.95)


def _draw_orientation(ax, ctx):
    """Landmark names, a 1/4-mile scale bar and a north arrow."""
    v = ctx["view"]
    for name, pt in zip(settings.LANDMARKS, ctx["landmarks"]):
        if v[0] < pt.x < v[1] and v[2] < pt.y < v[3]:
            ax.text(pt.x, pt.y, name, fontsize=8, color=INK2, style="italic", ha="center", va="center",
                    path_effects=HALO, zorder=6)
    w, h = v[1] - v[0], v[3] - v[2]
    sx, sy = v[0] + 0.04 * w, v[2] + 0.035 * h
    ax.plot([sx, sx + MILE / 4], [sy, sy], color=INK, lw=2.2, solid_capstyle="butt", zorder=6)
    ax.text(sx + MILE / 8, sy + 0.012 * h, "¼ mile (400 m)", ha="center", va="bottom", fontsize=8, color=INK,
            path_effects=HALO, zorder=6)
    ax.annotate("N", xy=(0.965, 0.985), xytext=(0.965, 0.915), xycoords="axes fraction", ha="center", va="center",
                fontsize=9, fontweight="bold", color=INK, arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.2))


def _draw_locator(ax, ctx, accent):
    v = ctx["view"]
    ctx["geo"].plot(ax=ax, color=CONTEXT, edgecolor="none")
    ctx["research"].plot(ax=ax, color=accent, edgecolor="none")
    ax.add_patch(Rectangle((v[0], v[2]), v[1] - v[0], v[3] - v[2], fill=False, color=INK, lw=1))
    ax.set_aspect("equal"); ax.set_axis_off()
    ax.set_title("Study area in Manhattan", fontsize=8.5, color=INK2)


def _class_colorbar(cax, colors, labels, counts, title):
    cmap, norm = ListedColormap(colors), BoundaryNorm(np.arange(len(colors) + 1), len(colors))
    cb = plt.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), cax=cax, orientation="horizontal")
    cb.set_ticks(np.arange(len(colors)) + 0.5)
    cb.set_ticklabels([f"{lab}\n({k})" for lab, k in zip(labels, counts)])
    cb.outline.set_visible(False)
    cax.tick_params(length=0, labelsize=7.5, colors=INK2)
    cax.set_title(title, fontsize=8.5, color=INK, loc="left")


def map_testing_pages(ctx: dict, blocks: pd.DataFrame, n_buildings: int):
    """Fig 2: testing-page associations per tax block (classed YlOrRd), WTC rings, locator, top-10 ranking."""
    research = ctx["research"].copy()
    colors = [to_hex(c) for c in plt.get_cmap("YlOrRd")(np.linspace(0.04, 0.95, len(settings.COUNT_LABELS)))]
    color_of = dict(zip(settings.COUNT_LABELS, colors))
    research["count_class"] = pd.cut(research["test_pages"], settings.COUNT_BINS, right=False,
                                     labels=settings.COUNT_LABELS).astype(str)
    vmax = research["test_pages"].max()
    top = research.nlargest(settings.TOP_RANKED, "test_pages").reset_index(drop=True)

    fig = plt.figure(figsize=(14, 9.6), layout="constrained")
    gs = fig.add_gridspec(3, 2, width_ratios=[2.2, 1], height_ratios=[1.3, 0.17, 1.9])
    ax, ax_loc, cax, ax_bar = (fig.add_subplot(gs[:, 0]), fig.add_subplot(gs[0, 1]),
                               fig.add_subplot(gs[1, 1]), fig.add_subplot(gs[2, 1]))
    _draw_base(ax, ctx)
    research.plot(ax=ax, color=research["count_class"].map(color_of).tolist(), edgecolor="white", linewidth=0.5)
    _draw_wtc(ax, ctx)
    for i, r in top.iterrows():                      # rank numbers, matching the side panel
        pt = r.geometry.representative_point()
        ax.text(pt.x, pt.y, str(i + 1), ha="center", va="center", fontsize=8.5, fontweight="bold", color=INK,
                path_effects=HALO, zorder=7)
    _draw_orientation(ax, ctx)
    ax.legend(handles=[Patch(facecolor=CONTEXT, label="no study building")], loc="upper left", bbox_to_anchor=(0, 0))
    _draw_locator(ax_loc, ctx, colors[-2])
    _class_colorbar(cax, colors, settings.COUNT_LABELS,
                    [int((research["count_class"] == lab).sum()) for lab in settings.COUNT_LABELS],
                    "Testing-page associations per block (number of blocks)")
    y = np.arange(len(top))[::-1]
    ax_bar.barh(y, top["test_pages"], height=0.68, color=top["count_class"].map(color_of), edgecolor=INK2, linewidth=0.3)
    for yi, r in zip(y, top.itertuples()):
        ax_bar.text(r.test_pages + vmax * 0.015, yi, f"{int(r.test_pages)}", va="center", fontsize=8, color=INK)
    ax_bar.set_yticks(y, [f"{i + 1}.  {r.tax_block}  ({r.n_buildings} bldg)" for i, r in enumerate(top.itertuples())])
    ax_bar.tick_params(axis="y", length=0)
    ax_bar.set_xlim(0, vmax * 1.15); ax_bar.xaxis.set_major_formatter(NUM)
    ax_bar.set_xlabel("Testing-page associations")
    share = top["test_pages"].sum() / blocks["test_pages"].sum()
    ax_bar.set_title(f"Top {settings.TOP_RANKED} blocks (numbered on the map) hold {share:.0%} of all associations")
    _style(ax_bar, "x")
    top5 = blocks["test_pages"].nlargest(5).sum() / blocks["test_pages"].sum()
    return _save(fig, "rq2_fig2_map_testing_pages.png",
                 f"Spatial distribution of testing-related page associations: {top5:.0%} fall in 5 of {len(blocks)} blocks",
                 f"{len(blocks)} tax blocks containing ≥ 1 of the {n_buildings} study buildings (BIN → BBL via NYC building "
                 "footprints). Colour = testing-page associations summed over the block's study buildings, in classes "
                 "(a page naming 3 buildings counts 3 times). Dashed rings: ¼, ½ and 1 mile from the 9/11 Memorial. "
                 "Gray: Manhattan blocks with no study building.")


def map_coverage(ctx: dict, blocks: pd.DataFrame, dist_tab: pd.DataFrame, dist_tests: dict, overall_rate: float):
    """Fig 3: coverage per tax block (classed YlGnBu), small blocks hatched, WTC rings, coverage by distance."""
    research = ctx["research"].copy()
    colors = [to_hex(c) for c in plt.get_cmap("YlGnBu")(np.linspace(0.06, 0.92, len(settings.COVERAGE_LABELS)))]
    color_of = dict(zip(settings.COVERAGE_LABELS, colors))
    research["cov_class"] = pd.cut(research["coverage"], settings.COVERAGE_BINS,
                                   labels=settings.COVERAGE_LABELS).astype(str)
    few = research[research["n_buildings"] < settings.MIN_BLOCK_BUILDINGS]

    fig = plt.figure(figsize=(14, 9.6), layout="constrained")
    gs = fig.add_gridspec(3, 2, width_ratios=[2.2, 1], height_ratios=[0.17, 1.9, 0.45])
    ax, cax, ax_d, ax_leg = (fig.add_subplot(gs[:, 0]), fig.add_subplot(gs[0, 1]),
                             fig.add_subplot(gs[1, 1]), fig.add_subplot(gs[2, 1]))
    _draw_base(ax, ctx)
    research.plot(ax=ax, color=research["cov_class"].map(color_of).tolist(), edgecolor="white", linewidth=0.5)
    few.plot(ax=ax, facecolor="none", edgecolor=INK2, hatch="/////", linewidth=0, zorder=3)
    _draw_wtc(ax, ctx)
    _draw_orientation(ax, ctx)
    _class_colorbar(cax, colors, settings.COVERAGE_LABELS,
                    [int((research["cov_class"] == lab).sum()) for lab in settings.COVERAGE_LABELS],
                    "Share of the block's study buildings with a testing page (number of blocks)")
    cmap = plt.get_cmap("YlGnBu")
    xd = np.arange(len(dist_tab))
    ax_d.bar(xd, dist_tab["coverage"], width=0.62, color=[cmap(0.06 + 0.86 * v) for v in dist_tab["coverage"]],
             edgecolor=INK2, linewidth=0.3)
    ax_d.errorbar(xd, dist_tab["coverage"], yerr=[dist_tab["coverage"] - dist_tab["ci_low"],
                                                  dist_tab["ci_high"] - dist_tab["coverage"]],
                  fmt="none", ecolor=INK2, elinewidth=1, capsize=3)
    for xi, r in zip(xd, dist_tab.itertuples()):
        ax_d.text(xi, r.ci_high + 0.02, f"{r.coverage:.0%}", ha="center", va="bottom", fontsize=8.5, color=INK)
    ax_d.axhline(overall_rate, color=INK2, lw=0.9, ls=(0, (3, 3)), zorder=0)
    ax_d.text(1.01, overall_rate, f"all\n{overall_rate:.0%}", transform=ax_d.get_yaxis_transform(), ha="left",
              va="center", fontsize=7.5, color=INK2)
    ax_d.set_xticks(xd, [f"{b}\nn = {int(n)}" for b, n in dist_tab["buildings"].items()])
    ax_d.tick_params(axis="x", length=0)
    ax_d.set_ylim(0, max(0.6, dist_tab["ci_high"].max() + 0.12)); ax_d.yaxis.set_major_formatter(PCT)
    ax_d.set_ylabel("Buildings with a testing page")
    ax_d.set_xlabel("Distance from the WTC site (rings on the map)")
    ax_d.set_title(f"Coverage by distance from the WTC site\nχ² {fmt_p(dist_tests['p'])}")
    _style(ax_d, "y")
    ax_leg.set_axis_off()
    ax_leg.legend(handles=[Patch(facecolor="white", edgecolor=INK2, hatch="/////", linewidth=0.4,
                                 label=f"< {settings.MIN_BLOCK_BUILDINGS} study buildings: rate unstable ({len(few)} blocks)"),
                           Patch(facecolor=CONTEXT, label="no study building"),
                           Line2D([], [], color=INK2, ls=(0, (4, 3)), lw=0.8, label="¼, ½ and 1 mile from the WTC site")],
                  loc="upper left", handlelength=2)
    return _save(fig, "rq2_fig3_map_coverage.png",
                 f"Sample testing coverage by tax block (median block {blocks['coverage'].median():.0%})",
                 "Coverage = share of the block's study buildings named on ≥ 1 testing page, in classes. Blocks with 1–2 "
                 "study buildings can only be 0, 50 or 100% and are hatched. Right: coverage of all study buildings by "
                 "distance from the 9/11 Memorial (whiskers = 95% Wilson interval; dashed line = all buildings).")


# --- fig 4: block volume vs coverage (03.1) -----------------------------------------------------------------------

def block_volume_vs_coverage(blocks: pd.DataFrame, rho_table: pd.DataFrame):
    """Fig 4: the top blocks by testing-page associations, coverage against associations (log x)."""
    top = blocks.nlargest(settings.TOP_BLOCKS, "test_pages")
    rho, p = rho_table.iloc[0][["spearman_rho", "p"]]
    size = lambda n: 30 + np.asarray(n) * 8            # 03.1's marker sizes
    fig, ax = plt.subplots(figsize=(10, 6), layout="constrained")
    ax.scatter(top["test_pages"], top["coverage"], s=size(top["n_buildings"]),
               color=BLUE, alpha=0.6, edgecolor="white", linewidth=0.8, zorder=3)
    ax.set_xscale("log")
    lo, hi = top["test_pages"].min(), top["test_pages"].max()
    ax.set_xticks([t for t in (10, 20, 50, 100, 200, 500, 1000, 2000) if lo * 0.7 <= t <= hi * 1.5])
    ax.xaxis.set_major_formatter(NUM); ax.xaxis.set_minor_formatter(mticker.NullFormatter())
    ax.set_xlim(lo * 0.75, hi * 1.6)
    ax.set_ylim(-0.06, 1.1); ax.yaxis.set_major_formatter(PCT)
    _label_points(ax, top["test_pages"], top["coverage"], top["tax_block"])
    ax.legend(handles=[Line2D([], [], marker="o", ls="", color=BLUE, alpha=0.6, markeredgecolor="white",
                              markersize=np.sqrt(size(n)), label=f"{n} building{'s' if n > 1 else ''}") for n in (1, 10, 30)],
              title="Buildings in block", loc="upper left", bbox_to_anchor=(1.01, 1), labelspacing=1.2, borderpad=0.8)
    ax.text(0.99, 0.02, f"Spearman ρ = {rho:.2f}, {fmt_p(p)} (these {len(top)} blocks)", transform=ax.transAxes,
            ha="right", va="bottom", fontsize=8, color=INK2)
    ax.set_xlabel("Testing-related page associations (log scale)"); ax.set_ylabel("Sample testing coverage rate")
    _style(ax, "both")
    verdict = "are not clearly related" if p >= 0.05 else ("rise together" if rho > 0 else "move in opposite directions")
    return _save(fig, "rq2_fig4_block_volume_vs_coverage.png",
                 f"Across the {len(top)} blocks with most testing pages, volume and coverage {verdict}",
                 "Each circle is a tax block, labelled by block number; area ∝ number of study buildings in the block. "
                 "Coverage = share of the block's study buildings named on ≥ 1 testing page.")


# --- fig 5: coverage by building type (03.2) ----------------------------------------------------------------------

def coverage_by_type(cov: pd.DataFrame, tests: dict, n_unknown: int):
    """Fig 5: coverage per building type with Wilson 95% whiskers (Unknown left out)."""
    d = cov.drop(index="Unknown", errors="ignore").sort_values("coverage", ascending=False)
    fig, ax = plt.subplots(figsize=(9.5, 4.8), layout="constrained")
    x = np.arange(len(d))
    ax.bar(x, d["coverage"], width=0.62, color=[TYPE_COLOR[t] for t in d.index])
    ax.errorbar(x, d["coverage"], yerr=[d["coverage"] - d["ci_low"], d["ci_high"] - d["coverage"]],
                fmt="none", ecolor=INK2, elinewidth=1, capsize=3)
    for xi, r in zip(x, d.itertuples()):
        ax.text(xi, r.ci_high + 0.015, f"{r.coverage:.0%}", ha="center", va="bottom", fontsize=8.5, color=INK)
    rate = tests["overall_rate"]
    ax.axhline(rate, color=INK2, lw=0.9, ls=(0, (3, 3)), zorder=0)
    ax.text(1.005, rate, f"all buildings\n{rate:.0%}", transform=ax.get_yaxis_transform(),
            ha="left", va="center", fontsize=8, color=INK2)
    ax.set_xticks(x, [f"{t}\nn = {int(n)}" for t, n in d["buildings"].items()])
    ax.tick_params(axis="x", length=0)
    ax.set_ylim(0, max(0.6, d["ci_high"].max() + 0.1)); ax.yaxis.set_major_formatter(PCT)
    ax.set_ylabel("Buildings with testing records")
    ax.set_title(f"χ² = {tests['chi2']:.2f}, df = {tests['dof']}, {fmt_p(tests['p'])}; "
                 f"Cramér's V = {tests['cramers_v']:.2f}", color=INK2)
    _style(ax, "y")
    return _save(fig, "rq2_fig5_coverage_by_type.png",
                 "Testing coverage is similar across building types" if tests["p"] >= 0.05 else
                 "Testing coverage differs by building type",
                 f"Share of each type's buildings named on ≥ 1 testing page; whiskers = 95% Wilson interval. Types from "
                 f"PLUTO class codes; {n_unknown} buildings without a code are left out. Dashed line = all buildings.")


# --- fig 6: correlation between characteristics (03.3) ---------------------------------------------------------------

def characteristic_correlation(corr: pd.DataFrame):
    """Fig 6: lower triangle of the Spearman correlation matrix, values printed."""
    names = [settings.CHARACTERISTIC_LABELS[c] for c in corr.columns]
    low = corr.iloc[1:, :-1]                         # each pair once: below the diagonal
    mask = np.triu(np.ones(low.shape, bool), k=1)
    fig, ax = plt.subplots(figsize=(7, 5.2), layout="constrained")
    im = ax.imshow(np.ma.array(low.to_numpy(), mask=mask), cmap="RdBu_r", vmin=-1, vmax=1)
    for i in range(low.shape[0]):
        for j in range(i + 1):
            v = low.iat[i, j]
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=9, color="white" if abs(v) > 0.6 else INK)
    ax.set_xticks(range(low.shape[1]), names[:-1], rotation=30, ha="right")
    ax.set_yticks(range(low.shape[0]), names[1:])
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    cb = fig.colorbar(im, ax=ax, shrink=0.8, ticks=[-1, -0.5, 0, 0.5, 1])
    cb.outline.set_visible(False); cb.set_label("Spearman correlation", color=INK2)
    rho = corr.loc["building_area_sqft", "floors"]
    strength = "strongly" if abs(rho) >= 0.6 else "moderately" if abs(rho) >= 0.3 else "weakly"
    return _save(fig, "rq2_fig6_characteristics_correlation.png",
                 f"Building size measures are {strength} correlated (floor area–floors ρ = {rho:.2f})",
                 "Spearman rank correlations between PLUTO characteristics, pairwise complete cases. This is why the "
                 "logistic regression keeps only floor area, floors and year built.")


# --- fig 7: timing (03.4) ----------------------------------------------------------------------------------------

def testing_timing(df: pd.DataFrame, tests: pd.DataFrame):
    """Fig 7: share of buildings with a first lab report by month, by building group and by size third."""
    d_type = df[df["type_group"].isin(settings.TIMING_GROUPS)]
    d_size = df.dropna(subset=["size"])
    p_type = tests.loc["Commercial vs Residential"].iloc[0]
    p_size = tests.loc["Large vs Small"].iloc[0]
    panels = [(d_type, "type_group", settings.TIMING_GROUPS, GROUP_COLOR,
               f"By building group: commercial vs residential, log-rank {fmt_p(p_type)}"),
              (d_size, "size", ["Large", "Medium", "Small"], SIZE_COLOR,
               f"By floor area (thirds): large vs small, log-rank {fmt_p(p_size)}")]
    curves = {by: timing.cumulative_share(d, by, "first_lab") for d, by, *_ in panels}
    ymax = max(curves[by][groups].to_numpy().max() for _, by, groups, *_ in panels)
    start, end = timing.START, timing.END
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.8), sharey=True, layout="constrained")
    for ax, (d, by, groups, colors, title) in zip(axes, panels):
        c = curves[by]
        x = mdates.date2num(c.index.to_pydatetime())
        for g in groups:
            ax.step(x, c[g], where="post", color=colors[g], lw=2.2)
        finals = [c[g].iloc[-1] for g in groups]
        for g, y, fv in zip(groups, _spread(finals, 0.055 * ymax), finals):
            n = int((d[by] == g).sum())
            ax.text(mdates.date2num(end + pd.Timedelta(days=15)), y, f"{g}  {fv:.0f}%  (n = {n})", va="center",
                    fontsize=8.5, color=colors[g] if colors[g] != MUTED else INK2, fontweight="bold")
        ax.set_xlim(mdates.date2num(start - pd.Timedelta(days=10)), mdates.date2num(end + pd.Timedelta(days=210)))
        ticks = pd.date_range("2001-10-01", end, freq="QS-JAN").union([pd.Timestamp("2001-10-01")])
        ax.set_xticks(mdates.date2num(ticks.to_pydatetime()))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b\n%Y"))
        ax.yaxis.set_major_formatter(mticker.PercentFormatter(100, decimals=0))
        ax.set_title(title)
        _style(ax, "y")
    axes[0].set_ylim(0, ymax * 1.12 + 1)
    axes[0].set_ylabel("Buildings with a lab or sampling report")
    return _save(fig, "rq2_fig7_testing_timing.png", "How quickly buildings got a first lab or sampling report after 9/11",
                 f"Each building counts from the document date of its first lab or sampling report naming it (main "
                 f"measure), {start:%d %b %Y} – {end:%d %b %Y}; buildings without one stay in the denominator. End labels: "
                 "share by the end of the window. Log-rank p compares the two named groups over the whole period (not "
                 "within paperwork thirds; see the table).")
