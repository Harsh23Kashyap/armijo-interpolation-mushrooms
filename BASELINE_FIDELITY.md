# Baseline fidelity

Written on 2026-12-02 before the baseline ran. The Verdict section was added after the run.

## Reported

- Source: Figure 3 left (page 8), Section 7.3 and Appendix G.2 (page 29) and Table 1 (page 30) of arXiv 1905.09997v5.
- Setting: mushrooms, RBF kernel with bandwidth 0.5, 6,499 training points, logistic model with no regularization and no bias, batch 100, 35 epochs, 5 seeds.
- Read from the plot (approximate, no table exists): SGD + Armijo training loss falls from about 1e0 to below 1e-4 by about 2,000 iterations; Adam at default settings stays near 1e0 to 1e-1.
- The authors release code but no logs, curves or checkpoints, so there is no released output to replay. The baseline is a fresh run of the smallest setting that shows the ordering.

## Ours

- Code: a NumPy reimplementation (src/sls_kernel.py) of Algorithms 1 and 2. The reference code has no license and was read, not copied.
- Loss: binary logistic loss. The paper text says softmax, the reference config says logistic_loss; for two classes the two give the same model family, and we follow the config.
- Split: first 6,499 rows train, last 1,625 test, unshuffled, as in the reference loader.
- Kernel: exp(-||a - b||^2 / (2 sigma^2)) with sigma 0.5, as in the reference loader.
- Armijo: c 0.1, backtrack factor 0.9, reset eta_{k-1} * 1.5^(b/n), capped at eta_max 1, start at 1. The cap follows the paper's stated eta_max = 1; the reference code applies eta_max only in its Goldstein path. At most 100 backtracks per step.
- Adam: lr 1e-3, betas (0.9, 0.999), eps 1e-8, the PyTorch defaults.
- Training loss is the full-batch loss over all 6,499 points, logged once per epoch (65 steps per epoch, 2,275 steps total).
- Development slice: seeds 1000, 1001, 1002 only (3 runs per method). Evaluation seeds are not touched before the seal.
- Other Figure 3 methods (Nesterov, SEG, SVRG, coin-betting, PLS, Polyak) are not run.

## Tolerance

Stated before running. The baseline reproduces the reported result if, on every development seed:

1. SGD + Armijo final training loss (epoch 35) is below 1e-3. This is one decade of slack on the plotted value below 1e-4.
2. Adam final training loss is at least 10 times the SGD + Armijo final training loss on the same seed (the reported ordering).

If (2) holds but (1) fails, the ordering is reproduced and the rate is not; that is recorded as a partial match.

## Verdict

Within tolerance on 3 of 3 development seeds, at attempt 3, after Amendment 1 (AMENDMENT-1.md). Label: actual local execution.

| Attempt | Setting | SGD + Armijo final loss (3 seeds) | Adam final loss (3 seeds) | Criterion 1 | Criterion 2 |
|---|---|---|---|---|---|
| 1 | step capped at 1 | 0.580, 0.580, 0.580 | 0.512, 0.512, 0.512 | fail 0 of 3 | fail 0 of 3 |
| 2 | no cap, start at infinity (our bug) | NaN on 3 of 3 | 0.512, 0.512, 0.512 | fail | fail |
| 3 | no cap, start at 1 | 1.64e-5 on 3 of 3 | 0.512 on 3 of 3 | pass 3 of 3 | pass 3 of 3, ratio about 31,000 |

- Attempt 3 matches the reported ordering and the plotted rate (below 1e-4 by epoch 35). Training accuracy is 100% for both methods on 3 of 3 seeds, which matches the reported 100% accuracy on mushrooms.
- Seed spread is small: SGD + Armijo final loss ranges from 1.63994e-5 to 1.64027e-5 across the 3 seeds.
- Runtime for attempt 3 was 7.0 s for 6 runs, including the kernel matrix (receipt results/receipts/baseline-dev-attempt3.json.gz).
- The match depends on removing the cap at 1. The paper's "eta_max = 1" is best read as the starting step in this experiment; that reading comes from the reference code, not the paper text.
- NumPy 2.1.3 on this Mac prints RuntimeWarning lines from matmul on finite inputs; attempts 2 and 3 ran with those warnings silenced. Attempt 3 losses are finite on every seed.
