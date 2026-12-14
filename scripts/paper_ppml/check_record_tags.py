#!/usr/bin/env python3
"""Checks that every tag of the design records is an allowed value of the right type, and that every value of the fields once filled
by keyword matching carries a quotation from the paper that supports it, so that a tag nobody verified cannot reach a table or a figure.

Why it exists (the fact check of V128, 14 December 2026): the costs reported, the place of measurement, the parties still trusted, the
evaluation environment and the largest scale had been set by keyword matching on the notes (reframe_sheets.py, 15 October 2026); the
recounts and the claims audit took the tags as given, so wrong tags reached Figs. 8 and 10 and Tables S5, S8 and S11, and a scale stored
as text ("35") was counted as "not stated". This check fails on:
- a tag outside the vocabulary of the extraction guide (EXTRACTION-GUIDE-V3-2026-10-15.md), or a value of the wrong type
  (scale must be an integer or "not stated"; device_measured, network_measured and code must be yes or no);
- a value of costs_reported, cost_where, trusted, environment or scale, other than none / not-stated / "not stated", without an evidence
  entry of its answer marked `"supports": <field>` (added by apply_record_fixes.py when the value was verified on its page).

Usage: python3 scripts/paper_ppml/check_record_tags.py          (exit status 1 on any problem; run by check_all.py)
"""
import csv, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
SHEETS = ROOT / 'search-ppml' / 'evidence' / 'sheets'
VOCAB = {
    'settings': {'IoT-general', 'IIoT', 'IoMT-healthcare', 'IoV-vehicular', 'smart-grid-energy', 'UAV-space', 'smart-city-home', 'maritime',
                 'supply-chain', 'communication-network'},
    'enablers': {'5G-6G', 'edge', 'fog', 'MEC', 'cloud', 'none-stated'},
    'fl': {'centralised-server', 'decentralised', 'hierarchical', 'cross-silo', 'cross-device', 'vertical', 'other'},
    'device_measured': {'yes', 'no'}, 'network_measured': {'yes', 'no'}, 'code': {'yes', 'no'},
    'costs_reported': {'computation-time', 'latency', 'throughput', 'storage', 'communication', 'gas', 'energy', 'none'},
    'cost_where': {'device-class', 'server-workstation', 'simulation', 'not-stated'},
    'mechanisms': {'DP', 'LDP', 'HE', 'SMPC', 'secret-sharing', 'masking-secure-aggregation', 'TEE', 'ZKP', 'functional-encryption',
                   'pseudonyms-anonymity', 'encryption-in-transit-only', 'other'},
    'hidden_from': {'server-aggregator', 'other-participants', 'ledger-nodes', 'public', 'external-attacker', 'not-stated'},
    'ledger': {'public', 'consortium-permissioned', 'private', 'not-stated', 'none'},
    'trusted': {'none', 'trusted-authority-key-centre', 'certificate-authority', 'server-aggregator', 'non-colluding-servers', 'enclave-TEE',
                'committee-honest-majority', 'trusted-setup', 'not-stated', 'other'},
    'personal_data_on_chain': {'yes', 'no', 'unclear'}, 'erasure': {'addressed', 'mentioned', 'not-addressed'},
    'checker_sees_update': {'yes', 'no', 'partly', 'unclear', 'no-check'},
    'environment': {'real-devices', 'emulation', 'simulation', 'server-experiment', 'none', 'not-stated'},
}
THREATS = {'poisoning', 'backdoor', 'byzantine-malicious', 'sybil-fake', 'free-riding', 'inference-privacy-attack', 'malicious-server-aggregator',
           'collusion', 'dos-ddos', 'single-point-of-failure', 'tampering'}
PROVENANCE = ('costs_reported', 'cost_where', 'trusted', 'environment', 'scale')
EMPTY = {'none', 'not-stated', 'not stated'}


def designs():
    p = ROOT / 'search-ppml' / 'FINAL-STUDIES-2026-10-05.csv'
    return [r['corpus_id'] for r in csv.DictReader(open(p, encoding='utf-8')) if r['kind'] == 'primary']


def main():
    problems = []
    for cid in designs():
        sh = json.loads((SHEETS / f'{cid}.json').read_text(encoding='utf-8'))
        for key, a in sh['answers'].items():
            vals = a.get('values') or {}
            for field, v in vals.items():
                items = v if isinstance(v, list) else [v]
                if field == 'scale':
                    if not (isinstance(v, int) and not isinstance(v, bool)) and v != 'not stated':
                        problems.append(f'{cid} {key} scale: {v!r} is neither an integer nor "not stated"')
                elif field in VOCAB:
                    bad = [x for x in items if not (isinstance(x, str) and (x in VOCAB[field] or x.startswith('other:')))]
                    if bad:
                        problems.append(f'{cid} {key} {field}: value(s) outside the vocabulary {bad}')
                elif field in ('claimed', 'tested'):
                    bad = [x for x in items if not (x in THREATS or str(x).startswith('other:'))]
                    if bad:
                        problems.append(f'{cid} {key} {field}: value(s) outside the vocabulary {bad}')
                if field in PROVENANCE and any(str(x) not in EMPTY for x in items):
                    if not any(e.get('supports') == field for e in a.get('evidence') or []):
                        problems.append(f'{cid} {key} {field}: {v!r} has no supporting quotation (evidence with "supports": "{field}")')
    for p in problems:
        print(p)
    print(f'{len(designs())} design records checked: {len(problems)} problem(s)')
    sys.exit(1 if problems else 0)


if __name__ == '__main__':
    main()
