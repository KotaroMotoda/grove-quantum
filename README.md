# Layout-sensitive compilation of three-qubit circuits

[![Verify](https://github.com/KotaroMotoda/grove-quantum/actions/workflows/verify.yml/badge.svg)](https://github.com/KotaroMotoda/grove-quantum/actions/workflows/verify.yml) · [Cite this software](CITATION.cff) · [Japanese guide](README.ja.md)

A three-qubit compiler that makes the cost of routing visible. A source program names logical qubits. A separate coupling graph and initial layout tell the compiler where a two-qubit gate can execute. The compiler checks the program, routes it through Qiskit and compares the output state with the original circuit.

## Effect of initial placement

[bell.grove](bell.grove) entangles the first and third qubits. Its middle qubit starts idle. The experiment changes connectivity and then placement, keeping the program and gate basis fixed.

| Coupling graph | Logical → physical | CX gates | Depth |
|---|---|---:|---:|
| Triangle | 0, 1, 2 | 1 | 2 |
| Line | 0, 1, 2 | 4 | 5 |
| Line | 0, 2, 1 | 1 | 2 |

On the line, the identity layout puts the interacting pair two edges apart. Basic routing inserts a swap, decomposed into three CX gates. Placing the pair on adjacent sites avoids that cost. All three final states agree up to global phase after accounting for the output permutation. [Circuit diagrams and measured counts](bell.txt)

## Language and compiler interface

```text
qubit left
qubit middle
qubit right
h left
cx left right
measure left
measure middle
measure right
```

[compile_text](grove.py) accepts one to three named qubits, H, X and CX gates, and one terminal measurement per declared qubit. It returns the unitary prefix. The simulator samples the state separately, with the first declared qubit on the right of the printed bit string. [copy.grove](copy.grove) exercises a deliberate diagnostic for arbitrary state copying.

```python
from pathlib import Path
from grove import compile_text, translate

qc = compile_text(Path("bell.grove").read_text())
line = [(0, 1), (1, 0), (1, 2), (2, 1)]
routed = translate(qc, line, [0, 2, 1])
print(routed.count_ops(), routed.depth())
```

## Reproduce the routing study

Use Python 3.12 in a virtual environment from the repository root.

```sh
python -m pip install -r requirements.txt
python grove.py bell.grove --shots 1024
python -m unittest -v
```

The [tests](test_grove.py) check layout-sensitive gate counts, logical states and invalid programs. The negative case `python grove.py copy.grove` exits with status 2.

## Scope

The graph is bidirectional. The [Qiskit transpiler](https://quantum.cloud.ibm.com/docs/en/api/qiskit/compiler) uses basic routing, basis X/H/CX, optimization level 0 and seed 12. These gate counts describe this routing policy. Other strategies can produce different counts. The exact comparison tests the specified input state, not equivalence for all inputs. Sampling uses seed 42 and an ideal simulator. Physical noise, pulse schedules and QPU latency are outside the study.

## Independent evaluation

[Report a reproduction](https://github.com/KotaroMotoda/grove-quantum/issues/new?template=reproduction.md) with a small .grove program, coupling edges, initial layout and final permutations. Results that disagree with the baseline are welcome. Include the commit ID and the exact command so that others can repeat the comparison.

[Contribution guide](CONTRIBUTING.md) · [MIT license](LICENSE) for the original code · [Software citation](CITATION.cff) by Kotaro Motoda

## Exhaustive initial placement

[Japanese Colab](https://colab.research.google.com/github/KotaroMotoda/grove-quantum/blob/main/Quantum.ja.ipynb) runs on a CPU with Qiskit 2.6.3. No hardware credentials are needed.

`layout_search.placements(program, edges)` enumerates the six permutations of three qubits. It returns tuples sorted by CX count, circuit depth and initial placement. On the line, four layouts require one CX and two require four. The equivalence check compares the state reached from the all-zero input, accounting for the final permutation. This search fixes routing and the gate basis. It does not minimize execution time or noise on a physical device.
