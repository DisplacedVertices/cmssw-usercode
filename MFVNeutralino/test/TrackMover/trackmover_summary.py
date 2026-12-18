#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Summarize eta-weighted TrackMover results, fill missing points and cap uncertainties."""

import argparse
import codecs
import csv
import io
import os
import re
import sys
import tempfile


FIELDS = ('sf', 'total_rel', 'sf_abs_unc')
YEARS = {'2016': '20161p2', '2017+2018': '2017p8'}
# Fill five missing neu->tbs points in each era using measured central SFs
# at the same lifetime and in the same era, based on the closest available
# mass with a measured value. For M800 at 1 mm, copy the M400 SF and 
# uncertainty at 1 mm. For M400 and M800 at 10 and 30 mm, copy the M200 SF
# at the matching lifetime.
#
# For the 10 and 30 mm points, use the largest relative uncertainty
# among dedicated measurements at 1, 10, or 30 mm in the same era. Shorter
# lifetimes have different behavior. The absolute uncertainty is the copied
# SF times that relative uncertainty.
TBS_UNCERTAINTY_POINTS = ((200, 1000), (200, 10000), (200, 30000), (400, 1000))
TBS_DONORS = {('neu->tbs', year, mass, ctau): ('neu->tbs', year, donor_mass, ctau)
              for year in YEARS.values()
              for mass, ctau, donor_mass in ((400, 10000, 200), (400, 30000, 200),
                                             (800, 1000, 400), (800, 10000, 200),
                                             (800, 30000, 200))}

# For these 2016 rows, use the 2017+2018 calibration at the same mass and
# lifetime. For 2016, VH M15 has very low signal efficiency and an unstable
# emulation estimate. The 2017+2018 ggH M40 and M55 measurements are also significantly
# better determined than 2016. Use the same era for ggH M15, where the relative uncertainty
# remains at 100%. The measured M40/M55 comparisons support the direction of
# the central shift, i.e. these choices result in SFs that scale our signal yield down and
# result in weaker limits, so they are conservative. Copy both uncertainties after capping at 100% error
# and extrapolating / filling in endpoint values that were otherwise missing.
# This assumes the calibration transfers between eras.
LATER_ERA_MASSES = {'VH': (15,), 'ggH': (15, 40, 55)}

# Endpoint lifetimes without dedicated inputs, and their donors in um.
# Recompute these from the donor even when a previous CSV already has values.
ENDPOINT_DONORS = {'VH': {100: 300}, 'ggH': {100: 1000, 100000: 10000}}


def open_csv_input(path):
    if sys.version_info[0] >= 3:
        return io.open(path, encoding='utf-8-sig', newline='')
    # Python 2's csv reader consumes bytes.
    stream = open(path, 'rb')
    if stream.read(3) != codecs.BOM_UTF8:
        stream.seek(0)
    return stream


def read_csv(path):
    with open_csv_input(path) as f:
        return list(csv.reader(f))


def read_layout(path):
    grid = []
    cells = {}
    mass_rows = set()
    for row in read_csv(path):
        label = row[0].strip() if row else ''
        if label == 'Note that :':
            break
        if ' signals ' in label:
            model, year = label.rsplit(' signals ', 1)
            lifetimes = {}
            for col, value in enumerate(row[1:], 1):
                if value.strip():
                    match = re.match(r'^(\d+)\s*(um|µm|μm|mm)\Z', value.strip())
                    if not match:
                        raise ValueError('Unrecognized lifetime: ' + value)
                    lifetime = int(match.group(1)) * (1000 if match.group(2) == 'mm' else 1)
                    lifetimes[lifetime] = col
            grid.append(row)
        elif re.match(r'^M\d+\Z', label):
            for lifetime, col in lifetimes.items():
                key = (model, YEARS[year], int(label[1:]), lifetime)
                cells[key] = (len(grid), col)
            mass_rows.add(len(grid))
            grid.append([row[0]] + [''] * (len(row) - 1))
        elif not any(cell.strip() for cell in row):
            grid.append(row)
        else:
            raise ValueError('Unrecognized layout row: ' + str(row))
    while grid and not any(grid[-1]):
        grid.pop()
    return grid, cells, mass_rows


