"""Regression with robust errors, partial pooling and the Holm correction."""
from __future__ import annotations

import itertools
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import linalg, stats
from threadpoolctl import threadpool_limits

from .config import Z95


def design(frame: pd.DataFrame, numeric: list[str], categorical: list[str]) -> pd.DataFrame:
    parts = [pd.Series(1.0, index=frame.index, name="const"), frame[numeric].astype(float)]
    parts += [pd.get_dummies(frame[c].astype(str), prefix=c, drop_first=True, dtype=float) for c in categorical]
    return pd.concat(parts, axis=1)


def percent(log_gap):
    """Log difference to percentage difference."""
    return np.exp(log_gap) - 1


def ols(frame: pd.DataFrame, numeric: list[str], categorical: list[str], cluster: str | None = None, weights: str | None = None):
    x, y = design(frame, numeric, categorical), frame["log_pay"].to_numpy()
    if cluster:
        return sm.OLS(y, x).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(frame[cluster])[0]})
    if weights:
        root = np.sqrt(frame[weights].to_numpy(float))
        x, y = x.mul(root, axis=0), y * root
    # Someone alone in a category has leverage 1, which makes HC3 divide by zero. Dropping that row
    # does not change the coefficients.
    while True:
        q, _ = np.linalg.qr(x.to_numpy())
        keep = (q ** 2).sum(axis=1) < 1 - 1e-8
        if keep.all():
            # Dropping rows can empty a reference level, so that the other levels add up to the constant.
            repeated = [c for c, d in zip(x.columns, np.abs(np.diag(np.linalg.qr(x.to_numpy())[1]))) if d < 1e-8]
            x = x.drop(columns=repeated)
            return sm.OLS(y, x).fit(cov_type="HC3")
        x, y = x[keep], y[keep]
        x = x.loc[:, (x != 0).any()]


def median_regression(frame: pd.DataFrame, numeric: list[str], categorical: list[str]):
    """The same model for the median instead of the average, so extreme pay has little influence."""
    return sm.QuantReg(frame["log_pay"].to_numpy(), design(frame, numeric, categorical)).fit(q=0.5, max_iter=5000)


def tidy(fit, skills: list[str]) -> pd.DataFrame:
    log_gap, se = fit.params[skills], fit.bse[skills]
    return pd.DataFrame({
        "skill_id": skills, "log_gap": log_gap.to_numpy(), "se": se.to_numpy(),
        "gap": percent(log_gap).to_numpy(), "low": percent(log_gap - Z95 * se).to_numpy(),
        "high": percent(log_gap + Z95 * se).to_numpy(), "p": 2 * stats.norm.sf(np.abs(log_gap / se)).astype(float),
    })


def holm(p: pd.Series) -> pd.Series:
    """Holm correction: controls the chance of even one false finding across all skills tested."""
    order = np.argsort(p.to_numpy())
    m, adjusted, running = len(p), np.empty(len(p)), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (m - rank) * p.iloc[i]))
        adjusted[i] = running
    return pd.Series(adjusted, index=p.index)


