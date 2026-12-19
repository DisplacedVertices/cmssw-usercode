"""
A place to store the messy dictionaries required to make nuisance_configs_and_functions.py work.

nuis_names: nuisance naming

pickle_prefixes: where to find nuisance table storage
year_remaps: some filenames are provided with a different convention to our 20161-2018 conventions
"""
import script_configs as config

_ntpaths = config.nuisance_table_paths

nuis_names = {
    "CMS-CADI-tag": "CMS_EXO24035_",
    "Run2-key":     "13TeV",
}

pickle_prefixes = {
    "disp_trig_uncerts": _ntpaths["disp_trig_uncerts"],
}

# TrackMover per-vertex SF tables (trackmover_sf.csv, trackmover_sf_abs_unc.csv), shared with the MiniTree weights
trackmover_csv_dir = _ntpaths["vtx_reco_TM"]

ggH_pTH_csv_path = _ntpaths["ggH_pTH_csv"]
thu_ggH_sources = ["Mu", "Res", "Mig01", "Mig12", "PT60", "PT120", "qmtop"]

vtx_mtrk_sumpt_csv_path = _ntpaths["vtx_mtrk_sumpt_csv"]

# Shared-jet mitigation (AN Sec. 6.2.2): 100% of its signal inefficiency, set by signal family and lifetime only.
# RPV values for ctau <= 0.1 mm, 0.3 mm, 1 mm and >= 10 mm; Higgs modes for ctau <= 0.1 mm and above.
sharedjet_frac_unc_rpv = {
    "mfv_neu":          (0.10, 0.07, 0.05, 0.02),
    "mfv_stopdbardbar": (0.05, 0.03, 0.02, 0.01),
    "mfv_stopbbarbbar": (0.05, 0.03, 0.02, 0.01),
}
sharedjet_frac_unc_higgs = (0.02, 0.01)

pickle_triple_prefixes = {
    "example": {
        "base":    "location of pickle files",
        "up":      "filename of up pickle",
        "dn":      "filename of down pickle",
    },
}

year_remaps = {
    "disp_trig_uncerts": {"20161": "2016APV", "20162": "2016",     "2017": "2017",   "2018": "2018"},
    "vtx_mtrk_sumpt":    {"20161": "20161-2", "20162": "20161-2", "2017": "2017-8", "2018": "2017-8"},
}

# Uncertainty on the SM Higgs cross sections the cards are normalized to, 13 TeV, mH = 125 GeV, as (down, up):
# LHC Higgs WG Report 5, https://gitlab.cern.ch/LHCHIGGSXS/LHCHXSWG1/crosssections, the source of Samples.py.
# QCDscale_* is its "theory" column (mostly the QCD scale), pdf_Higgs_* its "PDF+alpha_s" column.
# VH is the yield-weighted average of W+H, W-H, qqZH and ggZH. For ggH the theory part is already in THU_ggH.
xsec_uncs_higgs = {
    "VH":  {"QCDscale_VH":  (0.985, 1.015), "pdf_Higgs_qqbar": (1 / 1.018, 1.018)},
    "VBF": {"QCDscale_qqH": (0.989, 1.011), "pdf_Higgs_qqbar": (1 / 1.022, 1.022)},
    "ttH": {"QCDscale_ttH": (0.976, 1.019), "pdf_Higgs_ttH":   (1 / 1.029, 1.029)},
    "ggH": {"pdf_Higgs_gg": (1 / 1.025, 1.025)},
}

# Parton shower alpha_s on the Higgs signal yield, with the EXO-19-013 recipe (alphaS_parton_shower_uncerts.py): half the
# spread of the central 68% of the 32 decorrelated ISR/FSR variations, rounded up. In the UL samples these are
# misc_weights 8-23 (FSR) and 30-45 (ISR), not 14-45 as in the older samples of that script.
ps_alphas_unc_higgs = {"VH": 0.01, "ttH": 0.01, "VBF": 0.01, "ggH": 0.015}

# Parton shower alpha_s for the RPV SUSY signals, borrowed from EXO-19-013 because the UL RPV samples carry no shower
# weights. sig_uncert_alphas in MFVNeutralino/test/One2Two/limitsinput.py (commit 0cad73442, the version behind the published
# cards): per year (2017, 2018) and lifetime (0.3, 1, 10 mm), a + b*M below 500 GeV, c + d*M below 1000 GeV, e above.
# EXO-19-013 measured g~ -> tbs and t~ -> dbar dbar from 300 GeV. Lower masses take the 300 GeV value and t~ -> bbar bbar
# takes t~ -> dbar dbar (ps_alphas_rpv_borrow). The larger of 2017 and 2018 is used in every era.
ps_alphas_rpv_fits = {
    ("mfv_neu", 300, "2017"):            (8.412357E-02, -1.492608E-04, 1.366428E-02, -8.342191E-06, 5.163025E-03),
    ("mfv_stopdbardbar", 300, "2017"):   (4.162419E-02, -6.643979E-05, 1.544804E-02, -1.408750E-05, 2.704658E-03),
    ("mfv_neu", 1000, "2017"):           (2.482616E-02, -1.677113E-05, 2.930580E-02, -2.573041E-05, 3.386116E-03),
    ("mfv_stopdbardbar", 1000, "2017"):  (2.941164E-02, -4.224396E-05, 1.485796E-02, -1.313661E-05, 1.379749E-03),
    ("mfv_neu", 10000, "2017"):          (7.566047E-02, -1.147594E-04, 3.476814E-02, -3.297473E-05, 1.611145E-03),
    ("mfv_stopdbardbar", 10000, "2017"): (3.286446E-02, -4.490090E-05, 1.932494E-02, -1.782184E-05, 1.427578E-03),
    ("mfv_neu", 300, "2018"):            (3.826184E-02, -3.562455E-05, 3.727006E-02, -3.570847E-05, 4.543582E-03),
    ("mfv_stopdbardbar", 300, "2018"):   (5.826609E-02, -9.844897E-05, 1.450902E-02, -1.250891E-05, 2.639510E-03),
    ("mfv_neu", 1000, "2018"):           (1.381364E-01, -2.434682E-04, 3.364486E-02, -3.615300E-05, 2.315426E-03),
    ("mfv_stopdbardbar", 1000, "2018"):  (4.604910E-02, -6.757893E-05, 2.369948E-02, -2.466162E-05, 1.553165E-03),
    ("mfv_neu", 10000, "2018"):          (1.395761E-01, -2.494418E-04, 2.779135E-02, -2.693736E-05, 1.683538E-03),
    ("mfv_stopdbardbar", 10000, "2018"): (6.065365E-02, -1.067197E-04, 1.328695E-02, -1.332486E-05, 1.429334E-03),
}
ps_alphas_rpv_min_mass = 300
ps_alphas_rpv_borrow = {"mfv_stopbbarbbar": "mfv_stopdbardbar"}

fac_scale_VH_csv_path = _ntpaths["fac_scale_VH_csv"]
fac_scale_VH_flat = 1.04
