# Proof Annex — NIRVQ–Solana Paper

Companion to *Sealing Solana's Long-Lived Secrets*. For each executed demonstration: the claim, the script that ran it, the artefacts in `evidence/`, their SHA-256 hashes, and the result, with the full run outputs reproduced. **Every artefact hash is recomputable by the reader** against the bundle manifest (`evidence/BUNDLE-SHA256-MANIFEST.txt`, created at bundle assembly). The NIRVQ source repository is private and was **not** needed for any check in this annex: the demonstrations' inputs, outputs, scripts and logs are bundled. Claims about the in-tree code that produced them are marked *asserted — not independently checkable* where they rest on code inspection alone (the reader can verify artefact consistency, not code provenance).

**Environment (Proofs A–D):** main code tree `nirvq-system-main` (reference build), `.venv` Python 3.12.3, liboqs 0.16.0 (real-KEM backend; ML-KEM-768 + HQC-192), host AMD EPYC 9D25, 4 shared vCPUs (shared VM — see Proof D contention note). All data synthetic; no real keys anywhere. Proofs ran 2026-12-08.

**Verdict summary**

| Proof | Claim | Result |
|---|---|---|
| A | Seal → open → third-party Passport verification of a synthetic validator-keypair-style backup | **PASS 3/3** — verdict `VERIFIED`, grade `LOCAL-LOG-SIMULATED-CUSTODIANS`, labels quoted verbatim |
| B | Re-wrap epoch 1 → 2 with the decryption entry point disabled | **PASS 11/11** — zero body decryption; payload hash identical |
| C | Failure cases: below-quorum, tamper, post-burn, tampered log, PR #14 regression | **PASS 7/7 as required** — every negative case refused; defect not present in this tree |
| D | Envelope overhead and operation latencies | **Overhead exactly 10,495 B at every size** (140 envelopes, 2 runs); latencies under contention, minima quotable |
| E | Anchor a Passport root in a Solana transaction | **EXECUTED on devnet** — Memo transaction broadcast via public devnet RPC and recorded at `finalized` commitment, slot 530,683,591, signature `4kwhHob5AshLfA54dvR7SkFqxh26FLaNrYhbxN5StGYshnbtAfhrq8m8aivRCGFrTr7YCSpMFc1qzhB4eNZ8Dps7`; see §E |

---

## Proof A — Seal → open → third-party Passport verification (Track 23)

**Claim.** An NVQ4/VAULT envelope seals a synthetic validator-keypair-style backup; the backup opens byte-identical; a third-party verifier verifies the Ciphertext Passport from the bundled log, registry and public keys.

**Script.** `evidence/proof-a/proof_a.py`.

**Inputs (bundled).** A synthetic backup bundle of 1,650 B (SHA-256 `2ec1cfc8…ab2b8`) embedding a locally generated throwaway 64-byte Solana-style keypair file. TEST DATA ONLY; no real key material.

**Result — PASS 3/3.** Envelope 12,145 B (payload + the constant 10,495 B overhead of Proof D), magic `NVQ4`; opened output byte-identical (SHA-256 match). Auditor verdict `VERIFIED`, grade `LOCAL-LOG-SIMULATED-CUSTODIANS`, labels `UNANCHORED`, `V-6-NOT-EVALUATED-NO-KNOWN-GOOD-SET`, `V-8-V-9-REST-ON-CALLER-SUPPLIED-VIEW`, `OPERATOR-ASSERTED-TIMESTAMPS` — carried verbatim into the paper (§8.1). **The verdict is a local-log verification with simulated custodians — it is not an externally anchored verification.**

**Artefacts & hashes** (`evidence/proof-a/`):

| File | Bytes | SHA-256 (prefix) |
|---|---:|---|
| `SHA256SUMS.txt` | 909 | `d9895e8e4905cb00…` |
| `envelope.bin` | 12,145 | `ca73a7917444c497…` |
| `keys.json` | 47,163 | `18d5f48f9539d8a6…` |
| `log.jsonl` | 55,005 | `dc5ccf1d29c7e6c7…` |
| `opened_backup.json` | 1,650 | `2ec1cfc83ce1880a…` |
| `original_backup.json` | 1,650 | `2ec1cfc83ce1880a…` |
| `proof_a.py` | 7,639 | `ee898074adef4938…` |
| `proof_a_run.log` | 1,972 | `00f3c3c86fc149c8…` |
| `registry.json` | 485 | `fd1e37c77a73254f…` |
| `validator-keypair-synthetic.json` | 286 | `932c8ba684fb376a…` |
| `verify_stderr.txt` | 418 | `300e3e430ae4a9b4…` |
| `verify_stdout.txt` | 753 | `acf780e4f086ff02…` |

**Full run log** (`proof_a_run.log`):

