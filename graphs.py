import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

def _finish(fig):
    fig.tight_layout()
    return fig

def plot_mean_ci(n, xbar, low, high, cl):
    fig, ax = plt.subplots(figsize=(8, 2.8))
    ax.hlines(0, low, high, linewidth=8, color="#f4a340", alpha=.65, label=f"{cl:.0%} confidence interval")
    ax.plot(xbar, 0, "D", color="crimson", markersize=9, label="Sample mean")
    ax.axvline(low, color="navy", linestyle=":")
    ax.axvline(high, color="navy", linestyle=":")
    ax.set(yticks=[], xlabel="Population mean (μ)", title=f"{cl:.0%} Confidence Interval for Mean (n={n})")
    ax.legend()
    ax.grid(axis="x", alpha=.25)
    return _finish(fig)

def plot_variance_ci(n, s2, low, high, cl):
    fig, ax = plt.subplots(figsize=(8, 2.8))
    ax.hlines(0, low, high, linewidth=8, color="seagreen", alpha=.6, label=f"{cl:.0%} confidence interval")
    ax.plot(s2, 0, "D", color="crimson", markersize=9, label="Sample variance")
    ax.axvline(low, color="navy", linestyle=":")
    ax.axvline(high, color="navy", linestyle=":")
    ax.set(yticks=[], xlabel="Population variance (σ²)", title=f"{cl:.0%} Confidence Interval for Variance (n={n})")
    ax.legend()
    ax.grid(axis="x", alpha=.25)
    return _finish(fig)

def plot_proportion_ci(n, p_hat, low, high, cl):
    fig, ax = plt.subplots(figsize=(8, 2.8))
    ax.hlines(0, low, high, linewidth=8, color="mediumpurple", alpha=.65, label=f"{cl:.0%} Wilson interval")
    ax.plot(p_hat, 0, "D", color="crimson", markersize=9, label="Sample proportion")
    ax.axvline(low, color="navy", linestyle=":")
    ax.axvline(high, color="navy", linestyle=":")
    ax.set_xlim(0, 1)
    ax.set(yticks=[], xlabel="Population proportion (p)", title=f"{cl:.0%} Confidence Interval for Proportion (n={n})")
    ax.legend()
    ax.grid(axis="x", alpha=.25)
    return _finish(fig)

def _test_plot(dist, xvals, obs, crit_low, crit_high, title, xlabel, alpha, pval):
    fig, ax = plt.subplots(figsize=(8, 4))
    y = dist.pdf(xvals)
    ax.plot(xvals, y, color="black", linewidth=2, label="Null distribution")
    ax.fill_between(xvals, y, where=(xvals <= crit_low) | (xvals >= crit_high),
                    color="tomato", alpha=.3, label=f"Rejection regions (α={alpha:g})")
    ax.axvline(crit_low, color="gray", linestyle=":")
    ax.axvline(crit_high, color="gray", linestyle=":", label="Critical values")
    ax.axvline(obs, color="blue", linestyle="--", linewidth=2, label=f"Observed statistic = {obs:.3f}")
    ax.set(title=f"{title}\np-value = {pval:.5g}", xlabel=xlabel, ylabel="Density")
    ax.legend()
    ax.grid(alpha=.2)
    return _finish(fig)

def plot_mean_ht(t_stat, p_val, alpha, n):
    df = n-1
    crit = stats.t.ppf(1-alpha/2, df)
    extent = max(4.5, abs(t_stat)+1, crit+1)
    x = np.linspace(-extent, extent, 700)
    return _test_plot(stats.t(df), x, t_stat, -crit, crit,
                      f"Two-tailed t-test for Mean (df={df})", "t-statistic", alpha, p_val)

def plot_variance_ht(chi2_stat, p_val, alpha, n):
    df = n-1
    lo, hi = stats.chi2.ppf(alpha/2, df), stats.chi2.ppf(1-alpha/2, df)
    xmax = max(stats.chi2.ppf(.999, df), chi2_stat*1.15, hi*1.15)
    x = np.linspace(0, xmax, 700)
    return _test_plot(stats.chi2(df), x, chi2_stat, lo, hi,
                      f"Two-tailed Chi-square test for Variance (df={df})", "Chi-square statistic", alpha, p_val)

def plot_proportion_ht(z_stat, p_val, alpha):
    crit = stats.norm.ppf(1-alpha/2)
    extent = max(4.5, abs(z_stat)+1, crit+1)
    x = np.linspace(-extent, extent, 700)
    return _test_plot(stats.norm(), x, z_stat, -crit, crit,
                      "Two-tailed Z-test for Proportion", "Z-statistic", alpha, p_val)
