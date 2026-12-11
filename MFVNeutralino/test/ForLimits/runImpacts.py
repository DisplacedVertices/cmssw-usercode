#!/usr/bin/env python3
"""
Nuisance impact plots (pulls, constraints, ranking) from an r = 1 Asimov fit for the benchmark signals.

For each benchmark the per-era cards under <out-dir>/Datacards_<tag>/ are merged with combineCards.py,
turned into a workspace, and run through combineTool.py -M Impacts (initial fit, one fit per nuisance,
json) and plotImpacts.py. The signal normalization is the one in the cards (B = 1% for the Higgs modes,
1 fb for SUSY), so r = 1 is that hypothesis.

Run on an el9 node with CMSSW_14_1_0_pre4 + Combine sourced (cmsenv), like submitCombine.py.

Usage
  python3 runImpacts.py --tag 4bin --out-dir DIR                 # all benchmarks
  python3 runImpacts.py --tag 4bin --out-dir DIR --only ggHToSSTodddd_tau1mm_M55 --parallel 8

Output: <out-dir>/Impacts_<tag>/<sig_id>/impacts_r1_<sig_id>.pdf (+ the json and fit outputs)
"""
import os
import shutil
import argparse
import subprocess

import submitCombine as sc

BENCHMARKS = [
    "ttHToSSTo4d_lep_tau10mm_M55",
    "ttHToSSTo4d_bjet_tau10mm_M55",
    "VHToSSTodddd_tau1mm_M55",
    "VHToSSTodddd_tau10mm_M55",
    "ggHToSSTodddd_tau1mm_M55",
    "mfv_stopdbardbar_tau001000um_M0200",
    "mfv_stopdbardbar_tau000300um_M0400",
    "mfv_neu_tau001000um_M0400",
]

ASIMOV = "-t -1 --expectSignal 1 --rMin -10 --rMax 10"


def run(cmd, cwd):
    print("+ " + cmd)
    ret = subprocess.call(cmd, shell=True, cwd=cwd)
    if ret != 0:
        raise SystemExit("Failed (exit %d) in %s: %s" % (ret, cwd, cmd))


def impacts(sig_id, cards, out_base, parallel):
    work = os.path.join(out_base, sig_id)
    if not os.path.isdir(work):
        os.makedirs(work)
    card_args = " ".join("%s=%s" % (k, v) for k, v in sorted(cards.items()))
    run("combineCards.py %s > combined_%s.txt" % (card_args, sig_id), work)
    run("text2workspace.py combined_%s.txt -m 125 -o workspace_%s.root" % (sig_id, sig_id), work)
    common = "-d workspace_%s.root -m 125 -n %s %s" % (sig_id, sig_id, ASIMOV)
    run("combineTool.py -M Impacts %s --doInitialFit --robustFit 1" % common, work)
    run("combineTool.py -M Impacts %s --robustFit 1 --doFits --parallel %d" % (common, parallel), work)
    run("combineTool.py -M Impacts %s -o impacts_%s.json" % (common, sig_id), work)
    run("plotImpacts.py -i impacts_%s.json -o impacts_r1_%s" % (sig_id, sig_id), work)
    print("Done: %s" % os.path.join(work, "impacts_r1_%s.pdf" % sig_id))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tag", required=True, help="Card tag, e.g. 4bin (reads Datacards_<tag>/)")
    ap.add_argument("--out-dir", required=True, help="The --out-dir given to makeLimitsInputROOT.py")
    ap.add_argument("--only", default=None, help="Comma-separated subset of the benchmark sig_ids")
    ap.add_argument("--parallel", type=int, default=4, help="Parallel nuisance fits")
    args = ap.parse_args()

    for tool in ("combineCards.py", "text2workspace.py", "combineTool.py", "plotImpacts.py"):
        if not shutil.which(tool):
            raise SystemExit("%s not in PATH: cmsenv in CMSSW_14_1_0_pre4 first" % tool)

    args.out_dir = os.path.abspath(args.out_dir)
    sc._apply_tag(args.tag, base=args.out_dir)
    hyps = sc.find_hypotheses()
    todo = args.only.split(",") if args.only else BENCHMARKS
    missing = [s for s in todo if s not in hyps]
    if missing:
        raise SystemExit("No cards for %s under %s" % (", ".join(missing), sc.DATACARD_DIR))
    out_base = os.path.join(args.out_dir, "Impacts_%s" % args.tag)
    for sig_id in todo:
        impacts(sig_id, hyps[sig_id], out_base, args.parallel)


if __name__ == "__main__":
    main()
