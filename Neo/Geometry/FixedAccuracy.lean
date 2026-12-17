module

public import Neo.Geometry.Collisions

/-!
# Sharp identification accuracy with fixed queries

Under a uniform prior, the number of different answer records is the
number of tables that can be learned correctly. A single ordering of
the eleven locations gives optimal performance at every fixed budget.
-/

@[expose] public section

namespace Neo.Geometry.Parity.Four
open Finset

variable {X : Type} [Fintype X]

def wins (loc : X → Point) (guess : (X → Bool) → Table) :=
  (pool.filter fun p => guess (encode p ∘ loc) = encode p).card

theorem best_wins (loc : X → Point) :
    (∀ guess, wins loc guess ≤ (records loc).card) ∧
      ∃ guess, wins loc guess = (records loc).card := by
  constructor
  · intro guess
    apply card_le_card_of_injOn (fun p => encode p ∘ loc)
    · exact fun p hp => mem_image_of_mem _ (mem_filter.mp hp).1
    · intro p hp q hq eq
      apply encode_injective
      exact (mem_filter.mp hp).2.symm.trans ((congrArg guess eq).trans (mem_filter.mp hq).2)
  · classical
    have each (r : X → Bool) : ∃ t : Table,
        r ∈ records loc → ∃ p ∈ pool, encode p ∘ loc = r ∧ encode p = t := by
      by_cases h : r ∈ records loc
      · obtain ⟨p,hp,rfl⟩ := mem_image.mp h
        exact ⟨encode p,fun _ => ⟨p,hp,rfl,rfl⟩⟩
      · exact ⟨fun _ => false,fun yes => (h yes).elim⟩
    choose guess hg using each
    refine ⟨guess,?_⟩
    apply card_bij (fun p _ => encode p ∘ loc)
    · exact fun p hp => mem_image_of_mem _ (mem_filter.mp hp).1
    · intro p hp q hq eq
      apply encode_injective
      exact (mem_filter.mp hp).2.symm.trans ((congrArg guess eq).trans (mem_filter.mp hq).2)
    · intro r hr
      obtain ⟨p,hp,eq,ok⟩ := hg r hr
      exact ⟨p,mem_filter.mpr ⟨hp,by rw [eq,ok]⟩,eq⟩

/-- The first nine read the affine part and two complete pairs of opposite
edges. The last two read the remaining disjoint pair. -/
def site : ℕ → Point
  | 0 => zero _
  | 1 => axis 0
  | 2 => axis 1
  | 3 => axis 2
  | 4 => axis 3
  | 5 => pt true true false false
  | 6 => pt true false true false
  | 7 => pt false false true true
  | 8 => pt false true false true
  | 9 => pt true false false true
  | _ => pt false true true false

def sites (k : ℕ) (i : Fin k) := site i.val

theorem information {p q : Params} {k : ℕ} (n : 9 ≤ k)
    (eq : encode p ∘ sites k = encode q ∘ sites k) :
    p.1 = q.1 ∧ p.2.1 = q.2.1 ∧ (∀ i < k, quad p.2.2 (site i) = quad q.2.2 (site i)) := by
  have read (i : ℕ) (hi : i < k) : encode p (site i) = encode q (site i) := congrFun eq ⟨i,hi⟩
  have origin := read 0 (by omega)
  rw [site,at_origin,at_origin] at origin
  have seen (i : Fin 4) : encode p (axis i) = encode q (axis i) := by
    rcases point_cases i with rfl|rfl|rfl|rfl
    · exact read 1 (by omega)
    · exact read 2 (by omega)
    · exact read 3 (by omega)
    · exact read 4 (by omega)
  have linear : p.2.1 = q.2.1 := by
    funext i
    simpa only [at_axis,origin,Bool.xor_right_inj] using seen i
  refine ⟨origin,linear,fun i hi => ?_⟩
  have obs := read i hi
  simpa only [encode,twist,origin,linear,Bool.xor_left_inj] using obs

def representative (k : ℕ) (h : Shape) :=
  valid h && (h.1.2.2 || (decide (10 ≤ k) && !h.2.2.2))

theorem restore : ∀ h g : Shape, valid h = true → valid g = true →
    (h.1.2.2 || !h.2.2.2) = true → (g.1.2.2 || !g.2.2.2) = true →
    h.1.1 = g.1.1 → h.1.2.1 = g.1.2.1 → h.2.1 = g.2.1 → h.2.2.1 = g.2.2.1 →
    h.1.2.2 = g.1.2.2 → h = g := by
  intro h g hv gv hc gc a b d e c
  refine Prod.ext (Prod.ext a (Prod.ext b c)) (Prod.ext d (Prod.ext e ?_))
  have eq := hv.trans gv.symm
  rw [valid,valid,a,b,c,d,e,Bool.xor_right_inj] at eq
  rw [c] at hc
  cases bit : g.1.2.2 <;> simp [bit] at eq hc gc <;> simp [*]

