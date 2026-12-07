import FWCore.ParameterSet.Config as cms

from JMTucker.MFVNeutralino.VertexSelector_cfi import *
from JMTucker.MFVNeutralino.AnalysisCuts_cfi import *
from JMTucker.MFVNeutralino.WeightProducer_cfi import *

mfvAnalysisCutsGE1Vtx = mfvAnalysisCuts.clone(min_nvertex = 1)
mfvAnalysisCutsPreSelEvtFilt = mfvAnalysisCuts.clone(min_nvertex = 0)

mfvMiniTree = cms.EDAnalyzer('MFVMiniTreer',
                             event_src = cms.InputTag('mfvEvent'),
                             vertex_src = cms.InputTag('mfvSelectedVerticesTight'),
                             weight_src = cms.InputTag('mfvWeight'),
                             ggH_pTH_weight_src = cms.InputTag('mfvWeight', 'ggHpTHweight'),
                             save_tracks = cms.bool(True),
                             no_tree = cms.bool(False),
                             calo_jet_variation = cms.string('nominal'),
                             calo_jet_jes_shift = mfvAnalysisCuts.calo_jet_jes_shift,
                             calo_jet_jer_rho = mfvAnalysisCuts.calo_jet_jer_rho,
                             )

#pMiniTree = cms.Path(mfvWeight * mfvSelectedVerticesTight * mfvAnalysisCutsGE1Vtx * mfvMiniTree) #Alec commented
pMiniTree = cms.Path(mfvSelectedVerticesTight * mfvWeight * mfvAnalysisCutsGE1Vtx * mfvMiniTree)

# Calo-jet JES/JER variations of the displaced-dijet offline cuts (interface/CaloJetVariations.h),
# for the signal uncertainty from calo-jet energy scale and resolution.
# Each variation gets its own AnalysisCuts and MiniTreer in its own path, so the nominal tree above
# is untouched and mfvMiniTreeCalo<Variation>/t holds exactly the events that pass with the varied
# calo jets (same >= 1 vertex selection as the nominal tree, no tracks saved). The uncertainty is
# the signal yield in each of these trees relative to mfvMiniTree/t. minitree.py drops these paths for data.
calo_jet_variations = [('JesUp', 'jes_up'), ('JesDown', 'jes_down'), ('Jer', 'jer'), ('JerUp', 'jer_up'), ('JerDown', 'jer_down')]
calo_jet_variation_paths = []
for _suffix, _variation in calo_jet_variations:
    _cuts = mfvAnalysisCutsGE1Vtx.clone(calo_jet_variation = _variation)
    _tree = mfvMiniTree.clone(calo_jet_variation = _variation, save_tracks = False)
    globals()['mfvAnalysisCutsGE1VtxCalo' + _suffix] = _cuts
    globals()['mfvMiniTreeCalo' + _suffix] = _tree
    globals()['pMiniTreeCalo' + _suffix] = cms.Path(mfvSelectedVerticesTight * mfvWeight * _cuts * _tree)
    calo_jet_variation_paths.append('pMiniTreeCalo' + _suffix)
del _suffix, _variation, _cuts, _tree

mfvAnalysisCutsGE1VtxNtk3    = mfvAnalysisCutsGE1Vtx.clone(vertex_src = 'mfvSelectedVerticesTightNtk3')
mfvAnalysisCutsGE1VtxNtk4    = mfvAnalysisCutsGE1Vtx.clone(vertex_src = 'mfvSelectedVerticesTightNtk4')
mfvAnalysisCutsGE1VtxNtk3or4 = mfvAnalysisCutsGE1Vtx.clone(vertex_src = 'mfvSelectedVerticesTightNtk3or4')
mfvAnalysisCutsGE1VtxNtk3or5 = mfvAnalysisCutsGE1Vtx.clone(vertex_src = 'mfvSelectedVerticesTightNtk3or5')
mfvAnalysisCutsGE1VtxNtk4or5 = mfvAnalysisCutsGE1Vtx.clone(vertex_src = 'mfvSelectedVerticesTightNtk4or5')
mfvAnalysisCutsGE1VtxNtk3or4exact = mfvAnalysisCutsGE1Vtx.clone(vertex_src = 'mfvSelectedVerticesTightNtk3or4', ntracks01_0=4, ntracks01_1=3)
mfvAnalysisCutsGE1VtxNtk3or5exact = mfvAnalysisCutsGE1Vtx.clone(vertex_src = 'mfvSelectedVerticesTightNtk3or5', ntracks01_0=5, ntracks01_1=3)
mfvAnalysisCutsGE1VtxNtk4or5exact = mfvAnalysisCutsGE1Vtx.clone(vertex_src = 'mfvSelectedVerticesTightNtk4or5', ntracks01_0=5, ntracks01_1=4)

mfvAnalysisCutsPreSelEvtFilt    = mfvAnalysisCutsPreSelEvtFilt.clone(vertex_src = 'mfvSelectedVerticesTight') 

