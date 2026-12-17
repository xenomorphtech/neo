"""Run the official BIP-327 test vectors (bitcoin/bips master, bip-0327/vectors/*.json) against
bip327.py at SHA-256.  Usage:  python vectors.py [VECTOR_DIR]
(default: ~/.hermes/cache/scratch/bip-0327-vectors, fetched from github.com/bitcoin/bips).

The vector files are the current ones (error cases carry {"type": "value"|"invalid_contribution", ...};
det_sign carries `aggothernonce` inline and `expected = [pubnonce, psig]`).
"""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bip327 as M  # noqa: E402

VEC = os.path.expanduser("~/.hermes/cache/scratch/bip-0327-vectors")


def fromhex_all(lst):
    return [bytes.fromhex(s) for s in lst]


def load(name):
    with open(os.path.join(VEC, name)) as f:
        return json.load(f)


def assert_raises(exception, try_fn, except_fn) -> None:
    raised = False
    try:
        try_fn()
    except exception as e:
        raised = True
        assert except_fn(e), f"wrong error details: {e!r}"
    except BaseException as e:  # noqa: BLE001
        raise AssertionError(f"wrong exception raised: {e!r}")
    assert raised, f"expected {exception.__name__}"


def get_error_details(test_case):
    error = test_case["error"]
    if error["type"] == "invalid_contribution":
        if "contrib" in error:
            return M.InvalidContributionError, lambda e: e.signer == error["signer"] and e.contrib == error["contrib"]
        return M.InvalidContributionError, lambda e: e.signer == error["signer"]
    if error["type"] == "value":
        return ValueError, lambda e: str(e) == error["message"]
    raise ValueError(f"invalid error type: {error['type']}")


def t_key_sort():
    td = load("key_sort_vectors.json")
    assert M.key_sort(fromhex_all(td["pubkeys"])) == fromhex_all(td["sorted_pubkeys"])
    return len(td["pubkeys"]), 0


def t_key_agg():
    td = load("key_agg_vectors.json")
    X, T = fromhex_all(td["pubkeys"]), fromhex_all(td["tweaks"])
    for tc in td["valid_test_cases"]:
        pubkeys = [X[i] for i in tc["key_indices"]]
        assert M.get_xonly_pubkey(M.key_agg(pubkeys)) == bytes.fromhex(tc["expected"]), tc
    for tc in td["error_test_cases"]:
        exception, except_fn = get_error_details(tc)
        pubkeys = [X[i] for i in tc["key_indices"]]
        tweaks = [T[i] for i in tc["tweak_indices"]]
        assert_raises(exception, lambda: M.key_agg_and_tweak(pubkeys, tweaks, tc["is_xonly"]), except_fn)
    return len(td["valid_test_cases"]), len(td["error_test_cases"])


def t_nonce_gen():
    td = load("nonce_gen_vectors.json")
    for tc in td["test_cases"]:
        g = lambda k: None if tc[k] is None else bytes.fromhex(tc[k])  # noqa: E731
        got = M.nonce_gen_internal(g("rand_"), g("sk"), g("pk"), g("aggpk"), g("msg"), g("extra_in"))
        assert got == (bytes.fromhex(tc["expected_secnonce"]), bytes.fromhex(tc["expected_pubnonce"])), tc
    return len(td["test_cases"]), 0


def t_nonce_agg():
    td = load("nonce_agg_vectors.json")
    pn = fromhex_all(td["pnonces"])
    for tc in td["valid_test_cases"]:
        assert M.nonce_agg([pn[i] for i in tc["pnonce_indices"]]) == bytes.fromhex(tc["expected"]), tc
    for tc in td["error_test_cases"]:
        exception, except_fn = get_error_details(tc)
        assert_raises(exception, lambda: M.nonce_agg([pn[i] for i in tc["pnonce_indices"]]), except_fn)
    return len(td["valid_test_cases"]), len(td["error_test_cases"])


