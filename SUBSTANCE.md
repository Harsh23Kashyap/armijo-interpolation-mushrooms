# Substance

## What an expert learns

On kernelized mushrooms, an L2 term of 1e-6 that breaks interpolation removes about 3.6 of the 4.5 decades by which SGD + Armijo beats default Adam (3 of 3 seeds, SD 0.013), while SGD + Armijo still ends about 7.5 to 7.9 times closer to f*.

## Strongest objection

Adam is untuned and the comparison covers one dataset, one bandwidth and one lambda, so D shows how much of the gap to an untuned adaptive method depends on interpolation here, not how SGD + Armijo ranks against a tuned method once interpolation fails. The baseline match also depends on reading eta_max = 1 as a start step, a reading taken from the reference code rather than the paper text.

## Auditor verdict

Accept. Checked 2026-12-02 by the auditor, who did not build the package. All 13 of 13 claims trace to saved outputs, and the per-seed values recomputed from results/extension/output.json match the stated display values (D 3.600, 3.594, 3.619; mean 3.605; A at lambda 0 4.495; A at lambda 1e-6 0.875 to 0.900). The independent validator passed 69 of 69 checks and the clean rerun matched 63 of 63 fields. The result is narrow (one dataset, one bandwidth, one lambda, 3 seeds, untuned Adam), and the package says so on the site, in FINDINGS.md and in the email. That limits scope but does not make the package thin: the control, the mechanism check and the pre-set target all hold on 3 of 3 seeds.
