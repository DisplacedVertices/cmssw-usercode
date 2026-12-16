MFV Displaced Vertex -- Limit Setting
======================================

Two environments needed:
  - CMSSW_10_6_48 (el7/apptainer) for datacard making
  - CMSSW_14_1_0_pre4 (el9, native) for combine


FIRST-TIME COMBINE SETUP (only once, on an el9 node)
-----------------------------------------------------
Build CMSSW + CombinedLimit:

    cmsrel CMSSW_14_1_0_pre4
    cd CMSSW_14_1_0_pre4/src && cmsenv
    git clone https://github.com/cms-analysis/HiggsAnalysis-CombinedLimit.git HiggsAnalysis/CombinedLimit
    scram b -j8

Then build the tarball that gets shipped to Condor workers:

    # from ForLimits/, with CMSSW_14_1_0_pre4 cmsenv active:
    bash make_combine_tarball.sh

This writes combine_env.tar.gz one level above CMSSW_BASE.
submitCombine.py picks it up from $COMBINE_TARBALL, falling back to a default path in
submitCombine.py -- export the variable rather than editing the file.


MAKING DATACARDS (el7 apptainer, CMSSW_10_6_48)
------------------------------------------------
Get into the el7 container first. --bind /uscms_data is required, without it nothing under
nobackup resolves inside the container:

    /cvmfs/cms.cern.ch/common/cmssw-el7 --bind /uscms_data -- bash
    source /cvmfs/cms.cern.ch/cmsset_default.sh
    cd <your CMSSW_10_6_48>/src && eval `scramv1 runtime -sh`
    cd JMTucker/MFVNeutralino/test/ForLimits

Note that inside the container you have to use the real /uscms_data/d3/<user>/... paths;
the ~/nobackup symlink does not resolve there.

Run makeLimitsInputROOT.py for each year/channel combo. Three paths are required on
every run -- nothing in limits_config.yaml points at anyone's personal area, so there
are no defaults to accidentally inherit and nothing to overwrite in someone else's
directory:

    --minitree-dir       signal MiniTrees for the channel you are running
    --bkg-template-dir   background templates for that channel
    --out-dir            base output folder

Under --out-dir you get LimitsInput_4bin/<channel>/ (ROOT histograms) and
Datacards_4bin/<channel>/ (combine .txt cards). Both are created if missing.

    python makeLimitsInputROOT.py --year 2018 --channel lep \
        --minitree-dir     /uscms_data/d3/gdecastr/crabdirs/MiniTree_tag004Lepm6 \
        --bkg-template-dir /path/to/templates \
        --out-dir          /path/to/output

    bash run_limits_bjet_allyears.sh /uscms_data/d3/gdecastr/crabdirs/MiniTree_tag004BvetoLHTm6 <bkg-template-dir> <out-dir>  # bjet, all years

Signals are the files in tag004m6_signal_minitrees.txt under --minitree-dir, so pass the folder exactly as written there. To use a different list, pass --minitree-list <file>.

Displacement (bjet) cards also get two calo-jet uncertainties for the displaced-dijet offline cuts: CMS_EXO24035_calojet_jes_13TeV (calo jets scaled by +-10%) and CMS_EXO24035_calojet_jer_13TeV (calo jets smeared with 2 sigma_JER and 2 s_JER - 1). Each is the per-era 2-vertex signal yield in the matching mfvMiniTreeCalo* tree over the yield in mfvMiniTree. Every MC MiniTree carries those trees (MiniTree_cff.py). MiniTrees made before they existed make the script stop with an error; set calo_jet_variations: false in limits_config.yaml only if you really want cards without these two uncertainties.

--bkg-template-dir holds the background templates named in limits_config.yaml (background: filename, hist), currently ULV30Lepm_5track_background_template_One2Two_20261210.root and ULV30BvetoLHTm_5track_background_template_One2Two_20261210.root, each with one histogram, h_bkg: the 4 bins and their stat errors, with contents divided by the bin width (per_bin_width: true). The normalization (Run 2 5x5 prediction and its per-era split) goes in template_norms in sig_and_bkg_configs.py.

The rest of limits_config.yaml (bins, observations, default year/channel, file names) is shared config and normally does not need editing. The 4-bin setup is [0, 0.1, 0.4, 2.0, 4.0] cm and is the default.

VH sums ZH, W+H, W-H and ggZH, so a VH point missing any of them is an error. ggZH-only lifetimes are skipped with a message.


