#!/usr/bin/env python3
"""
New version of AN Figure 53 for the Higgs combination: B(H->SS) upper limit vs ctau, one panel per final state and m_S,
with the best lepton-triggered and the best displacement-triggered single production mode (each fitted alone, from the
single-mode run), the combination of all production modes and both channels, and the published CMS limits of Figure 53.

  python3 plotHiggsCombination.py --single-out <single-mode CombineOutput> --comb-out <combination CombineOutput>
                                  --published-dir <published> --out-dir <dir>

The single-mode curves are read exactly as plotLimits.plot_higgs_overlay reads them (Figure 53). The combination
(merged cards: HToSSTo<4d|4b>_tau<ctau>_M<m>) is taken from the HybridNew grid quantiles only.
"""
import os
import argparse
import numpy as np
import matplotlib.pyplot as plt

import plotLimits as pl

_PANELS = [("4d", "55"), ("4b", "55"), ("4d", "40"), ("4b", "40"), ("4d", "15")]
# Single modes of each channel, as named in plotLimits._OVERLAY_MODES
_LEP_MODES  = ["VHToSSTo%s", "ttHToSSTo%s_lep"]
_DISP_MODES = ["ggHToSSTo%s", "ttHToSSTo%s_bjet", "VBFHToSSTo%s"]
_CURVES = [  # (key, label, color, line width)
    ("lep",  "Best lepton-triggered mode (no combination)",       pl._COLORS[0], 2.0),
    ("disp", "Best displacement-triggered mode (no combination)", pl._COLORS[1], 2.0),
    ("comb", "Combination (all modes, both channels)",           "black",       2.5),
]


def _mode_name(pattern, fs):
    long_tag, short_tag, _ = pl._OVERLAY_FINAL_STATES[fs]
    use_short = dict((p, s) for p, s, _ in pl._OVERLAY_MODES)[pattern]
    return pattern % (short_tag if use_short else long_tag)


def _best(single, fs, mass, patterns):
    """{ctau: (B fraction, mode)}: the lowest single-mode expected limit at each ctau among patterns."""
    best = {}
    for pattern in patterns:
        proc = _mode_name(pattern, fs)
        for ctau, lims in single.get(proc, {}).get(mass, {}).items():
            b = lims["exp"] * pl._BR_CARD
            if ctau not in best or b < best[ctau][0]:
                best[ctau] = (b, proc)
    return best


def _combination(comb_out, fs, mass, full=False):
    """{ctau: B fraction} of the full combination ({ctau: all quantiles in r} with full), HybridNew grid quantiles only."""
    out = {}
    pl.COMBINE_OUT = comb_out
    prefix = "HToSSTo%s_tau" % fs
    for sig_id in sorted(os.listdir(comb_out)):
        if not sig_id.startswith(prefix) or not sig_id.endswith("_M%s" % mass):
            continue
        proc, ctau_str, m = pl.parse_sig_id(sig_id)
        if proc != "HToSSTo%s" % fs or m != mass:
            continue
        lims = pl.read_limits_method(sig_id, "HybridNew")
        if lims is None:
            continue
        band = [lims[k] for k in ("dn2", "dn1", "exp", "up1", "up2")]
        assert band == sorted(band), (sig_id, band)
        out[pl.ctau_to_mm(ctau_str)] = lims if full else lims["exp"] * pl._BR_CARD
    return out


