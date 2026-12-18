#!/usr/bin/env python
"""
Discover all signal datacards under <out-dir>/Datacards_<tag>/, group them by
(proc, ctau, mass), and submit one Condor job per hypothesis.

Cards are merged locally by combineCards.py before submission (requires the
CMSSW_14_1_0_pre4 environment to be active when running this script).
The combine binary and libHiggsAnalysisCombinedLimit.so are shipped via
transfer_input_files so worker nodes do not need /uscms/home or /uscms_data.

Prerequisites
  - makeLimitsInputROOT.py must have been run for all years + channels so that
    Datacards_<tag>/{lep,bjet}/Datacard_*.txt files exist. Pass the same --out-dir
    you gave it, otherwise this reads whatever happens to sit in this directory.
  - Run this script with CMSSW_14_1_0_pre4 + Combine sourced (cmsenv).
    combineCards.py and the combine binary must be in PATH.
    To install from scratch (on LPC EL9 node, outside apptainer):
        cmsrel CMSSW_14_1_0_pre4
        cd CMSSW_14_1_0_pre4/src && cmsenv
        git clone https://github.com/cms-analysis/HiggsAnalysis-CombinedLimit.git HiggsAnalysis/CombinedLimit
        scram b -j8

Usage
  python submitCombine.py --tag 4bin --out-dir DIR --method asymptotic   # all signals
  python submitCombine.py --tag 4bin --out-dir DIR --subset VHToSSTodddd,mfv_neu   # selected processes
  python submitCombine.py --tag 4bin --out-dir DIR --dry-run             # list, don't submit
  python submitCombine.py --tag 4bin --out-dir DIR --skip-existing       # skip completed
  Run asymptotic before hybridnew, it uses the asymptotic result to set rMax.
"""
import os
import sys
import glob
import stat
import argparse
import subprocess

HERE         = os.path.dirname(os.path.abspath(__file__))
DATACARD_DIR = os.path.join(HERE, "Datacards")
COMBINE_OUT  = os.path.join(HERE, "CombineOutput")
CONDOR_DIR   = os.path.join(HERE, "CombineCondor")

def _apply_tag(tag, base=None):
    """Redirect all I/O directories to tagged variants (e.g. tag='4bin').

    base defaults to this directory, but should be the same --out-dir that was given to
    makeLimitsInputROOT.py, otherwise this reads a different set of datacards than the
    one that was just produced.
    """
    global DATACARD_DIR, COMBINE_OUT, CONDOR_DIR
    if base is None:
        base = HERE
    DATACARD_DIR = os.path.join(base, "Datacards_%s"    % tag)
    COMBINE_OUT  = os.path.join(base, "CombineOutput_%s" % tag)
    CONDOR_DIR   = os.path.join(base, "CombineCondor_%s" % tag)

COMBINE_TARBALL  = os.environ.get(
    "COMBINE_TARBALL",
    "/uscms_data/d3/gdecastr/work/combine_env.tar.gz",
)
# CMSSW_14_1_0 (final release) is in CVMFS and has the same ABI as pre4.
# Worker nodes only bind /cvmfs, so we set up the environment from there.
CVMFS_CMSSW14    = "/cvmfs/cms.cern.ch/el9_amd64_gcc12/cms/cmssw/CMSSW_14_1_0/src"

YEARS    = ("20161", "20162", "2017", "2018")
YEARS_VBF = ("20161", "20162")
CHANNELS = ("lep", "bjet")

# ---------------------------------------------------------------------------
# Per-job shell scripts
# ---------------------------------------------------------------------------

# AsymptoticLimits: analytic CLs, fast (~5s), produces bands + median.
# Output: higgsCombine{sig}.AsymptoticLimits.mH120.root + combine.log
_ASYMPTOTIC_CMD = "combine -M AsymptoticLimits {workspace} --name {sig_id} --run blind -v 0"

