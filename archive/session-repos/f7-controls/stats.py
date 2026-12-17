"""Identical statistics for measured constructions and seeded random tables."""
import numpy as np


def bit_bias(a, probability=0.5):
    counts = np.unpackbits(a, axis=1).sum(axis=0, dtype=np.int64)
    n = len(a)
    z = (counts - n * probability) / np.sqrt(n * probability * (1-probability))
    return {'max_abs_z': float(np.max(np.abs(z))), 'z': z.tolist()}


def offset(a, b):
    """Big-endian unsigned representation of (int(a)-int(b)) modulo 2**256."""
    # Byte arithmetic avoids platform endianness and overflow assumptions.
    out = np.empty_like(a)
    borrow = np.zeros(len(a), dtype=np.int16)
    for j in range(31, -1, -1):
        d = a[:, j].astype(np.int16) - b[:, j].astype(np.int16) - borrow
        out[:, j] = d & 255
        borrow = (d < 0).astype(np.int16)
    return out


def pair_statistics(a, b, prefix='s3'):
    xor = a ^ b
    diff = offset(a, b)
    _, counts = np.unique(xor, axis=0, return_counts=True)
    metrics = {
        f'{prefix}.xor_bias': bit_bias(xor)['max_abs_z'],
        f'{prefix}.offset_bias': bit_bias(diff)['max_abs_z'],
        f'{prefix}.xor_modal': int(counts.max()),
        f'{prefix}.and_balance': bit_bias(a & b, 0.25)['max_abs_z'],
    }
    detail = {'xor': bit_bias(xor), 'offset': bit_bias(diff),
              'and': bit_bias(a & b, 0.25),
              'offset_support': int(len(np.unique(diff, axis=0))),
              'equal_pairs': int(np.all(a == b, axis=1).sum())}
    return metrics, detail


def statistics(a, b):
    a, b = np.asarray(a, dtype=np.uint8), np.asarray(b, dtype=np.uint8)
    if a.shape != b.shape or a.ndim != 2 or a.shape[1] != 32 or len(a) == 0:
        raise ValueError('expected matching nonempty N by 32 byte arrays')
    biases = [bit_bias(x) for x in (a, b)]
    chi = []
    for x in (a, b):
        chi.append([float(((np.bincount(x[:, j], minlength=256)-len(x)/256)**2 /
                           (len(x)/256)).sum()) for j in range(32)])
    metrics = {'s1.bit_bias': max(x['max_abs_z'] for x in biases),
               's2.byte_chi2': max(max(x) for x in chi)}
    pair, detail = pair_statistics(a, b)
    metrics.update(pair)
    return {'metrics': metrics, 'details': {'s1': biases, 's2': chi, 's3': detail}}


def word_offsets(a, b):
    """Eight independent differences modulo 2**32, without cross-word borrows."""
    aw = np.ascontiguousarray(a).view('>u4').reshape(-1, 8).astype(np.uint32)
    bw = np.ascontiguousarray(b).view('>u4').reshape(-1, 8).astype(np.uint32)
    return aw - bw


def offset_mode(a, b, wordwise=False):
    differences = word_offsets(a, b) if wordwise else offset(a, b)
    values, counts = np.unique(differences, axis=0, return_counts=True)
    j = int(np.argmax(counts))
    value = ([int(x) for x in values[j]] if wordwise else bytes(values[j]).hex())
    return {'count': int(counts[j]), 'mass': float(counts[j]/len(a)),
            'value': value, 'convention': 'eight independent uint32 differences' if wordwise
            else 'one uint256 difference modulo 2**256'}
