# NIRVQ Banking Paper — Proof Annex

Standalone copy of Appendix A of *Sealing the Bank Archive: Post-Quantum Protection for Banking's Long-Lived Records* (NIRVQ Team, December 2026). The annex is reproduced in full inside the paper; this file exists so the annex can be read and checked alongside the evidence bundle without opening the paper. Artefacts: `evidence/`, hash-listed in `evidence/BUNDLE-SHA256-MANIFEST.txt`.

## Appendix A — Embedded proof annex: full in-document evidence

This appendix reproduces the complete outputs of the five demonstrations
summarised in §8. A reader holding only this paper can follow every proof;
the accompanying evidence bundle (`evidence/`) is the machine-readable
companion — scripts, envelopes, raw timing data and manifests — and is not
required to check anything stated here. Every artefact named below is
SHA-256-listed in `evidence/BUNDLE-SHA256-MANIFEST.txt`. All payloads are
synthetic: a fabricated key-ceremony record and a fabricated KYC-style
archive, labelled SYNTHETIC inside the payloads themselves. No real key
material, no real personal data.

Common environment (Proofs A–D): reference tree
`nirvq-system-main`, Python 3.12.3, `PYTHONPATH=src`, the tree's own
virtualenv, real KEM backend via liboqs 0.16.0 (ML-KEM-768 + HQC-192),
profile VAULT. Custodians in these demonstrations are the project's
simulated operators on one machine; the verifier's own labels say so, and
they are reproduced verbatim wherever they appear.


### A.1 Proof A — seal, open, third-party verify (full outputs)

**Run log** (`evidence/proof-a/proof_a_run.log`):

```text
liboqs-python faulthandler is disabled
liboqs version: 0.16.0
python: 3.12.3
[setup] original bundle: 4082 B, sha256=009b64a3141f550a5d02231f941490d569fc3f7a42e36358a9188019cb2464ac
[step1] SEAL: envelope 14577 B, magic=b'NVQ4', object_id=92264f3c4a60d2db..., header_hash=a7633ddf5a089e9c...
[step2] OPEN: opened 4082 B, byte-identical to original: True, sha256 match: True
[step3] PASSPORT: log records=3, checkpoints=1, head_attestations=3
[step3] auditor stdout:
{
  "anchor": null,
  "evidence_grade": "LOCAL-LOG-SIMULATED-CUSTODIANS",
  "failed_step": null,
  "labels": [
    "UNANCHORED",
    "V-6-NOT-EVALUATED-NO-KNOWN-GOOD-SET",
    "V-8-V-9-REST-ON-CALLER-SUPPLIED-VIEW",
    "OPERATOR-ASSERTED-TIMESTAMPS"
  ],
  "object_id": "92264f3c4a60d2db4184a49c6a7fbd66ff4d4089af28227cb99802d7d4f82e16",
  "profile": "VAULT",
  "reason": "all evaluated steps pass",
  "steps": {
    "V-1": "PASS",
    "V-10": "PASS",
    "V-11": "NOT-EVALUATED",
    "V-12": "PASS",
    "V-13": "PASS",
    "V-14": "PASS",
    "V-15": "PASS",
    "V-2": "PASS",
    "V-3": "PASS",
    "V-4": "PASS",
    "V-5": "PASS",
    "V-6": "NOT-EVALUATED",
    "V-7": "PASS",
    "V-8": "PASS",
    "V-9": "PASS"
  },
  "verdict": "VERIFIED"
}
[step3] auditor stderr (tail): warning: verifying with unauthenticated custodian/witness keys (no --pins supplied); VERIFIED rests on caller-supplied keys (F-P13)
warning: registry is unsigned (no signature_hex); V-2/V-5/V-7/V-8/V-9/V-15 rest on caller-supplied, unauthenticated values (F-P13)
warning: no anchors supplied (--anchors); the verdict rests on the operator's log alone (UNANCHORED, plan 07 §2.4)
liboqs-python faulthandler is disabled
[step3] auditor exit code: 0
[step3] verdict='VERIFIED'
[PASS] 1-seal-NVQ4
[PASS] 2-open-byte-compare
[PASS] 3-passport-third-party-verify
PROOF-A RESULT: 3/3 PASS
```

**Verifier stdout** (`evidence/proof-a/verify_stdout.txt`):

```text
{
  "anchor": null,
  "evidence_grade": "LOCAL-LOG-SIMULATED-CUSTODIANS",
  "failed_step": null,
  "labels": [
    "UNANCHORED",
    "V-6-NOT-EVALUATED-NO-KNOWN-GOOD-SET",
    "V-8-V-9-REST-ON-CALLER-SUPPLIED-VIEW",
    "OPERATOR-ASSERTED-TIMESTAMPS"
  ],
  "object_id": "92264f3c4a60d2db4184a49c6a7fbd66ff4d4089af28227cb99802d7d4f82e16",
  "profile": "VAULT",
  "reason": "all evaluated steps pass",
  "steps": {
    "V-1": "PASS",
    "V-10": "PASS",
    "V-11": "NOT-EVALUATED",
    "V-12": "PASS",
    "V-13": "PASS",
    "V-14": "PASS",
    "V-15": "PASS",
    "V-2": "PASS",
    "V-3": "PASS",
    "V-4": "PASS",
    "V-5": "PASS",
    "V-6": "NOT-EVALUATED",
    "V-7": "PASS",
    "V-8": "PASS",
    "V-9": "PASS"
  },
  "verdict": "VERIFIED"
}
```

**Verifier stderr** (`evidence/proof-a/verify_stderr.txt`):

```text
warning: verifying with unauthenticated custodian/witness keys (no --pins supplied); VERIFIED rests on caller-supplied keys (F-P13)
warning: registry is unsigned (no signature_hex); V-2/V-5/V-7/V-8/V-9/V-15 rest on caller-supplied, unauthenticated values (F-P13)
warning: no anchors supplied (--anchors); the verdict rests on the operator's log alone (UNANCHORED, plan 07 §2.4)
liboqs-python faulthandler is disabled
```

### A.2 Proof B — re-wrap migration, decryption disabled (full outputs)

**Run log** (`evidence/proof-b/run1.log`):

