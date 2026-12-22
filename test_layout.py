import unittest
from grove import ROOT
from layout_search import LINE, TRIANGLE, placements, correlation_test


class PlacementTest(unittest.TestCase):
    def test_layouts(self):
        program = (ROOT/'bell.grove').read_text()
        line = placements(program, LINE)
        self.assertEqual([r[0] for r in line], [1,1,1,1,4,4])
        self.assertEqual(len({r[2] for r in line}), 6)
        self.assertEqual(line[0], (1,2,(0,2,1)))
        self.assertIn((4,5,(0,1,2)), line)
        self.assertEqual([r[0] for r in placements(program, TRIANGLE)], [1]*6)

    def test_correlated_and_independent(self):
        for rotate in (False,True):
            self.assertEqual(correlation_test(False,rotate), [.5,0,0,.5])
        self.assertEqual(correlation_test(True,False), [.25]*4)
        self.assertEqual(correlation_test(True,True), [1,0,0,0])
