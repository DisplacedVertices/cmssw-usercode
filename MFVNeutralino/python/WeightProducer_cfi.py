import FWCore.ParameterSet.Config as cms
from JMTucker.Tools.PileupWeights import get_pileup_weights
from JMTucker.Tools.Year import year
from JMTucker.MFVNeutralino.NtupleCommon import use_Lepton_triggers,use_Muon_triggers,use_Electron_triggers
import os

if (year == 20161) :
    # #20161 
    pujson_path = os.path.join(os.environ['CMSSW_BASE'], 'src/JMTucker/MFVNeutralino/python/central_jsons/PU_json/16preVFP_UL/puWeights.json.gz')
    mujson_path = os.path.join(os.environ['CMSSW_BASE'], 'src/JMTucker/MFVNeutralino/python/central_jsons/lep_eff/muon161UL_Z.json.gz')
    elejson_path = os.path.join(os.environ['CMSSW_BASE'], 'src/JMTucker/MFVNeutralino/python/central_jsons/lep_eff/electron161UL.json.gz')
    muSFjson_path = os.path.join(os.environ['CMSSW_BASE'], 'src/JMTucker/MFVNeutralino/python/central_jsons/lepSF_json/Efficiencies_muon_generalTracks_Z_Run2016_UL_HIPM_SingleMuonTriggers_schemaV2.json')
    eleSFjson_path = os.path.join(os.environ['CMSSW_BASE'], 'src/JMTucker/MFVNeutralino/python/central_jsons/lepSF_json/electron_trigsf_runII.json')
elif (year == 20162) : 
    # #20162 
    pujson_path = os.path.join(os.environ['CMSSW_BASE'], 'src/JMTucker/MFVNeutralino/python/central_jsons/PU_json/16postVFP_UL/puWeights.json.gz')
    mujson_path = os.path.join(os.environ['CMSSW_BASE'], 'src/JMTucker/MFVNeutralino/python/central_jsons/lep_eff/muon162UL_Z.json.gz')
    elejson_path = os.path.join(os.environ['CMSSW_BASE'], 'src/JMTucker/MFVNeutralino/python/central_jsons/lep_eff/electron162UL.json.gz')
    muSFjson_path = os.path.join(os.environ['CMSSW_BASE'], 'src/JMTucker/MFVNeutralino/python/central_jsons/lepSF_json/Efficiencies_muon_generalTracks_Z_Run2016_UL_SingleMuonTriggers_schemaV2.json')
    eleSFjson_path = os.path.join(os.environ['CMSSW_BASE'], 'src/JMTucker/MFVNeutralino/python/central_jsons/lepSF_json/electron_trigsf_runII.json')
elif (year == 2017) :
    #2017 
    pujson_path = os.path.join(os.environ['CMSSW_BASE'], 'src/JMTucker/MFVNeutralino/python/central_jsons/PU_json/17UL/puWeights.json.gz')
    mujson_path = os.path.join(os.environ['CMSSW_BASE'], 'src/JMTucker/MFVNeutralino/python/central_jsons/lep_eff/muon17UL_Z.json.gz')
    elejson_path = os.path.join(os.environ['CMSSW_BASE'], 'src/JMTucker/MFVNeutralino/python/central_jsons/lep_eff/electron17UL.json.gz')
    muSFjson_path = os.path.join(os.environ['CMSSW_BASE'], 'src/JMTucker/MFVNeutralino/python/central_jsons/lepSF_json/Efficiencies_muon_generalTracks_Z_Run2017_UL_SingleMuonTriggers_schemaV2.json')
    eleSFjson_path = os.path.join(os.environ['CMSSW_BASE'], 'src/JMTucker/MFVNeutralino/python/central_jsons/lepSF_json/electron_trigsf_runII.json')
elif (year == 2018) :
    # #2018 
    pujson_path = os.path.join(os.environ['CMSSW_BASE'], 'src/JMTucker/MFVNeutralino/python/central_jsons/PU_json/18UL/puWeights.json.gz')
    mujson_path = os.path.join(os.environ['CMSSW_BASE'], 'src/JMTucker/MFVNeutralino/python/central_jsons/lep_eff/muon18UL_Z.json.gz')
    elejson_path = os.path.join(os.environ['CMSSW_BASE'], 'src/JMTucker/MFVNeutralino/python/central_jsons/lep_eff/electron18UL.json.gz')
    muSFjson_path = os.path.join(os.environ['CMSSW_BASE'], 'src/JMTucker/MFVNeutralino/python/central_jsons/lepSF_json/Efficiencies_muon_generalTracks_Z_Run2018_UL_SingleMuonTriggers_schemaV2.json')
    eleSFjson_path = os.path.join(os.environ['CMSSW_BASE'], 'src/JMTucker/MFVNeutralino/python/central_jsons/lepSF_json/electron_trigsf_runII.json')