class PooledSlopes:
    """Skill gaps that differ by group, with partial pooling.

    log pay = controls + sum over skills of skill * (overall gap + group deviations) + noise

    Each deviation (for example "SQL in Poland") is assumed to come from a normal distribution
    centred on zero whose spread is estimated from the data (one spread per grouping, shared by all
    skills). Groups with few people are pulled towards the overall gap; large groups keep their own
    estimate. The spreads are averaged over a grid, weighted by restricted likelihood, so their
    uncertainty is included in the intervals.

    noise: relative size of the unexplained pay differences for each row. Rows from groups where pay
    varies more count for less.
    """

    GRID = (0.0, 0.02, 0.04, 0.06, 0.09, 0.14)

    def __init__(self, frame, skills, groupings, numeric, categorical, noise=None, prior_scale=0.10):
        self.skills, self.groupings = skills, groupings
        x = design(frame, numeric, categorical)
        fixed = np.column_stack([frame[skills].to_numpy(float), x.to_numpy(float)])
        columns, self.index, which = [], {}, []
        for g, name in enumerate(groupings):
            for level in sorted(frame[name].unique()):
                inside = (frame[name] == level).to_numpy(float)
                for skill in skills:
                    self.index[(name, level, skill)] = len(columns)
                    columns.append(frame[skill].to_numpy(float) * inside)
                    which.append(g)
        random = np.column_stack(columns)
        which = np.array(which)
        y = frame["log_pay"].to_numpy(float)
        n, p, q = len(y), fixed.shape[1], random.shape[1]
        w = np.column_stack([fixed, random])
        if noise is not None:
            scale = 1 / np.asarray(noise, float)
            w, y = w * scale[:, None], y * scale
        cross, wy, yy = w.T @ w, w.T @ y, y @ y
        self.p = p
        self.shares = {name: frame[name].value_counts(normalize=True) for name in groupings}
        diagonal = np.arange(p, p + q)

        def solve(taus, sigma2):
            scale = np.concatenate([np.ones(p), np.maximum(np.array(taus)[which], 1e-6)])
            a = cross * np.outer(scale, scale) / sigma2
            a[diagonal, diagonal] += 1.0
            lower = linalg.cholesky(a, lower=True, overwrite_a=True, check_finite=False)
            half = linalg.solve_triangular(lower, scale * wy / sigma2, lower=True, check_finite=False)
            quad = yy / sigma2 - half @ half
            log_reml = -0.5 * (n * np.log(sigma2) + 2 * np.log(np.diag(lower)).sum() + quad)
            return scale, lower, half, quad, log_reml

        def explore(taus):
            """Restricted log-likelihood at these spreads, with the noise variance profiled out."""
            sigma2 = start
            for _ in range(2):
                sigma2 *= solve(taus, sigma2)[3] / (n - p)
            return sigma2, solve(taus, sigma2)[4] - 0.5 * sum((t / prior_scale) ** 2 for t in taus)

        start = 0.2
        for _ in range(4):
            start *= solve((0.04,) * len(groupings), start)[3] / (n - p)
        grid = list(itertools.product(self.GRID, repeat=len(groupings)))
        with threadpool_limits(1), ThreadPoolExecutor() as pool:
            explored = list(pool.map(explore, grid))
        logs = np.array([log for _, log in explored])
        weight = np.exp(logs - logs.max())
        weight /= weight.sum()
        self.grid = pd.DataFrame(grid, columns=groupings).assign(weight=weight)
        self.tau = {g: float((self.grid[g] * weight).sum()) for g in groupings}
        self._fits = []
        for taus, (sigma2, _), share in zip(grid, explored, weight):
            if share > 0.005:
                scale, lower, half, _, _ = solve(taus, sigma2)
                theta = linalg.solve_triangular(lower.T, half, lower=False, check_finite=False)
                self._fits.append((share, (theta, scale, lower)))

    def combinations(self, requests: list[tuple[str, dict]]) -> tuple[np.ndarray, np.ndarray]:
        """Log gaps and standard errors for many (skill, {grouping: level}) requests at once.

        A grouping that is not named is averaged over its share in the sample.
        """
        contrast = np.zeros((self.p + len(self.index), len(requests)))
        for j, (skill, levels) in enumerate(requests):
            contrast[self.skills.index(skill), j] = 1.0
            for name in self.groupings:
                wanted = {levels[name]: 1.0} if name in levels else self.shares[name].to_dict()
                for level, share in wanted.items():
                    contrast[self.p + self.index[(name, level, skill)], j] += share
        weights = np.array([w for w, _ in self._fits])
        weights /= weights.sum()
        means, variances = [], []
        for _, (theta, scale, lower) in self._fits:
            c = contrast * scale[:, None]
            half = linalg.solve_triangular(lower, c, lower=True, check_finite=False)
            means.append(theta @ c)
            variances.append((half ** 2).sum(axis=0))
        means, variances = np.array(means), np.array(variances)
        mean = weights @ means
        return mean, np.sqrt(weights @ (variances + (means - mean) ** 2))