mfvMiniTreeNtk3    = mfvMiniTree.clone(vertex_src = 'mfvSelectedVerticesTightNtk3')
mfvMiniTreeNtk4    = mfvMiniTree.clone(vertex_src = 'mfvSelectedVerticesTightNtk4')
mfvMiniTreeNtk3or4 = mfvMiniTree.clone(vertex_src = 'mfvSelectedVerticesTightNtk3or4')
mfvMiniTreeNtk3or5 = mfvMiniTree.clone(vertex_src = 'mfvSelectedVerticesTightNtk3or5')
mfvMiniTreeNtk4or5 = mfvMiniTree.clone(vertex_src = 'mfvSelectedVerticesTightNtk4or5')
mfvMiniTreeNtk3or4exact = mfvMiniTree.clone(vertex_src = 'mfvSelectedVerticesTightNtk3or4')
mfvMiniTreeNtk3or5exact = mfvMiniTree.clone(vertex_src = 'mfvSelectedVerticesTightNtk3or5')
mfvMiniTreeNtk4or5exact = mfvMiniTree.clone(vertex_src = 'mfvSelectedVerticesTightNtk4or5')

# we currently disable the presel tree to save on space (particularly important for backgrounds)
mfvMiniTreePreSelEvtFilt = mfvMiniTree.clone(vertex_src = 'mfvSelectedVerticesTightNtk3', no_tree = cms.bool(True))

#pMiniTreeNtk3    = cms.Path(mfvWeight * mfvSelectedVerticesTightNtk3    * mfvAnalysisCutsGE1VtxNtk3    * mfvMiniTreeNtk3)
#pMiniTreeNtk4    = cms.Path(mfvWeight * mfvSelectedVerticesTightNtk4    * mfvAnalysisCutsGE1VtxNtk4    * mfvMiniTreeNtk4)
#pMiniTreeNtk3or4 = cms.Path(mfvWeight * mfvSelectedVerticesTightNtk3or4 * mfvAnalysisCutsGE1VtxNtk3or4 * mfvMiniTreeNtk3or4)
#pMiniTreeNtk3or5 = cms.Path(mfvWeight * mfvSelectedVerticesTightNtk3or5 * mfvAnalysisCutsGE1VtxNtk3or5 * mfvMiniTreeNtk3or5)
#pMiniTreeNtk4or5 = cms.Path(mfvWeight * mfvSelectedVerticesTightNtk4or5 * mfvAnalysisCutsGE1VtxNtk4or5 * mfvMiniTreeNtk4or5)
#pMiniTreeNtk3or4exact = cms.Path(mfvWeight * mfvSelectedVerticesTightNtk3or4 * mfvAnalysisCutsGE1VtxNtk3or4exact * mfvMiniTreeNtk3or4exact)
#pMiniTreeNtk3or5exact = cms.Path(mfvWeight * mfvSelectedVerticesTightNtk3or5 * mfvAnalysisCutsGE1VtxNtk3or5exact * mfvMiniTreeNtk3or5exact)
#pMiniTreeNtk4or5exact = cms.Path(mfvWeight * mfvSelectedVerticesTightNtk4or5 * mfvAnalysisCutsGE1VtxNtk4or5exact * mfvMiniTreeNtk4or5exact)

#pMiniTreePreSelEvtFilt    = cms.Path(mfvWeight * mfvSelectedVerticesTight    * mfvAnalysisCutsPreSelEvtFilt    * mfvMiniTreePreSelEvtFilt)  #Alec commented this block

pMiniTreeNtk3    = cms.Path(mfvSelectedVerticesTightNtk3 * mfvWeight * mfvAnalysisCutsGE1VtxNtk3    * mfvMiniTreeNtk3)
pMiniTreeNtk4    = cms.Path(mfvSelectedVerticesTightNtk4 * mfvWeight * mfvAnalysisCutsGE1VtxNtk4    * mfvMiniTreeNtk4)
pMiniTreeNtk3or4 = cms.Path(mfvSelectedVerticesTightNtk3or4 * mfvWeight * mfvAnalysisCutsGE1VtxNtk3or4 * mfvMiniTreeNtk3or4)
pMiniTreeNtk3or5 = cms.Path(mfvSelectedVerticesTightNtk3or5 * mfvWeight * mfvAnalysisCutsGE1VtxNtk3or5 * mfvMiniTreeNtk3or5)
pMiniTreeNtk4or5 = cms.Path(mfvSelectedVerticesTightNtk4or5 * mfvWeight * mfvAnalysisCutsGE1VtxNtk4or5 * mfvMiniTreeNtk4or5)
pMiniTreeNtk3or4exact = cms.Path(mfvSelectedVerticesTightNtk3or4 * mfvWeight * mfvAnalysisCutsGE1VtxNtk3or4exact * mfvMiniTreeNtk3or4exact)
pMiniTreeNtk3or5exact = cms.Path(mfvSelectedVerticesTightNtk3or5 * mfvWeight * mfvAnalysisCutsGE1VtxNtk3or5exact * mfvMiniTreeNtk3or5exact)
pMiniTreeNtk4or5exact = cms.Path(mfvSelectedVerticesTightNtk4or5 * mfvWeight * mfvAnalysisCutsGE1VtxNtk4or5exact * mfvMiniTreeNtk4or5exact)

pMiniTreePreSelEvtFilt    = cms.Path(mfvSelectedVerticesTight * mfvWeight * mfvAnalysisCutsPreSelEvtFilt    * mfvMiniTreePreSelEvtFilt)
