"""Independent-output null calibration; no construction-dependent samples."""
import hashlib
import numpy as np


def null_pairs(n, u, seed):
    """Balanced labels; independent keyed-table and extendable-hash output pairs.

    Every row has a unique counter. Labels never enter a feature directly.
    This measures generator-source artifacts, not a round-dependent advantage.
    """
    if n < 4 or n % 2 or not 3 <= u <= 32:
        raise ValueError("require even n >= 4 and width in 3..32")
    key = hashlib.sha256(str(seed).encode()).digest()
    labels = np.repeat(np.arange(2, dtype=np.uint8), n // 2)
    words = np.empty((n, 16), dtype=np.uint32)
    for k, label in enumerate(labels):
        message = b"null-pair-v1" + k.to_bytes(8, "little")
        raw = (hashlib.blake2b(message, key=key, digest_size=64).digest()
               if label else hashlib.shake_256(key + message).digest(64))
        words[k] = np.frombuffer(raw, dtype="<u4") & np.uint32((1 << u) - 1)
    order = np.random.default_rng(seed).permutation(n)
    words, labels = words[order], labels[order]
    return words[:, :8], words[:, 8:], labels