RUNNING COMBINE (el9, CMSSW_14_1_0_pre4)
-----------------------------------------
Always run asymptotic first -- HybridNew uses the asymptotic result to set rMax.

    python submitCombine.py --tag 4bin --method asymptotic --out-dir /path/to/output
    python submitCombine.py --tag 4bin --method hybridnew  --out-dir /path/to/output

--out-dir must be the same one you gave makeLimitsInputROOT.py. Leave it off only if you
wrote the cards into this ForLimits directory.

Useful flags:
  --dry-run          write job files but don't submit
  --skip-existing    skip hypotheses that already have output
  --subset VHToSSTodddd,mfv_neu   only submit these processes
  --sig-id VHToSSTodddd_tau1mm_M15   only submit this one hypothesis
  --limit 5          cap at N jobs (good for testing)

The --tag 4bin flag routes everything through Datacards_4bin/, CombineOutput_4bin/, CombineCondor_4bin/.
Those are looked for in this directory unless you pass --out-dir, which must be the same
--out-dir you gave makeLimitsInputROOT.py, otherwise combine runs on a different set of cards.


COMBINING THE HIGGS MODES (el9, CMSSW_14_1_0_pre4)
---------------------------------------------------
All modes of a channel share the same background: VH and ttH in the lepton channel, ggH, VBF and ttH in the displacement channel. combineCards.py on its own would count that background once per mode, so merge the modes first and then fit:

    python3 mergeHiggsCards.py --tag 4bin --out-dir /path/to/output
    python3 submitCombine.py --tag 4bin --method asymptotic --both-channels --subset HToSSTo4d,HToSSTo4b,ttHToSSTo4d,ttHToSSTo4b --out-dir /path/to/output

You get HToSSTo4d_lep (VH + ttH), HToSSTo4d_bjet (ggH + VBF + ttH), HToSSTo4d (everything) and ttHToSSTo4d (ttH in both channels), and the same for 4b. The limit is on B(H->SS) in units of 1%, like for the single modes.

Only points where every mode has a card are merged. Ask for another one with --points, for example --points 4d_tau10mm_M55, which has no VBF sample; the script says which modes it leaves out.

For the limits with their bands, run the toys on an r grid after the asymptotic step, then collect them. The combined fit is slow (about 50 minutes per 1000 toys), so the 5000 toys at each r value are split into 5 jobs:

    python3 submitCombine.py --tag 4bin --method hybridgrid --both-channels --subset HToSSTo4d,HToSSTo4b --grid-points 24 --toys 1000 --jobs-per-point 5 --out-dir /path/to/output
    python3 submitCombine.py --tag 4bin --method hybridgrid --stage collect --both-channels --subset HToSSTo4d,HToSSTo4b --out-dir /path/to/output

plotHiggsCombination.py makes the figure that goes next to the per-mode overlay: the best lepton-triggered and the best displacement-triggered single mode (from --single-out, the per-mode run) against the combination (--comb-out), with the published limits.


COMBINING WITH THE HIGH-HT SEARCH (el9, CMSSW_14_1_0_pre4)
-----------------------------------------------------------
Combines our displacement-triggered RPV limits with EXO-19-013 for t~ -> d dbar (mfv_stopdbardbar) and g~/chi~0 -> tbs (mfv_neu) at the 38 points both searches simulated: M = 300-800 GeV and ctau = 0.1-30 mm. Both normalize the signal to 1 fb, so r is sigma x B^2 in fb.

Their cards are not in the repo. They are the published EXO-19-013 cards, the DATACARD: lines at the top of crab_signal_-<isample>/combine_output_1.txt.gz in /store/group/lpcdisplacedvertices/joeyr/EXO-19-013_combine_outputs/combine_output_run2_June2021.tar.gz. Four points were never in a published run (30 mm at 400 and 600 GeV, 2017-2018 only); those were made with their own datacard.py, which reproduces all the published cards exactly. A copy of all 38, one <point>.txt each, with the source of each in provenance.csv, is in /uscms_data/d3/gdecastr/work/LimitsRun_2026-12-15_HighHTCombination/theirs.

    python3 makeHighHTCombCards.py --ours /path/to/output/Datacards_4bin/bjet --theirs /path/to/their/cards --out /path/to/output/HighHTCards
    python3 submitCombine.py --cards-dir /path/to/output/HighHTCards --tag highht --out-dir /path/to/output --method asymptotic --local
    python3 submitCombine.py --cards-dir /path/to/output/HighHTCards --tag highht --out-dir /path/to/output --method hybridgrid --grid-points 24 --toys 5000 --jobs-per-point 1 --grid-hi 3.0
    python3 submitCombine.py --cards-dir /path/to/output/HighHTCards --tag highht --out-dir /path/to/output --method hybridgrid --stage collect

