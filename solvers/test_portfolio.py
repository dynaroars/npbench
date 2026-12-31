"""Regression checks for the held-out comparisons and worker diagnostics."""
from unittest import TestCase

from followup import diagnostics
from portfolio import select_modes


class PortfolioTests(TestCase):
    def test_holdout_is_blind(self):
        features = {i: {'vertices': i} for i in range(10)}
        scores = {i: {'a': int(i < 5), 'b': int(i >= 5)} for i in range(1, 9)}
        # The held-out graphs have no scores at prediction time.
        fixed, _, predictions = select_modes(features, scores, ('a', 'b'), range(1, 9), [0, 9])
        self.assertEqual(fixed, 'a')
        self.assertEqual(predictions, {0: 'a', 9: 'b'})
        with self.assertRaises(ValueError):
            select_modes(features, scores, ('a', 'b'), range(1, 9), [8])

    def test_overlap_uses_synchronized_samples(self):
        logs = []
        for i in range(4):
            logs.append(dict(vertices=[1, 2], events=[dict(kind='local', value=2, elapsed_s=.01)],
                             samples=[dict(decile=1, elapsed_s=.05, current=[i+1]),
                                      dict(decile=2, elapsed_s=.12 if i else .1, current=[1])]))
        row = diagnostics(dict(graph='brock400_2', seed=1, mode='independent',
                               logs=logs, answer={'value': 2}))
        self.assertEqual(row['samples'], 1)
        self.assertEqual(row['current'], 0)
        self.assertEqual(row['final'], 1)