def t_sign_verify():
    td = load("sign_verify_vectors.json")
    sk = bytes.fromhex(td["sk"])
    X = fromhex_all(td["pubkeys"])
    assert X[0] == M.individual_pubkey(sk)
    secnonces = fromhex_all(td["secnonces"])
    pn = fromhex_all(td["pnonces"])
    k1, k2 = M.int_from_bytes(secnonces[0][0:32]), M.int_from_bytes(secnonces[0][32:64])
    assert pn[0] == M.cbytes(M.point_mul(M.G, k1)) + M.cbytes(M.point_mul(M.G, k2))
    aggnonces = fromhex_all(td["aggnonces"])
    assert aggnonces[0] == M.nonce_agg([pn[0], pn[1], pn[2]])
    assert aggnonces[1] == M.nonce_agg([pn[0], pn[3]])
    msgs = fromhex_all(td["msgs"])
    for tc in td["valid_test_cases"]:
        pubkeys = [X[i] for i in tc["key_indices"]]
        pubnonces = [pn[i] for i in tc["nonce_indices"]]
        aggnonce = aggnonces[tc["aggnonce_index"]]
        assert M.nonce_agg(pubnonces) == aggnonce
        msg = msgs[tc["msg_index"]]
        expected = bytes.fromhex(tc["expected"])
        assert M.sign_checked(bytearray(secnonces[0]), sk, aggnonce, pubkeys, [], [], msg) == expected, tc
        assert M.partial_sig_verify(expected, pubnonces, pubkeys, [], [], msg, tc["signer_index"]), tc
    for tc in td["sign_error_test_cases"]:
        exception, except_fn = get_error_details(tc)
        pubkeys = [X[i] for i in tc["key_indices"]]
        aggnonce = aggnonces[tc["aggnonce_index"]]
        msg = msgs[tc["msg_index"]]
        assert_raises(exception, lambda: M.sign(bytearray(secnonces[tc["secnonce_index"]]), sk, aggnonce,
                                                 pubkeys, [], [], msg), except_fn)
    for tc in td["verify_fail_test_cases"]:
        sig = bytes.fromhex(tc["sig"])
        pubkeys = [X[i] for i in tc["key_indices"]]
        pubnonces = [pn[i] for i in tc["nonce_indices"]]
        msg = msgs[tc["msg_index"]]
        assert not M.partial_sig_verify(sig, pubnonces, pubkeys, [], [], msg, tc["signer_index"]), tc
    for tc in td["verify_error_test_cases"]:
        exception, except_fn = get_error_details(tc)
        sig = bytes.fromhex(tc["sig"])
        pubkeys = [X[i] for i in tc["key_indices"]]
        pubnonces = [pn[i] for i in tc["nonce_indices"]]
        msg = msgs[tc["msg_index"]]
        assert_raises(exception, lambda: M.partial_sig_verify(sig, pubnonces, pubkeys, [], [], msg,
                                                               tc["signer_index"]), except_fn)
    return (len(td["valid_test_cases"]), len(td["sign_error_test_cases"]),
            len(td["verify_fail_test_cases"]), len(td["verify_error_test_cases"]))


def t_tweak():
    td = load("tweak_vectors.json")
    sk = bytes.fromhex(td["sk"])
    X = fromhex_all(td["pubkeys"])
    assert X[0] == M.individual_pubkey(sk)
    secnonce = bytes.fromhex(td["secnonce"])
    pn = fromhex_all(td["pnonces"])
    aggnonce = bytes.fromhex(td["aggnonce"])
    assert aggnonce == M.nonce_agg([pn[0], pn[1], pn[2]])
    tweak = fromhex_all(td["tweaks"])
    msg = bytes.fromhex(td["msg"])
    for tc in td["valid_test_cases"]:
        pubkeys = [X[i] for i in tc["key_indices"]]
        pubnonces = [pn[i] for i in tc["nonce_indices"]]
        tweaks = [tweak[i] for i in tc["tweak_indices"]]
        expected = bytes.fromhex(tc["expected"])
        assert M.sign_checked(bytearray(secnonce), sk, aggnonce, pubkeys, tweaks, tc["is_xonly"], msg) \
            == expected, tc
        assert M.partial_sig_verify(expected, pubnonces, pubkeys, tweaks, tc["is_xonly"], msg,
                                    tc["signer_index"]), tc
    for tc in td["error_test_cases"]:
        exception, except_fn = get_error_details(tc)
        pubkeys = [X[i] for i in tc["key_indices"]]
        tweaks = [tweak[i] for i in tc["tweak_indices"]]
        assert_raises(exception, lambda: M.sign_checked(bytearray(secnonce), sk, aggnonce, pubkeys,
                                                         tweaks, tc["is_xonly"], msg), except_fn)
    return len(td["valid_test_cases"]), len(td["error_test_cases"])


