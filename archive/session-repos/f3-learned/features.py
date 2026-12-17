"""Bit features; word order first, then least significant bit first."""
import numpy as np


def bits(words, u):
    words = np.asarray(words, dtype=np.uint32)
    return ((words[..., None] >> np.arange(u, dtype=np.uint32)) & 1).reshape(
        len(words), -1).astype(np.float32)


def transform(y, yp, u, feature):
    """F3 encodes subtraction modulo 2**u in exactly u bits per word."""
    if feature == "F1":
        return bits(np.concatenate((y, yp), axis=1), u)
    if feature == "F2":
        return bits(y ^ yp, u)
    offset = ((y.astype(np.uint64) - yp.astype(np.uint64)) &
              np.uint64((1 << u) - 1)).astype(np.uint32)
    if feature == "F3":
        return bits(offset, u)
    if feature == "F4":
        return np.concatenate((bits(y ^ yp, u), bits(offset, u)), axis=1)
    raise ValueError("feature must be F1, F2, F3, or F4")
