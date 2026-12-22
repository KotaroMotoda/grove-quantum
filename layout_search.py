"""Exhaustive three-wire placement for a fixed circuit and gate basis."""
from itertools import permutations
from qiskit.quantum_info import Statevector
from grove import compile_text, translate

LINE = [(0,1),(1,0),(1,2),(2,1)]
TRIANGLE = LINE + [(0,2),(2,0)]


def placements(program, edges):
    circuit = compile_text(program)
    if circuit.num_qubits != 3:
        raise ValueError("Expected a three-qubit program")
    ref = Statevector.from_instruction(circuit)
    rows = []
    for layout in permutations(range(3)):
        hw = translate(circuit, edges, list(layout))
        if not Statevector.from_circuit(hw).equiv(ref):
            raise AssertionError("Logical state mismatch")
        rows.append((hw.count_ops().get('cx',0), hw.depth(), layout))
    return sorted(rows)


def correlation_test(independent, rotate):
    prep = "h b" if independent else "cx a b"
    basis = "h a\nh b\n" if rotate else ""
    text = f"qubit a\nqubit b\nh a\n{prep}\n{basis}measure a\nmeasure b"
    return [round(float(p), 9) for p in Statevector.from_instruction(compile_text(text)).probabilities()]
