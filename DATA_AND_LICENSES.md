# Data and licenses

## Data

- mushrooms, LIBSVM binary collection: https://www.csie.ntu.edu.tw/~cjlin/libsvmtools/datasets/binary/mushrooms (879,712 bytes, sha256 f39a4eb628dc61a7d43760815b061c9e497aa728ce1ad8bde57a09ef6043b538, checked 2026-12-02). Not included in this repository; environment/README.md says where to put it.
- Origin: UCI Mushroom dataset, https://archive.ics.uci.edu/dataset/73/mushroom, Creative Commons Attribution 4.0 International. Credit: UCI Machine Learning Repository.
- 8,124 rows, split 6,499 training and 1,625 held out, without shuffling. Whether the paper shuffled is an open question in READ_COVERAGE.json.

## Paper

- Vaswani, Mishkin, Laradji, Schmidt, Gidel, Lacoste-Julien, "Painless Stochastic Gradient: Interpolation, Line-Search, and Convergence Rates", NeurIPS 2019, https://arxiv.org/abs/1905.09997 (v5). Cited, not redistributed.

## Code

- Our code (src/, scripts/, tests/, validate/, website/ source): MIT, see LICENSE.
- Reference implementation https://github.com/IssamLaradji/sls (commit 19346532fc45956e025461bfad516796736a4ec0) has no LICENSE file. It was read only; nothing from it is copied here. The line search is our own NumPy reimplementation from the paper.

## Dependencies (not vendored)

- Python: numpy 2.1.3 (BSD 3-Clause), pytest 8.3.4 (MIT); pins in environment/uv.lock.
- Site: vite (MIT), typescript (Apache-2.0); pins in website/package-lock.json.
