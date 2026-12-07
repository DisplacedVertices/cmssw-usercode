#!/usr/bin/env python

import os, sys, re, math, glob, argparse
from collections import OrderedDict
from JMTucker.Tools.ROOTTools import ROOT
from JMTucker.Tools import Samples
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ForLimits'))
from sig_and_bkg_configs import template_norms

eras = ['20161', '20162', '2017', '2018']

labels = {
    'All':            'All events',
    'Trigger':        'Trigger',
    'OfflineLepton':  'Offline lepton selection',
    'OfflineTrigger': 'Offline trigger selection',
    'LeptonHTVeto':   'Lepton and HT trigger vetoes',
    'METFilters':     'MET filters',
    'OneVertex':      '>= 1 vertex (>= 3 tracks, inside beampipe)',
    'Dbv':            '  dBV',
    'Ntracks':        '  Ntracks',
    'DbvErr':         '  sigma(dBV)',
    'Mtrk':           '  mtrk',
    'Sumpt':          '  sum pT',
    'TwoVertices':    '>= 2 vertices',
    }

parser = argparse.ArgumentParser(description='Cutflow table from cutflow.py outputs (merged per sample)')
parser.add_argument('inputs', nargs='+', help='cutflow.py output files, or directories holding them')
parser.add_argument('--channel', required=True, choices=['lep', 'bjet'])
parser.add_argument('--latex', action='store_true')
args = parser.parse_args()

fns = []
for x in args.inputs:
    fns += sorted(glob.glob(os.path.join(x, '*.root'))) if os.path.isdir(x) else [x]

def point_name(sample_name):
    return re.sub(r'^(Wplus|Wminus|ggZ|Z)H', 'VH', sample_name.rsplit('_', 1)[0])

points = OrderedDict()
row_names = None
for fn in fns:
    sample = getattr(Samples, os.path.basename(fn).replace('.root', ''), None)
    if sample is None:
        continue
    era = sample.name.rsplit('_', 1)[1]
    f = ROOT.TFile.Open(fn)
    t = f.Get('SimpleTriggerResults/t')
    branches = sorted(b.GetName() for b in t.GetListOfBranches() if re.match(r'^cf\d\d', b.GetName()))
    names = [b[4:] for b in branches]
    if row_names is None:
        row_names = names
    assert names == row_names, (fn, names)
    lumi = template_norms['lumi'][args.channel][eras.index(era)]
    norm = sample.xsec * lumi
    scale = sample.partial_weight(f) * lumi
    p = points.setdefault(point_name(sample.name), dict((n, [0., 0., 0]) for n in names))
    def sums(cut):
        h = ROOT.TH1D('h_sums_cutflow', '', 1, 0, 1)
        h.Sumw2()
        t.Project(h.GetName(), '0.5', 'weight*(%s)' % cut)
        r = h.GetBinContent(1), h.GetBinError(1)**2
        h.Delete()
        return r
    w_all, w2_all = sums('1')
    for b, n in zip(branches, names):
        if n == 'All':
            p[n][0] += norm
            p[n][2] += int(t.GetEntries())
            continue
        w, w2 = sums(b)
        eff = w / w_all
        p[n][0] += w * scale
        p[n][1] += ((1 - eff)**2 * w2 + eff**2 * (w2_all - w2)) * scale**2
        p[n][2] += int(t.GetEntries(b))
    f.Close()

if not points:
    sys.exit('no cutflow.py outputs for known samples in %s' % ' '.join(args.inputs))

def sig(x, n=2):
    if x == 0:
        return '0'
    d = n - 1 - int(math.floor(math.log10(abs(x))))
    if abs(round(x, d)) >= 10.**(n - d):
        d -= 1
    return '%.*f' % (max(d, 0), round(x, d))

def pm(v, var):
    e = var**0.5
    if e == 0:
        return sig(v)
    n = 2 if e / 10.**math.floor(math.log10(e)) < 2 else 1
    d = n - 1 - int(math.floor(math.log10(e)))
    if round(e, d) >= 10.**(n - d):
        d -= 1
    return '%.*f +- %.*f' % (max(d, 0), round(v, d), max(d, 0), round(e, d))

if args.latex:
    print r'\begin{tabular}{l' + 'r' * len(points) + '}'
    print r'\hline'
    print 'Selection & ' + ' & '.join(n.replace('_', r'\_') for n in points) + r' \\'
    print r'\hline'
    for n in row_names:
        print labels.get(n, n).strip().replace('>=', r'$\geq$') + ' & ' + ' & '.join('$%s$' % pm(p[n][0] / p[row_names[0]][0], p[n][1] / p[row_names[0]][0]**2).replace('+-', r'\pm') for p in points.values()) + r' \\'
    print r'\hline'
    print r'\end{tabular}'
else:
    w = max(len(labels.get(n, n)) for n in row_names)
    for pname, p in points.items():
        print pname
        print '  %-*s %24s %22s %10s %10s' % (w, 'selection', 'yield', 'cumul.', 'relative', 'events')
        prev = None
        for n in row_names:
            v, e, raw = p[n]
            tot = p[row_names[0]][0]
            rel = v / prev if prev else 1.
            print '  %-*s %24s %22s %10s %10i' % (w, labels.get(n, n), pm(v, e), pm(v / tot, e / tot**2), sig(rel), raw)
            prev = v
        print
