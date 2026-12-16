import Neo

/-- Machine-checked summary of the formal results (all proved with `sorry`-free Lean 4). -/
def summary : List String :=
  ["T1  mask_uniform                 : d ⊕ h is uniform for uniform h; law independent of d",
   "T2  table_eval_uniform           : a uniform random table evaluated at a point is uniform",
   "T3  nonce_uniform                : H(d ⊕ h) uniform for fixed d, uniform independent (h, H)",
   "T4  table_pair_uniform           : pairwise independence at distinct inputs; collision = 1/|W|",
   "T5  nonce_indep_secret           : Indep nonceVar secretVar (uniform secret, independent mask)",
   "T6  fixed_mask_uniform           : constant mask still gives a uniform nonce in the ROM",
   "T7  adversarial_mask_breaks_...  : with mask chosen from the table, Indep FAILS (width 2)",
   "T8  nonce_residue_prob/tv_eq     : law of int(rand) mod n, TV = r(n-r)/(n 2^256)",
   "    tv_bounds                    : 1.27·2^-128 < TV < 1.28·2^-128 (kernel decide)"]

def main : IO Unit :=
  for s in summary do
    IO.println s