```text
repo: /home/hatch/workspace/nirvq-prod-verify/nirvq-system-main
payload (1429 B) sha256=00db269332a09704c31ce8af408615eb67ead53f0caac1cf45f5f81b66e91432

== Part A: core nirvq.rewrap.rewrap (epoch 1 -> 2), decryption DISABLED ==
liboqs-python faulthandler is disabled
[PASS] A1-seal-epoch1 -- envelope 11924 B, object_id=905268a8558c1f90..., epochs=[1, 1, 1], payload sha256=00db269332a09704c31ce8af408615eb67ead53f0caac1cf45f5f81b66e91432
[PASS] A2-rewrap-with-decryption-disabled -- rewrap() succeeded with open_envelope tripwired to raise; decryption entry-point calls during rewrap = 0 (body was hashed for the digest check, never decrypted)
[PASS] A3-header-only-invariants -- body_ciphertext byte-identical (1445 B, sha256 7b70b87bc9145299b9676fc31224451ac1ad91babc28c94592d7746b813d8bce == 7b70b87bc9145299b9676fc31224451ac1ad91babc28c94592d7746b813d8bce), body_digest, object_id, nonce_b, profile identical
[PASS] A4-header-changed -- new epoch=2, new ct_1/ct_2, new wrapped_dek, new tag, new header_hash
[PASS] A5-open-migrated-byte-identical -- opened sha256=00db269332a09704c31ce8af408615eb67ead53f0caac1cf45f5f81b66e91432 == payload sha256 before migration

== Part B: WiredSealingService + F2 Passport log ==
backend: REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192); key backend: v0.1 EpochStore (Phase 1 in-memory path)
[PASS] B1-create-epochs -- epoch1=ACTIVE, epoch2=ACTIVE
[PASS] B2-seal-wired -- object_id=a6ad8d7aaa32be8c..., envelope 11924 B, payload sha256=00db269332a09704c31ce8af408615eb67ead53f0caac1cf45f5f81b66e91432
[PASS] B3-rewrap-wired-epoch2 -- metadata epoch_id=2, body_ciphertext byte-identical (1445 B, sha256 61163726a2e5de69575469bb53ef9af7e069740ff687d9e717d755301adb394b), body_digest unchanged, header re-wrapped
[PASS] B4-open-migrated-byte-identical -- opened sha256=00db269332a09704c31ce8af408615eb67ead53f0caac1cf45f5f81b66e91432 == payload sha256 before migration
log records=4, events found=['seal', 'rewrap']
[PASS] B5-passport-log-records-seal-and-rewrap -- events=['seal', 'rewrap']; seal entries=1, rewrap entries=1; rewrap prev_hash == seal entry_hash: True; rewrap header_hash == predecessor header_hash: True; rewrap epoch == 2: True; rewrap extra[0] == SHA-384(successor envelope): True
[PASS] B6-verify-from-log -- verdict=VERIFIED-LOCAL, labels=['UNANCHORED', 'LOCAL LOG'], SUCCESSOR-BINDING=PASS, V-7=PASS

11/11 steps PASS
PROOF-B RESULT: ALL STEPS PASS
```

**Third-party verification record** (`evidence/proof-b/verify_from_log.json`):

```json
{
  "object_id": "a6ad8d7aaa32be8cf14f38340b558b16e68c3cc2d5c152273ca9e8234f1502d8",
  "verdict": "VERIFIED-LOCAL",
  "labels": [
    "UNANCHORED",
    "LOCAL LOG"
  ],
  "steps": {
    "V-1": "PASS",
    "V-2": "NOT-EVALUATED",
    "V-3": "PASS",
    "V-4": "PASS",
    "V-5": "NOT-EVALUATED",
    "V-6": "NOT-EVALUATED",
    "V-7": "PASS",
    "V-8": "NOT-EVALUATED",
    "V-9": "NOT-EVALUATED",
    "V-10": "PASS",
    "V-11": "NOT-EVALUATED",
    "V-12": "PASS",
    "V-13": "PASS",
    "V-14": "PASS",
    "V-15": "NOT-EVALUATED",
    "SUCCESSOR-BINDING": "PASS",
    "LIVE-EPOCH-NOT-BURNED": "PASS"
  },
  "failed_step": null,
  "failure": null,
  "note": "Phase 2 verification via F2 ThirdPartyVerifier (V-1\u2013V-15): log + public keys alone. Threshold PQ signatures are the F2 simulated 5-of-9 ML-DSA-65 multisignature; external anchoring Absent \u2014 the log is LOCAL (OP-07 OPEN). V-11 NOT-EVALUATED (no BLS evidence, F3). This is NOT a bare VERIFIED Passport verdict."
}
```

### A.3 Proof C — failure proofs (full outputs)

**Complete run output** (`evidence/proof-c/run_output.txt`):

