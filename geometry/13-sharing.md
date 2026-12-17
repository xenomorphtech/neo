# 13. One representation for questions chosen later

[Section 12](12-queries.md) encoded the desired answer directly. That makes a single question easy. Now the encoder sees the state and stores a word. Only then does the observer choose a question. The encoder knows the family of possible questions in advance.

Let $F(x)=(f_1(x),\ldots,f_j(x))$ be the vector of binary answers on a finite set $X$. Remove constants, duplicate functions and complements. They can be recovered for free or by changing the sign of an existing answer. For each pattern $y$ let $n_y$ count the states whose answers equal $y$, including zero for missing patterns.

## What fits in one read per question?

There are $j+r$ stored bits. Each question has its own decision tree, with at most one read. Computing the representation is outside that budget. The encoder must preserve the entire state, including information irrelevant to the questions.

| Encoding requirement | Necessary and sufficient condition |
|---|---|
| Injective, unused words allowed | Every $n_y\le 2^r$. |
| Bijective onto the entire cube | Every $n_y=2^r$. |

Equivalently, for a nonempty state space, the minimum length of a fixed injective code is $j+\lceil\log_2\max_y n_y\rceil$. There must be at least $j$ bits because two genuinely different questions cannot use the same coordinate. The condition concerns counts over all states. For uniform inputs the bijective condition is mutual independence and fairness of the answers.

**Necessity.** A depth-one Boolean tree computes a constant, a stored bit, or its complement. Once redundancy has been removed, each question must select a distinct bit. A specified pattern fixes $j$ bits and leaves $r$ free. Thus the pattern has $2^r$ available codewords. A bijection must occupy them all.

**Sufficiency.** Store $F(x)$ directly, followed by a distinct $r$-bit index for the state within its fiber. This code is reversible on the states that occur. It uses every word exactly when all the fibers are full.

## Balanced pairs can still fail

Take all eight triples $(a,b,c)$ and ask for $a$, $b$ and $a\oplus b$. Each separate answer is fair. Every pair takes its four values equally often. The joint vector occupies only four patterns.

| Pattern | 000 | 001 | 010 | 011 | 100 | 101 | 110 | 111 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| States | 2 | 0 | 0 | 2 | 0 | 2 | 2 | 0 |

Three bits cannot serve all three questions at one read each while retaining $c$. Four bits suffice by storing $(a,b,a\oplus b,c)$. One extra bit buys simultaneous access to a relation that is already computable from the other answers. If loss of $c$ is allowed, the first three stored bits alone answer all questions.

## Evidence and context

[Joint.lean](../Neo/Geometry/Joint.lean) proves `one_iff`, `simultaneous_iff`, `lookup_count`, `embedding_iff` and `bijection_iff`. The [example](../Neo/Geometry/JointExample.lean) proves `triple_fair` and `triple_storage`. These are existence results. They give no bound on the cost of constructing a fiber index.

[Gál and Miltersen](https://www.brics.dk/RS/03/44/index.html) describe data and queries as separate inputs in the static bit-probe model. [Miltersen's earlier report](https://doi.org/10.7146/dpb.v21i396.6631) studies tradeoffs between storage and worst-case access. [Makhdoumi's thesis](https://dspace.mit.edu/entities/publication/730738f9-c4a2-4cb3-9708-1511dc4354a2) develops the related source-coding problem of reading a requested source symbol locally. Here the requested functions can include nonlinear questions.

[Overview](../information-and-geometry.md) · [Next, best joint accuracy](14-allocation.md)
