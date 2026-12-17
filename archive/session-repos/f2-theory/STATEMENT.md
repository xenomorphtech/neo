# Formal statements for bounded offsets

The Lean blocks form one file in order. Each named claim is a definition
of a proposition, with a proof sketch in prose. Type checking verifies
the formulations only. There are no assumed axioms for the claims.

Use `Fin p` with modular addition, subtraction and multiplication.
`PrimeMod p` is the elementary divisor definition of primality.
`[NeZero p]` supplies the instance needed for numerals. A list without
duplicates represents a set, with $q$ its length. `HasSize P N` gives an
explicit bijective enumeration of the objects satisfying `P`.

To check the declarations from the repository root, use

```sh
awk '/^```lean/{keep=1;next} /^```/{keep=0} keep' STATEMENT.md | lean --stdin
```

```lean
import Std

namespace BoundedOffsets

def PrimeMod (p : Nat) : Prop :=
  2 ≤ p ∧ ∀ a : Nat, a ∣ p → a = 1 ∨ a = p

def HasSize {α : Type} (P : α → Prop) (N : Nat) : Prop :=
  ∃ f : Fin N → α, Function.Injective f ∧ ∀ a, P a ↔ ∃ i, f i = a

structure Row (p : Nat) where
  a : Fin p
  b : Fin p
  c : Fin p
  s : Fin p

variable {p n : Nat} [NeZero p]

def Good (r : Row p) : Prop := r.a ≠ 0 ∧ r.c ≠ 0

def Fits (r : Row p) (k x d : Fin p) : Prop :=
  r.s = r.a * k + r.b * d + r.c * x

def Allowed (S : List (Fin p)) (d : Fin n → Fin p) : Prop :=
  ∀ i, d i ∈ S

def Fibre (r : Fin n → Row p) (S : List (Fin p)) (x : Fin p)
    (v : (Fin n → Fin p) × (Fin n → Fin p)) : Prop :=
  Allowed S v.2 ∧ ∀ i, Fits (r i) (v.1 i) x (v.2 i)
```

## A. Free coordinates and the alternative distinctness hypothesis

```lean
def FreeCount : Prop :=
  ∀ (p n : Nat) [NeZero p], PrimeMod p →
  ∀ (r : Fin n → Row p) (S : List (Fin p)),
  (∀ i, Good (r i)) → S.Nodup →
  (∀ x, HasSize (Fibre r S x) (S.length ^ n)) ∧
  (∀ x (d : Fin n → Fin p),
    HasSize (fun k : Fin n → Fin p => ∀ i, Fits (r i) (k i) x (d i)) 1) ∧
  (S ≠ [] → ∀ x, ∃ v, Fibre r S x v)
```

**Sketch.** For every $x,d$ invert each nonzero $A_i$ to obtain exactly
one $k$. Projecting the fibre onto the offset functions is a bijection.

The middle conjunct is the likelihood statement in counting form. For
fixed coefficients, if $K$ conditional on any supported $(X,\Delta)$
is uniform on all $p^n$ functions, each transcript has conditional
probability $1/p^n$. Summing over offsets gives the same law at every
supported $x$. The first conjunct includes the empty set and $n=0$.

```lean
def DistinctExample : Prop :=
  ∀ S : List (Fin 7), S.Nodup → S ≠ [] →
  let c : Fin 4 → Fin 7 := fun i => ⟨i.val + 1, by omega⟩
  let s : Fin 4 → Fin 7 := fun i =>
    match i.val with | 0 => 0 | 1 => 1 | 2 => 3 | _ => 2
  let r : Fin 4 → Row 7 := fun i => ⟨1, 0, c i, s i⟩
  ∀ x, (∃ v, Fibre r S x v ∧ Function.Injective v.1) ↔ x = 0
```

**Sketch.** The six pair collisions occur at $1,5,3,2,4,6$ respectively,
and at zero the four outputs differ.