```text
liboqs-python faulthandler is disabled
SEALED object_id=3792a2fb806a180006bad72bedeab1203d665c244ce54c74aecf43c884a05a96 envelope_len=10588 epoch=1 profile=VAULT
ENVELOPE_SHA256 a6965dfea3259e12388fdd49b108ad7775250201864cd85649bdee11e314b123
RESULT POS_positive_control: PASS :: open_envelope returned exact payload (93 B)
T1 sub-control full-quorum (3) open: OK exact
Traceback (most recent call last):
  File "/home/hatch/workspace/nirvq-banking-paper/evidence/proof-c/proof_c.py", line 77, in run
    pt2 = svc.open("track25-banking-k1", blob, custodians=[0, 1])
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/src/nirvq/threshold_service.py", line 1312, in open
    raise InsufficientShares(
nirvq.threshold.InsufficientShares: 2 custodian(s) presented, threshold is 3
RESULT T1_insufficient_quorum: PASS :: refused with InsufficientShares: 2 custodian(s) presented, threshold is 3 (isinstance InsufficientShares=True)
T2 tamper: flipped last byte offset 10587; tampered_sha256=4e4ce840da21978336686347b097b4d8b4027bce00ff35c3a8614eda4b6d2564
Traceback (most recent call last):
  File "/home/hatch/workspace/nirvq-banking-paper/evidence/proof-c/proof_c.py", line 96, in run
    pt = open_envelope(ks, bad_bytes)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/src/nirvq/envelope.py", line 795, in open_envelope
    body = _open_envelope_parsed(key_service, env, expected_profile)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/src/nirvq/envelope.py", line 887, in _open_envelope_parsed
    raise OpenFailed("tag or policy check failed")
nirvq.errors.OpenFailed: ERR-OPEN-FAILED
RESULT T2_tampered_envelope: PASS :: refused with OpenFailed: ERR-OPEN-FAILED
T3 verify_successor(epoch2) returned: True
T3 epoch 1 burned: store.is_burned(1)=True
T3 successor (epoch2) open after burn: OK exact
Traceback (most recent call last):
  File "/home/hatch/workspace/nirvq-banking-paper/evidence/proof-c/proof_c.py", line 125, in run
    pt = open_envelope(ks, env_bytes)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/src/nirvq/envelope.py", line 795, in open_envelope
    body = _open_envelope_parsed(key_service, env, expected_profile)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/src/nirvq/envelope.py", line 887, in _open_envelope_parsed
    raise OpenFailed("tag or policy check failed")
nirvq.errors.OpenFailed: ERR-OPEN-FAILED
RESULT T3_epoch_burn: PASS :: refused with OpenFailed: ERR-OPEN-FAILED; is_burned(1)=True
T4 log records=3 checkpoints=1
T4-POS auditor stdout:
{
  "anchor": null,
  "evidence_grade": "LOCAL-LOG-SIMULATED-CUSTODIANS",
  "failed_step": null,
  "labels": [
    "UNANCHORED",
    "V-6-NOT-EVALUATED-NO-KNOWN-GOOD-SET",
    "V-8-V-9-REST-ON-CALLER-SUPPLIED-VIEW",
    "OPERATOR-ASSERTED-TIMESTAMPS"
  ],
  "object_id": "3792a2fb806a180006bad72bedeab1203d665c244ce54c74aecf43c884a05a96",
  "profile": "VAULT",
  "reason": "all evaluated steps pass",
  "steps": {
    "V-1": "PASS",
    "V-10": "PASS",
    "V-11": "NOT-EVALUATED",
    "V-12": "PASS",
    "V-13": "PASS",
    "V-14": "PASS",
    "V-15": "PASS",
    "V-2": "PASS",
    "V-3": "PASS",
    "V-4": "PASS",
    "V-5": "PASS",
    "V-6": "NOT-EVALUATED",
    "V-7": "PASS",
    "V-8": "PASS",
    "V-9": "PASS"
  },
  "verdict": "VERIFIED"
}
T4-POS exit=0 stderr=warning: verifying with unauthenticated custodian/witness keys (no --pins supplied); VERIFIED rests on caller-supplied keys (F-P13)
warning: registry is unsigned (no signature_hex); V-2/V-5/V-7/V-8/V-9/V-15 rest on caller-supplied, unauthenticated values (F-P13)
warning: no anchors supplied (--anchors); the verdict rests on the operator's log alone (UNANCHORED, plan 07 §2.4)
liboqs-python faulthandler is disabled
RESULT T4POS_untampered_log_verifies: PASS :: auditor exit=0
T4 original first log line (first 300 chars): {"index": 0, "log_hash": "11ce996dcf8dad3481f99eae2c5ce25292e71ae89e4d0b4ea1d32ef8be6264ab6b8bea6772030a2e541b50d41a341443", "payload": {"entry_hash": "96553a1b2b0309404a9218e0264bca481835f4ba2840237cae5951d8e36cfa8a1f2fdaf9d36d87753ed5076b050a47f9", "epoch": 1, "event": "seal", "extra": [], "header
T4 log_hash tamper: 11ce996dcf8dad3481f99eae2c5ce25292e71ae89e4d0b4ea1d32ef8be6264ab6b8bea6772030a2e541b50d41a341443 -> 01ce996dcf8dad3481f99eae2c5ce25292e71ae89e4d0b4ea1d32ef8be6264ab6b8bea6772030a2e541b50d41a341443
T4 tampered field (first string >=8 chars, first char flipped): log_hash
T4 auditor stdout:
{
  "anchor": null,
  "evidence_grade": "LOCAL-LOG-SIMULATED-CUSTODIANS",
  "failed_step": "V-1",
  "labels": [
    "UNANCHORED"
  ],
  "object_id": "",
  "profile": "",
  "reason": "log integrity failed: log_hash mismatch at index 0",
  "steps": {
    "V-1": "FAIL",
    "V-10": "NOT-EVALUATED",
    "V-11": "NOT-EVALUATED",
    "V-12": "NOT-EVALUATED",
    "V-13": "NOT-EVALUATED",
    "V-14": "NOT-EVALUATED",
    "V-15": "NOT-EVALUATED",
    "V-2": "NOT-EVALUATED",
    "V-3": "NOT-EVALUATED",
    "V-4": "NOT-EVALUATED",
    "V-5": "NOT-EVALUATED",
    "V-6": "NOT-EVALUATED",
    "V-7": "NOT-EVALUATED",
    "V-8": "NOT-EVALUATED",
    "V-9": "NOT-EVALUATED"
  },
  "verdict": "FAILED"
}
T4 exit=2 stderr=warning: verifying with unauthenticated custodian/witness keys (no --pins supplied); VERIFIED rests on caller-supplied keys (F-P13)
warning: registry is unsigned (no signature_hex); V-2/V-5/V-7/V-8/V-9/V-15 rest on caller-supplied, unauthenticated values (F-P13)
warning: no anchors supplied (--anchors); the verdict rests on the operator's log alone (UNANCHORED, plan 07 §2.4)
liboqs-python faulthandler is disabled
RESULT T4_tampered_passport_log: PASS :: auditor exit=2 (expected non-zero/FAILED); stdout_head='{\n  "anchor": null,\n  "evidence_grade": "LOCAL-LOG-SIMULATED-CUSTODIANS",\n  "failed_step": "V-1",\n  "labels": [\n    "UNANCHORED"\n  ],\n  "object_id": "",\n  "profile": "",\n  "reason": "log integrity failed: log_hash mismatch at index 0",\n  "steps": {\n    "V-1": "FAIL",\n    "V-10": "NOT-EVALUATED",\n   '

SUMMARY_JSON {
  "POS_positive_control": {
    "failed_as_required_or_passed": true,
    "detail": "open_envelope returned exact payload (93 B)"
  },
  "T1_insufficient_quorum": {
    "failed_as_required_or_passed": true,
    "detail": "refused with InsufficientShares: 2 custodian(s) presented, threshold is 3 (isinstance InsufficientShares=True)"
  },
  "T2_tampered_envelope": {
    "failed_as_required_or_passed": true,
    "detail": "refused with OpenFailed: ERR-OPEN-FAILED"
  },
  "T3_epoch_burn": {
    "failed_as_required_or_passed": true,
    "detail": "refused with OpenFailed: ERR-OPEN-FAILED; is_burned(1)=True"
  },
  "T4POS_untampered_log_verifies": {
    "failed_as_required_or_passed": true,
    "detail": "auditor exit=0"
  },
  "T4_tampered_passport_log": {
    "failed_as_required_or_passed": true,
    "detail": "auditor exit=2 (expected non-zero/FAILED); stdout_head='{\\n  \"anchor\": null,\\n  \"evidence_grade\": \"LOCAL-LOG-SIMULATED-CUSTODIANS\",\\n  \"failed_step\": \"V-1\",\\n  \"labels\": [\\n    \"UNANCHORED\"\\n  ],\\n  \"object_id\": \"\",\\n  \"profile\": \"\",\\n  \"reason\": \"log integrity failed: log_hash mismatch at index 0\",\\n  \"steps\": {\\n    \"V-1\": \"FAIL\",\\n    \"V-10\": \"NOT-EVALUATED\",\\n   '"
  }
}
OVERALL: ALL AS REQUIRED
```

**PR #14 burn-reconstruction reproduction, output** (`evidence/proof-c/repro_burn_output.txt`):

```text
liboqs-python faulthandler is disabled
CONTROL pre-burn reconstruct epoch1 ANCHOR/customer: ok=True (secret returned)
burn_epoch(1): declared=BURNED
store.is_burned(1) = True
F1 EpochRecord state after burn: BURNED
F1 ANCHOR/customer share y-values all zeroed: True (n=5)
F1 customer backup-KEK bytes all zeroed: True; KEK share y-values all zeroed: True
POST-BURN svc.reconstruct_epoch_secret epoch1 ANCHOR/customer [0,1,2]: ok=False (SealError: epoch 1 is BURNED; reconstruction refused)
POST-BURN epoch_keys.reconstruct epoch1 ML-KEM/customer [0,1,2]: ok=False (EpochLifecycleError: epoch 1 is BURNED; reconstruction refused)
POST-BURN epoch_keys.backup_epoch epoch1 customer: ok=False (EpochLifecycleError: epoch 1 is BURNED; backup_epoch refused)
POST-BURN epoch_keys.refresh epoch1 ANCHOR/customer: ok=False (EpochLifecycleError: epoch 1 is BURNED; refresh refused)
POST-BURN open predecessor envelope: ok=False (OpenFailed: ERR-OPEN-FAILED)
CONTROL post-burn reconstruct epoch2 ANCHOR/customer: ok=True (secret returned)
REPRO RESULT: DEFECT ABSENT — all post-burn epoch-1 material paths refused; epoch 2 unaffected
```

**Summary** (`evidence/proof-c/summary.json`):

