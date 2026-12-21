"""A three-qubit circuit language with layout-aware equivalence checks."""
import argparse
from pathlib import Path

from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Statevector
from qiskit.transpiler import CouplingMap

ROOT = Path(__file__).parent


def compile_text(text):
    """Validate the full program and return its unitary prefix in declaration order."""
    # Measurements are terminal in this language so we can compare ideal states.
    names, ops, measured = {}, [], set()
    arity = {"qubit": 1, "h": 1, "x": 1, "cx": 2, "copy": 2, "measure": 1}
    for line, raw in enumerate(text.splitlines(), 1):
        words = raw.partition("#")[0].split()
        if not words:
            continue
        op, *args = words

        def fail(reason):
            raise ValueError(f"line {line} [{raw.strip()}] {reason}")

        if op not in arity or len(args) != arity[op]:
            fail("unknown instruction or incorrect arity")
        a = args[0]
        if op == "qubit":
            if a in names or not a.isidentifier() or len(names) >= 3 or ops or measured:
                fail("declare up to three distinct qubit identifiers before any operations")
            names[a] = len(names)
            continue
        if a not in names:
            fail("undeclared qubit")
        if op == "copy":
            fail("copy is forbidden for arbitrary unknown states. A known preparation can be repeated.")
        if op == "measure":
            if a in measured:
                fail("duplicate measurement")
            measured.add(a)
            continue
        if measured:
            fail("measurements must be terminal")
        if op == "cx" and (args[1] not in names or a == args[1]):
            fail("cx requires two distinct declared qubits")
        ops.append((op, [names[arg] for arg in args]))
    if not names or measured != set(names):
        raise ValueError("declare and measure every qubit exactly once")
    qc = QuantumCircuit(len(names))
    for op, args in ops:
        getattr(qc, op)(*args)
    return qc


def translate(qc, edges, layout):
    """Route a circuit using directed hardware edges and a logical-to-physical layout."""
    return transpile(qc, coupling_map=CouplingMap(edges), initial_layout=layout,
                     basis_gates=["x", "h", "cx"], routing_method="basic",
                     optimization_level=0, seed_transpiler=12)


def demo(text, shots=1024):
    circuit = compile_text(text)
    n = circuit.num_qubits
    original = Statevector.from_instruction(circuit)
    original.seed(42)
    print("Ideal simulation. The first declared qubit is the rightmost bit.")
    for key, value in original.probabilities_dict().items():
        if value > 1e-10:
            print(f"{key}  probability {value:6.1%}")
    print(f"{shots} shots", {str(k): int(v) for k, v in original.sample_counts(shots).items()})
    if n != 3:
        return
    line = [(0, 1), (1, 0), (1, 2), (2, 1)]
    for label, edges, layout in [
            ("Triangle, identity layout", line+[(0, 2), (2, 0)], [0, 1, 2]),
            ("Line, identity layout", line, [0, 1, 2]),
            ("Line, remapped layout", line, [0, 2, 1])]:
        hw = translate(circuit, edges, layout)
        if not Statevector.from_circuit(hw).equiv(original):
            raise AssertionError("logical state changed after routing")
        print(f"\n{label}    CX {hw.count_ops().get('cx', 0)}    depth {hw.depth()}")
        print("\n".join(line.rstrip() for line in str(hw.draw(output="text", fold=-1)).splitlines()))
    print("All three output states agree after accounting for the final layout.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("source", nargs="?", type=Path, default=ROOT/"bell.grove")
    cli.add_argument("--shots", type=int, default=1024)
    args = cli.parse_args()
    if not 1 <= args.shots <= 100000:
        cli.error("--shots must be in 1..100000")
    try:
        demo(args.source.read_text(), args.shots)
    except ValueError as e:
        cli.error(str(e))
