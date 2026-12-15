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
    "vtx_reco_TM":       _ntpaths["vtx_reco_TM"],
    "disp_trig_uncerts": _ntpaths["disp_trig_uncerts"],
}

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
    "vtx_reco_TM":       {"20161": "20161-2", "20162": "20161-2", "2017": "2017-8", "2018": "2017-8"},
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

fac_scale_VH_csv_path = _ntpaths["fac_scale_VH_csv"]
fac_scale_VH_flat = 1.04
