# Contributing to grove-quantum

Use [Issues](https://github.com/KotaroMotoda/grove-quantum/issues) for a reproduction, counterexample or implementation question. Include the source revision (`git rev-parse HEAD`), environment and exact command. For this project, include a small .grove program, coupling edges, initial layout and final permutations. A negative or inconclusive result is useful.

For a change, branch from main, keep the original baseline available and include a minimal regression test. Explain what changed, which factors stayed fixed and how correctness was checked. Keep generated results separate from the implementation. Run the checks in [CI](.github/workflows/verify.yml) locally before opening a pull request. Optional hardware is never required for the baseline.

Remove secrets, local paths and connection identifiers from shared logs. Use [GitHub's private security reporting](https://github.com/KotaroMotoda/grove-quantum/security/advisories/new) for sensitive vulnerabilities when available. Do not put them in public issues. Contributions to original code are covered by the [MIT license](LICENSE).
