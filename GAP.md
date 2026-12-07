# Gap

## Demonstrated

- Paper: Vaswani, Mishkin, Laradji, Schmidt, Gidel and Lacoste-Julien, "Painless Stochastic Gradient: Interpolation, Line-Search, and Convergence Rates", NeurIPS 2019, arXiv 1905.09997v5.
- Theory (Sections 2 and 3): if every per-example gradient vanishes at the minimizer (interpolation), SGD with a stochastic Armijo line search on the same mini-batch gets the deterministic rates: linear for strongly convex (Theorem 1), O(1/T) for convex (Theorem 2), with no step-size tuning.
- Experiment reproduced here (Section 7.3, Figure 3 left, Appendix G.2, Table 1): RBF-kernel logistic regression on mushrooms (6,499 training points, bandwidth 0.5), a setting the paper states is separable. SGD + Armijo drives training loss below about 1e-4 in 35 epochs; Adam at default settings stays near 1e-1 to 1e0.
- Assumptions: interpolation holds, no regularization, convex loss, batch 100.

## Reproducible here

- Yes, at the paper's own scale on a CPU laptop. Our NumPy reimplementation reproduced the ordering and the rate on 3 of 3 development seeds (SGD + Armijo 1.64e-5, Adam 0.512; BASELINE_FIDELITY.md) in 7.0 s for 6 runs.
- It needed one reading choice the paper text does not settle: the step is not capped at 1 (AMENDMENT-1.md).

## Weakness

- The paper attributes the result to interpolation, but Figure 3 shows only the interpolating case on mushrooms. The non-separable ijcnn panel changes the dataset, the bandwidth and the kernel at the same time, so it cannot isolate interpolation as the cause.
- A direct test keeps the data, kernel, batches and seeds fixed and turns interpolation off alone. A small L2 term does this: with lambda > 0, the per-example gradients no longer all vanish at the minimizer.
- The released code has no license and no logs or curves, so the plotted values can be checked only by rerunning.

## Prior work

- The paper's own Section 7.3 reports ijcnn, rcv1 and w8a as non-interpolating datasets and says SGD + Armijo still does well on ijcnn; this is an across-dataset observation, not a one-factor ablation.
- The authors' NeurIPS 2023 follow-up on relaxing stochastic line search (arXiv 2306.12747) was listed during selection and was not read. Whether it or other later work runs this exact ablation was not searched at quick depth.

## Outcomes

- Useful: with lambda = 1e-6, the SGD + Armijo advantage over Adam (in decades of suboptimality at epoch 35) falls by at least 1 decade relative to lambda = 0, on every evaluation seed, and the mechanism check confirms interpolation is broken. That supports the paper's causal reading.
- Tie: the advantage changes by less than 0.5 decades. Interpolation would then not be the driver at this scale.
- Failure of the hypothesis: the advantage grows by more than 0.5 decades with lambda > 0.
- Inconclusive: the mechanism check fails (interpolation not broken), the f* solver does not converge, or any run returns NaN.
