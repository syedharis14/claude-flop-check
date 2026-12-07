"""python3 -m unittest discover tests"""
import importlib.util, pathlib, unittest
ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location('flopcheck', ROOT / 'skills/flop-check/scripts/flopcheck.py')
fc = importlib.util.module_from_spec(spec); spec.loader.exec_module(fc)


def v(impressions=2000, ctr=5, at_30s=65, avg_pct_viewed=40, views=400):
    return dict(impressions=impressions, ctr=ctr, at_30s=at_30s, avg_pct_viewed=avg_pct_viewed, views=views)


class T(unittest.TestCase):
    def verdict(self, **k):
        return fc.check(v(**k), [v(), v(), v()])[0]

    def test_steps(self):
        self.assertEqual(self.verdict(), 'NO FAILURE')
        self.assertEqual(self.verdict(ctr=1.5), 'CLICK')
        self.assertEqual(self.verdict(impressions=500), 'REACH')
        self.assertEqual(self.verdict(at_30s=35), 'OPENING')
        self.assertEqual(self.verdict(avg_pct_viewed=20), 'MIDDLE')

    def test_small_numbers_are_not_blamed(self):
        self.assertEqual(self.verdict(impressions=200, ctr=3.5), 'REACH')
        self.assertEqual(self.verdict(at_30s=55, views=20), 'UNCLEAR')

    def test_no_clicks_at_all(self):
        self.assertEqual(self.verdict(ctr=0, views=0, at_30s=None, avg_pct_viewed=None), 'CLICK')

    def test_missing_numbers(self):
        self.assertEqual(self.verdict(impressions=None), 'NOT ENOUGH DATA')
        self.assertEqual(fc.check(v(), [v()])[0], 'NOT ENOUGH DATA')

    def test_example_file(self):
        rows = fc.load(ROOT / 'examples/longs.csv', None)
        self.assertEqual([fc.check(r, rows[:i])[0] for i, r in enumerate(rows)][3:], ['CLICK', 'REACH', 'OPENING'])


unittest.main() if __name__ == '__main__' else None
