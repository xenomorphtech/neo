"""Verify that the D2 session's 'exact repetitions' are duplicate *inputs* from the family design."""
import os

import numpy as np

S = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "sigs")
n = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141


def key(z, i):
    return (tuple(int(v) for v in z["k"][i]), tuple(int(v) for v in z["e"][i]), tuple(int(v) for v in z["s"][i]))


# F5: groups 0 and 3 should share the normalised secret (sk = 1 and sk = n-1 normalise to the same d)
z = np.load(os.path.join(S, "F5_deterministic_structured_keys.npz"))
zs = np.load(os.path.join(S, "F5_deterministic_structured_keys_secret.npz"))
d0 = zs["d"][0]
d3 = zs["d"][np.where(z["grp"] == 3)[0][0]]
print("F5: normalised secret of group 0 == group 3:", all(d0 == d3), " (sk 1 and n-1 are the same x-only key)")

# F2: per group, how many distinct messages?  identical (d,a,m) => identical k
z = np.load(os.path.join(S, "F2_fixed_da_bitflips.npz"))
zs = np.load(os.path.join(S, "F2_fixed_da_bitflips_secret.npz"))
g = 0
idx = np.where(z["grp"] == g)[0]
trip = [key(z, i) for i in idx]
uniq, counts = np.unique([tuple(t[0]) for t in trip], axis=0, return_counts=True)
print(f"F2 group 0: {len(idx)} rows, {len(uniq)} distinct k, multiplicity of the repeated class: {counts.max()} "
      f"(design: base message + 6 length-variants of a 32-byte base = 7 identical messages)")
print("   all rows in group share the same (d, a):", len(np.unique(zs["a"][idx], axis=0)) == 1 and len(np.unique(zs["d"][idx], axis=0)) == 1)

# F6: short members (rlen tag 0) repeated once per w
z = np.load(os.path.join(S, "F6_pad_extension_pairs.npz"))
g = 0
idx = np.where(z["grp"] == g)[0]
short = [i for i in idx if z["rlen"][i] == 0]
ext = [i for i in idx if z["rlen"][i] == 1]
ks = [tuple(int(v) for v in z["k"][i]) for i in short]
uniq = set(ks)
print(f"F6 group 0: {len(short)} short rows with {len(uniq)} distinct k (design: each of 4 lengths' short message repeated for 3 choices of w); "
      f"{len(ext)} extended rows, {len(set(tuple(int(v) for v in z['k'][i]) for i in ext))} distinct")