_JOB_SH_ASYMPTOTIC = """\
#!/bin/bash
set -e
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd {cvmfs_cmssw14}
eval $(scramv1 runtime -sh)
cd /srv
tar xf combine_env.tar.gz
export PATH=/srv/combine_env/bin:$PATH
export LD_LIBRARY_PATH=/srv/combine_env/lib:$LD_LIBRARY_PATH

SIG={sig_id}
echo "=== AsymptoticLimits: $SIG ==="
{combine_cmd} 2>&1 | tee combine.log
echo "=== Done: $SIG ==="
"""

# HybridNew: single Asimov (-t -1) run; blinded analysis so data = background.
_JOB_SH_HYBRIDNEW = """\
#!/bin/bash
set -e
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd {cvmfs_cmssw14}
eval $(scramv1 runtime -sh)
cd /srv
tar xf combine_env.tar.gz
export PATH=/srv/combine_env/bin:$PATH
export LD_LIBRARY_PATH=/srv/combine_env/lib:$LD_LIBRARY_PATH

SIG={sig_id}
echo "=== HybridNew Asimov expected: $SIG ==="
combine -M HybridNew --frequentist --testStat LHC \\
    -T 20000 --fork 2 -t -1 -s 1234 \\
    --rMax {rmax} --rAbsAcc 0 \\
    --name $SIG \\
    workspace_$SIG.root -v 0
echo "=== Done: $SIG ==="
"""

# ---------------------------------------------------------------------------
# Condor JDL templates (one per method)
# ---------------------------------------------------------------------------

_JDL_ASYMPTOTIC = """\
universe                = vanilla
executable              = {job_sh}
initialdir              = {work_dir}
output                  = {log_pfx}.out
error                   = {log_pfx}.err
log                     = {log_pfx}.log
request_cpus            = 1
request_memory          = 2000MB
+DesiredOS              = "EL9"
should_transfer_files   = YES
when_to_transfer_output = ON_EXIT
transfer_input_files    = {combine_tarball},{workspace}
transfer_output_files   = higgsCombine{sig_id}.AsymptoticLimits.mH120.root,combine.log
queue 1
"""

_JDL_HYBRIDNEW = """\
universe                = vanilla
executable              = {job_sh}
initialdir              = {work_dir}
output                  = {log_pfx}.out
error                   = {log_pfx}.err
log                     = {log_pfx}.log
request_cpus            = 2
request_memory          = 4000MB
+DesiredOS              = "EL9"
should_transfer_files   = YES
when_to_transfer_output = ON_EXIT
transfer_input_files    = {combine_tarball},{workspace}
transfer_output_files   = higgsCombine{sig_id}.HybridNew.mH120.1234.root
queue 1
"""

# Keep _JOB_SH / _JDL as aliases for backward compatibility
_JOB_SH = _JOB_SH_HYBRIDNEW
_JDL    = _JDL_HYBRIDNEW


def _read_asymptotic_exp(sig_id):
    """Return median expected limit (quantile=0.5) from AsymptoticLimits ROOT file, or None."""
    root_fn = os.path.join(COMBINE_OUT, sig_id,
                           "higgsCombine%s.AsymptoticLimits.mH120.root" % sig_id)
    if not os.path.exists(root_fn):
        return None
    try:
        import ROOT
        ROOT.PyConfig.IgnoreCommandLineOptions = True
        ROOT.gROOT.SetBatch(True)
        f = ROOT.TFile.Open(root_fn)
        if not f or f.IsZombie():
            return None
        t = f.Get("limit")
        if not t:
            f.Close()
            return None
        for _ in t:
            if abs(float(t.quantileExpected) - 0.5) < 0.01:
                val = float(t.limit)
                f.Close()
                return val
        f.Close()
    except Exception:
        pass
    return None


def _makedirs(path):
    if not os.path.exists(path):
        os.makedirs(path)


def _signal_rate(card):
    proc_ids, rates = [], []
    with open(card) as fh:
        for line in fh:
            t = line.split()
            if not t:
                continue
            if t[0] == "process" and all(x.lstrip("-").isdigit() for x in t[1:]):
                proc_ids = [int(x) for x in t[1:]]
            elif t[0] == "rate":
                rates = [float(x) for x in t[1:]]
    return sum(r for i, r in zip(proc_ids, rates) if i <= 0)


