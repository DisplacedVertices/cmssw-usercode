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
# EXO-19-013 inputs in percent. NOTE these values are: 2 * (1 - per-vertex data/MC) * 100.
# (and we instead will assign these as the 1-vtx SF with its full deviation from unity as an uncertainty)
# Keys are (mass in GeV, lifetime in um), values are for 2016 and 2017+2018.
EXO_19_013_TBS_PERCENT = {(400, 10000): (11, 8), (400, 30000): (18, 8),
               (800, 1000): (20, 20), (800, 10000): (11, 6), (800, 30000): (18, 6)}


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


def fill_grids(cells, sf_grid, rel_grid, abs_grid):
    measured = {}
    endpoints = []
    filled = {}
    for key in sorted(cells):
        model, year, mass, ctau = key
        r, c = cells[key]
        sf, rel, unc = sf_grid[r][c], rel_grid[r][c], abs_grid[r][c]
        point = '%s %s M%d %d um' % key
        missing = not (sf.strip() and rel.strip())
        if missing:
            if any(x.strip() for x in (sf, rel, unc)):
                sys.stderr.write('WARNING %s: incomplete inputs; keeping existing cells\n' % point)
                continue
            if model == 'neu->tbs' and (mass, ctau) in EXO_19_013_TBS_PERCENT:
                pct = EXO_19_013_TBS_PERCENT[mass, ctau][0 if year == YEARS['2016'] else 1]
                shift = pct / 200.0
                sf = '%.4f' % (1 - shift)
                rel = '%.4f' % (shift / (1 - shift))
                unc = '%.4f' % shift
                sys.stderr.write('WARNING %s: EXO-19-013 per-event %d%%, applied as per-vertex SF=%s +/- %s\n'
                                 % (point, pct, sf, unc))
            else:
                if ctau in (100, 100000):
                    endpoints.append(key)
                continue
        if float(rel) > 1:
            sys.stderr.write('WARNING %s: cap rel_unc from %s to 1.0000\n' % (point, rel))
            rel, unc = '1.0000', '%.4f' % abs(float(sf))
        elif not unc.strip():
            unc = '%.4f' % (abs(float(sf)) * float(rel))
        sf_grid[r][c], rel_grid[r][c], abs_grid[r][c] = sf, rel, unc
        if missing:
            filled[key] = (sf, rel, unc)
        else:
            measured.setdefault(key[:3], {})[ctau] = (sf, rel, unc)

    # Copy the final SF and both uncertainties after all measured cells are capped.
    for key in endpoints:
        point = '%s %s M%d %d um' % key
        donors = measured.get(key[:3], {})
        if not donors:
            sys.stderr.write('WARNING %s: no measured lifetime in this row; left empty\n' % point)
            continue
        closest = min(donors, key=lambda t: (abs(t - key[3]), t))
        sf, rel, unc = donors[closest]
        r, c = cells[key]
        sf_grid[r][c], rel_grid[r][c], abs_grid[r][c] = sf, rel, unc
        filled[key] = (sf, rel, unc)
        sys.stderr.write('WARNING %s: copied SF=%s and rel_unc=%s from %d um\n'
                         % (point, sf, rel, closest))
    return filled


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
        active = {key: pos for key, pos in cells.items() if key[:3] in rows}
        # Refresh our previous substitutions while preserving measurements and manual edits.
        state_name = '.trackmover_fills.csv'
        filled = {}
        if os.path.isfile(state_name):
            for model, year, mass, ctau, sf, rel, unc in read_csv(state_name):
                key = (model, year, int(mass), int(ctau))
                if key not in active:
                    filled[key] = (sf, rel, unc)
                elif key not in updates:
                    r, c = active[key]
                    if tuple(g[r][c] for g in grids) == (sf, rel, unc):
                        for grid in grids:
                            grid[r][c] = ''
        filled.update(fill_grids(active, *grids))
        paths.append(state_name)
        grids.append([key + filled[key] for key in sorted(filled)])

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
    print('Wrote three CSV grids in the current directory.')


if __name__ == '__main__':
    main()
