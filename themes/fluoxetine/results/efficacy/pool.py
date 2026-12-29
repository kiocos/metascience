"""pool.py: effect sizes and random-effects pooling (inverse variance, REML, Hartung-Knapp interval). Used by the scripts in this folder."""
import numpy as np
from scipy import optimize, stats
def smd(m1, s1, n1, m2, s2, n2):
    """Hedges g and its variance; positive = arm 1 higher"""
    sp = np.sqrt(((n1-1)*s1**2 + (n2-1)*s2**2)/(n1+n2-2)); j = 1 - 3/(4*(n1+n2-2)-1); g = j*(m1-m2)/sp
    return g, (n1+n2)/(n1*n2) + g**2/(2*(n1+n2))
def logrr(a, n1, c, n2):
    if a == 0 or c == 0: a, n1, c, n2 = a+.5, n1+1, c+.5, n2+1
    return np.log((a/n1)/(c/n2)), 1/a - 1/n1 + 1/c - 1/n2
def logor(a, n1, c, n2):
    b, d = n1-a, n2-c
    if 0 in (a, b, c, d): a, b, c, d = a+.5, b+.5, c+.5, d+.5
    return np.log(a*d/(b*c)), 1/a+1/b+1/c+1/d
def meta(y, v):
    """dict: estimate, HK interval lo-hi (never narrower than the plain one), plain random-effects interval plo-phi (for 2 or 3 trials, where HK says nothing), tau2, I2, k, prediction interval"""
    y, v = np.asarray(y, float), np.asarray(v, float); k = len(y)
    if k == 1: s = np.sqrt(v[0]); return dict(k=1, est=y[0], lo=y[0]-1.96*s, hi=y[0]+1.96*s, plo=y[0]-1.96*s, phi=y[0]+1.96*s, tau2=np.nan, i2=np.nan, pl=np.nan, ph=np.nan, p=2*stats.norm.sf(abs(y[0]/s)))
    def nll(t):
        w = 1/(v+t); m = (w*y).sum()/w.sum(); return .5*(np.log(v+t).sum() + np.log(w.sum()) + (w*(y-m)**2).sum())
    up = 10*max(np.var(y, ddof=1), v.max()); t = optimize.minimize_scalar(nll, bounds=(0, up), method='bounded', options=dict(xatol=1e-8)).x
    if nll(0) <= nll(t): t = 0.
    w = 1/(v+t); m = (w*y).sum()/w.sum(); q = max(1, (w*(y-m)**2).sum()/(k-1)); se = np.sqrt(q/w.sum()); c = stats.t.ppf(.975, k-1)
    w0 = 1/v; m0 = (w0*y).sum()/w0.sum(); Q = (w0*(y-m0)**2).sum(); i2 = max(0, (Q-k+1)/Q)*100 if Q > 0 else 0
    pr = stats.t.ppf(.975, k-2)*np.sqrt(t+1/w.sum()) if k > 2 else np.nan
    s0 = 1.96/np.sqrt(w.sum())
    return dict(k=k, est=m, lo=m-c*se, hi=m+c*se, plo=m-s0, phi=m+s0, tau2=t, i2=i2, pl=m-pr, ph=m+pr, p=2*stats.t.sf(abs(m/se), k-1))
def egger(y, v):
    y, s = np.asarray(y, float), np.sqrt(np.asarray(v, float)); X = np.c_[np.ones(len(y)), 1/s]; b, *_ = np.linalg.lstsq(X, y/s, rcond=None)
    r = y/s - X@b; se = np.sqrt(r@r/(len(y)-2)*np.linalg.inv(X.T@X)[0, 0]); return b[0], 2*stats.t.sf(abs(b[0]/se), len(y)-2)
