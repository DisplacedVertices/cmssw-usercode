MFV Displaced Vertex -- Limit Setting
======================================

This folder turns the signal MiniTrees and the background templates into combine datacards, runs combine on them and plots the limits. It also builds two combinations: the Higgs production modes with each other, and our displacement-triggered RPV cards with the high-HT search EXO-19-013.

There is one card per signal point, era and channel. The channel is the trigger: lep (lepton-triggered) or bjet (displacement-triggered). Each card has four bins in the sum of the two vertices' dBV. For example, Datacards_4bin/lep/Datacard_lep_VHToSSTodddd_tau1mm_M55_2018.txt is VH with H -> SS -> 4d (WH and ZH, ggZH included), m_S = 55 GeV and ctau = 1 mm, lepton-triggered, 2018.

The limits are on r, which scales the signal in the card: r is B(H->SS) in units of 1% for the Higgs signals and sigma x B^2 in fb for the RPV signals.

Everything is blind. The cards carry observations of 0 in every era (observations in limits_config.yaml), asymptotic runs with --run blind, and HybridNew takes its limits from a background-only Asimov dataset.

Two environments needed:
  - CMSSW_10_6_48 (el7/apptainer) for datacard making
  - CMSSW_14_1_0_pre4 (el9, native) for everything after: combine, the combinations, impacts and plots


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

This writes combine_env.tar.gz one level above CMSSW_BASE. submitCombine.py picks it up from $COMBINE_TARBALL, falling back to a default path in submitCombine.py -- export the variable to point it at yours.


MAKING DATACARDS (el7 apptainer, CMSSW_10_6_48)
------------------------------------------------
Get into the el7 container first. --bind /uscms_data is required, without it nothing under nobackup resolves inside the container. --bind /eos is required too, because the signal MiniTrees are on EOS:

    /cvmfs/cms.cern.ch/common/cmssw-el7 --bind /uscms_data --bind /eos -- bash
    source /cvmfs/cms.cern.ch/cmsset_default.sh
    cd <your CMSSW_10_6_48>/src && eval `scramv1 runtime -sh`
    cd JMTucker/MFVNeutralino/test/ForLimits

Note that inside the container you have to use the real /uscms_data/d3/<user>/... paths; the ~/nobackup symlink does not resolve there.

Run makeLimitsInputROOT.py once per channel. --year all makes all four eras in one call; --year 2018 makes only that one. Three paths are required on every run -- nothing in limits_config.yaml points at anyone's personal area, so there are no defaults to accidentally inherit and nothing to overwrite in someone else's directory:

    --minitree-dir       signal MiniTrees for the channel you are running
    --bkg-template-dir   background templates for that channel
    --out-dir            base output folder

Under --out-dir you get LimitsInput_4bin/<channel>/ (ROOT histograms) and Datacards_4bin/<channel>/ (combine .txt cards). Both are created if missing.

    python makeLimitsInputROOT.py --year all --channel lep \
        --minitree-dir     /eos/uscms/store/group/lpcdisplacedvertices/gdecastr/MiniTree_tag004Lepm7_signals_with_TM_corrs_merged \
        --bkg-template-dir /path/to/templates \
        --out-dir          /path/to/output

    python makeLimitsInputROOT.py --year all --channel bjet \
        --minitree-dir     /eos/uscms/store/group/lpcdisplacedvertices/gdecastr/MiniTree_tag004BvetoLHTm7_signals_with_TM_corrs_merged \
        --bkg-template-dir /path/to/templates \
        --out-dir          /path/to/output

    bash run_limits_bjet_allyears.sh <minitree-dir> <bkg-template-dir> <out-dir>  # runs the bjet call above and sets up CMSSW itself

Signals are the files in tag004m7_signal_minitrees.txt under --minitree-dir, so pass the folder exactly as written there. To use a different list, pass --minitree-list <file>. These MiniTrees carry the nominal TrackMover correction (per-vertex SF squared) in their event weights.

Displacement (bjet) cards also get two calo-jet uncertainties for the displaced-dijet offline cuts: CMS_EXO24035_calojet_jes_13TeV (calo jets scaled by +-10%) and CMS_EXO24035_calojet_jer_13TeV (calo jets smeared with 2 sigma_JER and 2 s_JER - 1). Each is the per-era 2-vertex signal yield in the matching mfvMiniTreeCalo* tree over the yield in mfvMiniTree. Every MC MiniTree carries those trees (MiniTree_cff.py). If one lacks them, the script stops with an error. Set calo_jet_variations: false in limits_config.yaml only if you really want cards without these two uncertainties.

