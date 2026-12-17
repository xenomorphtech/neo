module

public import Neo.Geometry.Interpolation

/-!
# Learning an optimal table under a promise

The first eight queries are fixed. Their answers select the final two
locations. Any procedure recording nine bits has a collision. If every
query must be fixed before seeing labels, exactly eleven are necessary.
-/

@[expose] public section

namespace Neo.Geometry.Parity.Four
open Finset

def Identifies {Y : Type} (record : Table → Y) : Prop :=
  ∀ e f, Flat e → Flat f → record e = record f → e = f

theorem record_bound {Y : Type} [Fintype Y] (record : Table → Y) (ok : Identifies record) :
    896 ≤ Fintype.card Y := by
  classical
  have inj : Function.Injective (fun e : {e : Table // Flat e} => record e.val) :=
    fun a b h => Subtype.ext (ok a.val b.val a.property b.property h)
  simpa only [optimal_count] using Fintype.card_le_of_injective _ inj

theorem ten_necessary {Y : Type} [Fintype Y] (record : Table → Y) (ok : Identifies record)
    (k : ℕ) (bits : Fintype.card Y ≤ 2 ^ k) : 10 ≤ k := by
  by_contra! few
  have le := ((record_bound record ok).trans bits).trans
    (Nat.pow_le_pow_right (by decide) (show k ≤ 9 by omega))
  contradiction

abbrev First := Bool × Point × Triple

def front (e : Table) : First := (e (zero _),e ∘ axis,near e)

def known (r : First) : Table :=
  fun x => r.1 ^^ label (fun i => r.2.1 i ^^ r.1) x

def interactions (r : First) := add3 r.2.2 (near (known r))

theorem near_observed (e : Table) : interactions (front e) = near (removeAffine e) := rfl

/-- Skip the opposite edge corresponding to the first nonzero coefficient. -/
def pick {Y : Type} (u : Triple) (a b c : Y) : Y × Y :=
  if u.1 then (b,c) else if u.2.1 then (a,c) else (a,b)

def two (r : First) : Point × Point :=
  pick (interactions r) (pt false false true true) (pt false true false true) (pt false true true false)

def readTwo (e : Table) (r : First) : Bool × Bool := (e (two r).1,e (two r).2)

def adaptive (e : Table) : First × Bool × Bool := (front e,readTwo e (front e))

theorem ten_bits : Fintype.card (First × Bool × Bool) = 2 ^ 10 := by
  simp [First,Triple,Point,Word]

def projection (u v : Triple) : Bool × Bool := pick u v.1 v.2.1 v.2.2

theorem missing_value : ∀ u v w : Triple, valid (u,v) = true → valid (u,w) = true →
    projection u v = projection u w → v = w := by
  decide +kernel

theorem observed_projection (e : Table) :
    projection (interactions (front e)) (far (removeAffine e)) =
      ((readTwo e (front e)).1 ^^ (readTwo (known (front e)) (front e)).1,
       (readTwo e (front e)).2 ^^ (readTwo (known (front e)) (front e)).2) := by
  unfold projection far readTwo two pick
  split
  · rfl
  · split <;> rfl

theorem ten_suffice : Identifies adaptive := by
  intro e f he hf same
  have r : front e = front f := congrArg Prod.fst same
  have s : readTwo e (front e) = readTwo f (front f) := congrArg Prod.snd same
  have seen : projection (interactions (front e)) (far (removeAffine e)) =
      projection (interactions (front f)) (far (removeAffine f)) := by
    rw [observed_projection,observed_projection,s,r]
  rw [near_observed,near_observed] at seen
  have a := (near_observed e).symm.trans ((congrArg interactions r).trans (near_observed f))
  rw [← a] at seen
  have ge : valid (near (removeAffine e),far (removeAffine e)) = true :=
    ((classification e).mp he).2
  have gf : valid (near (removeAffine f),far (removeAffine f)) = true :=
    ((classification f).mp hf).2
  rw [← a] at gf
  have b := missing_value _ _ _ ge gf seen
  have o : e (zero _) = f (zero _) := congrArg Prod.fst r
  have t : e ∘ axis = f ∘ axis := congrArg (fun r : First => r.2.1) r
  have l : linearPart e = linearPart f := by
    funext i
    exact congrArg₂ Bool.xor (congrFun t i) o
  have eq : decode e = decode f := by rw [decode,decode,o,l,a,b]
  exact (recover _ (flat_checks _ he)).symm.trans
    ((congrArg encode eq).trans (recover _ (flat_checks _ hf)))

/-- Any fixed list of locations that distinguishes optima also
distinguishes *every* quadratic polynomial, even one that is not optimal. -/
theorem fixed_injective {X : Type} (locations : X → Point)
    (ok : Identifies (fun e => e ∘ locations)) :
    Function.Injective (fun p : Params => encode p ∘ locations) := by
  intro p q agree
  have check := checks_diff _ _ (encode_checks p) (encode_checks q)
  obtain ⟨d,eq⟩ := (checks_iff _).mp check
  obtain ⟨e,f,he,hf,sub⟩ := as_difference d
  have all := sub.trans eq
  have same : e ∘ locations = f ∘ locations := by
    funext i
    have h := congrFun all (locations i)
    have localEq : encode p (locations i) = encode q (locations i) := congrFun agree i
    simpa [diff,localEq] using h
  have ef := ok e f he hf same
  apply encode_injective
  funext x
  have h := congrFun all x
  simpa [diff,ef] using h.symm

theorem eleven_necessary {X : Type} [Fintype X] (locations : X → Point)
    (ok : Identifies (fun e => e ∘ locations)) : 11 ≤ Fintype.card X := by
  classical
  have le := Fintype.card_le_of_injective _ (fixed_injective locations ok)
  have size : Fintype.card Params = 2 ^ 11 := by simp [Params,Point,Word,Shape,Triple]
  rw [size,Fintype.card_fun,Fintype.card_bool] at le
  exact (Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp le

theorem eleven_suffice : Identifies low :=
  fun _ _ he hf => low_injective _ _ (flat_checks _ he) (flat_checks _ hf)

end Neo.Geometry.Parity.Four
