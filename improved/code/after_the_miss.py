"""Written by the second check, AFTER the miss of the frozen run was known. Which reading of the weights gives the printed results?
Step 1 is judged on the printed Table 3 of the OECD paper alone, step 2 on the 37 potentials by occupation in the authors' workbook alone.
The 9 and the 38 percent are never a judge. The 16 forms are in the two output files; about nine more were tried by hand and are named in the report.
Usage: python3 -I code/after_the_miss.py <inputs folder> <out folder>      A few seconds."""
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); g = {"__file__": os.path.join(here, "run_all.py")}
src = open(g["__file__"]).read(); assert src.endswith("\nmain()\n"); exec(compile(src[:-7], "run_all", "exec"), g)
import numpy as np, pandas as pd
from scipy.stats import norm
LINKS = dict(logit=(lambda e: 1 / (1 + np.exp(-e)), lambda e: np.exp(-e) / (1 + np.exp(-e)) ** 2), probit=(norm.cdf, norm.pdf))
# log of the weight of a line before it is divided by the worker's sum; m = predicted probability, e = linear index x_i b, y = printed probability
WEIGHTS = {"density of (probability - y)": lambda m, e, y: -.5 * (m - y) ** 2, "density of (linear index - y)": lambda m, e, y: -.5 * (e - y) ** 2,
           "no update, 1/J": lambda m, e, y: 0 * y, "inverse of the density": lambda m, e, y: .5 * (m - y) ** 2}


def em(X, xi, pairs, sw, link, rule, tol=1e-8):
    J = np.array([len(pairs[i]) for i in xi]); idx = np.repeat(np.arange(len(xi)), J); y = np.concatenate([pairs[i] for i in xi])
    F, f = LINKS[link]; k = np.abs(X).max(axis=0); Z = X / k; b = np.zeros(X.shape[1]); w = 1 / J[idx]
    for it in range(1, 501):
        t = np.bincount(idx, w * y)                       # the regressors are the same on all lines of a worker, so the weighted mean is enough
        for _ in range(200):
            e = Z @ b; m = np.clip(F(e), 1e-12, 1 - 1e-12); d = f(e); v = m * (1 - m)
            s = np.linalg.solve(Z.T @ (Z * (sw * d * d / v)[:, None]), Z.T @ (sw * d * (t - m) / v)); b = b + s
            if np.abs(s).max() < 1e-10: break
        else: sys.exit("STOP: the model did not converge")
        e = Z @ b; q = WEIGHTS[rule](F(e)[idx], e[idx], y); q = q - np.maximum.reduceat(q, np.r_[0, np.cumsum(J)[:-1]])[idx]
        q = np.exp(q); n = q / np.bincount(idx, q)[idx]; c = np.abs(n - w).max(); w = n
        if c < tol: return b / k, F(e), F, it
    sys.exit("STOP: the weights did not converge")


def main():
    d, fo, c, oecd, wb = g["load"](sys.argv[1]); out = sys.argv[2]; x = g["variables"](d); cc = x.dropna(); X, names = g["design"](cc)
    xi = cc.isco.astype(int).values; sw = cc.w.values; pairs = {i: k.p.values for i, k in c.merge(fo, on="soc").groupby("i2")}
    T = np.array(g["table3"](oecd)); near = lambda b: np.abs(b - T[:, 0]) <= np.maximum(T[:, 1], .0005); R, keep = [], {}
    for link in LINKS:
        for rule in WEIGHTS:
            b, yh, F, it = keep[link, rule] = em(X, xi, pairs, sw, link, rule)
            R.append(dict(link=link, weight_rule=rule, rounds=it, table3_mean_gap=np.abs(b - T[:, 0]).mean(), table3_within_one_se=int(near(b).sum()),
                          job_level=100 * (yh >= .7).mean(), mean=100 * yh.mean(), median=100 * np.median(yh)))
    R = pd.DataFrame(R).sort_values("table3_mean_gap"); R.to_csv(f"{out}/after_weights.tsv", sep="\t", index=False, float_format="%.3f"); print(R.round(3).to_string())
    best = tuple(R.iloc[0][["link", "weight_rule"]]); b, yh, F, _ = keep[best]
    w = pd.read_excel(wb, header=None).iloc[:, :3]; w = w[pd.to_numeric(w[0], errors="coerce").notna()]; w.index = w[0].astype(int); pot = w[1].astype(float)
    Q = []
    for sn, S in (("model sample, 2041", cc), ("all employed, each variable where it is answered", x)):
        lo = g["middle"](S); hi = lo.copy(); gr = S.groupby("isco")
        for v in g["GROUPS"]: hi[v] = gr[v].apply(lambda s: np.ceil(s.median()))
        D = pd.DataFrame(g["design"](S)[0], index=S.index, columns=names)
        for v in g["GROUPS"]:
            for z in g["GROUPS"][v]: D.loc[S[v].isna(), f"{v}{z}"] = np.nan
        dg = D.groupby(S.isco)
        for how, M in (("median, lower group at a tie", g["design"](lo)[0]), ("median, upper group at a tie", g["design"](hi)[0]), ("median of every dummy", dg.median().values), ("mean", dg.mean().values)):
            o = pd.Series(F(M @ b), index=lo.index.astype(int)); a = (o - pot).abs(); p = x.isco.map(o).dropna()
            Q.append(dict(sample=sn, typical_job=how, workbook_mean_gap=a.mean(), workbook_largest_gap=a.max(), workbook_within_005=int((a < .005).sum()), occupation_level=100 * (p >= .7).mean()))
    Q = pd.DataFrame(Q).sort_values("workbook_mean_gap"); Q.to_csv(f"{out}/after_medians.tsv", sep="\t", index=False, float_format="%.4f"); print(Q.round(4).to_string())
    h = pd.Series(yh >= .7, index=xi).groupby(level=0).agg(["sum", "size"]); s = pd.to_numeric(w[2], errors="coerce").dropna(); q = (s * h["size"]).dropna().round()
    L = [f"closest to Table 3: {best[0]}, {best[1]}; {near(b).sum()} of {len(b)} coefficients within one printed standard error, mean gap {np.abs(b-T[:,0]).mean():.4f}",
         f"job level {100*(yh>=.7).mean():.2f} percent (paper 9); mean {100*yh.mean():.1f} (paper 38), median {100*np.median(yh):.1f} (paper 35)",
         f"closest to the workbook: {Q.iloc[0]['sample']}, {Q.iloc[0].typical_job}; {Q.iloc[0].workbook_within_005} of 37 potentials within .005; occupation level {Q.iloc[0].occupation_level:.2f} percent (paper 38)",
         f"high-risk workers by occupation: same count in {(h['sum'][q.index]==q).sum()} of {len(q)} occupations, {h['sum'][q.index].sum()} against {q.sum():.0f}"]
    z = fo.assign(p=np.random.default_rng(394).permutation(fo.p.values)); b2, y2, _, _ = em(X, xi, {i: k.p.values for i, k in c.merge(z, on="soc").groupby("i2")}, sw, *best)
    L.append(f"test, probabilities shuffled: {near(b2).sum()} of {len(b2)} coefficients within one printed standard error, job level {100*(y2>=.7).mean():.2f} percent; must miss: {'PASSED' if near(b2).sum() < 30 and round(100*(y2>=.7).mean()) != 9 else 'FAILED'}")
    open(f"{out}/after_checks.txt", "w").write("\n".join(L) + "\n"); print("\n".join(L))


main()
