# Ideas

## Candidates

1. Interpolation ablation (chosen): same data, kernel and seeds, add L2 lambda = 1e-6 to break interpolation, and measure how much of the SGD + Armijo advantage over Adam survives.
2. Sensitivity to the Armijo constant c: sweep c over 0.1, 0.3, 0.5, 0.7 on mushrooms. Theorem 2 needs c > 1/2 while the experiments use 0.1; this would show whether the gap between theory and practice matters here.
3. Reset factor: compare gamma = 1.5 with gamma = 1 (no growth). The baseline showed the mean accepted step reaches about 1e5, so the growth rule may carry most of the speed-up.
4. Bandwidth sweep: run sigma over the paper's CV grid (0.05 to 20) and record where training accuracy drops below 100%, as a natural route away from interpolation.
5. Batch size: compare batch 25, 100 and 400 at a fixed number of epochs, since the stochastic Armijo condition uses the same batch on both sides.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the source paper itself, whose Section 7.3 compares interpolating and non-interpolating datasets but does not hold the dataset fixed. The authors' NeurIPS 2023 line-search follow-up (arXiv 2306.12747) is on the professor's list and was not read, so overlap with it is unknown.

## Chosen hypothesis

- Hypothesis: the SGD + Armijo advantage over default Adam on mushrooms comes from interpolation. Mechanism: under interpolation the mini-batch gradient noise vanishes at the minimizer, so the line search can keep accepting very large steps; with lambda > 0 the noise at the minimizer is positive, accepted steps must shrink, and SGD + Armijo stalls in a noise ball.
- Endpoint per seed: A(lambda) = log10(gap_Adam / gap_Armijo) at epoch 35, where gap = training objective minus f*(lambda). D = A(0) minus A(1e-6).
- Outcomes that can be told apart: D at least 1 on every seed supports the hypothesis; |D| below 0.5 is a tie; D below -0.5 contradicts it.
- Mechanism check: mean squared mini-batch gradient norm at the final SGD + Armijo iterate is at least 100 times larger at lambda = 1e-6 than at lambda = 0, and the mean accepted step is smaller at lambda = 1e-6.
