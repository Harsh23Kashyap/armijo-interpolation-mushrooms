# Protocol: does interpolation carry the SGD + Armijo advantage on mushrooms?

## Status at registration

UNRUN; locally frozen. Registered 2026-12-02 before any evaluation seed ran. Development seeds 1000 to 1002 were used for the baseline and the power check (results/exposure-ledger.md), so the direction on those seeds is already known.

## Question

With data, kernel, batches and seeds held fixed, how much of the SGD + Armijo advantage over default Adam (Figure 3 left of arXiv 1905.09997v5) remains when a small L2 term breaks interpolation?

## Hypothesis

The advantage comes from interpolation. Under interpolation the mini-batch gradient noise vanishes at the minimizer and the line search keeps accepting large steps; with lambda = 1e-6 the noise at the minimizer is positive, accepted steps shrink, and SGD + Armijo stalls near f*. Prediction: D (below) is at least 1 decade on every evaluation seed.

## Data

- mushrooms, LIBSVM binary, sha256 f39a4eb628dc61a7d43760815b061c9e497aa728ce1ad8bde57a09ef6043b538.
- First 6,499 rows as the training set (unshuffled 80:20 split, as in the reference loader). The 1,625 test rows are not used: the endpoint is a training-objective quantity.
- RBF kernel exp(-||a - b||^2 / (2 * 0.5^2)) over the training rows.

## Evaluation cohort

- Independent unit: one seed, which fixes the mini-batch order for all four runs of that seed (2 methods by 2 lambda values).
- Evaluation seeds: 0, 1, 2. Fixed now; never run before the seal.
- Development slice used before the seal: seeds 1000, 1001, 1002.
- Why 3: on the development seeds D had mean 3.56 decades and SD 0.017. With n = 3, the standard error is about 0.01 decades, 100 times below the 1-decade effect threshold, and 3 is the smallest n that gives a sample SD. More seeds would add no precision that matters for this decision.

## Methods

- SGD + Armijo (src/sls_kernel.py): batch 100, 35 epochs, c 0.1, backtrack 0.9, reset eta_{k-1} * 1.5^(100/6499), start step 1, no cap, at most 100 backtracks then a step of 1e-6, skip when the squared gradient norm is below 1e-16.
- Adam: lr 1e-3, betas (0.9, 0.999), eps 1e-8.
- Arms: lambda = 0 (interpolating) and lambda = 1e-6 (L2 term 0.5 * lambda * ||w||^2 added to every mini-batch and full objective).
- f*(0) is taken as 0. f*(1e-6) is computed once by full-batch gradient descent with Armijo backtracking (up to 5,000 iterations, stop when the squared gradient norm is below 1e-12). Since any iterate's objective is at least f*, a solver that stops early can only make gaps smaller, never larger.
- Runner: scripts/run_extension.py, which calls src/extension.py.

## Control

- Within-seed control: the lambda = 0 arm on the same seed, kernel and batch order. This is the strongest equally informed control for an interpolation claim: only interpolation changes.
- Comparator method: Adam at PyTorch defaults, the paper's own comparator. It is not tuned, so A measures the advantage over an untuned adaptive method, not over the best possible method.

## Primary endpoint

- Per seed: A(lambda) = log10(gap_Adam / gap_Armijo) at epoch 35, gap = full training objective minus f*(lambda). D = A(0) minus A(1e-6).
- Numerical target: D at least 1.0 on 3 of 3 evaluation seeds.

## Analysis plan

- Unit and clustering: seed; the two arms and two methods share the seed, so D is a paired, within-seed difference. No other clustering.
- Minimum detectable effect: 1 decade. Development SD of D is 0.017, so n = 3 resolves it.
- Discordant-pair floor: a seed counts as discordant if its D has the opposite sign to the mean. Any discordant seed makes the result inconclusive.
- Equivalence margin for a tie: |mean D| below 0.5 decades.
- Decision: supported if D is at least 1.0 on 3 of 3 seeds and the mechanism check passes; tie if |mean D| is below 0.5; contradicted if mean D is below -0.5; anything else, or a failed mechanism check, is inconclusive.
- Method: report D per seed, mean, SD and minimum. No hypothesis test is needed at this SD; the per-seed rule decides.
- Mechanism check: on every seed, the mean squared mini-batch gradient norm at the final SGD + Armijo iterate is at least 100 times larger at lambda = 1e-6 than at lambda = 0, and the mean accepted Armijo step is smaller at lambda = 1e-6.

## Secondary measures

- gap_Armijo and gap_Adam per arm; mean accepted Armijo step; training accuracy for every run; f*(1e-6), solver iterations and final squared gradient norm; gradient noise at the f* solution.

## Costs

- About 16 s of CPU on the development slice of the same size. One run, no GPU, no network.

## Rerun tolerance

A clean rerun on the same machine and pins should match D to within 0.01 decades per seed. Larger drift is reported and the first result is kept.

## Failure handling

- Any NaN or infinite loss: the seed is reported as failed, the result is inconclusive, and the record is kept.
- If f*(1e-6) has final squared gradient norm above 1e-8, the gaps are reported as lower bounds and the result is labelled inconclusive.
- The runner refuses to overwrite results and refuses to run if the seal is broken. Corrections go in AMENDMENT-<n>.md with a new run directory.

## Validation scope

- Checked: gradient formulas against finite differences, Armijo acceptance, split sizes, kernel diagonal, solver convergence on a toy problem, and runner guards (9 unit tests).
- Not checked: agreement with the PyTorch reference implementation run directly (unlicensed, not run), other Figure 3 methods, other datasets, other lambda values, test accuracy.

## Unrun

- The sealed evaluation: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python -W ignore::RuntimeWarning ./scripts/run_extension.py`
- Ideas 2 to 5 in IDEAS.md.
- Novelty search, and reading arXiv 2306.12747.
