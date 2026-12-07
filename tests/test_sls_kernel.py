import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import sls_kernel as sk


def test_grad_matches_finite_difference():
    rng = np.random.default_rng(0)
    K = rng.normal(size=(20, 7))
    y = np.where(rng.random(20) > 0.5, 1.0, -1.0)
    w = rng.normal(size=7)
    g = sk.logistic_grad(K, y, w)
    h = 1e-6
    fd = np.array([(sk.logistic_loss(K, y, w + h * e) - sk.logistic_loss(K, y, w - h * e)) / (2 * h) for e in np.eye(7)])
    assert np.allclose(g, fd, atol=1e-6)


def test_armijo_accepts_only_sufficient_decrease():
    rng = np.random.default_rng(1)
    X = rng.normal(size=(200, 3))
    y = np.sign(X[:, 0] + 1e-9)
    K = sk.rbf_kernel(X, X, 1.0)
    out = sk.run(K, y, "armijo", seed=0, epochs=3, batch_size=20)
    assert out["losses"][-1] < out["losses"][0]
    assert all(0 < s <= 1.0 for s in out["steps"])


def test_split_sizes_match_paper_table():
    X = np.zeros((8124, 2))
    y = np.ones(8124)
    Xtr, ytr, Xte, yte = sk.split_unshuffled(X, y)
    assert (len(ytr), len(yte)) == (6499, 1625)


def test_rbf_diagonal_is_one():
    X = np.random.default_rng(2).normal(size=(5, 4))
    assert np.allclose(np.diag(sk.rbf_kernel(X, X, 0.5)), 1.0)


def test_regularized_grad_matches_finite_difference():
    rng = np.random.default_rng(3)
    K = rng.normal(size=(15, 5))
    y = np.where(rng.random(15) > 0.5, 1.0, -1.0)
    w = rng.normal(size=5)
    g = sk.logistic_grad(K, y, w, 0.3)
    h = 1e-6
    fd = np.array([(sk.logistic_loss(K, y, w + h * e, 0.3) - sk.logistic_loss(K, y, w - h * e, 0.3)) / (2 * h) for e in np.eye(5)])
    assert np.allclose(g, fd, atol=1e-6)


def test_full_batch_minimum_has_small_gradient_and_nonzero_noise():
    rng = np.random.default_rng(4)
    X = rng.normal(size=(300, 3))
    y = np.sign(X[:, 0] + 1e-9)
    K = sk.rbf_kernel(X, X, 1.0)
    out = sk.full_batch_minimum(K, y, 1e-2)
    assert out["grad_sq"] < 1e-10
    assert sk.batch_grad_noise(K, y, out["w"], 1e-2, 30) > 1e-8
