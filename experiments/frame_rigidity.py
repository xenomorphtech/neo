"""Check compression and the order of projections on planted real matrices."""
import numpy as np


def op(x):
    return np.linalg.norm(x, 2)


def check(seed):
    rng = np.random.default_rng(seed)
    n = 80
    k = 3 ** (1 + seed % 4)
    y = rng.normal(size=(18, n)) * (rng.random((18, n)) < .13)
    y /= op(y)
    c = y.T @ y
    assert abs(c).sum() <= np.count_nonzero(y) + 1e-10
    w = rng.normal(size=(8, n))
    w /= op(w)
    # The stacked noise has norm 1/k and contributes additively in energy.
    noise = rng.normal(size=(6, n))
    noise /= k * op(noise)
    z = rng.normal(size=(3, n))
    x = np.vstack((y, noise)) + rng.normal(size=(24, 3)) @ z
    f = rng.normal(size=(2, n))
    keep = np.argsort(abs(c).sum(axis=0))[:-10]
    x, y, z, w, f = [a[:, keep] for a in (x, y, z, w, f)]
    c0 = y.T @ y
    assert np.linalg.norm(c0, 1) <= 8 * abs(c).sum()/n + 1e-10
    m = (c0 + w.T @ w)/2
    assert op(c0 @ m - m @ c0) > 1e-6
    identity = np.eye(len(keep))
    h = identity
    for _ in range(1 + seed % 4):
        h = 3*h - 4*m @ h @ h @ h
    p = (h @ h)/k**2
    constraints = np.vstack((z, f))
    basis, _ = np.linalg.qr((constraints @ p).T)
    complement = identity - basis @ basis.T
    t = p @ complement
    assert op(constraints @ t) < 1e-8
    assert op(constraints @ complement @ p) > 1e-5
    assert np.trace(t) >= len(keep)-18-8-5-1e-8
    assert k * op(x @ t) <= np.sqrt(3) + 1e-7
    assert k * op(w @ t) <= np.sqrt(2) + 1e-7


if __name__ == '__main__':
    for seed in range(64):
        check(seed)
    print('64 compressed Gram comparisons passed, including reversed-order controls')
