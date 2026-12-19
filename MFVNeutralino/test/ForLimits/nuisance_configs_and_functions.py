from __future__ import print_function
import csv
import os
import numpy as np

import helper_PyStorage_objects as sth
import helper_theory_tables as thytab
import nuisance_configs as ns_conf
import sig_and_bkg_configs as sb_conf
import script_configs as config
import uncerts_trigger_patch as trig_unc_patch


"""
This file is called by getNuisanceFromSig.py

-INPUTS-
nuis_name: string. It becomes the nuisance name, and indexes dictionaries.

Required inputs for NuisanceInfo:
nuis_name: string
nuis_val: float or array-like, values (meaningless for shape uncertainties)
make_updn: Boolean, is this a shape uncertainty?
sep_yrs: Boolean, should this nuisance be combined across the different years or not?
corr: Boolean, are the N bins correlated?
"""

# Module-level globals -- updated per year via _init_for_year()
year     = config.datacard["year"]
year_id  = config.datacard["year_key"].index(year)
sig_type = config.sig["type"]
nbins    = config.datacard["nbins"]


def _init_for_year(yr):
    global year, year_id, sig_type, nbins
    year     = yr
    year_id  = config.datacard["year_key"].index(yr)
    sig_type = config.sig["type"]
    nbins    = config.datacard["nbins"]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def interp_pickle_triple(nn):
    """Given nuisance name (e.g. 'tk_reco_eff'), return (up_path, dn_path). This code
    is NOT currently used."""
    loc_dict = ns_conf.pickle_triple_prefixes[nn]
    base = loc_dict["base"]
    return base + loc_dict["up"], base + loc_dict["dn"]


def make_anticorr_bkg(val, dp=4, in_is_b1=True):
    """Anti-correlate bin 1 against all the other bins for a background nuisance.

    -INPUTS-
    val: 1+x (e.g. 1.1 for 10%)
    dp: if not None, round everything to this many decimal places
    in_is_b1: whether val is the bin-1 direction or the other-bins direction
    """
    out_arr = val * np.ones(nbins) if in_is_b1 else (1.0 / val) * np.ones(nbins)
    out_arr[1:] = 1.0 / out_arr[1:]
    if dp is not None:
        out_arr = np.round(out_arr, decimals=int(dp))
    return out_arr


# ---------------------------------------------------------------------------
# Signal nuisances
# ---------------------------------------------------------------------------

def get_mc_stat(nuis_name, siginfo, debug_mode=False):
    """Signal MC stat, gmN per bin per year. Name carries the signal point: gmN's sideband
    count is part of the parameter identity, so shared names make combineCards refuse to merge."""
    point = "%s_%s_tau%s_M%s" % (siginfo.proc, siginfo.trig_type, siginfo.lifetime, siginfo.mass)
    nuis = sth.NuisanceInfo(nuis_name + "_" + point, 1.2, make_updn=False, sep_yrs=True,
                            corr=False, nuis_type="GammaN", nbins=siginfo.nbins, ana_spec=True, extrapolate_last=False)
    return [nuis]


def get_reco_effi(nuis_name, siginfo, debug_mode=False):
    """Track reconstruction efficiency uncertainty. Values are obtained from the AN, and represent
    our most conservative estimates.
    """

    if year in ("20161", "20162"):
        up_arr = [1.0, 1.01, 1.04, 1.07]
        dn_arr = [1.0, 0.99, 0.96, 0.90]
    elif year in ("2017", "2018"):
        up_arr = [1.0, 1.01, 1.02, 1.04]
        dn_arr = [1.0, 0.99, 0.95, 0.90]
    else: raise Exception("Year not recognized: " + year)

    up_nuis = sth.NuisanceInfo(nuis_name, up_arr, make_updn=False, sep_yrs=False, corr=True,
                               nuis_type="special", nbins=siginfo.nbins, ana_spec=True,
                               extra_info=["updn_pair", "up"], extrapolate_last=True,
                               owner=siginfo.return_nuis_key())
    dn_nuis = sth.NuisanceInfo(nuis_name, dn_arr, make_updn=False, sep_yrs=False, corr=True,
                               nuis_type="special", nbins=siginfo.nbins, ana_spec=True,
                               extra_info=["updn_pair", "dn"], extrapolate_last=True,
                               owner=siginfo.return_nuis_key())
    return [up_nuis, dn_nuis]


