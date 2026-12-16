#!/usr/bin/env python3
"""
Combination of the low-HT RPV limits with the high-HT search (EXO-19-013), before and after, all blind expected limits
from the same HybridNew run (our cards alone, their card alone recomputed with CLs, and the combined cards):
Outputs in --out-dir:
  highht_comb_<model>_<ctau>.pdf   expected UL on sigma B^2 vs mass at one ctau, with the theory cross section(s)
  highht_comb_scouting_stopdd_M<M>.pdf   the stop panels of the scouting comparison (AN Fig. 65), sigma B^2 / sigma_theory

  python3 plotHighHTCombination.py --combine-out <CombineOutput folder of the combination run> --single-out <CombineOutput of the
                                   low-HT-only run> --scouting-dir <EXO-26-012/extracted> --out-dir <dir>
"""
import os
import argparse
import numpy as np
import matplotlib.pyplot as plt

import plotLimits as pl

_MODELS = {"mfv_stopdbardbar": ["stopstop.csv"], "mfv_neu": ["gluglu.csv", "higgsino_N2N1.csv"]}
_MASSES = [300, 400, 600, 800]
_CTAUS = [("000100um", 0.1), ("000300um", 0.3), ("001000um", 1.0), ("010000um", 10.0), ("030000um", 30.0)]
_TYPES = [  # (type, label, color, marker)
    ("ours",   "Low HT (this analysis)",          pl._COLORS[0], "o"),
    ("theirs", "High HT (EXO-19-013, CLs rerun)", pl._COLORS[1], "s"),
    ("comb",   "Combination",                     "black",       "o"),
]
_THEORY_STYLE = {"gluglu.csv": "-", "stopstop.csv": "-", "higgsino_N2N1.csv": ":"}


def read_quantiles(combine_out, sig_id):
    import ROOT
    fn = os.path.join(combine_out, sig_id, "higgsCombine%s.HybridNew.mH120.quantiles.root" % sig_id)
    if not os.path.exists(fn):
        return None
    f = ROOT.TFile.Open(fn)
    q = {round(float(e.quantileExpected), 3): float(e.limit) for e in f.Get("limit")}
    f.Close()
    band = [q.get(k) for k in (0.025, 0.16, 0.5, 0.84, 0.975)]
    if None in band or band[1:] != sorted(band[1:]):
        print("SKIP %s: quantiles missing or out of order %s" % (sig_id, band))
        return None
    if band[0] > band[1]:
        print("NOTE %s: -2 sigma edge above -1 sigma (toy fluctuation in the lowest tail), point kept %s" % (sig_id, band))
    return dict(zip(("dn2", "dn1", "exp", "up1", "up2"), band))


def add_low_ht_only(lims, single_out):
    """Low-HT points with no high-HT counterpart (200 GeV, and 300 GeV at 30 mm), from the single-analysis run
    (--single-out, the AN limits); the combination does not exist there."""
    import ROOT
    for model in _MODELS:
        for tag, ctau in _CTAUS:
            for m in (200, 300):
                d = lims.setdefault((model, ctau, "ours"), {})
                if m in d:
                    continue
                sig = "%s_tau%s_M%04d" % (model, tag, m)
                fn = os.path.join(single_out, sig, "higgsCombine%s.HybridNew.mH120.quantiles.root" % sig)
                if not os.path.exists(fn):
                    continue
                f = ROOT.TFile.Open(fn)
                q = {round(float(e.quantileExpected), 3): float(e.limit) for e in f.Get("limit")}
                f.Close()
                band = [q.get(k) for k in (0.025, 0.16, 0.5, 0.84, 0.975)]
                if None not in band and band[1:] == sorted(band[1:]):
                    d[m] = dict(zip(("dn2", "dn1", "exp", "up1", "up2"), band))


def collect(combine_out):
    out = {}
    for model in _MODELS:
        for tag, ctau in _CTAUS:
            for m in _MASSES:
                for t, _, _, _ in _TYPES:
                    lims = read_quantiles(combine_out, "%s_tau%s_M%04d_%s" % (model, tag, m, t))
                    if lims:
                        out.setdefault((model, ctau, t), {})[m] = lims
    return out


def _cms(ax):
    if pl._HAS_MPLHEP:
        pl.hep.cms.label("Preliminary", data=False, ax=ax, fontsize=12, rlabel=r"127.8 + 138.2 fb$^{-1}$ (13 TeV)")