--bkg-template-dir holds the background templates named in limits_config.yaml (background: filename, hist), currently ULV30Lepm_5track_background_template_One2Two_20261210.root and ULV30BvetoLHTm_5track_background_template_One2Two_20261210.root, each with one histogram, h_bkg: the 4 bins and their stat errors, with contents divided by the bin width (per_bin_width: true). The normalization (Run 2 5x5 prediction and its per-era split) goes in template_norms in sig_and_bkg_configs.py.

The rest of limits_config.yaml (bins, observations, default year/channel, file names) is shared config and normally does not need editing. The 4-bin setup is [0, 0.1, 0.4, 2.0, 4.0] cm and is the default.

VH sums ZH, W+H, W-H and ggZH, so a VH point missing any of them is an error. ggZH-only lifetimes are skipped with a message.


RUNNING COMBINE (el9, CMSSW_14_1_0_pre4)
-----------------------------------------
Always run asymptotic first -- HybridNew uses the asymptotic result to set its r range.

    python3 submitCombine.py --tag 4bin --method asymptotic --local --out-dir /path/to/output

--local runs the fits here, one after the other. Leave it off to send one Condor job per hypothesis.

The HybridNew limits and their bands come from toys on a grid of r values. Submit the grid to Condor, then collect it once the jobs are done:

    python3 submitCombine.py --tag 4bin --method hybridgrid --stage submit --sig-list /path/to/sig_list.txt --grid-points 24 --toys 5000 --jobs-per-point 1 --grid-hi 3.0 --out-dir /path/to/output
    python3 submitCombine.py --tag 4bin --method hybridgrid --stage collect --sig-list /path/to/sig_list.txt --out-dir /path/to/output

The grid has --grid-points r values, log-spaced from --grid-lo x the asymptotic -2 sigma limit to --grid-hi x the asymptotic +2 sigma limit (defaults 0.5 and 1.5). Each r value gets --jobs-per-point jobs of --toys toys.

Collect needs only the flags that pick the hypotheses: it reads each grid back from CombineCondor_4bin/<sig_id>/grid_params.txt. It merges the toys and writes the median and the 1 and 2 sigma bands to CombineOutput_4bin/<sig_id>/.

The --tag 4bin flag routes everything through Datacards_4bin/, CombineOutput_4bin/, CombineCondor_4bin/. Those are looked for in this directory unless you pass --out-dir, which must be the same --out-dir you gave makeLimitsInputROOT.py, otherwise combine runs on a different set of cards.

Useful flags:
  --dry-run          write job files but don't submit
  --skip-existing    skip hypotheses that already have output (asymptotic and hybridnew only)
  --subset VHToSSTodddd,mfv_neu   only submit these processes
  --sig-id VHToSSTodddd_tau1mm_M15   only submit this one hypothesis
  --sig-list FILE    only submit the hypotheses in FILE, one sig_id per line
  --limit 5          cap at N jobs (good for testing; asymptotic and hybridnew only)

Without --method you get hybridnew: one Asimov HybridNew fit per hypothesis, the median without bands.


IMPACTS (el9, CMSSW_14_1_0_pre4)
---------------------------------
runImpacts.py makes the impact plots (pulls, constraints, ranking) from an r = 1 Asimov fit, for the benchmark signals listed at its top:

    python3 runImpacts.py --tag 4bin --out-dir /path/to/output

Add --only <sig_id>,<sig_id> to run some of them, and --parallel N to set how many nuisance fits run at once (default 4). Each benchmark gets <out-dir>/Impacts_4bin/<sig_id>/impacts_r1_<sig_id>.pdf.


COMBINING THE HIGGS MODES (el9, CMSSW_14_1_0_pre4)
---------------------------------------------------
All modes of a channel share the same background: VH and ttH in the lepton channel, ggH, VBF and ttH in the displacement channel. combineCards.py on its own would count that background once per mode, so merge the modes first and then fit:

    python3 mergeHiggsCards.py --tag 4bin --out-dir /path/to/output
    python3 submitCombine.py --tag 4bin --method asymptotic --local --both-channels --subset HToSSTo4d,HToSSTo4b,ttHToSSTo4d,ttHToSSTo4b --out-dir /path/to/output