theorem representative_inj (k : ℕ) (n : 9 ≤ k) :
    Set.InjOn (fun p => encode p ∘ sites k) ↑(templates (representative k)) := by
  intro p hp q hq eq
  obtain ⟨o,l,pure⟩ := information n eq
  have a := (mem_filter.mp hp).2
  have b := (mem_filter.mp hq).2
  simp only [representative,Bool.and_eq_true,Bool.or_eq_true,decide_eq_true_eq] at a b
  have h0 : (near (quad p.2.2)).1 = (near (quad q.2.2)).1 := pure 5 (by omega)
  have h1 : (near (quad p.2.2)).2.1 = (near (quad q.2.2)).2.1 := pure 6 (by omega)
  have h2 : (far (quad p.2.2)).1 = (far (quad q.2.2)).1 := pure 7 (by omega)
  have h3 : (far (quad p.2.2)).2.1 = (far (quad q.2.2)).2.1 := pure 8 (by omega)
  have last : (near (quad p.2.2)).2.2 = (near (quad q.2.2)).2.2 := by
    by_cases enough : 10 ≤ k
    · exact pure 9 enough
    · rw [near_quad,near_quad,a.2.resolve_right (fun t => enough t.1),
        b.2.resolve_right (fun t => enough t.1)]
  simp only [near_quad,far_quad] at h0 h1 h2 h3 last
  refine Prod.ext o (Prod.ext l (restore _ _ a.1 b.1 ?_ ?_ h0 h1 h2 h3 last))
  · rw [Bool.or_eq_true]
    exact a.2.imp_right And.right
  · rw [Bool.or_eq_true]
    exact b.2.imp_right And.right

theorem at_least (k : ℕ) (n : 9 ≤ k) :
    (templates (representative k)).card ≤ (records (sites k)).card := by
  apply card_le_card_of_injOn _ _ (representative_inj k n)
  intro p hp
  exact mem_image_of_mem _ (mem_filter.mpr ⟨mem_univ p,(Bool.and_eq_true _ _).mp
    (mem_filter.mp hp).2 |>.1⟩)

theorem template_sizes :
    (templates (representative 9)).card = 512 ∧ (templates (representative 10)).card = 704 := by
  simp only [template_count,card_filter,Shape,Triple,Fintype.sum_prod_type,Fintype.sum_bool]
  decide +kernel

theorem ten_fixed_exact : (records (sites 10)).card = 704 :=
  le_antisymm (ten_fixed_upper (by simp) _) (template_sizes.2 ▸ at_least 10 (by decide))

theorem nine_full : records (sites 9) = univ := by
  have lower := at_least 9 le_rfl
  rw [template_sizes.1] at lower
  apply eq_univ_of_card
  exact le_antisymm (card_le_univ _) (by simpa using lower)

theorem short_full (k : ℕ) (small : k ≤ 9) : records (sites k) = univ := by
  ext r
  simp only [mem_univ,iff_true]
  let more (i : Fin 9) := if h : i.val < k then r ⟨i.val,h⟩ else false
  have hm : more ∈ records (sites 9) := by rw [nine_full]; exact mem_univ _
  obtain ⟨p,hp,eq⟩ := mem_image.mp hm
  refine mem_image.mpr ⟨p,hp,?_⟩
  funext i
  have h := congrFun eq (⟨i.val,i.isLt.trans_le small⟩ : Fin 9)
  exact h.trans (dite_eq_left i.isLt)

theorem long_exact (k : ℕ) (big : 11 ≤ k) : (records (sites k)).card = 896 := by
  rw [records,← population]
  apply card_image_of_injOn
  intro p _ q _ eq
  obtain ⟨o,l,pure⟩ := information (by omega : 9 ≤ k) eq
  have same : (near (quad p.2.2),far (quad p.2.2)) =
      (near (quad q.2.2),far (quad q.2.2)) :=
    Prod.ext (Prod.ext (pure 5 (by omega)) (Prod.ext (pure 6 (by omega)) (pure 9 (by omega))))
      (Prod.ext (pure 7 (by omega)) (Prod.ext (pure 8 (by omega)) (pure 10 (by omega))))
  rw [near_quad,near_quad,far_quad,far_quad] at same
  exact Prod.ext o (Prod.ext l same)

def fixedScore (k : ℕ) : ℕ := if k ≤ 9 then 2^k else if k = 10 then 704 else 896

theorem fixed_curve (k : ℕ) :
    (∀ (loc : Fin k → Point) guess, wins loc guess ≤ fixedScore k) ∧
    ∃ guess, wins (sites k) guess = fixedScore k := by
  have eq : (records (sites k)).card = fixedScore k := by
    unfold fixedScore
    split
    · rename_i h
      rw [short_full _ h]
      simp
    · split
      · subst k
        exact ten_fixed_exact
      · exact long_exact k (by omega)
  refine ⟨fun loc guess => ((best_wins loc).1 guess).trans ?_,eq ▸ (best_wins (sites k)).2⟩
  unfold fixedScore
  split
  · simpa using card_le_univ (records loc)
  · split
    · apply ten_fixed_upper
      rw [Fintype.card_fin]
      omega
    · rw [← population]
      exact card_image_le

end Neo.Geometry.Parity.Four