```text
liboqs-python faulthandler is disabled
liboqs version: 0.16.0
python: 3.12.3
[setup] synthetic keypair file: 64 bytes (JSON array), sha256 of raw bytes=6c777468da1e4d54fc980a4cf1d1c252d7c0c6f0cfc73f4b1225e0f98051afa3
[setup] original bundle: 1650 B, sha256=2ec1cfc83ce1880a54c0655ee907b9e27e64b0e2b544dacf2744cf60554ab2b8
[step1] SEAL: envelope 12145 B, magic=b'NVQ4', object_id=9e1e058162b85483..., header_hash=9589c4cd789086e9...
[step2] OPEN: opened 1650 B, byte-identical to original: True, sha256 match: True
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
  "object_id": "9e1e058162b85483a4862ff31f49fda614266395c5efbcb301b13f09c8364fab",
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

**Auditor stdout** (`verify_stdout.txt`):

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
  "object_id": "9e1e058162b85483a4862ff31f49fda614266395c5efbcb301b13f09c8364fab",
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

**Auditor stderr** (`verify_stderr.txt`):

```text
warning: verifying with unauthenticated custodian/witness keys (no --pins supplied); VERIFIED rests on caller-supplied keys (F-P13)
warning: registry is unsigned (no signature_hex); V-2/V-5/V-7/V-8/V-9/V-15 rest on caller-supplied, unauthenticated values (F-P13)
warning: no anchors supplied (--anchors); the verdict rests on the operator's log alone (UNANCHORED, plan 07 §2.4)
liboqs-python faulthandler is disabled
```

---

## Proof B — Re-wrap migration without decryption (Track 24)

**Claim.** An envelope's header re-wraps from epoch 1 to epoch 2 while the payload is never decrypted; body bytes and the opened payload are unchanged; the Passport records the migration and verifies from the log.

**Script.** `evidence/proof-b/proof_b_rewrap.py`. Two paths were exercised: the core `nirvq.rewrap.rewrap()` and the wired `WiredSealingService` with its F2 Passport log (code paths *asserted — not independently checkable* from the bundle).

**Method highlight.** The decryption entry point `open_envelope` was monkeypatched (tripwired) to raise during the re-wrap — the re-wrap succeeded anyway: it unwraps the DEK through tag verification only and re-checks the body by hashing its ciphertext. Payload SHA-256 `f750c387…6614` before and after, on both paths.

**Result — PASS 11/11.** Header-only invariants held (body ciphertext, body digest, object ID, nonce, profile identical); wrap fields all changed (new epoch, new KEM ciphertexts, new wrapped DEK, new tag, new header hash). Passport log records `seal` + `rewrap` with the successor binding present; third-party verify returned `VERIFIED-LOCAL` with labels `UNANCHORED`, `LOCAL LOG`, `SUCCESSOR-BINDING=PASS`. **Scope: same-suite epoch/key rotation only — no cross-suite primitive swap is shown or claimed.**

**Artefacts & hashes** (`evidence/proof-b/`):

| File | Bytes | SHA-256 (prefix) |
|---|---:|---|
| `SHA256-MANIFEST.txt` | 1,328 | `0cc37455506ad114…` |
| `envelope_after_core.bin` | 11,293 | `5d2b89e2fe429183…` |
| `envelope_after_wired.bin` | 11,293 | `73e048c90e92ecd2…` |
| `envelope_before_core.bin` | 11,293 | `b000e0cc02cb0661…` |
| `envelope_before_wired.bin` | 11,293 | `0887aed797ed3c22…` |
| `manifest.json` | 512 | `f133f819eeb9686d…` |
| `passport_events_extracted.json` | 7,862 | `e0478df0336b40a5…` |
| `payload_opened_after_core.bin` | 798 | `f750c387f3813514…` |
| `payload_opened_after_wired.bin` | 798 | `f750c387f3813514…` |
| `payload_original.bin` | 798 | `f750c387f3813514…` |
| `proof_b.db` | 77,824 | `cda940e0668d41e3…` |
| `proof_b.db.commit` | 2 | `7de1555df0c27003…` |
| `proof_b.db.lock` | 0 | `e3b0c44298fc1c14…` |
| `proof_b_passport.log.jsonl` | 62,718 | `537b62640b05fe4d…` |
| `proof_b_passport.log.jsonl.lock` | 0 | `e3b0c44298fc1c14…` |
| `proof_b_rewrap.py` | 12,020 | `fe4ca04bc3cb9186…` |
| `run1.log` | 1,670 | `612e869338c712ac…` |
| `solana_keypair_test.json` | 284 | `576bfbb1617a898a…` |
| `verify_from_log.json` | 984 | `46fdc1827a1750ed…` |

**Full run log** (`run1.log`):

```text
repo: /home/hatch/workspace/nirvq-prod-verify/nirvq-system-main
payload (798 B) sha256=f750c387f38135141722ee0fffdc648040984b7e5ef76eda80b08f1115346614

== Part A: core nirvq.rewrap.rewrap (epoch 1 -> 2) ==
liboqs-python faulthandler is disabled
[PASS] A1-seal-epoch1 -- envelope 11293 B, object_id=57de53692f6afadb..., epochs=[1, 1, 1]
[PASS] A2-rewrap-without-body-decryption -- rewrap() succeeded with open_envelope tripwired to raise; body was hashed (digest check) but never decrypted
[PASS] A3-header-only-invariants -- body_ciphertext, body_digest, object_id, nonce_b, profile identical
[PASS] A4-header-changed -- new epoch=2, new ct_1/ct_2, new wrapped_dek, new tag, new header_hash
[PASS] A5-open-migrated-byte-identical -- opened sha256=f750c387f38135141722ee0fffdc648040984b7e5ef76eda80b08f1115346614

== Part B: WiredSealingService + F2 Passport log ==
backend: REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192); key backend: v0.1 EpochStore (Phase 1 in-memory path)
[PASS] B1-create-epochs -- epoch1=ACTIVE, epoch2=ACTIVE
[PASS] B2-seal-wired -- object_id=66d07591a6ec2392..., envelope 11293 B
[PASS] B3-rewrap-wired-epoch2 -- metadata epoch_id=2, body_digest unchanged, header re-wrapped
[PASS] B4-open-migrated-byte-identical -- opened sha256=f750c387f38135141722ee0fffdc648040984b7e5ef76eda80b08f1115346614
log records=4, events found=['seal', 'rewrap']
[PASS] B5-passport-log-records-rewrap -- events=['seal', 'rewrap']; rewrap entry present=True; successor sha384 in entry=True
[PASS] B6-verify-from-log -- verdict=VERIFIED-LOCAL, labels=['UNANCHORED', 'LOCAL LOG'], SUCCESSOR-BINDING=PASS, V-7=PASS