You get HToSSTo4d_lep (VH + ttH), HToSSTo4d_bjet (ggH + VBF + ttH), HToSSTo4d (everything) and ttHToSSTo4d (ttH in both channels), and the same for 4b. The limit is on B(H->SS) in units of 1%, like for the single modes.

Only points where every mode has a card are merged. Ask for another one with --points, for example --points 4d_tau10mm_M55, which has no VBF sample; the script says which modes it leaves out.

For the limits with their bands, run the toys on an r grid after the asymptotic step, then collect them. The combined fit is slow (about 50 minutes per 1000 toys), so the 5000 toys at each r value are split into 5 jobs:

    python3 submitCombine.py --tag 4bin --method hybridgrid --both-channels --subset HToSSTo4d,HToSSTo4b --grid-points 24 --toys 1000 --jobs-per-point 5 --out-dir /path/to/output
    python3 submitCombine.py --tag 4bin --method hybridgrid --stage collect --both-channels --subset HToSSTo4d,HToSSTo4b --out-dir /path/to/output

plotHiggsCombination.py makes the figure that goes next to the per-mode overlay: the best lepton-triggered and the best displacement-triggered single mode (from --single-out, the per-mode run) against the combination (--comb-out), with the published limits.

    python3 plotHiggsCombination.py --single-out /path/to/output/CombineOutput_4bin --comb-out /path/to/output/CombineOutput_4bin --published-dir /path/to/published --out-dir /path/to/plots

Add --scouting-dir /path/to/EXO-26-012/extracted to also redo the ggH scouting comparison with the combination on it.


COMBINING WITH THE HIGH-HT SEARCH (el9, CMSSW_14_1_0_pre4)
-----------------------------------------------------------
Combines our displacement-triggered RPV limits with EXO-19-013 for t~ -> d dbar (mfv_stopdbardbar) and g~/chi~0 -> tbs (mfv_neu) at the 38 points both searches simulated: M = 300-800 GeV and ctau = 0.1-30 mm. Both normalize the signal to 1 fb, so r is sigma x B^2 in fb.

Their cards are not in the repo. They are the published EXO-19-013 cards, the DATACARD: lines at the top of crab_signal_-<isample>/combine_output_1.txt.gz in /store/group/lpcdisplacedvertices/joeyr/EXO-19-013_combine_outputs/combine_output_run2_June2021.tar.gz. Four points were never in a published run (30 mm at 400 and 600 GeV, 2017-2018 only); those were made with their own datacard.py, which reproduces all the published cards exactly. A copy of all 38, one <point>.txt each, with the source of each in provenance.csv, is in /uscms_data/d3/gdecastr/work/LimitsRun_2026-12-15_HighHTCombination/theirs.

    python3 makeHighHTCombCards.py --ours /path/to/output/Datacards_4bin/bjet --theirs /path/to/their/cards --out /path/to/output/HighHTCards
    python3 submitCombine.py --cards-dir /path/to/output/HighHTCards --tag highht --out-dir /path/to/output --method asymptotic --local
    python3 submitCombine.py --cards-dir /path/to/output/HighHTCards --tag highht --out-dir /path/to/output --method hybridgrid --grid-points 24 --toys 2500 --jobs-per-point 2 --grid-hi 3.0
    python3 submitCombine.py --cards-dir /path/to/output/HighHTCards --tag highht --out-dir /path/to/output --method hybridgrid --stage collect

makeHighHTCombCards.py writes three cards per point: <point>_ours (our four era cards), <point>_theirs (their card as published) and <point>_comb. In the combined card:
- their observations are set to 0, like ours, so everything stays blind; their card alone keeps its published counts, but only the background-only Asimov is ever fitted.
- our signal is scaled by (1 - f) in each era, and one lnN, CMS_EXO24035_highHT_overlap, of size f sits on it. f is the share of our selected signal that their HT selection would also accept, because they used legacy jets and our HT veto uses UL jets. It comes from matching HT-triggered data events between the two reconstructions, and is stored per point and era in HighHTCombination/overlap_fractions.csv.
- their signal uncertainty is one lnN per era (sig6, sig7, sig8) that sums all their sources. Its largest piece is their TrackMover vertex uncertainty, so all three lines are moved onto our CMS_EXO24035_vtx_reco_TM_13TeV line and become one parameter with it. This is the conservative choice: it also ties their smaller pieces and their three eras to our TrackMover term.
- their signal MC statistics (gmN sig6MC, sig7MC, sig8MC) are named per point, CMS_EXO19013_mc_stat_<point>_<1516|2017|2018>, so the combined cards of all points can be merged into one card, as the datacards repository CI does.

