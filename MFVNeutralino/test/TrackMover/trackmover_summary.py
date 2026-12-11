#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Copy eta-weighted TrackMover results into mass-by-lifetime CSV grids."""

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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('layout', help='original summary CSV or a matching grid')
    parser.add_argument('--model', action='append', nargs='+', default=[],
                        help='signal label followed by one or more per-mass CSV files; repeat for each model')
    parser.add_argument('--out-dir', default='.')
    args = parser.parse_args()
    blank, cells, mass_rows = read_layout(args.layout)
    updates = read_results(args.model, cells)
    if not os.path.isdir(args.out_dir):
        try:
            os.makedirs(args.out_dir)
        except OSError:
            if not os.path.isdir(args.out_dir):
                raise
    outputs = {}
    for index, field in enumerate(FIELDS):
        name = 'sf_rel_unc' if field == 'total_rel' else field
        path = os.path.join(args.out_dir, 'trackmover_%s.csv' % name)
        grid = existing_grid(path, blank, mass_rows)
        for key, values in updates.items():
            r, c = cells[key]
            grid[r][c] = values[index]
        outputs[path] = grid

    for path, grid in outputs.items():
        options = dict(mode='w', encoding='utf-8', newline='') if sys.version_info[0] >= 3 else dict(mode='wb')
        with tempfile.NamedTemporaryFile(dir=args.out_dir, delete=False, **options) as f:
            csv.writer(f, lineterminator='\n').writerows(grid)
        getattr(os, 'replace', os.rename)(f.name, path)
    print('Wrote %d matched signal points to each of the three CSV grids in %s' %
          (len(updates), args.out_dir))


if __name__ == '__main__':
    main()
