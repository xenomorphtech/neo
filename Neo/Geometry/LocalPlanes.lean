module

public import Neo.Geometry.PlaneCount
public import Neo.Geometry.PlaneEdit
public import Neo.Geometry.Nearest
public import Neo.Geometry.BinarySpaces

/-!
# Four erased inputs for a particular optimal table

For every optimum on four bits, exactly three of its closest changes
pass through any given pair of points. Double counting gives sixty
sets of four erasures which prevent this table from being identified.
-/

@[expose] public section

namespace Neo.Geometry.Parity.Four
open Finset Interactions

open scoped Classical in
noncomputable def alternatives (e : Table) := (subsets 4).filter fun p => Flat (toggle e p)

theorem in_alternatives (e : Table) (p : Finset Point) :
    p ∈ alternatives e ↔ p.card = 4 ∧ Flat (toggle e p) := by
  classical
  rw [alternatives,mem_filter,in_subsets]

theorem only_other (e g : Table) (he : Flat e) (hg : Flat g) (ne : e ≠ g)
    {p : Finset Point} (n : p.card = 4) (eq : ∀ x ∉ p, e x = g x) : toggle e p = g := by
  have sub : disagreements e g ⊆ p := fun x hx =>
    by_contra fun no => (mem_filter.mp hx).2 (eq x no)
  have low := minimum_distance e g he hg ne 4 (by simp [size,Word])
  have le : p.card ≤ (disagreements e g).card := by
    rw [n]
    exact Int.ofNat_le.mp low
  rw [← eq_of_subset_of_card_le sub le,toggle_diff]

theorem alternative_iff (e : Table) (he : Flat e) (p : Finset Point) (n : p.card = 4) :
    p ∈ alternatives e ↔ ∃ g, Flat g ∧ e ≠ g ∧ ∀ x ∉ p, e x = g x := by
  rw [in_alternatives]
  constructor
  · rintro ⟨_,hg⟩
    refine ⟨toggle e p,hg,?_,fun x hx => by simp [toggle,hx]⟩
    obtain ⟨x,hx⟩ := card_pos.mp (show 0 < p.card by omega)
    intro h
    have eq := congrFun h x
    simp [toggle,hx] at eq
  · rintro ⟨g,hg,ne,eq⟩
    exact ⟨n,by rwa [only_other _ _ he hg ne n eq]⟩

theorem phase_count (e : Table) (he : Flat e) (x y : Point) (ne : x ≠ y) :
    (univ.filter fun z => phase e x y z = false).card = 8 := by
  let a := plus x y
  have balanced := (flat_iff e).mp he a (mt (zero_sum x y).mp ne)
  have cnt : (univ.filter fun z => e z = e (plus a z)).card = 8 := by
    simp only [correct,hit,Function.comp_apply] at balanced
    rw [card_filter]
    have card : Fintype.card (Word (Fin 4)) = 16 := by simp [Word]
    rw [card] at balanced
    exact Nat.eq_of_mul_eq_mul_left (by decide : 0 < 2) balanced
  have step : ∀ b c d f : Bool, (b ^^ c ^^ d ^^ f) = false ↔
      (if c = d then f = b else f ≠ b) := by decide
  have corner_eq (z : Point) : corner x y z = plus a z := (plus_assoc x y z).symm
  simp only [phase,corner_eq,step]
  by_cases same : e x = e y
  · simpa only [ite_eq_left same] using cnt
  · simp only [ite_eq_right same]
    have parts := card_filter_add_card_filter_not
      (s := (univ : Finset Point)) (fun z => e z = e (plus a z))
    rw [cnt,card_univ,show Fintype.card Point = 16 by simp [Point,Word]] at parts
    exact Nat.add_left_cancel parts

def rectangle (x y z : Point) : Finset Point := {corner x y z,x,y,z}

theorem rectangle_size (e : Table) (x y z : Point) (h : Triangle e x y z) :
    (rectangle x y z).card = 4 := by
  obtain ⟨wx,wy,wz⟩ := fourth_distinct h
  simp [rectangle,card_insert_of_notMem,wx,wy,wz,h.1,h.2.1,h.2.2.1]

theorem rectangle_in (e : Table) (he : Flat e) (x y z : Point) (h : Triangle e x y z) :
    rectangle x y z ∈ alternatives e := by
  apply (alternative_iff e he _ (rectangle_size _ _ _ _ h)).mpr
  refine ⟨neighbor e x y z,flat_neighbor e he h,neighbor_ne _ _ _ _ h,?_⟩
  intro a ha
  simp only [rectangle,mem_insert,mem_singleton,not_or] at ha
  rw [neighbor,flip_away ha.1,tripleInput,Plan.pairedInput,flip_away ha.2.2.2,
    flip_away ha.2.2.1,flip_away ha.2.1]