## B. Two shared rows, an external value and further rows

```lean
def InvertiblePair (r t : Row p) : Prop := r.a * t.c ≠ t.a * r.c

def Solves (r t : Row p) (solve : Fin p → Fin p × Fin p) : Prop :=
  ∀ d k x, (Fits r k x d ∧ Fits t k x d) ↔ solve d = (k, x)

def PairCriterion : Prop :=
  ∀ (p : Nat) [NeZero p], PrimeMod p →
  ∀ r t : Row p, Good r → Good t →
  (InvertiblePair r t ↔ ∃ solve, Solves r t solve)
```

**Sketch.** A nonzero determinant gives the inverse matrix, while a
singular matrix has a nonzero kernel and no singleton solution fibre.

```lean
def TestedList : Prop :=
  ∀ (p : Nat) [NeZero p], PrimeMod p →
  ∀ (r t : Row p) (S : List (Fin p)) (k₀ x₀ d₀ : Fin p),
  Good r → Good t → InvertiblePair r t → S.Nodup → d₀ ∈ S →
  Fits r k₀ x₀ d₀ → Fits t k₀ x₀ d₀ →
  ∀ (Y : Type) [DecidableEq Y] (g : Fin p → Y) (z : Y),
  Function.Injective g → z = g x₀ →
  ∀ solve, Solves r t solve →
  let candidates := S.map solve
  candidates.length = S.length ∧
    (candidates.find? (fun v => decide (g v.2 = z))).map Prod.snd = some x₀
```

**Sketch.** The true offset contributes a passing pair and every passing
pair has second coordinate $x_0$ by injectivity.

Evaluating this list once uses $q$ solves and at most $q$ tests. Stopping
at the first passing pair can reduce the solve count. A linear operation
bound assumes unit costs for a solve, a test and advancing the list.

```lean
def OutsideSet : Prop :=
  ∀ (p : Nat) [NeZero p], PrimeMod p →
  ∀ (r t : Row p) (S : List (Fin p)) (k₀ x₀ d₀ : Fin p),
  Good r → Good t → InvertiblePair r t → S.Nodup → d₀ ∉ S →
  Fits r k₀ x₀ d₀ → Fits t k₀ x₀ d₀ →
  ∀ solve, Solves r t solve →
  let xs := S.map (fun d => (solve d).2)
  (r.a * t.b = t.a * r.b → ∀ x ∈ xs, x = x₀) ∧
  (r.a * t.b ≠ t.a * r.b → xs.Nodup ∧ x₀ ∉ xs)
```

**Sketch.** The second coordinate is affine in the offset, with slope
zero exactly when $A_1B_2=A_2B_1$.

```lean
def MoreRows : Prop :=
  ∀ (p m : Nat) [NeZero p], PrimeMod p → 3 ≤ m →
  ∀ (r : Fin m → Row p) (k₀ x₀ d₀ : Fin p),
  (∀ i, Good (r i)) → (∃ i j, InvertiblePair (r i) (r j)) →
  (∀ i, Fits (r i) k₀ x₀ d₀) →
  let inSpan := ∃ u v : Fin p, ∀ i, (r i).b = (r i).a * u + (r i).c * v
  ∀ d, (∃ k x, ∀ i, Fits (r i) k x d) ↔ d = d₀ ∨ inSpan
```

**Sketch.** Subtract the true rows and divide by the offset difference
when nonzero. Conversely absorb a column in the span by changing $k,x$.

## C. Universal cancellation and image sizes

