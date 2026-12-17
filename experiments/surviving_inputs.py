"""Rational margins and finite partition checks for Surviving Inputs."""
from fractions import Fraction as F
from random import Random
import numpy as np


def margins():
    w, r = F('3.5008'), F('1.56155')
    assert 2*w/(1+w) == F(4376,2813)
    assert F('1.6')*2/(1+w) == F(2000,2813)
    assert r*r+r < 4
    assert 2*r+F('.9')*(2-r)>w
    for row in [('0','1.885','2','2.245','0','.057','1','.4992'),
                ('.4992','1.39','1.4976','1.65','.5008','.0137','.4992','.4928'),
                ('.992','.88','.9152','0','0','.0002','.288','.3136')]:
        l,j,z,s,old,e,i,g = map(F,row)
        assert 2*(l+j)-w-F('.21') > e
        assert 2*(l+F('.21'))+r*z > w
        assert 2*(l+z)-w == g
        if s:
            assert 2*l+r*s>w and s+old<(1+w)/2 and i==1-old
    assert (2-F('1.885'))/2 > F('.057')
    assert 2-F('1.39')-F('.057')-F('.5282') > F('.0137')
    assert 2-F('.88')-F('.057')-F('.5282')-F('.506') > F('.0002')
    for row in [
        ('2','1','.4992','.0016','0','.5008'),
        ('2','1','.4992','.0528','.0128','.5264'),
        ('2','1.058','.4992','.0528','.0128','.469'),
        ('2','1','.4992','.057','.0137','.5282'),
        ('1.4976','.4992','.4928','.0128','0','.5056'),
        ('1.4976','.558','.4928','.0128','0','.448'),
        ('1.4976','.4992','.4928','.0137','.0002','.506'),
        ('.9152','.288','.3136','.0002','0','.3136')]:
        z,i,g,e,p,k = map(F,row)
        assert z-i-g+2*p<=k and z-i-e+4*p<=2*g and p<e
    rank = 2-F('.0528')-F('.5264')-F('.5056')
    assert rank == F('.9152')
    assert 2*F('.992')+r*rank+F('.2')*(2-r) > w
    assert 2*F('.992')+r*(2-F('.0528')-F('.975')) > w
    assert F('.469')+F('.5056')<F('.975') and F('.448')+F('.5264')<F('.975')
    assert 2*F('1.3056')+r*(F('.9088')-F('.3136'))>w
    assert rank-F('.288')+F('.975')>F('1.602')
    print('Three charging stages, eight transfers and both axis exclusions passed')


def partitions():
    rng=Random(7214)
    for _ in range(250):
        d,m,c=24,rng.randrange(2,13),7
        parent=np.array([[rng.randrange(17) for _ in range(d)] for _ in range(m)])
        eq=parent[:,:,None]==parent[:,None,:]
        G=eq.mean(axis=0)/d
        pairs=np.zeros_like(G)
        for i in range(d):
            for j in range(i):
                if G[i,j]>0 and not pairs[i].any() and not pairs[j].any():
                    pairs[i,j]=pairs[j,i]=1
        s=pairs.sum()/d
        phi=np.linalg.eigvalsh(G)[::-1].cumsum()
        assert np.all(phi<=2*s+2*np.arange(1,d+1)/d+1e-10)
        grouping=np.array([[[rng.randrange(9) for _ in range(17)] for _ in range(m)]
                           for _ in range(c)])
        child=grouping[:,np.arange(m)[:,None],parent]
        new=child[:,:,:,None]==child[:,:,None,:]
        increments=new & ~eq
        costs=(increments*pairs).sum(axis=(1,2,3))/(m*d)
        assert costs.mean()<=increments.mean(axis=0).max(axis=2).mean()+1e-10
        assert np.all((new*pairs).sum(axis=(1,2,3))>=pairs.sum())
    print('250 greedy matchings and 1750 random children passed')


if __name__=='__main__':
    margins()
    partitions()
