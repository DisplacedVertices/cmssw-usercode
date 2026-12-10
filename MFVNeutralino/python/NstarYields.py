import os
import numpy as np
from JMTucker.Tools import Samples
from JMTucker.MFVNeutralino import AnalysisConstants

def get_exclusive_yields(fs, scales):
    tot = {}
    var = {}
    for f, scale in zip(fs, scales):
        events = {}
        for ntk, tree_path in [(3, 'mfvMiniTreeNtk3/t'), (4, 'mfvMiniTreeNtk4/t'), (5, 'mfvMiniTree/t')]:
            tree = f.Get(tree_path)
            tree.SetBranchStatus('*', 0)
            for branch in ['run', 'lumi', 'event', 'nvtx', 'weight']:
                tree.SetBranchStatus(branch, 1)
            for entry in tree:
                events.setdefault((entry.run, entry.lumi, entry.event), [entry.weight, {}])[1][ntk] = ord(entry.nvtx)
        for weight, nvtx in events.itervalues():
            ntks = sorted([ntk for ntk, n in nvtx.items() for i in range(n)], reverse=True)
            if len(ntks) == 1:
                cat = ('1v', ntks[0])
            elif ntks[0] == ntks[1]:
                cat = ('2v', ntks[0])
            else:
                cat = ('2v', 'Ntk%dor%d' % (ntks[1], ntks[0]))
            tot[cat] = tot.get(cat, 0.0) + weight * scale
            var[cat] = var.get(cat, 0.0) + (weight * scale)**2
    return dict((cat, (tot[cat], np.sqrt(var[cat]))) for cat in tot)

def get_mc_scale(f, bjet):
    sample_name = os.path.basename(f.GetName()).replace('.root', '')
    mcsample = getattr(Samples, sample_name)
    era = sample_name.rsplit('_', 1)[1]
    if bjet and era in ('2017', '2018'):
        lumi = getattr(AnalysisConstants, 'int_lumi_bjet_trig_%s' % era)
    else:
        lumi = getattr(AnalysisConstants, 'int_lumi_%s' % era)
    return mcsample.xsec * lumi / mcsample.sumw(f)
