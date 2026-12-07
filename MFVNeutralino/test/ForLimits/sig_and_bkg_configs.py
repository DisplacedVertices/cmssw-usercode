import JMTucker.MFVNeutralino.AnalysisConstants as ac


template_norms = {
    "n1v": {
        "lep": [52.19, 77.35, 442.23, 694.77],
        "bjet": [1004.1395, 434.13558, 187.79967, 276.98182],
    },
    # Run 2 5x5 predicted yield N*_5x5 = N_2v,tot * (N_1v,5 / N_1v,tot)^2 from the Run 2 total
    # 1-vertex and 2-vertex data yields ("Total" column of the AN data tables, AN Sec. 5.2 and Eq. 2).
    # This is not the sum of the per-era predictions (0.0559 lep, 1.113 bjet).
    "n2v_5x5_run2": {
        "lep": 0.0544,
        "bjet": 1.024,
    },
    "n2v_era_split": {
        "lep": ("3x4", [10.417, 9.410, 45.285, 78.112]),
        "bjet": ("4x4", [21.117, 21.131, 32.062, 58.174]),
    },
    "lumi": {
        "lep": [
            ac.scaled_int_lumi_20161,
            ac.scaled_int_lumi_20162,
            ac.scaled_int_lumi_2017,
            ac.scaled_int_lumi_2018],
        "bjet": [
            ac.scaled_int_lumi_20161,
            ac.scaled_int_lumi_20162,
            ac.scaled_int_lumi_bjet_trig_2017,
            ac.scaled_int_lumi_bjet_trig_2018],
    },
    "old_lumis": [19664., 16978., 40610., 59683.], # Derived from AnalysisConstants.h. I feel like if these != new lumis, we need corrections.
}


# n2v_uncs disabled until real uncertainties measured after unblinding.
# To re-enable: fill values below, uncomment, add "n2v_unc" to nuis_bkg.
#
# n2v_uncs = {
#     "lep":  [0.0001, 0.0001, 0.0001, 0.0001],
#     "bjet": [0.0001, 0.0001, 0.0001, 0.0001],
# }
n2v_uncs = None  # sentinel; code must not use this until real values are filled


lumi_lit_corrs = {
    "lumi_13TeV_1516_l":     {"2016": 1.0118, "2017": None,   "2018": None  },
    "lumi_13TeV_151617_l":   {"2016": 1.0004, "2017": 1.0055, "2018": None  },
    "lumi_13TeV_15161718_l": {"2016": 1.0035, "2017": 1.0061, "2018": 1.0084},
}


bkg_norm_uncs = {
    "lep":  1.17,
    "bjet": 1.32,
}

# Signal contamination of the background normalization (AN Sec. 6.3.2): one-sided, +X% / -0%.
# Normalization component only; a shape component will be added once that study is final.
sig_cont_uncs = {
    "lep":  1.07,
    "bjet": 1.01,
}

bkg_shape_uncs = {
    "lep":  [1.072, 1.134, 1.269, 2.0],
    "bjet": [1.0075, 1.040, 1.317, 1.768],
}


updn_wt_dict = {
    "fake_fact_CMS_eff_lep": ["weight*fac_weight_up", "weight*fac_weight_dn"],
    "fake_fact_CMS_pileup": ["weight*fac_weight_up", "weight*fac_weight_dn"],
}


printout_flags = { # Convention: True for printing statements, False for silence
    "PyStorage": {
        "sig_type_conflict": False,
    },
}


