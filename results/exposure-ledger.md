# Exposure ledger

What was run and seen before the seal. Evaluation seeds 0, 1 and 2 were not run before the seal.

| Date | What | Seeds | Data | Seen |
|---|---|---|---|---|
| 2026-12-02 | Baseline attempt 1 (capped step) | 1000, 1001, 1002 | mushrooms train split, sigma 0.5, lambda 0 | final losses for SGD + Armijo and Adam |
| 2026-12-02 | Baseline attempt 2 (start at infinity, bug) | 1000, 1001, 1002 | same | NaN for SGD + Armijo; Adam final losses |
| 2026-12-02 | Baseline attempt 3 | 1000, 1001, 1002 | same | final losses, accuracy |
| 2026-12-02 | Discriminating-power check | 1000, 1001, 1002 | same, lambda 0 and 1e-6 | D per seed (mean 3.56, SD 0.017), f* for lambda 1e-6, gradient noise |
| 2026-12-02 | f* solver convergence check | none (deterministic) | lambda 1e-6 | converged in 22 iterations, squared gradient norm 2.5e-13, f* 0.053775 |

Consequence: the development seeds already show the direction and size of the primary endpoint. The sealed run on seeds 0 to 2 tests whether that holds on fresh mini-batch orders; it is not a blind test of the direction. The test split (1,625 points) was never loaded.