def find_hypotheses(both_channels=False):
    """Return {sig_base: {ch_year: card_path}} for every available datacard.

    sig_base = "<proc>_tau<ctau>_M<mass>"  (no year suffix).
    ch_year  = "lep_2018", "bjet_20161", etc.

    A signal with cards in both channels gives one hypothesis per channel, <proc>_lep and <proc>_bjet.
    both_channels adds one with the cards of both channels, under the plain <proc> name.
    """
    hyps = {}
    for ch in CHANNELS:
        ch_dir = os.path.join(DATACARD_DIR, ch)
        if not os.path.isdir(ch_dir):
            continue
        prefix = "Datacard_%s_" % ch
        for fn in sorted(glob.glob(os.path.join(ch_dir, prefix + "*.txt"))):
            bn   = os.path.basename(fn).replace(".txt", "")
            rest = bn[len(prefix):]          # "VHToSSTodddd_tau1mm_M15_2018"
            parts = rest.rsplit("_", 1)
            if len(parts) != 2:
                continue
            sig_base, year = parts
            if year not in YEARS:
                continue
            hyps.setdefault(sig_base, {})
            hyps[sig_base]["%s_%s" % (ch, year)] = fn
    by_channel = {}
    for sig_base, cards in hyps.items():
        chans = set(k.split("_")[0] for k in cards)
        if len(chans) == 1:
            by_channel[sig_base] = cards
            continue
        proc, rest = sig_base.split("_tau", 1)
        for ch in chans:
            by_channel["%s_%s_tau%s" % (proc, ch, rest)] = {k: v for k, v in cards.items() if k.startswith(ch + "_")}
        if both_channels:
            by_channel[sig_base] = cards
    return by_channel


def _build_workspace(sig_id, cards, dry_run, need_combine=False):
    """Merge the era cards and build the workspace locally (submit node has NFS access).
    Returns the workspace path, or None on failure."""
    work_dir   = os.path.join(COMBINE_OUT, sig_id)
    condor_dir = os.path.join(CONDOR_DIR,  sig_id)
    _makedirs(work_dir)
    _makedirs(condor_dir)

    card_args     = " ".join("%s=%s" % (k, v) for k, v in sorted(cards.items()))
    combined_card = os.path.join(condor_dir, "combined_%s.txt" % sig_id)
    workspace     = os.path.join(condor_dir, "workspace_%s.root" % sig_id)
    if not dry_run:
        import shutil
        for tool in ("combineCards.py", "text2workspace.py") + (("combine",) if need_combine else ()):
            if not shutil.which(tool):
                print("ERROR: %s not in PATH; cannot build workspace for %s -- skipping" % (tool, sig_id))
                return None
        if list(cards) == ["card"]:
            shutil.copyfile(cards["card"], combined_card)
            ret = 0
        else:
            ret = subprocess.call("combineCards.py %s > %s" % (card_args, combined_card), shell=True)
        if ret != 0:
            print("WARNING: combineCards.py failed for %s -- skipping" % sig_id)
            return None
        ret = subprocess.call(
            "text2workspace.py %s -m 125 -o %s" % (combined_card, workspace), shell=True)
        if ret != 0:
            print("WARNING: text2workspace.py failed for %s -- skipping" % sig_id)
            return None
    return workspace