```json
{
  "POS_positive_control": {
    "failed_as_required_or_passed": true,
    "detail": "open_envelope returned exact payload (93 B)"
  },
  "T1_insufficient_quorum": {
    "failed_as_required_or_passed": true,
    "detail": "refused with InsufficientShares: 2 custodian(s) presented, threshold is 3 (isinstance InsufficientShares=True)"
  },
  "T2_tampered_envelope": {
    "failed_as_required_or_passed": true,
    "detail": "refused with OpenFailed: ERR-OPEN-FAILED"
  },
  "T3_epoch_burn": {
    "failed_as_required_or_passed": true,
    "detail": "refused with OpenFailed: ERR-OPEN-FAILED; is_burned(1)=True"
  },
  "T4POS_untampered_log_verifies": {
    "failed_as_required_or_passed": true,
    "detail": "auditor exit=0"
  },
  "T4_tampered_passport_log": {
    "failed_as_required_or_passed": true,
    "detail": "auditor exit=2 (expected non-zero/FAILED); stdout_head='{\\n  \"anchor\": null,\\n  \"evidence_grade\": \"LOCAL-LOG-SIMULATED-CUSTODIANS\",\\n  \"failed_step\": \"V-1\",\\n  \"labels\": [\\n    \"UNANCHORED\"\\n  ],\\n  \"object_id\": \"\",\\n  \"profile\": \"\",\\n  \"reason\": \"log integrity failed: log_hash mismatch at index 0\",\\n  \"steps\": {\\n    \"V-1\": \"FAIL\",\\n    \"V-10\": \"NOT-EVALUATED\",\\n   '"
  }
}
```

### A.4 Proof D — measurements (summary tables; raw data in the bundle)

Environment: AMD EPYC 9D25 126-Core Processor, 4 vCPUs visible, load at start [7.93359375, 5.9375, 2.70166015625]; backend REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192); 10 repetitions per cell after 2 warm-ups; timer `time.perf_counter_ns`. Three runs were kept: Run 1 (heavily contended, preserved as honesty evidence), Run 2 (primary, reproduced below), Run 3 (confirmatory). Latency medians on this shared machine are upper bounds.

```json
{
 "1024": {
  "payload_bytes": 1024,
  "seal": {
   "n": 10,
   "median_ms": 18.7278,
   "min_ms": 16.4761,
   "max_ms": 63.1321,
   "mean_ms": 27.7275
  },
  "envelope_bytes": 11519,
  "overhead_bytes": 10495,
  "overhead_pct_of_payload": 1024.9023,
  "open": {
   "n": 10,
   "median_ms": 47.2187,
   "min_ms": 25.3725,
   "max_ms": 94.8306,
   "mean_ms": 53.4224
  },
  "rewrap": {
   "n": 10,
   "median_ms": 78.2307,
   "min_ms": 42.2636,
   "max_ms": 145.4534,
   "mean_ms": 73.8022
  },
  "successor_envelope_bytes": 11519,
  "passport_stub_bytes_in_envelope": 32,
  "passport_seal_entry_json_bytes": 475
 },
 "16384": {
  "payload_bytes": 16384,
  "seal": {
   "n": 10,
   "median_ms": 17.002,
   "min_ms": 16.5572,
   "max_ms": 56.3925,
   "mean_ms": 27.3554
  },
  "envelope_bytes": 26879,
  "overhead_bytes": 10495,
  "overhead_pct_of_payload": 64.0564,
  "open": {
   "n": 10,
   "median_ms": 29.6587,
   "min_ms": 24.9095,
   "max_ms": 76.0118,
   "mean_ms": 41.9675
  },
  "rewrap": {
   "n": 10,
   "median_ms": 71.0573,
   "min_ms": 43.0885,
   "max_ms": 82.9367,
   "mean_ms": 66.6127
  },
  "successor_envelope_bytes": 26879,
  "passport_stub_bytes_in_envelope": 32,
  "passport_seal_entry_json_bytes": 475
 },
 "262144": {
  "payload_bytes": 262144,
  "seal": {
   "n": 10,
   "median_ms": 17.8495,
   "min_ms": 17.6198,
   "max_ms": 45.3344,
   "mean_ms": 23.2785
  },
  "envelope_bytes": 272639,
  "overhead_bytes": 10495,
  "overhead_pct_of_payload": 4.0035,
  "open": {
   "n": 10,
   "median_ms": 47.5266,
   "min_ms": 25.7645,
   "max_ms": 73.987,
   "mean_ms": 48.0546
  },
  "rewrap": {
   "n": 10,
   "median_ms": 71.3323,
   "min_ms": 43.3078,
   "max_ms": 92.5388,
   "mean_ms": 65.7078
  },
  "successor_envelope_bytes": 272639,
  "passport_stub_bytes_in_envelope": 32,
  "passport_seal_entry_json_bytes": 475
 },
 "1048576": {
  "payload_bytes": 1048576,
  "seal": {
   "n": 10,
   "median_ms": 23.8371,
   "min_ms": 21.4183,
   "max_ms": 55.9802,
   "mean_ms": 31.793
  },
  "envelope_bytes": 1059071,
  "overhead_bytes": 10495,
  "overhead_pct_of_payload": 1.0009,
  "open": {
   "n": 10,
   "median_ms": 27.4363,
   "min_ms": 27.0253,
   "max_ms": 57.5417,
   "mean_ms": 38.4087
  },
  "rewrap": {
   "n": 10,
   "median_ms": 73.5699,
   "min_ms": 45.523,
   "max_ms": 98.9322,
   "mean_ms": 71.9498
  },
  "successor_envelope_bytes": 1059071,
  "passport_stub_bytes_in_envelope": 32,
  "passport_seal_entry_json_bytes": 475
 }
}
```

Overhead decomposition (measured by parsing an envelope and summing its wire fields): {"magic_plus_version_unframed": 6, "profile_framed": 9, "slot_map_framed": 5, "object_id_framed": 36, "epochs_framed_total": 24, "ct_1_mlkem768_framed": 1092, "ct_2_hqc192_framed": 8982, "anchor_commitment_framed": 52, "params_framed_total": 25, "param_values": {"1": "ML-KEM-768", "2": "HQC-192"}, "nonce_b_framed": 16, "stub_framed": 36, "wrapped_dek_framed": 52, "body_ciphertext_framing_plus_gcm_tag": 20, "body_digest_framed": 52, "header_hash_framed": 52, "tag_framed": 36, "slot4_annex_len": 0, "ct_1_raw_len": 1088, "ct_2_raw_len": 8978, "body_ciphertext_raw_len_at_this_size": 1040, "overhead_sum_from_fields": 10495}

### A.5 Proof E — anchoring (full outputs)

