"""Reproduce measurements, using at most eight worker processes.

Examples:
  python run.py exact --workers 7
  python run.py sampled --workers 1
  python run.py report

Checkpoint files in results/build permit interruption and restart.  The exact
counter partitions the full post-injection state space into disjoint intervals.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import hashlib
import math
from pathlib import Path
import subprocess
import time

import numpy as np
import spectrum as sp

ROOT = sp.ROOT
OUT = ROOT / "results"
BUILD = OUT / "build"


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, separators=(",", ":"), allow_nan=False) + "\n")
    tmp.replace(path)


def metadata():
    return dict(seed=sp.SEED, offset="rounds(S,B,R)-rounds(S,Bprime,R) mod 2^u, wordwise",
                input_sha256={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
                              for name in ("arxw.py","WIDTH.md","fixtures.json")},
                block="[0]*8+[2^(u-1)]+[0]*6+[32*u mod 2^u]",
                injection_word=0, total_rounds="R=r", active_rounds="r",
                bit_numbering="zero-based, least significant first",
                interpretation="Canonical active-round experiment: j=0; b is a bit within word 0. "
                "The prompt's penultimate-word wording is ambiguous; no expanded schedule differences are used.",
                normalization=dict(m1="abs(mean)*sqrt(N)", m3="abs(mean)*sqrt(N)",
                                   m2="2*sqrt(N)*(Pr(bit_i=1)-1/2)", gf2="abs(mean)*sqrt(N)",
                                   exact="N=2^(8u), a reference scale, not sampling error"),
                whole_state="sum_w delta[w]*2^(u*w); integer products reduced before angles",
                gf2_convention="Nonzero masks of weights 1 and 2 are in gf2_masks/gf2; the weight-zero constant is in gf2_zero_mask. maxima.gf2 is nonzero; maxima.gf2_including_zero is the literal weight<=2 maximum.",
                exact_meaning="Integer exhaustive marginal counts; roots of unity numerically evaluated",
                fixture_checks=json.loads((ROOT / "fixtures.json").read_text()))


def first_round(u, scale, bit):
    q = 1 << u
    h = np.zeros((8, q), dtype=np.uint64)
    for w in range(8):
        h[w, (-2**bit) % q if w in (0, 4) else 0] = 1 << (8*u)
    cell = dict(u=u, scale=scale, r=1, bit=bit, N=1 << (8*u), exact=True,
                counting="deterministic first-round translation")
    cell.update(sp.histogram_moments(h, u, cell["N"]))
    cell["histograms"] = h.tolist()
    cell["m3"] = [dict(m=m, real=None, imag=None, value=1., ratio=math.sqrt(cell["N"]))
                  for m in sp.whole_multipliers(u)]
    return cell


def exact_shard(args):
    binary, u, scale, bit, start, stop = args
    path = BUILD / f"exact_u{u}_{scale}_b{bit}_{start}_{stop}.json"
    if path.exists():
        return str(path)
    tic = time.monotonic()
    result = subprocess.run([str(binary), str(u), str(int(scale == "round")), str(bit),
                             str(start), str(stop)], text=True, capture_output=True, check=True)
    obj = json.loads(result.stdout)
    assert obj["N"] == stop-start
    assert np.all(np.asarray(obj["hist"], dtype=np.uint64).sum(axis=2) == stop-start)
    obj["elapsed_seconds"] = time.monotonic()-tic
    save(path, obj)
    print(path.name, f"{obj['elapsed_seconds']:.1f}s", flush=True)
    return str(path)


def run_exact(workers, widths=(4,), shard_bits=27):
    binary = sp.build_exact()
    tasks = []
    for u in widths:
        for scale in ("floor", "round"):
            for bit in range(u):
                for begin in range(0, 1 << (8*u), 1 << shard_bits):
                    tasks.append((binary, u, scale, bit, begin, min(begin+(1 << shard_bits), 1 << (8*u))))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for f in as_completed([pool.submit(exact_shard, t) for t in tasks]):
            f.result()
    cells = []
    for u in widths:
        for scale in ("floor", "round"):
            for bit in range(u):
                hist = np.zeros((5, 8, 1 << u), dtype=np.uint64)
                sums = np.zeros((5, 4, 2), dtype=np.longdouble)
                N = 0
                for t in tasks:
                    if t[1:4] != (u, scale, bit):
                        continue
                    part = json.loads(Path(exact_shard(t)).read_text())
                    N += part["N"]
                    hist += np.asarray(part["hist"], dtype=np.uint64)
                    sums += np.asarray(part["whole_sum"], dtype=np.longdouble)
                assert N == 1 << (8*u)
                cells.append(first_round(u, scale, bit))
                for ri in range(5):
                    cell = dict(u=u, scale=scale, r=ri+2, bit=bit, N=N, exact=True,
                                counting="all 2^(8u) uniform states after the first active round")
                    cell.update(sp.histogram_moments(hist[ri], u, N))
                    cell["histograms"] = hist[ri].tolist()
                    cell["m3"] = [dict(m=m, real=float(sums[ri,j,0]/N), imag=float(sums[ri,j,1]/N),
                                       value=float(np.hypot(*sums[ri,j])/N),
                                       ratio=float(np.hypot(*sums[ri,j])/math.sqrt(N)))
                                  for j,m in enumerate(sp.whole_multipliers(u))]
                    cells.append(cell)
    result = dict(metadata=metadata(), cells=cells, checks=check_law(cells))
    name = "moments_u4_exact.json" if list(widths) == [4] else "moments_u3_exact.json"
    save(OUT / name, result)
    print(name, "complete", flush=True)


def check_law(cells):
    errors = []
    complex_errors=[]
    projections = []
    class_hist_errors=[]; whole_errors=[]
    for c in cells:
        if c["r"] != 2 or c["bit"] != c["u"]-1:
            continue
        u, scale = c["u"], c["scale"]
        classes,info=sp.top_two_round_classes(u,scale)
        denom=sum(classes.values())
        predicted=np.zeros((8,1 << u),dtype=np.uint64)
        for delta,count in classes.items():
            for w,d in enumerate(delta): predicted[w,d]+=count*(c["N"]//denom)
        class_hist_errors.append(int(np.max(abs(predicted.astype(np.int64)-np.asarray(c["histograms"],dtype=np.int64)))))
        for entry in c["m3"]:
            z=sp.class_character(classes,u,entry["m"])
            whole_errors.append(abs(z-complex(entry["real"],entry["imag"])))
        if u not in (4, 8, 32):
            continue
        A = sp.ARX(u,scale)
        projections.append(dict(u=u, scale=scale,
                                supplied=[A.projection(s,u-1) for s in (1,0)],
                                effective=[sp.effective_projection(A,s,u-1) for s in (1,0)]))
        for w in range(8):
            for j,m in enumerate(c["multipliers"]):
                errors.append(abs(c["m1"][w][j]-sp.sign_law(u,scale,m,w)))
                if "m1_complex" in c:
                    complex_errors.append(abs(complex(*c["m1_complex"][w][j])-sp.sign_law_value(u,scale,m,w)))
    return dict(corrected_top_bit_law_max_abs_error=max(errors,default=0), projections=projections,
                corrected_top_bit_complex_law_max_abs_error=max(complex_errors,default=0),
                class_count_max_integer_hist_error=max(class_hist_errors,default=0),
                class_count_max_whole_complex_error=max(whole_errors,default=0))


def run_sampled(workers):
    # This stage intentionally uses one process, leaving seven for exact counting.
    rounds=(2,3,4,5,6,8,10,12,16); N=1 << 20
    cells=[]
    for bit in (31,1):
        needed=[r for r in rounds if not (BUILD / f"sample_u32_b{bit}_r{r}.json").exists()]
        if needed:
            for r,D in sp.sampled_offsets(32,"floor",bit,needed,N,sp.SEED+bit):
                tic=time.monotonic()
                cell=dict(u=32,scale="floor",r=r,bit=bit,N=N,exact=False,
                          state_seed=sp.SEED+bit,states_shared_across_rounds=True)
                cell.update(sp.sampled_moments(D,32))
                save(BUILD / f"sample_u32_b{bit}_r{r}.json",cell)
                print(f"sample u32 bit={bit} r={r}: {time.monotonic()-tic:.1f}s",flush=True)
        for r in rounds:
            cells.append(json.loads((BUILD / f"sample_u32_b{bit}_r{r}.json").read_text()))
    result=dict(metadata=metadata(),cells=cells)
    result["metadata"]["states_per_cell"]=N
    result["metadata"]["scalings"]="floor and round coincide at u=32"
    result["metadata"]["null_caveat"]="The Rayleigh reference holds for proper complex characters; order-two characters are real, with half-normal magnitude. Ratios still use the requested 1/sqrt(N). Maxima require multiple-comparison calibration."
    save(OUT / "moments_w32.json",result)
    print("moments_w32.json complete",flush=True)


def curve_one(args):
    u,scale,bitkind=args
    bit=u-1 if bitkind=="top" else 1
    path=BUILD/f"curve_u{u}_{scale}_{bitkind}.json"
    if path.exists(): return str(path)
    rounds=(2,3,4,5,6,8,10,12,16); N=1 << 20
    cells=[]
    for r,D in sp.sampled_offsets(u,scale,bit,rounds,N,sp.SEED+100*u+bit):
        hist=np.stack([np.bincount(D[:,w],minlength=1 << u) for w in range(8)]).astype(np.uint64)
        cell=dict(u=u,scale=scale,r=r,bit=bit,N=N,exact=False,bit_kind=bitkind,
                  state_seed=sp.SEED+100*u+bit,states_shared_across_rounds=True)
        cell.update(sp.histogram_moments(hist,u,N,exact=False))
        cell["histograms"]=hist.tolist()
        cells.append(cell)
    save(path,cells)
    print(path.name,"complete",flush=True)
    return str(path)


def run_curve(workers):
    tasks=[(u,scale,kind) for u in range(4,9) for scale in ("floor","round") for kind in ("top","bit1")]
    binary=sp.build_exact()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for f in as_completed([pool.submit(curve_one,t) for t in tasks]):f.result()
        for f in as_completed([pool.submit(curve_class_one,(u,scale)) for u in range(3,9) for scale in ("floor","round")]):f.result()
        for f in as_completed([pool.submit(curve_exact3_one,(binary,scale,kind)) for scale in ("floor","round") for kind in ("top","bit1")]):f.result()
    print("curve checkpoints complete; run report after exact and sampled stages finish",flush=True)


def curve_class_one(args):
    u,scale=args;path=BUILD/f"class_top3e_u{u}_{scale}.json"
    if not path.exists():
        hist,N=sp.three_round_top_e_hist(u,scale)
        save(path,dict(u=u,scale=scale,exact=True,class_denominator=N,hist=hist.tolist()))
        print(path.name,"complete",flush=True)
    return str(path)


def curve_exact3_one(args):
    binary,scale,kind=args;bit=2 if kind=="top" else 1
    path=BUILD/f"exact_curve_u3_{scale}_{kind}.json"
    if not path.exists():
        raw=json.loads(subprocess.check_output([str(binary),"3",str(int(scale=="round")),str(bit),"0",str(1 << 24),"16"],stderr=subprocess.DEVNULL))
        assert np.all(np.asarray(raw["hist"],dtype=np.uint64).sum(axis=2)==1 << 24)
        save(path,raw);print(path.name,"complete",flush=True)
    return str(path)


def exact3_late_curve_cells():
    output=[]
    for scale in ("floor","round"):
        for kind in ("top","bit1"):
            raw=json.loads((BUILD/f"exact_curve_u3_{scale}_{kind}.json").read_text())
            for r in (8,10,12,16):
                hist=raw["hist"][r-2]
                c=dict(u=3,scale=scale,bit=2 if kind=="top" else 1,r=r,N=1 << 24,exact=True,histograms=hist)
                c.update(sp.histogram_moments(hist,3,c["N"]))
                c["m3"]=[dict(m=m,real=raw["whole_sum"][r-2][j][0]/c["N"],imag=raw["whole_sum"][r-2][j][1]/c["N"],
                               value=abs(complex(*raw["whole_sum"][r-2][j]))/c["N"],
                               ratio=abs(complex(*raw["whole_sum"][r-2][j]))/math.sqrt(c["N"]))
                         for j,m in enumerate(sp.whole_multipliers(3))]
                sp.add_informative_maximum(c)
                output.append(c)
    return output


def collect_curve(w32,exact_cells):
    index={(c["u"],c["scale"],c["bit"],c["r"]):c for c in exact_cells}
    output=[]
    for ref in w32:
        kind="top" if ref["bit"]==31 else "bit1"
        for scale in ("floor","round"):
            winner=ref["maxima"]["m1"]
            points=[]
            for u in range(3,9):
                b=u-1 if kind=="top" else 1
                c=index.get((u,scale,b,ref["r"]))
                if c is None:
                    source=json.loads((BUILD/f"curve_u{u}_{scale}_{kind}.json").read_text())
                    c=next(c for c in source if c["r"]==ref["r"])
                m=winner["m"]% (1 << u); w=winner["word"]
                if m==0:
                    value=1.
                elif m in c["multipliers"]:
                    value=c["m1"][w][c["multipliers"].index(m)]
                else:
                    # Histograms allow any residue, not just members of M_u.
                    value=sp.one_hist_character(c["histograms"][w],m)
                is_exact=c["exact"]; point_N=c["N"]; source="enumeration" if is_exact else "sample"
                if m==0:
                    value=1.;is_exact=True;point_N=1 << (8*u);source="trivial character"
                elif ref["r"]<=4 and w%4>=ref["r"]-1:
                    value=1.;is_exact=True;point_N=1 << (8*u);source="deterministic shifted word"
                elif 2<=ref["r"]<=5 and kind=="top" and w in (ref["r"]-2,ref["r"]+2):
                    classes,info=sp.top_two_round_classes(u,scale)
                    cw=0 if w==ref["r"]-2 else 4
                    value=float(abs(sp.class_character(classes,u,m,cw)));is_exact=True;point_N=1 << (8*u);source="exact linear-image class count with shifted word"
                elif ref["r"]==6 and kind=="top" and w==7:
                    hist=json.loads((BUILD/f"class_top3e_u{u}_{scale}.json").read_text())["hist"]
                    value=sp.one_hist_character(hist,m);is_exact=True;point_N=1 << (8*u);source="exact 2*q^3 class count with shifted word"
                points.append(dict(u=u,m=m,word=w,value=value,exact=is_exact,N=point_N,source=source,
                                   ratio=value*math.sqrt(point_N),trivial_character=m==0,
                                   widthwise_max=c["maxima"]["m1"]))
            positive=[p for p in points if p["value"]>0]
            coeff=None;residual=variance=0.
            if len(positive)>=2:
                coeff=np.polyfit([p["u"] for p in positive],np.log2([p["value"] for p in positive]),1)
                values=np.log2([p["value"] for p in positive]); predicted=np.polyval(coeff,[p["u"] for p in positive])
                residual=float(np.sum((values-predicted)**2)); variance=float(np.sum((values-values.mean())**2))
                if abs(coeff[0])<1e-12:coeff[0]=0.
                if abs(coeff[1])<1e-12:coeff[1]=0.
            informative=[p for p in positive if not p["trivial_character"] and (p["exact"] or p["ratio"]>=5)]
            filtered=None
            if len(informative)>=3:
                cf=np.polyfit([p["u"] for p in informative],np.log2([p["value"] for p in informative]),1)
                if abs(cf[0])<1e-12:cf[0]=0.
                if abs(cf[1])<1e-12:cf[1]=0.
                filtered=dict(c=float(-cf[0]),k=float(cf[1]),widths=[p["u"] for p in informative])
            output.append(dict(r=ref["r"],bit_kind=kind,scale=scale,reference_u=32,
                               reference_m=winner["m"],reference_word=w,points=points,
                               fit=dict(c=float(-coeff[0]) if coeff is not None else None,k=float(coeff[1]) if coeff is not None else None,R_squared=1-residual/variance if variance>1e-28 else None,
                                        excluded_exact_zeros=[p["u"] for p in points if p["exact"] and p["value"]==0],
                                        excluded_sampled_zeros=[p["u"] for p in points if not p["exact"] and p["value"]==0],
                                        positive_widths=[p["u"] for p in positive],
                                        full_curve_compatible=not any(p["exact"] and p["value"]==0 for p in points),
                                        warning="Fit uses positive points only; no finite positive exponential fits exact zeros. Aliases and the sample floor can dominate."),
                               resolved_nontrivial_fit=filtered))
    return output


def fmt(v):
    if v is None:return "—"
    if v==0:return "0"
    return f"{v:.6g}"


def maxima_table(cells):
    lines=["| r | flip bit | M1 max (ratio) | (word, m) | M2 max | M2 excluding forced bits | GF(2) incl α=0 | GF(2) nonzero max (ratio) | (word, α) |",
           "|---:|---:|---:|:---|---:|---:|---:|---:|:---|"]
    for c in cells:
        a=c["maxima"]["m1"];b=c["maxima"]["m2"];g=c["maxima"]["gf2"];bi=c["maxima"]["m2_informative"]
        lines.append(f"| {c['r']} | {c['bit']} | {fmt(a['value'])} ({fmt(a['ratio'])}) | ({a['word']}, {a['m']}) | {fmt(b['z'])} | {fmt(bi['z'])} | 1 ({fmt(math.sqrt(c['N']))}) | {fmt(g['value'])} ({fmt(g['ratio'])}) | ({g['word']}, {g['alpha']}) |")
    return lines


def class_table(cells):
    lines=["| u | scaling | r | flip bit | moment / multiplier class | maximum ratio | (word, m or α) | M2 max abs z |",
           "|---:|:---|---:|---:|:---|---:|:---|---:|"]
    for c in cells:
        ms=c["multipliers"]; m1=np.asarray(c["m1"]); m2=abs(np.asarray(c["m2_z"])); root=math.sqrt(c["N"])
        for cls in ("small","power_pm1","random"):
            js=[j for j,m in enumerate(ms) if cls in c["multiplier_classes"][str(m)]]
            w,jj=np.unravel_index(np.argmax(m1[:,js]),(8,len(js)));j=js[jj]
            lines.append(f"| {c['u']} | {c['scale']} | {c['r']} | {c['bit']} | M1 / {cls} | {fmt(m1[w,j]*root)} | ({w}, {ms[j]}) | {fmt(m2[:,js,:].max())} |")
        gf=np.asarray(c["gf2"])
        lines.append(f"| {c['u']} | {c['scale']} | {c['r']} | {c['bit']} | GF(2) / weight 0 | {fmt(root)} | (0, 0) | — |")
        for weight in (1,2):
            js=[j for j,a in enumerate(c["gf2_masks"]) if a.bit_count()==weight]
            w,jj=np.unravel_index(np.argmax(gf[:,js]),(8,len(js)));j=js[jj]
            lines.append(f"| {c['u']} | {c['scale']} | {c['r']} | {c['bit']} | GF(2) / weight {weight} | {fmt(gf[w,j]*root)} | ({w}, {c['gf2_masks'][j]}) | — |")
    return lines


def write_reports(w32,exact,curves,checks):
    K=len(w32)*8*len(w32[0]["multipliers"])
    Kg=len(w32)*8*len(w32[0]["gf2_masks"])
    Kb=K*32
    late=[c for c in w32 if c["r"]>=8]
    top8=next(c for c in w32 if c["bit"]==31 and c["r"]==8)
    report=[
        "The measurements use a uniform state at the first injection, with injection word j=0 and total rounds R=r. The two sampled flips are bit 31 and bit 1 of that word. This is the active-round interpretation of WIDTH.md; the prompt's references to words near the end do not uniquely specify a compatible total round count. A literal flip at R−2 would always have two active rounds and would not define the requested active-round curve. At width 4, all four bit positions, both scalings and r=1,…,6 are exhaustive. Width 3 is exhaustive through six rounds and at every requested later curve round for the two flip bits. Width 5 through 8 combine sampled curves with the exact marginal class counts described below; full width-5 tables through six rounds were not computed.",
        "",
        "All sampled cells contain 2^20 states. A word is numbered from zero, and α is an integer bit mask. Parentheses beside each magnitude give its ratio to 1/√N. The M2 columns are absolute z-scores, with denominator 1/(2√N); the first includes the product bits that are forced to zero. The literal parity family of weight at most two includes α=0, whose moment is identically one; both that maximum and the nonzero-mask maximum are shown. Ties use the first word and smallest multiplier in the stored order.",
        "",
    ]+maxima_table(w32)+["",
        f"At r≥8 the largest sampled M1 ratio is {fmt(max(c['maxima']['m1']['ratio'] for c in late))}, and the largest of the four M3 ratios is {fmt(max(e['ratio'] for c in late for e in c['m3']))}. Both are within their uniform-reference family scales. The top-flip r=8 parity maximum is {fmt(top8['maxima']['gf2']['ratio'])}, at word {top8['maxima']['gf2']['word']} and mask {top8['maxima']['gf2']['alpha']}; its conservative family Hoeffding bound is {fmt(top8['maxima']['gf2']['uniform_null_family_hoeffding_bound'])}. This separates the measured parity signal from the additive moments tested here; it does not establish uniformity of the entire offset distribution.",
        "",
        "For an even multiplier m, bits i<v₂(m) of mΔ are zero for every input. Consequently the requested M2 maximum is identically √N=1024 at width 32, and its nominal null model does not apply to those bits. The additional M2 column excludes precisely these bits. Early M1 maxima of one also include unchanged words or deterministic translations; variable-word maxima are stored separately. The parity family includes the least-significant-bit character, which equals additive multiplier 2^31 at width 32 and is absent from the specified additive multiplier set.",
        "",
        "For M2, congruent operands modulo 2^(i+1) have congruent products modulo 2^(i+1), proving that bit i depends only on operand bits at or below i. The implementation uses integer multiplication with modular reduction, then counts each bit; it never forms product-bit estimates from floating-point products.",
        "",
        f"The uniform complex reference has mean squared magnitude 1/N, so the requested scale is 1/√N, rather than the mean Rayleigh magnitude √π/(2√N). For order-two characters the null is real and its magnitude is half-normal. Ratios near one and maxima over many tested characters do not by themselves establish a nonzero population moment. Under the complex asymptotic reference, a 5% Bonferroni family threshold is √log(K/0.05)={fmt(math.sqrt(math.log(K/.05)))}, with K=18×8×|M₃₂|. Finite-sample Hoeffding bounds give conservative 5% family thresholds {fmt(math.sqrt(2*math.log(2*Kg/.05)))} for parity ratios and {fmt(math.sqrt(2*math.log(2*Kb/.05)))} for informative bit z-scores. Reusing states across round counts makes those comparisons dependent; the union bounds remain valid.",
        "",
        "For independent fair signs in Δ=T₀+Σᵢ(1−2σᵢ)2ⁱ, independence gives E exp(iθΔ)=exp(iθT₀)∏ᵢ[(exp(iθ2ⁱ)+exp(−iθ2ⁱ))/2]=exp(iθT₀)∏ᵢcos(θ2ⁱ), where θ=2πm/2ᵘ. This proves the stated abstract cosine identity. Its application to the actual second-round output must include the top-bit selectors and the cancellation of repeated rotations.",
        "",
        "Let Q₁ and Q₀ be the effective projection sets: a position is present when an odd number of rotations reach it. ARX.projection instead returns the set of positions reached at least once. For example, at u=4 with round scaling, the Σ₁ rotations are (1,1,3), so ARX.projection returns {0,2} while the XOR has Q₁={0}. This discrepancy is retained as a documented input-model issue; the counter follows the code's XOR. At power-of-two widths, an odd number of rotations gives an invertible binary circulant map: its polynomial is nonzero at x=1, and xᵘ−1=(x+1)ᵘ over the binary field. Therefore all the selected output bits are independent fair signs.",
        "",
        "Writing H(m)=(1+(−1)^m)/2 for the fair top-bit selector, the actual two-round marginal magnitudes are Aₑ(m)=|H(m)∏ᵢ∈Q₁cos(2πm2ⁱ/2ᵘ)| and Aₐ(m)=|H(m)∏ᵢ∈Q₁cos(2πm2ⁱ/2ᵘ)∏ᵢ∈Q₀cos(2πm2ⁱ/2ᵘ)|. The signs from the two maps are independent even when their positions overlap, so the products use a multiset. The selectors for the two nonlinear expressions are independent fair bits from the other state words; their sum modulo 2ᵘ is again a fair top-bit selector for word a. Equivalently, the selector is 2^(u−2) plus a fair sign times 2^(u−2), which puts this law in the abstract cosine form with one extra sign. Words b and f have constant offset 2^(u−1), and words c,d,g,h have zero offset, hence magnitude one for every m.",
        "",
        "The selector cannot generally be omitted: at width 32 and m=1 the cosine product for word e alone is approximately 0.998794, while the actual population M1 is exactly zero. At width 4 some omitted or duplicate factors happen to leave the same magnitudes, so checking that width alone would not establish the uncorrected formula at width 32.",
        "",
        "For 0<m<2ᵘ let d=v₂(m). A cosine at position i vanishes exactly when m2ⁱ=(2ℓ+1)2^(u−2), or equivalently d+i=u−2. Thus, under the independent-sign law, M1 in word e is exactly zero iff m is odd or u−2−d belongs to Q₁; in word a replace Q₁ by Q₁∪Q₀. If neither condition holds, every factor is nonzero, so the moment is nonzero. The unchanged or deterministically translated words never have a zero moment. The residue m=0 always has moment one.",
        "",
        "At width 32 this gives zero valuations {0,5,10,24} for e and {0,1,5,10,12,21,24} for a; all other valuations are nonzero. At width 4 with floor scaling the sets are {0,2} for e and {0,1,2} for a; with round scaling they are {0,2} for e and {0,1,2} for a. In both width-4 scalings, the largest variable-word moment is one at m=8. Across all words at r=2, every multiplier attains the global maximum one in a deterministic word.",
        "",
        "At widths that are not powers of two, selected sign bits can be dependent, so multiplying their marginal cosines is not generally valid. The class counter enumerates the image of the selected binary linear forms instead of assuming independence. An exact general zero test is as follows: put t=u−2−v₂(m); the rotation contribution is zero iff t is selected and its binary linear form is independent of the selected forms below t. To prove this, write the signed offset as a constant minus twice the integer of the selected output bits. After reduction to the character order, a sum of roots of unity of order 2^L vanishes exactly when the integer coefficients of xʲ and x^(j+2^(L−1)) agree, by the minimal polynomial x^(2^(L−1))+1. For a uniform binary linear image those counts agree precisely when the highest retained selected bit is fair conditional on the lower selected bits. The selector factor still kills every odd m; the independent-sign case reduces to the stated projection-and-cosine criterion.",
        "",
        "The minimal-polynomial identity is the p=2 case of the [prime-power cyclotomic formula, equation (5)](https://www.m-hikari.com/imf-2011/29-32-2011/damianouIMF29-32-2011.pdf).",
        "",
        f"The corrected width-4 cosine law agrees with the exhaustive table to maximum absolute error {fmt(checks['u4']['corrected_top_bit_law_max_abs_error'])}. Exact two-round class counts agree with the integer histograms with maximum count error {checks['u4']['class_count_max_integer_hist_error']}; their whole-state complex moments differ by at most {fmt(checks['u4']['class_count_max_whole_complex_error'])}. Exact zeros in the marginal tables are recognized by integer count equalities, rather than a floating-point tolerance.",
        "",
        "The width curves hold the winning width-32 integer m and word w fixed, reduce m modulo 2ᵘ, and change the top flip to u−1 while keeping the low flip at bit 1. They use exact counts wherever available. The fitted equation is log₂(M1)=−cu+k, using positive values; exact zeros are listed and excluded rather than replaced with an arbitrary positive number. A reduced multiplier of zero is a trivial character, and sampled values near their reference scale measure the estimator floor. The recorded six-width fit is descriptive; a second fit excludes trivial aliases and sampled ratios below five, and is omitted when fewer than three points remain.",
        "",
        "Additional exact class counts cover the top-flip three-round e marginal through width 8. Conditional on the original e,f,g, the new e after the second round is uniform because the original d and h enter bijectively. The second-round e offset depends on e and a fair selector C=f_top xor g_top, which is independent of (e,f). The next e offset therefore depends only on that fresh word, e,f and C: 2q³ equiprobable classes. Shifting this marginal into word h gives the exact six-round curve when its winning word is h. Shifting the two-round class law similarly gives an exact five-round curve. In particular, the top-flip r=5, m=2, word 7 curve has exact zeros at several widths, so no finite positive exponential fits all six points; a reported c for its positive points is not a decay law for the full curve.",
        "",
        "| flip | r | scaling | fixed (word, m₃₂) | c | k | R² | positive widths | resolved nontrivial c |",
        "|:---|---:|:---|:---|---:|---:|---:|:---|---:|",
    ]
    for c in curves:
        f=c["fit"];rf=c["resolved_nontrivial_fit"]
        report.append(f"| {c['bit_kind']} | {c['r']} | {c['scale']} | ({c['reference_word']}, {c['reference_m']}) | {fmt(f['c'])} | {fmt(f['k'])} | {fmt(f['R_squared'])} | {','.join(map(str,f['positive_widths']))} | {fmt(rf['c'] if rf else None)} |")
    report += ["",multiplier_sentences(w32),"",
               "Reproduction uses /home/sdancer/neo/.venv/bin/python. Run arxw.py --selftest, run.py selftest, run.py exact --workers 7, run.py exact3 --workers 1, run.py sampled --workers 1, run.py curve --workers 1, and run.py report. Set OPENBLAS_NUM_THREADS=1 and OMP_NUM_THREADS=1 when overlapping jobs. Exact and sampled work may overlap with at most seven plus one workers; the remaining commands can run sequentially. Generated counter source and checkpoints live under results/build and can be regenerated. The integer state counter uses disjoint half-open ranges, and each shard verifies that every marginal histogram sums to its range size. The first active round is a bijection with a fixed translation in words 0 and 4, so replacing its output by a uniform state enumerates every original input state once. Whole-state multiplication uses integer limbs and carries before angle conversion. Exactness refers to exhaustive integer counting; roots of unity and their sums use floating arithmetic. The supplied self-test printed OK; its optional external-reference comparison was skipped because that module is absent.",
               ""]
    (ROOT/"REPORT.md").write_text("\n".join(report))
    result=["All M1 and M3 entries below are ratios to 1/√N; M2 entries are maximum absolute z-scores. The exact width-4 reference uses N=2^32, so magnitude one has ratio 65536; this is a reference scale and not uncertainty in an exhaustive result. The width-32 sample uses N=2^20 and magnitude one has ratio 1024. Raw moments and all individual multiplier/word/bit/parity entries are in the JSON files. Multiplier classes overlap; the random class contains up to sixteen reproducible distinct nonzero residues and can overlap another class. Values m=2^k±1 are reduced modulo 2ᵘ and zero is omitted; k ranges from 1 through u.","",
            "The experiment uses injection word 0 and r active rounds, with every within-word bit at width 4, and bits 31 and 1 at width 32. At width 32 both scaling rules coincide. See REPORT.md for the indexing ambiguity, deterministic maxima, corrected two-round law, and interpretation of the normalization.",""]
    result += class_table(exact)+[""]+class_table(w32)+["",
        "Whole-state M3, in the order m=1, 3, 2ᵘ−1, 2ᵘ+1. The packed offset uses word zero as the least significant word. The small multipliers can yield moments close to one when the high words have constant offsets; that follows from the positional character, rather than eight independent word tests.","",
        "| u | scaling | r | flip bit | m=1 ratio | m=3 ratio | m=2ᵘ−1 ratio | m=2ᵘ+1 ratio |",
        "|---:|:---|---:|---:|---:|---:|---:|---:|"]
    for c in exact+w32:
        result.append(f"| {c['u']} | {c['scale']} | {c['r']} | {c['bit']} | "+" | ".join(fmt(e["ratio"]) for e in c["m3"])+" |")
    result += ["","Width curves: raw M1 values (E=exhaustive, S=sampled, T=trivial reduced character). Each row fixes the winning width-32 word and integer multiplier; the detailed points, null ratios, widthwise maxima, and fits are stored in moments_w32.json.","",
               "| flip | r | scaling | (word, m₃₂) | u=3 | u=4 | u=5 | u=6 | u=7 | u=8 | c |",
               "|:---|---:|:---|:---|---:|---:|---:|---:|---:|---:|---:|"]
    for c in curves:
        entries=[fmt(p["value"])+("T" if p["trivial_character"] else "E" if p["exact"] else "S") for p in c["points"]]
        result.append(f"| {c['bit_kind']} | {c['r']} | {c['scale']} | ({c['reference_word']}, {c['reference_m']}) | "+" | ".join(entries)+f" | {fmt(c['fit']['c'])} |")
    result += ["","Exact zero and nonzero multipliers for the top-bit, two-round cell are listed below for each variable word; every multiplier is nonzero in the remaining words.","",
               "| scaling | word | exactly zero m | nonzero m | largest m (all ties) |",
               "|:---|---:|:---|:---|:---|"]
    for c in exact:
        if c["r"]!=2 or c["bit"]!=3:continue
        for w in (0,4):
            z=[m for j,m in enumerate(c["multipliers"]) if c["m1_exact_zero"][w][j]]
            nz=[m for m in c["multipliers"] if m not in z]
            arr=np.asarray(c["m1"])[w]; ties=[m for j,m in enumerate(c["multipliers"]) if abs(arr[j]-arr.max())<1e-14]
            result.append(f"| {c['scale']} | {w} | {', '.join(map(str,z))} | {', '.join(map(str,nz))} | {', '.join(map(str,ties))} |")
    result += ["",f"Verification: {json.dumps(checks,sort_keys=True)}",""]
    (ROOT/"RESULTS.md").write_text("\n".join(result))


def multiplier_sentences(w32):
    late=[c for c in w32 if c["r"]>=5]
    chosen=sorted({c["maxima"]["m1"]["m"] for c in late})
    top=[c for c in late if c["bit"]==31]
    low=[c for c in late if c["bit"]==1]
    def winners(cs):return "; ".join(f"r={c['r']}: m={c['maxima']['m1']['m']}" for c in cs)
    return ("Through the early rounds, deterministic output words give every multiplier the largest possible moment, one. "
            "For the top-bit flip at width 32, the later selected winners are "+winners(top)+". "
            "For the bit-1 flip, the later selected winners are "+winners(low)+". "
            "In the two-round top-bit law, all odd multipliers vanish in the variable words, while the largest width-4 variable-word moment is carried by m=8. "
            "Later winners should be read with their ratios and the number of comparisons, since changing the maximizing multiplier alone does not establish a persistent width-decay law.")


def run_report():
    u4=json.loads((OUT/"moments_u4_exact.json").read_text())
    u3=json.loads((OUT/"moments_u3_exact.json").read_text())
    w32=json.loads((OUT/"moments_w32.json").read_text())
    for data,u in ((u4,4),(u3,3)):
        assert {(c["scale"],c["bit"],c["r"]) for c in data["cells"]}=={
            (scale,bit,r) for scale in ("floor","round") for bit in range(u) for r in range(1,7)}
        for c in data["cells"]:
            assert c["N"]==1 << (8*u)
            assert np.all(np.asarray(c["histograms"],dtype=np.uint64).sum(axis=1)==c["N"])
    assert {(c["bit"],c["r"]) for c in w32["cells"]}=={(bit,r) for bit in (31,1) for r in (2,3,4,5,6,8,10,12,16)}
    assert all(c["N"]==1 << 20 for c in w32["cells"])
    for data in (u4,u3):
        for c in data["cells"]:
            # Regenerate from integer counts, also applying the exact zero test.
            c.update(sp.histogram_moments(c["histograms"],c["u"],c["N"]))
            sp.add_informative_maximum(c)
        data["checks"]=check_law(data["cells"])
    for c in w32["cells"]:sp.add_informative_maximum(c)
    K=len(w32["cells"])*8*len(w32["cells"][0]["multipliers"])
    Kg=len(w32["cells"])*8*len(w32["cells"][0]["gf2_masks"])
    for c in w32["cells"]:
        c["maxima"]["m1"]["uniform_null_rayleigh_family_reference"]=min(1.,K*math.exp(-c["maxima"]["m1"]["ratio"]**2))
        c["maxima"]["gf2"]["uniform_null_family_hoeffding_bound"]=min(1.,2*Kg*math.exp(-c["maxima"]["gf2"]["ratio"]**2/2))
        c["maxima"]["m2_informative"]["uniform_null_family_hoeffding_bound"]=min(1.,2*K*32*math.exp(-c["maxima"]["m2_informative"]["z"]**2/2))
    curve_paths=[BUILD/f"curve_u{u}_{scale}_{kind}.json" for u in range(4,9)
                 for scale in ("floor","round") for kind in ("top","bit1")]
    class_paths=[BUILD/f"class_top3e_u{u}_{scale}.json" for u in range(3,9) for scale in ("floor","round")]
    late_paths=[BUILD/f"exact_curve_u3_{scale}_{kind}.json" for scale in ("floor","round") for kind in ("top","bit1")]
    if all(p.exists() for p in curve_paths+class_paths+late_paths):
        late3=exact3_late_curve_cells()
        curves=collect_curve(w32["cells"],u3["cells"]+u4["cells"]+late3)
        marginal_classes=[json.loads(p.read_text()) for p in class_paths]
    else:
        # Committed data contain all points and class counts needed for reporting.
        late3=w32["extra_exact_width3_curve_cells"]
        curves=w32["width_curves"]
        marginal_classes=w32["exact_three_round_e_classes"]
    w32["width_curves"]=curves
    w32["extra_exact_width3_curve_cells"]=late3
    checks=dict(u4=u4["checks"],u3=u3["checks"],selftest="OK",
                counter_reference_parity="OK",sampled_histogram_parity="OK")
    selftest_path=OUT/"selftest.json"
    if not selftest_path.exists():
        detail=sp.selfcheck();detail.update(sp.backend_check());save(selftest_path,detail)
    checks.update(json.loads(selftest_path.read_text()))
    high_word_errors=[]
    for c in w32["cells"]:
        for m in (1,3):
            j=c["multipliers"].index(m)
            marginal=complex(*c["m1_complex"][7][j])
            entry=next(e for e in c["m3"] if e["m"]==m)
            error=abs(complex(entry["real"],entry["imag"])-marginal)
            assert error<=2*math.pi*m/(1 << 32)+1e-12
            high_word_errors.append(error)
    checks["whole_high_word_consistency_max_abs_error"]=max(high_word_errors)
    for d in (u4,u3):
        assert d["checks"]["class_count_max_integer_hist_error"]==0
        assert d["checks"]["corrected_top_bit_law_max_abs_error"]<1e-12
        assert d["checks"]["class_count_max_whole_complex_error"]<1e-7
    fixtures=json.loads((ROOT/"fixtures.json").read_text())
    classes,info=sp.top_two_round_classes(32,"floor")
    expected=fixtures["rows_coordinator_probe"]["word_structure"]
    assert len({d[0] for d in classes})==expected["a_distinct"]
    assert len({d[4] for d in classes})==expected["e_distinct"]
    for row in fixtures["rows_coordinator_probe"]["rows"]:assert len(classes)==row["support"]
    selected=tuple(int(h,16) for h in fixtures["rows_e1search"]["beam_selected_offset_hex"])
    assert selected in classes
    for row in fixtures["rows_e1search"]["rows"]:
        assert fixtures["rows_e1search"]["sample_size"]//len(classes)==row["expected_under_law"]
    checks["fixture_support_parity"]="OK"
    zero_valuations={}
    for name,which in (("a",(1,0)),("e",(1,))):
        zero_valuations[name]=sorted({0}|{30-i for s in which for i in sp.effective_projection(sp.ARX(32),s,31) if 0<=30-i<32})
    w32["two_round_class_law"]=dict(info=info,support=len(classes),
        uniform_weights=len(set(classes.values()))==1,
        zero_valuations=zero_valuations,
        reference_N=1 << 20,
        m1_exact=[dict(m=m,a=sp.sign_law(32,"floor",m,0),e=sp.sign_law(32,"floor",m,4),
                       a_ratio=1024*sp.sign_law(32,"floor",m,0),e_ratio=1024*sp.sign_law(32,"floor",m,4))
                  for m in sp.multipliers(32)[0]])
    w32["two_round_classes_other_widths"]=[dict(u=u,scale=scale,info=info,support=len(classes),
        denominator=sum(classes.values()),offset_counts=[dict(delta=list(d),count=n) for d,n in sorted(classes.items())])
        for u in range(3,9) for scale in ("floor","round")
        for classes,info in [sp.top_two_round_classes(u,scale)]]
    w32["exact_three_round_e_classes"]=marginal_classes
    class_errors=[]
    for mc in marginal_classes:
        if mc["u"] not in (3,4):continue
        source=u3 if mc["u"]==3 else u4
        c=next(c for c in source["cells"] if c["scale"]==mc["scale"] and c["bit"]==mc["u"]-1 and c["r"]==3)
        predicted=np.asarray(mc["hist"],dtype=np.uint64)*(c["N"]//mc["class_denominator"])
        class_errors.append(int(np.max(abs(predicted.astype(np.int64)-np.asarray(c["histograms"][4],dtype=np.int64)))))
    checks["three_round_marginal_max_integer_error"]=max(class_errors)
    assert checks["three_round_marginal_max_integer_error"]==0
    u4["metadata"].update(metadata());u3["metadata"].update(metadata());w32["metadata"].update(metadata())
    for name,data in (("moments_u4_exact.json",u4),("moments_u3_exact.json",u3),("moments_w32.json",w32)):save(OUT/name,data)
    write_reports(w32["cells"],u4["cells"],curves,checks)
    print("Reports and enriched JSON complete",flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=("exact", "exact3", "sampled", "curve", "report", "selftest"))
    p.add_argument("--workers",type=int,default=7)
    p.add_argument("--shard-bits",type=int,default=27)
    args=p.parse_args()
    if not 1 <= args.workers <= 8:
        p.error("workers must be 1..8")
    OUT.mkdir(exist_ok=True); BUILD.mkdir(exist_ok=True)
    if args.stage == "exact": run_exact(args.workers, (4,), args.shard_bits)
    elif args.stage == "exact3": run_exact(args.workers, (3,), args.shard_bits)
    elif args.stage == "selftest":
        checks=sp.selfcheck();checks.update(sp.backend_check());save(OUT/"selftest.json",checks);print(json.dumps(checks))
    elif args.stage == "sampled": run_sampled(args.workers)
    elif args.stage == "curve": run_curve(args.workers)
    elif args.stage == "report": run_report()
    else: raise AssertionError(args.stage)


if __name__ == "__main__":
    main()
