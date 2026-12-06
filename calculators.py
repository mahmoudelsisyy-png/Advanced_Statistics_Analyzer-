import numpy as np
from scipy import stats

CONFIDENCE_LEVELS = [0.90, 0.95, 0.99]
SIGNIFICANCE_LEVELS = [0.10, 0.05, 0.01]

def _check_n(n):
    if int(n) != n or n < 2:
        raise ValueError("Sample size n must be an integer greater than or equal to 2.")
    return int(n)

def _check_cl(cl):
    if not 0 < cl < 1:
        raise ValueError("Confidence level must be between 0 and 1.")
    return float(cl)

def _check_alpha(alpha):
    if not 0 < alpha < 1:
        raise ValueError("Significance level α must be between 0 and 1.")
    return float(alpha)

def mean_ci(n, xbar, s, cl=0.95):
    n = _check_n(n); cl = _check_cl(cl)
    if s <= 0:
        raise ValueError("Sample standard deviation s must be greater than zero.")
    alpha = 1 - cl
    df = n - 1
    t_crit = stats.t.ppf(1 - alpha / 2, df)
    se = s / np.sqrt(n)
    me = t_crit * se
    low, high = xbar - me, xbar + me
    return {
        "parameter": "Mean (μ)", "n": n, "df": df, "xbar": float(xbar), "s": float(s),
        "confidence_level": cl, "alpha": alpha, "critical_value": t_crit,
        "standard_error": se, "margin_of_error": me,
        "lower_bound": low, "upper_bound": high,
        "formula": "x̄ ± t(1−α/2, n−1) × s/√n"
    }

def variance_ci(n, s2, cl=0.95):
    n = _check_n(n); cl = _check_cl(cl)
    if s2 <= 0:
        raise ValueError("Sample variance s² must be greater than zero.")
    alpha = 1 - cl
    df = n - 1
    chi_left = stats.chi2.ppf(alpha / 2, df)
    chi_right = stats.chi2.ppf(1 - alpha / 2, df)
    low = df * s2 / chi_right
    high = df * s2 / chi_left
    return {
        "parameter": "Variance (σ²)", "n": n, "df": df, "s2": float(s2),
        "confidence_level": cl, "alpha": alpha,
        "chi2_left": chi_left, "chi2_right": chi_right,
        "lower_bound": low, "upper_bound": high,
        "formula": "[(n−1)s²/χ²(1−α/2), (n−1)s²/χ²(α/2)]"
    }

def proportion_ci_wilson(n, x, cl=0.95):
    n = _check_n(n); cl = _check_cl(cl)
    if int(x) != x or not 0 <= x <= n:
        raise ValueError("Number of successes x must be an integer between 0 and n.")
    x = int(x)
    alpha = 1 - cl
    z = stats.norm.ppf(1 - alpha / 2)
    p_hat = x / n
    z2 = z*z
    denom = 1 + z2/n
    center = (p_hat + z2/(2*n))/denom
    margin = z*np.sqrt(p_hat*(1-p_hat)/n + z2/(4*n*n))/denom
    return {
        "parameter": "Proportion (p)", "n": n, "x": x, "p_hat": p_hat,
        "confidence_level": cl, "alpha": alpha, "critical_value": z,
        "lower_bound": max(0.0, center-margin), "upper_bound": min(1.0, center+margin),
        "formula": "Wilson score interval"
    }

def mean_ht_two_tailed(n, xbar, s, mu0, alpha=0.05):
    n = _check_n(n); alpha = _check_alpha(alpha)
    if s <= 0:
        raise ValueError("Sample standard deviation s must be greater than zero.")
    df = n - 1
    se = s / np.sqrt(n)
    t_stat = (xbar - mu0) / se
    p_val = 2 * stats.t.sf(abs(t_stat), df)
    crit = stats.t.ppf(1-alpha/2, df)
    return {
        "parameter": "Mean (μ)", "n": n, "df": df, "xbar": float(xbar), "s": float(s), "mu0": float(mu0),
        "alpha": alpha, "t_statistic": t_stat, "standard_error": se, "p_value": float(p_val),
        "decision": "Reject H₀" if p_val < alpha else "Fail to Reject H₀",
        "critical_lower": -crit, "critical_upper": crit,
        "formula": "t = (x̄ − μ₀)/(s/√n)"
    }

def variance_ht_two_tailed(n, s2, sigma02, alpha=0.05):
    n = _check_n(n); alpha = _check_alpha(alpha)
    if s2 <= 0 or sigma02 <= 0:
        raise ValueError("Sample and hypothesized variances must be greater than zero.")
    df = n - 1
    chi_stat = df*s2/sigma02
    p_val = min(1.0, 2*min(stats.chi2.cdf(chi_stat, df), stats.chi2.sf(chi_stat, df)))
    c1, c2 = stats.chi2.ppf(alpha/2, df), stats.chi2.ppf(1-alpha/2, df)
    return {
        "parameter": "Variance (σ²)", "n": n, "df": df, "s2": float(s2), "sigma02": float(sigma02),
        "alpha": alpha, "chi2_statistic": chi_stat, "p_value": float(p_val),
        "decision": "Reject H₀" if p_val < alpha else "Fail to Reject H₀",
        "critical_lower": c1, "critical_upper": c2,
        "formula": "χ² = (n−1)s²/σ₀²"
    }

def proportion_ht_two_tailed(n, x, p0, alpha=0.05):
    n = _check_n(n); alpha = _check_alpha(alpha)
    if int(x) != x or not 0 <= x <= n:
        raise ValueError("Number of successes x must be an integer between 0 and n.")
    if not 0 < p0 < 1:
        raise ValueError("Hypothesized proportion p₀ must be between 0 and 1, exclusive.")
    x = int(x)
    p_hat = x/n
    se0 = np.sqrt(p0*(1-p0)/n)
    z_stat = (p_hat-p0)/se0
    p_val = 2*stats.norm.sf(abs(z_stat))
    zcrit = stats.norm.ppf(1-alpha/2)
    assumptions_ok = (n*p0 >= 5) and (n*(1-p0) >= 5)
    return {
        "parameter": "Proportion (p)", "n": n, "x": x, "p_hat": p_hat, "p0": float(p0),
        "alpha": alpha, "z_statistic": z_stat, "standard_error": se0, "p_value": float(p_val),
        "decision": "Reject H₀" if p_val < alpha else "Fail to Reject H₀",
        "critical_lower": -zcrit, "critical_upper": zcrit,
        "assumptions_ok": assumptions_ok,
        "formula": "z = (p̂ − p₀)/√[p₀(1−p₀)/n]"
    }
