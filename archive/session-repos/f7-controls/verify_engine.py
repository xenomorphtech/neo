"""Compare actual A/C blocks, padding, and round prefixes against the reference."""
import ctypes
import hashlib
import json
from pathlib import Path
import struct
import numpy as np
from constructions import native, batch, derive, fixtures, xor
from sha256_rounds import H0, compress, sha256_pad, sha256_rounds as H
from stats import word_offsets, offset


def native_compress(state, block, r):
    lib = native()
    ptr32 = ctypes.POINTER(ctypes.c_uint32)
    ptr8 = ctypes.POINTER(ctypes.c_uint8)
    lib.inspect_compress.argtypes = [ptr32, ptr8, ctypes.c_int, ptr32]
    lib.inspect_compress.restype = None
    s = (ctypes.c_uint32*8)(*state)
    p = (ctypes.c_uint8*64).from_buffer_copy(block)
    out = (ctypes.c_uint32*8)()
    lib.inspect_compress(s, p, r, out)
    return tuple(out)


def native_hash(data, r):
    lib = native()
    ptr8 = ctypes.POINTER(ctypes.c_uint8)
    lib.inspect_hash.argtypes = [ptr8, ctypes.c_size_t, ctypes.c_int, ptr8]
    lib.inspect_hash.restype = None
    p = (ctypes.c_uint8*len(data)).from_buffer_copy(data)
    out = (ctypes.c_uint8*32)()
    lib.inspect_hash(p, len(data), r, out)
    return bytes(out)


def verify():
    records = []
    count = 0
    for fixture in range(3):
        sec, aux, p = fixtures(fixture)
        s = np.frombuffer(sec, dtype=np.uint8).reshape(1,32)
        for kind in ('A','C'):
            for r in (2,3,4,5,6,7,8,10,12,16,24,32,48,64):
                native_values = batch(kind,r,s,aux,p)[0]
                for i in (0,1):
                    if kind == 'A':
                        ta, tn = H(b'aux',r), H(b'tag2',r)
                        message = tn+tn+xor(sec,H(ta+ta+aux,r))+p+bytes([i])
                    else:
                        message = H(xor(sec,aux),r)+p+bytes([i])
                    padded = sha256_pad(message)
                    assert len(message) == (209 if kind=='A' else 145)
                    assert int.from_bytes(padded[-8:],'big') == 8*len(message)
                    ref_state = H0
                    for start in range(0,len(padded),64):
                        block = padded[start:start+64]
                        got = native_compress(ref_state,block,r)
                        expected = compress(ref_state,block,r)
                        assert got == expected, (fixture,kind,r,i,start)
                        count += 1
                        if start == len(padded)-64 and r == 5:
                            # Same actual incoming state/block, prefixes 1..5.
                            for rounds in range(1,6):
                                actual = native_compress(ref_state,block,rounds)
                                reference = compress(ref_state,block,rounds)
                                assert actual == reference
                                records.append({'fixture':fixture,'construction':kind,'index':i,
                                    'block_number_zero_based':start//64,'block_hex':block.hex(),
                                    'rounds':rounds,'incoming_state':list(ref_state),
                                    'native_state':list(actual),'reference_state':list(reference)})
                        ref_state = expected
                    expected = struct.pack('>8I',*ref_state)
                    assert native_hash(message,r) == expected
                    assert bytes(native_values[i]) == expected == derive(kind,sec,aux,p,i,r)
    # Generated messages exercise the native padding at reduced and full rounds.
    for n in (0,1,55,56,63,64,65,95,96,111,112,119,120,127,128,144,145,191,192,208,209,255,256):
        data = hashlib.shake_256(f'padding-{n}'.encode()).digest(n)
        for r in (1,4,5,6,16,64):
            assert native_hash(data,r) == H(data,r)
    anchors=[]
    s = np.frombuffer(hashlib.shake_256(b'anchor-verification').digest(32*1024),dtype=np.uint8).reshape(-1,32)
    _,aux,p=fixtures()
    for r in (4,5,6):
        v=batch('A',r,s,aux,p);d=word_offsets(v[:,0],v[:,1])
        expected=np.zeros_like(d)
        if r==5:
            expected[:,(0,4)]=0xff000000
            assert np.array_equal(d,expected)
        elif r==4:
            assert np.array_equal(d,expected)
        else:
            assert np.all(d[:,(1,5)]==0xff000000)
            assert np.all(d[:,(2,3,6,7)]==0)
            assert len(np.unique(d[:,0]))>1 and len(np.unique(d[:,4]))>1
        anchors.append({'rounds':r,'all_word_constraints_pass':True,
                        'example_word_offsets':[int(x) for x in d[0]],
                        'example_uint256_offset':bytes(offset(v[:,0],v[:,1])[0]).hex()})
    result={'pass':True,'block_comparisons':count,'last_block_round_prefixes':records,
            'anchors':anchors,'finding':'No native compression or padding deviation; '
            'uint256 subtraction and eight uint32 subtractions have different borrow propagation.',
            'coordinator_note':'Coordinator fixes tags at 64 rounds; literal A uses tags at R. '
                               'Both layouts obey the same index-word constraints.'}
    Path('results').mkdir(exist_ok=True)
    Path('results/engine-verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(f'OK: {count} actual block comparisons, all R=5 last-block prefixes, padding, A/C outputs and word anchors')


if __name__=='__main__':
    verify()
