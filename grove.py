"""A deliberately small quantum language and a local compiler demonstration."""
import argparse
from pathlib import Path

from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Statevector
from qiskit.transpiler import CouplingMap

ROOT = Path(__file__).parent


def compile_text(text):
    # Measurements are terminal in this language so we can compare ideal states.
    names, ops, measured = {}, [], set()
    arity = {"qubit": 1, "h": 1, "x": 1, "cx": 2, "copy": 2, "measure": 1}
    for line, raw in enumerate(text.splitlines(), 1):
        words = raw.partition("#")[0].split()
        if not words:
            continue
        op, *args = words

        def fail(reason):
            raise ValueError(f"{line}行目「{raw.strip()}」  {reason}")

        if op not in arity or len(args) != arity[op]:
            fail("命令名か引数の数を確認してください")
        a = args[0]
        if op == "qubit":
            if a in names or not a.isidentifier() or len(names) >= 3 or ops or measured:
                fail("冒頭で異なる名前の量子ビットを3個まで宣言できます")
            names[a] = len(names)
            continue
        if a not in names:
            fail("未宣言の量子ビットです")
        if op == "copy":
            fail("任意の未知状態を完全に複製する命令は作れません。既知の状態なら準備操作を繰り返せます")
        if op == "measure":
            if a in measured:
                fail("この言語では各ビットを最後に一度だけ測ります")
            measured.add(a)
            continue
        if measured:
            fail("この言語では測定を末尾にまとめます")
        if op == "cx" and (args[1] not in names or a == args[1]):
            fail("別々の量子ビットを2個指定してください")
        ops.append((op, [names[arg] for arg in args]))
    if not names or measured != set(names):
        raise ValueError("全量子ビットを測定して終了してください")
    qc = QuantumCircuit(len(names))
    for op, args in ops:
        getattr(qc, op)(*args)
    return qc


def translate(qc, edges, layout):
    return transpile(qc, coupling_map=CouplingMap(edges), initial_layout=layout,
                     basis_gates=["x", "h", "cx"], routing_method="basic",
                     optimization_level=0, seed_transpiler=12)


def demo(text, shots=1024):
    circuit = compile_text(text)
    n = circuit.num_qubits
    original = Statevector.from_instruction(circuit)
    original.seed(42)
    print("理想シミュレーション、表示は右端が先頭の量子ビット")
    for key, value in original.probabilities_dict().items():
        if value > 1e-10:
            print(f"{key}  理論値 {value:6.1%}")
    print(f"測定 {shots} 回", {str(k): int(v) for k, v in original.sample_counts(shots).items()})
    if n != 3:
        return
    line = [(0, 1), (1, 0), (1, 2), (2, 1)]
    for label, edges, layout in [
            ("三角形・端同士も直接操作", line+[(0, 2), (2, 0)], [0, 1, 2]),
            ("直線・同じ配置", line, [0, 1, 2]),
            ("直線・最初に配置を変更", line, [0, 2, 1])]:
        hw = translate(circuit, edges, layout)
        if not Statevector.from_circuit(hw).equiv(original):
            raise AssertionError("logical state changed after routing")
        print(f"\n{label}    CX {hw.count_ops().get('cx', 0)}回    深さ {hw.depth()}")
        print("\n".join(line.rstrip() for line in str(hw.draw(output="text", fold=-1)).splitlines()))
    print("最終配置を考慮した論理状態は3方式で一致")


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("source", nargs="?", type=Path, default=ROOT/"bell.grove")
    cli.add_argument("--shots", type=int, default=1024)
    args = cli.parse_args()
    if not 1 <= args.shots <= 100000:
        cli.error("--shots は1〜100000")
    try:
        demo(args.source.read_text(), args.shots)
    except ValueError as e:
        cli.error(str(e))
