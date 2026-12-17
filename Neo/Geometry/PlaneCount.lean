module

public import Neo.Geometry.FixedSets

/-!
# Counting the successful fixed sets without enumerating tables

Each triple extends to one affine plane. Each plane occurs in twelve
five-sets and each five-set contains at most one plane.
-/

@[expose] public section

namespace Neo.Geometry.Parity.Four
open Finset

def subsets (n : ℕ) : Finset (Finset Point) := univ.powersetCard n

def planes := (subsets 4).filter fun p => pointSum p = zero _

def dependentFive := (subsets 5).filter fun s => ∃ p ∈ planes, p ⊆ s

theorem in_subsets (s : Finset Point) (n : ℕ) : s ∈ subsets n ↔ s.card = n := by
  simp [subsets]

theorem count_subsets (n : ℕ) : (subsets n).card = Nat.choose 16 n := by
  simp [subsets,card_powersetCard,Point,Word]

theorem in_planes (p : Finset Point) : p ∈ planes ↔ Plane p := by
  rw [planes,mem_filter,in_subsets,Plane]

theorem in_dependent (s : Finset Point) :
    s ∈ dependentFive ↔ s.card = 5 ∧ ∃ p ⊆ s, Plane p := by
  simp only [dependentFive,mem_filter,in_subsets,in_planes]
  exact and_congr_right fun _ => exists_congr fun _ => and_comm

theorem zero_sum (x y : Point) : plus x y = zero _ ↔ x = y := by
  simp [funext_iff,plus,zero]

theorem fourth_outside (s : Finset Point) (size : s.card = 3) : pointSum s ∉ s := by
  intro h
  have small : (s.erase (pointSum s)).card = 2 := by rw [card_erase_of_mem h,size]
  have eq := sum_insert (pointSum s) (s.erase (pointSum s)) (notMem_erase _ _)
  rw [insert_erase h] at eq
  apply no_pair _ small
  funext i
  have hi := congrFun eq i
  simp only [plus,zero] at hi ⊢
  cases h1 : pointSum s i <;> cases h2 : pointSum (s.erase (pointSum s)) i <;>
    simp [h1,h2] at hi ⊢

theorem plane_extension (s : Finset Point) (size : s.card = 3) :
    ∃! p, Plane p ∧ s ⊆ p := by
  have no := fourth_outside s size
  refine ⟨insert (pointSum s) s,⟨⟨by rw [card_insert_of_notMem no,size],
    by rw [sum_insert _ _ no,zero_sum]⟩,subset_insert _ _⟩,?_⟩
  rintro p ⟨⟨n,eq⟩,sub⟩
  obtain ⟨x,hx,rfl⟩ := exists_eq_insert_iff.mpr ⟨sub,by omega⟩
  rw [sum_insert _ _ hx,zero_sum] at eq
  rw [eq]

theorem unique_plane (s : Finset Point) (small : s.card ≤ 5)
    (p q : Finset Point) (hp : Plane p) (hq : Plane q) (ps : p ⊆ s) (qs : q ⊆ s) : p = q := by
  have le := card_le_card (union_subset ps qs)
  have eq := card_union_add_card_inter p q
  have l := hp.1
  have r := hq.1
  obtain ⟨t,sub,n⟩ := le_card_iff_exists_subset_card.mp (show 3 ≤ (p ∩ q).card by omega)
  exact (plane_extension t n).unique ⟨hp,sub.trans inter_subset_left⟩
    ⟨hq,sub.trans inter_subset_right⟩

theorem incidences (a b : Finset (Finset Point)) (m n : ℕ)
    (left : ∀ x ∈ a, (b.filter fun y => x ⊆ y).card = m)
    (right : ∀ y ∈ b, (a.filter fun x => x ⊆ y).card = n) :
    a.card * m = b.card * n := by
  rw [← sum_const_nat left,← sum_const_nat right]
  simp only [card_filter]
  rw [sum_comm]

