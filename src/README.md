# src

- sls_kernel.py: RBF-kernel logistic model, SGD with stochastic Armijo line search, Adam at PyTorch defaults, and the f* solver, in NumPy.
- extension.py: the sealed evaluation (both methods, lambda 0 and 1e-6, seeds 0, 1, 2) and the endpoint D.

Both files are in the seal (results/freeze.json). Changing them breaks the seal check.
