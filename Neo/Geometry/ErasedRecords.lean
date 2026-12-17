module

public import Neo.Geometry.LocalPlanes
public import Neo.Geometry.FixedAccuracy

/-!
# Exact identification with four random erasures

Count the original tables admitting a second explanation, first with
the original fixed, then with the erased positions fixed. Turn these
counts into the best number of correct identifications for a uniform
prior on the tables and independent uniform erasure positions.
-/

@[expose] public section

namespace Neo.Geometry.Parity.Four
open Finset

noncomputable def doubles (p : Finset Point) :=
  pool.filter fun t => p ∈ alternatives (encode t)

theorem double_total : (∑ p ∈ subsets 4, (doubles p).card) = 896 * 60 := by
  classical
  have sub (t : Params) : alternatives (encode t) ⊆ subsets 4 := filter_subset _ _
  unfold doubles
  simp only [card_filter]
  rw [sum_comm]
  have each (t : Params) (ht : t ∈ pool) :
      (∑ p ∈ subsets 4, if p ∈ alternatives (encode t) then 1 else 0 : ℕ) = 60 := by
    rw [← card_filter,filter_mem_eq_inter,inter_eq_right.mpr (sub t)]
    exact sixty _ ((in_pool _).mp ht)
  rw [sum_const_nat each,population]

theorem double_lower (p : Finset Point) : (if p ∈ planes then 384 else 0) ≤ (doubles p).card := by
  split
  · rename_i h
    have plane := (in_planes _).mp h
    let r : Table := fun x => decide (x ∈ p)
    have supp : support r = p := by ext x; simp [support,r]
    have checked : Checks r := by
      rw [checks_support,supp]
      exact ⟨by rw [plane.1]; decide,plane.2⟩
    obtain ⟨q,hq⟩ := (checks_iff _).mp checked
    refine (partnered_lower q.2.2).trans (card_le_card ?_)
    intro t ht
    obtain ⟨ht,v⟩ := (in_partnered _ _).mp ht
    have eq : toggle (encode t) p = encode (shift t q) := by
      rw [encode_shift,hq]
      funext x
      by_cases hx : x ∈ p <;> simp [toggle,diff,r,hx]
    rw [doubles,mem_filter,in_alternatives,eq,flat_encode]
    exact ⟨ht,plane.1,v⟩
  · exact Nat.zero_le _

theorem double_count (p : Finset Point) (n : p.card = 4) :
    (doubles p).card = if p ∈ planes then 384 else 0 := by
  have eq : (∑ q ∈ subsets 4, if q ∈ planes then 384 else 0) =
      ∑ q ∈ subsets 4, (doubles q).card := by
    rw [double_total,← sum_filter,filter_mem_eq_inter,inter_eq_right.mpr
      (show planes ⊆ subsets 4 from filter_subset _ _),sum_const,plane_count]
    decide
  exact ((sum_eq_sum_iff_of_le (fun q _ => double_lower q)).mp eq p ((in_subsets _ _).mpr n)).symm

def visible (p : Finset Point) (x : ↥(pᶜ)) : Point := x.val

theorem double_record (p : Finset Point) (n : p.card = 4) (t u : Params)
    (ht : t ∈ pool) (hu : u ∈ pool) (ne : t ≠ u)
    (eq : encode t ∘ visible p = encode u ∘ visible p) :
    t ∈ doubles p ∧ toggle (encode t) p = encode u := by
  have hg := (in_pool _).mp hu
  have other := only_other _ _ ((in_pool _).mp ht) hg (encode_injective.ne ne) n
    (fun x hx => congrFun eq ⟨x,mem_compl.mpr hx⟩)
  exact ⟨mem_filter.mpr ⟨ht,(in_alternatives _ _).mpr ⟨n,other.symm ▸ hg⟩⟩,other⟩

theorem record_partner (p : Finset Point) (n : p.card = 4) (t : Params) (h : t ∈ doubles p) :
    ∃ u ∈ pool, t ≠ u ∧ encode t ∘ visible p = encode u ∘ visible p := by
  obtain ⟨ht,alt⟩ := mem_filter.mp h
  obtain ⟨g,hg,ne,same⟩ := (alternative_iff _ ((in_pool _).mp ht) _ n).mp alt
  have eq := recover _ (flat_checks _ hg)
  refine ⟨decode g,(in_pool _).mpr (by rwa [eq]),fun e => ne ((congrArg encode e).trans eq),?_⟩
  rw [eq]
  funext x
  exact same _ (mem_compl.mp x.property)