def _write_job(sig_id, cards, dry_run, method="hybridnew", local=False):
    work_dir   = os.path.join(COMBINE_OUT, sig_id)
    condor_dir = os.path.join(CONDOR_DIR,  sig_id)
    workspace  = _build_workspace(sig_id, cards, dry_run, need_combine=local)
    if workspace is None:
        return False

    job_sh  = os.path.join(condor_dir, "run.sh")
    log_pfx = os.path.join(condor_dir, "job")
    jdl_fn  = os.path.join(condor_dir, "submit.jdl")

    if method == "asymptotic":
        with open(job_sh, "w") as fh:
            fh.write(_JOB_SH_ASYMPTOTIC.format(
                cvmfs_cmssw14 = CVMFS_CMSSW14,
                sig_id        = sig_id,
                combine_cmd   = _ASYMPTOTIC_CMD.format(workspace="workspace_%s.root" % sig_id, sig_id=sig_id),
            ))
        os.chmod(job_sh, stat.S_IRWXU | stat.S_IRGRP | stat.S_IXGRP | stat.S_IROTH | stat.S_IXOTH)
        with open(jdl_fn, "w") as fh:
            fh.write(_JDL_ASYMPTOTIC.format(
                job_sh          = job_sh,
                work_dir        = work_dir,
                log_pfx         = log_pfx,
                combine_tarball = COMBINE_TARBALL,
                workspace       = workspace,
                sig_id          = sig_id,
            ))
    else:
        asymp_exp = _read_asymptotic_exp(sig_id)
        if asymp_exp and asymp_exp > 0:
            rmax = 10.0 * asymp_exp  # no floor: at r=10*expected, CLs~0 and fork 2 is stable
        else:
            rmax = 20.0  # fallback for signals with no asymptotic log
        with open(job_sh, "w") as fh:
            fh.write(_JOB_SH_HYBRIDNEW.format(
                cvmfs_cmssw14 = CVMFS_CMSSW14,
                sig_id        = sig_id,
                rmax          = rmax,
            ))
        os.chmod(job_sh, stat.S_IRWXU | stat.S_IRGRP | stat.S_IXGRP | stat.S_IROTH | stat.S_IXOTH)
        with open(jdl_fn, "w") as fh:
            fh.write(_JDL_HYBRIDNEW.format(
                job_sh          = job_sh,
                work_dir        = work_dir,
                log_pfx         = log_pfx,
                combine_tarball = COMBINE_TARBALL,
                workspace       = workspace,
                sig_id          = sig_id,
            ))

    if dry_run:
        print("  [dry-run] %s  (%d cards: %s)" % (sig_id, len(cards), ", ".join(sorted(cards))))
    elif local:
        ret = subprocess.call(_ASYMPTOTIC_CMD.format(workspace=workspace, sig_id=sig_id) + " > combine.log 2>&1",
                              shell=True, cwd=work_dir)
        if ret != 0:
            print("WARNING: combine failed for %s -- see %s" % (sig_id, os.path.join(work_dir, "combine.log")))
            return False
        print("  [local] %s done" % sig_id)
    else:
        ret = subprocess.call("condor_submit " + jdl_fn, shell=True)
        if ret != 0:
            print("WARNING: condor_submit returned %d for %s" % (ret, sig_id))
            return False


# ---------------------------------------------------------------------------
# HybridNew expected bands from a grid of r values
# ---------------------------------------------------------------------------
# Toys are generated at fixed r values spanning the asymptotic band, then the five expected quantiles are
# read off the merged grid with --expectedFromGrid. The analysis is blinded and the cards carry dummy
# observations, so the frequentist nuisance fit and the --expectedFromGrid step both use a background-only
# Asimov dataset as "data" (-D), made once per hypothesis.

_GRID_QUANTILES = (0.025, 0.16, 0.5, 0.84, 0.975)

_JOB_SH_GRID = """\
#!/bin/bash
set -e
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd {cvmfs_cmssw14}
eval $(scramv1 runtime -sh)
cd /srv
tar xf combine_env.tar.gz
export PATH=/srv/combine_env/bin:$PATH
export LD_LIBRARY_PATH=/srv/combine_env/lib:$LD_LIBRARY_PATH

IDX=$1
R=$2
SEED=$3
echo "=== HybridNew grid point $IDX r=$R seed=$SEED: {sig_id} ==="
combine -M HybridNew --LHCmode LHC-limits --singlePoint $R --saveToys --saveHybridResult --fullBToys \\
    -T {toys} -s $SEED --clsAcc 0 --rMax {rmax} -D {asimov}:toys/toy_asimov \\
    -n {sig_id}_p$IDX workspace_{sig_id}.root -v 0
echo "=== Done ==="
"""

