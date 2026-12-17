module

public import Neo.Geometry.Faces

/-!
# Classification and count of the four-bit optima

The five checks are equivalent to the existence of a quadratic polynomial.
Among these polynomials exactly 896 give optimal one-bit summaries.
-/

@[expose] public section

namespace Neo.Geometry.Parity.Four

def linearPart (e : Table) : Point := fun i => e (axis i) ^^ e (zero _)

def removeAffine (e : Table) : Table := twist (e (zero _)) (linearPart e) e

def decode (e : Table) : Params :=
  (e (zero _),linearPart e,near (removeAffine e),far (removeAffine e))

theorem at_origin (p : Params) : encode p (zero _) = p.1 := by
  simp [encode,twist,quad,label_swap _ (zero _),label_zero,zero]

theorem at_axis (p : Params) (i : Fin 4) :
    encode p (axis i) = (p.1 ^^ p.2.1 i) := by
  have linear : label p.2.1 (axis i) = p.2.1 i := (label_swap _ _).trans (axis_label _ _)
  have pure : quad p.2.2 (axis i) = false := by
    rcases point_cases i with rfl|rfl|rfl|rfl <;>
      simp [quad,axis,Interactions.flip,zero]
  simp [encode,twist,linear,pure]

theorem linear_encode (p : Params) : linearPart (encode p) = p.2.1 := by
  funext i
  rw [linearPart,at_origin,at_axis]
  cases p.1 <;> cases p.2.1 i <;> decide

theorem pure_encode (p : Params) : removeAffine (encode p) = quad p.2.2 := by
  rw [removeAffine,linear_encode,at_origin,encode,twice]

theorem near_quad (h : Shape) : near (quad h) = h.1 := by simp [near,quad,pt]

theorem far_quad (h : Shape) : far (quad h) = h.2 := by simp [far,quad,pt]

theorem decode_encode (p : Params) : decode (encode p) = p := by
  simp [decode,at_origin,linear_encode,pure_encode,near_quad,far_quad]

theorem encode_injective : Function.Injective encode :=
  Function.LeftInverse.injective decode_encode

theorem decode_low (e f : Table) (same : low e = low f) : decode e = decode f := by
  simp only [low,near,far,Prod.mk.injEq,funext_iff,Function.comp_apply] at same
  obtain ⟨o,t,⟨h01,h02,h03⟩,h23,h13,h12⟩ := same
  have linear : linearPart e = linearPart f := by funext i; simp [linearPart,t,o]
  simp [decode,near,far,removeAffine,twist,o,linear,h01,h02,h03,h23,h13,h12]

theorem low_encode_injective : Function.Injective (low ∘ encode) := by
  intro p q h
  simpa only [decode_encode] using decode_low (encode p) (encode q) h

/-- Every possible record on the eleven designated inputs has one quadratic completion. -/
theorem interpolate (e : Table) : low (encode (decode e)) = low e := by
  obtain ⟨p,hp⟩ := (Fintype.bijective_iff_injective_and_card _).mpr
    ⟨low_encode_injective,rfl⟩ |>.2 (low e)
  have eq := decode_low (encode p) e hp
  rw [decode_encode] at eq
  rw [← eq]
  exact hp

theorem recover (e : Table) (h : Checks e) : encode (decode e) = e :=
  low_injective _ _ (encode_checks _) h (interpolate _)

theorem checks_iff (e : Table) : Checks e ↔ ∃ p, encode p = e :=
  ⟨fun h => ⟨decode e,recover e h⟩,by rintro ⟨p,rfl⟩; exact encode_checks _⟩

theorem classification (e : Table) :
    Flat e ↔ Checks e ∧ valid (decode e).2.2 = true := by
  constructor
  · intro he
    have check := flat_checks e he
    exact ⟨check,(flat_encode _).mp (by rwa [recover e check])⟩
  · rintro ⟨check,good⟩
    exact (recover e check) ▸ (flat_encode _).mpr good

abbrev Good := Bool × Point × {h : Shape // valid h = true}

def correspondence : Good ≃ {e : Table // Flat e} where
  toFun p := ⟨encode (p.1,p.2.1,p.2.2.val),(flat_encode _).mpr p.2.2.property⟩
  invFun e :=
    ((decode e.val).1,(decode e.val).2.1,⟨(decode e.val).2.2,((classification _).mp e.property).2⟩)
  left_inv p := by simp [decode_encode]
  right_inv e := Subtype.ext (recover _ (flat_checks _ e.property))

open scoped Classical in
theorem optimal_count : Fintype.card {e : Table // Flat e} = 896 := by
  rw [← Fintype.card_congr correspondence]
  simp [Good,Point,Word,good_count]

end Neo.Geometry.Parity.Four
