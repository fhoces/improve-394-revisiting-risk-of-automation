"""Rebuild of the job-level and occupation-level automation risk of US workers (Arntz, Gregory, Zierahn 2017).
Usage: python3 -I code/run_all.py <inputs folder> [<out folder>]      Needs numpy, pandas, openpyxl, PyMuPDF.
The choices, their reasons and places in the papers are in log/frozen.txt and out/choices.tsv."""
import os, re, sys
for k in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"): os.environ[k] = "1"
import numpy as np, pandas as pd, fitz

FILES = dict(piaac="prgusap1_2012.csv", fo="frey_osborne_2013.pdf", cw="isco_soc_crosswalk.xlsx", cw2="ibs_soc10_isco08.dta",
             oecd="oecd_wp189.pdf", workbook="Results_EL_occupations.xlsx")
CUT = 0.70
TASKS = ("F_Q02A F_Q02B F_Q02C F_Q02D F_Q02E F_Q03A F_Q03B F_Q03C F_Q04A F_Q04B F_Q05A F_Q05B F_Q06B F_Q06C G_Q01A G_Q01D "
         "G_Q01E G_Q01F G_Q02B G_Q02D G_Q03C G_Q03H G_Q05C G_Q05G G_Q05H").split()
OTHER = "G_Q01B G_Q01C G_Q01G G_Q01H G_Q02A G_Q02C G_Q03B G_Q03D G_Q03F G_Q03G G_Q05A G_Q05D G_Q05E G_Q05F".split()
SCALE = {1: 0.0, 2: 1 / 30, 3: 1 / 7, 4: 4 / 7, 5: 1.0}
GROUPS = dict(age=list(range(2, 11)), edu=[2, 3], firm=[2, 3])          # dummies; the lowest group is the base
# regressors in the order of the rows of Table 3 of the OECD paper
ORDER = ["gender", "age", "edu", "lit", "num", "psl", "sector", "firm", "resp", "ereq", "exp", "pay", "inc", "nochal", "train",
         "lev", "coop"] + TASKS


def pdf_text(path):
    return "\n".join(p.get_text() for p in fitz.open(path))


def load(folder):
    P = {k: os.path.join(folder, v) for k, v in FILES.items()}
    miss = [v for v in P.values() if not os.path.exists(v)]
    if miss:
        sys.exit("STOP, input missing: " + ", ".join(os.path.basename(m) for m in miss))
    d = pd.read_csv(P["piaac"], low_memory=False); d.columns = d.columns.str.upper()
    t = pdf_text(P["fo"]); t = t[t.index("Computerisable"):]
    fo = pd.DataFrame(re.findall(r"(?m)^\s*(\d{1,3})\.\s+(0?\.?\d*\.?\d*)\s+(?:[01]\s+)?(\d\d-\d{4})", t), columns=["rank", "p", "soc"])
    fo["p"] = fo.p.astype(float); fo["rank"] = fo["rank"].astype(int)
    if list(fo["rank"]) != list(range(1, 703)) or fo.soc.duplicated().any() or not fo.p.is_monotonic_increasing:
        sys.exit("STOP: the printed list of 702 probabilities was not read completely")
    c = pd.read_excel(P["cw"], dtype=str)
    c = pd.DataFrame(dict(soc=c["occ_code"].str.strip(), i2=c["ISCO-08 Code"].str.strip().str[:2].astype(int)))
    return d, fo, c, pdf_text(P["oecd"]), P["workbook"]


