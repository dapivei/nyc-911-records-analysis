"""Building types and building characteristics: coverage, testing pages, rank and mean tests, logistic model."""
import numpy as np
import pandas as pd
import scikit_posthocs as sp
import statsmodels.api as sm
from scipy.stats import chi2_contingency, kruskal, mannwhitneyu, spearmanr, ttest_ind
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.outliers_influence import variance_inflation_factor
from statsmodels.stats.proportion import proportion_confint

from src.analysis.spatial import settings


# --- building types -------------------------------------------------------------------------------------------

def coverage_by_type(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Coverage per type with Wilson 95% intervals; chi-square type x testing (Unknown left out), Cramér's V."""
    cov = (df.groupby("building_type")
             .agg(buildings=("bin", "size"), tested=("has_testing", "sum"),
                  total_pages=("n_test_pages", "sum"), mean_pages=("n_test_pages", "mean")))
    lo, hi = proportion_confint(cov["tested"], cov["buildings"], method="wilson")
    cov = cov.assign(coverage=cov["tested"] / cov["buildings"], ci_low=lo, ci_high=hi).sort_values("coverage", ascending=False)
    known = df[df["building_type"] != "Unknown"]
    ct = pd.crosstab(known["building_type"], known["has_testing"])
    chi2, p, dof, expected = chi2_contingency(ct)
    tests = {"chi2": chi2, "dof": dof, "p": p, "min_expected": expected.min(),
             "cramers_v": np.sqrt(chi2 / (ct.to_numpy().sum() * (min(ct.shape) - 1))),
             "overall_rate": df["has_testing"].mean()}
    return cov, tests


def pages_by_type(df: pd.DataFrame) -> tuple[pd.DataFrame, dict, pd.DataFrame]:
    """Among tested buildings of known type: pages per type, Kruskal-Wallis (epsilon²), Dunn's tests (Holm)."""
    tested = df[(df["building_type"] != "Unknown") & df["has_testing"]]
    intensity = (tested.groupby("building_type")["n_test_pages"]
                       .agg(["count", "median", "mean", "std", "max"]).sort_values("mean", ascending=False))
    H, p = kruskal(*[g.to_numpy() for _, g in tested.groupby("building_type")["n_test_pages"]])
    dunn = sp.posthoc_dunn(tested, val_col="n_test_pages", group_col="building_type", p_adjust="holm")
    pairs = dunn.where(np.triu(np.ones(dunn.shape, bool), k=1)).stack()
    tests = {"H": H, "p": p, "epsilon2": H / (len(tested) - 1), "n": len(tested),
             "dunn_min_p": pairs.min(), "dunn_min_pair": " vs ".join(pairs.idxmin()),
             "dunn_pairs_below_05": int((pairs < 0.05).sum()), "dunn_pairs": len(pairs)}
    return intensity, tests, dunn


# --- building characteristics ------------------------------------------------------------------------------------

def characteristic_tests(df: pd.DataFrame) -> pd.DataFrame:
    """Tested vs not tested per characteristic: Mann-Whitney U (rank-biserial r), Welch t, Spearman with pages.

    Each family of 5 p-values is Holm-adjusted. r > 0: buildings with a testing page are larger / built later.
    """
    rows = []
    for c in settings.CHARACTERISTICS:
        d = df[[c, "has_testing", "n_test_pages"]].dropna()
        t, u = d.loc[d["has_testing"], c], d.loc[~d["has_testing"], c]
        mw = mannwhitneyu(t, u, alternative="two-sided")
        welch = ttest_ind(t, u, equal_var=False)
        rho, p_rho = spearmanr(d[c], d["n_test_pages"])
        rows.append({"characteristic": c, "n tested": len(t), "n not tested": len(u),
                     "median tested": t.median(), "median not tested": u.median(),
                     "rank-biserial r": 2 * mw.statistic / (len(t) * len(u)) - 1, "MW p": mw.pvalue,
                     "mean tested": t.mean(), "mean not tested": u.mean(), "Welch p": welch.pvalue,
                     "Spearman ρ (pages)": rho, "Spearman p": p_rho})
    out = pd.DataFrame(rows).set_index("characteristic")
    for col in ("MW p", "Welch p", "Spearman p"):
        out[col + " (Holm)"] = multipletests(out[col], method="holm")[1]
    return out


def characteristic_correlation(df: pd.DataFrame) -> pd.DataFrame:
    """Spearman correlations between characteristics (pairwise complete cases)."""
    return df[settings.CHARACTERISTICS].corr(method="spearman")


def logistic_model(df: pd.DataFrame):
    """Logit of has_testing on standardized log floor area, floors, year built (complete cases).

    Returns the fitted model and a table of odds ratios per 1 SD with 95% CI, p and variance inflation factors.
    """
    m = df[settings.MODEL_VARIABLES + ["has_testing"]].dropna().copy()
    m["log_building_area"] = np.log1p(m["building_area_sqft"])
    X = m[["log_building_area", "floors", "year_built"]]
    Xz = sm.add_constant((X - X.mean()) / X.std())
    vif = pd.Series([variance_inflation_factor(Xz.to_numpy(), i) for i in range(1, Xz.shape[1])],
                    index=X.columns, name="VIF")
    fit = sm.Logit(m["has_testing"].astype(int), Xz).fit(disp=False)
    ci = fit.conf_int()
    odds = pd.DataFrame({"odds ratio per 1 SD": np.exp(fit.params), "95% CI low": np.exp(ci[0]),
                         "95% CI high": np.exp(ci[1]), "p": fit.pvalues}).drop(index="const").join(vif)
    return fit, odds