def t_sig_agg():
    td = load("sig_agg_vectors.json")
    X = fromhex_all(td["pubkeys"])
    pn = fromhex_all(td["pnonces"])
    tweaks = fromhex_all(td["tweaks"])
    psigs = fromhex_all(td["psigs"])
    msg = bytes.fromhex(td["msg"])
    for tc in td["valid_test_cases"]:
        pubkeys = [X[i] for i in tc["key_indices"]]
        pubnonces = [pn[i] for i in tc["nonce_indices"]]
        tw = [tweaks[i] for i in tc["tweak_indices"]]
        ps = [psigs[i] for i in tc["psig_indices"]]
        aggnonce = bytes.fromhex(tc["aggnonce"])
        assert M.nonce_agg(pubnonces) == aggnonce, tc
        sig = M.partial_sig_agg(ps, aggnonce, pubkeys, tw, tc["is_xonly"], msg)
        assert sig == bytes.fromhex(tc["expected"]), tc
        # and the aggregate is a valid BIP-340 signature under the aggregate (x-only) key
        Q = M.get_xonly_pubkey(M.key_agg_and_tweak(pubkeys, tw, tc["is_xonly"]))
        assert M.schnorr_verify(msg, Q, sig), tc
    for tc in td["error_test_cases"]:
        exception, except_fn = get_error_details(tc)
        pubkeys = [X[i] for i in tc["key_indices"]]
        pubnonces = [pn[i] for i in tc["nonce_indices"]]
        tw = [tweaks[i] for i in tc["tweak_indices"]]
        ps = [psigs[i] for i in tc["psig_indices"]]
        aggnonce = bytes.fromhex(tc["aggnonce"])
        assert_raises(exception, lambda: M.partial_sig_agg(ps, aggnonce, pubkeys, tw, tc["is_xonly"], msg),
                      except_fn)
    return len(td["valid_test_cases"]), len(td["error_test_cases"])


def t_det_sign():
    td = load("det_sign_vectors.json")
    sk = bytes.fromhex(td["sk"])
    X = fromhex_all(td["pubkeys"])
    msgs = fromhex_all(td["msgs"])
    for tc in td["valid_test_cases"]:
        pubkeys = [X[i] for i in tc["key_indices"]]
        msg = msgs[tc["msg_index"]]
        aggothernonce = bytes.fromhex(tc["aggothernonce"])
        tw = fromhex_all(tc["tweaks"])
        rand = None if tc["rand"] is None else bytes.fromhex(tc["rand"])
        pubnonce, psig = M.deterministic_sign(sk, aggothernonce, pubkeys, tw, tc["is_xonly"], msg, rand)
        assert pubnonce == bytes.fromhex(tc["expected"][0]), tc
        assert psig == bytes.fromhex(tc["expected"][1]), tc
        aggnonce = M.nonce_agg([aggothernonce, pubnonce])
        assert M.partial_sig_verify_internal(psig, pubnonce, pubkeys[tc["signer_index"]], aggnonce,
                                             pubkeys, tw, tc["is_xonly"], msg), tc
    for tc in td["error_test_cases"]:
        exception, except_fn = get_error_details(tc)
        pubkeys = [X[i] for i in tc["key_indices"]]
        msg = msgs[tc["msg_index"]]
        aggothernonce = bytes.fromhex(tc["aggothernonce"])
        tw = fromhex_all(tc["tweaks"])
        rand = None if tc["rand"] is None else bytes.fromhex(tc["rand"])
        assert_raises(exception, lambda: M.deterministic_sign(sk, aggothernonce, pubkeys, tw,
                                                              tc["is_xonly"], msg, rand), except_fn)
    return len(td["valid_test_cases"]), len(td["error_test_cases"])


if __name__ == "__main__":
    if len(sys.argv) > 1:
        VEC = sys.argv[1]
    tests = [t_key_sort, t_key_agg, t_nonce_gen, t_nonce_agg, t_sign_verify, t_tweak, t_sig_agg, t_det_sign]
    total = 0
    for t in tests:
        r = t()
        total += r if isinstance(r, int) else sum(r)
        print(f"PASS {t.__name__:14s} (valid, error) = {r}")
    print(f"all official BIP-327 vectors pass ({total} cases); hash = {M.hash_sha256(b'abc').hex()[:16]}…")
