# Claims

Every sentence and number intended for the site or the email, with its evidence. Numbers come from the files named; labels follow the package standard.

## C1 (actual local execution)

On 3 of 3 evaluation seeds, adding an L2 term of lambda = 1e-6 cut the SGD + Armijo advantage over default Adam by at least 1 decade, the target set before the run.

Evidence: results/extension/output.json#/rows, PROTOCOL.md, results/freeze.json

## C2 (actual local execution)

D per seed: 3.600, 3.594, 3.619 decades. Mean 3.605, SD 0.013, minimum 3.594.

Evidence: results/extension/output.json#/rows/0/D, results/extension/output.json#/rows/1/D, results/extension/output.json#/rows/2/D, results/extension/output.json#/D_mean, results/extension/output.json#/D_sd, results/extension/output.json#/D_min

## C3 (actual local execution)

In the interpolating control (lambda 0), the SGD + Armijo gap is 1.64e-5 and the Adam gap is 0.512 on 3 of 3 seeds, an advantage of 4.495 decades.

Evidence: results/extension/output.json#/rows/0/0.0, results/extension/output.json#/rows/1/0.0, results/extension/output.json#/rows/2/0.0

## C4 (actual local execution)

At lambda 1e-6 the SGD + Armijo gap is 0.0577 to 0.0612 against 0.459 for Adam, an advantage of 0.875 to 0.900 decades, so SGD + Armijo still ends about 7.5 to 7.9 times closer to f*.

Evidence: results/extension/output.json#/rows/0/1e-06, results/extension/output.json#/rows/1/1e-06, results/extension/output.json#/rows/2/1e-06

## C5 (actual local execution)

Training accuracy is 1.0 for all 12 runs.

Evidence: results/extension/output.json#/rows

## C6 (actual local execution)

The squared mini-batch gradient norm at the final SGD + Armijo iterate is 5.4e5 to 6.2e5 times larger at lambda 1e-6 than at lambda 0, and the mean accepted step falls from 1.03e5 to 5,959 to 6,018.

Evidence: results/extension/output.json#/rows, results/extension-validation.json#/checks

## C7 (actual local execution)

f*(1e-6) = 0.05377 after 22 solver iterations, final squared gradient norm 2.5e-13.

Evidence: results/extension/output.json#/f_star/1e-06, results/extension/output.json#/solver/1e-06

## C8 (separately implemented local validation)

An independent validator passed 69 of 69 checks and rejected 5 of 5 deliberate corruptions.

Evidence: results/extension-validation.json#/checks, results/extension-validation.json#/corruption_tests

## C9 (clean rerun)

A clean rerun matched 63 of 63 compared fields, with a maximum absolute D difference of 0.0.

Evidence: results/rerun.json#/compared, results/rerun.json#/max_abs_D_difference

## C10 (actual local execution)

Our baseline matched the paper's ordering on 3 of 3 development seeds only after removing the step cap at 1: SGD + Armijo 1.64e-5 against Adam 0.512.

Evidence: results/baseline-dev-attempt3.json, results/baseline-dev-attempt1-capped.json, AMENDMENT-1.md

## C11 (actual local execution)

With the step capped at 1, SGD + Armijo ended at 0.580 against Adam's 0.512 on 3 of 3 development seeds.

Evidence: results/baseline-dev-attempt1-capped.json

## C12 (unrun)

Ideas 2 to 5, other Figure 3 methods, other datasets, other lambda values and the reference PyTorch code are not run.

Evidence: PROTOCOL.md, IDEAS.md

## C13 (actual local execution)

Per evaluation seed (0, 1, 2) at lambda 1e-6: SGD + Armijo gap 0.0586, 0.0577, 0.0612; advantage over Adam 0.894, 0.900, 0.875 decades; mean accepted step 5,977, 6,018, 5,959; squared mini-batch gradient norm ratio against lambda 0 of 6.23e5, 5.68e5, 5.36e5.

Evidence: results/extension/output.json#/rows/0/1e-06, results/extension/output.json#/rows/1/1e-06, results/extension/output.json#/rows/2/1e-06
