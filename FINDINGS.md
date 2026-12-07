# Findings: interpolation and the SGD + Armijo advantage on mushrooms

Paper: Painless Stochastic Gradient (Vaswani, Mishkin, Laradji, Schmidt, Gidel, Lacoste-Julien; NeurIPS 2019; arXiv 1905.09997v5). Setting: Figure 3 left, mushrooms with an RBF kernel (bandwidth 0.5), 6,499 training rows, batch 100, 35 epochs. Code: our own NumPy reimplementation.

## Primary result

On 3 of 3 evaluation seeds (0, 1, 2), adding an L2 term of lambda = 1e-6 cut the SGD + Armijo advantage over default Adam by at least 1 decade, the target set before the run.

- D = A(0) minus A(1e-6), where A = log10(gap_Adam / gap_Armijo) at epoch 35 and gap is the full training objective minus f*.
- D per seed: 3.600, 3.594, 3.619 decades. Mean 3.605, SD 0.013, minimum 3.594. No seed had the opposite sign.
- Decision by the sealed protocol rule: supported. Label: actual local execution.

## Control beside it

The control is the lambda = 0 arm on the same seed, kernel and batch order, so interpolation is the only thing that changes.

| Arm | gap SGD + Armijo | gap Adam | A (decades) |
|---|---|---|---|
| lambda 0 (control, interpolating) | 1.64e-5 on 3 of 3 seeds | 0.512 on 3 of 3 seeds | 4.495 on 3 of 3 seeds |
| lambda 1e-6 | 0.0577 to 0.0612 | 0.459 on 3 of 3 seeds | 0.875 to 0.900 |

The advantage shrinks from 4.495 decades to 0.875 to 0.900 and stays positive. At lambda 1e-6, SGD + Armijo still ends with a gap about 7.5 to 7.9 times smaller than Adam's on 3 of 3 seeds. Training accuracy is 1.0 for all 12 runs, so the difference is in the objective, not in accuracy.

## Mechanism check

Passed on 3 of 3 seeds, by the rule fixed before the run.

- Squared mini-batch gradient norm at the final SGD + Armijo iterate: 5.4e5 to 6.2e5 times larger at lambda 1e-6 than at lambda 0 (the rule needs at least 100).
- Mean accepted Armijo step: 1.03e5 at lambda 0 against 5,959 to 6,018 at lambda 1e-6.
- The lambda 0 mean step is identical to the printed precision on 3 of 3 seeds. We have not checked why; one likely reading is that no backtracking happened, so the reset rule grew the step the same way on every seed.

## Checks on the result

- f*(1e-6) = 0.05377 from full-batch gradient descent with backtracking, 22 iterations, final squared gradient norm 2.5e-13 (the protocol limit is 1e-8). A solver that stopped early could only make gaps smaller.
- Independent validator (validate/validate_extension.py, imports nothing from src/ or scripts/): 69 of 69 checks passed, and 5 of 5 deliberate corruptions were rejected. Label: separately implemented local validation.
- Clean rerun in the same locked environment with bytecode off: 63 of 63 fields matched, maximum absolute D difference 0.0. Label: clean rerun.
- The protocol and code were sealed before any evaluation seed ran; 8 of 8 sealed files matched at run time.

## What failed

- Baseline attempt 1 capped the Armijo step at 1, reading the paper's eta_max = 1 as a cap. SGD + Armijo ended at training loss 0.580 against Adam's 0.512 on 3 of 3 development seeds, so the reported ordering did not appear.
- Attempt 2 returned NaN on 3 of 3 development seeds because our code started the step at infinity. This was our bug.
- Attempt 3 (no cap, start step 1, as in the reference code) matched: SGD + Armijo 1.64e-5 against Adam 0.512 on 3 of 3 development seeds. Both failed attempts are kept, with the change recorded in AMENDMENT-1.md.

## Limits

- One dataset, one kernel bandwidth, one lambda value, 3 seeds. Seeds fix only the mini-batch order; data and split are fixed.
- Adam is at PyTorch defaults, the paper's own comparator, not tuned. A measures the advantage over untuned Adam.
- The baseline match depends on reading eta_max = 1 as a starting step rather than a cap. That reading comes from the reference code, not the paper text.
- The reference code has no license file and was read, not run, so our implementation is not checked against it directly.
- The direction of D was already visible on development seeds 1000 to 1002 before the seal (mean 3.56, SD 0.017).
- The precision floor is not a concern here: the SD of D (0.013) is about 76 times below the 1 decade threshold.

## Unrun

- Ideas 2 to 5 in IDEAS.md.
- A novelty search, and reading arXiv 2306.12747.
- Other Figure 3 methods (Nesterov, SEG, SVRG, coin-betting, PLS, Polyak), other datasets, other lambda values, test accuracy.
- Running the reference PyTorch code.