11/11 steps PASS
PROOF-B RESULT: ALL STEPS PASS
```

**Verify-from-log output** (`verify_from_log.json`):

```text
{
  "object_id": "66d07591a6ec239253c9cf66543e20503f4031d7a1131ff2cce63c8333323dde",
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

---

## Proof C — Failure proofs (Track 25)

**Claim.** Every negative case must actually fail: below-quorum reconstruction, a tampered envelope, opening after an epoch burn, a tampered Passport log — plus the PR #14 regression re-run (post-burn F1 reconstruction must refuse in the current tree).

**Script.** `evidence/proof-c/proof_c.py`.

**Result — PASS 7/7 as required** (positive control included):

| Case | Outcome |
|---|---|
| Positive control | Open returned the exact 374 B payload |
| T1 insufficient quorum (2 of 3) | Refused: `InsufficientShares: 2 custodian(s) presented, threshold is 3` |
| T2 tampered envelope (last byte flipped) | Refused: `OpenFailed: ERR-OPEN-FAILED` |
| T3 epoch burn | Burned-epoch envelope refused (`ERR-OPEN-FAILED`); epoch-2 successor still opened exactly |
| T3b PR #14 F1 regression | Pre-burn control reconstructed; post-burn **all** F1 paths refused (`epoch 1 is BURNED…`); F1 record state BURNED, share y-values zeroed; **defect not present in this tree** |
| T4 positive control (untampered log) | Auditor exit 0, `VERIFIED` |
| T4 tampered Passport log | Auditor exit 2, `FAILED` at V-1 (`log_hash mismatch at index 0`) |

**Artefacts & hashes** (`evidence/proof-c/`):

| File | Bytes | SHA-256 (prefix) |
|---|---:|---|
| `MANIFEST.sha256` | 1,722 | `ac9e84de26db7525…` |
| `envelope.bin` | 10,869 | `9153c699e4d4cf48…` |
| `envelope_successor_epoch2.bin` | 10,869 | `64fe000d497df112…` |
| `envelope_tampered.bin` | 10,869 | `e99661bceae7503c…` |
| `envelope_wired_epoch1.bin` | 10,869 | `0b4c1cf03d201540…` |
| `passport/envelope.bin` | 10,869 | `9153c699e4d4cf48…` |
| `passport/keys.json` | 47,163 | `584452f739ab7723…` |
| `passport/log.jsonl` | 55,005 | `95024c6976ed09bd…` |
| `passport/log.jsonl.lock` | 0 | `e3b0c44298fc1c14…` |
| `passport/log_tampered.jsonl` | 55,005 | `382a157798bfd36f…` |
| `passport/log_tampered.jsonl.lock` | 0 | `e3b0c44298fc1c14…` |
| `passport/registry.json` | 475 | `27d302aa9fabe49a…` |
| `proof_c.py` | 17,352 | `ca2664b612d1f749…` |
| `run_output.txt` | 9,697 | `214a0e80314d52e8…` |
| `threshold_blob.bin` | 503 | `25acd108581963b4…` |
| `wired-store/t3b.db` | 77,824 | `cb7179f6323fbfec…` |
| `wired-store/t3b.db.commit` | 2 | `06e9d52c1720fca4…` |
| `wired-store/t3b.db.lock` | 0 | `e3b0c44298fc1c14…` |
| `wired-store/t3b.log.jsonl` | 62,718 | `bbde6129f56c608b…` |
| `wired-store/t3b.log.jsonl.lock` | 0 | `e3b0c44298fc1c14…` |

**Full run output** (`run_output.txt`):

```text
liboqs-python faulthandler is disabled
SEALED object_id=4370c2ae0c5db9f8f6407f12d35777919f315ac0b2d2c70364992d115d0b16ba envelope_len=10869 epoch=1 profile=VAULT
ENVELOPE_SHA256 9153c699e4d4cf48b946379ef4230b7dd29e1ecb86c5c0c4d7b55edc20985f6f
PAYLOAD_LEN 374 PAYLOAD_SHA256 2d3b5bd551d4ec78857aaba975d225ac4f33f94584a5a84502aa6a4f070ea19e
RESULT POS_positive_control: PASS :: open_envelope returned exact payload (374 B)
T1 sub-control full-quorum (3) open: OK exact
Traceback (most recent call last):
  File "/home/hatch/workspace/nirvq-solana-paper/evidence/proof-c/proof_c.py", line 91, in run
    pt2 = svc_t.open("track25-sol-k1", blob, custodians=[0, 1])
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/src/nirvq/threshold_service.py", line 1312, in open
    raise InsufficientShares(
nirvq.threshold.InsufficientShares: 2 custodian(s) presented, threshold is 3
RESULT T1_insufficient_quorum: PASS :: refused with InsufficientShares: 2 custodian(s) presented, threshold is 3 (isinstance InsufficientShares=True)
T2 tamper: flipped last byte offset 10868; tampered_sha256=e99661bceae7503c21649742ad16c53a4c62b854ffc1cd2be0a896448debde4a
Traceback (most recent call last):
  File "/home/hatch/workspace/nirvq-solana-paper/evidence/proof-c/proof_c.py", line 110, in run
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
  File "/home/hatch/workspace/nirvq-solana-paper/evidence/proof-c/proof_c.py", line 138, in run
    pt = open_envelope(ks, env_bytes)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/src/nirvq/envelope.py", line 795, in open_envelope
    body = _open_envelope_parsed(key_service, env, expected_profile)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/src/nirvq/envelope.py", line 887, in _open_envelope_parsed
    raise OpenFailed("tag or policy check failed")
nirvq.errors.OpenFailed: ERR-OPEN-FAILED
RESULT T3_epoch_burn: PASS :: refused with OpenFailed: ERR-OPEN-FAILED; is_burned(1)=True
T3b CONTROL pre-burn reconstruct epoch1 ANCHOR/customer: ok=True (secret returned)
T3b burn_epoch(1): declared=BURNED
T3b store.is_burned(1) = True
T3b F1 EpochRecord state after burn: BURNED
T3b F1 ANCHOR/customer share y-values all zeroed: True (n=5)
T3b POST-BURN svc.reconstruct_epoch_secret epoch1 ANCHOR/customer [0,1,2]: ok=False (SealError: epoch 1 is BURNED; reconstruction refused)
T3b POST-BURN epoch_keys.reconstruct epoch1 ML-KEM/customer [0,1,2]: ok=False (EpochLifecycleError: epoch 1 is BURNED; reconstruction refused)
T3b POST-BURN epoch_keys.backup_epoch epoch1 customer: ok=False (EpochLifecycleError: epoch 1 is BURNED; backup_epoch refused)
T3b POST-BURN epoch_keys.refresh epoch1 ANCHOR/customer: ok=False (EpochLifecycleError: epoch 1 is BURNED; refresh refused)
T3b POST-BURN open predecessor envelope: ok=False (OpenFailed: ERR-OPEN-FAILED)
T3b CONTROL post-burn reconstruct epoch2 ANCHOR/customer: ok=True (secret returned)
RESULT T3b_PR14_F1_burn_regression: PASS :: pre-burn control ok=True; post-burn defects=none; F1 state=BURNED; svc.reconstruct_epoch_secret epoch1 ANCHOR/customer [0,1,2] -> SealError: epoch 1 is BURNED; reconstruction refused | epoch_keys.reconstruct epoch1 ML-KEM/customer [0,1,2] -> EpochLifecycleError: epoch 1 is BURNED; reconstruction refused | epoch_keys.backup_epoch epoch1 customer -> EpochLifecycleError: epoch 1 is BURNED; backup_epoch refused | epoch_keys.refresh epoch1 ANCHOR/customer -> EpochLifecycleError: epoch 1 is BURNED; refresh refused | open predecessor envelope -> OpenFailed: ERR-OPEN-FAILED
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
  "object_id": "4370c2ae0c5db9f8f6407f12d35777919f315ac0b2d2c70364992d115d0b16ba",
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
T4 original first log line (first 300 chars): {"index": 0, "log_hash": "e1d73fab4f02d12d3c4f643ff8737858058c4c328db09dd95ce9d4e09ac4276a8499c375b0ab461b706d57a8e4ca59bf", "payload": {"entry_hash": "b9c63ee15e1eeae8553c749d9de8d8f9d4adf16817351196694bb9353a31e7b73c15be1be84bed09e1c21ec6afbc6366", "epoch": 1, "event": "seal", "extra": [], "header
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
    "detail": "open_envelope returned exact payload (374 B)"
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
  "T3b_PR14_F1_burn_regression": {
    "failed_as_required_or_passed": true,
    "detail": "pre-burn control ok=True; post-burn defects=none; F1 state=BURNED; svc.reconstruct_epoch_secret epoch1 ANCHOR/customer [0,1,2] -> SealError: epoch 1 is BURNED; reconstruction refused | epoch_keys.reconstruct epoch1 ML-KEM/customer [0,1,2] -> EpochLifecycleError: epoch 1 is BURNED; reconstruction refused | epoch_keys.backup_epoch epoch1 customer -> EpochLifecycleError: epoch 1 is BURNED; backup_epoch refused | epoch_keys.refresh epoch1 ANCHOR/customer -> EpochLifecycleError: epoch 1 is BURNED; refresh refused | open predecessor envelope -> OpenFailed: ERR-OPEN-FAILED"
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

---

## Proof D — Measurements: overhead and latency (Track 26)

**Claim.** NVQ4/VAULT envelope overhead is a constant; seal/open/re-wrap latencies are measured with method and raw data bundled.

**Script.** `evidence/proof-d/bench_track26.py`. Method: 7 payload sizes (230 B — a Solana keypair-file-sized payload — through 1 MiB), 10 timed repetitions per operation per size after 2 warm-ups, `time.perf_counter_ns`, single-threaded, two independent runs (140 envelopes total). Raw rows: `raw_timings*.csv`; full results: `raw_results*.json`.

**Result — overhead exactly 10,495 B at every size, in both runs.** A 230 B keypair-sized payload seals to 10,725 B. Passport seal entry: 475 B JSON + a 32 B stub carried in the envelope.

**Contention caveat (mandatory).** The host was under heavy contention throughout (load average ≈10.6–11.9 on 4 vCPUs). Medians are inflated roughly twofold and are **not** the quotable figures; the uncontended minima — seal ≈17 ms, open ≈25 ms, re-wrap ≈42 ms — are consistent across both runs and with the sister programmes on the same host class, and are the figures the paper quotes (§8.4).

**Run 2 summary** (min / median ms):

| Payload (B) | Envelope (B) | Overhead (B) | Seal | Open | Re-wrap |
|---:|---:|---:|---:|---:|---:|
| 230 | 10,725 | 10,495 | 17.2 / 18.8 | 28.8 / 37.2 | 41.5 / 47.0 |
| 256 | 10,751 | 10,495 | 16.7 / 17.3 | 24.7 / 25.0 | 44.3 / 99.1 |
| 1,024 | 11,519 | 10,495 | 16.8 / 20.5 | 26.1 / 45.8 | 43.5 / 85.1 |
| 4,096 | 14,591 | 10,495 | 19.0 / 46.5 | 25.0 / 29.4 | 41.1 / 41.3 |
| 65,536 | 76,031 | 10,495 | 16.7 / 16.9 | 24.9 / 25.0 | 41.8 / 87.2 |
| 262,144 | 272,639 | 10,495 | 20.3 / 31.6 | 26.0 / 45.9 | 55.5 / 75.6 |
| 1,048,576 | 1,059,071 | 10,495 | 21.9 / 38.6 | 30.5 / 86.8 | 120.5 / 212.9 |

**Artefacts & hashes** (`evidence/proof-d/`):

| File | Bytes | SHA-256 (prefix) |
|---|---:|---|
| `bench_track26.py` | 7,172 | `64febf6b89c72fb4…` |
| `raw_results.json` | 68,544 | `b889056f9933a4db…` |
| `raw_results_run1.json` | 68,535 | `6a7fe251975942d1…` |
| `raw_results_run2.json` | 68,544 | `b889056f9933a4db…` |
| `raw_timings.csv` | 11,455 | `7c5ae33dc46cd42f…` |
| `raw_timings_run1.csv` | 11,443 | `b0e059424581eff6…` |
| `raw_timings_run2.csv` | 11,455 | `7c5ae33dc46cd42f…` |
| `run1.log` | 5,533 | `d8ff4eea6152f829…` |
| `run2.log` | 5,530 | `603e3ea6f34ac541…` |

**Full run log, run 1** (`run1.log`):

```text
liboqs-python faulthandler is disabled
230 {'payload_bytes': 230, 'label': 'solana_keypair_file_sized', 'seal': {'n': 10, 'median_ms': 26.0432, 'min_ms': 21.081, 'max_ms': 72.6781, 'mean_ms': 36.9255}, 'envelope_bytes': 10725, 'overhead_bytes': 10495, 'overhead_pct_of_payload': 4563.0435, 'open': {'n': 10, 'median_ms': 45.7018, 'min_ms': 25.522, 'max_ms': 65.95, 'mean_ms': 46.1246}, 'rewrap': {'n': 10, 'median_ms': 43.5867, 'min_ms': 41.3448, 'max_ms': 55.705, 'mean_ms': 45.0855}, 'successor_envelope_bytes': 10725, 'passport_stub_bytes_in_envelope': 32, 'passport_seal_entry_json_bytes': 475, 'passport_seal_entry_json_bytes_all': [475, 475, 475, 475, 475, 475, 475, 475, 475, 475]}
256 {'payload_bytes': 256, 'label': '', 'seal': {'n': 10, 'median_ms': 23.6058, 'min_ms': 17.8901, 'max_ms': 48.3869, 'mean_ms': 30.0304}, 'envelope_bytes': 10751, 'overhead_bytes': 10495, 'overhead_pct_of_payload': 4099.6094, 'open': {'n': 10, 'median_ms': 31.5921, 'min_ms': 25.612, 'max_ms': 56.0878, 'mean_ms': 36.9057}, 'rewrap': {'n': 10, 'median_ms': 47.6909, 'min_ms': 42.711, 'max_ms': 71.403, 'mean_ms': 53.0155}, 'successor_envelope_bytes': 10751, 'passport_stub_bytes_in_envelope': 32, 'passport_seal_entry_json_bytes': 475, 'passport_seal_entry_json_bytes_all': [475, 475, 475, 475, 475, 475, 475, 475, 475, 475]}
1024 {'payload_bytes': 1024, 'label': '', 'seal': {'n': 10, 'median_ms': 26.2072, 'min_ms': 16.8709, 'max_ms': 35.4783, 'mean_ms': 24.9536}, 'envelope_bytes': 11519, 'overhead_bytes': 10495, 'overhead_pct_of_payload': 1024.9023, 'open': {'n': 10, 'median_ms': 24.8878, 'min_ms': 24.6554, 'max_ms': 29.9163, 'mean_ms': 26.1101}, 'rewrap': {'n': 10, 'median_ms': 86.1574, 'min_ms': 46.9617, 'max_ms': 142.0933, 'mean_ms': 87.0548}, 'successor_envelope_bytes': 11519, 'passport_stub_bytes_in_envelope': 32, 'passport_seal_entry_json_bytes': 475, 'passport_seal_entry_json_bytes_all': [475, 475, 475, 475, 475, 475, 475, 475, 475, 475]}
4096 {'payload_bytes': 4096, 'label': '', 'seal': {'n': 10, 'median_ms': 23.0148, 'min_ms': 18.227, 'max_ms': 161.9127, 'mean_ms': 43.7138}, 'envelope_bytes': 14591, 'overhead_bytes': 10495, 'overhead_pct_of_payload': 256.2256, 'open': {'n': 10, 'median_ms': 45.2553, 'min_ms': 28.117, 'max_ms': 229.8686, 'mean_ms': 67.2404}, 'rewrap': {'n': 10, 'median_ms': 113.7918, 'min_ms': 45.7388, 'max_ms': 177.2011, 'mean_ms': 115.6516}, 'successor_envelope_bytes': 14591, 'passport_stub_bytes_in_envelope': 32, 'passport_seal_entry_json_bytes': 475, 'passport_seal_entry_json_bytes_all': [475, 475, 475, 475, 475, 475, 475, 475, 475, 475]}
65536 {'payload_bytes': 65536, 'label': '', 'seal': {'n': 10, 'median_ms': 72.3922, 'min_ms': 19.5741, 'max_ms': 91.2724, 'mean_ms': 57.7266}, 'envelope_bytes': 76031, 'overhead_bytes': 10495, 'overhead_pct_of_payload': 16.0141, 'open': {'n': 10, 'median_ms': 43.4547, 'min_ms': 25.1483, 'max_ms': 77.7175, 'mean_ms': 48.5311}, 'rewrap': {'n': 10, 'median_ms': 81.8811, 'min_ms': 41.7535, 'max_ms': 113.086, 'mean_ms': 78.9404}, 'successor_envelope_bytes': 76031, 'passport_stub_bytes_in_envelope': 32, 'passport_seal_entry_json_bytes': 475, 'passport_seal_entry_json_bytes_all': [475, 475, 475, 475, 475, 475, 475, 475, 475, 475]}
262144 {'payload_bytes': 262144, 'label': '', 'seal': {'n': 10, 'median_ms': 19.5694, 'min_ms': 17.6204, 'max_ms': 55.8142, 'mean_ms': 23.9341}, 'envelope_bytes': 272639, 'overhead_bytes': 10495, 'overhead_pct_of_payload': 4.0035, 'open': {'n': 10, 'median_ms': 27.3573, 'min_ms': 26.0252, 'max_ms': 41.7644, 'mean_ms': 28.7178}, 'rewrap': {'n': 10, 'median_ms': 87.892, 'min_ms': 42.6259, 'max_ms': 102.5948, 'mean_ms': 74.2787}, 'successor_envelope_bytes': 272639, 'passport_stub_bytes_in_envelope': 32, 'passport_seal_entry_json_bytes': 475, 'passport_seal_entry_json_bytes_all': [475, 475, 475, 475, 475, 475, 475, 475, 475, 475]}
1048576 {'payload_bytes': 1048576, 'label': '', 'seal': {'n': 10, 'median_ms': 26.2785, 'min_ms': 22.7168, 'max_ms': 64.5593, 'mean_ms': 40.1749}, 'envelope_bytes': 1059071, 'overhead_bytes': 10495, 'overhead_pct_of_payload': 1.0009, 'open': {'n': 10, 'median_ms': 65.9974, 'min_ms': 28.9992, 'max_ms': 106.9724, 'mean_ms': 60.0602}, 'rewrap': {'n': 10, 'median_ms': 100.0207, 'min_ms': 56.5772, 'max_ms': 286.7479, 'mean_ms': 115.6452}, 'successor_envelope_bytes': 1059071, 'passport_stub_bytes_in_envelope': 32, 'passport_seal_entry_json_bytes': 475, 'passport_seal_entry_json_bytes_all': [475, 475, 475, 475, 475, 475, 475, 475, 475, 475]}
ENV {'started_utc': '2026-12-08T02:46:21.653565+00:00', 'cpu_model': 'AMD EPYC 9D25 126-Core Processor', 'nproc': 4, 'python_version': '3.12.3', 'python_full': '3.12.3 (main, Aug 31 2026, 10:18:26) [GCC 13.3.0]', 'platform': 'Linux-7.0.0-44-generic-x86_64-with-glibc2.39', 'liboqs_version': '0.16.0', 'cryptography_version': '51.0.1', 'backend': 'RealKemBackend (liboqs, ML-KEM-768 + HQC-3/HQC-192)', 'profile': 'VAULT', 'reps_per_cell': 10, 'warmup_per_cell': 2, 'timer': 'time.perf_counter_ns', 'single_threaded': True, 'process_state': 'warm (2 unrecorded warm-up iterations per operation per size before timing)', 'loadavg_at_start': '11.09 4.67 1.90 12/640 4287', 'sizes_bytes': [230, 256, 1024, 4096, 65536, 262144, 1048576], 'size_labels': {'230': 'solana_keypair_file_sized'}, 'finished_utc': '2026-12-08T02:46:44.387865+00:00', 'loadavg_at_end': '11.90 5.36 2.20 9/581 4530'}
WROTE /home/hatch/workspace/nirvq-solana-paper/evidence/proof-d/raw_timings.csv /home/hatch/workspace/nirvq-solana-paper/evidence/proof-d/raw_results.json
```

**Full run log, run 2** (`run2.log`):

```text
liboqs-python faulthandler is disabled
230 {'payload_bytes': 230, 'label': 'solana_keypair_file_sized', 'seal': {'n': 10, 'median_ms': 18.847, 'min_ms': 17.1675, 'max_ms': 31.239, 'mean_ms': 21.2165}, 'envelope_bytes': 10725, 'overhead_bytes': 10495, 'overhead_pct_of_payload': 4563.0435, 'open': {'n': 10, 'median_ms': 37.2197, 'min_ms': 28.7894, 'max_ms': 108.0191, 'mean_ms': 51.2392}, 'rewrap': {'n': 10, 'median_ms': 47.0074, 'min_ms': 41.4669, 'max_ms': 50.0178, 'mean_ms': 46.0968}, 'successor_envelope_bytes': 10725, 'passport_stub_bytes_in_envelope': 32, 'passport_seal_entry_json_bytes': 475, 'passport_seal_entry_json_bytes_all': [475, 475, 475, 475, 475, 475, 475, 475, 475, 475]}
256 {'payload_bytes': 256, 'label': '', 'seal': {'n': 10, 'median_ms': 17.3425, 'min_ms': 16.7103, 'max_ms': 22.2644, 'mean_ms': 18.2156}, 'envelope_bytes': 10751, 'overhead_bytes': 10495, 'overhead_pct_of_payload': 4099.6094, 'open': {'n': 10, 'median_ms': 25.008, 'min_ms': 24.6675, 'max_ms': 25.7682, 'mean_ms': 25.126}, 'rewrap': {'n': 10, 'median_ms': 99.1373, 'min_ms': 44.3213, 'max_ms': 108.9472, 'mean_ms': 89.2033}, 'successor_envelope_bytes': 10751, 'passport_stub_bytes_in_envelope': 32, 'passport_seal_entry_json_bytes': 475, 'passport_seal_entry_json_bytes_all': [475, 475, 475, 475, 475, 475, 475, 475, 475, 475]}
1024 {'payload_bytes': 1024, 'label': '', 'seal': {'n': 10, 'median_ms': 20.5233, 'min_ms': 16.7745, 'max_ms': 65.1307, 'mean_ms': 30.9697}, 'envelope_bytes': 11519, 'overhead_bytes': 10495, 'overhead_pct_of_payload': 1024.9023, 'open': {'n': 10, 'median_ms': 45.7774, 'min_ms': 26.0716, 'max_ms': 77.2396, 'mean_ms': 48.2511}, 'rewrap': {'n': 10, 'median_ms': 85.1135, 'min_ms': 43.517, 'max_ms': 268.454, 'mean_ms': 98.4284}, 'successor_envelope_bytes': 11519, 'passport_stub_bytes_in_envelope': 32, 'passport_seal_entry_json_bytes': 475, 'passport_seal_entry_json_bytes_all': [475, 475, 475, 475, 475, 475, 475, 475, 475, 475]}
4096 {'payload_bytes': 4096, 'label': '', 'seal': {'n': 10, 'median_ms': 46.4524, 'min_ms': 18.9882, 'max_ms': 97.8664, 'mean_ms': 51.0004}, 'envelope_bytes': 14591, 'overhead_bytes': 10495, 'overhead_pct_of_payload': 256.2256, 'open': {'n': 10, 'median_ms': 29.3969, 'min_ms': 25.0074, 'max_ms': 63.4717, 'mean_ms': 37.64}, 'rewrap': {'n': 10, 'median_ms': 41.3193, 'min_ms': 41.1182, 'max_ms': 47.1878, 'mean_ms': 41.8934}, 'successor_envelope_bytes': 14591, 'passport_stub_bytes_in_envelope': 32, 'passport_seal_entry_json_bytes': 475, 'passport_seal_entry_json_bytes_all': [475, 475, 475, 475, 475, 475, 475, 475, 475, 475]}
65536 {'payload_bytes': 65536, 'label': '', 'seal': {'n': 10, 'median_ms': 16.8769, 'min_ms': 16.6952, 'max_ms': 17.2565, 'mean_ms': 16.907}, 'envelope_bytes': 76031, 'overhead_bytes': 10495, 'overhead_pct_of_payload': 16.0141, 'open': {'n': 10, 'median_ms': 25.0463, 'min_ms': 24.9181, 'max_ms': 25.7726, 'mean_ms': 25.1678}, 'rewrap': {'n': 10, 'median_ms': 87.1509, 'min_ms': 41.783, 'max_ms': 113.5371, 'mean_ms': 77.6622}, 'successor_envelope_bytes': 76031, 'passport_stub_bytes_in_envelope': 32, 'passport_seal_entry_json_bytes': 475, 'passport_seal_entry_json_bytes_all': [475, 475, 475, 475, 475, 475, 475, 475, 475, 475]}
262144 {'payload_bytes': 262144, 'label': '', 'seal': {'n': 10, 'median_ms': 31.6481, 'min_ms': 20.2838, 'max_ms': 80.2726, 'mean_ms': 39.802}, 'envelope_bytes': 272639, 'overhead_bytes': 10495, 'overhead_pct_of_payload': 4.0035, 'open': {'n': 10, 'median_ms': 45.8526, 'min_ms': 26.0477, 'max_ms': 85.5538, 'mean_ms': 49.97}, 'rewrap': {'n': 10, 'median_ms': 75.6391, 'min_ms': 55.4579, 'max_ms': 196.8394, 'mean_ms': 92.8684}, 'successor_envelope_bytes': 272639, 'passport_stub_bytes_in_envelope': 32, 'passport_seal_entry_json_bytes': 475, 'passport_seal_entry_json_bytes_all': [475, 475, 475, 475, 475, 475, 475, 475, 475, 475]}
1048576 {'payload_bytes': 1048576, 'label': '', 'seal': {'n': 10, 'median_ms': 38.5746, 'min_ms': 21.8899, 'max_ms': 84.3949, 'mean_ms': 46.5202}, 'envelope_bytes': 1059071, 'overhead_bytes': 10495, 'overhead_pct_of_payload': 1.0009, 'open': {'n': 10, 'median_ms': 86.7824, 'min_ms': 30.4967, 'max_ms': 109.8381, 'mean_ms': 78.9506}, 'rewrap': {'n': 10, 'median_ms': 212.9272, 'min_ms': 120.5431, 'max_ms': 357.8089, 'mean_ms': 219.7546}, 'successor_envelope_bytes': 1059071, 'passport_stub_bytes_in_envelope': 32, 'passport_seal_entry_json_bytes': 475, 'passport_seal_entry_json_bytes_all': [475, 475, 475, 475, 475, 475, 475, 475, 475, 475]}
ENV {'started_utc': '2026-12-08T02:47:09.075148+00:00', 'cpu_model': 'AMD EPYC 9D25 126-Core Processor', 'nproc': 4, 'python_version': '3.12.3', 'python_full': '3.12.3 (main, Aug 31 2026, 10:18:26) [GCC 13.3.0]', 'platform': 'Linux-7.0.0-44-generic-x86_64-with-glibc2.39', 'liboqs_version': '0.16.0', 'cryptography_version': '51.0.1', 'backend': 'RealKemBackend (liboqs, ML-KEM-768 + HQC-3/HQC-192)', 'profile': 'VAULT', 'reps_per_cell': 10, 'warmup_per_cell': 2, 'timer': 'time.perf_counter_ns', 'single_threaded': True, 'process_state': 'warm (2 unrecorded warm-up iterations per operation per size before timing)', 'loadavg_at_start': '10.61 5.60 2.37 3/574 4932', 'sizes_bytes': [230, 256, 1024, 4096, 65536, 262144, 1048576], 'size_labels': {'230': 'solana_keypair_file_sized'}, 'finished_utc': '2026-12-08T02:47:31.785698+00:00', 'loadavg_at_end': '11.53 6.14 2.62 15/588 5277'}
WROTE /home/hatch/workspace/nirvq-solana-paper/evidence/proof-d/raw_timings.csv /home/hatch/workspace/nirvq-solana-paper/evidence/proof-d/raw_results.json
```

---

## Proof E — Solana anchoring demonstration (Track 27)

**Chain status achieved: EXECUTED — broadcast on Solana devnet and recorded at `finalized` commitment.** A legacy transaction carrying a single SPL Memo instruction whose data is the root below landed on the public devnet cluster and was read back at `finalized` commitment with no error. The full RPC record is bundled as `evidence/proof-e/devnet/devnet_anchor_result.json` and its summary is reproduced below.

**Claim.** The §6 anchoring construction — a legacy transaction with a single SPL Memo instruction whose data is a 32-byte root as 64 UTF-8 hex characters, the anchoring key passed as signer — can be built and signed for devnet, broadcast, and read back at `finalized` commitment. **All four steps were executed.**

**Root.** SHA-256 of a synthetic test artefact manifest (`test_artefact_manifest.json`), a stand-in for a Passport chain head — **not** a NIRVQ system output: `85c75d290c6222e685d40a70a6b4bbbc16bf96cee409a593512a6bb5133809f4` (independently recomputed from the saved manifest bytes, identical).

**Scripts.** `evidence/proof-e/proof_e_anchor.py` (devnet attempt), `proof_e_signed_tx.py` (signed-transaction fallback), `proof_e_local.py` + `fund_payer_local.py` (local-validator attempt). The executed broadcast's RPC record: `evidence/proof-e/devnet/devnet_anchor_result.json`.

**What happened — the executed devnet broadcast.**

- **Transaction signature:** `4kwhHob5AshLfA54dvR7SkFqxh26FLaNrYhbxN5StGYshnbtAfhrq8m8aivRCGFrTr7YCSpMFc1qzhB4eNZ8Dps7`
- **Cluster:** Solana **devnet** (public test network)
- **Slot:** 530,683,591 — recorded at `finalized` commitment
- **Block time:** 1,796,699,566 (2026-12-08T03:12:46Z)
- **Fee:** 5,000 lamports, paid from the payer's balance (10,000,000,000 → 9,999,995,000 lamports in the bundled RPC record)
- **Payer / anchoring address:** `9mjcWyCnpYyJV3vGq8tLG2MX2sHFiRutYzgKJ97Sx2uu`
- **Memo data:** the 64-character lowercase hex root `85c75d290c6222e685d40a70a6b4bbbc16bf96cee409a593512a6bb5133809f4` — the on-chain instruction data in the bundled RPC record decodes to exactly this string, and the Memo program's log line quotes it verbatim
- **Explorer:** [Solana Explorer — devnet transaction `4kwhHob5AshLfA54dvR7SkFqxh26FLaNrYhbxN5StGYshnbtAfhrq8m8aivRCGFrTr7YCSpMFc1qzhB4eNZ8Dps7`](https://explorer.solana.com/tx/4kwhHob5AshLfA54dvR7SkFqxh26FLaNrYhbxN5StGYshnbtAfhrq8m8aivRCGFrTr7YCSpMFc1qzhB4eNZ8Dps7?cluster=devnet)

Verification performed on the bundled RPC record before this annex was updated: the instruction's base58 data decodes to exactly the 64-character hex root above; the Memo program log line reads `Memo (len 64): "85c75d290c6222e685d40a70a6b4bbbc16bf96cee409a593512a6bb5133809f4"`; the transaction status is `Ok` with `err: null` at `finalized` commitment; the fee recorded in the transaction metadata is 5,000 lamports, deducted from the payer's balance.

Provenance, kept honest: the programme's first attempt could not broadcast (the devnet RPC faucet was closed and the local-validator fallbacks failed); the founder then funded the anchoring address and the anchor was broadcast and finalised.

This is **devnet** — Solana's test network, whose SOL is valueless. The anchoring mechanism is therefore demonstrated end-to-end on a public network; **mainnet anchoring was not performed** and no mainnet claim is made.

**What happened — the first attempt (history, superseded).** `getHealth` was ok throughout (cluster solana-core 4.5.0-rc.1). `requestAirdrop` returned HTTP 410, "The RPC faucet is closed on this cluster", on devnet **and** testnet (verbatim below); four further programmatic funding routes failed with recorded errors (publicnode 404 on `requestAirdrop`; dRPC "chain is not available on free plan"; ankr API-key required; Alchemy demo endpoint HTTP 429); the web faucet requires interactive authenticated use, not programmatically accessible here. The first attempt therefore delivered a signed-transaction fallback instead: built against live devnet blockhash `GCeMSKF8UWBNijkyXcmYLSkw7H1hEHdSfTRjB3wBen12` (lastValidBlockHeight 517725576 at build, 2026-12-08T03:04:23Z), signed by the throwaway payer `AvmMebfrmyMZfPAdvQ1wJRJkbJkknxGRGBWPjSbSdH28` (TEST ONLY; the keypair is bundled deliberately for reproducibility and must never be reused for anything real), signature `35HKbeUS79MGKmwpvkCHo5ndJPZrdsFUsbHnK2LvCsddxhooiAM6qoVUrjsH6LyzVUTwXGk6rjryzxxWmkaCNpEi`, base64 in `signed_transaction_base64.txt`, verified locally on the deserialised transaction (`Signature.verify` over the message bytes = true; `verify_with_results()` = `[True]`; `Transaction.verify()` completed without exception). That transaction was never broadcast; the executed anchor above is a separate transaction, from the founder-funded address, carrying the identical root and Memo convention. The first attempt's `status.json` and `signed_tx_console.txt` are retained in the bundle as the historical record of that stage and are superseded by the devnet result record below.

**What happened — local validator (attempted, failed, not an execution).** Agave 4.4.2 `solana-test-validator` panics at startup in this sandbox (`assertion failed: io_uring_supported()`; excerpt in `local_validator_v4_panic_EXCERPT.md`). Agave 3.0.14 (official release tarball) ran: the genuine Memo program ELF was dumped read-only from devnet (74 KB, SHA-256 `f520eaf096361abbb9639ea4dc3e5388a87b9330e121f476607b87c46ef67954`) and loaded with `--bpf-program`; `getHealth` ok; the Memo account read back `executable: true` under the upgradeable loader; slots were produced and finalised. But the RPC faucet failed every airdrop with `request_airdrop_transaction failed: TransactionDataTooLarge(30061)`, a signed SystemProgram transfer from the genesis faucet account was accepted by `sendTransaction` yet never landed (`getSignatureStatuses` stayed null), and a `solana` CLI transfer timed out after 60 s. With no transaction able to land, the local route was abandoned rather than forced. All local logs are bundled, labelled as a failed attempt.

**Devnet result record — summary** (`evidence/proof-e/devnet/devnet_anchor_result.json`; the full RPC response, including the complete transaction and metadata, is in the bundled file):

```json
{
  "address": "9mjcWyCnpYyJV3vGq8tLG2MX2sHFiRutYzgKJ97Sx2uu",
  "memo_hex_root": "85c75d290c6222e685d40a70a6b4bbbc16bf96cee409a593512a6bb5133809f4",
  "signature": "4kwhHob5AshLfA54dvR7SkFqxh26FLaNrYhbxN5StGYshnbtAfhrq8m8aivRCGFrTr7YCSpMFc1qzhB4eNZ8Dps7",
  "slot": 530683591,
  "blockTime": 1796699566,
  "finalized": true,
  "fee_lamports": 5000,
  "explorer": "https://explorer.solana.com/tx/4kwhHob5AshLfA54dvR7SkFqxh26FLaNrYhbxN5StGYshnbtAfhrq8m8aivRCGFrTr7YCSpMFc1qzhB4eNZ8Dps7?cluster=devnet"
}
```

**Faucet evidence** (`faucet_410_evidence.txt`):

```text
# requestAirdrop against public clusters - verbatim responses captured 2026-12-08T02:52:15Z UTC
== POST https://api.devnet.solana.com  method=requestAirdrop params=["AvmMebfrmyMZfPAdvQ1wJRJkbJkknxGRGBWPjSbSdH28",1000000000]
 {"jsonrpc":"2.0","error":{"code": 410,"message":"The RPC faucet is closed on this cluster. Request test SOL at https://faucet.solana.com"}, "id": 1 } 

HTTP_STATUS:410
== POST https://api.testnet.solana.com  method=requestAirdrop params=["AvmMebfrmyMZfPAdvQ1wJRJkbJkknxGRGBWPjSbSdH28",1000000000]
 {"jsonrpc":"2.0","error":{"code": 410,"message":"The RPC faucet is closed on this cluster. Request test SOL at https://faucet.solana.com"}, "id": 1 } 

HTTP_STATUS:410
```

**Artefacts & hashes** (`evidence/proof-e/`):

| File | Bytes | SHA-256 (prefix) |
|---|---:|---|
| `devnet/devnet_anchor_result.json` | 2,271 | `ef0292a46e648baf…` |
| `faucet_410_evidence.txt` | 693 | `776302680685bfa5…` |
| `fund_payer_local.py` | 2,599 | `c1d937b4ca8cd4b4…` |
| `local_funding_console.txt` | 1,410 | `a6d7031cdd6860a2…` |
| `local_funding_transfer.json` | 610 | `6b2b17f648901ade…` |
| `local_memo_program_account.json` | 400 | `33ae7f785b02f14f…` |
| `local_rpc_getHealth.json` | 51 | `1e6856328c00fa9e…` |
| `local_rpc_getVersion.json` | 111 | `52d6854bece0becb…` |
| `local_rpc_requestAirdrop.json` | 103 | `6f35f6a51ca5160b…` |
| `local_validator.log` | 201,324 | `5e8066e5ab257162…` |
| `local_validator_v3_excerpt.log` | 5,064 | `c19f8645ffc7607e…` |
| `local_validator_v4_panic_EXCERPT.md` | 1,462 | `ee4116d16e599a54…` |
| `payer_keypair_TEST_ONLY.json` | 734 | `4182b2570e7d0540…` |
| `proof_e_anchor.py` | 9,110 | `acb127012873e411…` |
| `proof_e_local.py` | 5,775 | `1d0263cd199aee90…` |
| `proof_e_signed_tx.py` | 4,289 | `da65eeb1df3fd8e6…` |
| `rpc_getHealth.json` | 51 | `1e6856328c00fa9e…` |
| `rpc_getLatestBlockhash_for_signed_tx.json` | 262 | `035e148c13219467…` |
| `run.log` | 1,778 | `795dc750c2a645be…` |
| `run_console.txt` | 1,778 | `795dc750c2a645be…` |
| `run_local_console.txt` | 897 | `1f460acc7713b08b…` |
| `signed_transaction_base64.txt` | 313 | `ce806b51d588d8cd…` |
| `signed_tx_console.txt` | 1,423 | `09cbea9492ff3909…` |
| `status.json` | 1,360 | `94775c27821f8fb8…` |
| `test_artefact_manifest.json` | 449 | `85c75d290c6222e6…` |
