#!/usr/bin/env python3
"""Exploratory comparison of fixed decision rules on previously reconstructed OpenML split metrics.

No reference labels are inferred; no statistical/scientific accuracy is calculated.
Usage: python validation/openml_baseline_comparison.py \
    validation/openml_pilot/paired_metrics.csv
"""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

REQUIRED = {'dataset_id','protocol_id','target_class','split_id','baseline_recall','baseline_fpr',
            'challenger_recall','challenger_fpr','descriptive_outcome'}
EPS = 1e-12

def analyze(source: Path, limit: float):
    with source.open(newline='', encoding='utf-8-sig') as f:
        reader=csv.DictReader(f)
        missing=REQUIRED-set(reader.fieldnames or [])
        if missing: raise ValueError('Missing columns: '+', '.join(sorted(missing)))
        rows=list(reader)
    if not rows: raise ValueError('No data rows')
    ids=[(r['dataset_id'],r['protocol_id'],r['target_class'],r['split_id']) for r in rows]
    if len(ids)!=len(set(ids)): raise ValueError('Duplicate split keys; cannot make unique split decisions')
    decisions=[]
    for r in rows:
        br=float(r['baseline_recall']); cr=float(r['challenger_recall'])
        bf=float(r['baseline_fpr']); cf=float(r['challenger_fpr'])
        if not all(0 <= n <= 1 for n in (br,cr,bf,cf)):
            raise ValueError('A metric is outside [0,1]')
        feasible=bf <= limit+EPS and cf <= limit+EPS
        expected=('FPR_INFEASIBLE' if not feasible else
                  'WIN' if cr>br+EPS else 'LOSS' if cr<br-EPS else 'TIE')
        if r['descriptive_outcome']!=expected:
            raise ValueError(f"Source/derived outcome mismatch for {r['split_id']}: "
                             f"{r['descriptive_outcome']} != {expected}")
        # Three explicitly different decision claims:
        # Naive: 'challenger has higher recall' (does NOT imply admissible improvement).
        # FPR-aware: 'challenger increases recall and both methods satisfy the FPR limit'.
        # Auditor: absent independently verified comparability metadata, scientific support
        # is NOT VERIFIED; the descriptive numeric support is still the same as FPR-aware.
        naive=cr>br+EPS
        fpr_aware=naive and feasible
        decisions.append({
            'split_id':r['split_id'],
            'naive_higher_recall':naive,
            'fpr_aware_conditional_win':fpr_aware,
            'auditor_descriptive_conditional_win':fpr_aware,
            'auditor_scientific_support_verified':False,
            'independent_comparability_verified':False,
            'both_fpr_feasible':feasible,
            'descriptive_outcome':expected,
            'naive_positive_without_joint_fpr_feasibility':naive and not feasible,
        })
    counts=Counter(x['descriptive_outcome'] for x in decisions)
    result={
        'analysis_type':'EXPLORATORY_RULE_COMPARISON_NOT_INDEPENDENT_GROUND_TRUTH_VALIDATION',
        'source':str(source), 'fpr_limit':limit, 'n_splits':len(decisions),
        'counts':{
          'naive_recall_positive':sum(x['naive_higher_recall'] for x in decisions),
          'fpr_aware_conditional_positive':sum(x['fpr_aware_conditional_win'] for x in decisions),
          'auditor_descriptive_conditional_positive':sum(x['auditor_descriptive_conditional_win'] for x in decisions),
          'auditor_scientific_support_verified':0,
          'naive_positive_without_joint_fpr_feasibility':sum(x['naive_positive_without_joint_fpr_feasibility'] for x in decisions),
          'FPR_INFEASIBLE':counts['FPR_INFEASIBLE'],'WIN':counts['WIN'],
          'LOSS':counts['LOSS'],'TIE':counts['TIE'],
        },
        'limitations':[
            'Decisions of all three approaches are reconstructed from the same exported metrics; this script does not invoke the running Auditor API.',
            'Scientific-support verification is explicitly false because independent comparability evidence was not supplied.',
            'No independent truth labels exist here; unsafe-support/error rates, statistical significance, and scientific novelty cannot be estimated.',
            'These are ten folds from one task, not ten independent studies.',
            'FPR-aware and Auditor descriptive decisions use the same numeric rule; no incremental numeric gain is established.',
        ],
        'per_split':decisions,
    }
    return result

def main():
    p=argparse.ArgumentParser()
    p.add_argument('csv', type=Path, help='Path to paired_metrics.csv')
    p.add_argument('--fpr-limit',type=float,default=0.01)
    p.add_argument('--out',type=Path,default=None)
    args=p.parse_args()
    if not 0<=args.fpr_limit<=1: p.error('FPR limit must be between 0 and 1')
    result=analyze(args.csv,args.fpr_limit)
    out=args.out or args.csv.parent/'baseline_comparison.json'
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print('Splits:',result['n_splits'])
    for name,value in result['counts'].items(): print(f'{name}: {value}')
    print('Saved:',out)
    print('CAUTION: No independent ground-truth labels or demonstrated scientific novelty.')

if __name__=='__main__': main()