theorem in_rectangle (e : Table) (he : Flat e) (p : Finset Point) (hp : p ∈ alternatives e)
    {x y z : Point} (hx : x ∈ p) (hy : y ∈ p) (hz : z ∈ p)
    (xy : x ≠ y) (xz : x ≠ z) (yz : y ≠ z) : Triangle e x y z ∧ rectangle x y z = p := by
  obtain ⟨n,hg⟩ := (in_alternatives _ _).mp hp
  obtain ⟨closed,t,b,f⟩ := (nearest_iff _ _ he (by rw [n]; simp [size,Word])).mp hg
  have hw : corner x y z ∈ p := by rw [corner,← plus_assoc]; exact closed.2 _ hx _ hy _ hz
  have tri : Triangle e x y z := by
    refine ⟨xy,xz,yz,?_⟩
    rw [phase,f _ hx,f _ hy,f _ hz,f _ hw,label_swap t (corner x y z),corner,label_plus,
      label_plus,label_swap x t,label_swap y t,label_swap z t]
    simp [Bool.xor_comm,Bool.xor_left_comm]
  refine ⟨tri,eq_of_subset_of_card_le ?_ (n.trans (rectangle_size _ _ _ _ tri).symm).le⟩
  simp [rectangle,insert_subset_iff,hw,hx,hy,hz]

theorem through_pair (e : Table) (he : Flat e) (x y : Point) (xy : x ≠ y) :
    ((alternatives e).filter fun p => ({x,y} : Finset Point) ⊆ p).card = 3 := by
  let pair : Finset Point := {x,y}
  let same := univ.filter fun z => phase e x y z = false
  let members := (alternatives e).filter fun p => pair ⊆ p
  have two : pair.card = 2 := by simp [pair,xy]
  have inside : pair ⊆ same := by
    have wx : corner x y x = y := (corner_cycle x y x).trans ((corner_first y x x).mpr rfl)
    have wy : corner x y y = x := (corner_first x y y).mpr rfl
    simp [pair,insert_subset_iff,same,phase,wx,wy,Bool.xor_comm,Bool.xor_left_comm]
  have six : (same \ pair).card = 6 := by
    rw [card_sdiff_of_subset inside,two]
    unfold same
    rw [phase_count e he x y xy]
  have tri (z) (hz : z ∈ same \ pair) : Triangle e x y z := by
    have out := (mem_sdiff.mp hz).2
    simp only [pair,mem_insert,mem_singleton,not_or] at out
    exact ⟨xy,(Ne.symm out.1),(Ne.symm out.2),(mem_filter.mp (mem_sdiff.mp hz).1).2⟩
  have map : Set.MapsTo (rectangle x y) ↑(same \ pair) ↑members := by
    intro z hz
    refine mem_filter.mpr ⟨rectangle_in _ he _ _ _ (tri z hz),?_⟩
    simp [rectangle,pair,insert_subset_iff]
  have fiber (p : Finset Point) (hp : p ∈ members) :
      ((same \ pair).filter fun z => rectangle x y z = p).card = 2 := by
    obtain ⟨ok,sub⟩ := mem_filter.mp hp
    have eq : ((same \ pair).filter fun z => rectangle x y z = p) = p \ pair := by
      ext z
      constructor
      · intro h
        obtain ⟨hz,rfl⟩ := mem_filter.mp h
        exact mem_sdiff.mpr ⟨by simp [rectangle],(mem_sdiff.mp hz).2⟩
      · intro h
        obtain ⟨hz,out⟩ := mem_sdiff.mp h
        have out' := out
        simp only [pair,mem_insert,mem_singleton,not_or] at out'
        obtain ⟨t,eq⟩ := in_rectangle e he p ok (sub (show x ∈ pair by simp [pair]))
          (sub (show y ∈ pair by simp [pair])) hz xy (Ne.symm out'.1) (Ne.symm out'.2)
        exact mem_filter.mpr ⟨mem_sdiff.mpr ⟨mem_filter.mpr ⟨mem_univ _,t.2.2.2⟩,out⟩,eq⟩
    rw [eq,card_sdiff_of_subset sub,two,((in_alternatives _ _).mp ok).1]
  have answer := card_eq_sum_card_fiberwise map
  rw [six,sum_const_nat fiber] at answer
  change members.card = 3
  omega

theorem sixty (e : Table) (he : Flat e) : (alternatives e).card = 60 := by
  have byPair (s : Finset Point) (hs : s ∈ subsets 2) :
      ((alternatives e).filter fun p => s ⊆ p).card = 3 := by
    obtain ⟨x,y,ne,rfl⟩ := card_eq_two.mp ((in_subsets _ _).mp hs)
    exact through_pair e he x y ne
  have byTable (p : Finset Point) (hp : p ∈ alternatives e) :
      ((subsets 2).filter fun s => s ⊆ p).card = 6 := by
    have eq : ((subsets 2).filter fun s => s ⊆ p) = p.powersetCard 2 := by
      ext s
      rw [mem_filter,in_subsets,mem_powersetCard,and_comm]
    rw [eq,card_powersetCard,((in_alternatives _ _).mp hp).1]
    decide
  have total := incidences _ _ _ _ byPair byTable
  rw [count_subsets,show Nat.choose 16 2 = 120 by decide] at total
  omega

end Neo.Geometry.Parity.Four
