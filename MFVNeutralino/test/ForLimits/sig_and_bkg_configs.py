import JMTucker.MFVNeutralino.AnalysisConstants as ac


template_norms = {
    "n1v": {
        "lep": [52.19, 77.35, 442.23, 694.77],
        "bjet": [1004.1395, 434.13558, 187.79967, 276.98182],
    },
    # Run 2 5x5 predicted yield N*_5x5 = N_2v,tot * (N_1v,5 / N_1v,tot)^2 from the Run 2 total
    # 1-vertex and 2-vertex data yields ("Total" column of the AN data tables, AN Sec. 5.2 and Eq. 2).
    # This is not the sum of the per-era predictions (0.0552 lep, 1.078 bjet in the 2026-12-10 AN).
    "n2v_5x5_run2": {
        "lep": 0.0537,
        "bjet": 0.996,
    },
    # Statistical uncertainty of n2v_5x5_run2: "5x5 pred." in the "Total" column of the AN data tables
    # (Tables 32 lep and 33 displacement in the 2026-12-10 AN). Enters the cards as bkg_norm_stat.
    "n2v_5x5_run2_unc": {
        "lep": 0.0024,
        "bjet": 0.016,
    },
    "n2v_era_split": {
        "lep": ("3x4", [10.1, 9.4, 45.0, 77.6]),
        "bjet": ("4x4", [20.79, 20.85, 31.20, 56.54]),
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


lumi_lit_corrs = {
    "lumi_13TeV_1516_l":     {"2016": 1.0118, "2017": None,   "2018": None  },
    "lumi_13TeV_151617_l":   {"2016": 1.0004, "2017": 1.0055, "2018": None  },
    "lumi_13TeV_15161718_l": {"2016": 1.0035, "2017": 1.0061, "2018": 1.0084},
}


bkg_norm_uncs = {
    "lep":  1.18,
    "bjet": 1.34,
}

# Signal contamination of the background shape: largest shift per sum-dBV bin seen with the exotic Higgs
# signals, plus 1% because the template construction can underestimate bins (Alec, 2026-12-10).
# Every bin gets the channel's largest value, as a lnN uncorrelated across bins and correlated across eras.
# Applied to every card, the RPV SUSY ones included.
sig_cont_shape_uncs = {
    "lep":  [0.14, 0.10, 0.02, 0.05],
    "bjet": [0.02, 0.07, 0.02, 0.03],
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