_JDL_GRID = """\
universe                = vanilla
executable              = {job_sh}
arguments               = $(idx) $(r) $(seed)
initialdir              = {work_dir}
output                  = {log_pfx}_$(idx)_$(seed).out
error                   = {log_pfx}_$(idx)_$(seed).err
log                     = {log_pfx}.log
request_cpus            = 1
request_memory          = 2000MB
+DesiredOS              = "EL9"
should_transfer_files   = YES
when_to_transfer_output = ON_EXIT
transfer_input_files    = {combine_tarball},{workspace},{asimov_path}
transfer_output_files   = higgsCombine{sig_id}_p$(idx).HybridNew.mH120.$(seed).root
queue idx,r,seed from {params}
"""


def _read_asymptotic_all(sig_id):
    """All expected quantiles {q: r} from the AsymptoticLimits output, or None."""
    root_fn = os.path.join(COMBINE_OUT, sig_id, "higgsCombine%s.AsymptoticLimits.mH120.root" % sig_id)
    if not os.path.exists(root_fn):
        return None
    import ROOT
    ROOT.PyConfig.IgnoreCommandLineOptions = True
    ROOT.gROOT.SetBatch(True)
    f = ROOT.TFile.Open(root_fn)
    t = f.Get("limit") if f and not f.IsZombie() else None
    out = {}
    if t:
        for _ in t:
            q = round(float(t.quantileExpected), 3)
            if q > 0:
                out[q] = float(t.limit)
    if f:
        f.Close()
    return out if len(out) == len(_GRID_QUANTILES) else None


def grid_points(asym, n_points, lo_f=0.5, hi_f=1.5):
    """Log-spaced r values from lo_f times the -2 sigma limit to hi_f times the +2 sigma limit."""
    import numpy as np
    lo, hi = lo_f * min(asym.values()), hi_f * max(asym.values())
    return [float("%.4g" % r) for r in np.logspace(np.log10(lo), np.log10(hi), n_points)]


def submit_grid(sig_id, cards, dry_run, n_points, toys, jobs_per_point, lo_f=0.5, hi_f=1.5):
    asym = _read_asymptotic_all(sig_id)
    if asym is None:
        print("SKIP %s: no AsymptoticLimits output with all five quantiles (run --method asymptotic first)" % sig_id)
        return False
    work_dir   = os.path.join(COMBINE_OUT, sig_id)
    condor_dir = os.path.join(CONDOR_DIR,  sig_id)
    workspace  = _build_workspace(sig_id, cards, dry_run, need_combine=True)
    if workspace is None:
        return False
    asimov = "higgsCombine%s_asimov.GenerateOnly.mH120.123456.root" % sig_id
    asimov_path = os.path.join(condor_dir, asimov)
    if not dry_run:
        ret = subprocess.call("combine -M GenerateOnly -t -1 --saveToys --expectSignal 0 -n %s_asimov %s -v 0"
                              % (sig_id, workspace), shell=True, cwd=condor_dir)
        if ret != 0 or not os.path.exists(asimov_path):
            print("WARNING: Asimov generation failed for %s -- skipping" % sig_id)
            return False

    rs = grid_points(asym, n_points, lo_f, hi_f)
    params = os.path.join(condor_dir, "grid_params.txt")
    with open(params, "w") as fh:
        for i, r in enumerate(rs):
            for j in range(jobs_per_point):
                fh.write("%d %s %d\n" % (i, r, 1000 + 100 * i + j))
    job_sh  = os.path.join(condor_dir, "run_grid.sh")
    jdl_fn  = os.path.join(condor_dir, "submit_grid.jdl")
    with open(job_sh, "w") as fh:
        fh.write(_JOB_SH_GRID.format(cvmfs_cmssw14=CVMFS_CMSSW14, sig_id=sig_id, toys=toys, asimov=asimov,
                                     rmax="%.4g" % (1.01 * rs[-1])))
    os.chmod(job_sh, stat.S_IRWXU | stat.S_IRGRP | stat.S_IXGRP | stat.S_IROTH | stat.S_IXOTH)
    with open(jdl_fn, "w") as fh:
        fh.write(_JDL_GRID.format(job_sh=job_sh, work_dir=work_dir, log_pfx=os.path.join(condor_dir, "grid"),
                                  combine_tarball=COMBINE_TARBALL, workspace=workspace, asimov_path=asimov_path,
                                  sig_id=sig_id, params=params))
    n_jobs = len(rs) * jobs_per_point
    if dry_run:
        print("  [dry-run] %s: %d grid points r = %s ... %s, %d jobs x %d toys"
              % (sig_id, len(rs), rs[0], rs[-1], n_jobs, toys))
        return True
    ret = subprocess.call("condor_submit " + jdl_fn, shell=True)
    if ret != 0:
        print("WARNING: condor_submit returned %d for %s" % (ret, sig_id))
        return False
    print("  %s: %d jobs submitted (r = %s ... %s)" % (sig_id, n_jobs, rs[0], rs[-1]))
    return True


