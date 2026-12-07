# Feasibility

Checked 2026-12-02 on this laptop (Apple silicon, macOS, CPU only).

## Tools

- uv 0.11.31 (Homebrew), CPython 3.13.14 chosen by uv.
- numpy 2.1.3, pytest 8.3.4; full pins in environment/uv.lock (sha256 b4e64d9aae9b21b823c882ba23e1fc8a9a2f21029848c87496151284b1bd0161).
- No scikit-learn: the kernel and the unshuffled split are reimplemented in src/sls_kernel.py.

## Install commands used

```
cd environment
uv lock
uv sync
uv run --project . pytest -q ../tests
```

## Inputs

| Input | Location | sha256 |
|---|---|---|
| mushrooms (LIBSVM, 879,712 bytes) | cache/datasets/libsvm/mushrooms, from https://www.csie.ntu.edu.tw/~cjlin/libsvmtools/datasets/binary/mushrooms | f39a4eb628dc61a7d43760815b061c9e497aa728ce1ad8bde57a09ef6043b538 |
| Paper PDF, arXiv 1905.09997v5 | cache/papers/arxiv-1905.09997.pdf | cf4f6043bba68a5505507983cef777012e2c254728173c8d87f35e826d0e6fc6 |

## Preflight

- Unit tests: 9 of 9 pass (gradient against finite differences with and without L2, Armijo acceptance, split sizes 6,499 and 1,625, kernel diagonal, f* solver gradient, runner seal and overwrite checks).
- Baseline on 3 development seeds: 7.0 s for 6 runs of 35 epochs (receipt results/receipts/baseline-dev-attempt3.json.gz).
- Discriminating-power check on the same 3 seeds, both lambda arms plus the f* solve: 16.1 s (receipt results/receipts/dev-power.json.gz). The sealed run has the same size, so it should take under a minute.
- Memory: the 6,499 by 6,499 float64 kernel matrix is about 338 MB.
- f* solver for lambda = 1e-6: 22 iterations to a squared gradient norm of 2.5e-13, f* = 0.053775.