else :
    print("NO YEAR MATCHED; YEARS ARE 2018, 2017, 20161, and 20162")

mfvWeight = cms.EDProducer('MFVWeightProducer',
                           throw_if_no_mcstat = cms.bool(True),
                           mevent_src = cms.InputTag('mfvEvent'),
                           enable = cms.bool(True),
                           prints = cms.untracked.bool(False),
                           histos = cms.untracked.bool(True),
                           partial_mc_stats_weight = cms.double(1),
                           weight_gen = cms.bool(True),
                           weight_gen_sign_only = cms.bool(False),
                           weight_pileup = cms.bool(True), #using central values from json
                           pileup_weights = cms.vdouble(*get_pileup_weights('default')),
                           weight_npv = cms.bool(False),
                           npv_weights = cms.vdouble(),
                           misc_weight_indices = cms.vint32(),
                           # Signal submission sets the per-vertex SF. The producer applies its square.
                           trackmover_vertex_sf = cms.double(1.0),
                           # ggH pT(H) weight: NNLOPS (HJ-MiNLO, normalized to N3LO) / POWHEG+Pythia as produced, at generator level,
                           # per pT(H) bin (edges) and per number of extra gen jets (1, 2, >= 3). Derivation: PR #48.
                           weight_ggH_pTH = cms.bool(False),
                           ggH_pTH_edges = cms.vdouble(100.0, 120.0, 140.0, 160.0, 180.0, 200.0, 225.0, 250.0, 280.0, 320.0, 380.0, 450.0, 600.0, 1500.0),
                           ggH_pTH_ratios_1j = cms.vdouble(0.9047422944733913, 0.9118508545996532, 0.854037059589201, 0.8425055534852021, 0.8606675328799522, 0.7914166138074096, 0.6997657574861095, 0.717412895938598, 0.6343182463950245, 0.6003785675292814, 0.5796589345612941, 0.47057260419270974, 0.4622456814687563),
                           ggH_pTH_ratios_2j = cms.vdouble(1.0167383966220183, 1.0457218502783694, 1.106966817174655, 1.0799341046532362, 0.9716130849895519, 0.9353265893160414, 0.9045041768925599, 0.7448438727116249, 0.7777072283878846, 0.662947238071252, 0.6846699464714096, 0.5740284069367989, 0.5548053768475356),
                           ggH_pTH_ratios_3j = cms.vdouble(1.124706486883503, 1.0821701218564512, 1.1499724267043006, 1.0606421043360774, 1.0340687499180647, 0.9617991431417959, 0.9119674186482921, 0.9314431231605251, 0.854458790954294, 0.7463698960288764, 0.632168404911742, 0.6179078550196276, 0.6395544176681391),
                           apply_lepsf = cms.bool(True) if (use_Lepton_triggers or use_Muon_triggers or use_Electron_triggers) else cms.bool(False),
                           apply_roccor = cms.bool(False), # cms.bool(True) if use_Lepton_triggers else cms.bool(False), #rochester corrections for muons: we turned this off after seeing large weights; we're insensitive to muon momentum anyway
                           produce_variation_weights = cms.bool(False),
                           pujson = cms.string(pujson_path),
                           elejson = cms.string(elejson_path),
                           mujson = cms.string(mujson_path),
                           muSFjson = cms.string(muSFjson_path),
                           eleSFjson = cms.string(eleSFjson_path),
                           )

def half_mc_by_lumi(process, first=True):
    assert hasattr(process, 'mfvWeight')
    process.load('JMTucker.Tools.HalfMCByLumi_cfi')
    process.HalfMCByLumi.first = first
    for p in process.paths.itervalues():
        p.replace(process.mfvWeight, process.HalfMCByLumi * process.mfvWeight)
    process.mfvWeight.partial_mc_stats_weight = 0.5 # generally not different by more than 0.1%

def quarter_mc_by_lumi(process, first=True, second=False, third=False, fourth=False):
    assert hasattr(process, 'mfvWeight')
    process.load('JMTucker.Tools.QuarterMCByLumi_cfi')
    process.QuarterMCByLumi.first = first
    process.QuarterMCByLumi.second = second
    process.QuarterMCByLumi.third = third
    process.QuarterMCByLumi.fourth = fourth
    nquarters = [first,second,third,fourth].count(True)
    for p in process.paths.itervalues():
        p.replace(process.mfvWeight, process.QuarterMCByLumi * process.mfvWeight)
    process.mfvWeight.partial_mc_stats_weight = 0.25 * nquarters 
