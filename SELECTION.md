# Paper selection

Speed-first shortlist of 2 candidates drawn from the professor's own selected-papers list at https://www.cs.ubc.ca/~schmidtm/ (checked 2026-12-02). Candidate 1 was checked first and passed the feasibility gate, so candidate 2 was not assessed.

## Candidate 1: Painless Stochastic Gradient: Interpolation, Line-Search, and Convergence Rates

- Venue and year: NeurIPS 2019 (33rd Conference on Neural Information Processing Systems, stated on page 1 of the PDF).
- Open access: https://arxiv.org/abs/1905.09997 (v5, 4 Jun 2021).
- Authors as printed on page 1: Sharan Vaswani (Mila, Universite de Montreal), Aaron Mishkin (University of British Columbia), Issam Laradji (University of British Columbia, Element AI), Mark Schmidt (University of British Columbia, 1QBit, CCAI Affiliate Chair (Amii)), Gauthier Gidel (Mila, Universite de Montreal, Element AI), Simon Lacoste-Julien (Mila, Universite de Montreal). Mark Schmidt is author 4 of 6 with a UBC affiliation.
- Code: https://github.com/IssamLaradji/sls at commit 19346532fc45956e025461bfad516796736a4ec0, linked from page 3 of the paper. License: the repository has no LICENSE file (checked by shallow clone); setup.py declares `license='MIT'` as package metadata only. Treated as unlicensed: the code stays in private/ as a reference and the line search is reimplemented in NumPy.
- Data: mushrooms from the LIBSVM binary collection, https://www.csie.ntu.edu.tw/~cjlin/libsvmtools/datasets/binary/mushrooms (879,712 bytes, HTTP 200 on 2026-12-02). Original source is the UCI Mushroom dataset, https://archive.ics.uci.edu/dataset/73/mushroom, licensed Creative Commons Attribution 4.0 International.
- Claim to test: on an RBF-kernel logistic model that interpolates the data (mushrooms, bandwidth 0.5, no regularization), SGD with stochastic Armijo line search and no step-size tuning drives training loss down at a near-deterministic rate, while default-step adaptive methods stall (Figure 3 left, Section 7.3, setup in Appendix G.2 and Table 1).

### Feasibility gate

- Authorship: pass. UBC affiliation and author position verified on the PDF.
- Access: pass. Open arXiv PDF, sha256 cf4f6043bba68a5505507983cef777012e2c254728173c8d87f35e826d0e6fc6.
- Artifact: pass with a caveat. Reference code is public but unlicensed, so a NumPy reimplementation of Algorithm 1 is needed (about 50 lines; the reference is 145 plus 110 lines of PyTorch).
- Data: pass. Public, CC BY 4.0, under 1 MB.
- Compute fit: pass, estimated. Training set is 6,499 points, so the kernel matrix is 6,499 by 6,499 (about 338 MB in float64). The paper's schedule is batch 100 for 35 epochs, about 2,275 steps, each a 100 by 6,499 matrix-vector product plus a few extra loss evaluations. Estimated well under 5 minutes per full run of a few optimizers and 5 seeds on a CPU laptop, so under 15 minutes including the clean rerun. This is an estimate, not a timing; nothing has run yet.
- Scale: pass. The paper's own mushrooms setting is already laptop scale, so no downscaling is needed for the effect to show.
- Tools: NumPy and scikit-learn (pairwise distances, train/test split) through pip. No compile step, no GPU, no wall-clock timing claim.

### Substance scores (judgement, out of 100)

- Scientific value (30): 24. The result is the empirical side of the paper's main convergence theorem under interpolation.
- Centrality (25): 20. Stochastic line search under interpolation is a recurring thread in his recent papers, including a NeurIPS 2023 follow-up on his selected list.
- Headroom (20): 14. Open questions include sensitivity to the c parameter and the reset factor, and what happens as the bandwidth moves away from interpolation.
- Scale invariance (15): 13. Runs at the paper's own scale.
- Application and fit (10): 9. Small NumPy experiment on a LIBSVM dataset testing a step-size and convergence-rate claim.
- Total: 80 of 100.

## Candidate 2: Don't be so Monotone: Relaxing Stochastic Line Search in Over-Parameterized Models

- Venue and year: NeurIPS 2023, as listed on https://www.cs.ubc.ca/~schmidtm/.
- Open access: https://arxiv.org/pdf/2306.12747.pdf
- Not assessed: authorship, code, license and gate were not checked, because candidate 1 passed first.

## Chosen paper

Chosen paper: Painless Stochastic Gradient: Interpolation, Line-Search, and Convergence Rates (Vaswani, Mishkin, Laradji, Schmidt, Gidel, Lacoste-Julien, NeurIPS 2019). It passed every gate item, its primary experiment fits the CPU budget at full scale, and it matches the preferred profile: a NumPy step-size experiment on a public LIBSVM dataset.
