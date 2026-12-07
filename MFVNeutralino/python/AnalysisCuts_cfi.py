import FWCore.ParameterSet.Config as cms
from JMTucker.MFVNeutralino.NtupleCommon import use_BTagDispJet_vetoLepHT_triggers, use_BTag_triggers, use_DispJet_triggers, use_MET_triggers, use_Lepton_triggers, use_Muon_triggers, use_Electron_triggers, use_DisplacedLepton_triggers

if use_BTagDispJet_vetoLepHT_triggers or use_BTag_triggers or use_DispJet_triggers:
  apply_presel = cms.int32(6)  
elif use_MET_triggers:
  apply_presel = cms.int32(5)
elif use_Lepton_triggers:
  apply_presel = cms.int32(2)
elif use_Muon_triggers:
  apply_presel = cms.int32(2)
elif use_Electron_triggers:
  apply_presel = cms.int32(2)
else:
  apply_presel = cms.int32(1)

mfvAnalysisCuts = cms.EDFilter('MFVAnalysisCuts',
                               mevent_src = cms.InputTag('mfvEvent'),
                               apply_presel = apply_presel,  # 1 = jets, 2 = el/mu, 3 = jets OR bjet/displaced dijet triggers, 4 = bjet/displaced dijet triggers veto HT trigger, 5 = MET trigger
                                                             # 6 = bjets/displaced dijet (with HT and lepton veto, when enabled)
                               require_met_filters = cms.bool(True),
                               require_bquarks  = cms.bool(False),
                               require_trigbit  = cms.bool(True),
                               require_trig_obj_match = cms.bool(False), # note only implemented for PF/calo jets. We found it to be inefficient for the displacement triggers in 2016 for some reason
                               require_gen_sumdbv  = cms.bool(False),
                               require_bjet_psel   = cms.bool(True) if (use_BTagDispJet_vetoLepHT_triggers or use_BTag_triggers or use_DispJet_triggers) else cms.bool(False) , # Used to turn on/off the nbjet requirement in bjet-trigger presel
                               require_trig_offline_cuts = cms.bool(True),
                               require_isomu27 = cms.bool(False),
                               study_btag_sf       = cms.bool(False),
                               study_btag_sfvar    = cms.int32(0), # Only used if above bool = True. Set to +1 for up-var, -1 for dn-var, 0 for central val
                               dijet_agnostic      = cms.bool(False),
                               bjet_agnostic       = cms.bool(False),
                               bjet_veto           = cms.bool(False),
                               leptonht_veto       = cms.bool(True) if (use_BTagDispJet_vetoLepHT_triggers or use_BTag_triggers or use_DispJet_triggers) else cms.bool(False),
                               study_jer           = cms.bool(False),
                               study_jes           = cms.bool(False),
                               jes_jer_var_up      = cms.bool(False), # Only used if study_jer or study_jes is true. True = var_up, False = var_down
                               # Calo-jet JES/JER variation for the displaced-dijet offline cuts (calo HT, calo-jet pT).
                               # 'nominal' leaves the cuts as they are. jes_up/jes_down scale calo jets by 1 +/- calo_jet_jes_shift;
                               # jer/jer_up/jer_down smear them with 2 sigma_JER and 2 s_JER - 1 (EXO-19-021 recipe) at rho = calo_jet_jer_rho.
                               # See interface/CaloJetVariations.h. The MiniTree runs each variation in its own path (MiniTree_cff.py).
                               calo_jet_variation  = cms.string('nominal'),
                               calo_jet_jes_shift  = cms.double(0.10),
                               calo_jet_jer_rho    = cms.double(20.),
                               btagger_choice  = cms.int32(2), # 0 = CSV, 1 = DeepCSV, 2 = DeepJet
                               btag_wp         = cms.int32(0), # 0 = Loose, 1 = Medium, 2 = Tight
                               trigbit_tostudy = cms.int32(99999),
                               # to make any of the next 3 trigger cuts work, or min/max_njets/ht, you have to set apply_presel = 0 above
                               l1_bit = cms.int32(-1),
                               trigger_bit = cms.int32(-1),
                               apply_trigger = cms.int32(0),
                               apply_displacedlepton_triggers = cms.bool(False),
                               require_displaced_lepton = cms.bool(False),
                               apply_cleaning_filters = cms.bool(False),
                               apply_muons_only = cms.bool(True) if use_Muon_triggers else cms.bool(False),
                               apply_electrons_only = cms.bool(True) if use_Electron_triggers else cms.bool(False), 
                               min_npv = cms.int32(0),
                               max_npv = cms.int32(100000),
                               min_npu = cms.double(-1e9),
                               max_npu = cms.double(1e9),
                               max_pv_ntracks = cms.int32(100000),
                               min_njets = cms.int32(0),
                               max_njets = cms.int32(100000),
                               min_nbtags = cms.vint32(0,0,0),
                               max_nbtags = cms.vint32(100000,100000,100000),
                               min_ht = cms.double(0),
                               max_ht = cms.double(1e9),
                               min_nleptons = cms.int32(0),
                               apply_vertex_cuts = cms.bool(True),
                               vertex_src = cms.InputTag('mfvSelectedVerticesTight'),
                               min_nvertex = cms.int32(2),
                               max_nvertex = cms.int32(100000),
                               ntracks01_0 = cms.int32(0),
                               ntracks01_1 = cms.int32(0),
                               min_ntracks01 = cms.int32(0),
                               max_ntracks01 = cms.int32(100000),
                               min_maxtrackpt01 = cms.double(0),
                               max_maxtrackpt01 = cms.double(1e9),
                               min_njetsntks01 = cms.int32(0),
                               min_tkonlymass01 = cms.double(0),
                               min_jetsntkmass01 = cms.double(0),
                               min_tksjetsntkmass01 = cms.double(0),
                               min_absdeltaphi01 = cms.double(0),
                               min_bs2ddist01 = cms.double(0),
                               min_bs2dsig01 = cms.double(0),
                               min_pv2ddist01 = cms.double(0),
                               min_pv3ddist01 = cms.double(0),
                               min_pv2dsig01 = cms.double(0),
                               min_pv3dsig01 = cms.double(0),
                               min_svdist2d = cms.double(0),
                               max_svdist2d = cms.double(1e9),
                               min_svdist3d = cms.double(0),
                               max_ntrackssharedwpv01 = cms.int32(100000),
                               max_ntrackssharedwpvs01 = cms.int32(100000),
                               max_fractrackssharedwpv01 = cms.double(1e9),
                               max_fractrackssharedwpvs01 = cms.double(1e9),
                               )
