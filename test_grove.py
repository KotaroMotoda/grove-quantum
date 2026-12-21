import unittest
from qiskit.quantum_info import Statevector
from grove import ROOT, compile_text, translate


class TestLanguage(unittest.TestCase):
    def test_topology(self):
        circuit = compile_text((ROOT/"bell.grove").read_text())
        line = [(0, 1), (1, 0), (1, 2), (2, 1)]
        for layout, count in [([0, 1, 2], 4), ([0, 2, 1], 1)]:
            hw = translate(circuit, line, layout)
            self.assertEqual(hw.count_ops()["cx"], count)
            state = Statevector.from_circuit(hw)
            self.assertAlmostEqual(state.probabilities()[0], .5)
            self.assertAlmostEqual(state.probabilities()[5], .5)
            self.assertTrue(state.equiv(Statevector.from_instruction(circuit)))

    def test_reject_ambiguous_or_invalid_programs(self):
        for code in [(ROOT/"copy.grove").read_text(), "qubit q\ncx q q", "x q",
                     "qubit q\nmeasure q\nh q", "qubit q\nqubit q", "qubit q\nh q"]:
            with self.subTest(code=code), self.assertRaises(ValueError):
                compile_text(code)

    def test_copy_diagnostic(self):
        with self.assertRaisesRegex(ValueError, "line 4 .*copy is forbidden"):
            compile_text((ROOT/"copy.grove").read_text())

    def test_known_state_can_be_prepared_twice(self):
        qc = compile_text("qubit a\nqubit b\nx a\nx b\nmeasure a\nmeasure b")
        self.assertAlmostEqual(Statevector.from_instruction(qc).probabilities()[3], 1)