theorem plane_count : planes.card = 140 := by
  have byThree (s : Finset Point) (h : s ∈ subsets 3) :
      (planes.filter fun p => s ⊆ p).card = 1 := by
    simp only [card_eq_one_iff_existsUnique,mem_filter,in_planes]
    exact plane_extension _ ((in_subsets _ _).mp h)
  have byPlane (p : Finset Point) (h : p ∈ planes) :
      ((subsets 3).filter fun t => t ⊆ p).card = 4 := by
    have eq : ((subsets 3).filter fun t => t ⊆ p) = p.powersetCard 3 := by
      ext t
      rw [mem_filter,in_subsets,mem_powersetCard,and_comm]
    rw [eq,card_powersetCard,((in_planes p).mp h).1]
    decide
  have eq := incidences _ _ _ _ byThree byPlane
  rw [count_subsets,show Nat.choose 16 3 = 560 by decide] at eq
  omega

theorem dependent_count : dependentFive.card = 1680 := by
  have byPlane (p : Finset Point) (h : p ∈ planes) :
      (dependentFive.filter fun s => p ⊆ s).card = 12 := by
    have hp := (in_planes p).mp h
    have card : pᶜ.card = 12 := by simp [card_compl,hp.1,Point,Word]
    rw [← card,eq_comm]
    apply card_bij (fun x _ => insert x p)
    · intro x hx
      rw [mem_filter,in_dependent]
      exact ⟨⟨by rw [card_insert_of_notMem (mem_compl.mp hx),hp.1],
        p,subset_insert _ _,hp⟩,subset_insert _ _⟩
    · intro x hx y _ eq
      have mem : x ∈ insert y p := eq ▸ mem_insert_self x p
      exact (mem_insert.mp mem).resolve_right (mem_compl.mp hx)
    · intro s hs
      obtain ⟨five,sub⟩ := mem_filter.mp hs
      obtain ⟨x,hx,eq⟩ := exists_eq_insert_iff.mpr
        ⟨sub,by rw [hp.1,((in_dependent _).mp five).1]⟩
      exact ⟨x,mem_compl.mpr hx,eq⟩
  have byFive (s : Finset Point) (h : s ∈ dependentFive) :
      (planes.filter fun p => p ⊆ s).card = 1 := by
    obtain ⟨n,p,ps,hp⟩ := (in_dependent s).mp h
    simp only [card_eq_one_iff_existsUnique,mem_filter,in_planes]
    exact ⟨p,⟨hp,ps⟩,fun q hq => unique_plane s n.le q p hq.1 hp hq.2 ps⟩
  have eq := incidences _ _ _ _ byPlane byFive
  rw [plane_count] at eq
  omega

open scoped Classical in
theorem determining_count : ((subsets 11).filter Determines).card = 2688 := by
  have rejected : ((subsets 11).filter fun s => ¬Determines s).card = 1680 := by
    rw [← dependent_count]
    refine card_bij' (fun s _ => sᶜ) (fun t _ => tᶜ) ?_ ?_ ?_ ?_
    · intro s hs
      obtain ⟨n,bad⟩ := mem_filter.mp hs
      rw [in_subsets] at n
      rw [eleven_iff _ n,not_not] at bad
      exact (in_dependent _).mpr ⟨by simp [card_compl,n,Point,Word],bad⟩
    · intro t ht
      obtain ⟨n,bad⟩ := (in_dependent _).mp ht
      have le : tᶜ.card = 11 := by simp [card_compl,n,Point,Word]
      rw [mem_filter,in_subsets,eleven_iff _ le,compl_compl,not_not]
      exact ⟨le,bad⟩
    · intro s _
      exact compl_compl _
    · intro t _
      exact compl_compl _
  have total := card_filter_add_card_filter_not (s := subsets 11) Determines
  rw [rejected,count_subsets,show Nat.choose 16 11 = 4368 by decide] at total
  exact Nat.add_right_cancel (total.trans (show 4368 = 2688 + 1680 by rfl))

end Neo.Geometry.Parity.Four
