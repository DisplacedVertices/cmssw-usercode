#!/usr/bin/env python3
"""Datacards for the combination with the high-HT search EXO-19-013 (see ReadMe.txt).

For every point with a card in --theirs (their published cards, one <point>.txt per point), writes into --out:
  <point>_ours.txt    our four displacement era cards
  <point>_theirs.txt  their card, unchanged
  <point>_comb.txt    both, with their observations set to 0, the overlap correction on our signal, and their
                      lumped signal uncertainty on our TrackMover nuisance; their signal MC statistics are named per point

  python3 makeHighHTCombCards.py --ours <out-dir of makeLimitsInputROOT.py>/Datacards_4bin/bjet --theirs <dir> --out <dir>
"""
import os
import csv
import argparse
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
OVERLAP_CSV = os.path.join(HERE, "HighHTCombination", "overlap_fractions.csv")
ERAS = ("20161", "20162", "2017", "2018")
OVERLAP_NUIS = "CMS_EXO24035_highHT_overlap"
THEIR_SIGNAL = ("sig6", "sig7", "sig8")
TRACKMOVER_NUIS = "CMS_EXO24035_vtx_reco_TM_13TeV"
THEIR_MC_STAT = {"sig6MC": "1516", "sig7MC": "2017", "sig8MC": "2018"}


def combine_cards(args):
    return subprocess.run(["combineCards.py"] + args, capture_output=True, text=True, check=True).stdout


def signal_on_trackmover(text):
    """Move their lumped signal lnN (sig6, sig7, sig8, one per era) onto our TrackMover line, so it is one parameter
    with our vertex reconstruction uncertainty."""
    lines = text.split("\n")
    i_tm = [i for i, l in enumerate(lines) if l.split()[:2] == [TRACKMOVER_NUIS, "lnN"]]
    i_sig = [i for i, l in enumerate(lines) if l.split()[:1] and l.split()[0] in THEIR_SIGNAL]
    assert len(i_tm) == 1 and i_sig, "need one %s line and their signal lines" % TRACKMOVER_NUIS
    v = lines[i_tm[0]].split()[2:]
    for i in i_sig:
        t = lines[i].split()
        assert t[1] == "lnN" and len(t) == len(v) + 2, t[0]
        for j, x in enumerate(t[2:]):
            if x != "-":
                assert v[j] == "-", t[0]
                v[j] = x
    lines[i_tm[0]] = "%s lnN %s" % (TRACKMOVER_NUIS, " ".join(v))
    out = []
    for i, l in enumerate(lines):
        t = l.split()
        if i in i_sig:
            continue
        if t[:1] == ["kmax"] and t[1].isdigit():
            l = l.replace("kmax %s" % t[1], "kmax %d" % (int(t[1]) - len(i_sig)), 1)
        out.append(l)
    return "\n".join(out)


def name_their_mc_stat(text, point):
    """Name their signal MC statistics (gmN sig6MC, sig7MC, sig8MC) per point. The same gmN name with a different
    number of generated events cannot be combined, so cards of different points could not be merged otherwise."""
    out = []
    for l in text.split("\n"):
        t = l.split(None, 1)
        if t and t[0] in THEIR_MC_STAT:
            l = "CMS_EXO19013_mc_stat_%s_%s %s" % (point, THEIR_MC_STAT[t[0]], t[1])
        out.append(l)
    return "\n".join(out)


def blind_and_correct(text, f):
    """Set the highHT_* observations to 0; scale our signal by (1 - f_era) (rates and gmN alphas) and add
    one lnN of size f_era on it."""
    lines = text.split("\n")
    i_bin = [i for i, l in enumerate(lines) if l.split()[:1] == ["bin"]]
    i_obs = [i for i, l in enumerate(lines) if l.split()[:1] == ["observation"]][0]
    obs_bins = lines[i_bin[0]].split()[1:]
    obs = lines[i_obs].split()[1:]
    lines[i_obs] = "observation  " + " ".join(("0" if b.startswith("highHT_") else o).rjust(len(b))
                                              for b, o in zip(obs_bins, obs))

    bins = lines[i_bin[1]].split()[1:]
    ids = lines[i_bin[1] + 2].split()[1:]
    era = lambda b: b.split("_")[1] if b.startswith("bjet_") else None
    ours = [j for j, (b, k) in enumerate(zip(bins, ids)) if era(b) and int(k) <= 0]
    scale = dict((j, 1.0 - f[era(bins[j])]) for j in ours)

    out = []
    for i, l in enumerate(lines):
        t = l.split()
        if i == i_bin[1] + 3:
            v = t[1:]
            for j in ours:
                v[j] = "%.10g" % (float(v[j]) * scale[j])
            l = "rate " + " ".join(v)
        elif len(t) > 3 and t[1] == "gmN":
            v = t[3:]
            hit = [j for j in range(len(v)) if v[j] != "-"]
            if any(j in scale for j in hit):
                assert all(j in scale for j in hit), t[0]
                for j in hit:
                    v[j] = "%.10g" % (float(v[j]) * scale[j])
                l = " ".join(t[:3] + v)
        elif t[:1] == ["kmax"] and t[1].isdigit():
            l = l.replace("kmax %s" % t[1], "kmax %d" % (int(t[1]) + 1), 1)
        out.append(l)

    last = max(i for i, l in enumerate(out) if len(l.split()) > 2 and l.split()[1] in ("lnN", "gmN"))
    v = ["-"] * len(bins)
    for j in ours:
        if f[era(bins[j])] > 0:
            v[j] = "%.5f" % (1.0 + f[era(bins[j])])
    out.insert(last + 1, "%s lnN %s" % (OVERLAP_NUIS, " ".join(v)))
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ours", required=True, help="folder with our Datacard_bjet_<point>_<era>.txt cards")
    ap.add_argument("--theirs", required=True, help="folder with their cards, <point>.txt")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    overlap = {}
    for r in csv.DictReader(open(OVERLAP_CSV)):
        overlap.setdefault(r["point"], {})[r["era"]] = float(r["f"])

    for point in sorted(fn[:-4] for fn in os.listdir(args.theirs) if fn.endswith(".txt") and fn.startswith("mfv_")):
        ours = ["bjet_%s=%s" % (e, os.path.join(args.ours, "Datacard_bjet_%s_%s.txt" % (point, e))) for e in ERAS]
        missing = [a.split("=", 1)[1] for a in ours if not os.path.exists(a.split("=", 1)[1])]
        if missing:
            print("SKIP %s: missing %s" % (point, " ".join(missing)))
            continue
        theirs = os.path.join(args.theirs, point + ".txt")
        with open(os.path.join(args.out, point + "_ours.txt"), "w") as fh:
            fh.write(combine_cards(ours))
        with open(os.path.join(args.out, point + "_theirs.txt"), "w") as fh:
            fh.write(open(theirs).read())
        with open(os.path.join(args.out, point + "_comb.txt"), "w") as fh:
            fh.write(name_their_mc_stat(blind_and_correct(signal_on_trackmover(combine_cards(ours + ["highHT=" + theirs])), overlap[point]), point))
        print(point)


if __name__ == "__main__":
    main()
