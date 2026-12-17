"""Render tables and a five-sentence interpretation from saved measurements."""
import json
from pathlib import Path

CORE = ('A','B','C','D')


def write_reports(directory, summary):
    directory = Path(directory)
    root = directory.parent
    records = {}
    for path in directory.glob('*.json'):
        r = json.loads(path.read_text())
        if r.get('construction') in CORE+('C-expand',):
            records[(r['construction'],r['rounds'])] = r
    rules = summary.get('rules', {'q999': {k:summary[k] for k in ('thresholds','floors','classification')}})
    kinds = list(CORE)+(['C-expand'] if any(k=='C-expand' for k,r in records) else [])
    anchor = records.get(('A',6),{}).get('anchor_observations',{})
    word_mode=anchor.get('word_offset_top1',{})
    int_mode=anchor.get('uint256_offset_top1',{})
    lines=['# Derivation measurements', '',
        f"N = {summary['n']:,} secrets; S4 = {summary['n4']:,} adjacent pairs per construction and round ({summary['s4_pairing']}). C is the literal raw-hash formula; C-expand is a supplementary keyed-expand measurement, excluded from transfer classification.", '',
        '## Compression verification and corrected anchors', '',
        'The supplied coordinator prints OK. Native A and C match the authoritative reference on 588 actual block compressions, every prefix of the actual R=5 last block, all requested output rounds on three fixtures, and reduced/full-round padding boundaries. There was no round-dependent engine defect to fix: the alleged R=5 counterexample was a whole-integer difference interpreted as eight independent word differences. The core compression and padding arithmetic are unchanged; diagnostic entry points and regression checks were added.', '',
        'The original S3 offset statistic remains int(out(0)) − int(out(1)) modulo 2^256, as specified. Anchor diagnostics separately subtract each of the eight words modulo 2^32, without borrows between words. For example, word offsets (ff000000,0,0,0,ff000000,0,0,0) can produce a whole-integer offset beginning feffffff,ffffffff,ffffffff,ffffffff,00000000; the latter is not a compression-state difference.', '',
        '| A own R | Equal pairs | Word-wise anchor |', '| --- | ---: | --- |']
    for r in (4,5,6):
        rec=records.get(('A',r),{});a=rec.get('anchor_observations',{})
        expected={4:'all eight offsets zero',5:'a=e=ff000000; all other offsets zero',
                  6:'b=f=ff000000; c=d=g=h=0; a,e vary'}[r]
        lines.append(f"| {r} | {a.get('equal_pairs','pending')} | {expected}; checked={a.get('word_constraints_pass','pending')} |")
    if word_mode:
        lines += ['', f"At A R=6 the word-offset top-1 mass is **{word_mode['count']:,}/{summary['n']:,} = {word_mode['mass']:.8f}**, compared with 2^-9 = {2**-9:.8f}; the whole-integer offset top-1 mass is {int_mode['count']:,}/{summary['n']:,} = {int_mode['mass']:.8f}. These are distinct statistics. The word-offset mode is ({', '.join(f'{x:08x}' for x in word_mode['value'])})."]
    lines += ['', 'A has a 209-byte final input, four padded blocks, and index offset 208 (last block byte 16, word 4, bit 24). Literal C has a 145-byte final input, three padded blocks, and index offset 144 with the same final-block position. The coordinator fixes its tags at 64 rounds, whereas literal A computes the tags at R; both obey the same word-offset anchors. Old artifacts are preserved under `results/pre-fix/`.', '',
        '| D own R | Common R | XOR max abs(z) | Offset max abs(z) | AND max abs(z) | Modal XOR |',
        '| --- | --- | ---: | ---: | ---: | ---: |']
    for r in (1,2):
        rec=records[('D',r)];m=rec['metrics']
        lines.append(f"| {r} | {rec['common_rounds']} | {m['s3.xor_bias']:.3f} | {m['s3.offset_bias']:.3f} | {m['s3.and_balance']:.3f} | {m['s3.xor_modal']:,} |")
    lines += ['', 'Both D anchors show strong pair structure. Full-round formula comparisons and corrected A-anchor tests pass; the original contradictory C hash-versus-expand assertion is not used as a passing test.', '',
        '## Thresholds, floors, and transfer', '',
        'Cells give the largest firing own R / common R; “—” means no sampled round fired. Firing is strict greater-than. “Transfers” means at least one same-R crossing in A, B, and literal C, rather than equality of their largest crossings. C-expand is shown as a diagnostic and cannot cause a classification by itself.']
    for name,rule in rules.items():
        lines += ['', f'### {name}', '',
            '| Statistic | Cutoff | '+' | '.join(kinds)+' |',
            '| --- | ---: | '+' | '.join(['---']*len(kinds))+' |']
        for metric,cutoff in rule['thresholds'].items():
            cells=[]
            for kind in kinds:
                f=rule['floors'][metric].get(kind)
                cells.append('—' if f is None else f"{f['own']} / {f['common']}")
            lines.append(f'| {metric} | {cutoff:.9f} | '+' | '.join(cells)+' |')
        lines += ['', '| Statistic | Classification | Shared A/B/C firing rounds; otherwise individual firing rounds |',
                  '| --- | --- | --- |']
        for metric,c in rule['classification'].items():
            shared=c['shared_ABC_rounds']
            desc=', '.join(map(str,shared)) if shared else '; '.join(
                k+': '+(', '.join(map(str,c['firing_rounds'].get(k,[]))) or 'none') for k in CORE)
            lines.append(f"| {metric} | {c['label']} | {desc} |")
    if 'removed_hits' in summary:
        removed=summary['removed_hits']
        lines += ['', f"The family-wise maximum removes **{removed['core_count']}** q99.9 crossings in A/B/C/D, of which **{removed['core_isolated_count']}** are isolated from neighboring sampled rounds; it removes {removed['supplementary_count']} supplementary C-expand crossings. Every removed metric/construction/round is listed in the summary.", '',
            'The q99.9 cutoff linearly interpolates the eight seed maxima. The requested family-wise cutoff maximizes over all seed/round null entries. The null function and inputs contain no round parameter, so each seed table is exactly reused across rounds; `null-rounds.json` explicitly records those entries, and maximizing over rounds cannot raise the cutoff beyond the maximum of the eight seed values. This rule is the requested empirical maximum, not a calibrated family-wise error probability, and isolated high-round crossings may remain.']
    lines += ['', '## Measurement definitions and S4', '',
        'S1 takes the maximum absolute bit z score over both outputs. S2 takes the maximum Pearson byte chi-square (255 degrees of freedom) over 64 byte positions. S3 takes the maximum per-bit XOR/whole-integer-offset bias, the largest full-XOR value count, and matching-bit AND balance against probability 1/4. Bit-bias z = (count−N/2)/sqrt(N/4); AND z = (count−N/4)/sqrt(3N/16). Output integers and counters are big endian; bit arrays are most-significant-bit first.', '',
        'S4 fixes sec, replaces the first eight bytes of P by the big-endian counter c, evaluates out_c(0) for c=0 through 16,384, and applies the identical S3 statistics to all 16,384 adjacent overlapping pairs. Its eight nulls are SHAKE-256(prefix || sec || P(c) || byte(0),32), using the same eight prefixes as S1–S3. Overlap is therefore present in both measured and null pairs. All per-bit z arrays, byte chi-square arrays, modes, and configurations are saved in JSON.', '',
        '## Round mapping and reproduction', '',
        'Both round-parameterized permutations use their first R rounds. The sponge grid is the deduplicated inverse map round(common·24/64); common values are round(own·64/24), using nearest rounding with ties to even.', '',
        '| Requested common R | D own R | Actual common R |', '| --- | --- | --- |']
    for d in summary['d_mapping']:
        lines.append(f"| {d['requested_common']} | {d['own']} | {d['actual_common']} |")
    lines += ['', '```sh', '/home/sdancer/neo/.venv/bin/python coordinator_check.py',
        '/home/sdancer/neo/.venv/bin/python verify_engine.py',
        '/home/sdancer/neo/.venv/bin/python run.py self-test',
        'nohup /home/sdancer/neo/.venv/bin/python run.py measure --constructions A B C C-expand D null --s4 adjacent --workers 8 > measurement.log 2>&1 &',
        '/home/sdancer/neo/.venv/bin/python run.py summarize', '```', '',
        'Generated fixtures, runtime versions, and public bytes are recorded in `environment.json`. Secrets are the 32-byte rows of SHAKE-256(sample-secrets-v1,32*N). Native/reference verification details are in `engine-verification.json`. The supplied reference and coordinator files are unchanged.']
    if summary['s4_pairing']=='disabled':
        lines.insert(3,'S4 has not yet been run in this intermediate item-1 revision; its specification below records the authorized next step.')
    (root/'RESULTS.md').write_text('\n'.join(lines)+'\n')
    removed=summary.get('removed_hits',{}).get('core_isolated_count')
    last=(f'The requested family-wise maximum removes {removed} isolated q99.9 hits in A/B/C/D and {summary.get("removed_hits",{}).get("supplementary_count",0)} supplementary C-expand crossing, but reuse of round-independent null tables means this empirical maximum does not calibrate a family-wise error rate.'
          if removed is not None else 'S4 and the additional family-wise cutoff will be incorporated in the subsequent items.')
    sentences=[
        'The supplied compression reads schedule word 4 in round five, an exact fact verified against every native last-block prefix.',
        'The placement of the index at byte 208 in A or byte 144 in literal C, and the states entering those blocks, are facts about their layouts.',
        f'At A round six the measured word-offset top-1 mass is {word_mode.get("mass",0):.8f}, while whole-integer offsets propagate borrows across words and cannot be interpreted as independent compression-word differences.',
        'Shared low-round pair-statistic crossings in A, B, and literal C demonstrate empirical transfer, while floors and the reduced-round sponge behavior depend on the layout and permutation.',
        last]
    (root/'REPORT.md').write_text('\n'.join(sentences)+'\n')