def plot_vs_mass(lims, out_dir):
    for model, csvs in _MODELS.items():
        for tag, ctau in _CTAUS:
            if not any((model, ctau, t) in lims for t, _, _, _ in _TYPES):
                continue
            fig, ax = plt.subplots(figsize=(8, 6))
            comb = lims.get((model, ctau, "comb"), {})
            if comb:
                ms = sorted(comb)
                ax.fill_between(ms, [comb[m]["dn1"] for m in ms], [comb[m]["up1"] for m in ms], color="0.80", lw=0,
                                label=r"Combination $\pm1\sigma$", zorder=1)
            for t, label, color, marker in _TYPES:
                d = lims.get((model, ctau, t), {})
                if d:
                    ms = sorted(d)
                    ax.plot(ms, [d[m]["exp"] for m in ms], color=color, ls="--", lw=2.5 if t == "comb" else 2,
                            marker=marker, ms=5, label=label, zorder=3)
            for csv in csvs:
                tm, txs = pl._load_theory_xsec_csv(os.path.join(pl._ONE2TWO, csv))
                sel = (tm >= 150) & (tm <= 850)
                ax.plot(tm[sel], txs[sel], color="0.35", ls=_THEORY_STYLE[csv], lw=1.5,
                        label=r"$\sigma_\mathrm{theory}(%s)$" % pl._theory_symbol(csv), zorder=2)
            ax.set_yscale("log")
            ax.set_xlim(150, 850)
            ax.set_xlabel(pl._mass_xlabel(model))
            ax.set_ylabel(r"95% CL upper limit on $\sigma\mathcal{B}^{2}$ [fb]")
            ax.grid(True, which="both", ls=":", alpha=0.4)
            lo, hi = ax.get_ylim()
            ax.set_ylim(lo / 2, hi * 20)
            ax.legend(fontsize=9, ncol=1, title="Expected limits (blinded)", title_fontsize=10, loc="upper right")
            _cms(ax)
            ax.text(0.0, -0.13, r"%s, $c\tau$ = %g mm" % (pl.PROC_LABELS.get(model, model), ctau),
                    transform=ax.transAxes, fontsize=10, ha="left", va="top", clip_on=False)
            base = os.path.join(out_dir, "highht_comb_%s_tau%s" % (model, tag))
            plt.tight_layout()
            fig.savefig(base + ".png", dpi=150, bbox_inches="tight")
            pl._save(fig, base + ".pdf")


def plot_scouting(lims, scout, out_dir):
    m13, x13 = pl._load_theory_xsec_csv(pl._STOP_XSEC_13_CSV)
    m136, x136 = pl._load_theory_xsec_csv(pl._STOP_XSEC_13P6_CSV)
    for M in (400, 600, 800):
        fig, ax = plt.subplots(figsize=(8, 6))
        th13 = pl._interp_theory_xsec_fb(M, m13, x13)
        th136 = pl._interp_theory_xsec_fb(M, m136, x136)
        sc = scout.get("stop", {}).get(M, {})
        if sc:
            cs = sorted(sc)
            ax.fill_between(cs, [sc[c]["dn1"] / th136 for c in cs], [sc[c]["up1"] / th136 for c in cs],
                            color=pl._SCOUT_COLOR, alpha=0.2, lw=0, zorder=1)
            ax.plot(cs, [sc[c]["exp"] / th136 for c in cs], color=pl._SCOUT_COLOR, ls="-", lw=2, label=pl._SCOUT_LABEL, zorder=2)
        comb = {c: lims[("mfv_stopdbardbar", c, "comb")][M] for _, c in _CTAUS
                if M in lims.get(("mfv_stopdbardbar", c, "comb"), {})}
        if comb:
            cs = sorted(comb)
            ax.fill_between(cs, [comb[c]["dn1"] / th13 for c in cs], [comb[c]["up1"] / th13 for c in cs], color="0.80",
                            lw=0, label=r"Combination $\pm1\sigma$", zorder=1)
        for t, label, color, marker in _TYPES:
            d = {c: lims[("mfv_stopdbardbar", c, t)][M] for _, c in _CTAUS if M in lims.get(("mfv_stopdbardbar", c, t), {})}
            if d:
                cs = sorted(d)
                ax.plot(cs, [d[c]["exp"] / th13 for c in cs], color=color, ls="--", lw=2.5 if t == "comb" else 2,
                        marker=marker, ms=5, label=label + " (13 TeV)", zorder=3)
        ax.axhline(1.0, color="black", lw=1.0, ls=":", zorder=0)
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlabel(r"$c\tau$ [mm]")
        ax.set_ylabel(r"95% CL upper limit on $\sigma\mathcal{B}^{2}/\sigma_\mathrm{theory}$")
        ax.grid(True, which="both", ls=":", alpha=0.4)
        lo, hi = ax.get_ylim()
        ax.set_ylim(lo, hi * 30)
        ax.legend(fontsize=9, ncol=1, title="Expected limits", title_fontsize=10, loc="upper right")
        _cms(ax)
        ax.text(0.0, -0.13, r"%s, M = %d GeV" % (pl.PROC_LABELS.get("mfv_stopdbardbar", "stop"), M),
                transform=ax.transAxes, fontsize=10, ha="left", va="top", clip_on=False)
        base = os.path.join(out_dir, "highht_comb_scouting_stopdd_M%d" % M)
        plt.tight_layout()
        fig.savefig(base + ".png", dpi=150, bbox_inches="tight")
        pl._save(fig, base + ".pdf")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--combine-out", required=True, help="CombineOutput folder with <point>_<ours|theirs|comb> results")
    ap.add_argument("--single-out", default=None, help="CombineOutput of the low-HT-only run, for points without a high-HT counterpart")
    ap.add_argument("--scouting-dir", required=True)
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)
    lims = collect(args.combine_out)
    if args.single_out:
        add_low_ht_only(lims, args.single_out)
    plot_vs_mass(lims, args.out_dir)
    plot_scouting(lims, pl.load_scouting(args.scouting_dir), args.out_dir)
    with open(os.path.join(args.out_dir, "medians.txt"), "w") as fh:
        fh.write("model ctau_mm mass_GeV ours_fb theirs_fb comb_fb comb_dn1 comb_up1\n")
        for model in _MODELS:
            for _, c in _CTAUS:
                for m in _MASSES:
                    v = [lims.get((model, c, t), {}).get(m) for t in ("ours", "theirs", "comb")]
                    if all(v):
                        fh.write("%s %g %d %.4g %.4g %.4g %.4g %.4g\n" % (model, c, m, v[0]["exp"], v[1]["exp"], v[2]["exp"],
                                                                        v[2]["dn1"], v[2]["up1"]))


if __name__ == "__main__":
    main()
