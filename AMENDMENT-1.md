# Amendment 1 (before the seal): step-size cap

Date: 2026-12-02. Scope: development baseline only; no evaluation seed was touched.

- Attempt 1 capped the Armijo reset at eta_max = 1, reading the paper's "eta_max = 1" as a cap. On 3 of 3 development seeds SGD + Armijo ended at training loss 0.580 and Adam at 0.512, with 100% training accuracy for both. Kept as results/baseline-dev-attempt1-capped.json with its receipt.
- Cause, as far as we can tell: at sigma 0.5 the mushrooms kernel matrix is close to the identity, so each mini-batch gradient coordinate is about 1/100 and a step of at most 1 moves the weights very little.
- The reference code's Armijo path never applies eta_max (it is used only in its Goldstein path) and starts at init_step_size 1, so the step grows by 1.5 per epoch when no backtracking happens.
- Change: attempt 2 uses no cap (eta_max = infinity) with start step 1, matching the reference code. The tolerance in BASELINE_FIDELITY.md is unchanged.
- Attempt 2 (kept as results/baseline-dev-attempt2.json) returned NaN for SGD + Armijo on 3 of 3 seeds: our code started the step at eta_max, which was infinity in that attempt. This was our bug.
- Attempt 3 fixes the start step at 1 (a separate init_step argument), skips the step when the squared mini-batch gradient norm is below 1e-16 (the reference skips below a norm of 1e-8), and takes a step of 1e-6 when 100 backtracks fail, as the reference does. Tests rerun before attempt 3.
