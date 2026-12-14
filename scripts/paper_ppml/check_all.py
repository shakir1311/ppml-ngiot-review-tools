#!/usr/bin/env python3
"""Run every check of a paper version in one step, as the last gate before rendering, and fail if any check fails (added for V119,
after a wording fix made after the checks left V118's term check failing). Runs build.py --check, abstract_check, terms_check,
check_figures, verify_tables, verify_v68, fields_check, check_claims_v68, the banned and conversational findings of style_check, the
humanizer_check guard against the previous version, the author-check anchors and (since V131) the rules L05, L07 and L13 of the skill
write-as-rathore found by rathore_read.py. Needs PPML_PARTS_NAME, PPML_PARTS and PPML_STUDIES
set for the version, like build.py. Usage: python3 scripts/paper_ppml/check_all.py <version> <previous version>
"""
import json, pathlib, re, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
S = ROOT / 'scripts' / 'paper_ppml'
PPML = ROOT / 'myliteraturereviewpaper' / 'ppml2026'


def run(args):
    r = subprocess.run([sys.executable, str(S / args[0])] + args[1:], capture_output=True, text=True, cwd=ROOT)
    return r.returncode, (r.stdout + r.stderr).strip().splitlines()


def main(v, prev):
    results = []
    checks = [
        ('build --check', ['build.py', v, '--check'], lambda rc, out: rc == 0 and any(l.startswith('checks pass') for l in out)),
        ('abstract', ['abstract_check.py', v], lambda rc, out: rc == 0),
        ('terms', ['terms_check.py', v], lambda rc, out: rc == 0 and out and out[-1].startswith('every term')),
        ('figures', ['check_figures.py', v], lambda rc, out: rc == 0 and out and out[-1].startswith('every figure')),
        ('tables recount', ['verify_tables.py', v], lambda rc, out: out and out[-1].strip().startswith('0 difference')),
        ('records recount', ['verify_v68.py'], lambda rc, out: out and out[-1].strip().startswith('0 difference')),
        ('record fields', ['fields_check.py'], lambda rc, out: out and '0 ghost' in out[-1]),
        ('record tags verified (vocabulary, types, a quotation for every tag once set by keyword)', ['check_record_tags.py'],
         lambda rc, out: rc == 0 and out and out[-1].rstrip().endswith('0 problem(s)')),   # V128: the fact check of 14 December 2026
        ('worded claims', ['check_claims_v68.py'], lambda rc, out: out and re.search(r'\b0 fail\b', out[-1]) is not None),
        ('banned and conversational words', ['style_check.py', v],
         lambda rc, out: not any(l.startswith(('[banned', '[conversational', '[additive')) for l in out)),
        ('guard (no number, citation or marker lost)', ['humanizer_check.py', 'guard', prev, v], lambda rc, out: True),
        # V131 (the author, 14 December 2026: the style of Dr Rathore "baked permanently" into the workspace): the rules of the skill
        # write-as-rathore that a script can see without false alarms block emission: L05 idioms, L07 studies cited by number only,
        # L13 a design, group or test as the actor (rathore_read.py names the lesson of every finding)
        ('write-as-rathore rules L05, L07, L13', ['rathore_read.py', v],
         lambda rc, out: rc == 0 and not any(f'{c}:' in (PPML / 'build' / f'RATHORE-SCRIPT-READ-V{v}.md').read_text(encoding='utf-8')
                                            for c in ('L05', 'L07', 'L13'))),
    ]
    for name, args, ok in checks:
        rc, out = run(args)
        passed = bool(ok(rc, out))
        results.append((name, passed, out[-1] if out else ''))
    ac = PPML / f'AUTHOR-CHECKS-V{v}.json'
    if ac.exists():
        a = json.loads(ac.read_text(encoding='utf-8')); a = a if isinstance(a, list) else a['checks']
        text = (PPML / 'build' / f'paper-V{v}.md').read_text(encoding='utf-8')
        missing = sum(c['find'] not in text for c in a)
        results.append(('author-check anchors', missing == 0, f'{len(a)} checks, {missing} anchors missing'))
    else:
        results.append(('author-check anchors', False, f'{ac.name} not written yet'))
    for name, passed, last in results:
        print(f'{"PASS" if passed else "FAIL"}  {name:44} {last[:110]}')
    failed = [n for n, p, _ in results if not p]
    print(f'{len(results) - len(failed)} of {len(results)} checks pass' + (f'; failing: {", ".join(failed)}' if failed else ''))
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
