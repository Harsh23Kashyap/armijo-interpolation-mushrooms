"""NumPy reimplementation of SGD with stochastic Armijo line search (Vaswani et al., NeurIPS 2019,
Algorithms 1 and 2) on RBF-kernel logistic regression, plus default Adam as the comparison."""
import numpy as np

N_FEATURES = 112


def load_libsvm(path, n_features=N_FEATURES):
    rows, labels = [], []
    with open(path) as f:
        for line in f:
            parts = line.split()
            if not parts:
                continue
            labels.append(float(parts[0]))
            x = np.zeros(n_features)
            for tok in parts[1:]:
                i, v = tok.split(":")
                x[int(i) - 1] = float(v)
            rows.append(x)
    labels = np.array(labels)
    y = np.where(labels == labels.min(), -1.0, 1.0)
    return np.vstack(rows), y


def split_unshuffled(X, y, test_frac=0.2):
    # matches sklearn train_test_split(shuffle=False) used by the reference data loader
    n_test = int(np.ceil(test_frac * len(y)))
    n_train = len(y) - n_test
    return X[:n_train], y[:n_train], X[n_train:], y[n_train:]


def rbf_kernel(A, B, sigma):
    sq = (A * A).sum(1)[:, None] + (B * B).sum(1)[None, :] - 2.0 * A @ B.T
    np.maximum(sq, 0.0, out=sq)
    return np.exp(-sq / (2.0 * sigma ** 2))


def logistic_loss(K, y, w, lam=0.0):
    z = y * (K @ w)
    return float(np.mean(np.logaddexp(0.0, -z))) + 0.5 * lam * float(w @ w)


def logistic_grad(K, y, w, lam=0.0):
    z = y * (K @ w)
    s = -y * np.exp(-np.logaddexp(0.0, z))
    return K.T @ s / len(y) + lam * w


def batches(n, batch_size, rng):
    perm = rng.permutation(n)
    return [perm[i:i + batch_size] for i in range(0, n, batch_size)]


def run(K, y, method, seed, epochs=35, batch_size=100, c=0.1, beta=0.9, gamma=1.5, eta_max=1.0,
        lr=1e-3, betas=(0.9, 0.999), eps=1e-8, max_backtracks=100, init_step=1.0, lam=0.0):
    """Return per-epoch full training loss (epoch 0 is the start) and per-step accepted step sizes."""
    n = len(y)
    rng = np.random.default_rng(seed)
    w = np.zeros(K.shape[1])
    losses = [logistic_loss(K, y, w, lam)]
    steps = []
    eta = init_step
    m = np.zeros_like(w)
    v = np.zeros_like(w)
    t = 0
    for _ in range(epochs):
        for idx in batches(n, batch_size, rng):
            Kb, yb = K[idx], y[idx]
            g = logistic_grad(Kb, yb, w, lam)
            t += 1
            if method == "armijo":
                eta = min(eta * gamma ** (batch_size / n), eta_max)
                f0 = logistic_loss(Kb, yb, w, lam)
                gg = float(g @ g)
                if gg < 1e-16:
                    steps.append(eta)
                    continue
                for _ in range(max_backtracks):
                    if logistic_loss(Kb, yb, w - eta * g, lam) <= f0 - c * eta * gg:
                        w = w - eta * g
                        break
                    eta *= beta
                else:
                    # reference behaviour when 100 backtracks fail
                    w = w - 1e-6 * g
                steps.append(eta)
            elif method == "adam":
                m = betas[0] * m + (1 - betas[0]) * g
                v = betas[1] * v + (1 - betas[1]) * g * g
                mh = m / (1 - betas[0] ** t)
                vh = v / (1 - betas[1] ** t)
                w = w - lr * mh / (np.sqrt(vh) + eps)
            else:
                raise ValueError(method)
        losses.append(logistic_loss(K, y, w, lam))
    acc = float(np.mean(np.sign(K @ w) == y))
    return {"losses": losses, "steps": steps, "train_acc": acc, "w": w}


def full_batch_minimum(K, y, lam, iters=5000, tol=1e-12):
    """Deterministic gradient descent with Armijo backtracking, used only to estimate f* for lam > 0."""
    w = np.zeros(K.shape[1])
    eta = 1.0
    f = logistic_loss(K, y, w, lam)
    for it in range(iters):
        g = logistic_grad(K, y, w, lam)
        gg = float(g @ g)
        if gg < tol:
            break
        eta *= 2.0
        while logistic_loss(K, y, w - eta * g, lam) > f - 0.5 * eta * gg:
            eta *= 0.5
        w = w - eta * g
        f = logistic_loss(K, y, w, lam)
    return {"f_star": f, "w": w, "iters": it + 1, "grad_sq": gg}


def batch_grad_noise(K, y, w, lam, batch_size=100):
    """Mean squared mini-batch gradient norm at w over one fixed partition: near 0 only under interpolation."""
    vals = []
    for i in range(0, len(y), batch_size):
        g = logistic_grad(K[i:i + batch_size], y[i:i + batch_size], w, lam)
        vals.append(float(g @ g))
    return float(np.mean(vals))
