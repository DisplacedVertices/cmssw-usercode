"""Configure the nominal TrackMover correction from the per-vertex SF CSV."""

from bisect import bisect_left
import csv
import math
import os
import sys


YEARS = {20161: '2016', 20162: '2016', 2017: '2017+2018', 2018: '2017+2018'}
RPV_MODELS = {
    'mfv_neu': 'neu->tbs',
    'mfv_stopdbardbar': 'stop->dd',
    'mfv_stopbbarbbar': 'stop->bb',
}


def _read_scale_factors(filename):
    tables = {}
    options = {} if sys.version_info[0] < 3 else {'newline': ''}
    with open(filename, 'rb' if sys.version_info[0] < 3 else 'r', **options) as source:
        for row in csv.reader(source):
            if not row or not row[0].strip():
                continue
            label = row[0].strip()
            if ' signals ' in label:
                model, year = label.split(' signals ')
                masses = tables.setdefault((model, year), {})
                lifetimes = [int(cell[:-2]) * (1000 if cell.endswith('mm') else 1)
                             if cell else None for cell in row[1:]]
                continue
            mass = int(label[1:])
            masses[mass] = {lifetime: float(sf) for lifetime, sf in zip(lifetimes, row[1:])
                            if lifetime is not None and sf.strip()}
            if not masses[mass] or any(sf <= 0 or math.isinf(sf) or math.isnan(sf)
                                       for sf in masses[mass].values()):
                raise ValueError('Invalid TrackMover SF row: %s %s %s' % (model, year, label))
    return tables


def _bracket(points, value):
    """Return the bracketing knots, using the boundary knot outside the grid."""
    knots = sorted(points)
    i = bisect_left(knots, value)
    upper = knots[min(i, len(knots) - 1)]
    lower = upper if value == upper or i == 0 or i == len(knots) else knots[i - 1]
    return lower, upper


def _linear(points, value):
    lower, upper = _bracket(points, value)
    if lower == upper:
        return points[lower]
    fraction = (value - lower) / float(upper - lower)
    return points[lower] + fraction * (points[upper] - points[lower])


def interpolate(masses, mass, tau):
    """Value at (mass in GeV, ctau in um): linear first in ctau, then in mass, boundary values outside the grid."""
    lower, upper = _bracket(masses, mass)
    return _linear({m: _linear(masses[m], tau) for m in (lower, upper)}, mass)


def _signal_point(sample, use_lepton_triggers, use_displacement_triggers):
    if not sample.is_mc:
        return None
    if sample.is_signal:
        model, mass, tau = sample.model, sample.mass, sample.tau
    elif use_displacement_triggers and sample.name.startswith('mfv_'):
        # The separate highM lists lack the usual signal metadata. Require
        # actual list membership and leave the shared sample objects untouched.
        from JMTucker.Tools import Samples
        if not any(sample in group for name, group in Samples.registry.d_lists.items()
                   if '_highM_samples_' in name):
            return None
        model, mass, tau = Samples._model(sample), Samples._mass(sample), Samples._tau(sample)
    else:
        return None

    if use_lepton_triggers and model.startswith(('ttHToSS', 'WplusHToSS', 'WminusHToSS',
                                                  'ZHToSS', 'ggZHToSS')):
        return 'VH', mass, tau
    if use_displacement_triggers:
        if model.startswith(('ttHToSS', 'VBFHToSS', 'ggHToSS')):
            return 'ggH', mass, tau
        if model in RPV_MODELS:
            return RPV_MODELS[model], mass, tau
    if use_lepton_triggers or use_displacement_triggers:
        raise ValueError('No TrackMover calibration mapping for %s in this trigger channel' % sample.name)
    return None


def trackmover_weight_modifier(use_lepton_triggers, use_displacement_triggers):
    """Embed the interpolated per-vertex SF in each signal job before submission."""
    tables = {}

    def modifier(sample):
        point = _signal_point(sample, use_lepton_triggers, use_displacement_triggers)
        if point is None:
            return [], []
        model, mass, tau = point
        if not tables:
            filename = os.path.join(os.environ['CMSSW_BASE'], 'src', 'JMTucker', 'MFVNeutralino',
                                    'test', 'TrackMover', 'trackmover_sf.csv')
            tables.update(_read_scale_factors(filename))
        masses = tables[model, YEARS[int(sample.name.rsplit('_', 1)[1])]]
        vertex_sf = interpolate(masses, mass, tau)
        if (mass < min(masses) or mass > max(masses)
                or any(tau < min(masses[m]) or tau > max(masses[m]) for m in _bracket(masses, mass))):
            print('TrackMover: %s is outside the %s grid. Using boundary value(s), per-vertex SF = %g.'
                  % (sample.name, model, vertex_sf))
        return ['process.mfvWeight.trackmover_vertex_sf = cms.double(%r)' % vertex_sf], []

    return modifier
