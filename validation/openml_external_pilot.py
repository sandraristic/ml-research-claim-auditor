"""Screen two independent OpenML runs for claim-auditor pilot evidence.

Run: python -m pip install openml pandas
     python validation/openml_external_pilot.py

No positive scientific conclusion is made unless predictions align by stable row ID.
"""
import csv
import json
from collections import defaultdict
from pathlib import Path

TASK_ID = 3913  # OpenML kc2 task
RUN_IDS = (10249991, 10249868)  # Public candidate runs; not preverified as comparable
POSITIVE = 'yes'
FPR_LIMIT = 0.01
OUT = Path(__file__).resolve().parent / 'openml_pilot'


def normalize(v):
    if v is None:
        return ''
    return str(v).strip().lower()


def confusion(rows, positive=POSITIVE):
    tp = fp = tn = fn = 0
    for truth, prediction in rows:
        t = normalize(truth) == positive
        p = normalize(prediction) == positive
        if t and p:
            tp += 1
        elif not t and p:
            fp += 1
        elif not t and not p:
            tn += 1
        else:
            fn += 1
    return {
        'n': len(rows), 'tp': tp, 'fp': fp, 'tn': tn, 'fn': fn,
        'recall': tp / (tp + fn) if tp + fn else None,
        'fpr': fp / (fp + tn) if fp + tn else None,
    }


def to_rows(frame):
    cols = {str(c).lower(): c for c in frame.columns}
    required = ('repeat', 'fold', 'prediction')
    missing = [c for c in required if c not in cols]
    truth_col = cols.get('correct') or cols.get('truth')
    sample_col = cols.get('row_id') or cols.get('rowid')
    if missing or truth_col is None or sample_col is None:
        raise ValueError('Missing required alignment/metric fields: ' + ', '.join(missing + ([] if truth_col else ['correct/truth']) + ([] if sample_col else ['row_id'])))
    grouped = defaultdict(dict)
    for _, record in frame.iterrows():
        split = (normalize(record[cols['repeat']]), normalize(record[cols['fold']]))
        sample = normalize(record[sample_col])
        if not sample or sample == 'nan':
            raise ValueError(f'Missing row_id in split {split}')
        if sample in grouped[split]:
            raise ValueError(f'Duplicate row_id {sample} in split {split}')
        grouped[split][sample] = (record[truth_col], record[cols['prediction']])
    return grouped


def analyze(first, second):
    """Only paired, uniquely identified samples can be included."""
    if set(first) != set(second):
        raise ValueError('Runs do not contain identical repeat/fold keys')
    output = []
    for split in sorted(first):
        a, b = first[split], second[split]
        if set(a) != set(b):
            raise ValueError(f'Different sample IDs in split {split}')
        for rid in a:
            if normalize(a[rid][0]) != normalize(b[rid][0]):
                raise ValueError(f'Conflicting truth for row {rid} in split {split}')
        ma = confusion(a.values())
        mb = confusion(b.values())
        if ma['recall'] is None or mb['recall'] is None or ma['fpr'] is None or mb['fpr'] is None:
            raise ValueError(f'Undefined recall or FPR in split {split}')
        both = ma['fpr'] <= FPR_LIMIT and mb['fpr'] <= FPR_LIMIT
        decision = 'FPR_INFEASIBLE'
        if both:
            decision = 'WIN' if mb['recall'] > ma['recall'] else 'LOSS' if mb['recall'] < ma['recall'] else 'TIE'
        output.append({
            'dataset_id': 'openml-task-3913-kc2', 'protocol_id': 'openml-task-3913',
            'target_class': POSITIVE, 'split_id': f'repeat-{split[0]}-fold-{split[1]}',
            'baseline_method': f'openml-run-{RUN_IDS[0]}',
            'challenger_method': f'openml-run-{RUN_IDS[1]}',
            'baseline_recall': ma['recall'], 'baseline_fpr': ma['fpr'],
            'challenger_recall': mb['recall'], 'challenger_fpr': mb['fpr'],
            'paired_samples': ma['n'], 'both_feasible': both, 'descriptive_outcome': decision,
        })
    return output


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    try:
        import openml
        runs = [openml.runs.get_run(rid) for rid in RUN_IDS]
        for run in runs:
            if int(run.task_id) != TASK_ID:
                raise ValueError(f'Run {run.run_id} belongs to a different task: {run.task_id}')
        paired = analyze(*(to_rows(run.predictions) for run in runs))
        with (OUT / 'paired_metrics.csv').open('w', newline='', encoding='utf-8') as handle:
            writer = csv.DictWriter(handle, fieldnames=list(paired[0]))
            writer.writeheader()
            writer.writerows(paired)
        report = {
            'status': 'METRIC_RECALCULATION_COMPLETED_NOT_SCIENTIFICALLY_VERIFIED',
            'task_id': TASK_ID, 'run_ids': RUN_IDS, 'positive_class': POSITIVE,
            'fpr_limit': FPR_LIMIT, 'matched_splits': len(paired),
            'n_paired_samples': sum(x['paired_samples'] for x in paired),
            'outcome_counts': {label: sum(r['descriptive_outcome'] == label for r in paired)
                               for label in ('WIN', 'LOSS', 'TIE', 'FPR_INFEASIBLE')},
            'limitations': [
                'Matching task/row IDs and labels does not independently verify preprocessing, leakage, or execution configuration.',
                'Neither a statistical superiority claim nor research novelty follows from these results.',
                'This is a source-screening and independent metric-recalculation pilot, not an Auditor-vs-baseline evaluation.',
            ]
        }
        (OUT / 'screening_result.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
        print(json.dumps(report, indent=2))
        print('Wrote:', OUT / 'paired_metrics.csv')
    except Exception as ex:
        report = {'status': 'BLOCKED_UNVERIFIED', 'task_id': TASK_ID, 'run_ids': RUN_IDS,
                  'reason': f'{type(ex).__name__}: {ex}',
                  'note': 'Do not enter this pair as verified research evidence.'}
        (OUT / 'screening_result.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
        print(json.dumps(report, indent=2))
        raise SystemExit(1)


if __name__ == '__main__':
    main()