def _load_trackmover_weights():
    """MFVNeutralino/python/TrackMoverWeights.py, which applies the nominal SF in the MiniTree weights."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "python", "TrackMoverWeights.py")
    try:
        import importlib.util
    except ImportError:  # Python 2
        import imp
        return imp.load_source("TrackMoverWeights", path)
    spec = importlib.util.spec_from_file_location("TrackMoverWeights", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class _TrackMoverPoint(object):
    """The sample attributes TrackMoverWeights._signal_point reads."""
    is_mc = is_signal = True

    def __init__(self, siginfo):
        self.name = siginfo.return_nuis_key()
        self.model = getattr(siginfo, "sig_ls", [siginfo])[0].proc
        self.mass = siginfo.return_mass_as_int()
        self.tau = int(round(siginfo.return_lifetime_in_unit(unit="um")))


_trackmover = {}


def trackmover_sf_and_unc(siginfo):
    """Per-vertex TrackMover SF and its absolute uncertainty at this point (trackmover_sf.csv and
    trackmover_sf_abs_unc.csv), with the table choice and interpolation of the MiniTree weights."""
    if not _trackmover:
        _trackmover["tmw"] = _load_trackmover_weights()
        for key, fn in (("sf", "trackmover_sf.csv"), ("unc", "trackmover_sf_abs_unc.csv")):
            _trackmover[key] = _trackmover["tmw"]._read_scale_factors(os.path.join(ns_conf.trackmover_csv_dir, fn))
    tmw = _trackmover["tmw"]
    table, mass, tau = tmw._signal_point(_TrackMoverPoint(siginfo), siginfo.trig_type == "lep",
                                         siginfo.trig_type == "bjet")
    era = tmw.YEARS[int(siginfo.year)]
    return [tmw.interpolate(_trackmover[key][table, era], mass, tau) for key in ("sf", "unc")]


def get_vtx_reco_TM(nuis_name, siginfo, debug_mode=False):
    """TrackMover vertex reconstruction. The signal yields already carry the nominal correction (per-vertex SF
    squared, in the MiniTree weights); this is its uncertainty carried to the event, kappa = ((SF +- unc) / SF)^2,
    kept within a factor of 2 each way (100%), since a lnN cannot reach zero. Asymmetric lnN, one parameter
    correlated across bins, eras and channels."""
    sf, unc = trackmover_sf_and_unc(siginfo)
    r = unc / sf
    up = min((1 + r) ** 2, 2.0)
    dn = max((1 - min(r, 1.0)) ** 2, 0.5)
    if debug_mode:
        print("TrackMover per-vertex SF %.4f +- %.4f -> kappa %.4f/%.4f" % (sf, unc, dn, up))
    return [sth.NuisanceInfo(nuis_name, round(kappa, 4), make_updn=False, sep_yrs=False, corr=True,
                             nuis_type="special", nbins=siginfo.nbins, ana_spec=True,
                             extra_info=["updn_pair", side], extrapolate_last=False)
            for kappa, side in ((up, "up"), (dn, "dn"))]


_vtx_mtrk_sumpt_table = None


def vtx_mtrk_sumpt_row(siginfo, yr):
    global _vtx_mtrk_sumpt_table
    if _vtx_mtrk_sumpt_table is None:
        _vtx_mtrk_sumpt_table = {}
        with open(ns_conf.vtx_mtrk_sumpt_csv_path) as f:
            for r in csv.DictReader(f):
                for y, grp in ns_conf.year_remaps["vtx_mtrk_sumpt"].items():
                    if grp == r["era_group"]:
                        _vtx_mtrk_sumpt_table[(r["channel"], r["point"], y)] = {"delta": float(r["delta"]),
                                                                                 "n": int(r["n_" + y])}
    point = "%s_tau%s_M%s" % (siginfo.proc, siginfo.lifetime, siginfo.mass)
    return _vtx_mtrk_sumpt_table.get((siginfo.trig_type, point, yr))


def get_vtx_mtrk_sumpt(nuis_name, siginfo, debug_mode=False):
    row = vtx_mtrk_sumpt_row(siginfo, year)
    if row is None:
        print("No %s for %s: no 5x5 signal in any era" % (nuis_name, siginfo.return_nuis_key()))
        return []
    return [sth.NuisanceInfo(nuis_name, round(1 + sign * row["delta"], 4), make_updn=False, sep_yrs=False, corr=True,
                             nuis_type="special", nbins=siginfo.nbins, ana_spec=True,
                             extra_info=["updn_pair", tag], extrapolate_last=False)
            for sign, tag in ((1, "up"), (-1, "dn"))]


def get_pileup(nuis_name, siginfo, debug_mode=False):
    if siginfo.trig_type == "lep":
        nuis = sth.NuisanceInfo(nuis_name, [1.03, 1.04, 1.05, 1.05], make_updn=False,
                                sep_yrs=False, corr=True, nbins=siginfo.nbins,
                                extrapolate_last=True, owner=siginfo.return_nuis_key())
    elif siginfo.trig_type == "bjet":
        nuis = sth.NuisanceInfo(nuis_name, 1.03 if siginfo.proc.startswith("mfv_") else 1.04, make_updn=False,
                                sep_yrs=False, corr=True, nbins=siginfo.nbins, extrapolate_last=False)
    else:
        raise Exception("Could not add pileup")
    return [nuis]


def get_int_lumi(nuis_name, siginfo, debug_mode=False):
    lumi_components = sb_conf.lumi_lit_corrs
    year_tosearch = "2016" if year in ("20161", "20162") else year

    out_ls = []
    for comp_name in sorted(lumi_components):
        val = lumi_components[comp_name][year_tosearch]
        if val is None:
            continue
        nuis = sth.NuisanceInfo(comp_name, val, make_updn=False, sep_yrs=False,
                                corr=True, nbins=siginfo.nbins, add_era_tags=False, extrapolate_last=False)
        out_ls.append(nuis)
    return out_ls


def get_lep_effi(nuis_name, siginfo, debug_mode=False):
    """Lepton reconstruction efficiency (electron ID only; muon not yet implemented)."""
    nuis_e_id = sth.NuisanceInfo(nuis_name + "e_id", 1 + 0.01, make_updn=False,
                                 sep_yrs=False, corr=True, nbins=siginfo.nbins, ana_spec=False, extrapolate_last=False)
    return [nuis_e_id]


def _trig_table_value(siginfo, nuis_name="disp_trig_uncerts"):
    """disp_trig_uncerts for this point from the trigger table, or None when the point is off the table
    (it then gets the 10% placeholder)."""
    ntab = sth.NuisanceTable(proc=siginfo.proc, pickle_loc=ns_conf.pickle_prefixes[nuis_name],
                             trig_for_pickle=siginfo.trig_type)
    return ntab.get_point_from_fn(siginfo, overrides={"yr": ns_conf.year_remaps[nuis_name][siginfo.year]})


def trig_value_has_no_breakdown(siginfo):
    """True when this point's disp_trig_uncerts is a stored total with no component breakdown, so its JER
    part could not be taken out:
    - points off the trigger table, which get the flat 10% placeholder (disp_trig_uncerts_fake);
    - points that sit exactly on a node from uncerts_trigger_patch.py, which stores totals only.
    Every other point reads a value from uncerts_trigger.py, directly or interpolated, and those had their
    JER part removed when the pickles were made (turn_7p4p1_to_2darr.py). SUSY points always sit exactly
    on a table node, so the patch check is an exact key match; the patch keys use the trigger table's era
    names (2016APV, 2016, 2017, 2018)."""
    if _trig_table_value(siginfo) is None:
        return True
    key = "%s_tau%s_M%s_%s" % (siginfo.proc, siginfo.lifetime, siginfo.mass,
                               ns_conf.year_remaps["disp_trig_uncerts"][siginfo.year])
    return key in trig_unc_patch.total_uncerts_patch


def get_trig_JESR_btag(nuis_name, siginfo, debug_mode=False):
    frac_unc = _trig_table_value(siginfo, nuis_name)

    if debug_mode:
        print("Identified b-tag fractional uncertainty:", frac_unc)
    if frac_unc is None:
        print("*" * 90)
        print("*** FABRICATED NUISANCE: trig_JESR_btag not found in the table for %s"
              % siginfo.return_nuis_key())
        print("*** writing an arbitrary 10%% lnN under the name %s_fake." % nuis_name)
        print("*" * 90)
        return [sth.NuisanceInfo(nuis_name + "_fake", 1 + 0.1, make_updn=False,
                                 sep_yrs=True, corr=True, nbins=siginfo.nbins, ana_spec=True, extrapolate_last=False)]
    return [sth.NuisanceInfo(nuis_name, 1 + frac_unc, make_updn=False,
                             sep_yrs=True, corr=True, nbins=siginfo.nbins, ana_spec=True, extrapolate_last=False)]


def _calojet_ratios(siginfo):
    ratios = getattr(siginfo, "calojet_ratios", None)
    if ratios is None:
        raise Exception("No calo-jet variation yields for %s: makeLimitsInputROOT.make_sigs fills them "
                        "when calo_jet_variations is true" % siginfo.return_nuis_key())
    return ratios


def get_calojet_jes(nuis_name, siginfo, debug_mode=False):
    """Calo-jet energy scale for the displaced-dijet offline cuts: the extra +-10% of EXO-19-021 on top
    of the nominal JES (which stays in disp_trig_uncerts). Asymmetric lnN, kappa = 5-track 2-vertex
    yield with calo jets scaled up (down) over the nominal yield, from the MiniTree variation trees.
    Flat in the displacement bins, correlated across eras."""
    r = _calojet_ratios(siginfo)
    up_nuis = sth.NuisanceInfo(nuis_name, round(r["JesUp"], 4), make_updn=False, sep_yrs=False, corr=True,
                               nuis_type="special", nbins=siginfo.nbins, ana_spec=True,
                               extra_info=["updn_pair", "up"], extrapolate_last=False)
    dn_nuis = sth.NuisanceInfo(nuis_name, round(r["JesDown"], 4), make_updn=False, sep_yrs=False, corr=True,
                               nuis_type="special", nbins=siginfo.nbins, ana_spec=True,
                               extra_info=["updn_pair", "dn"], extrapolate_last=False)
    return [up_nuis, dn_nuis]


def get_calojet_jer(nuis_name, siginfo, debug_mode=False):
    """Calo-jet energy resolution for the displaced-dijet offline cuts: calo jets smeared with
    2 sigma_JER and 2 s_JER - 1 (EXO-19-021). Our nominal MC is unsmeared, so smearing only widens the
    resolution; the yield change is taken as a symmetric lnN, kappa = 1 + |smeared / nominal - 1|.
    This replaces the old JER component of disp_trig_uncerts. Flat in the bins, correlated across eras.
    Points whose disp_trig_uncerts is a stored total with no breakdown (the 10% placeholder, the
    uncerts_trigger_patch.py nodes) still carry JER inside it, so they get no calojet_jer row, which would
    count JER twice."""
    if trig_value_has_no_breakdown(siginfo):
        print("No calojet_jer for %s: its disp_trig_uncerts is a total with no breakdown (10%% placeholder "
              "or uncerts_trigger_patch.py), which already includes JER" % siginfo.return_nuis_key())
        return []
    r = _calojet_ratios(siginfo)
    return [sth.NuisanceInfo(nuis_name, round(1 + abs(r["Jer"] - 1), 4), make_updn=False, sep_yrs=False,
                             corr=True, nbins=siginfo.nbins, ana_spec=True, extrapolate_last=False)]


def get_calo_inef(nuis_name, siginfo, debug_mode=False):
    if ("2016" in siginfo.year and siginfo.return_mass_as_int() <= 300
            and siginfo.return_lifetime_in_unit(unit="mm") >= 10):
        frac_unc = 0.05
    else:
        frac_unc = 0.01
    return [sth.NuisanceInfo(nuis_name, 1 + frac_unc, make_updn=False,
                             sep_yrs=True, corr=True, nbins=siginfo.nbins, ana_spec=True, extrapolate_last=False)]


def is_higgs_proc(proc):
    return "HToSS" in proc or proc == "VH"


def get_sharedjet(nuis_name, siginfo, debug_mode=False):
    """Shared-jet mitigation: 100% of its signal inefficiency, by signal family and lifetime (all masses).
    Flat lnN, correlated across bins, eras and channels."""
    ctau = int(round(siginfo.return_lifetime_in_unit(unit="um")))
    if siginfo.proc in ns_conf.sharedjet_frac_unc_rpv:
        tiny, short, mid, longer = ns_conf.sharedjet_frac_unc_rpv[siginfo.proc]
        if ctau <= 100:
            frac_unc = tiny
        elif ctau == 300:
            frac_unc = short
        elif ctau == 1000:
            frac_unc = mid
        elif ctau >= 10000:
            frac_unc = longer
        else:
            raise Exception("No shared-jet uncertainty defined for %s at ctau = %d um" % (siginfo.proc, ctau))
    elif is_higgs_proc(siginfo.proc):
        frac_unc = ns_conf.sharedjet_frac_unc_higgs[0 if ctau <= 100 else 1]
    else:
        raise Exception("No shared-jet uncertainty defined for process " + siginfo.proc)
    return [sth.NuisanceInfo(nuis_name, 1 + frac_unc, make_updn=False, sep_yrs=False, corr=True,
                             nbins=siginfo.nbins, ana_spec=True, extrapolate_last=False)]


def get_thu_ggH(nuis_name, siginfo, debug_mode=False):
    row = thytab.get_ggH_pTH_row(siginfo, year)
    return [sth.NuisanceInfo("%s_%s" % (nuis_name, src), row[src], make_updn=False, sep_yrs=False, corr=True,
                             nbins=siginfo.nbins, ana_spec=False, add_era_tags=False, extrapolate_last=False)
            for src in ns_conf.thu_ggH_sources]


def get_ps_alphas(nuis_name, siginfo, debug_mode=False):
    """Parton shower alpha_s: flat lnN, correlated across bins, eras, production modes and channels."""
    mode = [m for m in ns_conf.ps_alphas_unc_higgs if siginfo.proc.startswith(m)]
    if len(mode) != 1:
        raise Exception("No parton shower uncertainty defined for process " + siginfo.proc)
    return [sth.NuisanceInfo(nuis_name, 1 + ns_conf.ps_alphas_unc_higgs[mode[0]], make_updn=False, sep_yrs=False,
                             corr=True, nbins=siginfo.nbins, ana_spec=True, extrapolate_last=False)]


def ps_alphas_rpv_value(proc, mass, ctau_um):
    """EXO-19-013 parton shower uncertainty (sig_uncert_alphas): fit in mass per lifetime node, linear in ctau between
    nodes, constant outside 0.3-10 mm; the larger of its 2017 and 2018 values."""
    def at_node(node, yr):
        a, b, c, d, e = ns_conf.ps_alphas_rpv_fits[(proc, node, yr)]
        return a + b * mass if mass < 500 else c + d * mass if mass < 1000 else e
    def one_year(yr):
        if ctau_um <= 300:
            return at_node(300, yr)
        if ctau_um >= 10000:
            return at_node(10000, yr)
        lo, hi = (300, 1000) if ctau_um <= 1000 else (1000, 10000)
        x = (ctau_um - lo) / float(hi - lo)
        return at_node(lo, yr) * (1 - x) + at_node(hi, yr) * x
    return max(one_year("2017"), one_year("2018"))


def get_ps_alphas_rpv(nuis_name, siginfo, debug_mode=False):
    """Parton shower for RPV SUSY, borrowed from EXO-19-013: flat lnN, correlated across bins and eras. Below 300 GeV,
    where EXO-19-013 has no measurement, the 300 GeV value; models it lacks use ps_alphas_rpv_borrow."""
    mass = max(siginfo.return_mass_as_int(), ns_conf.ps_alphas_rpv_min_mass)
    proc = ns_conf.ps_alphas_rpv_borrow.get(siginfo.proc, siginfo.proc)
    unc = ps_alphas_rpv_value(proc, mass, siginfo.return_lifetime_in_unit(unit="um"))
    return [sth.NuisanceInfo(nuis_name, round(1 + unc, 4), make_updn=False, sep_yrs=False, corr=True,
                             nbins=siginfo.nbins, ana_spec=True, extrapolate_last=False)]


def get_xsec_higgs(siginfo, debug_mode=False):
    """SM Higgs cross section uncertainty: asymmetric lnN, flat, correlated across bins, eras and channels.
    The limit is on B(H->SS), so it assumes these cross sections."""
    mode = [m for m in ns_conf.xsec_uncs_higgs if siginfo.proc.startswith(m)]
    if len(mode) != 1:
        raise Exception("No cross section uncertainty defined for process " + siginfo.proc)
    new_nuis = []
    for name, (dn, up) in sorted(ns_conf.xsec_uncs_higgs[mode[0]].items()):
        for val, tag in ((up, "up"), (dn, "dn")):
            new_nuis.append(sth.NuisanceInfo(name, round(val, 4), make_updn=False, sep_yrs=False, corr=True,
                                             nuis_type="special", nbins=siginfo.nbins, ana_spec=False,
                                             add_era_tags=False, extra_info=["updn_pair", tag], extrapolate_last=False))
    return new_nuis


def get_qcd_scale_fac_VH(nuis_name, siginfo, debug_mode=False):
    """Factorization scale shape uncertainty for VH (ZH/WH+/WH-), year-correlated.

    Per-bin kappas from the CSV, all four bins.
    """
    table  = thytab.get_fac_scale_VH_table()
    mass   = siginfo.return_mass_as_int()
    ctau   = int(siginfo.return_lifetime_in_unit(unit="um"))
    result = table.get((mass, ctau, year))

    if result is None:
        if debug_mode:
            print("QCDscale_fac_VH: no entry for mass=%d ctau=%d year=%s; using flat %.2f" % (
                mass, ctau, year, ns_conf.fac_scale_VH_flat))
        kup = [ns_conf.fac_scale_VH_flat] * siginfo.nbins
        kdn = [1.0 / ns_conf.fac_scale_VH_flat] * siginfo.nbins
    else:
        kup = list(result[0])[:siginfo.nbins]
        kdn = list(result[1])[:siginfo.nbins]
        while len(kup) < siginfo.nbins:
            kup.append(1.0)
            kdn.append(1.0)

    if debug_mode:
        print("QCDscale_fac_VH: mass=%d ctau=%d year=%s kup=%s kdn=%s" % (
            mass, ctau, year, kup, kdn))

    up_nuis = sth.NuisanceInfo(nuis_name, kup, make_updn=False, sep_yrs=False, corr=True,
                               nuis_type="special", nbins=siginfo.nbins,
                               ana_spec=False, add_era_tags=False,
                               extra_info=["updn_pair", "up"], extrapolate_last=False)
    dn_nuis = sth.NuisanceInfo(nuis_name, kdn, make_updn=False, sep_yrs=False, corr=True,
                               nuis_type="special", nbins=siginfo.nbins,
                               ana_spec=False, add_era_tags=False,
                               extra_info=["updn_pair", "dn"], extrapolate_last=False)
    return [up_nuis, dn_nuis]


# ---------------------------------------------------------------------------
# Background nuisances
# ---------------------------------------------------------------------------

def get_bkg_jet_ang(nuis_name, debug_mode=False):
    return [sth.NuisanceInfo(nuis_name, make_anticorr_bkg(1.06), make_updn=False,
                             sep_yrs=False, corr=True, nbins=nbins, ana_spec=True, extrapolate_last=False)]


def get_bkg_vtx_arbi(nuis_name, debug_mode=False):
    return [sth.NuisanceInfo(nuis_name, make_anticorr_bkg(1.37), make_updn=False,
                             sep_yrs=False, corr=True, nbins=nbins, ana_spec=True, extrapolate_last=False)]


def get_bkg_vtx_refi(nuis_name, debug_mode=False):
    return [sth.NuisanceInfo(nuis_name, make_anticorr_bkg(1.1), make_updn=False,
                             sep_yrs=False, corr=True, nbins=nbins, ana_spec=True, extrapolate_last=False)]


def get_bkg_pileup(nuis_name, debug_mode=False):
    return [sth.NuisanceInfo(nuis_name, 1.0001, make_updn=False,
                             sep_yrs=False, corr=True, nbins=nbins, extrapolate_last=False)]


def get_bkg_sig_cont_shape(nuis_name, debug_mode=False):
    """Signal contamination of the background template: one down-only lnN per bin, (1 - shift)/1.0."""
    up_nuis = sth.NuisanceInfo(nuis_name + "_" + sig_type, 1.0, make_updn=False, sep_yrs=False, corr=False,
                               nuis_type="special", nbins=nbins, ana_spec=True,
                               extra_info=["updn_pair", "up"], extrapolate_last=False)
    dn_nuis = sth.NuisanceInfo(nuis_name + "_" + sig_type,
                               [round(1 - shift, 4) for shift in sb_conf.sig_cont_shape_uncs[sig_type]],
                               make_updn=False, sep_yrs=False, corr=False,
                               nuis_type="special", nbins=nbins, ana_spec=True,
                               extra_info=["updn_pair", "dn"], extrapolate_last=False)
    return [up_nuis, dn_nuis]


def get_bkg_btag_ratio(nuis_name, debug_mode=False):
    """b-tagged event ratio of the background template: one lnN, correlated across bins and eras."""
    return [sth.NuisanceInfo(nuis_name + "_" + sig_type, sb_conf.bkg_btag_ratio_uncs[sig_type], make_updn=False,
                             sep_yrs=False, corr=True, nbins=nbins, ana_spec=True, extrapolate_last=False)]


def get_bkg_bkg_norm(nuis_name, debug_mode=False):
    return [sth.NuisanceInfo(nuis_name + "_" + sig_type, sb_conf.bkg_norm_uncs[sig_type], make_updn=False,
                             sep_yrs=False, corr=True, nbins=nbins, ana_spec=True, extrapolate_last=False)]


def get_bkg_shape_closure(nuis_name, debug_mode=False):
    return [sth.NuisanceInfo(nuis_name + "_" + sig_type, sb_conf.bkg_shape_uncs[sig_type], make_updn=False,
                             sep_yrs=False, corr=False, nbins=nbins, ana_spec=True, extrapolate_last=False)]


def get_bkg_stat(nuis_name, bkg_stat, debug_mode=False):
    return [sth.NuisanceInfo(nuis_name + "_" + sig_type, [1 + r for r in bkg_stat], make_updn=False,
                             sep_yrs=False, corr=False, nbins=nbins, ana_spec=True, extrapolate_last=False)]


def get_bkg_norm_stat(nuis_name, debug_mode=False):
    frac_unc = sb_conf.template_norms["n2v_5x5_run2_unc"][sig_type] / sb_conf.template_norms["n2v_5x5_run2"][sig_type]
    return [sth.NuisanceInfo(nuis_name + "_" + sig_type, 1 + frac_unc, make_updn=False,
                             sep_yrs=False, corr=True, nbins=nbins, ana_spec=True, extrapolate_last=False)]