makeHighHTCombCards.py writes three cards per point: <point>_ours (our four era cards), <point>_theirs (their card as published) and <point>_comb. In the combined card:
- their observations are set to 0, like ours, so everything stays blind; their card alone keeps its published counts, but only the background-only Asimov is ever fitted.
- our signal is scaled by (1 - f) in each era, and one lnN, CMS_EXO24035_highHT_overlap, of size f sits on it. f is the share of our selected signal that their HT selection would also accept, because they used legacy jets and our HT veto uses UL jets. It comes from matching HT-triggered data events between the two reconstructions, and is stored per point and era in HighHTCombination/overlap_fractions.csv.
- their signal uncertainty is one lnN per era (sig6, sig7, sig8) that sums all their sources. Its largest piece is their TrackMover vertex uncertainty, so all three lines are moved onto our CMS_EXO24035_vtx_reco_TM_13TeV line and become one parameter with it. This is the conservative choice: it also ties their smaller pieces and their three eras to our TrackMover term, which weakens the combined limit by up to about 9% at 0.1 mm and 1-2% from 1 mm up.
- their signal MC statistics (gmN sig6MC, sig7MC, sig8MC) are named per point, CMS_EXO19013_mc_stat_<point>_<1516|2017|2018>, so the combined cards of all points can be merged into one card, as the datacards repository CI does.

--cards-dir makes submitCombine.py use each card as it is (one hypothesis per <sig_id>.txt) instead of combining the era cards under Datacards. --grid-hi 3.0 widens the top of the r grid: for our cards alone at 0.1 mm the toy +2 sigma quantile comes close to the default 1.5 x the asymptotic one.

plotHighHTCombination.py makes the before/after plots, one per model and lifetime, and the stop panels of the scouting comparison:

    python3 plotHighHTCombination.py --combine-out /path/to/output/CombineOutput_highht --single-out /path/to/output/CombineOutput_4bin --scouting-dir /path/to/EXO-26-012/extracted --out-dir /path/to/plots

--single-out adds the low-HT points that have no high-HT counterpart (200 GeV, and 300 GeV at 30 mm).


PLOTTING
--------
Run inside CMSSW_14_1_0_pre4 (has scipy + matplotlib).

    python3 plotLimits.py --combine-out /path/to/output/CombineOutput_4bin \
        --out-dir /path/to/output/LimitPlots_4bin

Add --comparison-dir LimitPlots_4bin_Comparison to also make HybridNew vs Asymptotic overlays.
Add --subset VHToSSTodddd,mfv_neu to only plot specific processes.


NUISANCE TABLES
---------------
Pickle files under NuisTabStore_*/ are precomputed and read at datacard-making time.
They live in the repo, so they need no path argument. Same for the VH factorization
scale table, TheoryTables/fac_scale_shape_bins.csv -- everyone should be on the same
copy of that one.

NuisTabStore_MtrkSumpt/mtrk_sumpt_shift.csv holds CMS_EXO24035_vtx_mtrk_sumpt_13TeV per point and era group (the 5x5 signal lost when m_trk and sum pT are scaled by 0.9), with the raw 5x5 event counts; makeLimitsInputROOT.py stops if a card's count differs, because then the table was made from other MiniTrees.

To regenerate the pickles (usually not needed):

    python turn_7p4p1_to_2darr.py    # displaced trigger uncertainties (stored without their JER part, which calojet_jer replaces)
    python turn_TrkMvr_to_2darr.py   # TrackMover vertex reco uncertainties


PYTHON VERSIONS
---------------
Every .py file here is syntax-clean under both Python 2 and Python 3. In practice the
datacard stage only runs under Python 2 (CMSSW_10_6_48) because it imports JMTucker.Tools and
ROOT from there, and the stored pickles were written by Python 2 so they would need
encoding="latin1" to be read by Python 3. plotLimits.py is the part that actually runs under
Python 3 in CMSSW_14_1_0_pre4.

Keep the "from __future__ import print_function" lines, use print() calls, and avoid
Python-2-only builtins like xrange, so the files stay loadable from both sides.
