"""Diagnostic after the miss of the frozen run: which form of the model gives the printed Table 3? Judge: Table 3 only (mean absolute gap).
Usage: python3 -I code/diagnostics.py <inputs folder> <out folder>"""
import itertools, os, sys
here = os.path.dirname(os.path.abspath(__file__)); g = {"__file__": os.path.join(here, "run_all.py")}
src = open(g["__file__"]).read(); assert src.endswith("\nmain()\n"); exec(compile(src[:-7], "run_all", "exec"), g)
import numpy as np, pandas as pd
from scipy.stats import norm


def fit(X, y, w, link, b):
    for _ in range(200):
        e = X @ b
        if link == "logit": m = 1 / (1 + np.exp(-e)); dm = m * (1 - m)
        else: m = np.clip(norm.cdf(e), 1e-12, 1 - 1e-12); dm = norm.pdf(e)
        v = m * (1 - m); s = np.linalg.solve(X.T @ (X * (w * dm * dm / v)[:, None]), X.T @ (w * dm * (y - m) / v)); b = b + s
        if np.abs(s).max() < 1e-9: return b
    raise SystemExit("no convergence")


def em(X, xi, pairs, sw, link, scale, tol):
    J = np.array([len(pairs[i]) for i in xi]); idx = np.repeat(np.arange(len(xi)), J); y = np.concatenate([pairs[i] for i in xi])
    w = 1 / J[idx]; k = np.abs(X).max(axis=0); Z = X / k; b = np.zeros(X.shape[1]); F = norm.cdf if link == "probit" else (lambda e: 1 / (1 + np.exp(-e)))
    for it in range(1, 3001):
        b = fit(Z[idx], y, w * sw[idx], link, b); yh = F(Z @ b); e = -.5 * ((yh[idx] - y) * scale) ** 2
        e -= np.maximum.reduceat(e, np.r_[0, np.cumsum(J)[:-1]])[idx]; f = np.exp(e); v = f / np.bincount(idx, f)[idx]; c = np.abs(v - w).max(); w = v
        if c < tol: break
    return b / k, yh, F, it


d, fo, c, oecd, wb = g["load"](sys.argv[1]); x = g["variables"](d); cc = x.dropna(); X, names = g["design"](cc); xi = cc.isco.astype(int).values
m = c.merge(fo, on="soc"); D = {"rows": {i: k.p.values for i, k in m.groupby("i2")}, "unique": {i: k.p.values for i, k in m.drop_duplicates(["i2", "soc"]).groupby("i2")}}
T = np.array(g["table3"](oecd)); R = []; coef = {}
for link, sc, wt, du in itertools.product(("logit", "probit"), (1., 100.), ("survey", "none"), ("rows", "unique")):
    b, yh, F, it = em(X, xi, D[du], cc.w.values if wt == "survey" else np.ones(len(cc)), link, sc, 1e-8 if sc == 1 else 1e-5)
    mid = g["middle"](cc); occ = pd.Series(F(g["design"](mid)[0] @ b), index=mid.index); p = x.isco.map(occ).dropna(); hi = yh >= .7
    coef[link, sc, wt, du] = b; gap = np.abs(b - T[:, 0])
    R.append(dict(link=link, y_unit="fraction" if sc == 1 else "percent", weight=wt, duplicates=du, rounds=it, table3_same=int((gap <= .00051).sum()), table3_within_001=int((gap <= .0015).sum()), mean_gap=gap.mean(),
                  A=100 * hi.mean(), A_weighted=100 * np.average(hi, weights=cc.w), B=100 * (p >= .7).mean(), B_weighted=100 * np.average(p >= .7, weights=x.w[p.index])))
    print(R[-1], flush=True)
R = pd.DataFrame(R).sort_values("mean_gap"); R.to_csv(sys.argv[2] + "/diagnostic_table3.tsv", sep="\t", index=False, float_format="%.4f"); print(R.round(3).to_string())
