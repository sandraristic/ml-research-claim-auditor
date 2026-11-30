import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from claim_auditor import generic_import
from claim_auditor.comparability import REQUIRED


class ClaimMetamorphicTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        storage_patch = patch.object(generic_import, 'STORAGE', self.root)
        storage_patch.start()
        self.addCleanup(storage_patch.stop)
        self.import_id = 'b' * 32
        self.meta = {name: f'fingerprint-{name}' for name in REQUIRED}
        self.rows = [
            {'dataset_id': 'study', 'protocol_id': 'p1', 'target_class': 'attack',
             'split_id': split, 'method': method, 'recall': recall, 'fpr': fpr}
            for split, b, c in [
                ('s1', (0.70, 0.01), (0.80, 0.02)),
                ('s2', (0.60, 0.02), (0.70, 0.03)),
                ('s3', (0.90, 0.01), (0.90, 0.01)),
            ]
            for method, (recall, fpr) in [('baseline', b), ('challenger', c)]
        ]

    def evaluate(self, rows=None, limit=0.05, baseline_meta=None, challenger_meta=None):
        (self.root / f'{self.import_id}.json').write_text(
            json.dumps({'rows': self.rows if rows is None else rows, 'warnings': []}),
            encoding='utf-8',
        )
        req = generic_import.EvaluateRequest(
            import_id=self.import_id,
            dataset_id='study', protocol_id='p1', target_class='attack',
            baseline_method='baseline', challenger_method='challenger',
            fpr_limit=limit, recall_margin=0,
            baseline_metadata=self.meta if baseline_meta is None else baseline_meta,
            challenger_metadata=self.meta if challenger_meta is None else challenger_meta,
        )
        return generic_import.evaluate(req)

    @staticmethod
    def signature(result):
        return (
            result['wins'], result['losses'], result['ties'],
            result['jointly_feasible'], result['claim_support'],
            result['scientific_claim_status'],
        )

    def test_row_order_does_not_change_decision(self):
        reference = self.evaluate()
        reversed_result = self.evaluate(list(reversed(self.rows)))
        self.assertEqual(self.signature(reference), self.signature(reversed_result))
        self.assertEqual(reference['evidence'], reversed_result['evidence'])

    def test_split_renaming_preserves_aggregate_decision(self):
        reference = self.evaluate()
        rows = [dict(row, split_id='renamed-' + row['split_id']) for row in self.rows]
        renamed = self.evaluate(rows)
        self.assertEqual(self.signature(reference), self.signature(renamed))

    def test_irrelevant_dataset_records_do_not_change_decision(self):
        reference = self.evaluate()
        noise = [dict(row, dataset_id='other-study') for row in self.rows]
        with_noise = self.evaluate(self.rows + noise)
        self.assertEqual(self.signature(reference), self.signature(with_noise))
        self.assertEqual(reference['evidence'], with_noise['evidence'])

    def test_tightening_fpr_does_not_increase_feasible_pairs(self):
        loose = self.evaluate(limit=0.05)
        tight = self.evaluate(limit=0.015)
        self.assertLessEqual(tight['jointly_feasible'], loose['jointly_feasible'])
        self.assertEqual(loose['jointly_feasible'], 3)
        self.assertEqual(tight['jointly_feasible'], 1)

    def test_explicit_metadata_conflict_blocks_scientific_claim(self):
        reference = self.evaluate()
        conflicting = dict(self.meta, test_set_fingerprint='different-test-set')
        blocked = self.evaluate(challenger_meta=conflicting)
        self.assertEqual(reference['wins'], blocked['wins'])
        self.assertEqual(reference['claim_support'], blocked['claim_support'])
        self.assertEqual(blocked['scientific_claim_status'], 'BLOCKED_INCOMPATIBLE')
        self.assertEqual(blocked['statistical_superiority'], 'NOT_ESTABLISHED')

    def test_swap_methods_reverses_win_loss_counts(self):
        reference = self.evaluate()
        swapped_rows = [
            dict(row, method=('challenger' if row['method'] == 'baseline' else 'baseline'))
            for row in self.rows
        ]
        swapped = self.evaluate(swapped_rows)
        self.assertEqual(reference['wins'], swapped['losses'])
        self.assertEqual(reference['losses'], swapped['wins'])
        self.assertEqual(reference['ties'], swapped['ties'])


if __name__ == '__main__':
    unittest.main()