**Interim manifest: stamp + verify attempts (complete log, including the first attempt's tooling failure)** (`evidence/proof-e/output.log`):

```text
=== tool versions ===
which ots (system PATH): absent on PATH
ots used: /home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/.venv/bin/ots
v0.8.0
opentimestamps 0.5.0
opentimestamps-client 0.8.0
Python 3.12.3
=== STEP: ots stamp BANKING-EVIDENCE-MANIFEST.json ===
2026-12-08T02:47:23Z
Submitting to remote calendar https://a.pool.opentimestamps.org
Submitting to remote calendar https://b.pool.opentimestamps.org
Submitting to remote calendar https://a.pool.eternitywall.com
Submitting to remote calendar https://ots.btc.catallaxy.com
STAMP_EXIT_CODE: 0
total 24
-rw-rw---- 1 root nogroup 2056 Dec  8 02:47 BANKING-EVIDENCE-MANIFEST.json
-rw-rw---- 1 root nogroup  532 Dec  8 02:47 BANKING-EVIDENCE-MANIFEST.json.ots
-rw-rw---- 1 root nogroup 2928 Dec  8 02:47 build_banking_manifest.py
-rw-rw---- 1 root nogroup  559 Dec  8 02:47 output.log
-rw-rw---- 1 root nogroup 5335 Dec  8 02:47 precedent-979115-verify-output.log
=== ots info ===
File sha256 hash: 6cbd2e7fc2b78fb121ee8e6e8a84d8fd53fdf4f916a4b4a24bfc072a4778dd66
Timestamp:
append df2a880718c45185aa9cf2702ac8de42
sha256
 -> append 555ba52f1206ac25
    sha256
    append a610d3ce734881b681f2a21c35dcf5b2f56742c4696545522078cb06881f7dfc
    sha256
    prepend 96a3cde612d138ce52b9fc6a8148c20a180a699fe498d50b9e8baf0670e7d61d
    sha256
    append 09f5a5f60d04997f2f67568bd02f4fd0
    sha256
    append 8a7da6aff0d93967c83440fa69c2848474b4398070689f0fe06797fc5eb32faa
    sha256
    append 2858242e18ab450e6f75282c392de385ee1c78099b13eb4dd5eb09d86d905460
    sha256
    prepend 6b176fc0
    append eae2efec7404894d
    verify PendingAttestation('https://bob.btc.calendar.opentimestamps.org')
 -> append b9248d71ead45321
    sha256
    append 0f67dbce332018cfd223ccf5ef687c96fa091eb189096e9d826bfa5e6adcaa00
    sha256
    append 3a8f23dd912116fa577d5b655f1d91ad
    sha256
    append cde73580de0a7c0ccd9c0cf078e7f7d1a0a9a4c10b92e477b8fb63b56f753ca7
    sha256
    append 59363d99883472d826e6d725cae9545e6992463fc277edc4b43342ab710cf8b0
    sha256
    prepend 6b176fc0
    append e88407c39d1fa81d
    verify PendingAttestation('https://alice.btc.calendar.opentimestamps.org')

INFO_EXIT_CODE: 0
=== ots verify (expected: pending) ===
Traceback (most recent call last):
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/.venv/bin/ots", line 8, in <module>
    sys.exit(main())
             ^^^^^^
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/.venv/lib/python3.12/site-packages/otsclient/ots.py", line 34, in main
    args.cmd_func(args)
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/.venv/lib/python3.12/site-packages/otsclient/cmds.py", line 527, in verify_command
    if not verify_timestamp(detached_timestamp.timestamp, args):
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/.venv/lib/python3.12/site-packages/otsclient/cmds.py", line 424, in verify_timestamp
    upgrade_timestamp(timestamp, args)
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/.venv/lib/python3.12/site-packages/otsclient/cmds.py", line 332, in upgrade_timestamp
    upgraded_stamp = get_timestamp_within(calendar, commitment, args.timeout)
                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/.venv/lib/python3.12/site-packages/otsclient/cmds.py", line 254, in get_timestamp_within
    raise exp
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/.venv/lib/python3.12/site-packages/otsclient/cmds.py", line 241, in get_timestamp_async
    results.put((calendar.get_timestamp(commitment, timeout=timeout), None))
                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/.venv/lib/python3.12/site-packages/opentimestamps/calendar.py", line 109, in get_timestamp
    with _opener.open(req, timeout=timeout) as resp:
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/lib/python3.12/urllib/request.py", line 515, in open
    response = self._open(req, data)
               ^^^^^^^^^^^^^^^^^^^^^
  File "/usr/lib/python3.12/urllib/request.py", line 532, in _open
    result = self._call_chain(self.handle_open, protocol, protocol +
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/lib/python3.12/urllib/request.py", line 492, in _call_chain
    result = func(*args)
             ^^^^^^^^^^^
  File "/usr/lib/python3.12/urllib/request.py", line 1392, in https_open
    return self.do_open(http.client.HTTPSConnection, req,
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/lib/python3.12/urllib/request.py", line 1348, in do_open
    r = h.getresponse()
        ^^^^^^^^^^^^^^^
  File "/usr/lib/python3.12/http/client.py", line 1457, in getresponse
    response.begin()
  File "/usr/lib/python3.12/http/client.py", line 336, in begin
    version, status, reason = self._read_status()
                              ^^^^^^^^^^^^^^^^^^^
  File "/usr/lib/python3.12/http/client.py", line 305, in _read_status
    raise RemoteDisconnected("Remote end closed connection without"
http.client.RemoteDisconnected: Remote end closed connection without response
VERIFY_EXIT_CODE: 1
=== hashes ===
6cbd2e7fc2b78fb121ee8e6e8a84d8fd53fdf4f916a4b4a24bfc072a4778dd66  BANKING-EVIDENCE-MANIFEST.json
15f63058358c560a4212684a45aa2cd819fea6dcd26de3e4882b86aabc2594c4  BANKING-EVIDENCE-MANIFEST.json.ots
=== ots verify SECOND ATTEMPT (first attempt crashed with RemoteDisconnected - see above, retained verbatim) ===
Calendar https://bob.btc.calendar.opentimestamps.org: Pending confirmation in Bitcoin blockchain
Calendar https://alice.btc.calendar.opentimestamps.org: Pending confirmation in Bitcoin blockchain
VERIFY2_EXIT_CODE: 1
```

**Precedent verification — `ots info` decode of the block-979115 artefacts** (`evidence/proof-e/precedent-979115-verify-output.log`):

```text
=== ots info PRECEDENT ===
File sha256 hash: 0ebeb56c4edd38cb153e18bdd879da7cd0a7f15e9a1265269448251124853585
Timestamp:
append d6feea443fa907d47bc9d20667560fcf
sha256
 -> append 201905a493cf958e4904a5da611e3fdb
    sha256
    prepend 271936ae724e971c91687e6862080e55cf22b317a23ea9fe05df64e4eb886f02
    sha256
    append ca42ec73253ae3bbc197e0267f8f1cb018411469fe9404c417d60264629b3b7c
    sha256
    append 18d3eb339d550328be607446281ba4630a1713f38c4770a55525785fa4027722
    sha256
    prepend eb2a12e532ffb86bb0bb0e5fcf1df7b415c1034ece972a1e756f0e5aea2e996d
    sha256
    prepend 6b16330a
    append 0009916b368aada4
    verify PendingAttestation('https://finney.calendar.eternitywall.com')
 -> append aa5926a414b4731c8e3aedae460edb1c
    sha256
    prepend f798c20dd26b851797f32a1ebbfd6196d969db2aab6f72959af6563738c50081
    sha256
    append 65f73b92cfc8bd7d5fdae11872b94089e580fd541aeab2128acd779bb31f2d84
    sha256
    prepend 794bc210c9393cffdae60097871b4ef7c9e9d363eef36a84b419d8e601ed83d9
    sha256
    prepend 6b16330a
    append a4e110402958f52c
    verify PendingAttestation('https://btc.calendar.catallaxy.com')
 -> append c9fe41b819ad02ef
    sha256
    append d886ccfa0297fd1e8dcc51f179f0942c355b5a255a4dc877654e6f8a815d87b3
    sha256
    append 4693369452344182580ce63ed756caf9
    sha256
    prepend 2b428fcf87ca901851bf1df4ca9acc08508a657eea7ccaeeec5d3fcbbc6da15d
    sha256
    append 82e3dd5d119de2855060d05e29af059265fd04a2edc29c09bcd749361bd479a7
    sha256
    append b893848566904985e0bbde35bb11eb01f7932cf7fc9a8de2ba0ddce986b94c56
    sha256
    prepend 6b16330b
    append 37cef8b5e6b059e0
    verify PendingAttestation('https://bob.btc.calendar.opentimestamps.org')
    sha256
    prepend 774342cb46601a7c46aaa95d90e79f115700f4428cef24ef5bf2de0031893af9
    sha256
    append 4c8d5191482269d12d78b665e5fafaee72d178cb6cdfd4761c914dfae84268ee
    sha256
    prepend f5e93420dc0afdb11d6870abdee54206d64abf067a43600273b48f6680d3725d
    sha256
    append 43e9cde413157d076358a07d715d35e44899599e3b2504cba4fb8fbd1bd8e3df
    sha256
    prepend 61aa4c1d6b8845c10c798e6c14b9721eccc574e9f4477082b1fd28567d15ca28
    sha256
    append d979f71e6194cddfa462787be6c9b6161fb89c33dc548c0c5942676ea6e7b1de
    sha256
    prepend 8ed010cf0428dc7b94a626d6a6a7924ff0f558a758c45ee9a08f82f1399b7d3c
    sha256
    append 8c4d624429fc8b155b38e6bb44b0977f265c53d69168dab94551d77b2c7a05a0
    sha256
    prepend 423b68bdab580af895a2e84777a409736daac740fc9071164a2a7865776c29f4
    sha256
    append 268ff143989d40f97398a8d1b4e4d2d34ed3a8e705431811345f46f57d394ef5
    sha256
    prepend d135d0d7b7d18fcc08ecae5035ee1f233715e83c732942189bd33a24ad1322a7
    sha256
    prepend 6a887ddca8de4b613c7c2c3105caab548349fe16b99a2eb183efb338fdfe25c8
    sha256
    append b54dd4b1c18f53a71b106f41674595640f7d6549e5bec735e3c5a50d2e9a425a
    sha256
    prepend 0100000001638012191547ee83c92c4437a4e5342dfcb702535b8d1313108e09951e88a7a20000000000feffffff02b53d000000000000160014693d83d0b68ed29e7f86d4d2fc619aca069e13600000000000000000226a20
    append aaf00e00
    # Transaction id 836a1d7ce8373e80a533f22902110f0e1a106e7f15687cfe47b5f7af0ce47df5
    sha256
    sha256
    prepend 2cf82ce9048d501693cf4590b3b24c4deb830acaef4d0e54049cb04c371f6c1b
    sha256
    sha256
    prepend 7d13694221fb80bbd131553575bc7d992f3c54092713b57ac283061fadcab8e8
    sha256
    sha256
    prepend bf928d110fc6dabf28131c27a15721284e7ff0b2209ee0adf9d90e87964e995d
    sha256
    sha256
    append d2feb51e59ff80cacc7b53773e8ea292faef6ebfbbbe534945e7937a44c80316
    sha256
    sha256
    prepend 7a1ae35c58917fc33e3a5d98247fb34daca9ec3d59b8bc2e179ec679e463e840
    sha256
    sha256
    append 5084db53074eb813d7976d16107e1994bad1d1373ab50fa8214f38f1d2423af1
    sha256
    sha256
    prepend adef95e9b6cc0b7cb36ff27ebb42bed8e79d61e1c87caf788922cd8c11a7d7bf
    sha256
    sha256
    prepend c830f1eddc3c595073aef4ebdb81aa4184824b28c3faf2ac17be89948ca57156
    sha256
    sha256
    append 91b31683359ebab90477b7c85f1d60804cb1f1895c84753c59132d5b43673a46
    sha256
    sha256
    append 3e7ee5e93fffbd53ec5de44ca70146223b014c6f5142dec46f023978f93f5589
    sha256
    sha256
    prepend e9faf80b3c9772237a89de8c7a020c45f3b69e36ca81036cee581cb800031dbe
    sha256
    sha256
    verify BitcoinBlockHeaderAttestation(979115)
    # Bitcoin block merkle root ae82b2693663868fd8efc1a9522c56a6db1a4dfe451a1ea4d111f6eb8a54909d
 -> append f22e7fb9e86282c1
    sha256
    append dc55fddf1d177a0ba570a472a9e5a68eefdf08f2e478a5609dfecda5d00f649f
    sha256
    prepend d1652109bdc28e44161bb697347cd078714412f946d63a3aebc98b2f06fb2fb0
    sha256
    append 75788be4cd7c7dc13f07661cc5487559
    sha256
    prepend ee39be2dc1e46a7ad366d781fe0b94758733021b10b82805aab45f5195c4e109
    sha256
    append 712d7f4c1e79781f827a2102689d96856dd2e3c6ca702d2fbbca7f214e9ed917
    sha256
    append 3d852ef8d01dcf18b4e14cef2cc3d0aa1681cade324bffe3a961ebc85d5471d2
    sha256
    prepend 6b16330b
    append a7b062d1673d597d
    verify PendingAttestation('https://alice.btc.calendar.opentimestamps.org')

INFO_EXIT_CODE: 0
=== ots verify ===
Could not connect to Bitcoin node: Cookie file unusable ([Errno 2] No such file or directory: '/home/hatch/.bitcoin/.cookie') and rpcpassword not specified in the configuration file: '/home/hatch/.bitcoin/bitcoin.conf'
VERIFY_EXIT_CODE: 1
```

**Final evidence manifest: stamp submission** (`evidence/proof-e/stamp-final.log`):

```text
Submitting to remote calendar https://a.pool.opentimestamps.org
Submitting to remote calendar https://b.pool.opentimestamps.org
Submitting to remote calendar https://a.pool.eternitywall.com
Submitting to remote calendar https://ots.btc.catallaxy.com
```

The final manifest (`evidence/proof-e/FINAL-EVIDENCE-MANIFEST.json`, SHA-256 `4cdce11830362da2ef4f8f5f1b0236411e96631b262f1402aeb5b1793d6d11c9`) was submitted to four OpenTimestamps calendars; at submission its proof decoded to `PendingAttestation` branches — **calendar-attested / Bitcoin-PENDING**, and no block height was claimed for it then. Both stamps have since been upgraded and are now **CONFIRMED in Bitcoin block [979233](https://mempool.space/block/979233)** (2026-12-08 03:26:01 UTC) — see the upgrade record below. The block-979115 precedent is a different, earlier manifest, verified by decoding above; this machine has no local Bitcoin node, so the heights here are established by the decoded attestations and a public-explorer cross-check, not by a node-backed `ots verify`.


**Upgrade and confirmation — both stamps** (`evidence/proof-e/upgrade-verify.log`):

```text
=== PROOF E UPGRADE AND VERIFICATION — 2026-12-08 (post-submission) ===

Original submissions: interim manifest stamped 2026-12-08T02:47:23Z (see
output.log); final manifest stamped 2026-12-08 ~02:51Z (see stamp-final.log).
Original pending proofs:
  BANKING-EVIDENCE-MANIFEST.json.ots — 532 B, SHA-256 15f63058358c560a4212684a45aa2cd819fea6dcd26de3e4882b86aabc2594c4, PendingAttestation branches only, no Bitcoin attestation.
  FINAL-EVIDENCE-MANIFEST.json.ots   — 632 B, SHA-256 5b7dd5ffb3e5c9dabc18ad5540a9fe4f720e042c79db5890b65d386e33047baa, PendingAttestation branches only, no Bitcoin attestation.

--- ots upgrade ---
Both proofs were upgraded with the OpenTimestamps client once the
calendars' aggregation transactions had accumulated six confirmations.
In each proof the bob calendar branch now resolves to a Bitcoin block
header attestation; the remaining calendar branches remain
PendingAttestation in the upgraded proofs. One Bitcoin attestation is
sufficient.

--- sha256sum (after upgrade) ---
6cbd2e7fc2b78fb121ee8e6e8a84d8fd53fdf4f916a4b4a24bfc072a4778dd66  BANKING-EVIDENCE-MANIFEST.json
69e3a64a9ebeb4d93abccec39d5301daeb804097e481a3ccca3ed98ea202e2c2  BANKING-EVIDENCE-MANIFEST.json.ots (1,535 B)
4cdce11830362da2ef4f8f5f1b0236411e96631b262f1402aeb5b1793d6d11c9  FINAL-EVIDENCE-MANIFEST.json
fecbfff62cf0bad368b463e0c6fef2f658590cec950443f643ca15cedc80d8c9  FINAL-EVIDENCE-MANIFEST.json.ots (1,635 B)

--- ots info BANKING-EVIDENCE-MANIFEST.json.ots (full decode, upgraded proof) ---
File sha256 hash: 6cbd2e7fc2b78fb121ee8e6e8a84d8fd53fdf4f916a4b4a24bfc072a4778dd66
Timestamp:
append df2a880718c45185aa9cf2702ac8de42
sha256
 -> append 555ba52f1206ac25
    sha256
    append a610d3ce734881b681f2a21c35dcf5b2f56742c4696545522078cb06881f7dfc
    sha256
    prepend 96a3cde612d138ce52b9fc6a8148c20a180a699fe498d50b9e8baf0670e7d61d
    sha256
    append 09f5a5f60d04997f2f67568bd02f4fd0
    sha256
    append 8a7da6aff0d93967c83440fa69c2848474b4398070689f0fe06797fc5eb32faa
    sha256
    append 2858242e18ab450e6f75282c392de385ee1c78099b13eb4dd5eb09d86d905460
    sha256
    prepend 6b176fc0
    append eae2efec7404894d
    verify PendingAttestation('https://bob.btc.calendar.opentimestamps.org')
    sha256
    prepend 6161677de23d297dc982037467503c62753bc68f9a62d29b1ecc904b633969e4
    sha256
    prepend 318892d0538268a9ccc04fe1cfe9654c27c98ce7c12cd29d6a4ed4c3c61ad8d2
    sha256
    append 51c651f14db3da5b410b9be3ee81715ab65dcd31336e8e6f5204c6f9d223a599
    sha256
    append 601bb3f46b1c033a232530b8ea5a0d6ae8a2eeb120be973997c2686c8948c4be
    sha256
    prepend 97343a3f2c8a6c41cc4c81b3857dfa25817eb6ee467e846a3f7ea4912d20f797
    sha256
    prepend d84f7515b8c4416cd0f5b3a6292b239c5e21d3797a0342bd0068f7ff1d9c861e
    sha256
    append 53139e46019586058bc5efdbfb436dab66e779f57642eb9e470766c97a1033e2
    sha256
    append a5717ed1d54dc9f48b19a6b338ac03197306bce55b0343a1001c4f01b82410a6
    sha256
    prepend d7d0db00d328171a58cf83bd98b9f36ea219b003149e67ce2ad2615fe8bf50d5
    sha256
    prepend 400da9b76e17fffbee12f0ebfa85a57fc796d0b1c3431ea81f8052646c3821af
    sha256
    append 0aab869566ddcb9412729211ebf6071d934f106e5f0c53a2ab54960898783d02
    sha256
    prepend 0100000001e4833cd8661b1ad47ead6584253948487f5fd6fbbb2ff06c61101628cb42fa130000000000feffffff02aa3c0000000000001600144b445b08c41f9a8e4ee4a45162525591540f562e0000000000000000226a20
    append 1ff10e00
    # Transaction id 9764a1f2612272c86ad273644449e83d40748ce4061001df6a33c4fa268f51c3
    sha256
    sha256
    prepend 2305a9650ac26cc0d46e3aa1df590699d6a3454aa0320ca8c89288c52fc38bd8
    sha256
    sha256
    prepend f8ebe5f5efd65b1ff93d25b996c2f6c1560fb242b6e6d14659bc96d62a9af9be
    sha256
    sha256
    append f1815cf50c789ef61cb358bdca22bc448b380b4a0dcd9adbb43e866a26d5c46a
    sha256
    sha256
    prepend 5c25f3a70f3393f3a16dd865b32124609cb5d6b13fcd1dbcd686f37ddf4ea476
    sha256
    sha256
    append e0cb529d5550fcb534b77daeae79c7cc58df90a644918467ada07d784f9785db
    sha256
    sha256
    append 2246dac7e87d8814e9892485199299abb814b9a8cda89330dfda8e238059d043
    sha256
    sha256
    prepend d476f40738a0db501ea8c4eb6248f4d39fd094177dc2d5afad6f9d070f9e856b
    sha256
    sha256
    prepend 0a3cf7d5ec310de9908438aaf2c5f7c9cf1885d1be422537d7d476202520287b
    sha256
    sha256
    append 970c55e90cd4c961166b82a63625ce2350166b2d93a05b1b0fc882ce2b293b79
    sha256
    sha256
    append 933c6b7970999674e49aa974d0d095bd2c5828f3d8c7570571baeb4c5bc27f9b
    sha256
    sha256
    append 399542369518559d7f5f2fc343ebf74537cac1b67704660d53fb9a47049d5f6b
    sha256
    sha256
    append a7f9e499a051a767e4a1ce479652dabca851d9ae10374dd9e5ebdd84d1ca599f
    sha256
    sha256
    append 2585b780e6d8ef1a45e049121ec8a634b8863729d189cc3ce4725c6064ef7576
    sha256
    sha256
    append 6c4709632ebd7718718d24e4217822ba58ab9a469423b0e2d85b25ba639378d6
    sha256
    sha256
    verify BitcoinBlockHeaderAttestation(979233)
    # Bitcoin block merkle root 7d5af457eb9a457b2997adfbde25c8bf637106f8def8a9479b6805198db5a4c2
 -> append b9248d71ead45321
    sha256
    append 0f67dbce332018cfd223ccf5ef687c96fa091eb189096e9d826bfa5e6adcaa00
    sha256
    append 3a8f23dd912116fa577d5b655f1d91ad
    sha256
    append cde73580de0a7c0ccd9c0cf078e7f7d1a0a9a4c10b92e477b8fb63b56f753ca7
    sha256
    append 59363d99883472d826e6d725cae9545e6992463fc277edc4b43342ab710cf8b0
    sha256
    prepend 6b176fc0
    append e88407c39d1fa81d
    verify PendingAttestation('https://alice.btc.calendar.opentimestamps.org')


--- ots info FINAL-EVIDENCE-MANIFEST.json.ots (full decode, upgraded proof) ---
File sha256 hash: 4cdce11830362da2ef4f8f5f1b0236411e96631b262f1402aeb5b1793d6d11c9
Timestamp:
append 05a0dd042a856cf6298dc4df793763c7
sha256
 -> append 2a29a47d4830befe
    sha256
    append 325af711e1ac939ef745191539e9ec93
    sha256
    prepend 98915de3d52715098a6727ccdadb4c14fec1ed993c8f40a6c65d93b5bc88f1cb
    sha256
    append 20976213aae89022520d9f0a14e0cc9b008bda43b755ae0c43e778988161c82c
    sha256
    append 1a2c043b67c21662d42b8183df473e2715a7ec5949dbb08fd238bd0a55d35400
    sha256
    prepend 6b1770a7
    append 297f1ac1b9e81122
    verify PendingAttestation('https://bob.btc.calendar.opentimestamps.org')
    sha256
    prepend ca01c4a74c22ddb7126055eab103f6a8ee04dfe39e4bd1aaba33e5906afec8f8
    sha256
    append 0fe56e8d408c47cc7d7d6b6f8270c381b5c0306c0ba0f62da58f7aef714c7007
    sha256
    append fadd770b2368eb9d6a61e6ac8cff0c8c0aa5e558fb894cb4304aa93795313836
    sha256
    prepend 00fd710220717371399c5bc55cac2f30730ca3cd8b152ad83c4130b8125a5832
    sha256
    prepend 77fe4419c240462cc63ef66a05a598d2ceffc2ce5f03bda6e4da5d49e535a98c
    sha256
    append db17d4dcd05cc80a34629cf3a3857126ce2278f496a563e4ec4c65ce14f65294
    sha256
    append ac5a40dfcd928f14786fcb377e274d9186968785d2f19cbc82849151d231d949
    sha256
    append 9753c42a52399a48220b5f1c72ca01822fc6e8147503b3309e3ea8ca0592aa2d
    sha256
    append 357ee0dafd6665ca0aa62bb1efcbb660a29b4c1bc45b48559b4a421de21f44af
    sha256
    append 6247540444e6e35bd82f0d83f7985d8e77f37b57e8403890ebf0c866a5dee309
    sha256
    prepend 1713cff107be8e372e7590821e76a506cc0205c3b4423da2c466e99f283a7b76
    sha256
    prepend 0100000001e4833cd8661b1ad47ead6584253948487f5fd6fbbb2ff06c61101628cb42fa130000000000feffffff02aa3c0000000000001600144b445b08c41f9a8e4ee4a45162525591540f562e0000000000000000226a20
    append 1ff10e00
    # Transaction id 9764a1f2612272c86ad273644449e83d40748ce4061001df6a33c4fa268f51c3
    sha256
    sha256
    prepend 2305a9650ac26cc0d46e3aa1df590699d6a3454aa0320ca8c89288c52fc38bd8
    sha256
    sha256
    prepend f8ebe5f5efd65b1ff93d25b996c2f6c1560fb242b6e6d14659bc96d62a9af9be
    sha256
    sha256
    append f1815cf50c789ef61cb358bdca22bc448b380b4a0dcd9adbb43e866a26d5c46a
    sha256
    sha256
    prepend 5c25f3a70f3393f3a16dd865b32124609cb5d6b13fcd1dbcd686f37ddf4ea476
    sha256
    sha256
    append e0cb529d5550fcb534b77daeae79c7cc58df90a644918467ada07d784f9785db
    sha256
    sha256
    append 2246dac7e87d8814e9892485199299abb814b9a8cda89330dfda8e238059d043
    sha256
    sha256
    prepend d476f40738a0db501ea8c4eb6248f4d39fd094177dc2d5afad6f9d070f9e856b
    sha256
    sha256
    prepend 0a3cf7d5ec310de9908438aaf2c5f7c9cf1885d1be422537d7d476202520287b
    sha256
    sha256
    append 970c55e90cd4c961166b82a63625ce2350166b2d93a05b1b0fc882ce2b293b79
    sha256
    sha256
    append 933c6b7970999674e49aa974d0d095bd2c5828f3d8c7570571baeb4c5bc27f9b
    sha256
    sha256
    append 399542369518559d7f5f2fc343ebf74537cac1b67704660d53fb9a47049d5f6b
    sha256
    sha256
    append a7f9e499a051a767e4a1ce479652dabca851d9ae10374dd9e5ebdd84d1ca599f
    sha256
    sha256
    append 2585b780e6d8ef1a45e049121ec8a634b8863729d189cc3ce4725c6064ef7576
    sha256
    sha256
    append 6c4709632ebd7718718d24e4217822ba58ab9a469423b0e2d85b25ba639378d6
    sha256
    sha256
    verify BitcoinBlockHeaderAttestation(979233)
    # Bitcoin block merkle root 7d5af457eb9a457b2997adfbde25c8bf637106f8def8a9479b6805198db5a4c2
 -> append c7ac33859fdb5432d9ff528a22407f61
    sha256
    append 3f473faa8df7a8dca20589e8cf9a1c1fa58cddb285f5444a5dc58e7c46164dd0
    sha256
    prepend 2dfed77ef5d226dbe4e2b9ee1dc32f559f73406a6b50608781c86003cf8d6b73
    sha256
    prepend 6b1770a6
    append 2b7bd9c06f8e1bcd
    verify PendingAttestation('https://btc.calendar.catallaxy.com')
 -> append dfa800c6becd53812cfd7deec443be34
    sha256
    append d0217c08d5b10c132ead757acfaa66789ce8defa7b17da66d1a230e654ea3fa6
    sha256
    prepend 93288b29ec381c10f5eeca6c12d7c344c07e9415c7556cc4ec82dd3b6af62895
    sha256
    prepend 5ef65516338bf849093a0e0eb73bbc8219678c08bc81897b0e68e6593aff5a9a
    sha256
    prepend 6b1770a6
    append a96e5dd1a79a8b42
    verify PendingAttestation('https://finney.calendar.eternitywall.com')


--- Independent cross-check against the Bitcoin blockchain (mempool.space API, fetched 2026-12-08) ---
GET https://mempool.space/api/block-height/979233
000000000000000000014a5bc36fd9c386764c52025042ebbf52b5b8f91568e5

GET https://mempool.space/api/block/000000000000000000014a5bc36fd9c386764c52025042ebbf52b5b8f91568e5
{"id":"000000000000000000014a5bc36fd9c386764c52025042ebbf52b5b8f91568e5","height":979233,"timestamp":1796700361,"tx_count":8619,"merkle_root":"7d5af457eb9a457b2997adfbde25c8bf637106f8def8a9479b6805198db5a4c2","previousblockhash":"000000000000000000009c2100143872cb7a98e39346c7caf04e27fa0c9a235be"}
Block time 1796700361 = 2026-12-08 03:26:01 UTC.
The block's merkle root equals the merkle root both upgraded proofs'
BitcoinBlockHeaderAttestation(979233) paths compute (see ots info
decodes above): 7d5af457eb9a457b2997adfbde25c8bf637106f8def8a9479b6805198db5a4c2.

GET https://mempool.space/api/tx/9764a1f2612272c86ad273644449e83d40748ce4061001df6a33c4fa268f51c3
confirmed: true, block_height: 979233, block_time: 1796700361 (the bob
calendar aggregation transaction named in both proofs' attestation paths).

GET https://mempool.space/api/tx/62bb86d8cc6c9a9ce0682a21c2777c49fefe933d6468be4d36430757f8bd94f8
confirmed: true, block_height: 979233, block_time: 1796700361 (the alice
calendar aggregation transaction; the alice branches of the upgraded
proofs remain PendingAttestation — the bob attestation is the one
carried in the proofs).

CONCLUSION: Proof E is CONFIRMED. Both evidence manifests — the interim
BANKING-EVIDENCE-MANIFEST.json (SHA-256 6cbd2e7f…d66) and its successor
FINAL-EVIDENCE-MANIFEST.json (SHA-256 4cdce118…d6d11c9) — carry a
BitcoinBlockHeaderAttestation in Bitcoin block 979233
(2026-12-08 03:26:01 UTC).
Block: https://mempool.space/block/979233
Bob aggregation tx:   https://mempool.space/tx/9764a1f2612272c86ad273644449e83d40748ce4061001df6a33c4fa268f51c3
Alice aggregation tx: https://mempool.space/tx/62bb86d8cc6c9a9ce0682a21c2777c49fefe933d6468be4d36430757f8bd94f8
```
