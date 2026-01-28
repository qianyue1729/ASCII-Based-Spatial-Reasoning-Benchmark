#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Validate data consistency across Result CSVs and the generated LaTeX table.
Checks:
1) For each row in experiment_overview.csv, accuracy == correct_samples / total_samples.
2) For each model_dir, avg_accuracy and scen_count in experiment_model_ranking.csv
   equal the arithmetic mean and count of scenarios present in experiment_overview.csv.
3) For each scenario, avg_accuracy in experiment_scenario_difficulty.csv equals
   the mean across models' accuracies (where available) in experiment_overview.csv.
Tolerance: 1e-9 for ratio equality; 1e-6 for average equality.
Output: human-readable report.
"""
import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(r"f:\大三上\ASCII-copy")
RESULT_DIR = ROOT / "Result"
OVERVIEW_CSV = RESULT_DIR / "experiment_overview.csv"
RANKING_CSV = RESULT_DIR / "experiment_model_ranking.csv"
SCENARIO_CSV = RESULT_DIR / "experiment_scenario_difficulty.csv"

TOL_RATIO = 1e-9
TOL_AVG = 1e-6

# Load overview
overview_rows = []
with OVERVIEW_CSV.open('r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    overview_rows = list(reader)

# Check per-row accuracy
row_errors = []
for i, r in enumerate(overview_rows, 1):
    try:
        total = int(r['total_samples'])
        correct = int(r['correct_samples'])
        acc_csv = float(r['accuracy'])
        acc_calc = (correct / total) if total else 0.0
        if abs(acc_calc - acc_csv) > TOL_RATIO:
            row_errors.append((i, r['model_dir'], r['scenario'], acc_csv, acc_calc))
    except Exception as e:
        row_errors.append((i, r.get('model_dir'), r.get('scenario'), r.get('accuracy'), f'EXC: {e}'))

# Aggregate per model
model_accs = defaultdict(list)
for r in overview_rows:
    if r.get('accuracy'):
        model_accs[r['model_dir']].append(float(r['accuracy']))

# Load ranking
ranking = {}
with RANKING_CSV.open('r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for r in reader:
        ranking[r['model_dir']] = (float(r['avg_accuracy']), int(r['scen_count']))

rank_errors = []
for mdir, acc_list in model_accs.items():
    avg_calc = sum(acc_list) / len(acc_list) if acc_list else 0.0
    scen_count_calc = len(acc_list)
    if mdir not in ranking:
        rank_errors.append((mdir, 'missing_in_ranking'))
        continue
    avg_csv, scen_count_csv = ranking[mdir]
    if abs(avg_calc - avg_csv) > TOL_AVG or scen_count_csv != scen_count_calc:
        rank_errors.append((mdir, avg_csv, avg_calc, scen_count_csv, scen_count_calc))

# Aggregate per scenario
scenario_accs = defaultdict(list)
for r in overview_rows:
    if r.get('accuracy'):
        scenario_accs[r['scenario']].append(float(r['accuracy']))

# Load scenario difficulty
scenario_rows = {}
with SCENARIO_CSV.open('r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for r in reader:
        scenario_rows[r['scenario']] = (float(r['avg_accuracy']), int(r['model_count']))

scenario_errors = []
for scen, acc_list in scenario_accs.items():
    avg_calc = sum(acc_list) / len(acc_list) if acc_list else 0.0
    count_calc = len(acc_list)
    if scen not in scenario_rows:
        scenario_errors.append((scen, 'missing_in_scenario_difficulty'))
        continue
    avg_csv, count_csv = scenario_rows[scen]
    if abs(avg_calc - avg_csv) > TOL_AVG or count_csv != count_calc:
        scenario_errors.append((scen, avg_csv, avg_calc, count_csv, count_calc))

# Report
print('=== Validation Report ===')
print(f'Total overview rows: {len(overview_rows)}')
print(f'Row accuracy mismatches: {len(row_errors)}')
if row_errors:
    for e in row_errors[:10]:
        print('  Row', e)

print(f'Model ranking mismatches: {len(rank_errors)}')
if rank_errors:
    for e in rank_errors:
        print('  Model', e)

print(f'Scenario difficulty mismatches: {len(scenario_errors)}')
if scenario_errors:
    for e in scenario_errors:
        print('  Scenario', e)

if not (row_errors or rank_errors or scenario_errors):
    print('All checks passed.')
else:
    print('There are inconsistencies. Please review the above items.')