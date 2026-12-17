module

public import Neo.Geometry.PathCost

/-!
# A length-optimal adaptive experiment

Read the affine part and two interaction coefficients. A zero pair
forces the third coefficient to be true. In this case omit that read.
All remaining queries are determined by the first seven bits.
-/

@[expose] public section

namespace Neo.Geometry.Parity.Four
open Finset Plan

def skipThird (r : First) := !(interactions r).1 && !(interactions r).2.1

def finish (r : First) : Study :=
  .ask (two r).1 (fun _ => .ask (two r).2 (fun _ => .stop))

def lastStage (r : First) : Study :=
  if skipThird r then finish r
  else .ask (pt true false false true) (fun _ => finish r)

/-- The placeholder false is never used to select a location. -/
def strategy : Study :=
  .ask (zero _) fun o =>
  .ask (axis 0) fun a =>
  .ask (axis 1) fun b =>
  .ask (axis 2) fun c =>
  .ask (axis 3) fun d =>
  .ask (pt true true false false) fun i =>
  .ask (pt true false true false) fun j =>
    lastStage (o,pt a b c d,i,j,false)

def finalBits (e : Table) := [(readTwo e (front e)).1,(readTwo e (front e)).2]

def suffix (e : Table) :=
  if skipThird (front e) then finalBits e else (near e).2.2 :: finalBits e

theorem strategy_record (e : Table) : strategy.record e =
    e (zero _) :: e (axis 0) :: e (axis 1) :: e (axis 2) :: e (axis 3) ::
    (near e).1 :: (near e).2.1 :: suffix e := by
  have axisEq : pt (e (axis 0)) (e (axis 1)) (e (axis 2)) (e (axis 3)) = e ∘ axis :=
    expand (e ∘ axis)
  simp only [strategy,record,axisEq]
  let r : First := (e (zero _),e ∘ axis,(near e).1,(near e).2.1,false)
  have same : skipThird r = skipThird (front e) := rfl
  have tail : (finish r).record e = finalBits e := rfl
  have eq : (lastStage r).record e = suffix e := by
    unfold lastStage suffix
    rw [same]
    split
    · exact tail
    · rw [record,tail]
      rfl
  rw [← eq]
  rfl

theorem forced : ∀ u v : Triple, valid (u,v) = true →
    (!u.1 && !u.2.1) = true → u.2.2 = true := by
  decide +kernel

theorem infer (e : Table) (good : Flat e) (early : skipThird (front e) = true) :
    (near e).2.2 = !(known (front e) (pt true false false true)) := by
  have h : valid (interactions (front e),far (removeAffine e)) = true := by
    rw [near_observed]
    exact ((classification e).mp good).2
  have eq := forced _ _ h early
  change ((near e).2.2 ^^ known (front e) (pt true false false true)) = true at eq
  have inverse : ∀ a b : Bool, (a ^^ b) = true → a = !b := by decide
  exact inverse _ _ eq

theorem strategy_identifies : Identifies strategy.record := by
  intro e f he hf same
  rw [strategy_record,strategy_record] at same
  simp only [List.cons.injEq] at same
  obtain ⟨o,a,b,c,d,i,j,last⟩ := same
  have axes : e ∘ axis = f ∘ axis := by
    funext k
    rcases point_cases k with rfl|rfl|rfl|rfl
    · exact a
    · exact b
    · exact c
    · exact d
  have common : known (front e) = known (front f) := by
    unfold known front
    rw [axes,o]
  have sameSkip : skipThird (front e) = skipThird (front f) := by
    simp only [skipThird,interactions,add3,common]
    change (!((near e).1 ^^ (near (known (front f))).1) &&
      !((near e).2.1 ^^ (near (known (front f))).2.1)) = _
    rw [i,j]
    rfl
  have recovered : (near e).2.2 = (near f).2.2 ∧ finalBits e = finalBits f := by
    rw [suffix,suffix,sameSkip] at last
    cases early : skipThird (front f) with
    | true =>
      have p := infer e he (sameSkip.trans early)
      rw [common] at p
      exact ⟨p.trans (infer f hf early).symm,by simpa [early] using last⟩
    | false => simpa only [early,Bool.false_eq_true,ite_false,List.cons.injEq] using last
  have first : front e = front f :=
    Prod.ext o (Prod.ext axes (Prod.ext i (Prod.ext j recovered.1)))
  have rest := recovered.2
  simp only [finalBits,List.cons.injEq] at rest
  exact ten_suffice e f he hf (Prod.ext first (Prod.ext rest.1 rest.2.1))

theorem strategy_length (e : Table) :
    (strategy.record e).length = if skipThird (front e) then 9 else 10 := by
  rw [strategy_record]
  cases h : skipThird (front e) <;> simp [suffix,finalBits,h]

theorem early_count :
    (pool.filter fun p => skipThird (front (encode p))).card = 128 := by
  let short (h : Shape) := valid h && (!h.1.1 && !h.1.2.1)
  have eq : (pool.filter fun p => skipThird (front (encode p))) = templates short := by
    ext p
    simp [skipThird,near_observed,pure_encode,near_quad,pool,templates,short]
  rw [eq,template_count]
  simp only [card_filter,Shape,Triple,Fintype.sum_prod_type,Fintype.sum_bool]
  decide +kernel

private theorem lengths_total {A : Type} (s : Finset A) (early : A → Bool)
    (size : s.card = 896) (short : (s.filter fun p => early p).card = 128) :
    (∑ p ∈ s, if early p then 9 else 10) = 8832 := by
  have split := card_filter_add_card_filter_not (s := s) (fun p => early p = true)
  rw [short,size] at split
  simp only [sum_ite,sum_const,nsmul_eq_mul,Nat.cast_id,short]
  omega

theorem strategy_total : strategy.lengths pool encode = 8832 := by
  simp only [lengths,strategy_length]
  exact lengths_total pool (fun p => skipThird (front (encode p))) population early_count

theorem optimal_stopping :
    Identifies strategy.record ∧ (∀ e, (strategy.record e).length ≤ 10) ∧
    strategy.lengths pool encode = 8832 ∧
    ∀ other : Study, Identifies other.record →
      strategy.lengths pool encode ≤ other.lengths pool encode := by
  refine ⟨strategy_identifies,fun e => ?_,strategy_total,fun t h => ?_⟩
  · rw [strategy_length]
    split <;> decide
  · rw [strategy_total]
    exact uniform_lower t h

end Neo.Geometry.Parity.Four