def collect_grid(sig_id):
    """Merge the grid toys and write the five expected quantiles to
    CombineOutput/<sig_id>/higgsCombine<sig_id>.HybridNew.mH120.quantiles.root."""
    work_dir   = os.path.join(COMBINE_OUT, sig_id)
    condor_dir = os.path.join(CONDOR_DIR,  sig_id)
    params = os.path.join(condor_dir, "grid_params.txt")
    if not os.path.exists(params):
        print("SKIP %s: no grid submitted" % sig_id)
        return False
    expected = [l.split() for l in open(params) if l.strip()]
    outs = [os.path.join(work_dir, "higgsCombine%s_p%s.HybridNew.mH120.%s.root" % (sig_id, i, seed))
            for i, _, seed in expected]
    missing = [o for o in outs if not os.path.exists(o)]
    if missing:
        print("SKIP %s: %d of %d grid jobs have no output yet" % (sig_id, len(missing), len(outs)))
        return False
    grid_fn = os.path.join(work_dir, "grid_%s.root" % sig_id)
    if subprocess.call("hadd -f %s %s > /dev/null" % (grid_fn, " ".join(outs)), shell=True) != 0:
        print("WARNING: hadd of the grid failed for %s" % sig_id)
        return False
    workspace = os.path.join(condor_dir, "workspace_%s.root" % sig_id)
    asimov = os.path.join(condor_dir, "higgsCombine%s_asimov.GenerateOnly.mH120.123456.root" % sig_id)
    rmax = "%.4g" % (1.01 * max(float(r) for _, r, _ in expected))
    for old in glob.glob(os.path.join(work_dir, "higgsCombine%s_q.HybridNew.mH120.quant*.root" % sig_id)):
        os.remove(old)
    for q in _GRID_QUANTILES:
        ret = subprocess.call("combine -M HybridNew --LHCmode LHC-limits --readHybridResults --grid=%s "
                              "--expectedFromGrid %s --rMax %s --rAbsAcc 0 --rRelAcc 0.001 -D %s:toys/toy_asimov "
                              "-n %s_q %s -v 0 > /dev/null 2>&1"
                              % (grid_fn, q, rmax, asimov, sig_id, workspace), shell=True, cwd=work_dir)
        if ret != 0:
            print("WARNING: --expectedFromGrid %s failed for %s" % (q, sig_id))
            return False
    qfiles = sorted(glob.glob(os.path.join(work_dir, "higgsCombine%s_q.HybridNew.mH120.quant*.root" % sig_id)))
    if len(qfiles) != len(_GRID_QUANTILES):
        print("WARNING: expected %d quantile files for %s, found %d" % (len(_GRID_QUANTILES), sig_id, len(qfiles)))
        return False
    import ROOT
    found = []
    for fn in qfiles:
        f = ROOT.TFile.Open(fn)
        t = f.Get("limit") if f and not f.IsZombie() else None
        found += [round(float(e.quantileExpected), 3) for e in t if e.limit > 0] if t else []
        if f:
            f.Close()
    missing = [q for q in _GRID_QUANTILES if not any(abs(q - x) < 0.01 for x in found)]
    if missing:
        print("WARNING: no limit for quantiles %s of %s (combine wrote empty results)" % (missing, sig_id))
        return False
    out = os.path.join(work_dir, "higgsCombine%s.HybridNew.mH120.quantiles.root" % sig_id)
    if subprocess.call("hadd -f %s %s > /dev/null" % (out, " ".join(qfiles)), shell=True) != 0:
        return False
    print("  %s: quantiles written to %s" % (sig_id, out))
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--subset",  default=None,
                    help="Comma-separated process names to include, e.g. VHToSSTodddd,mfv_neu")
    ap.add_argument("--dry-run", action="store_true",
                    help="Write job files but do not call condor_submit")
    ap.add_argument("--skip-existing", action="store_true",
                    help="Skip hypotheses that already have output for the chosen method")
    ap.add_argument("--limit", type=int, default=None,
                    help="Submit at most N jobs (for testing)")
    ap.add_argument("--sig-id", default=None,
                    help="Submit only this exact hypothesis (e.g. mfv_neu_tau001000um_M0400)")
    ap.add_argument("--tag", default=None,
                    help="Redirect I/O to tagged directories, e.g. --tag 4bin uses Datacards_4bin/, CombineOutput_4bin/, CombineCondor_4bin/")
    ap.add_argument("--out-dir", default=None,
                    help="Base folder holding the tagged directories. Give the same --out-dir "
                         "used for makeLimitsInputROOT.py. Defaults to this ForLimits directory.")
    ap.add_argument("--method", default="hybridnew", choices=["hybridnew", "asymptotic", "hybridgrid"],
                    help="hybridnew (single Asimov median, default), asymptotic, or hybridgrid "
                         "(HybridNew toys on an r grid for the median and the 1/2 sigma bands)")
    ap.add_argument("--stage", default="submit", choices=["submit", "collect"],
                    help="hybridgrid only: submit the grid jobs, or collect them into the five quantiles")
    ap.add_argument("--sig-list", default=None,
                    help="File with one sig_id per line; only these hypotheses are used")
    ap.add_argument("--grid-points", type=int, default=16, help="hybridgrid: r values per hypothesis")
    ap.add_argument("--toys", type=int, default=1000, help="hybridgrid: toys per job")
    ap.add_argument("--jobs-per-point", type=int, default=2, help="hybridgrid: jobs (seeds) per r value")
    ap.add_argument("--grid-lo", type=float, default=0.5, help="hybridgrid: lowest r = grid-lo x asymptotic -2 sigma")
    ap.add_argument("--grid-hi", type=float, default=1.5, help="hybridgrid: highest r = grid-hi x asymptotic +2 sigma")
    ap.add_argument("--cards-dir", default=None,
                    help="Ready-made cards, one <sig_id>.txt per hypothesis (e.g. from makeHighHTCombCards.py), "
                         "used as they are instead of the cards under Datacards")
    ap.add_argument("--both-channels", action="store_true",
                    help="Also fit signals that have cards in both channels with the two channels together "
                         "(ttH, and the merged Higgs cards of mergeHiggsCards.py)")
    ap.add_argument("--local", action="store_true",
                    help="Run combine here instead of submitting to Condor (asymptotic only)")
    args = ap.parse_args()

    if args.local and args.method != "asymptotic":
        raise SystemExit("--local only supports --method asymptotic")

    if args.out_dir:
        args.out_dir = os.path.abspath(args.out_dir)
    if args.tag:
        _apply_tag(args.tag, base=args.out_dir)
    elif args.out_dir:
        raise SystemExit("--out-dir only has an effect together with --tag")

    if not args.cards_dir and not os.path.isdir(DATACARD_DIR):
        raise SystemExit("No datacard directory at %s. Point --out-dir at the same base you "
                         "gave makeLimitsInputROOT.py." % DATACARD_DIR)

    if not args.dry_run:
        for path in (COMBINE_TARBALL, CVMFS_CMSSW14):
            if not os.path.exists(path):
                print("ERROR: required path not found: %s" % path)
                sys.exit(1)

    subset = set(args.subset.split(",")) if args.subset else None
    sig_list = set(l.strip() for l in open(args.sig_list) if l.strip()) if args.sig_list else None
    if args.cards_dir:
        hyps = dict((fn[:-4], {"card": os.path.join(os.path.abspath(args.cards_dir), fn)})
                    for fn in os.listdir(args.cards_dir) if fn.endswith(".txt"))
    else:
        hyps = find_hypotheses(args.both_channels)

    if not hyps:
        print("No datacards found under %s" % DATACARD_DIR)
        sys.exit(1)

    selected = []
    for sig_id in sorted(hyps):
        proc = sig_id.split("_tau")[0]
        base, _, ch = proc.rpartition("_")
        if args.sig_id and sig_id != args.sig_id:
            continue
        if subset and proc not in subset and not (ch in CHANNELS and base in subset):
            continue
        if sig_list is not None and sig_id not in sig_list:
            continue
        selected.append(sig_id)

    incomplete = {}
    for sig_id in ([] if args.cards_dir else selected):
        eras = YEARS_VBF if sig_id.startswith("VBFHToSS") else YEARS
        have = set(hyps[sig_id])
        need = set("%s_%s" % (ch, era) for ch in set(k.split("_")[0] for k in have) for era in eras)
        if have != need:
            incomplete[sig_id] = (sorted(need - have), sorted(have - need))
    if incomplete:
        for sig_id, (missing, extra) in sorted(incomplete.items()):
            print("ERROR: %s has eras missing %s, unexpected %s" % (sig_id, missing, extra))
        raise SystemExit("%d hypotheses do not have a datacard for every era; nothing submitted"
                         % len(incomplete))

    no_signal = [s for s in selected if sum(_signal_rate(c) for c in hyps[s].values()) <= 0]
    if no_signal:
        print("Skipping %d hypotheses with zero signal in every era (no sensitivity):" % len(no_signal))
        for sig_id in no_signal:
            print("  %s" % sig_id)
        selected = [s for s in selected if s not in no_signal]

    if args.method == "hybridgrid":
        n = 0
        for sig_id in selected:
            if args.stage == "collect":
                ok = collect_grid(sig_id)
            else:
                ok = submit_grid(sig_id, hyps[sig_id], args.dry_run, args.grid_points, args.toys, args.jobs_per_point,
                                 args.grid_lo, args.grid_hi)
            n += bool(ok)
        print("\n%d of %d hypotheses %s" % (n, len(selected), "collected" if args.stage == "collect" else "submitted"))
        return

    n = 0
    n_skip = 0
    for sig_id in selected:
        if args.skip_existing:
            if args.method == "asymptotic":
                out_fn = os.path.join(COMBINE_OUT, sig_id,
                                      "higgsCombine%s.AsymptoticLimits.mH120.root" % sig_id)
            else:
                out_fn = os.path.join(COMBINE_OUT, sig_id,
                                      "higgsCombine%s.HybridNew.mH120.1234.root" % sig_id)
            if os.path.exists(out_fn):
                n_skip += 1
                continue
        if _write_job(sig_id, hyps[sig_id], args.dry_run, method=args.method, local=args.local) is not False:
            n += 1
        if args.limit and n >= args.limit:
            break

    if n_skip:
        print("Skipped %d already-completed hypotheses (--skip-existing)" % n_skip)

    status = ("queued (dry-run, job files written)" if args.dry_run
              else "run locally" if args.local else "submitted to Condor")
    print("\n%d hypotheses %s" % (n, status))


if __name__ == "__main__":
    main()