def read_results(groups, cells):
    updates = {}
    for group in groups:
        model, sources = group[0], group[1:]
        if not sources:
            raise ValueError('Supply one or more per-mass CSVs after ' + model)
        if not any(key[0] == model for key in cells):
            raise ValueError('No signal block in the layout for ' + model)
        for source in sources:
            with open_csv_input(source) as f:
                for row in csv.DictReader(f):
                    if row['eta'] != 'weighted':
                        continue
                    key = (model, row['year'], int(row['mass_GeV']), int(row['ctau_um']))
                    if key not in cells:
                        raise ValueError('Result has no matching layout cell: %s' % (key,))
                    values = tuple(row[field] for field in FIELDS)
                    if key in updates and updates[key] != values:
                        raise ValueError('Conflicting results for %s' % (key,))
                    updates[key] = values
    return updates


def existing_grid(path, blank, mass_rows):
    if not os.path.exists(path):
        return [row[:] for row in blank]
    grid = read_csv(path)
    while grid and not any(grid[-1]):
        grid.pop()
    if len(grid) != len(blank):
        raise ValueError('Row count differs from the layout: ' + str(path))
    for i, (row, base) in enumerate(zip(grid, blank)):
        # Spreadsheet programs may trim or pad trailing empty columns.
        if any(row[len(base):]):
            raise ValueError('Extra populated columns in %s at row %d' % (path, i + 1))
        row[:] = (row + [''] * len(base))[:len(base)]
        heading = row[:1] if i in mass_rows else row
        expected = base[:1] if i in mass_rows else base
        if heading != expected:
            raise ValueError('Heading differs from the layout in %s at row %d' % (path, i + 1))
    return grid


def fill_grids(cells, mass_donors, endpoint_donors, sf_grid, rel_grid, abs_grid):
    measured = {}
    endpoints = []
    filled = {}
    for key in sorted(cells):
        if key in mass_donors or key in endpoint_donors:
            continue
        model, year, mass, ctau = key
        r, c = cells[key]
        sf, rel, unc = sf_grid[r][c], rel_grid[r][c], abs_grid[r][c]
        point = '%s %s M%d %d um' % key
        missing = not (sf.strip() and rel.strip())
        if missing:
            if any(x.strip() for x in (sf, rel, unc)):
                sys.stderr.write('WARNING %s: incomplete inputs; keeping existing cells\n' % point)
                continue
            if ctau in (100, 100000):
                endpoints.append(key)
            continue
        if float(rel) > 1:
            sys.stderr.write('WARNING %s: cap rel_unc from %s to 1.0000\n' % (point, rel))
            rel, unc = '1.0000', '%.4f' % abs(float(sf))
        elif not unc.strip():
            unc = '%.4f' % (abs(float(sf)) * float(rel))
        sf_grid[r][c], rel_grid[r][c], abs_grid[r][c] = sf, rel, unc
        measured.setdefault(key[:3], {})[ctau] = (sf, rel, unc)

    # Fill endpoints after all measured uncertainties are capped.
    for key in endpoints:
        point = '%s %s M%d %d um' % key
        donors = measured.get(key[:3], {})
        if not donors:
            sys.stderr.write('WARNING %s: no measured lifetime in this row; skipping endpoint fill\n' % point)
            continue
        closest = min(donors, key=lambda t: (abs(t - key[3]), t))
        sf, rel, unc = donors[closest]
        r, c = cells[key]
        sf_grid[r][c], rel_grid[r][c], abs_grid[r][c] = sf, rel, unc
        filled[key] = (sf, rel, unc)
        sys.stderr.write('WARNING %s: assigned endpoint SF=%s, rel_unc=%s, abs_unc=%s from %d um\n'
                         % (point, sf, rel, unc, closest))

    # Only the dedicated measurements contribute to the uncertainty maximum.
    max_rel = {}
    for (model, year, mass), lifetimes in sorted(measured.items()):
        if model != 'neu->tbs':
            continue
        for ctau, values in sorted(lifetimes.items()):
            if (mass, ctau) in TBS_UNCERTAINTY_POINTS:
                rel = values[1]
                if year not in max_rel or float(rel) > float(max_rel[year][0]):
                    max_rel[year] = (rel, mass, ctau)

    for key in sorted(mass_donors):
        if key not in cells:
            continue
        donor = mass_donors[key]
        point = '%s %s M%d %d um' % key
        donor_values = measured.get(donor[:3], {}).get(donor[3])
        if donor_values is None:
            raise ValueError('%s: missing SF donor M%d %d um' % (point, donor[2], donor[3]))
        if key[3] == 1000:
            values = donor_values
            sys.stderr.write('WARNING %s: copied SF=%s, rel_unc=%s, abs_unc=%s from M%d %d um\n'
                             % ((point,) + values + (donor[2], donor[3])))
        else:
            if key[1] not in max_rel:
                raise ValueError('%s: missing measured uncertainties at 1, 10, or 30 mm' % point)
            rel, unc_mass, unc_ctau = max_rel[key[1]]
            sf = donor_values[0]
            unc = '%.4f' % (abs(float(sf)) * float(rel))
            values = (sf, rel, unc)
            sys.stderr.write('WARNING %s: copied SF=%s from M%d %d um, max rel_unc=%s from M%d %d um (abs_unc=%s)\n'
                             % (point, sf, donor[2], donor[3], rel, unc_mass, unc_ctau, unc))
        r, c = cells[key]
        sf_grid[r][c], rel_grid[r][c], abs_grid[r][c] = values
        filled[key] = values
    return filled


