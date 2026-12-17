"""Word layout and scalar oracle for the four-block iterated map."""
import json
import random
from arxw import ARX
SEED = 20261216
ROUNDS = (4,5,6,7,8,10,12,16,24,32,48,64)

def public(u):
    rng = random.Random(SEED)
    # Truncating a single fixed public draw makes widths comparable.
    words = [rng.getrandbits(32) for _ in range(36)]
    m = (1 << u)-1
    return [v & m for v in words[:8]], [v & m for v in words[8:]]

def pad(words, u):
    msg = list(words) + [1 << (u-1)]
    msg += [0] * ((-len(msg)-1) % 16)
    return msg + [len(words) % (1 << u)]

def md(words,u,R=64):
    a = ARX(u); s = a.IV
    msg = pad(words,u)
    for i in range(0,len(msg),16):
        s = a.compress(s,msg[i:i+16],R)
    return s

def setup(u,R=64):
    a=ARX(u); aux,P=public(u)
    ta=a.compress(a.IV,[1]+[0]*15,64)
    tn=a.compress(a.IV,[2]+[0]*15,64)
    mask=md(ta+ta+aux,u,R)
    first=a.compress(a.IV,tn+tn,R)
    tail=pad([0]*24+P+[0],u)[32:]
    return dict(u=u,R=R,seed=SEED,aux=aux,P=P,tag_a=ta,tag_n=tn,
                secret_mask=mask,first_state=first,tail=tail,
                indices=[0,1 << (3*u//4)])

def evaluate(sec,idx,u,R=64):
    cfg=setup(u,R)
    X=[a^b for a,b in zip(sec,cfg['secret_mask'])]
    return md(cfg['tag_n']*2+X+cfg['P']+[idx],u,R)

def pack(words,u):
    """First word is most significant, as for the 32-bit byte formula."""
    v=0
    for w in words: v=(v<<u)|int(w)
    return v

def check():
    assert len(pad([0]*53,32)) == 64
    assert divmod(52,16) == (3,4)
    rng=random.Random(SEED+1)
    for _ in range(8):
        sec=[rng.getrandbits(32) for _ in range(8)]
        cfg=setup(32)
        for idx in cfg['indices']:
            msg=cfg['tag_n']*2+[a^b for a,b in zip(sec,cfg['secret_mask'])]+cfg['P']+[idx]
            assert len(msg)==53 and msg[52]==idx
            # 53 words = 212 bytes; a little-endian byte index at offset 16
            # of the last block occupies the low byte of word 4.
            assert (52*4, len(msg)*4) == (208,212)
    print('OK: 8 sample secrets; 53 words; 64 padded words; idx at block 3 word 4 (zero-based).')
    print('Width 32 index values: 0 and 1<<24; geometry only, no byte-formula parity claim.')

if __name__=='__main__': check()
