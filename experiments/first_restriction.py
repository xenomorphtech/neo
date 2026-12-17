"""Exact affine budget checks over all axis choices, including repeats."""
from fractions import Fraction as Q
from itertools import product


def check(word, delta):
    w = Q(7, 2) + delta
    t = 4-w
    sizes = [Q(1), Q(1)]
    labels = Q(0)
    for j, axis in enumerate(word, 1):
        cost = 2*(labels+sum(sizes))-w
        if j == 1:
            assert cost == t
        elif j == 2 and axis != word[0]:
            assert cost >= Q(22,49)
            assert Q('.85')/2 < cost and Q('.30') < cost
        else:
            # At step three an exterior set of small density can transfer
            # even with equality. Later clipped means require strict slack.
            gap = cost-sizes[axis]/2
            assert gap > 0 or (j == 3 and gap == 0 and axis == word[0] != word[1])
        labels += cost
        sizes[axis] = cost
    assert cost > 1
    return sizes, labels


if __name__ == '__main__':
    for word in product(range(2), repeat=6):
        for delta in (Q(0), Q(1,98)):
            check(word, delta)
    assert 2*Q(172,49)/(1+Q(172,49)) == Q(344,221)
    assert Q(344,221)-Q(14,9) == Q(2,1989)
    print('First restriction budgets passed on all 64 words at both affine endpoints')