def plot_scouting(single, comb_out, scouting, out_dir):
    """ggH scouting comparison (AN Fig. 65, top) redone: our best single mode, the scouting search and the combination."""
    for mass in (40, 55):
        if mass not in scouting["4d"]:
            continue
        fig, ax = plt.subplots(figsize=(8, 6))
        pl._draw_vs_ctau(ax, scouting["4d"][mass], 1.0, pl._SCOUT_COLOR, "--", pl._SCOUT_LABEL)
        best = _best(single, "4d", str(mass), _LEP_MODES + _DISP_MODES)
        cs = sorted(best)
        ax.plot(cs, [best[c][0] for c in cs], color=pl._COLORS[0], ls="--", lw=2, marker="o", ms=4,
                label="Best single mode, no combination, 13 TeV (exp.)")
        pl._draw_vs_ctau(ax, _combination(comb_out, "4d", str(mass), full=True), pl._BR_CARD, pl._OURS_COLOR, "-",
                         "Combination of all modes, 13 TeV (exp.)")
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlabel(r"$c\tau$ [mm]")
        ax.set_ylabel(r"95% CL upper limit on $\mathcal{B}(H{\to}SS)$")
        ax.legend(fontsize=9, title=r"H$\to$SS, S$\to$d$\bar{\rm d}$, $m_{S}$ = %d GeV" % mass, title_fontsize=10)
        ax.grid(True, which="both", ls=":", alpha=0.4)
        if pl._HAS_MPLHEP:
            pl.hep.cms.label("Preliminary", data=False, ax=ax, fontsize=12, rlabel=r"36.3$-$137.9 fb$^{-1}$ (13 TeV)")
        base = os.path.join(out_dir, "higgs_combination_scouting_4d_M%d" % mass)
        plt.tight_layout()
        fig.savefig(base + ".png", bbox_inches="tight", dpi=150)
        pl._save(fig, base + ".pdf")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--single-out", required=True, help="CombineOutput of the single-mode run (AN Figure 53)")
    ap.add_argument("--comb-out", required=True, help="CombineOutput of the combination run")
    ap.add_argument("--published-dir", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--scouting-dir", default=None, help="EXO-26-012 limits; if set, also redo the ggH scouting comparison")
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)

    pl.COMBINE_OUT = args.single_out
    single = pl.collect_all()
    published = pl.load_published(args.published_dir)

    # Same x range as Figure 53: every ctau of every single mode, x1.5 on both sides
    all_ctaus = [c for fs in pl._OVERLAY_FINAL_STATES for p, _, _ in pl._OVERLAY_MODES
                 for cd in single.get(_mode_name(p, fs), {}).values() for c in cd]
    xlim = (min(all_ctaus) / 1.5, max(all_ctaus) * 1.5)

    for fs, mass in _PANELS:
        curves = {"lep": {c: v[0] for c, v in _best(single, fs, mass, _LEP_MODES).items()},
                  "disp": {c: v[0] for c, v in _best(single, fs, mass, _DISP_MODES).items()},
                  "comb": _combination(args.comb_out, fs, mass)}
        fig, ax = plt.subplots(figsize=(8, 6))
        ours = []
        for key, label, color, lw in _CURVES:
            ctaus = sorted(curves[key])
            if ctaus:
                ours += ax.plot(ctaus, [curves[key][c] for c in ctaus], color=color, lw=lw, ls="--", marker="o",
                                ms=5, label=label)
        ref = ax.axhline(pl._BR_REF, color="black", lw=1.5, ls="--", label=pl._br_ref_text(), zorder=3)
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlim(*xlim)
        ax.set_xlabel(r"$c\tau$ [mm]")
        ax.set_ylabel(r"95% CL upper limit on $\mathcal{B}(H{\to}SS)$")
        pubs = []
        for name, m in pl._PUB_OVERLAY_PANELS[(fs, mass)]:
            if name == "ATLAS" or m not in published[fs].get(name, {}):
                continue
            ctau, b = published[fs][name][m]
            pubs += ax.plot(*pl._cut_curve(ctau, b, xlim), label=pl._PUB_LABEL[name], **pl._pub_kw(name))
        ax.grid(True, which="both", ls=":", alpha=0.4)
        if pl._HAS_MPLHEP:
            pl.hep.cms.label("Preliminary", data=False, ax=ax, fontsize=12, rlabel=r"36.3$-$137.9 fb$^{-1}$ (13 TeV)")
        ax.text(0.0, -0.13, r"H$\to$SS, %s, $m_{S}$ = %s GeV" % (pl._OVERLAY_FINAL_STATES[fs][2], mass),
                transform=ax.transAxes, fontsize=10, ha="left", va="top", clip_on=False)
        pl._place_overlay_legends(fig, ax, ours, [], pubs, [ref], ours + pubs)
        base = os.path.join(args.out_dir, "higgs_combination_%s_M%s_published" % (fs, mass))
        plt.tight_layout()
        fig.savefig(base + ".png", bbox_inches="tight", dpi=150)
        pl._save(fig, base + ".pdf")
        for key, _, _, _ in _CURVES:
            print("  %s M%s %-4s %s" % (fs, mass, key, "  ".join("%g mm: %.4g%%" % (c, 100 * curves[key][c])
                                                               for c in sorted(curves[key]))))
        for key, patterns in (("lep", _LEP_MODES), ("disp", _DISP_MODES)):
            print("  %s M%s best %s mode: %s" % (fs, mass, key, "  ".join(
                "%g mm: %s" % (c, v[1]) for c, v in sorted(_best(single, fs, mass, patterns).items()))))

    if args.scouting_dir:
        plot_scouting(single, args.comb_out, pl.load_scouting(args.scouting_dir), args.out_dir)


if __name__ == "__main__":
    main()