```lean
def Cancels (r : Fin n → Row p) (w : Fin n → Fin p) : Prop :=
  (∀ k : Fin n → Fin p, (List.ofFn (fun i => w i * (r i).a * k i)).sum = 0) ∧
  (∀ x : Fin p, (List.ofFn (fun i => w i * (r i).c * x)).sum = 0)

def Residual (u : Fin n → Fin p) (S : List (Fin p)) (t : Fin p) : Prop :=
  ∃ d : Fin n → Fin p, Allowed S d ∧
    (List.ofFn (fun i => u i * d i)).sum = t

def UniversalSum : Prop :=
  ∀ (p n : Nat) [NeZero p], PrimeMod p →
  ∀ (r : Fin n → Row p) (S : List (Fin p)) (w : Fin n → Fin p),
  (∀ i, Good (r i)) → S.Nodup →
  (Cancels r w ↔ ∀ i, w i = 0) ∧
  (Cancels r w → ∀ t,
    Residual (fun i => w i * (r i).b) S t ↔
      t = 0 ∧ (n = 0 ∨ S ≠ []))
```

**Sketch.** The coordinate vectors force each $w_i A_i=0$. The zero map
has singleton image precisely when its domain is inhabited.

```lean
def ImageBound : Prop :=
  ∀ (p n : Nat) [NeZero p], PrimeMod p →
  ∀ (u : Fin n → Fin p) (S : List (Fin p)), S.Nodup →
  ∃ h, HasSize (Residual u S) h ∧ h ≤ min p (S.length ^ n)
```

**Sketch.** An image has at most the cardinality of both its domain and
its codomain.

These statements rule out a required enumeration of $q^n$ different
targets under universal cancellation. The inequality $q^n<p$ alone
neither guarantees multiple targets nor specifies a cost model.

```lean
def UniformListCount : Prop :=
  ∀ (p n L M : Nat) [NeZero p], PrimeMod p → 0 < n → 0 < L → 0 < M →
  ∀ (R : List (Fin p)) (total : Fin (p * M) → (Fin n → Fin L) → Fin p),
  R.Nodup →
  (∀ i t, HasSize (fun a => total a i = t) M) →
  HasSize (fun z : Fin (p * M) × (Fin n → Fin L) => total z.1 z.2 ∈ R)
    (L ^ n * R.length * M)
```

**Sketch.** For each index function, the accepted values have disjoint
fibres of size $M$. Sum over all $L^n$ index functions.

Here the sample space has $pM$ equally likely outcomes. Division by $pM$
gives expectation $L^n |R|/p$, with $|R|=1$ for one prescribed target.
The conditional work comparisons in THEORY.md require their own cost
assumptions.

## D. Single-row scope

```lean
def LocalTerm (b k d : Fin p) : Fin p := (1 + b) * k + b * d

def SingleRowP : Prop :=
  ∀ (p : Nat) [NeZero p], PrimeMod p →
  ∀ (b c k d x s : Fin p) (S : List (Fin p)),
  1 + b ≠ 0 → c ≠ 0 → S.Nodup → d ∈ S →
  s = (1 + b) * k + b * d + c * x →
  s - c * x = LocalTerm b k d ∧
  (LocalTerm b 1 0, LocalTerm b 0 1) = (1 + b, b)
```

**Sketch.** Invoke the given Theorem P in its single-row specialization.

```lean
def ScopeWitness : Prop :=
  let r : Row 7 := ⟨2, 1, 1, 0⟩
  let t : Row 7 := ⟨2, 1, 2, 0⟩
  let S : List (Fin 7) := [0, 1]
  (∀ x, ∃ k l d e, d ∈ S ∧ e ∈ S ∧ Fits r k x d ∧ Fits t l x e) ∧
  (∀ x, (∃ k d, d ∈ S ∧ Fits r k x d ∧ Fits t k x d) ↔ x = 0)

end BoundedOffsets
```

**Sketch.** Both rows have $b=1$. Free masks absorb every $x$ with zero
offsets, while subtraction under reuse forces $x=0$, witnessed by $k=d=0$.

The local coefficient statement gives no joint law, reuse hypothesis or
nonzero cancelling weights. The same two public rows above admit opposite
conclusions about determination depending on which unknowns are shared.