def ibs_pairs(folder, fo):
    """The same crosswalk from another publisher (Institute for Structural Research), for the sensitivity run only."""
    c = pd.read_stata(os.path.join(folder, FILES["cw2"])).astype(int).drop_duplicates(); q = c.soc10.astype(str).str.zfill(6)
    c = pd.DataFrame(dict(soc=q.str[:2] + "-" + q.str[2:], i2=c.isco08 // 100))
    return {i: g.p.values for i, g in c.merge(fo, on="soc").groupby("i2")}


def variables(d):
    n = lambda v: pd.to_numeric(d[v], errors="coerce")
    f = lambda q, cond: pd.Series(np.where(q.isna(), np.nan, cond), index=q.index, dtype=float)
    x = pd.DataFrame(index=d.index)
    x["gender"] = n("GENDER_R") - 1; x["age"] = n("AGEG5LFS")
    b = n("B_Q01A"); x["edu"] = np.select([b <= 4, b <= 11, b <= 14], [1, 2, 3], np.nan)
    for k, p in dict(lit="LIT", num="NUM", psl="PSL").items():
        x[k] = pd.concat([n(f"PV{p}{i}") for i in range(1, 11)], axis=1).mean(axis=1, skipna=False)
    x["sector"] = f(n("D_Q03"), n("D_Q03") > 1); x["firm"] = n("D_Q06A").map({1: 1, 2: 2, 3: 2, 4: 2, 5: 3})
    x["resp"] = n("D_Q08A") - 1
    q = n("D_Q12A"); q = q.where(q != 15); x["ereq"] = f(q, q >= 11)
    x["exp"] = f(n("D_Q12C"), n("D_Q12C") >= 5); x["pay"] = f(n("D_Q16A"), n("D_Q16A").isin([5, 6]))
    x["inc"] = f(n("YEARLYINCPR"), n("YEARLYINCPR") >= 5)
    x["nochal"] = n("F_Q07A") - 1; x["train"] = n("F_Q07B") - 1; x["lev"] = f(n("G_Q06"), n("G_Q06") > 1); x["coop"] = n("F_Q01B")
    h = pd.concat([n(v).map(SCALE).rename(v) for v in TASKS + OTHER], axis=1)
    x[TASKS] = h[TASKS].div(h.sum(axis=1).replace(0, np.nan), axis=0)
    x["isco"] = n("ISCO2C"); x["w"] = n("SPFWT0")
    emp = (n("C_D05") == 1) & x.isco.between(11, 96)
    return x[emp]


def design(x):
    cols, names = [np.ones(len(x))], ["constant"]
    for v in ORDER:
        if v in GROUPS:
            for g in GROUPS[v]:
                cols.append((x[v].values == g).astype(float)); names.append(f"{v}{g}")
        else:
            cols.append(x[v].values.astype(float)); names.append(v)
    return np.column_stack(cols), names


def glm(X, y, w, b=None):
    """Fractional logit by Newton steps. X has one row a duplicate."""
    b = np.zeros(X.shape[1]) if b is None else b
    for _ in range(100):
        m = 1 / (1 + np.exp(-X @ b)); H = X.T @ (X * (w * m * (1 - m))[:, None]); s = np.linalg.solve(H, X.T @ (w * (y - m)))
        b = b + s
        if np.abs(s).max() < 1e-10: return b
    sys.exit("STOP: the fractional logit did not converge")


def em(X, xi, pairs, sw, scale=1.0, tol=1e-8):
    """X: one row a worker; xi: occupation of each worker; pairs: occupation -> array of probabilities."""
    J = np.array([len(pairs[i]) for i in xi]); idx = np.repeat(np.arange(len(xi)), J); y = np.concatenate([pairs[i] for i in xi])
    w = 1 / J[idx]; Z = X / np.abs(X).max(axis=0); b = None; XX = Z[idx]
    for it in range(1, 5001):
        b = glm(XX, y, w * sw[idx], b); yh = 1 / (1 + np.exp(-Z @ b))
        e = -0.5 * ((yh[idx] - y) * scale) ** 2; e -= np.maximum.reduceat(e, np.r_[0, np.cumsum(J)[:-1]])[idx]
        f = np.exp(e); v = f / np.bincount(idx, f)[idx]
        ch = np.abs(v - w).max(); w = v
        if ch < tol: break
    else:
        sys.exit("STOP: the weights did not converge")
    m = yh[idx]; W = w * sw[idx]; W = W / W.mean(); B = np.linalg.inv(XX.T @ (XX * (W * m * (1 - m))[:, None]))
    u = XX * (W * (y - m))[:, None]; V = B @ (u.T @ u) @ B; s = np.abs(X).max(axis=0)
    return dict(b=b / s, se=np.sqrt(np.diag(V)) / s, yhat=yh, it=it, n=len(y))


def middle(x, how="median"):
    """The typical job of each occupation: every regressor at its median (or mean); groups at the lower median group."""
    g = x.groupby("isco"); r = g[[v for v in ORDER if v not in GROUPS]].agg(how)
    for v in GROUPS: r[v] = g[v].apply(lambda s: np.floor(s.median()))
    return r


def shares(x, res, base, how="median", src=None):
    cc = x.loc[base]; hi = res["yhat"] >= CUT
    mid = middle(cc if src is None else src, how).dropna(); occ = pd.Series(1 / (1 + np.exp(-design(mid)[0] @ res["b"])), index=mid.index)
    p = x.isco.map(occ); k = p.notna()
    return dict(job=hi.mean(), job_w=np.average(hi, weights=cc.w), occ=(p[k] >= CUT).mean(), occ_w=np.average(p[k] >= CUT, weights=x.w[k]),
                n_occ=int(k.sum())), occ


def table3(text):
    t = text[text.index("Determinants of job automatib"):]; t = t[:t.index("In the main text, the reference model")]
    r = re.findall(r"\n(-?\d+\.\d{3})\s*\n(\d+\.\d{3})\s*\n(\d+\.\d{3})", t); r = [(float(a), float(b)) for a, b, _ in r]
    return r[-1:] + r[:-1]                                                # the constant is printed last


def table2(text):
    t = text[text.index("Descriptive Statistics (unweighted)"):]
    return {k.strip().upper(): [float(z) for z in v.split()] for k, v in
            re.findall(r"\n(\w+) ?\n[^\n]+((?:\n-?\d+\.\d{3} *){4})", t[:6000])}


def main():
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out")
    d, fo, c, oecd, wb = load(sys.argv[1]); os.makedirs(out, exist_ok=True)
    x = variables(d); cc = x.dropna(); base = cc.index
    m = c.merge(fo, on="soc"); pairs = {i: g.p.values for i, g in m.groupby("i2")}
    uniq = {i: g.p.values for i, g in m.drop_duplicates(["i2", "soc"]).groupby("i2")}
    X, names = design(cc); xi = cc.isco.astype(int).values; sw = cc.w.values
    L = []; say = lambda s: (L.append(s), print(s))
    ok = lambda b: "PASSED" if b else "FAILED"
    say(f"employed with a 2-digit occupation {len(x)}; complete cases {len(cc)}")
    r = em(X, xi, pairs, sw); s, occ = shares(x, r, base)
    say(f"model: {r['n']} duplicates, {len(names)} coefficients, {r['it']} rounds")
    say(f"A job level: {100*s['job']:.2f} percent (paper 9) {ok(round(100*s['job'])==9)}; with survey weights {100*s['job_w']:.2f}")
    say(f"B occupation level: {100*s['occ']:.2f} percent (paper 38) {ok(round(100*s['occ'])==38)}; with survey weights {100*s['occ_w']:.2f}; workers {s['n_occ']}")
    # C1
    T2 = table2(oecd); dup = x.isco.astype(int).map(lambda i: len(pairs.get(i, []))); key = dict(gender="GENDER", age="AGEG5LFS", edu="EDUCATION", lit="PVLIT", num="PVNUM",
        psl="PVPSL", sector="D_Q03R", firm="D_Q06AR", resp="D_Q08A", ereq="D_Q12AR", exp="D_Q12CR", pay="D_Q16AR", inc="YEARLYINCPRR", nochal="F_Q07A", train="F_Q07B", lev="G_Q06R", coop="F_Q01B", **{t: t for t in TASKS})
    rows = []
    for v, k in key.items():
        if k in T2:
            z = x[v].notna(); rows.append((v, np.average(x[v][z], weights=dup[z]), T2[k][0], x[v].max(), T2[k][3]))
    t2 = pd.DataFrame(rows, columns=["variable", "mean_ours", "mean_paper", "max_ours", "max_paper"])
    near = (t2.mean_ours - t2.mean_paper).abs() <= np.maximum(0.0011, 0.0001 * t2.mean_paper)
    yn = lambda b: np.where(b, "yes", "no")                               # the files hold our numbers and a yes or no, never the printed value
    t2[["variable", "mean_ours", "max_ours"]].assign(mean_agrees=yn(near)).to_csv(f"{out}/table2.tsv", sep="\t", index=False, float_format="%.4f")
    say(f"C1 Table 2: {near.sum()} of {len(t2)} means within .001 (scores within .01 percent) {ok(near.all())}; others: {', '.join(t2.variable[~near]) or 'none'}")
    # C2
    T3 = table3(oecd)
    if len(T3) != len(names): sys.exit(f"STOP: Table 3 read with {len(T3)} rows, model has {len(names)}")
    t3 = pd.DataFrame(dict(variable=names, ours=r["b"], paper=[a for a, _ in T3], se_ours=r["se"], se_paper=[b for _, b in T3]))
    g = (t3.ours - t3.paper).abs(); sig = t3.paper.abs() > 1.96 * t3.se_paper
    t3[["variable", "ours", "se_ours"]].assign(within_one_printed_se=yn(g <= np.maximum(t3.se_paper, .0005)), same_sign=yn(np.sign(t3.ours) == np.sign(t3.paper))).to_csv(f"{out}/table3.tsv", sep="\t", index=False, float_format="%.4f")
    say(f"C2 Table 3: {(g<=.0011).sum()} of {len(t3)} coefficients within .001; {(g<=np.maximum(t3.se_paper,.0005)).sum()} within one printed standard error; same sign {(np.sign(t3.ours)==np.sign(t3.paper))[sig].sum()} of {sig.sum()} significant; correlation {np.corrcoef(t3.ours,t3.paper)[0,1]:.4f}")
    # C3, C4
    b = pd.read_excel(wb, header=None).iloc[:, :3]; b = b[pd.to_numeric(b[0], errors="coerce").notna()]; b.index = b[0].astype(int)
    q = pd.DataFrame(dict(potential=occ, paper=b[1].astype(float))); q.index = q.index.astype(int); hi = pd.Series(r["yhat"] >= CUT, index=base).groupby(cc.isco.astype(int)).agg(["sum", "size"])
    q["high"] = hi["sum"]; q["n"] = hi["size"]; q["high_paper"] = pd.to_numeric(b[2], errors="coerce") * q.n
    q[["potential", "high", "n"]].assign(same_side_of_70=yn((q.potential >= CUT) == (q.paper >= CUT))).to_csv(f"{out}/occupations.tsv", sep="\t", index_label="isco2", float_format="%.4f"); e = (q.potential - q.paper).abs()
    say(f"C3 workbook, potential by occupation: {len(q)} occupations, mean gap {e.mean():.4f}, largest {e.max():.4f} (ISCO {e.idxmax()}); same side of .70 in {((q.potential>=CUT)==(q.paper>=CUT)).sum()}")
    u = q.dropna(); say(f"C4 workbook, high-risk workers by occupation: {u.high.sum():.0f} against {u.high_paper.sum():.0f}; same count in {(u.high==u.high_paper.round()).sum()} of {len(u)} occupations; {q.high.sum()-u.high.sum():.0f} in the censored ones")
    y = x.isco.astype(int).map({i: (v >= CUT).mean() for i, v in pairs.items()}); say(f"C5 occupation-based approach of footnote 4: {100*y.mean():.1f} percent of workers, no number printed")
    # sensitivity and tests
    rows = [("frozen", s)]
    alt = lambda nm, R, **k: rows.append((nm, shares(x, R, base, **k)[0]))
    alt("sens: medians over all employed", r, src=x); alt("sens: means in place of medians", r, how="mean")
    alt("sens: y in percent inside the density", em(X, xi, pairs, sw, scale=100.0, tol=1e-6)); alt("sens: unique SOC codes", em(X, xi, uniq, sw))
    alt("sens: crosswalk of the IBS", em(X, xi, ibs_pairs(sys.argv[1], fo), sw))
    alt("sens: no survey weight in the fit", em(X, xi, pairs, np.ones(len(cc))))
    z = fo.assign(p=np.random.default_rng(394).permutation(fo.p.values)); pm = {i: g.p.values for i, g in c.merge(z, on="soc").groupby("i2")}
    alt("test: probabilities shuffled", em(X, xi, pm, sw))
    mean = cc.isco.astype(int).map({i: v.mean() for i, v in pairs.items()}); rows.append(("test: no model, mean probability", dict(job=(mean >= CUT).mean())))
    S = pd.DataFrame([dict(run=k, **v) for k, v in rows]); S.iloc[:, 1:5] *= 100; S.to_csv(f"{out}/runs.tsv", sep="\t", index=False, float_format="%.2f"); say(S.round(2).to_string())
    for k in S.run[S.run.str.startswith("test")]:
        v = S[S.run == k].iloc[0]; bad = round(v.job) != 9
        say(f"{k}: job level {v.job:.2f}, misses 9 as it must {ok(bad)}")
    open(f"{out}/checks.txt", "w").write("\n".join(L) + "\n")


main()
