# Results

The 64-round reference passed every block-iteration identity tested. The exhaustive four-bit experiments exhibited both agreement and disagreement after distinct prefixes. The numbered proofs in [REPORT.md](REPORT.md) specify which results hold for every compression and which depend on a probability model.

## Reproduce

From the repository root, run

```sh
/home/sdancer/neo/.venv/bin/python -B relations.py
```

The run uses the checked-in `arx.py` and deterministic fixtures. Each entry in [relations.py](relations.py) carries its condition, conclusion and executable check. The run exited successfully with the following results.

| Entry | Observation |
| --- | --- |
| R1 | All 896 digest continuations agreed byte-for-byte with recomputation. Old message lengths covered 0 through 127 bytes. Suffix lengths were 0, 1, 55, 56, 63, 64 and 65 bytes. |
| R2 | Three padded paths shared the states through four blocks from the initial value. In another pair, the longer input's padding completed the shorter padded path, leaving exactly one continuation block. |
| R3 | A distinct-mask reference pair had different post-mask states. At two fresh ideal keys all 16 toy output XOR differences occurred exactly 16 times among 256 raw-response pairs. For the projected reference, 6 of the 120 distinct unordered mask pairs had equal child states. |
| R4 | Two full-width paths with the same second block shared only the initial value in the fixture. For distinct fresh ideal prefix keys, 16 of 256 toy parent pairs agreed. For each pair of different parents, a common fresh key gave equal children for 16 of 240 legal raw-response pairs. For the projected reference, 88 of 256 path pairs had an intersection at positive depths. |
| R5 | Four ordered continuations, including two empty extensions, agreed after each step and as a five-block composition. |
| E | Three common message suffixes propagated a supplied full-width state correctly. All six distinct projected witness pairs gave identical post-mask histories for each of the three messages. |
| Scalar equations | All $17^4=83{,}521$ affine-function and line combinations over the field of 17 elements had the predicted root count. The reduced-round checks confirmed the word-shift identities at one and three rounds on the specified fixture. |

## Widths, fixtures and interpretation

The full-width paths use the word constants from the reference, big-endian block parsing, $T$ equal to the bytes 0 through 63, and $T'$ equal to those bytes in reverse. The usual fixture takes $P$ from the reference's public half. R4 also instantiates the allowed $P=D_{32}$ to exercise equal block labels. The byte padding uses a marker, zero fill and a 64-bit big-endian bit length. The auxiliary length counts the 32-byte input as written in the definition.

The exhaustive projection has a **four-bit total state**. It embeds the state in the first of eight words with the others zero, calls the unmodified 64-round reference, and keeps the low nibble of the first result word at every transition. Its initial value is zero. Its mask and auxiliary domains each contain 16 values, encoded in the first byte with 31 zero bytes following. The R4 projection uses the empty main message and compares all pairs of positive-depth states across the two paths. The ideal-key enumerations count equally likely raw responses separately. These conventions make the example counts reproducible. The six witnesses are collisions of the projection.

| Word bits, eight words | State bits | Generic constant-success collision scale | Within $2^{40}$ evaluations at that scale? |
| ---: | ---: | ---: | :--- |
| 4 | 32 | $2^{16}$ | Yes |
| 8 | 64 | $2^{32}$ | Yes |
| 16 | 128 | $2^{64}$ | No |
| 32 | 256 | $2^{128}$ | No |

For a full-width independent-child model, the probability of a witness in $2^{40}$ trials is below $2^{-177}$. For the scalar system, the classical linear-in-$n$ query cost follows in the planted random-function experiment. Neither bound establishes a round threshold for the concrete implementation. The repository contains no phase measurements supporting a 57-round reduction or a classification of full-round continuation as random. At three rounds a one-block continuation still has exact affine low bits by Lemma 11.
