#!/usr/bin/env python3
"""Copy eta-weighted TrackMover results into mass-by-lifetime CSV grids."""

import argparse
import csv
import os
import re
import tempfile
from pathlib import Path


FIELDS = ('sf', 'total_rel', 'sf_abs_unc')
YEARS = {'2016': '20161p2', '2017+2018': '2017p8'}


def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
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
                    match = re.fullmatch(r'(\d+)\s*(um|µm|μm|mm)', value.strip())
                    if not match:
                        raise ValueError('Unrecognized lifetime: ' + value)
                    lifetime = int(match[1]) * (1000 if match[2] == 'mm' else 1)
                    lifetimes[lifetime] = col
            grid.append(row)
        elif re.fullmatch(r'M\d+', label):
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
    for model, *sources in groups:
        if not sources:
            raise ValueError('Supply one or more per-mass CSVs after ' + model)
        if not any(key[0] == model for key in cells):
            raise ValueError('No signal block in the layout for ' + model)
        for source in sources:
            with Path(source).open(encoding='utf-8-sig', newline='') as f:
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
    if not path.exists():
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('layout', type=Path, help='original summary CSV or a matching grid')
    parser.add_argument('--model', action='append', nargs='+', default=[],
                        help='signal label followed by one or more per-mass CSV files; repeat for each model')
    parser.add_argument('--out-dir', type=Path, default=Path('.'))
    args = parser.parse_args()
    blank, cells, mass_rows = read_layout(args.layout)
    updates = read_results(args.model, cells)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    outputs = {}
    for index, field in enumerate(FIELDS):
        path = args.out_dir / ('trackmover_%s.csv' % field)
        grid = existing_grid(path, blank, mass_rows)
        for key, values in updates.items():
            r, c = cells[key]
            grid[r][c] = values[index]
        outputs[path] = grid

    for path, grid in outputs.items():
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', newline='',
                                         dir=args.out_dir, delete=False) as f:
            csv.writer(f, lineterminator='\n').writerows(grid)
        os.replace(f.name, path)
    print('Wrote %d matched signal points to each of the three CSV grids in %s' %
          (len(updates), args.out_dir))


if __name__ == '__main__':
    main()
