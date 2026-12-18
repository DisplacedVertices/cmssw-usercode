#!/usr/bin/env python3
"""
Merge the datacards of the H->SS production modes into one card per channel and era, so that VH, ttH,
ggH and VBF can be fit together with one signal strength.

The cards of one channel all describe the same data and carry the same background, so combining them
directly would count the background once per mode. The merged card has one column per mode and one
background. Every mode is normalized to its SM cross section times B(H->SS) = 1%, so one r = B / 1%
scales all of them. A nuisance with the same name in several modes stays one nuisance.

Usage
  python3 mergeHiggsCards.py --tag 4bin --out-dir DIR                           # every point where all modes have a card
  python3 mergeHiggsCards.py --tag 4bin --out-dir DIR --points 4d_tau1mm_M55    # only these points (comma-separated)

Output, next to the single-mode cards: DIR/Datacards_<tag>/<ch>/Datacard_<ch>_HToSSTo4d_tau1mm_M55_<era>.txt
Run it again whenever the single-mode cards are remade. Then fit with submitCombine.py --both-channels.
"""
from __future__ import print_function
import os
import glob
import argparse

import submitCombine as sc

# {final state: {channel: [(name in the merged card, process name of the single-mode cards)]}}
MODES = {
    "4d": {"lep":  [("VH", "VHToSSTodddd"), ("ttH", "ttHToSSTo4d")],
           "bjet": [("ggH", "ggHToSSTodddd"), ("VBF", "VBFHToSSTo4d"), ("ttH", "ttHToSSTo4d")]},
    "4b": {"lep":  [("VH", "VHToSSTobbbb"), ("ttH", "ttHToSSTo4b")],
           "bjet": [("ggH", "ggHToSSTobbbb"), ("VBF", "VBFHToSSTo4b"), ("ttH", "ttHToSSTo4b")]},
}


def card_path(ch, proc, point, era):
    return os.path.join(sc.DATACARD_DIR, ch, "Datacard_%s_%s_%s_%s.txt" % (ch, proc, point, era))


def eras_with_card(ch, proc, point):
    return tuple(era for era in sc.YEARS if os.path.exists(card_path(ch, proc, point, era)))


def expected_eras(mode):
    return sc.YEARS_VBF if mode == "VBF" else sc.YEARS


def read_card(path):
    """Read a card with one signal (process 0) and one background (process 1). Numbers stay text, so nothing is rounded."""
    card = {"nuis": {}}
    with open(path) as fh:
        rows = [line.split() for line in fh if line.strip() and line[0] not in "#_-"]
    for row in rows:
        key, vals = row[0], row[1:]
        if key in ("imax", "jmax", "kmax"):
            continue
        elif key == "bin" and "bins" not in card:
            card["bins"] = vals
            n = len(vals)
        elif key == "observation":
            card["observation"] = vals
        elif key == "bin":
            columns = vals
        elif key == "process":
            ids = vals    # the second process line, with the numbers, is the one that stays
        elif key == "rate":
            if columns != 2 * card["bins"] or ids != n * ["0"] + n * ["1"]:
                raise SystemExit("%s: expected the signal (0) columns and then the background (1) columns" % path)
            card["rate"] = {"sig": vals[:n], "bkg": vals[n:]}
        else:
            n_type = 2 if vals[0] == "gmN" else 1    # the event count of a gmN belongs to its type
            entries = vals[n_type:]
            if key in card["nuis"] or len(entries) != 2 * n:
                raise SystemExit("%s: cannot read the line of %s" % (path, key))
            card["nuis"][key] = {"type": " ".join(vals[:n_type]), "sig": entries[:n], "bkg": entries[n:]}
    return card


def data_and_background(card):
    """The part of a card that has to be identical for every mode of one channel and era."""
    out = {"bins": card["bins"], "observation": card["observation"], "background rate": card["rate"]["bkg"]}
    for name, nuis in card["nuis"].items():
        if set(nuis["bkg"]) != {"-"}:
            out[name] = (nuis["type"], nuis["bkg"])
    return out