theorem class_count (p : Finset Point) (n : p.card = 4) (r : ↥(pᶜ) → Bool)
    (hr : r ∈ records (visible p)) :
    2 + ((doubles p).filter fun t => encode t ∘ visible p = r).card =
      2 * (pool.filter fun t => encode t ∘ visible p = r).card := by
  obtain ⟨t,ht,rfl⟩ := mem_image.mp hr
  let same (u : Params) := encode u ∘ visible p = encode t ∘ visible p
  change 2 + ((doubles p).filter same).card = 2 * (pool.filter same).card
  by_cases case : t ∈ doubles p
  · obtain ⟨u,hu,ne,s⟩ := record_partner p n _ case
    have hit := (double_record p n t u ht hu ne s).2
    have other := (double_record p n u t hu ht ne.symm s.symm).1
    have eq : pool.filter same = {t,u} := by
      ext v
      rw [mem_filter,mem_insert,mem_singleton]
      constructor
      · rintro ⟨hv,h⟩
        by_cases tv : t = v
        · exact Or.inl tv.symm
        exact Or.inr (encode_injective ((double_record _ n t v ht hv tv h.symm).2.symm.trans hit))
      · rintro (rfl|rfl)
        · exact ⟨ht,rfl⟩
        · exact ⟨hu,s.symm⟩
    have eq' : (doubles p).filter same = {t,u} := by
      refine Subset.antisymm (eq ▸ filter_subset_filter same (show doubles p ⊆ pool
        from filter_subset _ _)) ?_
      simp [insert_subset_iff,case,other,same,s]
    rw [eq,eq']
    simp [ne]
  · have eq : pool.filter same = {t} := by
      ext v
      rw [mem_filter,mem_singleton]
      constructor
      · rintro ⟨hv,h⟩
        exact by_contra fun ne => case (double_record _ n t v ht hv (Ne.symm ne) h.symm).1
      · rintro rfl
        exact ⟨ht,rfl⟩
    have eq' : (doubles p).filter same = ∅ := by
      apply eq_empty_iff_forall_notMem.mpr
      intro v hv
      have sub : doubles p ⊆ pool := filter_subset _ _
      have h := filter_subset_filter same sub hv
      rw [eq,mem_singleton] at h
      exact case (h ▸ (mem_filter.mp hv).1)
    rw [eq,eq',card_singleton,card_empty]

theorem record_count (p : Finset Point) (n : p.card = 4) :
    (records (visible p)).card = if p ∈ planes then 704 else 896 := by
  let f : Params → (↥(pᶜ) → Bool) := fun t => encode t ∘ visible p
  have map : Set.MapsTo f ↑(doubles p) ↑(records (visible p)) :=
    fun _ h => mem_image_of_mem _ (mem_filter.mp h).1
  have total := sum_congr (s₁ := records (visible p)) rfl (class_count p n)
  rw [sum_add_distrib,sum_const,nsmul_eq_mul,Nat.cast_id,← card_eq_sum_card_fiberwise map,
    ← mul_sum,records,← card_eq_sum_card_image,population,double_count p n] at total
  rw [records]
  by_cases h : p ∈ planes <;> simp only [h,ite_true,ite_false] at total ⊢ <;> omega

private theorem two_scores {X : Type} [DecidableEq X] (s t : Finset X) (sub : t ⊆ s)
    (n : s.card = 1820) (m : t.card = 140) :
    (∑ p ∈ s, if p ∈ t then 704 else 896 : ℕ) = 1603840 := by
  rw [← sum_filter_add_sum_filter_not _ (fun p => p ∈ t)]
  have size := card_filter_add_card_filter_not (s := s) (fun p => p ∈ t)
  rw [filter_mem_eq_inter,inter_eq_right.mpr sub,m,n] at size
  have other : (s.filter fun p => p ∉ t).card = 1680 := by omega
  have a (p) (hp : p ∈ s.filter (fun p => p ∈ t)) :
      (if p ∈ t then 704 else 896 : ℕ) = 704 := ite_eq_left (mem_filter.mp hp).2
  have b (p) (hp : p ∈ s.filter (fun p => p ∉ t)) :
      (if p ∈ t then 704 else 896 : ℕ) = 896 := ite_eq_right (mem_filter.mp hp).2
  rw [sum_const_nat a,sum_const_nat b,other,filter_mem_eq_inter,inter_eq_right.mpr sub,m]

theorem records_total : (∑ p ∈ subsets 4, (records (visible p)).card) = 1603840 := by
  have n : (subsets 4).card = 1820 := by rw [count_subsets]; decide
  exact (sum_congr (s₁ := subsets 4) rfl
    (fun p hp => record_count p ((in_subsets _ _).mp hp))).trans
      (two_scores _ _ (filter_subset _ _) n plane_count)

abbrev ErasureDecoder := (p : Finset Point) → (↥(pᶜ) → Bool) → Table

def erasureWins (guess : ErasureDecoder) :=
  ∑ p ∈ subsets 4, wins (visible p) (guess p)

theorem random_erasure_score :
    (∀ guess, 182 * erasureWins guess ≤ 179 * (subsets 4).card * pool.card) ∧
    ∃ guess, 182 * erasureWins guess = 179 * (subsets 4).card * pool.card := by
  have target : 179 * (subsets 4).card * pool.card =
      182 * (∑ p ∈ subsets 4, (records (visible p)).card) := by
    rw [records_total,population,count_subsets]
    decide
  rw [target]
  constructor
  · intro guess
    exact Nat.mul_le_mul_left _ (sum_le_sum fun p _ => (best_wins (visible p)).1 (guess p))
  · choose guess h using fun p => (best_wins (visible p)).2
    exact ⟨guess,congrArg _ (sum_congr rfl (fun p _ => h p))⟩

end Neo.Geometry.Parity.Four
