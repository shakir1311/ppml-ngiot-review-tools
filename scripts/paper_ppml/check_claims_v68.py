#!/usr/bin/env python3
"""The claims that the V68 parts state in words rather than as computed numbers, each tested against build/stats.json,
build/cites.json or the sheets. A failed claim means the text must be rewritten, never the test relaxed.
Usage: python3 scripts/paper_ppml/check_claims_v68.py
"""
import json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[2]
B = ROOT / 'myliteraturereviewpaper' / 'ppml2026' / 'build'
s = json.loads((B / 'stats.json').read_text(encoding='utf-8'))
c = json.loads((B / 'cites.json').read_text(encoding='utf-8'))
SH = {p.stem: json.loads(p.read_text(encoding='utf-8')) for p in (ROOT / 'search-ppml' / 'evidence' / 'sheets').glob('*.json')}
P = s['primary']
def field(k, f):
    for a in SH[k]['answers'].values():
        if f in (a.get('values') or {}): return a['values'][f]
named = [k for k in c['device_measured'] if re.search(r'Raspberry|Jetson|TX2|smartphone|Cortex|Arduino|ESP32|STM32|microcontroller', ' '.join(a['answer'] for a in SH[k]['answers'].values()), re.I)]
hw_ok = bool(named) and not any(re.search(r'microcontroller|Cortex-M|Arduino|ESP32|STM32', ' '.join(a['answer'] for a in SH[k]['answers'].values()), re.I) for k in named)
CLAIMS = [
 ('abstract/VI-B: no design meets all three conditions; one design meets two', s['gap3_all'] == 0 and s['gap3_two'] == 1),
 ('abstract (V85): most designs still rely on a named party for privacy or correctness', s['trusted_any_party'] > P / 2),
 ('abstract (V85): most also report no test against attacks on the learning', s['no_attack_tested'] > P / 2),
 ('abstract (V85): the ledgers of most designs are described as holding an item that would remain personal data', s['onchain_a'] > P / 2),
 ('VI-A (V85): few designs measure what protection costs on device-class hardware', s['where_device_class'] < P / 4),
 ('VI-A/VI takeaway (V85): most designs hide the update from the ledger nodes', s['hid_ledger_nodes'] > P / 2),
 ('VI-A (V85): most designs report no test of an attack on the learning', s['no_attack_tested'] > P / 2),
 ('VI takeaway (V85): most designs still rely on a named party', s['trusted_any_party'] > P / 2),
 ('VI-A (V85): the update is hidden from the ledger nodes in most designs and still seen by the aggregator in most', s['hid_ledger_nodes'] > P / 2 and s['hid_server_aggregator'] < P / 2),
 ('V takeaway (V85): for most designs the defence is described, not tested; most do not link code', s['no_attack_tested'] > P / 2 and s['code_yes'] < P / 2),
 ('II (V129): every survey treats privacy techniques (the note of the survey map), and no survey treats all seven subjects; the V86 claim on a '
  'nearly full fabric column is no longer stated (the verification of V128 regraded Liu et al.)',
  s['sv_privacy_yes'] == s['secondary'] and s['sv_all_yes'] == 0),
 ('V-A (V86): most of the designs that test an attack on the learning appeared in 2024 or later', s['c3_2024_on'] > s['gap3_c3'] / 2),
 ('VIII (V85): each part (condition) is met by some design', s['gap3_c1'] > 0 and s['gap3_c2'] > 0 and s['gap3_c3'] > 0),
 ('VIII (V85): a design meets two of the three conditions at most, and only one does', s['gap3_max'] == 2 and s['gap3_two'] == 1),
 ('VIII (V85): few designs measure a cost on device-class hardware; most hide updates from the ledger nodes; most rely on a named party; most report no attack test',
  s['where_device_class'] < P / 4 and s['hid_ledger_nodes'] > P / 2 and s['trusted_any_party'] > P / 2 and s['no_attack_tested'] > P / 2),
 ('II (V129): no survey treats all seven subjects; the closest, four surveys, treat five', s['sv_all_yes'] == 0 and s['sv_closest_n'] == 5 and s['sv_closest_count'] == 4),
 ('II: the eight surveys of blockchain-based FL are the surveys whose record grades the blockchain a subject of its own',
  all(field(k, 'trust') == 'subject' and field(k, 'blockchain') == 'subject' for k in ('S005', 'S007', 'S014', 'S016', 'S018', 'S021', 'p0013', 'n3837'))),
 ('V-A: the field is young: most designs appeared in 2024 or later', s['prim_2024_on'] > P / 2),
 ('V-B: general IoT and vehicular are the settings named most', s['set_iot_general'] >= s['set_iov_vehicular'] >= max(s['set_iiot'], s['set_iomt_healthcare'], s['set_smart_grid_energy'], s['set_smart_city_home'])),
 ('IV-F (V128): all but cost_none designs report some cost', s['cost_any'] + s['cost_none'] == P and s['cost_any'] > P / 2),
 ('V-B: the six device-class designs: two on two to six Raspberry Pi boards (N008, N009) are among them', {'N008', 'N009', 'n3910', 'r0043'} <= set(c['device_measured']) and len(c['device_measured']) == 6),
 ('V-B: none of the device-class designs that name their hardware runs on a microcontroller-class sensor', hw_ok),
 ('V-C: the aggregator sees the updates in most designs', s['hid_server_aggregator'] < P / 2),
 ('V-C: consortium or permissioned ledgers are the norm, public ledgers rare', s['ledger_consortium_permissioned'] > max(s['ledger_public'], s['ledger_private'], s['ledger_not_stated']) and s['ledger_public'] <= 5),
 ('V-C/VI-A: the ledger records and rewards far more often than it checks', s['role_record_audit'] > 2 * s['ledger_checks_updates'] and s['role_incentive_reputation'] > s['ledger_checks_updates']),
 ('V-C/VI-A: trust is moved more often than removed', s['trusted_any_party'] > s['trusted_none']),
 ('VI-B: C2 (hidden from every checker or aggregator) is met by 7 designs, C1 by 6 and C3 by 13', (s['gap3_c1'], s['gap3_c2'], s['gap3_c3']) == (6, 7, 13)),
 ('VI-A: edge named by most, 5G or 6G by a quarter', s['en_edge'] > P / 2 and 0.2 <= s['en_5g_6g'] / P <= 0.3),
 ('VI-A: mechanisms are often combined (two or more in most)', s['mech_two_or_more'] > P / 2),
 ('V-D/VI-A: denial of service is tested by none', s['tested_dos_ddos'] == 0),
 ('VI-A: claims run ahead of tests for every named threat', all(s[f'claimed_{t}'] > s[f'tested_{t}'] for t in ('poisoning', 'byzantine_malicious', 'sybil_fake', 'free_riding'))),
 ('IV-F (V128): the designs were evaluated mostly in simulation, and where a scale is stated it is one hundred or fewer in most designs',
  s['env_simulation'] > P / 2 and s['scale_up_to_10'] + s['scale_11_to_100'] > (P - s['scale_not_stated']) / 2),
 ('VI-B: the one design meeting two conditions is N004 (C2 and C3)', c['gap3_two'] == ['N004'] and 'N004' in c['gap3_c2'] and 'N004' in c['gap3_c3']),
 ('VI-B: no design measured on device-class hardware also reports a test against a named threat', not any(k in c['device_measured'] for k in c['gap3_c3'])),
 ('VIII: the checker sees the updates it checks in most designs that check', (s['sees_yes'] + s['sees_partly']) > (P - s['checker_none']) / 2),
 ('V-D: ZKPs that establish a stated property of the update are the minority of ZKP uses', s['zk_stated_update'] < s['zk_used'] / 2),
 ('V takeaway: most designs measure on servers or in simulation', s['where_server_workstation'] + s['where_simulation'] > P / 2),
 # retired in V128: the sentence of V100 and earlier on the steps of the conditions is no longer in the paper
 ('abstract/VI-A (V89): no design reports a test against denial of service', s['tested_dos_ddos'] == 0),
 ('VI-B (V89): in most designs a party that checks or aggregates sees an individual update (C2 unmet in most)', s['gap3_c2'] < P / 2),
 ('VI-B (V89): most designs report no test against poisoning, malicious or fake participants or free riding (C3 unmet in most)', s['gap3_c3'] < P / 2),
 ('IV-D/V-A (V128): an honest majority of a committee or of the nodes is the trust most often placed, and several designs still trust the server, aggregator or task publisher',
  s['trusted_committee_honest_majority'] == max(v for k, v in s.items() if k.startswith('trusted_') and k not in ('trusted_any_party', 'trusted_none', 'trusted_not_stated', 'trusted_other'))
  and s['trusted_server_aggregator'] >= 3),
 # V95: the sentences that read the result charts
 ('IV-F (V128): computation or training time is the cost reported most often, followed by latency and communication',
  s['cost_computation_time'] > max(s['cost_latency'], s['cost_communication']) and min(s['cost_latency'], s['cost_communication'])
  > max(s[k] for k in ('cost_storage', 'cost_throughput', 'cost_gas', 'cost_energy'))),
 # retired in V128: superseded by the registration of IV-F (V128) above (all but cost_none designs report some cost)
 ('V-C (V95): few designs measured a cost where an NG-IoT deployment would run (device-class hardware)', s['where_device_class'] < P / 4),
 ('V-D (V95): a confidentiality mechanism does not by itself conceal the update from the aggregator (HE, secret sharing, SMPC each fall short)',
  s['conceal_he'] < s['mech_he'] and s['conceal_secret_sharing'] < s['mech_secret_sharing'] and s['conceal_smpc'] < s['mech_smpc']),
 ('V-E (V95): the content checks are those that observe the update; only a few of them do so without observing it',
  s['cc_content_no'] < s['cc_content'] / 4 and s['cc_content_yes'] + s['cc_content_partly'] > s['cc_content'] / 2),
 ('V-E (V95): one further design verifies an inference but no update; two verify nothing', s['cc_other_nocheck'] == 1 and s['cc_none'] == 2),
 # V98: the claims of the flow rewrite (story drafts 01-07, 2 December 2026)
 ('abstract/VI-A/VIII (V98): almost none reports checking an update without seeing it', s['cc_content_no'] <= P / 10 and s['cc_content_no'] < s['cc_content'] / 4),
 ('V-D/VI-A (V98): concealed from the ledger nodes in most designs, from the aggregator in fewer than half', s['hid_ledger_nodes'] > P / 2 and s['hid_server_aggregator'] < P / 2),
 ('V-D (V98): the updates are concealed from the server or aggregator in fewer designs than from the ledger nodes or an outside attacker',
  s['hid_server_aggregator'] < min(s['hid_ledger_nodes'], s['hid_external_attacker'])),
 ('V-D (V98): this gap persists although most designs combine mechanisms', s['mech_two_or_more'] > P / 2),
 ('V-D (V98): the mechanisms listed in descending order (ZKPs, HE, DP, secret sharing, pseudonyms, SMPC, masking, TEE)',
  s['mech_zkp'] >= s['mech_he'] >= s['mech_dp'] >= s['mech_secret_sharing'] >= s['mech_pseudonyms_anonymity'] >= s['mech_smpc'] >= s['mech_masking_secure_aggregation'] >= s['mech_tee']),
 ('V-D/VI-A (V98): the ledgers record far more often than they verify; verification is rarer than every other role',
  s['role_record_audit'] > 2 * s['ledger_checks_updates'] and max(s['ledger_checks_updates'], s['ledger_verifies_other']) < min(s['role_record_audit'], s['role_identity_access'], s['role_incentive_reputation'], s['role_replaces_server'], s['role_aggregation'])),
 ('V-D (V98): few designs engage with the law (a law named, erasure addressed)', s['laws_named'] < P / 4 and s['erasure_addressed'] < P / 4),
 ('V-E (V98): the verifying party observes the update in most designs', s['sees_yes'] + s['sees_partly'] > P / 2),
 ('V-E (V98): ZKPs are presented as concerning the update in only a minority of the designs that use them', s['zk_claimed_update'] < s['zk_used'] / 2),
 ('V-E (V98): the gap between addressed and tested widens from poisoning to the threats from participants',
  s['tested_poisoning'] / s['claimed_poisoning'] > max(s['tested_learning_byzantine_malicious'] / s['claimed_learning_byzantine_malicious'],
                                                       s['tested_learning_sybil_fake'] / s['claimed_learning_sybil_fake'],
                                                       s['tested_learning_free_riding'] / s['claimed_learning_free_riding'])),
 ('V-E (V98): for every threat in the threats table, fewer designs report a test than address it', (lambda rows: bool(rows) and all(a > t for a, t in rows))(
  [(int(m.group(1)), int(m.group(2))) for m in re.finditer(r'(?m)^\| [^|]+ \| (\d+)[^|]*\| (\d+)[^|]*\|$', (B / 'tables' / 'threats.md').read_text(encoding='utf-8'))])),
 ('V-E/VI-A (V98): the evaluations are mostly simulations or experiments on servers; real devices and emulation are rare',
  s['env_simulation'] > P / 2 and s['env_server_experiment'] > P / 2 and s['env_real_devices'] + s['env_emulation'] < P / 4),
 # retired in V128: the paper no longer states that no design exceeds a thousand clients (three do, after the record correction)
 ('V-E/VII-A (V98): only a few designs link their code', s['code_yes'] < P / 10),
 ('V-C/VI-A/VIII (V98): most designs name the edge, but few measured their cost there', s['en_edge'] > P / 2 and s['where_device_class'] < P / 4),
 ('V-C (V98): edge computing is the enabler named most often', s['en_edge'] > max(s['en_5g_6g'], s['en_cloud'], s['en_mec'])),
 ('V-C (V98): fewer still measured over a network link than on device-class hardware', s['network_measured_own'] < s['where_device_class']),
 ('V-B (V98): group 1, the check usually observes what it checks', s['grp1_sees'] > s['grp1_n'] / 2),
 ('V-B (V98): group 2 conceals the update from the aggregator most often of the three groups',
  s['grp2_hid'] / s['grp2_n'] > max(s['grp1_hid'] / s['grp1_n'], s['grp3_hid'] / s['grp3_n'])),
 ('V-B (V98): the three groups hold every design once', s['grp1_n'] + s['grp2_n'] + s['grp3_n'] == P),
 ('I-A (V129): the closest surveys (Ferrag, Tran-Truong, Shawkat and Khalaifat et al.) mention data-protection law only in passing and do not address free riding',
  sorted(c['sv_closest']) == sorted(['S010', 'O078', 'S021', 'p0617']) and all(field(k, 'regulation') == 'mentioned' and field(k, 'free_riding') == 'absent' for k in c['sv_closest'])),
 ('I-A (V129): only two surveys treat data-protection law: Kucur and Zaimia; Laidi et al. mention it',
  sorted(k for k in SH if field(k, 'regulation') == 'subject') == ['p0156', 'p0435'] and field('p0408', 'regulation') == 'mentioned'),
 # V101: the claims of the standard rewrite (2 December 2026)
 ('abstract/V-C/VI-A/VIII (V101): ZKPs, HE and DP are the most common techniques, ZKPs the most common of all',
  s['mech_zkp'] >= s['mech_he'] >= s['mech_dp'] > max(v for k, v in s.items() if k.startswith('mech_') and 'other' not in k
                                                       and k not in ('mech_zkp', 'mech_he', 'mech_dp', 'mech_two_or_more', 'mech_ldp'))),
 ('abstract/VI-A/VIII (V101): the blockchain is used mainly to record and audit the training',
  s['role_record_audit'] > P / 2 and s['role_record_audit'] == max(v for k, v in s.items() if k.startswith('role_') and 'other' not in k)),
 ('abstract/VIII (V101): tests against malicious or fake participants and free riding are rarer than tests against poisoning',
  max(s['tested_learning_byzantine_malicious'], s['tested_learning_sybil_fake'], s['tested_learning_free_riding']) < s['tested_poisoning']),
 ('abstract/VI-B/VIII (V101): most ledgers store an item that may count as personal data; few address erasure',
  s['onchain_a'] > P / 2 and s['erasure_addressed'] < P / 4),
 ('VI-A (V101): updates protected from the ledger and outsiders more often than from the aggregator; the verifier observes them in most designs',
  s['hid_server_aggregator'] < min(s['hid_ledger_nodes'], s['hid_external_attacker']) and s['sees_yes'] + s['sees_partly'] > P / 2),
 ('VI-A (V101): where a scale is stated, it is mostly one hundred clients or fewer',
  s['scale_up_to_10'] + s['scale_11_to_100'] > (P - s['scale_not_stated']) / 2),
 ('VI-B (V101): no design tests every attack it claims to counter (QA3)', s['qa_qa3_yes'] == 0),
 ('VI-B (V101): several designs that test an attack leave the attack undescribed', len(c['attack_not_described']) >= 3),
 ('IV-D/V-B (V128): RBPFL (N020) is the only design that addresses erasure', c['erasure_addressed'] == ['N020']),
 ('VI-B (V101): the three designs that verify an update without observing it are N004, N015 and n1640', c['cc_content_no'] == ['N004', 'N015', 'n1640']),
 ('VI-B (V101): only a few designs measured their own cost over a network link', s['network_measured_own'] < P / 10),
 # V102: the claims of the story-first revision (8 December 2026)
 ('abstract/V-A/VII (V102, V123): privacy and security rarely meet: no design has more than four of the six properties aligned with the RQs, none has all, '
  'and fewer than a quarter both conceal the update from the aggregator and test an attack',
  s['gaps_max'] == 4 and s['gaps_all'] == 0 and s['gaps_concealed_and_tested'] < P / 4),
 ('IV-D/V-A/VII (V102): most designs combine several techniques, but fewer than half conceal the update from the aggregating party',
  s['mech_two_or_more'] > P / 2 and s['hk_hidden'] < P / 2 and s['gaps_col_concealed'] == s['hk_hidden']
  and s['hk_hidden'] + s['hk_noised'] + s['hk_seen'] == P),
 ('IV-B (V102): group 2 conceals the update most often of the three groups, but few of its designs test an attack',
  s['grp2_hid'] / s['grp2_n'] > max(s['grp1_hid'] / s['grp1_n'], s['grp3_hid'] / s['grp3_n']) and s['grp2_tested'] < s['grp2_n'] / 4),
 ('IV-B (V102): group 3 is the largest group', s['grp3_n'] > max(s['grp1_n'], s['grp2_n'])),
 ('IV-B (V102): group 1 conceals the update from the aggregating party least often (concealed as Section III-E defines it)',
  s['grp1_hid'] / s['grp1_n'] < min(s['grp2_hid'] / s['grp2_n'], s['grp3_hid'] / s['grp3_n'])),
 ('IV-E (V102): the blockchain verifies the updates in a minority of designs', s['ledger_checks_updates'] < P / 2),
 ('IV-G (V123): no design has more than four of the six properties aligned with the RQs; Kalapaaking et al. (N004) is the only one with four: concealed, no personal data on the ledger, privacy-preserving verification, attack tested',
  s['gaps_max'] == 4 and c['gaps_max_designs'] == ['N004'] and c['gaps_rows']['N004']['concealed']
  and c['gaps_rows']['N004']['no_personal_data_on_the_ledger'] and c['gaps_rows']['N004']['privacy_preserving_verification']
  and c['gaps_rows']['N004']['attack_tested'] and sum(c['gaps_rows']['N004'].values()) == 4),
 ('IV-G (V128): the claim that no party need be trusted is the rarest property, followed by privacy-preserving verification',
  s['gaps_col_no_trusted_party'] < s['gaps_col_privacy_preserving_verification']
  < min(v for k, v in s.items() if k.startswith('gaps_col_') and k not in ('gaps_col_no_trusted_party', 'gaps_col_privacy_preserving_verification'))),
 ('IV-G (V123): the columns of the gap map agree with the counts the text gives elsewhere',
  (s['gaps_col_no_trusted_party'], s['gaps_col_privacy_preserving_verification'], s['gaps_col_attack_tested'], s['gaps_col_cost_on_device'],
   s['gaps_col_no_personal_data_on_the_ledger'])
  == (s['trusted_none'], s['cc_content_no'], s['primary'] - s['no_attack_tested'], s['where_device_class'], s['onchain_b'])),
 ('abstract/VII (V102): few designs measure their cost on resource-constrained devices; few check an update without observing it; most rely on a trusted party',
  s['where_device_class'] < P / 4 and s['cc_content_no'] <= P / 10 and s['trusted_any_party'] > P / 2),
 # V103: the abstract, the opening and the Conclusion from the author's eight answers (8 December 2026)
 ('abstract/VII (V103): security is often claimed but not tested (every threat), none tests denial of service; poisoning claimed by more than tested',
  all(s[f'claimed_{t}'] > s[f'tested_{t}'] for t in ('poisoning', 'byzantine_malicious', 'sybil_fake', 'free_riding')) and s['tested_dos_ddos'] == 0),
 ('abstract/VII (V128): few verify an update without observing it; most rely on a trusted party, and several still trust the server or aggregator the ledger was meant to replace',
  s['cc_content_no'] <= P / 10 and s['trusted_any_party'] > P / 2 and s['trusted_server_aggregator'] >= 3),
 ('VII (V103, V123): no design has more than four of the six properties', s['gaps_max'] == 4 and s['gaps_all'] == 0),
 ('I-A (V109, V123): all the related surveys treat privacy techniques (stated in the key of the survey map); no design has more than four of the six properties',
  s['sv_privacy_yes'] == s['secondary'] and s['gaps_max'] == 4),
 ('III-D (V112): the records screened in all match Fig. 3 (main screening, the focus-rule records re-checked, the R-S1 records)',
  s['screened_all'] == s['screened'] + s['auto_focus'] + s['rs1_tool_screened'] and
  f"Records screened (n = {s['screened_all']:,})" in __import__('re').sub(r'<[^>]+>', '', (B / 'figures' / 'prisma.svg').read_text(encoding='utf-8'))),
 ('IV-E (V112): ZKPs used by more designs than list them as a privacy-preserving technique', s['zk_used'] > s['mech_zkp']),
 ('VI (V102): the supplementary search with ledger and zero-knowledge terms: its candidates, the reports kept, those assessed and found eligible',
  s['szk_assessed'] + s['szk_not_retrieved'] == s['szk_kept'] and s['szk_eligible_designs'] + s['szk_eligible_surveys'] + s['szk_excluded'] == s['szk_assessed']),
 ('IV-C (V126): the number of techniques a design combines does not indicate concealment (more designs combine two or more than conceal the update)',
  s['mech_two_or_more'] > s['hk_hidden']),
 ('V-A (V126): fewer than half of the designs that address poisoning test it', s['tested_poisoning'] < s['claimed_poisoning'] / 2),
 ('V-A (V126): in most of the designs that use ZKPs, the proof concerns a property other than the update or its training', s['zk_not_update'] > s['zk_used'] / 2),
 # V129: the claims of the first read as Dr Rathore of V129
 ('IV-F (V129): most designs name their data sets (QA1) and their baselines (QA2); only a few report their results without an inconsistency (QA6)',
  s['qa_qa1_yes'] > P / 2 and s['qa_qa2_yes'] > P / 2 and s['qa_qa6_yes'] <= P / 10 and s['qa_cons_no'] > P / 2),
 ('IV-E (V129): compared with poisoning, a smaller share of the designs that address malicious or fake participants or free riding test them',
  s['tested_mal_fake'] / s['claimed_mal_fake'] < s['tested_poisoning'] / s['claimed_poisoning'] and
  s['tested_free_riding'] / s['claimed_free_riding'] < s['tested_poisoning'] / s['claimed_poisoning'] and s['tested_free_riding'] == 1),
 ('IV-B (V129): group 1 conceals the update from the aggregator less often than groups 2 and 3; group 3 is the largest',
  s['grp1_hid'] / s['grp1_n'] < min(s['grp2_hid'] / s['grp2_n'], s['grp3_hid'] / s['grp3_n']) and s['grp3_n'] > max(s['grp1_n'], s['grp2_n'])),
 ('VII (V129): no design combines all the properties; few verify an update without observing it; most ledgers store data that would remain personal data',
  s['gaps_all'] == 0 and s['gaps_col_privacy_preserving_verification'] <= P / 10 and s['gaps_col_no_personal_data_on_the_ledger'] < P / 2),
 ('IV-A (V129): edge computing is the enabler named most often, considerably more often than 5G and 6G', s['en_edge'] >= 2 * s['en_5g_6g']),
 ('II-E (V129): many designs also address a malicious or curious server or aggregator and collusion',
  s['claimed_malicious_server_aggregator'] >= P / 3 and s['claimed_collusion'] >= P / 3),
]
bad = 0
for what, ok in CLAIMS:
    print(('PASS ' if ok else 'FAIL ') + what); bad += not ok
print(f'{len(CLAIMS) - bad} pass, {bad} fail')
raise SystemExit(1 if bad else 0)
