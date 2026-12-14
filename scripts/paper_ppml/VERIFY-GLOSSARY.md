# Glossary for the verifiers: the review's own terms, categories and grades

The verifiers judge whether each item the review states about a study is true of that study's original full text
(`VERIFY-ITEMS-READER-PROMPT.md`). Many items use the review's own categories. Judge such an item by asking whether the paper's content fits
the category **as defined here**; the category's name alone is not the test.

## Grades of the surveys (record answer S1; Fig. 2; Table S12)

A survey's coverage of each subject is graded:
- `subject` (Table S12: Yes): the survey devotes a section, a subsection or a table of its own to the subject;
- `mentioned` (Table S12: Partial): the subject appears without such treatment (a paragraph, a sentence, an item in a list);
- `absent` (Table S12: No): the subject does not appear.
A paragraph, however long, is "mentioned"; only a section, a subsection or a table makes "subject".

Subjects: `fabric` = the NG-IoT setting (the IoT, its devices, edge or fog tiers and the 5G, 6G or other networks that link them);
`privacy` = privacy-preserving techniques; `trust` and `blockchain` = ledgers and the verification of updates; `attacks`; `regulation` =
data-protection law; `poisoning`, `malicious_fake` (Byzantine, Sybil or fake participants), `free_riding`.

## The design records (answers P1 to P5) and the tables and figures computed from them

- `costs_reported`: costs for which the paper reports a measured or computed value for the proposed design (not a baseline, a requirement
  or future work): computation-time, latency, throughput, storage (memory counts), communication, gas, energy, none.
- `cost_where`: where those costs were measured: device-class (boards and devices of the kind deployed in the IoT, e.g. Raspberry Pi,
  Jetson, smartphones), server-workstation (a server, PC, workstation or cloud machine), simulation (no machine named), not-stated.
- `device_measured` / `network_measured`: whether a cost was measured on device-class hardware / over a real or emulated network link.
- `environment`: real-devices (physical IoT devices or a test bed), emulation, simulation (a simulator or simulated participants),
  server-experiment (experiments on data sets on servers, PCs or cloud machines), none, not-stated.
- `scale`: the largest number of clients, nodes, users, devices or participants in the paper's own evaluation.
- `mechanisms`: the privacy-preserving techniques the design uses (DP, LDP, HE, SMPC, secret-sharing, masking-secure-aggregation, TEE,
  ZKP, functional-encryption, pseudonyms-anonymity, encryption-in-transit-only = encryption of the channel only, other).
- `protects` / `hidden_from`: what a technique protects (raw data, updates, global model, identity) and from which party.
- **Concealed from the aggregator** (Section III-E; Fig. 8(a); the property "Concealed" of Fig. 11): the update reaches the aggregating
  party in a form that party cannot read: encrypted under a key it does not hold, split into secret shares no single party can read,
  masked, or inside an enclave whose host cannot read it. Noise alone (DP, LDP) does not count ("noise only"), nor does encryption under a
  key the aggregating party holds, nor encryption of the channel only.
- `ledger`: public, consortium-permissioned, private. `on_chain`: what the ledger holds (plain or protected updates, hashes or
  commitments, proofs, the global model, reputation scores, identities and keys, rewards or payments, logs and metadata).
- **Personal data on the ledger** (Fig. 8(b)): identities and keys, protected or plain updates, reputation scores and payments remain
  personal data where they relate to a person; hashes, commitments, models, aggregates and logs depend on the scheme; a proof reveals nothing
  about its witness (the secret input from which it is generated).
- `roles` of the ledger: record-audit, aggregation, update-verification, proof-verification, incentive-reputation, identity-access,
  replaces-server.
- `trusted`: parties the proposed design itself assumes trusted or honest: none (the paper states no party need be trusted),
  trusted-authority-key-centre, certificate-authority, server-aggregator, non-colluding-servers, enclave-TEE, committee-honest-majority (an
  honest majority of a committee or of the nodes), trusted-setup, other, not-stated (no trust assumption stated).
- `personal_data_on_chain` (extraction guide, P7: "whether personal data could reach the chain"): yes when the ledger holds items that
  relate to a person (identifiers of users or devices, keys, protected or plain updates, reputation scores, payments, data records), no
  when it holds none of these, unclear when the paper does not say what the ledger holds. The paper need not use the words "personal data".
- `erasure`: addressed = the design provides for removing data from the ledger; mentioned; not-addressed.
- `checked` (what is verified): test-accuracy-quality = the model's performance or quality on data (accuracy, loss, error such as MAE);
  similarity-distance; norm-bound; correct-training; correct-aggregation; identity-membership; contribution-reputation; anomaly-detection.
  `checker_sees_update`: whether the verifying party observes the update (yes, partly = in part or with noise added, no, unclear).
- **Privacy-preserving verification** (Fig. 11): each update is verified without the verifying party observing it.
- `claimed` / `tested`: threats the design addresses / that the paper tests with an attack: poisoning, backdoor, byzantine-malicious,
  sybil-fake, free-riding, inference-privacy-attack, malicious-server-aggregator, collusion, dos-ddos, single-point-of-failure, tampering
  (the alteration of or interference with model data, records or messages, in transit or on a server).
- **An attack on the learning**: poisoning (backdoors included), or an attack by malicious (Byzantine), fake (Sybil) or free-riding
  participants. Inference and tampering are not attacks on the learning.
- **Fig. 7, the main role of the blockchain**: group 1, the ledger's nodes or contracts are stated to verify each update or its training,
  or a proof about each update (even where the test is not described); group 2, the ledger aggregates the updates or replaces the
  aggregation server; group 3, the ledger records the training, controls admission or pays rewards, and aggregation takes place off it.

## Quality appraisal (Table VII)

- QA1 named data sets: Yes, at least one named data set; Partial, data sets described but none named; No, none.
- QA2 named baselines: Yes, compared with at least one named scheme; No, none.
- QA3 tests of claimed attacks: Yes, an experiment or simulation executes every attack on the learning or on privacy the design claims to
  counter; Partial, some of them; No, none reported or none claimed.
- QA4 cost on devices or links: Yes, a cost measured on device-class hardware or over a network link; Partial, a network link measured
  for a baseline only; No, neither.
- QA5 link to code: Yes, a link is provided; No, none.
- QA6 consistency: Yes, no inconsistency found; Partial, one minor inconsistency; No, a value, claim or protocol step that differs between
  two places, or a result claimed but not reported.
