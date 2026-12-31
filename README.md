# Interpolation and the SGD + Armijo advantage on mushrooms

[Study website](https://harsh23kashyap.github.io/armijo-interpolation-mushrooms/)

A study built on "Painless Stochastic Gradient: Interpolation, Line-Search, and Convergence Rates" (Vaswani, Mishkin, Laradji, Schmidt, Gidel, Lacoste-Julien, NeurIPS 2019, https://arxiv.org/abs/1905.09997). The paper shows that SGD with a stochastic Armijo line search drives the training loss far below default Adam on an RBF-kernel model of the mushrooms data, which the model can fit exactly (interpolation).

## Question

If a small L2 term (lambda = 1e-6) breaks exact interpolation and nothing else changes, how much of the Armijo advantage is left?

## Finding

- Endpoint: A = log10(gap_Adam / gap_Armijo) at epoch 35, gap = training objective minus f*; D = A(0) minus A(1e-6). Target fixed before the run: D at least 1 decade on every seed.
- D per seed: 3.600, 3.594, 3.619 decades on 3 of 3 evaluation seeds (mean 3.605, SD 0.013). Decision: supported.
- Control (lambda 0, same seed, kernel and batch order): A = 4.495 on 3 of 3 seeds, Armijo gap 1.64e-5 against Adam 0.512.
- At lambda 1e-6: A = 0.875 to 0.900, so SGD + Armijo still ends 7.5 to 7.9 times closer to f* than Adam on 3 of 3 seeds.
- Mechanism check passed on 3 of 3 seeds: the final squared mini-batch gradient norm is 5.4e5 to 6.2e5 times larger at lambda 1e-6, and the mean accepted step falls from 1.03e5 to 5,959 to 6,018.

Full write-up: FINDINGS.md. Every number with its evidence: CLAIMS.md and claims.json.

## What was reproduced, extended and built

- Reproduced: Figure 3 left of the paper (SGD + Armijo against default Adam, bandwidth 0.5, batch 100, 35 epochs) in our own NumPy code. It matched on attempt 3 of 3; the two failed attempts are kept (BASELINE_FIDELITY.md, AMENDMENT-1.md).
- Extended and measured: the lambda 1e-6 arm against the lambda 0 control, under a protocol sealed before any evaluation seed ran (PROTOCOL.md, results/freeze.json).
- Application: a static site (website/) with a seed list, an evidence sheet per seed, a compare view, a step-through and an export of the seed sheet that a checker script accepts.

## Install and run

CPU only. Needs uv, Python 3.13, Node and the mushrooms file (see environment/README.md and DATA_AND_LICENSES.md).

- Environment: `cd environment && uv sync --frozen`
- Tests: `cd environment && uv run --project . pytest -q ../tests` (9 tests)
- Validator: `python3 -B validate/validate_extension.py` (prints "passed": true, 69 of 69 checks)
- Clean rerun: `environment/.venv/bin/python -B scripts/rerun_clean.py` (refuses to overwrite results/rerun/; move it aside first)
- Site: `cd website && npm ci && npm run build && npm run check && npm run preview`

## Evidence labels

- Primary result: actual local execution, locally frozen.
- Validator: separately implemented local validation.
- Rerun: clean rerun (63 of 63 fields matched, maximum D difference 0.0).
- Site: locally QA checked; awaiting deployment.

## Limits

- One dataset, one kernel bandwidth, one lambda value, 3 seeds. Seeds fix only the mini-batch order.
- Adam is at PyTorch defaults, the paper's comparator, not tuned.
- The baseline matched only after reading eta_max = 1 as a start step rather than a cap. That reading comes from the reference code, not the paper text.
- The reference code has no license and was read, not run, so our implementation is not checked against it directly.
- The direction of D was already visible on development seeds 1000 to 1002 before the seal.

## Licenses and credits

Our code is MIT (LICENSE). Data: UCI Mushroom, CC BY 4.0. See DATA_AND_LICENSES.md, THIRD_PARTY_NOTICES.md and SOURCES.md.

## Assistance and affiliation

Built by Harsh Kashyap with help from AI coding assistants; every number comes from runs recorded in results/. This is an independent study. It is not affiliated with or endorsed by the paper's authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