--cards-dir makes submitCombine.py use each card in that folder as it is (one hypothesis per <sig_id>.txt). --grid-hi 3.0 widens the top of the r grid: for our cards alone at 0.1 mm the toy +2 sigma quantile comes close to the default 1.5 x the asymptotic one.

plotHighHTCombination.py makes the before/after plots, one per model and lifetime, and the stop panels of the scouting comparison:

    python3 plotHighHTCombination.py --combine-out /path/to/output/CombineOutput_highht --single-out /path/to/output/CombineOutput_4bin --scouting-dir /path/to/EXO-26-012/extracted --out-dir /path/to/plots

--single-out adds the low-HT points that have no high-HT counterpart (200 GeV, and 300 GeV at 30 mm).


PLOTTING
--------
Run inside CMSSW_14_1_0_pre4 (has scipy + matplotlib).

    python3 plotLimits.py --combine-out /path/to/output/CombineOutput_4bin \
        --out-dir /path/to/output/LimitPlots_4bin

Each hypothesis is drawn with its HybridNew limits if it has them, else with its asymptotic ones.

Add --comparison-dir LimitPlots_4bin_Comparison to also make HybridNew vs Asymptotic overlays.
Add --published-dir /path/to/published (the folder with hepdata/ and digitized/) to also make the *_published plots, with the published limits overlaid, and the *_paper set.
Add --scouting-dir /path/to/EXO-26-012/extracted to also make the scouting_* comparison plots.
Add --subset VHToSSTodddd,mfv_neu to only plot specific processes.


NUISANCE TABLES
---------------
These inputs live in the repo and are read when the cards are made, so they need no path argument and everyone is on the same copy:
  - NuisTabStore_7p4p1/: the displacement-trigger uncertainties, as pickles
  - NuisTabStore_MtrkSumpt/mtrk_sumpt_shift.csv: CMS_EXO24035_vtx_mtrk_sumpt_13TeV
  - TheoryTables/fac_scale_shape_bins.csv: the VH factorization-scale uncertainty per point and bin
  - TheoryTables/ggH_pTH_bins.csv: the ggH theory uncertainties (THU_ggH sources Mu, Res, Mig01, ...) per point and bin
  - ../TrackMover/trackmover_sf.csv and trackmover_sf_abs_unc.csv: CMS_EXO24035_vtx_reco_TM_13TeV
  - HighHTCombination/overlap_fractions.csv: the high-HT overlap f

NuisTabStore_MtrkSumpt/mtrk_sumpt_shift.csv holds CMS_EXO24035_vtx_mtrk_sumpt_13TeV per point and era group (the 5x5 signal lost when m_trk and sum pT are scaled by 0.9), with the raw 5x5 event counts; makeLimitsInputROOT.py stops if a card's count differs, because then the table was made from other MiniTrees. TheoryTables/ggH_pTH_bins.csv has the same check on its raw event counts per bin.

CMS_EXO24035_vtx_reco_TM_13TeV comes from the TrackMover tables in ../TrackMover (trackmover_sf.csv and trackmover_sf_abs_unc.csv), read with ../../python/TrackMoverWeights.py, the same code and interpolation that put the nominal correction (per-vertex SF squared) into the MiniTree weights. The card writes ((SF +- unc) / SF)^2 as an asymmetric lnN, kept within a factor of 2 each way.

To regenerate the pickles (usually not needed):

    python turn_7p4p1_to_2darr.py    # displaced trigger uncertainties (stored without their JER part, which calojet_jer replaces)


PYTHON VERSIONS
---------------
Every .py file here (and ../../python/TrackMoverWeights.py) is syntax-clean under both Python 2 and Python 3. In practice the datacard stage (makeLimitsInputROOT.py and what it imports) only runs under Python 2 (CMSSW_10_6_48) because it imports JMTucker.Tools and ROOT from there, and the stored pickles were written by Python 2 so they would need encoding="latin1" to be read by Python 3. Everything after the cards runs under Python 3 in CMSSW_14_1_0_pre4: submitCombine.py, mergeHiggsCards.py, makeHighHTCombCards.py, runImpacts.py, plotLimits.py, plotHiggsCombination.py and plotHighHTCombination.py.

Keep the "from __future__ import print_function" lines, use print() calls, and avoid Python-2-only builtins like xrange, so the files stay loadable from both sides.