def event_grids(blank, cells, sf_grid, abs_grid):
    event_sf, rel_up, rel_down = [[row[:] for row in blank] for _ in range(3)]
    for r, c in cells.values():
        try:
            sf = float(sf_grid[r][c])
        except ValueError:
            continue
        if not 0 < sf < float('inf'):
            continue
        event_sf[r][c] = '%.4f' % (sf ** 2)
        try:
            abs_unc = float(abs_grid[r][c])
        except ValueError:
            continue
        if not 0 <= abs_unc < float('inf'):
            continue
        # Vary both vertices together. Cap the event-level shifts for comparison.
        ratio = abs_unc / sf
        up_shift = (1 + ratio) ** 2 - 1
        down_shift = 1 - (1 - ratio) ** 2
        rel_up[r][c] = '%.4f' % min(1.0, up_shift)
        rel_down[r][c] = '%.4f' % (0.0 - min(1.0, down_shift))
    return event_sf, rel_up, rel_down


def update_grids(blank, cells, mass_rows, updates):
    grids = []
    paths = []
    for index, field in enumerate(FIELDS):
        name = 'sf_rel_unc' if field == 'total_rel' else field
        filename = 'trackmover_%s.csv' % name
        source = filename
        if field == 'total_rel' and not os.path.exists(source):
            for legacy in ('trackmover_total_rel.csv', 'trackmover_sf_rel.csv'):
                if os.path.exists(legacy):
                    source = legacy
                    break
        grid = existing_grid(source, blank, mass_rows)
        for key, values in updates.items():
            r, c = cells[key]
            grid[r][c] = values[index]
        paths.append(filename)
        grids.append(grid)

    if updates:
        rows = set(key[:3] for key in updates)
        era_rows = {(model, mass) for model, year, mass in rows
                    if mass in LATER_ERA_MASSES.get(model, ())}
        for model, mass in era_rows:
            rows.update((model, year, mass) for year in YEARS.values())
        active = {key: pos for key, pos in cells.items() if key[:3] in rows}
        endpoint_donors = {}
        for key in active:
            source_ctau = ENDPOINT_DONORS.get(key[0], {}).get(key[3])
            if source_ctau is not None and key not in updates:
                endpoint_donors[key] = key[:3] + (source_ctau,)
        # A per-mass rerun can use the measurements already in the grids.
        mass_donors = {key: donor for key, donor in TBS_DONORS.items()
                       if key in active and (key[1] == YEARS['2016'] or key not in updates)}
        donor_years = {key[1] for key in mass_donors}
        for key, pos in cells.items():
            model, year, mass, ctau = key
            if model == 'neu->tbs' and year in donor_years and (mass, ctau) in TBS_UNCERTAINTY_POINTS:
                active[key] = pos
        for donor in mass_donors.values():
            if donor in cells:
                active[donor] = cells[donor]
        # Refresh our previous substitutions while preserving measurements and manual edits.
        state_name = '.trackmover_fills.csv'
        filled = {}
        if os.path.isfile(state_name):
            for row in read_csv(state_name):
                model, year, mass, ctau, sf, rel, unc = row[:7]
                key = (model, year, int(mass), int(ctau))
                if key not in active:
                    filled[key] = tuple(row[4:])
                elif key not in updates and key not in endpoint_donors:
                    r, c = active[key]
                    if tuple(g[r][c] for g in grids) == (sf, rel, unc):
                        # Read bookkeeping from older uncertainty-only fills.
                        grids_to_clear = grids[1:] if row[7:] == ['keep_sf'] else grids
                        for grid in grids_to_clear:
                            grid[r][c] = ''
        for key in sorted(set(updates).intersection(mass_donors)):
            sys.stderr.write('WARNING %s %s M%d %d um: ignoring input for a point with no dedicated measurement\n' % key)
        filled.update(fill_grids(active, mass_donors, endpoint_donors, *grids))

        endpoint_assignments = {}
        for key, donor in sorted(endpoint_donors.items()):
            values = None
            if donor in cells:
                source_row, source_col = cells[donor]
                values = tuple(grid[source_row][source_col] for grid in grids)
            if values is None or not all(value.strip() for value in values):
                sys.stderr.write('WARNING %s %s M%d %d um: no complete endpoint donor at %d um\n'
                                 % (key + (donor[3],)))
                continue
            r, c = cells[key]
            for grid, value in zip(grids, values):
                grid[r][c] = value
            endpoint_assignments[key] = values + (donor[3],)

        for key, (r, c) in sorted(active.items()):
            model, year, mass, ctau = key
            if year != YEARS['2016'] or (model, mass) not in era_rows:
                continue
            donor = (model, YEARS['2017+2018'], mass, ctau)
            if donor not in cells:
                continue
            source_row, source_col = cells[donor]
            values = tuple(grid[source_row][source_col] for grid in grids)
            if not all(value.strip() for value in values):
                if any(value.strip() for value in values) or any(grid[r][c].strip() for grid in grids):
                    sys.stderr.write('WARNING %s %s M%d %d um: incomplete 2017+2018 donor; keeping 2016 result\n' % key)
                continue
            for grid, value in zip(grids, values):
                grid[r][c] = value
            filled.pop(key, None)
            endpoint_assignments.pop(key, None)
            sys.stderr.write('WARNING %s %s M%d %d um: used 2017+2018 SF=%s, rel_unc=%s, abs_unc=%s\n'
                             % (key + values))
        # Log the endpoint assignments that survive the era transfers.
        for key, assignment in sorted(endpoint_assignments.items()):
            sys.stderr.write('WARNING %s %s M%d %d um: assigned endpoint SF=%s, rel_unc=%s, abs_unc=%s from %d um\n'
                             % (key + assignment))
        paths.append(state_name)
        grids.append([key + filled[key] for key in sorted(filled)])

    # Derive these grids after all per-vertex caps, fills and era transfers.
    paths.extend(('trackmover_event_sf.csv', 'trackmover_event_rel_up.csv',
                  'trackmover_event_rel_down.csv'))
    grids.extend(event_grids(blank, cells, grids[0], grids[2]))

    options = dict(mode='w', encoding='utf-8', newline='') if sys.version_info[0] >= 3 else dict(mode='wb')
    staged = []
    try:
        for path, grid in zip(paths, grids):
            with tempfile.NamedTemporaryFile(dir='.', delete=False, **options) as f:
                staged.append((f.name, path))
                csv.writer(f, lineterminator='\n').writerows(grid)
        for temp, path in staged:
            getattr(os, 'replace', os.rename)(temp, path)
    finally:
        for temp, path in staged:
            if os.path.exists(temp):
                os.unlink(temp)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('layout', help='original summary CSV or a matching grid')
    parser.add_argument('--model', action='append', nargs='+', default=[],
                        help='signal label and per-mass CSVs; update, fill and cap these rows in one pass')
    args = parser.parse_args()
    blank, cells, mass_rows = read_layout(args.layout)
    updates = read_results(args.model, cells)
    # Signal jobs can finish together and update different rows of the same CSVs.
    if os.name == 'posix':
        import fcntl
        with open('.trackmover_summary.lock', 'a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            update_grids(blank, cells, mass_rows, updates)
    else:
        update_grids(blank, cells, mass_rows, updates)
    print('Wrote three per-vertex and three event-level CSV grids in the current directory.')


if __name__ == '__main__':
    main()
