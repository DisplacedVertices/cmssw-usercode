from JMTucker.Tools.BasicAnalyzer_cfg import *
from JMTucker.Tools.Year import year
from JMTucker.MFVNeutralino.NtupleCommon import ntuple_version_use as version, dataset, use_Lepton_triggers, use_BTagDispJet_vetoLepHT_triggers
import JMTucker.Tools.SimpleTriggerResults_cfi as SimpleTriggerResults

if use_Lepton_triggers:
    benchmarks = ['ttHToSSTo4d_tau10mm_M55'] + ['%sHToSSTodddd_tau%s_M55' % (v, tau) for tau in ('1mm', '10mm') for v in ('Wplus', 'Wminus', 'Z', 'ggZ')]
elif use_BTagDispJet_vetoLepHT_triggers:
    benchmarks = ['ggHToSSTodddd_tau1mm_M55', 'mfv_stopdbardbar_tau001000um_M0200', 'mfv_stopdbardbar_tau000300um_M0400', 'mfv_neu_tau001000um_M0400']
else:
    raise ValueError('cutflow.py needs use_Lepton_triggers or use_BTagDispJet_vetoLepHT_triggers')

sample_files(process, '%s_%s' % (benchmarks[0], year), dataset, 1)
tfileservice(process, 'cutflow.root')
cmssw_from_argv(process)

process.options = cms.untracked.PSet(
    wantSummary = cms.untracked.bool(True),
    SkipEvent = cms.untracked.vstring('ProductNotFound'),
    )

process.load('JMTucker.MFVNeutralino.VertexSelector_cfi')
process.load('JMTucker.MFVNeutralino.WeightProducer_cfi')
process.load('JMTucker.MFVNeutralino.AnalysisCuts_cfi')

preselection = process.mfvAnalysisCuts.clone(apply_vertex_cuts = False)

if use_Lepton_triggers:
    event_rows = [
        ('Trigger',        preselection.clone(require_met_filters = False, require_trig_offline_cuts = False)),
        ('OfflineLepton',  preselection.clone(require_met_filters = False)),
        ('METFilters',     preselection),
        ]
else:
    event_rows = [
        ('Trigger',        preselection.clone(require_met_filters = False, leptonht_veto = False, require_trig_offline_cuts = False)),
        ('OfflineTrigger', preselection.clone(require_met_filters = False, leptonht_veto = False)),
        ('LeptonHTVeto',   preselection.clone(require_met_filters = False)),
        ('METFilters',     preselection),
        ]

tight = process.mfvSelectedVerticesTight
loose = process.mfvSelectedVertices
vertex_cuts = [
    ('Dbv',      'min_bsbs2ddist',      0.),
    ('Ntracks',  'min_ntracks',         0),
    ('DbvErr',   'max_rescale_bs2derr', 1e9),
    ('Mtrk',     'min_tkonlymass',      0.),
    ('Sumpt',    'min_sumpt',           0.),
    ]
tightened = set(p for p in tight.parameterNames_() if p != 'mevent_src' and getattr(tight, p).value() != getattr(loose, p).value())
assert tightened <= set(p for _, p, _ in vertex_cuts), tightened
assert all(getattr(tight, p).value() != off for _, p, off in vertex_cuts)

vertex_rows = []
for i in xrange(len(vertex_cuts) + 1):
    name = vertex_cuts[i-1][0] if i else 'OneVertex'
    if i == len(vertex_cuts):
        vertex_rows.append((name, 'mfvSelectedVerticesTight'))
    else:
        selector_name = 'cutflowVertices' + name
        setattr(process, selector_name, tight.clone(**dict((p, off) for _, p, off in vertex_cuts[i:])))
        vertex_rows.append((name, selector_name))

rows = [('All', [], [])]
filters = []
for name, cut in event_rows:
    setattr(process, 'cutflow' + name, cut)
    filters.append(cut)
    rows.append((name, [], list(filters)))
selectors = []
for name, selector_name in vertex_rows:
    nvertex = process.mfvAnalysisCuts.clone(vertex_src = selector_name, min_nvertex = 1)
    setattr(process, 'cutflow' + name, nvertex)
    selectors.append(getattr(process, selector_name))
    filters.append(nvertex)
    rows.append((name, list(selectors), list(filters)))
rows.append(('TwoVertices', list(selectors), filters + [process.mfvAnalysisCuts]))

for i, (name, path_selectors, path_filters) in enumerate(rows):
    seq = None
    for m in path_selectors + [process.mfvWeight] + path_filters:
        seq = m if seq is None else seq * m
    setattr(process, 'cf%02i%s' % (i, name), cms.Path(seq))

SimpleTriggerResults.setup_endpath(process, weight_src = 'mfvWeight')


if __name__ == '__main__' and hasattr(sys, 'argv') and 'submit' in sys.argv:
    from JMTucker.Tools.MetaSubmitter import *
    from JMTucker.MFVNeutralino.TrackMoverWeights import trackmover_weight_modifier

    samples = [getattr(Samples, '%s_%s' % (b, year)) for b in benchmarks]
    set_splitting(samples, dataset, 'histos')

    cs = CondorSubmitter('CutFlow' + version,
                         ex = year,
                         dataset = dataset,
                         pset_modifier = chain_modifiers(per_sample_pileup_weights_modifier(), ttH_duplicate_check_modifier, ggH_pTH_weight_modifier, trackmover_weight_modifier(use_Lepton_triggers, use_BTagDispJet_vetoLepHT_triggers)),
                         )
    cs.submit_all(samples)
