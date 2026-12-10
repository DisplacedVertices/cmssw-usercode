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
}

fac_scale_VH_csv_path = _ntpaths["fac_scale_VH_csv"]
fac_scale_VH_flat = 1.04