def merge_cards(paths, out_path):
    """Merge the single-mode cards [(mode, path)] of one channel and era into one card."""
    modes = [mode for mode, _ in paths]
    cards = [read_card(path) for _, path in paths]
    reference = data_and_background(cards[0])
    nuis, order = {}, []
    for (mode, path), card in zip(paths, cards):
        this = data_and_background(card)
        differ = sorted(k for k in set(reference) | set(this) if reference.get(k) != this.get(k))
        if differ:
            raise SystemExit("These cards do not have the same data and background (%s):\n  %s\n  %s"
                             % (", ".join(differ), paths[0][1], path))
        for name, entry in card["nuis"].items():
            if name not in nuis:
                nuis[name] = {"type": entry["type"], "bkg": entry["bkg"]}
                order.append(name)
            if nuis[name]["type"] != entry["type"]:
                raise SystemExit("%s: %s is %s here and %s in another mode" % (path, name, entry["type"], nuis[name]["type"]))
            nuis[name][mode] = entry["sig"]

    bins, n = cards[0]["bins"], len(cards[0]["bins"])
    procs = modes + ["bkg"]
    rates = dict([(mode, card["rate"]["sig"]) for mode, card in zip(modes, cards)] + [("bkg", cards[0]["rate"]["bkg"])])
    table = [["bin", ""] + len(procs) * bins,
             ["process", ""] + [p for p in procs for _ in bins],
             ["process", ""] + [str(i) for i in range(1 - len(modes), 2) for _ in bins],
             ["rate", ""] + [r for p in procs for r in rates[p]]]
    order.sort(key=lambda name: set(nuis[name]["bkg"]) != {"-"})    # background nuisances last
    for name in order:
        table.append([name, nuis[name]["type"]] + [x for p in procs for x in nuis[name].get(p, n * ["-"])])
    width = [max(len(row[i]) for row in table) for i in range(len(table[0]))]
    lines = ["  ".join(x.ljust(w) for x, w in zip(row, width)).rstrip() for row in table]

    with open(out_path, "w") as fh:
        fh.write("".join("# %s = %s\n" % (mode, os.path.basename(path)) for mode, path in paths))
        fh.write("imax %d\njmax %d\nkmax %d\n________\n" % (n, len(modes), len(order)))
        fh.write("bin          %s\nobservation  %s\n________\n" % ("  ".join(bins), "  ".join(cards[0]["observation"])))
        fh.write("\n".join(lines[:4]) + "\n________\n" + "\n".join(lines[4:]) + "\n")


def points_with_all_modes():
    points = []
    for fs, channels in sorted(MODES.items()):
        found = []
        for ch, modes in channels.items():
            for mode, proc in modes:
                tail = "_%s.txt" % expected_eras(mode)[0]
                files = glob.glob(card_path(ch, proc, "tau*", expected_eras(mode)[0]))
                found.append(set(os.path.basename(f)[len("Datacard_%s_%s_" % (ch, proc)):-len(tail)] for f in files))
        points += ["%s_%s" % (fs, point) for point in sorted(set.intersection(*found))]
    return points


def merge_point(fs_point):
    """Write the merged cards of one point, e.g. 4d_tau1mm_M55, for both channels and all eras."""
    fs, _, point = fs_point.partition("_")
    if fs not in MODES:
        raise SystemExit("%s: a point looks like 4d_tau1mm_M55 or 4b_tau10mm_M40" % fs_point)
    to_merge = []
    for ch, modes in sorted(MODES[fs].items()):
        present = []
        for mode, proc in modes:
            eras = eras_with_card(ch, proc, point)
            if not eras:
                print("WARNING: %s has no %s card in %s/, so it is fit without %s there" % (fs_point, mode, ch, mode))
            elif eras != expected_eras(mode):
                raise SystemExit("%s: the %s cards in %s/ cover %s, expected %s"
                                 % (fs_point, mode, ch, ", ".join(eras), ", ".join(expected_eras(mode))))
            else:
                present.append((mode, proc))
        for era in sc.YEARS:
            paths = [(mode, card_path(ch, proc, point, era)) for mode, proc in present if era in expected_eras(mode)]
            if not paths:
                raise SystemExit("%s: no Higgs card in %s/ for %s, nothing written" % (fs_point, ch, era))
            to_merge.append((paths, card_path(ch, "HToSSTo" + fs, point, era)))
    for paths, out_path in to_merge:
        merge_cards(paths, out_path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tag", required=True, help="Card tag, e.g. 4bin (reads and writes Datacards_<tag>/)")
    ap.add_argument("--out-dir", required=True, help="The --out-dir given to makeLimitsInputROOT.py")
    ap.add_argument("--points", default=None, help="Comma-separated points, e.g. 4d_tau1mm_M55,4b_tau10mm_M55")
    args = ap.parse_args()

    sc._apply_tag(args.tag, base=os.path.abspath(args.out_dir))
    points = args.points.split(",") if args.points else points_with_all_modes()
    if not points:
        raise SystemExit("No point with a card for every Higgs mode under %s" % sc.DATACARD_DIR)
    for fs_point in points:
        merge_point(fs_point)
        print("Merged %s" % fs_point)


if __name__ == "__main__":
    main()
