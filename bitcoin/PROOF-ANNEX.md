# Appendix — Proof Annex: Executed Evidence (P-29 – P-33)

This annex records five executed-evidence proofs for the NIRVQ
system, run on 2026-12-08 against the production-verification tree
(`nirvqHQ/nirvq-system`, private). Each entry states the claim, the
exact commands run, the environment, the key outputs quoted verbatim,
the SHA-256 of every artefact shipped in the standalone evidence
bundle (`evidence/`, see `evidence/README.md`), and the result.

**Common environment (P-29, P-31, P-32 unless noted):** code tree
`~/workspace/nirvq-prod-verify/nirvq-system-main` (unmodified; all
state written inside the track directories); interpreter: the tree's
`.venv/bin/python`, **Python 3.12.3**; KEM backend reached only
through the tree's own `RealKemBackend` path — **real liboqs 0.16.0**,
backend label quoted by the service itself:
`REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)`; service:
`WiredSealingService`, profile **VAULT**, key backend **threshold**
(F1 `EpochKeyService`, Pedersen DKG dual sharings, SIMULATED
CUSTODIANS — the tree's own label, carried through unchanged).

**Safety basis (all proofs):** the only mnemonic material used is the
published BIP-39 test vector for 128-bit all-zero entropy
(`"abandon" ×11 + "about"`), self-checked in-script
(SHA-256(16 zero bytes)[0] = `0x37`, top nibble `0x3` → last word
"about"). No real seed, key, or entropy was used anywhere. All
custodian keys are simulated demo keys from the tree's demo
construction.

---

## P-29 — Seal / open / verify proof

**Result: PASS (8/8 steps, exit code 0, first run, no retries).**

**Claim.** A synthetic seed-backup document sealed under the wired
sealing service (VAULT, threshold backend, real ML-KEM-768 + HQC-192)
opens back byte-identically, and its Passport transparency-log chain
verifies both in-process and operator-absent from an exported bundle
in a separate process.

**Exact commands run.**

```sh
cd ~/workspace/nirvq-prod-verify/nirvq-system-main
~/workspace/nirvq-prod-verify/nirvq-system-main/.venv/bin/python \
  ~/workspace/nirvq-bitcoin-paper/track29/track29_seed_backup_seal_proof.py
# stdout/stderr captured to output.log; EXIT_CODE: 0

# step 7, run by the script as a subprocess (PYTHONPATH=<tree>/src):
.venv/bin/python -m nirvq.passport.verify_from_log \
  --log track29/bundle/log.jsonl --keys track29/bundle/keys.json \
  --envelope track29/bundle/envelope-c90b265c07c94fd0.bin \
  --registry track29/bundle/registry.json
# exit code 0
```

**Key outputs (quoted).**

- Plaintext: 1,206 B; `plaintext sha256:
  7089d7d5e8870e89aa9b0c38bfed3ec565fbb7b0112f544f0a69d2e1da1cbc95`
- `[PASS] 5-open-byte-identical — opened 1206 B, plaintext 1206 B,
  equal=True, opened sha256=7089d7d5…cbc95`
- Object `c90b265c07c94fd0e2f7f520d7cf0372d25469c43603aeabc7d0ebb22d0a78ac`,
  epoch 1, envelope 11,701 B, envelope SHA-256
  `d8f7673e13f31621ac7a6bd95c317f521b9c2031f86557334847b8882169440a`;
  Passport head
  `d00ced0a6ffa28064dac8fbd8cdd77e0494d86b9a0fc03d0a0f1a77836384ceb0f23b25169098e608084768c304f4042`
- In-process verifier (F2 `ThirdPartyVerifier`): verdict
  **`VERIFIED-LOCAL`**, labels `UNANCHORED`, `LOCAL LOG`; steps
  V-1 – V-10, V-12 – V-15, SUCCESSOR-BINDING and
  LIVE-EPOCH-NOT-BURNED all PASS; V-11 NOT-EVALUATED.
- Standalone bundle verifier (separate process, bundle files only):
  exit 0, verdict **`VERIFIED`**, reason `all evaluated steps pass`,
  evidence grade `LOCAL-LOG-SIMULATED-CUSTODIANS`, with the F-P13
  warnings recorded verbatim in `output.log` (unauthenticated
  caller-supplied keys; unsigned registry; no anchors supplied).

**Bundled artefacts (SHA-256).**

| Bundle path | Bytes | SHA-256 |
|---|---:|---|
| `p29-seal/track29_seed_backup_seal_proof.py` | 14,735 | `29add3927a159eeb51d4bb0dd60dd9306bf83d7668a6e97214c218ff10c5a76b` |
| `p29-seal/output.log` | 6,288 | `b96e07747b089aaadf8290dcf328872006adcee898d5551b771b224ad8e461a0` |
| `p29-seal/synthetic_seed_backup.json` | 1,206 | `7089d7d5e8870e89aa9b0c38bfed3ec565fbb7b0112f544f0a69d2e1da1cbc95` |
| `p29-seal/sealed_envelope.bin` | 11,701 | `d8f7673e13f31621ac7a6bd95c317f521b9c2031f86557334847b8882169440a` |
| `p29-seal/bundle/envelope-c90b265c07c94fd0.bin` | 11,701 | `d8f7673e13f31621ac7a6bd95c317f521b9c2031f86557334847b8882169440a` |
| `p29-seal/bundle/log.jsonl` | 55,005 | `b744fa513adfb771947bda23deeab763b09ec9347fb400dedb94458bdafea319` |
| `p29-seal/bundle/keys.json` | 47,163 | `8ae1799d0f8fca8321455873ec0acb0ce96852f1ddacf631e5db2bd593ceea37` |
| `p29-seal/bundle/registry.json` | 470 | `27d68f4454d34117200fc15572414366ae12fcc5b53206ae35130926c6985793` |

#### Full raw output — P-29 run log (`p29-seal/output.log`, SHA-256 `b96e07747b089aaadf8290dcf328872006adcee898d5551b771b224ad8e461a0`)

```text
COMMAND: ~/workspace/nirvq-prod-verify/nirvq-system-main/.venv/bin/python ~/workspace/nirvq-bitcoin-paper/track29/track29_seed_backup_seal_proof.py
CWD: /home/hatch/workspace/nirvq-prod-verify/nirvq-system-main
[PASS] 0-test-vector-checksum — SHA-256(16 zero bytes)[0]=0x37 (top nibble 0x3 -> last word index 3 = 'about'), 12 words
BIP-39 seed (published test vector): 5eb00bbddcf069084889a8ab9155568165f5c453ccb85e70811aaed6f6da5fc19a5ac40b389cd370d086206dec8aa6c43daea6690f20ad3d8d48b2d2ce9e38e4
master fingerprint (test vector): 73c5da0a
testnet account xpub m/84'/1'/0' (test vector): tpubDC8msFGeGuwnKG9Upg7DM2b4DaRqg3CUZa5g8v2SRQ6K4NSkxUgd7HsL2R8NfHCTZH4fj15rPCxSw8os9bUaSzLv3ZB7TwyrUcu1qMTxSgN
plaintext document: /home/hatch/workspace/nirvq-bitcoin-paper/track29/synthetic_seed_backup.json (1206 B)
plaintext sha256: 7089d7d5e8870e89aa9b0c38bfed3ec565fbb7b0112f544f0a69d2e1da1cbc95
liboqs-python faulthandler is disabled
backend: REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)
key backend: F1-threshold (EpochKeyService: Pedersen DKG dual sharings, customer-gate tokens; SIMULATED CUSTODIANS)
store: /home/hatch/workspace/nirvq-bitcoin-paper/track29/store/track29.db
passport log: /home/hatch/workspace/nirvq-bitcoin-paper/track29/store/track29.log.jsonl
[PASS] 1-service-constructed-real-kem-threshold — backend_label='REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)'
[PASS] 2-create-threshold-epoch-1 — status=ACTIVE; detail=threshold DKG: vendor (7,4) + customer ((5,3)); anchor secret DKG-defined
[PASS] 3-beacon-heartbeat-accepted-may-seal — heartbeat accepted=True, may_seal=(True, OK)
sealed object metadata: {
  "object_id": "c90b265c07c94fd0e2f7f520d7cf0372d25469c43603aeabc7d0ebb22d0a78ac",
  "profile": "VAULT",
  "epoch_id": 1,
  "envelope_bytes": 11701,
  "body_digest": "62f3f7036242b4c78128a9074466050bcd023b50b6154af2a24e861f15a26bf523c1c5e0053c1501b5881a9a6a2ede93",
  "stub": "ea6a45471ed7b9df56b3d600ed02f4984a7e105a42eb0127b5c5e94a0613132a",
  "label": "seed-backup-track29",
  "chain": "bitcoin",
  "status": "LIVE",
  "passport_version": "NIRVQ-PASSPORT-v0.1-LOCAL",
  "passport_head": "d00ced0a6ffa28064dac8fbd8cdd77e0494d86b9a0fc03d0a0f1a77836384ceb0f23b25169098e608084768c304f4042",
  "anchoring": "UNANCHORED \u2014 LOCAL LOG only; threshold PQ signatures + external anchoring Absent (F2 not landed); beacon staleness gate Absent (F3)",
  "backend": "REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)",
  "key_backend": "F1-threshold (EpochKeyService: Pedersen DKG dual sharings, customer-gate tokens; SIMULATED CUSTODIANS)"
}
sealed envelope: /home/hatch/workspace/nirvq-bitcoin-paper/track29/sealed_envelope.bin (11701 B)
envelope sha256: d8f7673e13f31621ac7a6bd95c317f521b9c2031f86557334847b8882169440a
[PASS] 4-seal-seed-backup-vault-epoch-1 — object_id=c90b265c07c94fd0e2f7f520d7cf0372d25469c43603aeabc7d0ebb22d0a78ac, envelope_bytes=11701, body_digest=62f3f7036242b4c78128a9074466050b…
[PASS] 5-open-byte-identical — opened 1206 B, plaintext 1206 B, equal=True, opened sha256=7089d7d5e8870e89aa9b0c38bfed3ec565fbb7b0112f544f0a69d2e1da1cbc95
verify_from_log verdict (in-process, F2 ThirdPartyVerifier):
{
  "object_id": "c90b265c07c94fd0e2f7f520d7cf0372d25469c43603aeabc7d0ebb22d0a78ac",
  "verdict": "VERIFIED-LOCAL",
  "labels": [
    "UNANCHORED",
    "LOCAL LOG"
  ],
  "steps": {
    "V-1": "PASS",
    "V-2": "PASS",
    "V-3": "PASS",
    "V-4": "PASS",
    "V-5": "PASS",
    "V-6": "PASS",
    "V-7": "PASS",
    "V-8": "PASS",
    "V-9": "PASS",
    "V-10": "PASS",
    "V-11": "NOT-EVALUATED",
    "V-12": "PASS",
    "V-13": "PASS",
    "V-14": "PASS",
    "V-15": "PASS",
    "SUCCESSOR-BINDING": "PASS",
    "LIVE-EPOCH-NOT-BURNED": "PASS"
  },
  "failed_step": null,
  "failure": null,
  "note": "Phase 2 verification via F2 ThirdPartyVerifier (V-1\u2013V-15): log + public keys alone. Threshold PQ signatures are the F2 simulated 5-of-9 ML-DSA-65 multisignature; external anchoring Absent \u2014 the log is LOCAL (OP-07 OPEN). V-11 NOT-EVALUATED (no BLS evidence, F3). This is NOT a bare VERIFIED Passport verdict."
}
[PASS] 6-verify-from-log-verified-local — verdict=VERIFIED-LOCAL, labels=['UNANCHORED', 'LOCAL LOG'], evaluated steps=['LIVE-EPOCH-NOT-BURNED', 'SUCCESSOR-BINDING', 'V-1', 'V-10', 'V-12', 'V-13', 'V-14', 'V-15', 'V-2', 'V-3', 'V-4', 'V-5', 'V-6', 'V-7', 'V-8', 'V-9']
bundle: {
  "log": "/home/hatch/workspace/nirvq-bitcoin-paper/track29/bundle/log.jsonl",
  "keys": "/home/hatch/workspace/nirvq-bitcoin-paper/track29/bundle/keys.json",
  "registry": "/home/hatch/workspace/nirvq-bitcoin-paper/track29/bundle/registry.json",
  "envelopes": {
    "c90b265c07c94fd0e2f7f520d7cf0372d25469c43603aeabc7d0ebb22d0a78ac": "/home/hatch/workspace/nirvq-bitcoin-paper/track29/bundle/envelope-c90b265c07c94fd0.bin"
  }
}
standalone verifier stdout:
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
  "object_id": "c90b265c07c94fd0e2f7f520d7cf0372d25469c43603aeabc7d0ebb22d0a78ac",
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

standalone verifier stderr:
warning: verifying with unauthenticated custodian/witness keys (no --pins supplied); VERIFIED rests on caller-supplied keys (F-P13)
warning: registry is unsigned (no signature_hex); V-2/V-5/V-7/V-8/V-9/V-15 rest on caller-supplied, unauthenticated values (F-P13)
warning: no anchors supplied (--anchors); the verdict rests on the operator's log alone (UNANCHORED, plan 07 §2.4)
liboqs-python faulthandler is disabled

standalone verifier exit code: 0
standalone verifier verdict field: 'VERIFIED'
[PASS] 7-standalone-bundle-verify-verified — separate process, bundle files only: exit 0, verdict 'VERIFIED'

8/8 steps PASS
TRACK29 RESULT: ALL STEPS PASS
EXIT_CODE: 0
```

---

## P-30 — Bitcoin anchor proof (OpenTimestamps)

**Result: CONFIRMED — proof created and submitted
2026-12-08T00:05:59Z; upgraded the same day to a Bitcoin
block-header attestation: Bitcoin block [979218](https://mempool.space/block/979218)
(block time 2026-12-08 00:29:06 UTC), anchoring transaction
[696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb](https://mempool.space/tx/696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb).**

**Claim.** The P-29 Passport checkpoint (Merkle root, SHA-384:
`d00ced0a6ffa28064dac8fbd8cdd77e0494d86b9a0fc03d0a0f1a77836384ceb0f23b25169098e608084768c304f4042`
— single-entry batch, so root == SEAL entry_hash == Passport head)
was packaged into an anchor manifest built with the tree's own
Merkle code, and the manifest was stamped with OpenTimestamps on
**2026-12-08T00:05:59Z**, submitting to 3 calendar pools (4 calendar
endpoints).

**Exact commands run.**

```sh
# build the manifest (tree Merkle code, copies only) — exit 0, PASS
~/workspace/nirvq-prod-verify/nirvq-system-main/.venv/bin/python \
  track30_build_anchor_manifest.py
# stamp — exit 0
ots stamp ANCHOR-MANIFEST.json
ots info ANCHOR-MANIFEST.json.ots        # exit 0
ots verify -f ANCHOR-MANIFEST.json ANCHOR-MANIFEST.json.ots
# exit 1 — per calendar: "Pending confirmation in Bitcoin blockchain" ×4
ots upgrade ANCHOR-MANIFEST.json.ots
# exit 1 — "Failed! Timestamp not complete" (nothing to upgrade yet)
```

Tooling: `ots` v0.8.0 (opentimestamps-client 0.8.0, opentimestamps
0.5.0, python-bitcoinlib 0.12.2), Python 3.12.3, from the tree's venv
(`ots` is absent from the system PATH).

**Key outputs (quoted).**

- Manifest SHA-256 (the hash OpenTimestamps commits):
  `4c2a395d2757632ed5540da8818066cd9436a8841de28d9db684f87b5261399a`;
  `ots info` independently reports the same file hash.
- `.ots` SHA-256 (upgraded proof, as now bundled):
  `cbdb5b992691dfeee14b99b47f7de3b535d6eb8e51d1546218c2dc2a8dbf4b89`
  (1,772 B). The original pending proof was 805 B, SHA-256
  `d2a0e822f167418e92476d08508d8c8c5bcda5778233ea20a3d40d73b071f6d0`.
- State at submission: exactly **4 `PendingAttestation`s**
  (calendars `alice.btc.calendar.opentimestamps.org`,
  `bob.btc.calendar.opentimestamps.org`,
  `btc.calendar.catallaxy.com`,
  `finney.calendar.eternitywall.com`); no
  BitcoinBlockHeaderAttestation was present at that time.
- State after the 2026-12-08 upgrade (the bundled proof): the bob
  branch carries a `BitcoinBlockHeaderAttestation` at height
  **979218** — block [979218](https://mempool.space/block/979218), block merkle root
  `4e8ef3692b6beba11a5b95a27a411105c26ce4080f63ca30ae75eb3db1d24bb7`
  (matching the block's published merkle root), anchoring
  transaction [696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb](https://mempool.space/tx/696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb).
  The alice, catallaxy and finney branches remain
  `PendingAttestation`; one completed attestation is sufficient.
- Precedent (a different, earlier proof, **not** this anchor): the
  tree's precedent anchor was confirmed in **Bitcoin block
  [979115](https://mempool.space/block/979115)**. This track's proof does not inherit that
  confirmation; its block-979218 confirmation above is its own.

**Reader's verification.** The calendars aggregated the submission
into Bitcoin block 979218, and the bundled proof has already been
upgraded; a reader verifies it with:

```sh
cd evidence/p30-anchor
ots upgrade ANCHOR-MANIFEST.json.ots
ots verify -f ANCHOR-MANIFEST.json ANCHOR-MANIFEST.json.ots
# success prints "Success! Bitcoin block <height> attests existence
# as of <unix time>" — that height is this anchor's confirmation
sha256sum ANCHOR-MANIFEST.json
# must equal 4c2a395d2757632ed5540da8818066cd9436a8841de28d9db684f87b5261399a
```

The correct label is now **Bitcoin-confirmed (block 979218)**;
before the upgrade it was calendar-attested / Bitcoin-pending, and
the run log below records that earlier state. The confirmation can
also be inspected directly on a public block explorer: block
[979218](https://mempool.space/block/979218), anchoring transaction [696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb](https://mempool.space/tx/696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb).

**Bundled artefacts (SHA-256).**

| Bundle path | Bytes | SHA-256 |
|---|---:|---|
| `p30-anchor/track30_build_anchor_manifest.py` | 7,225 | `18931cda461a6d74b03976fa4a663181a9f95c28781c20499bab6e75b94ffa44` |
| `p30-anchor/output.log` | 11,178 | `440aec993a54364acbcb40d563845b2c9b21d18b251a9b0142c4d627bec39f1c` |
| `p30-anchor/ANCHOR-MANIFEST.json` | 3,396 | `4c2a395d2757632ed5540da8818066cd9436a8841de28d9db684f87b5261399a` |
| `p30-anchor/ANCHOR-MANIFEST.json.ots` | 1,772 | `cbdb5b992691dfeee14b99b47f7de3b535d6eb8e51d1546218c2dc2a8dbf4b89` |
| `p30-anchor/upgrade-verify.log` | 7,521 | `e3b29bc768c55d169642c3ac54e30da1ee89425dbecdf4679a21fd84c4246b7f` |

**Precedent artefacts (shipped, RF-2).** The separate precedent anchor
cited in the paper (Section 6.1) — an earlier programme evidence
manifest confirmed in **Bitcoin block [979115](https://mempool.space/block/979115)** — is shipped in this
bundle so the claim is checkable from the paper plus bundle alone.
Parsing the `.ots` with the OpenTimestamps library shows a
`BitcoinBlockHeaderAttestation` at height **979115**, and the proof's
file hash equals the precedent manifest's SHA-256 below. This
precedent belongs to that manifest only; the P-30 anchor above
has since confirmed in its own right (Bitcoin block [979218](https://mempool.space/block/979218))
and does not inherit this precedent.

| Bundle path | Bytes | SHA-256 |
|---|---:|---|
| `p30-anchor/PRECEDENT-979115-ANCHOR-MANIFEST.json` | 711 | `0ebeb56c4edd38cb153e18bdd879da7cd0a7f15e9a1265269448251124853585` |
| `p30-anchor/PRECEDENT-979115-ANCHOR-MANIFEST.json.ots` | 1,980 | `5020b43b3f255913032d14f0ec6b3b01241294763926cc2d6cb3171427affb38` |

#### Post-upgrade record — `p30-anchor/upgrade-verify.log` (SHA-256 `e3b29bc768c55d169642c3ac54e30da1ee89425dbecdf4679a21fd84c4246b7f`)

The upgrade and verification recorded above, in full:

```text
=== P-30 UPGRADE AND VERIFICATION — 2026-12-08 (post-submission) ===

Original submission: 2026-12-08T00:05:59Z (see output.log).
Original pending proof: 805 B, SHA-256 d2a0e822f167418e92476d08508d8c8c5bcda5778233ea20a3d40d73b071f6d0, 4 PendingAttestations, no Bitcoin attestation.

--- ots upgrade (calendar https://bob.btc.calendar.opentimestamps.org) ---
Got 1 attestation(s) from https://bob.btc.calendar.opentimestamps.org
Success! Timestamp complete
(A whole-proof upgrade attempt against all four calendars aborted on a dropped connection from one calendar; the per-calendar upgrade against bob completed the bob branch. The alice, catallaxy and finney branches remain PendingAttestation in the upgraded proof; one Bitcoin attestation is sufficient.)

--- sha256sum (after upgrade) ---
4c2a395d2757632ed5540da8818066cd9436a8841de28d9db684f87b5261399a  ANCHOR-MANIFEST.json
cbdb5b992691dfeee14b99b47f7de3b535d6eb8e51d1546218c2dc2a8dbf4b89  ANCHOR-MANIFEST.json.ots

--- ots info ANCHOR-MANIFEST.json.ots (full decode, upgraded proof) ---
File sha256 hash: 4c2a395d2757632ed5540da8818066cd9436a8841de28d9db684f87b5261399a
Timestamp:
append 7e8a93ceb8810b20b7e5b4420c21df6d
sha256
 -> append 5f3b00c2eacadedf
    sha256
    append deba264edd8036545ad45b9cdcc48611
    sha256
    prepend b95c273b5a4e23c1710d8e28047dbee8ef81e3f7885ebdc6f3b8bd05195b4a63
    sha256
    append 2507919a49d6b0b35cad3d0a2c1c8254cc556b842dc2bd4803abe0dc2cf517db
    sha256
    append a574b6b7ca8e15821b61fb2b3357bfa58276f1700ae245a4b6731a9a99423c68
    sha256
    prepend 6b1749eb
    append 42c86d309fd4d366
    verify PendingAttestation('https://bob.btc.calendar.opentimestamps.org')
    sha256
    append bdee3854a98396959134de0d167b18ad98c53354fb4f85b8a61f3da2f84ec7a0
    sha256
    prepend c51edb18450588f809753537dd0db121b2420c6cd1cd2fe21c4fe29707ae0917
    sha256
    append e48b800218193b8ef2dc7e43da7fa5c9059301fdf8342fecf31fa30b85e68784
    sha256
    append efa707e70a475966dbd3d83532f97c8a0cf8a76c35ec776bb2d58dbd49434366
    sha256
    append ec0c38ad5072faf423a1ea51203396ba7016b017af1d6f31c6a87d0bef0ffd68
    sha256
    append 9c47e7009500842cbf34672a3f4b59d1eb7a9b91cfb062fa4c9ecf90e51fb07b
    sha256
    prepend 24800bf4ded56f432808f084927c311438cde75619124c7dd297a64a919b545c
    sha256
    prepend 9e1b51b905c8dfd8b073ef5c37dfbc7cadd5bde4dc340790922b617ee4719f8e
    sha256
    append 46144429d68bcfa8964f8bdf535c0feb5572e42ec0359bab70fd97069a506146
    sha256
    prepend b0987236f323490937a024a3fb13f17f6481a2d34ab0dc1fb14f4b7fa838d1b4
    sha256
    append 3248d7c9c5d11e7ccdaa2e0b3ecb2c1f410ba5ca459990eed0ae1679ec8e2617
    sha256
    prepend 01000000012662bc40186a9b6962f27a488af3fece403fd86c4314f840152bb54b4fbc47060000000000feffffff02dc3c0000000000001600147d2361da0de4096762db963ff6eb15a7e94b34fa0000000000000000226a20
    append 11f10e00
    # Transaction id 696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb
    sha256
    sha256
    prepend 0e7c9ab1e2e6f0d7d6c826ce9dc23ebd8cbdeb3e828b90a1f6b27322150b7a01
    sha256
    sha256
    append bb0785e27071708e622f3ebc1b16508d424b0d545a95e0e93cbcf0a68092fff2
    sha256
    sha256
    append 7a403d70090d5057947b6eb1274d6ce45dd35d79812861871d71f769871865c0
    sha256
    sha256
    prepend d536f1813ac45715315ad93db9888afa8cd2d38f78c9867dd9d667f1e891b5f1
    sha256
    sha256
    prepend 2cbbaf6c7bdf97de417ef72939a8585c5c86012f51dbda61864fe07599e5ed54
    sha256
    sha256
    append 158d3d5f5569df951cf2030b31bdcbda4d4d34fa6493bb4030598c909b92c6a0
    sha256
    sha256
    append 1d9fb53b3f066ee7d5d55df6c2b721704c229b25788ab51b06f832489675aa75
    sha256
    sha256
    prepend 467731d9597ed1d67668510d71474dcf3a6e8e935624c2ab058794929f618293
    sha256
    sha256
    prepend f99c0bb094e7d2bb0f689ebf57af2055889884df2d3623bc80722366ebbd9a1e
    sha256
    sha256
    append 30f4c8dec729613290829853acf8d094ab27804005ab286c161e7e61e6a5270f
    sha256
    sha256
    append a4d667b899ed4b53c59766358381dbaaa4379388de732029e3b9efd6da0ce127
    sha256
    sha256
    append 350fea67c0a693ee464e556a851f78ae39852fab961739aa70d78905f3f9472e
    sha256
    sha256
    append 3dde0616fd6f642dfdd85100bd2545a58644a95594b68b3535f3f10d43b7125a
    sha256
    sha256
    verify BitcoinBlockHeaderAttestation(979218)
    # Bitcoin block merkle root 4e8ef3692b6beba11a5b95a27a411105c26ce4080f63ca30ae75eb3db1d24bb7
 -> append 977f358ab3ff785b2009fbc8c0d77327
    sha256
    append 601f21bec8eb83f7fe15e86f470717f796a2991ef4d59b1be483573385698686
    sha256
    append 464910eb57822ecaf53ed75eba093f0c3d69e0b7db38109a83a6522e5e201dab
    sha256
    prepend 6b1749ea
    append e0f2b5294a0d6e7d
    verify PendingAttestation('https://btc.calendar.catallaxy.com')
 -> append aeef9ae46e8c49f7
    sha256
    append cf09399ac8f73586131e636ce26330c74c2f6e77742d8aa864d7ab155ce787a8
    sha256
    append 335beeab8762c515f009fc92447592cf
    sha256
    prepend b91e4c6b2f58e7e8a785be55c364cacacd9517cd22688b274ae9cb265ac77e9a
    sha256
    prepend 6b1749ea
    append 83bfc799f3a5325d
    verify PendingAttestation('https://alice.btc.calendar.opentimestamps.org')
 -> append dc6d340979d7df075930808f6cd3e4e5
    sha256
    append 7b8e21b4bbbd5dec029eac3b4fccfc9d9d943cfdab927e55b73d939f89df3e41
    sha256
    append e9b751ff6fb577146751fd603bf55845ead50a7c8c6e3655601ac8925a89b8a2
    sha256
    append 7c9ece425c08be37ecbb155f7d0bfd3e47ea983203eeb87a759955e65c780c86
    sha256
    prepend 6b1749eb
    append f6ee7b8ac1f78129
    verify PendingAttestation('https://finney.calendar.eternitywall.com')


--- Independent cross-check against the Bitcoin blockchain (mempool.space API, fetched 2026-12-08 ~03:17-03:19 UTC) ---
GET https://mempool.space/api/block-height/979218
00000000000000000001307bb8fc4984f36c51a2839f57e6783bac8bafe4d836

GET https://mempool.space/api/block/00000000000000000001307bb8fc4984f36c51a2839f57e6783bac8bafe4d836
{"id":"00000000000000000001307bb8fc4984f36c51a2839f57e6783bac8bafe4d836","height":979218,"timestamp":1796689746,"tx_count":7213,"merkle_root":"4e8ef3692b6beba11a5b95a27a411105c26ce4080f63ca30ae75eb3db1d24bb7","previousblockhash":"0000000000000000000102f7a2660011086afbc5d84f71b0d1c1a9ad63e0d38a"}
Block time 1796689746 = 2026-12-08 00:29:06 UTC.
The block's merkle_root 4e8ef3692b6beba11a5b95a27a411105c26ce4080f63ca30ae75eb3db1d24bb7 equals the merkle root the upgraded proof's BitcoinBlockHeaderAttestation(979218) path computes (see ots info decode above).

GET https://mempool.space/api/tx/696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb
{"txid":"696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb","status":{"confirmed":true,"block_height":979218,"block_hash":"00000000000000000001307bb8fc4984f36c51a2839f57e6783bac8bafe4d836","block_time":1796689746}, ... vout[1] = OP_RETURN OP_PUSHBYTES_32 909c40cbe5db30504004e1f4f47708c1da90a85697c38ba8357c2dcf71bc8b7e ...}
The anchoring transaction id was recovered from the proof itself: walking the upgraded proof's operation path, the value after the transaction-template append/prepend steps and the double SHA-256 is this txid; the explorer record confirms it is in block 979218 and carries an OP_RETURN output.

CONCLUSION: Annex P-30 anchor is CONFIRMED in Bitcoin block 979218 (2026-12-08 00:29:06 UTC), anchoring transaction 696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb.
Block: https://mempool.space/block/979218
Tx:    https://mempool.space/tx/696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb
```

#### Full raw output — P-30 run log (`p30-anchor/output.log`, SHA-256 `440aec993a54364acbcb40d563845b2c9b21d18b251a9b0142c4d627bec39f1c`)

```text
=== STEP 1: build anchor manifest (tree merkle code, copies only) ===
COMMAND: ~/workspace/nirvq-prod-verify/nirvq-system-main/.venv/bin/python track30_build_anchor_manifest.py
checkpoint: index=1 batch_index=0 signed=True valid_signers=5
entry_hashes (1): ['d00ced0a6ffa28064dac8fbd8cdd77e0494d86b9a0fc03d0a0f1a77836384ceb0f23b25169098e608084768c304f4042']
recomputed merkle_root (tree nirvq.passport.merkle.merkle_root): d00ced0a6ffa28064dac8fbd8cdd77e0494d86b9a0fc03d0a0f1a77836384ceb0f23b25169098e608084768c304f4042
checkpoint payload merkle_root:                                d00ced0a6ffa28064dac8fbd8cdd77e0494d86b9a0fc03d0a0f1a77836384ceb0f23b25169098e608084768c304f4042
[PASS] recomputed Merkle root == checkpoint merkle_root (single-leaf batch: root == entry_hash == passport_head)
[PASS] the checkpoint's sole entry is the SEAL entry for object c90b265c07c94fd0e2f7f520d7cf0372d25469c43603aeabc7d0ebb22d0a78ac; entry_hash == passport_head == d00ced0a6ffa28064dac8fbd8cdd77e0494d86b9a0fc03d0a0f1a77836384ceb0f23b25169098e608084768c304f4042
[PASS] head_attestation index=2 binds checkpoint log_hash=10d694f88a8095ce674a258a1292913a828a5462d560515430766c43f103ea8b089d9cb84e57e3e402742df96de6b4e7
  track29_passport_log_bundle: sha256=b744fa513adfb771947bda23deeab763b09ec9347fb400dedb94458bdafea319 bytes=55005
  track29_passport_log_store: sha256=b744fa513adfb771947bda23deeab763b09ec9347fb400dedb94458bdafea319 bytes=55005
  track29_sealed_envelope: sha256=d8f7673e13f31621ac7a6bd95c317f521b9c2031f86557334847b8882169440a bytes=11701
  track29_bundle_envelope: sha256=d8f7673e13f31621ac7a6bd95c317f521b9c2031f86557334847b8882169440a bytes=11701
  track29_bundle_keys: sha256=8ae1799d0f8fca8321455873ec0acb0ce96852f1ddacf631e5db2bd593ceea37 bytes=47163
  track29_bundle_registry: sha256=27d68f4454d34117200fc15572414366ae12fcc5b53206ae35130926c6985793 bytes=470
  track29_synthetic_seed_backup_plaintext: sha256=7089d7d5e8870e89aa9b0c38bfed3ec565fbb7b0112f544f0a69d2e1da1cbc95 bytes=1206
[PASS] envelope SHA-256 matches the Track 29 value; bundle log == store log
manifest written: /home/hatch/workspace/nirvq-bitcoin-paper/track30/anchor/ANCHOR-MANIFEST.json (3396 B)
manifest sha256 (THE HASH OPENTIMESTAMPS COMMITS): 4c2a395d2757632ed5540da8818066cd9436a8841de28d9db684f87b5261399a
TRACK30 MANIFEST: PASS
EXIT_CODE: 0
=== STEP 2: tool versions ===
which ots (system PATH): absent on PATH
ots used: /home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/.venv/bin/ots
v0.8.0
opentimestamps        0.5.0
opentimestamps-client 0.8.0
python-bitcoinlib     0.12.2
Python 3.12.3

=== STEP 3: ots stamp ANCHOR-MANIFEST.json ===
2026-12-08T00:05:59Z
Submitting to remote calendar https://a.pool.opentimestamps.org
Submitting to remote calendar https://b.pool.opentimestamps.org
Submitting to remote calendar https://a.pool.eternitywall.com
Submitting to remote calendar https://ots.btc.catallaxy.com
STAMP_EXIT_CODE: 0
total 8
drwxrws--- 1 root nogroup   88 Dec  8 00:06 .
drwxrws--- 1 root nogroup  118 Dec  8 00:05 ..
-rw-rw---- 1 root nogroup 3396 Dec  8 00:05 ANCHOR-MANIFEST.json
-rw-rw---- 1 root nogroup  805 Dec  8 00:06 ANCHOR-MANIFEST.json.ots
=== STEP 4: ots info ANCHOR-MANIFEST.json.ots ===
File sha256 hash: 4c2a395d2757632ed5540da8818066cd9436a8841de28d9db684f87b5261399a
Timestamp:
append 7e8a93ceb8810b20b7e5b4420c21df6d
sha256
 -> append 5f3b00c2eacadedf
    sha256
    append deba264edd8036545ad45b9cdcc48611
    sha256
    prepend b95c273b5a4e23c1710d8e28047dbee8ef81e3f7885ebdc6f3b8bd05195b4a63
    sha256
    append 2507919a49d6b0b35cad3d0a2c1c8254cc556b842dc2bd4803abe0dc2cf517db
    sha256
    append a574b6b7ca8e15821b61fb2b3357bfa58276f1700ae245a4b6731a9a99423c68
    sha256
    prepend 6b1749eb
    append 42c86d309fd4d366
    verify PendingAttestation('https://bob.btc.calendar.opentimestamps.org')
 -> append 977f358ab3ff785b2009fbc8c0d77327
    sha256
    append 601f21bec8eb83f7fe15e86f470717f796a2991ef4d59b1be483573385698686
    sha256
    append 464910eb57822ecaf53ed75eba093f0c3d69e0b7db38109a83a6522e5e201dab
    sha256
    prepend 6b1749ea
    append e0f2b5294a0d6e7d
    verify PendingAttestation('https://btc.calendar.catallaxy.com')
 -> append aeef9ae46e8c49f7
    sha256
    append cf09399ac8f73586131e636ce26330c74c2f6e77742d8aa864d7ab155ce787a8
    sha256
    append 335beeab8762c515f009fc92447592cf
    sha256
    prepend b91e4c6b2f58e7e8a785be55c364cacacd9517cd22688b274ae9cb265ac77e9a
    sha256
    prepend 6b1749ea
    append 83bfc799f3a5325d
    verify PendingAttestation('https://alice.btc.calendar.opentimestamps.org')
 -> append dc6d340979d7df075930808f6cd3e4e5
    sha256
    append 7b8e21b4bbbd5dec029eac3b4fccfc9d9d943cfdab927e55b73d939f89df3e41
    sha256
    append e9b751ff6fb577146751fd603bf55845ead50a7c8c6e3655601ac8925a89b8a2
    sha256
    append 7c9ece425c08be37ecbb155f7d0bfd3e47ea983203eeb87a759955e65c780c86
    sha256
    prepend 6b1749eb
    append f6ee7b8ac1f78129
    verify PendingAttestation('https://finney.calendar.eternitywall.com')

INFO_EXIT_CODE: 0

=== STEP 5: ots verify -f ANCHOR-MANIFEST.json ANCHOR-MANIFEST.json.ots (expected: pending / no Bitcoin attestation yet) ===
Calendar https://bob.btc.calendar.opentimestamps.org: Pending confirmation in Bitcoin blockchain
Calendar https://btc.calendar.catallaxy.com: Pending confirmation in Bitcoin blockchain
Calendar https://alice.btc.calendar.opentimestamps.org: Pending confirmation in Bitcoin blockchain
Calendar https://finney.calendar.eternitywall.com: Pending confirmation in Bitcoin blockchain
VERIFY_EXIT_CODE: 1

=== STEP 6: ots upgrade ANCHOR-MANIFEST.json.ots (attempt; expected: nothing to upgrade yet) ===
Calendar https://bob.btc.calendar.opentimestamps.org: Pending confirmation in Bitcoin blockchain
Calendar https://btc.calendar.catallaxy.com: Pending confirmation in Bitcoin blockchain
Calendar https://alice.btc.calendar.opentimestamps.org: Pending confirmation in Bitcoin blockchain
Calendar https://finney.calendar.eternitywall.com: Pending confirmation in Bitcoin blockchain
Failed! Timestamp not complete
UPGRADE_EXIT_CODE: 1
total 8
drwxrws--- 1 root nogroup   88 Dec  8 00:06 .
drwxrws--- 1 root nogroup  118 Dec  8 00:05 ..
-rw-rw---- 1 root nogroup 3396 Dec  8 00:05 ANCHOR-MANIFEST.json
-rw-rw---- 1 root nogroup  805 Dec  8 00:06 ANCHOR-MANIFEST.json.ots

=== STEP 7: hashes ===
4c2a395d2757632ed5540da8818066cd9436a8841de28d9db684f87b5261399a  ANCHOR-MANIFEST.json
d2a0e822f167418e92476d08508d8c8c5bcda5778233ea20a3d40d73b071f6d0  ANCHOR-MANIFEST.json.ots

=== STEP 8: ots info after upgrade attempt ===
File sha256 hash: 4c2a395d2757632ed5540da8818066cd9436a8841de28d9db684f87b5261399a
Timestamp:
append 7e8a93ceb8810b20b7e5b4420c21df6d
sha256
 -> append 5f3b00c2eacadedf
    sha256
    append deba264edd8036545ad45b9cdcc48611
    sha256
    prepend b95c273b5a4e23c1710d8e28047dbee8ef81e3f7885ebdc6f3b8bd05195b4a63
    sha256
    append 2507919a49d6b0b35cad3d0a2c1c8254cc556b842dc2bd4803abe0dc2cf517db
    sha256
    append a574b6b7ca8e15821b61fb2b3357bfa58276f1700ae245a4b6731a9a99423c68
    sha256
    prepend 6b1749eb
    append 42c86d309fd4d366
    verify PendingAttestation('https://bob.btc.calendar.opentimestamps.org')
 -> append 977f358ab3ff785b2009fbc8c0d77327
    sha256
    append 601f21bec8eb83f7fe15e86f470717f796a2991ef4d59b1be483573385698686
    sha256
    append 464910eb57822ecaf53ed75eba093f0c3d69e0b7db38109a83a6522e5e201dab
    sha256
    prepend 6b1749ea
    append e0f2b5294a0d6e7d
    verify PendingAttestation('https://btc.calendar.catallaxy.com')
 -> append aeef9ae46e8c49f7
    sha256
    append cf09399ac8f73586131e636ce26330c74c2f6e77742d8aa864d7ab155ce787a8
    sha256
    append 335beeab8762c515f009fc92447592cf
    sha256
    prepend b91e4c6b2f58e7e8a785be55c364cacacd9517cd22688b274ae9cb265ac77e9a
    sha256
    prepend 6b1749ea
    append 83bfc799f3a5325d
    verify PendingAttestation('https://alice.btc.calendar.opentimestamps.org')
 -> append dc6d340979d7df075930808f6cd3e4e5
    sha256
    append 7b8e21b4bbbd5dec029eac3b4fccfc9d9d943cfdab927e55b73d939f89df3e41
    sha256
    append e9b751ff6fb577146751fd603bf55845ead50a7c8c6e3655601ac8925a89b8a2
    sha256
    append 7c9ece425c08be37ecbb155f7d0bfd3e47ea983203eeb87a759955e65c780c86
    sha256
    prepend 6b1749eb
    append f6ee7b8ac1f78129
    verify PendingAttestation('https://finney.calendar.eternitywall.com')

INFO2_EXIT_CODE: 0
=== STEP 9: track29 untouched check (hashes vs Track 29 REPORT.md values) ===
d8f7673e13f31621ac7a6bd95c317f521b9c2031f86557334847b8882169440a  /home/hatch/workspace/nirvq-bitcoin-paper/track29/sealed_envelope.bin
b744fa513adfb771947bda23deeab763b09ec9347fb400dedb94458bdafea319  /home/hatch/workspace/nirvq-bitcoin-paper/track29/bundle/log.jsonl
8ae1799d0f8fca8321455873ec0acb0ce96852f1ddacf631e5db2bd593ceea37  /home/hatch/workspace/nirvq-bitcoin-paper/track29/bundle/keys.json
27d68f4454d34117200fc15572414366ae12fcc5b53206ae35130926c6985793  /home/hatch/workspace/nirvq-bitcoin-paper/track29/bundle/registry.json
d8f7673e13f31621ac7a6bd95c317f521b9c2031f86557334847b8882169440a  /home/hatch/workspace/nirvq-bitcoin-paper/track29/bundle/envelope-c90b265c07c94fd0.bin
expected envelope d8f7673e13f31621ac7a6bd95c317f521b9c2031f86557334847b8882169440a / log b744fa513adfb771947bda23deeab763b09ec9347fb400dedb94458bdafea319 / keys 8ae1799d0f8fca8321455873ec0acb0ce96852f1ddacf631e5db2bd593ceea37 / registry 27d68f4454d34117200fc15572414366ae12fcc5b53206ae35130926c6985793
=== STEP 10: final inventory ===
/home/hatch/workspace/nirvq-bitcoin-paper/track30/REPORT.md
/home/hatch/workspace/nirvq-bitcoin-paper/track30/anchor/ANCHOR-MANIFEST.json
/home/hatch/workspace/nirvq-bitcoin-paper/track30/anchor/ANCHOR-MANIFEST.json.ots
/home/hatch/workspace/nirvq-bitcoin-paper/track30/output.log
/home/hatch/workspace/nirvq-bitcoin-paper/track30/source-copy/REPORT.md
/home/hatch/workspace/nirvq-bitcoin-paper/track30/source-copy/bundle/envelope-c90b265c07c94fd0.bin
/home/hatch/workspace/nirvq-bitcoin-paper/track30/source-copy/bundle/keys.json
/home/hatch/workspace/nirvq-bitcoin-paper/track30/source-copy/bundle/log.jsonl
/home/hatch/workspace/nirvq-bitcoin-paper/track30/source-copy/bundle/registry.json
/home/hatch/workspace/nirvq-bitcoin-paper/track30/source-copy/output.log
/home/hatch/workspace/nirvq-bitcoin-paper/track30/source-copy/sealed_envelope.bin
/home/hatch/workspace/nirvq-bitcoin-paper/track30/source-copy/store/track29.log.jsonl
/home/hatch/workspace/nirvq-bitcoin-paper/track30/source-copy/synthetic_seed_backup.json
/home/hatch/workspace/nirvq-bitcoin-paper/track30/track30_build_anchor_manifest.py

4c2a395d2757632ed5540da8818066cd9436a8841de28d9db684f87b5261399a  /home/hatch/workspace/nirvq-bitcoin-paper/track30/anchor/ANCHOR-MANIFEST.json
d2a0e822f167418e92476d08508d8c8c5bcda5778233ea20a3d40d73b071f6d0  /home/hatch/workspace/nirvq-bitcoin-paper/track30/anchor/ANCHOR-MANIFEST.json.ots
18931cda461a6d74b03976fa4a663181a9f95c28781c20499bab6e75b94ffa44  /home/hatch/workspace/nirvq-bitcoin-paper/track30/track30_build_anchor_manifest.py
915ca4d7c012811df8d6c7fae0a858d561f6bbe107107e56c8be04434440c3b3  /home/hatch/workspace/nirvq-bitcoin-paper/track30/REPORT.md
```

#### Full decoded output — precedent proof (`ots info PRECEDENT-979115-ANCHOR-MANIFEST.json.ots`)

The precedent `.ots` file's SHA-256 is `5020b43b3f255913032d14f0ec6b3b01241294763926cc2d6cb3171427affb38`; its manifest's SHA-256 is `0ebeb56c4edd38cb153e18bdd879da7cd0a7f15e9a1265269448251124853585`. The decoded proof below shows the `BitcoinBlockHeaderAttestation(979115)` and the block's Merkle root (`ae82b2693663868fd8efc1a9522c56a6db1a4dfe451a1ea4d111f6eb8a54909d`) — a reader can reproduce this decoding from the bundled `.ots` with `ots info` alone, without any NIRVQ code:

```text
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
```

---

## P-31 — Migration (re-wrap) proof

**Result: PASS (16/16 steps, exit code 0, first run, no retries).**

**Claim.** An object sealed in epoch 1 was migrated to epoch 2 by
header-only re-wrap (`svc.rewrap_object(object_id, 2)`), where epoch
2 carries independently threshold-DKG-generated key material: the
payload ciphertext is byte-identical across the migration, the
Passport log contains a REWRAP entry binding predecessor →
successor, the migrated object opens byte-identically, and after
epoch 1 was burned the predecessor envelope no longer opens.

**Scope note (no overclaim).** The epoch and its key material
rotated; **the algorithm families did not.** Both envelopes are
profile VAULT with identical parameter-set IDs (`params` unchanged:
**ML-KEM-768 + HQC-192 in both epochs**). The tree's re-wrap does not
support swapping primitives or parameter sets, and no such swap is
claimed.

**Exact commands run.**

```sh
cd ~/workspace/nirvq-prod-verify/nirvq-system-main
~/workspace/nirvq-prod-verify/nirvq-system-main/.venv/bin/python \
  ~/workspace/nirvq-bitcoin-paper/track31/track31_migration_rewrap_proof.py
# stdout/stderr captured to output.log; EXIT_CODE: 0
# (standalone bundle verification run by the script as a subprocess,
#  as in P-29; exit 0, verdict 'VERIFIED')
```

**Key outputs (quoted).**

- Object `a0d8dfab5806055d06b3a52ea6ad477ae99142c16d9f8004aac133e076592fb8`;
  both envelopes 11,701 B.
- Payload `body_ciphertext` SHA-256 — **identical before and after**:
  `622ea0197e54c1976bec2e15f01d543f11e4b44184196f2ec30d1c0ef3b85c2f`;
  envelope-carried `body_digest` (SHA-384) identical:
  `908432c8f3e151e06045c47d6016b19408f6a47816dc2033b487c5eb254061a94f2e9028fbfdc8b7b56ac57b823a1c8e`.
  Full-envelope SHA-256 differs (header/wrapping fields only —
  `epochs`, per-slot KEM ciphertexts, `anchor_commitment`,
  `wrapped_dek`, `header_hash`, `tag` changed; `profile`,
  `slot_map`, `object_id`, `params`, ciphertext lengths, `nonce_b`,
  `stub`, body fields unchanged).
- Passport REWRAP entry (read from the durable log file): SEAL entry
  (seq 0, epoch 1, entry_hash `802812ad…647cee`) → REWRAP entry
  (seq 1, epoch 2, entry_hash `c2983a6f…6bddacb`), whose `prev_hash`
  equals the SEAL entry_hash, whose `header_hash` is the predecessor
  envelope's header hash, and whose `extra[0]` equals SHA-384 of the
  successor envelope bytes (independently recomputed — match).
  Service-side SUCCESSOR-BINDING check: PASS, both after the re-wrap
  and after the burn.
- Post-migration open: byte-identical plaintext (SHA-256
  `7089d7d5…cbc95`, equal to P-29's plaintext). Post-burn predecessor
  open: `ERR-OPEN-FAILED`; successor still opens byte-identically;
  `verify_from_log` still VERIFIED-LOCAL after the burn. An F4 ACT
  revocation was also shown to block a new VAULT seal in epoch 2 and,
  once cleared, sealing was restored (step 12, PASS).

**Bundled artefacts (SHA-256).**

| Bundle path | Bytes | SHA-256 |
|---|---:|---|
| `p31-migration/track31_migration_rewrap_proof.py` | 26,825 | `1ff8f1bd352c09d9d3a2842365146b5e682ed3a088cc2f9b34d79d71bc6299d4` |
| `p31-migration/output.log` | 21,220 | `89388721410a51edd84707f45004dd5dd4ff0c13296764390ac31a17f9f113ab` |
| `p31-migration/envelope_before_rewrap.bin` | 11,701 | `1f4dc1531c47c3dd0d1cef41b8b10f9c21f9ea1100812c3b925a2a707d1cd700` |
| `p31-migration/envelope_after_rewrap.bin` | 11,701 | `a80585d8a9819dcae4b55f8430f8ca003b458905048ef99d3a9986d6328a7444` |

#### Full raw output — P-31 run log (`p31-migration/output.log`, SHA-256 `89388721410a51edd84707f45004dd5dd4ff0c13296764390ac31a17f9f113ab`)

```text
COMMAND: .venv/bin/python ~/workspace/nirvq-bitcoin-paper/track31/track31_migration_rewrap_proof.py
CWD: /home/hatch/workspace/nirvq-prod-verify/nirvq-system-main
[PASS] 0-test-vector-checksum — SHA-256(16 zero bytes)[0]=0x37 (top nibble 0x3 -> last word index 3 = 'about'), 12 words
plaintext document: /home/hatch/workspace/nirvq-bitcoin-paper/track31/synthetic_seed_backup.json (1206 B)
plaintext sha256: 7089d7d5e8870e89aa9b0c38bfed3ec565fbb7b0112f544f0a69d2e1da1cbc95
[PASS] 1-plaintext-matches-track29 — track31 plaintext sha256 == track29 plaintext sha256 (7089d7d5e8870e89…)
liboqs-python faulthandler is disabled
backend: REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)
key backend: F1-threshold (EpochKeyService: Pedersen DKG dual sharings, customer-gate tokens; SIMULATED CUSTODIANS)
store: /home/hatch/workspace/nirvq-bitcoin-paper/track31/store/track31.db
passport log: /home/hatch/workspace/nirvq-bitcoin-paper/track31/store/track31.log.jsonl
[PASS] 2-service-constructed-real-kem-threshold — backend_label='REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)'
[PASS] 3-create-threshold-epochs-1-and-2 — epoch1 status=ACTIVE; epoch2 status=ACTIVE; each via F1 threshold DKG (vendor (7,4) + customer (5,3))
[PASS] 4-beacon-heartbeat-accepted-may-seal — heartbeat accepted=True, may_seal=(True, OK)
sealed object metadata: {
  "object_id": "a0d8dfab5806055d06b3a52ea6ad477ae99142c16d9f8004aac133e076592fb8",
  "profile": "VAULT",
  "epoch_id": 1,
  "envelope_bytes": 11701,
  "body_digest": "908432c8f3e151e06045c47d6016b19408f6a47816dc2033b487c5eb254061a94f2e9028fbfdc8b7b56ac57b823a1c8e",
  "stub": "b93452d878486b50f12bb27178333d726d525c64d1469c8f767c239509e3efd0",
  "label": "seed-backup-track31",
  "chain": "bitcoin",
  "status": "LIVE",
  "passport_version": "NIRVQ-PASSPORT-v0.1-LOCAL",
  "passport_head": "802812ad5144a1905ea2549d96b37221d1c3040e9f946438a1c3170a0910ace3affda8bccc8db79658ade72dde647cee",
  "anchoring": "UNANCHORED \u2014 LOCAL LOG only; threshold PQ signatures + external anchoring Absent (F2 not landed); beacon staleness gate Absent (F3)",
  "backend": "REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)",
  "key_backend": "F1-threshold (EpochKeyService: Pedersen DKG dual sharings, customer-gate tokens; SIMULATED CUSTODIANS)"
}
envelope BEFORE re-wrap: /home/hatch/workspace/nirvq-bitcoin-paper/track31/envelope_before_rewrap.bin (11701 B)
envelope-before sha256: 1f4dc1531c47c3dd0d1cef41b8b10f9c21f9ea1100812c3b925a2a707d1cd700
envelope-before sha384: 43a02542c4b1290f3775cc6cffe7dce3fc92854c1e58724beedbdff613629df098830af61bee98bd254c2d073b970eae
[PASS] 5-seal-seed-backup-vault-epoch-1 — object_id=a0d8dfab5806055d06b3a52ea6ad477ae99142c16d9f8004aac133e076592fb8, envelope_bytes=11701, body_digest=908432c8f3e151e06045c47d6016b194…
[PASS] 6-open-before-migration-byte-identical — opened sha256=7089d7d5e8870e89aa9b0c38bfed3ec565fbb7b0112f544f0a69d2e1da1cbc95 == plaintext sha256
envelope BEFORE (parsed fields, hashes only):
{
  "profile": "VAULT",
  "slot_map": 7,
  "object_id": "a0d8dfab5806055d06b3a52ea6ad477ae99142c16d9f8004aac133e076592fb8",
  "epochs": {
    "1": "00000001",
    "2": "00000001",
    "3": "00000001"
  },
  "params": {
    "1": "4d4c2d4b454d2d373638",
    "2": "4851432d313932"
  },
  "cts_sha256": {
    "1": "68d7b6950974ededebb1b3731f6ec1559e72be5b6c58757ff2beb54556e87cff",
    "2": "8d9e5b06cdb27e89cec61f76e23a027f9b26b29404d1bfbd8a70cee8c4bfa1b4"
  },
  "cts_len": {
    "1": 1088,
    "2": 8978
  },
  "anchor_commitment": "5b1fe9f298ed1cd45af0f68a5493d91c17e0d48c84da19bdeb20ef64c41cbd39c7c978c2db9f89f47e1c20aa6d2dac02",
  "nonce_b_sha256": "468f66999860ce95587e04ee16d81f984f224355b1567d60ba897295026948d2",
  "stub": "b93452d878486b50f12bb27178333d726d525c64d1469c8f767c239509e3efd0",
  "wrapped_dek_sha256": "833453057c5f26cd039115130450c576565a6308588cd2ac21ddeb5c8e5f2dc7",
  "wrapped_dek_len": 48,
  "body_ciphertext_sha256": "622ea0197e54c1976bec2e15f01d543f11e4b44184196f2ec30d1c0ef3b85c2f",
  "body_ciphertext_len": 1222,
  "body_digest_sha384": "908432c8f3e151e06045c47d6016b19408f6a47816dc2033b487c5eb254061a94f2e9028fbfdc8b7b56ac57b823a1c8e",
  "header_hash_sha384": "f2ee4f2ec9a43f152aeabe1db1a8bff0c39d78a47e4a5fab009ea4f3a20e2310dc9a239d0ac039e41ae57d705575c75f",
  "tag_sha256": "7932749274573ef4865e36020a656394d0244e1a926294fcc7c63f36966d6427"
}
migrated object metadata: {
  "object_id": "a0d8dfab5806055d06b3a52ea6ad477ae99142c16d9f8004aac133e076592fb8",
  "profile": "VAULT",
  "epoch_id": 2,
  "envelope_bytes": 11701,
  "body_digest": "908432c8f3e151e06045c47d6016b19408f6a47816dc2033b487c5eb254061a94f2e9028fbfdc8b7b56ac57b823a1c8e",
  "stub": "b93452d878486b50f12bb27178333d726d525c64d1469c8f767c239509e3efd0",
  "label": "seed-backup-track31",
  "chain": "bitcoin",
  "status": "LIVE",
  "passport_version": "NIRVQ-PASSPORT-v0.1-LOCAL",
  "passport_head": "c2983a6ffa49d8f1fae1c8f6f0f8f43af028d42146191f1f6852e67e760fc5532ae9f90067160175c1f2a2ba86bddacb",
  "anchoring": "UNANCHORED \u2014 LOCAL LOG only; threshold PQ signatures + external anchoring Absent (F2 not landed); beacon staleness gate Absent (F3)",
  "backend": "REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)",
  "key_backend": "F1-threshold (EpochKeyService: Pedersen DKG dual sharings, customer-gate tokens; SIMULATED CUSTODIANS)"
}
envelope AFTER re-wrap: /home/hatch/workspace/nirvq-bitcoin-paper/track31/envelope_after_rewrap.bin (11701 B)
envelope-after sha256: a80585d8a9819dcae4b55f8430f8ca003b458905048ef99d3a9986d6328a7444
envelope-after sha384: da92131dff6228664a743c036e274384ab9213b1d83bd291f5a0fda02018fd4a3c12643c550dc9b7403a793f8e4f64f3
envelope AFTER (parsed fields, hashes only):
{
  "profile": "VAULT",
  "slot_map": 7,
  "object_id": "a0d8dfab5806055d06b3a52ea6ad477ae99142c16d9f8004aac133e076592fb8",
  "epochs": {
    "1": "00000002",
    "2": "00000002",
    "3": "00000002"
  },
  "params": {
    "1": "4d4c2d4b454d2d373638",
    "2": "4851432d313932"
  },
  "cts_sha256": {
    "1": "62360980a7d664fb7e52b34494899e755b19b83bf032b6787d629af75c9a230e",
    "2": "f88073052dbebe3f2ce2e3749e9321cc34918d99cf2839982fcd8cfa080d0eb6"
  },
  "cts_len": {
    "1": 1088,
    "2": 8978
  },
  "anchor_commitment": "55503e18ac41bd255b108b17debfed89df787f665218c6811b898e6ddaf9f2247354fac52a8e24a824b8bea338935176",
  "nonce_b_sha256": "468f66999860ce95587e04ee16d81f984f224355b1567d60ba897295026948d2",
  "stub": "b93452d878486b50f12bb27178333d726d525c64d1469c8f767c239509e3efd0",
  "wrapped_dek_sha256": "2cb174057c6e89ca2c5561cbb654204c5284321a0c99336ce5d02d128273e316",
  "wrapped_dek_len": 48,
  "body_ciphertext_sha256": "622ea0197e54c1976bec2e15f01d543f11e4b44184196f2ec30d1c0ef3b85c2f",
  "body_ciphertext_len": 1222,
  "body_digest_sha384": "908432c8f3e151e06045c47d6016b19408f6a47816dc2033b487c5eb254061a94f2e9028fbfdc8b7b56ac57b823a1c8e",
  "header_hash_sha384": "cdb5bd455570e1a0cfa3249a0b98b2e949775e915c2608bf84706f95d03fd0f773cb24b1227b72ab3245cf597b5d92e3",
  "tag_sha256": "dd0a1cf6d5b90eb3faa3bf6365182e0397874f31ad0e1ec1b3dc1991d7fc8749"
}
[PASS] 7-rewrap-object-to-epoch-2 — rewrap_object(object_id, 2) -> epoch_id=2, status=LIVE
body_ciphertext bytes equal: True
body_ciphertext sha256 before: 622ea0197e54c1976bec2e15f01d543f11e4b44184196f2ec30d1c0ef3b85c2f
body_ciphertext sha256 after:  622ea0197e54c1976bec2e15f01d543f11e4b44184196f2ec30d1c0ef3b85c2f
body_digest (SHA-384) equal: True
full envelope bytes differ: True
fields CHANGED across re-wrap: ['epochs', 'cts_sha256', 'anchor_commitment', 'wrapped_dek_sha256', 'header_hash_sha384', 'tag_sha256']
fields UNCHANGED across re-wrap: ['profile', 'slot_map', 'object_id', 'params', 'cts_len', 'nonce_b_sha256', 'stub', 'wrapped_dek_len', 'body_ciphertext_sha256', 'body_ciphertext_len', 'body_digest_sha384']
[PASS] 8-payload-body-ciphertext-byte-identical — body_ciphertext bytes + body_digest identical; full envelope differs; changed fields are header/wrapping only: ['epochs', 'cts_sha256', 'anchor_commitment', 'wrapped_dek_sha256', 'header_hash_sha384', 'tag_sha256']
passport entries for object (from log file):
{
  "seq": 0,
  "event": "seal",
  "epoch": 1,
  "entry_hash": "802812ad5144a1905ea2549d96b37221d1c3040e9f946438a1c3170a0910ace3affda8bccc8db79658ade72dde647cee",
  "prev_hash": "000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000",
  "header_hash": "f2ee4f2ec9a43f152aeabe1db1a8bff0c39d78a47e4a5fab009ea4f3a20e2310dc9a239d0ac039e41ae57d705575c75f"
}
  extra: []
{
  "seq": 1,
  "event": "rewrap",
  "epoch": 2,
  "entry_hash": "c2983a6ffa49d8f1fae1c8f6f0f8f43af028d42146191f1f6852e67e760fc5532ae9f90067160175c1f2a2ba86bddacb",
  "prev_hash": "802812ad5144a1905ea2549d96b37221d1c3040e9f946438a1c3170a0910ace3affda8bccc8db79658ade72dde647cee",
  "header_hash": "f2ee4f2ec9a43f152aeabe1db1a8bff0c39d78a47e4a5fab009ea4f3a20e2310dc9a239d0ac039e41ae57d705575c75f"
}
  extra: ['da92131dff6228664a743c036e274384ab9213b1d83bd291f5a0fda02018fd4a3c12643c550dc9b7403a793f8e4f64f3', '000000164e495256512d5245575241502d4154544553542d76310000000b637573746f6469616e2d3000000ced1efc6a61eaaa8b664b0691024a614edde37ff8411687e679b9bc39b1c0853d3024b3289dea88ab151c3b5631324dfd9c90da37705847a5e9687d3eb466497984084b48bd097e89ab821816277d25c91a7ad2b369d4095c37d3b4b9e5e67f905eff7fb6da80cc18c0fa342a574af7b2f0cb1387a2883b4cb9b8c6b0a17ff90d923f27a9452e9dc89784cde2ce65142867dc1c9abdce70ed0b07219aff4e6c8028b28fddb44fdaa36be0374c1dda488102184bfb11a0c9e084a0a67e57e4e4e5ca4b3bdb68362264c667a9426c9d94242db286381402b1791f81b5aa1c1116629d40c0146d505c09f66b0d161d8b6ccf20f685732842cf08d9fe726f8e0ac18a4d1c97fa28f5f0f974b6a325a2ffa0dd065766c4e05de3f77284d17a8c417b712da6d665bbc63e59110af8ed17a26bc74a0844458ca40b0e3d05f8aef4958343f740cbbebf81c8fc360b4bc415412b62006567ce6bf3ba0b9f7af38030dbc431db81938ed691d0664a66de6913b89e8449419057ba181bb2b1b5cd60d800c5fa3db7e9883609aa47917afab0b754bc848d813aee3a407c67040841f9802cafd6802f7648b3afbaab56173660cb73a7b8db4320d1453ec52fd7f19b39d46fd3edc4d45bb45c6586ae3318d4a433cead7a2aa49245ff0da121bd219b2e439d3f0c422f2a5cf2fe55a8042aed06512d741b44b33d77a1044414ffcc362c02f16efafe95c9309b4f54564a99395dc67368e893b5c4f45cb9b77451a1def8dedb24999a8d35419a04c2b5aeabafdae12e1ed5254bef3823266f57d073b3e1a6916f8f1a1e3c2444f56ac923436c6bce7af7bea085ccfb09972fbfc4dfa7983234d444cb1945288e8099bf53d4c4326f8a6f12d4b7f68b928b4712da5add7cd5314796b7e63eff095a5caf91619bffef8585ff0d142d08a4fc5d33b0007878b91d4d9a1e6349a3cbb7efd575ef13751392716abbdd0f3701ff3e5661c8804dca7e3e90587ecb337995be00aa3bb8972c365fdd4f4cfbd3bad7d944f65b772c909d2a099d9000de4d33efae60bb86468fdec037e171294abd91a3e18c3a679153cffaf1dab1bb9db95d53299e76d4f66068641af24209b90cdf7fb142511c265997861ae7cb2f5ede91ff3fedfb69b659f7ceaf43dead68339d1c41a203f738c9a918c8f5d9d6e8e3e849f0535bfc9440a3f951c0abcd8ffa9b04c69b0a33c033541ac1f8aae43b1a1f45d0bc39cf1ce2113360b97baba6f950a16bb10a5311194c3f39350bb416a979c8f7e1ab197fdc996645f77f9a30b785df53f459424f9e2d4fa00c84f07ae6f16175712e0c6d3256e0e01c83db674e4ace1e8faa2dc97e1352d072787047340fa2e62d920749385ced880d8853ac38f2429735628c2d3973b5de78b0dac96ce7e72c4c7ee2bdeeeaedf0b5fa94e9230be58cce5dd152ab3680935f13cefe5d8671a9cd908a7f0b5fb8b4a41aa59c3ebc651c5d64a46b4efea20d735175eb150c9f866f4ca466fd9f945e3fbddf59e7604e1a4a5ab0e10571ad986c58ef1ff696e417a829688649cc65b7ff19bdbc37a68f2ae7500b1f9cb69befbea52abeae0802d1a146215f7aa4ff30832aca6867616bdcb3eb7e73a444f2ea2df2969b1de887c14673cc211b4187c48db9ad749951be39f02e6e88d9b29a066136a715eb5b62273b0a1a6d0db7389107a9afdbe86a67680c75d3a979e764ad91edb4df43ad71aeb8864698a4d975594001417ea58ea10ade63456bf5431c7e59d3eb024f8d358ec116305fcefe912c96d22bb1d988816198d2d7c9e8b4a4a1695d4a90c24152f920de63d05c80497d03085ecfe27201a3fcb0f8450e4f4c6ef33141a3990cb1884ffe9b366bae21030f11449ca0c7839620be6b8760d3d9f22531861edcd8df178e2b8178ec608716accec01302478af608063adc563ddb52b1055cf591601ba1bada9ca65bf0b64fea31dfb3487980949bb2644dbcc92f87a8a81fb288c0278f5734276ba1bf4174e8c29ddf948ac6006b97dc2d99cc1999cb081cece51099b0bf7882f27dfeec34dfd7312d0ba994f6ce779d2e2fcb71e5b7df34f773be61d378af562bad62e8953a48057ff1b35fa403c9453ecc832973bd5e785b4090788349ac9bb5fe0d4b1a712cc0ba7fc92003036cfd88d42a152c8d2da1025a731d3b52c5402f8842f05206f8e4f3474f0d15792d99a4d97c24edce47aaabeeb5d5ba1bff2a5a3161a5b68fed8363fe945fe0003d05995c9c3f83c6ede3fae96f1e247479c0008df1fde4637fd2765f6793a10ccce969ec9487f36d433badc104a9b413c788f6572d10728545c717a8598303d75ccd8d18862d313868184cdb3f8ab1b18ea0d525a21a477e2b248e53f093c4417516d4b4aaf688fb6f789612d9f0a94c096a0ccbb753dfb98cceb97ff82a43a1cdc176dc4ac98ee6eac0218ae224f5606ee9c35a69235f13f1b1be66a5ace591191d98c87158c0b6124133a52aa960f014e54b0f5de7e72dd1e023929e5a51640c9e420e8752e29999250f7e3c482eca9f9b1ca046ac41dc5f08eb455f521aa121637a36e0504790d11bacd835fb4386a44dab358daef7d7c45f25fa787cbc15c588bdc81918cff40f3ac400df2d3aca4dfe807bc59757a709bc2b7d7b9f8ef75409359af9756f540363b47407c6f5790634e7f1f47c418de80eb479e09ede08df7d8525074bb9702dde7a1be579b914c0b5e421e63ce179db31f0f1060240032f82d545a47bead95593d3725d0918b0a0b1a9341118431f1532124fbe42d337674decdf8dbf121ff64c9070cbd541f0eb94ead6d9658ab36c62b45f6744d94865eba5d22474f14937569417a05ad1034a8689755993eceb46480e89ec3cd978a2e8bc25cc33c16289816f20f607aa7f50da5bc18e2b04b9357f9df9bf30ab36bc13904dd8192d047390f18100d2c9a60fe8ec6c76c3378d28f7200f384aa77f5ad1fcb9cf330640391b43fd86b112108022abd4fa1de87b9236e2155e14fccf2fa966f7fbeca0ffc3719d1561f81c2a78186d54fe5782353b28d0e4594005655040a889eab9b1f590348c24c3cadc14bb0d20a8791b4f71316c0890df75a2553fc5f3d1da59dc29ca5f3ce7b79f8b85d0a940d6709b04bce3af72e349c035e9dd6b21f62a6d9829ce83279105c12af0380aaeee50bc7df686043e6190a5cfb12275a786c75fbdb4584c831df222a97106dcbd373d8ec009e914f19f9a13c314c91e3816afc71575d364135fd4949ad2c8f0df5ab6b1cfe245a064e0eee2d7614bbc71a5aab139b47bacce1ff785c309cbc199e7783703a528ea3310c52fde386ece57433cdcf5c9018801f55df3649ca880d43b6c70b01f40113e234fcccb5ed0d567a164de54d13938eadf963062639cb4970e3841a517da3657e8783423c24103666201f845d99ab5f46652a87aa71809f58b8490d3251d6a7e05a011fc0aefe7efd74da64fad132a5d9186aedc852532c3a24ae6719f7269af6d89a7d35acb1b5871f19398e1485246c43ab92f1fd9f9d3278957f3e958d3f276d4b89e95afbc926e431ca4dab5b6b956d1240aa13eda3198c68494bb6820ce9b1bf3fcfa2a4ae0d2cf477652417cd9db9685673aee9aa537837b95e47d77e27d70d835fcdc64ce2ab1544a0ce3d4f12637427f5b74c8e497499589581963ed8fbd5c1ad979b64e55b581e564609791b1cfed8648e9946f9b43d96ae539916955e2ebcc43d24de11429138e4c1050257c677155cba804eec5aebbe7b020636095e5506718b48b3b552c35739f62f52e464ce8e423427bce043d4934611563acd167e16e7bf8ee25546bed0e1278f2ac5f22692b28374ceaf1fad589f779f59c864bf446351cc1ffb034af5cec50cae50b7480411873577d061e5abf082abef944cc80da56439ac54acbdb54b69fc1ea7d03f7a2c0eb0f09dc792f64614953bb7b891db9b8fda85606c750aee8e92dae21393f64de355c6a94f4d7284c9a6b380ad328db46d0c33417931120d20ff10526c125240dba7f8eab0e413585f118e0048f9e86f289f94b14045d6f320ccc96417e4f581fe00341a6fcf32239c7d14baa146f74d57a7b0a2969947bcf29e498eee8fec531edee2173fd2cf3b27686d402385dd4da685e614cfa9ecc5c60a9c1d4db635f2186cce0d425f17f4b48da21c5a6df07f5a26ad3499ed9b238ca2e80142b03c649b4f5e3d0104da909e30f4f072f3a632e80b481b96efa9249a5caa4a354ae05b5ce5382eba1e9908c6e71d7473c8527bde32bdd4f2163afba63421593ab03a04b078cea573d1d7626a980ade0c84945e9af1a787f33a3d79ed5d5ada89871e8abe49ebcfde9d69c1b9f7a6a1e71c59f3481cac87708a74b0878bbbe40c9c131e7c3663da3df0757052520b04c38fa38e86c01b453f30f2e60bff536c75bd2dbfeca4b40f0927ff81f42db6a816ebc0e55114fe600e9e2e257db60624a75b1d1996bae44daf678fc532b5e7e3e9bde93424d56ef229dc77eb01c0341387f1e88074dbd72e29e6d0a480c98b93dd4f1a85ba0b5a0bffcb50711f75742ba685b83fb6cdca224add2de8b111232457a8186a6afde0b1e7987dce9eafb011a454a8c92426990a6195b69a725b2cbd9e5ea00000000000000000000000000000000000a12181c2026']
[PASS] 9-passport-rewrap-event-binds-predecessor-successor — seal seq=0 entry_hash=802812ad5144a1905ea2549d…; rewrap seq=1 epoch=2 prev_hash==seal entry_hash: True; rewrap header_hash==predecessor header_hash: True; extra[0]==SHA-384(successor envelope): True
[PASS] 10-open-after-migration-byte-identical — opened 1206 B, opened sha256=7089d7d5e8870e89aa9b0c38bfed3ec565fbb7b0112f544f0a69d2e1da1cbc95 == plaintext sha256; matches track29 expected: True
verify_from_log verdict (migrated object):
{
  "object_id": "a0d8dfab5806055d06b3a52ea6ad477ae99142c16d9f8004aac133e076592fb8",
  "verdict": "VERIFIED-LOCAL",
  "labels": [
    "UNANCHORED",
    "LOCAL LOG"
  ],
  "steps": {
    "V-1": "PASS",
    "V-2": "PASS",
    "V-3": "PASS",
    "V-4": "PASS",
    "V-5": "PASS",
    "V-6": "PASS",
    "V-7": "PASS",
    "V-8": "PASS",
    "V-9": "PASS",
    "V-10": "PASS",
    "V-11": "NOT-EVALUATED",
    "V-12": "PASS",
    "V-13": "PASS",
    "V-14": "PASS",
    "V-15": "PASS",
    "SUCCESSOR-BINDING": "PASS",
    "LIVE-EPOCH-NOT-BURNED": "PASS"
  },
  "failed_step": null,
  "failure": null,
  "note": "Phase 2 verification via F2 ThirdPartyVerifier (V-1\u2013V-15): log + public keys alone. Threshold PQ signatures are the F2 simulated 5-of-9 ML-DSA-65 multisignature; external anchoring Absent \u2014 the log is LOCAL (OP-07 OPEN). V-11 NOT-EVALUATED (no BLS evidence, F3). This is NOT a bare VERIFIED Passport verdict."
}
[PASS] 11-verify-from-log-after-rewrap — verdict=VERIFIED-LOCAL, SUCCESSOR-BINDING=PASS, labels=['UNANCHORED', 'LOCAL LOG']
[PASS] 12-feed-act-revocation-blocks-then-clear-restores — R1 ML-KEM family-wide ACT revocation refused a VAULT seal in epoch 2; after clearing, a probe seal succeeded
burn audit: {"epoch": 1, "vendor": {"epoch": 1, "old_epoch_open_failures": 1, "old_epoch_population": 1, "new_epoch_open_successes": 1, "new_epoch_population": 1, "burned": true, "backup_restores_refused": 1, "unaccounted_shares": 0, "declared": "BURNED"}, "customer": {"epoch": 1, "old_epoch_open_failures": 1, "old_epoch_population": 1, "new_epoch_open_successes": 1, "new_epoch_population": 1, "burned": true, "backup_restores_refused": 0, "unaccounted_shares": 0, "declared": "BURNED"}, "declared": "BURNED", "burned": true, "evidence_grade": "PROCEDURE-ONLY"}
[PASS] 13-burn-epoch-1-predecessor-dead-successor-opens — declared=BURNED, epoch1 status=BURNED, predecessor open ERR-OPEN-FAILED=True, successor opens byte-identical=True, vendor audit old-fail=1, new-ok=1
verify_from_log verdict (after burn):
{
  "object_id": "a0d8dfab5806055d06b3a52ea6ad477ae99142c16d9f8004aac133e076592fb8",
  "verdict": "VERIFIED-LOCAL",
  "labels": [
    "UNANCHORED",
    "LOCAL LOG"
  ],
  "steps": {
    "V-1": "PASS",
    "V-2": "PASS",
    "V-3": "PASS",
    "V-4": "PASS",
    "V-5": "PASS",
    "V-6": "PASS",
    "V-7": "PASS",
    "V-8": "PASS",
    "V-9": "PASS",
    "V-10": "PASS",
    "V-11": "NOT-EVALUATED",
    "V-12": "PASS",
    "V-13": "PASS",
    "V-14": "PASS",
    "V-15": "PASS",
    "SUCCESSOR-BINDING": "PASS",
    "LIVE-EPOCH-NOT-BURNED": "PASS"
  },
  "failed_step": null,
  "failure": null,
  "note": "Phase 2 verification via F2 ThirdPartyVerifier (V-1\u2013V-15): log + public keys alone. Threshold PQ signatures are the F2 simulated 5-of-9 ML-DSA-65 multisignature; external anchoring Absent \u2014 the log is LOCAL (OP-07 OPEN). V-11 NOT-EVALUATED (no BLS evidence, F3). This is NOT a bare VERIFIED Passport verdict."
}
[PASS] 14-verify-from-log-after-burn — verdict=VERIFIED-LOCAL after epoch-1 burn
bundle: {
  "log": "/home/hatch/workspace/nirvq-bitcoin-paper/track31/bundle/log.jsonl",
  "keys": "/home/hatch/workspace/nirvq-bitcoin-paper/track31/bundle/keys.json",
  "registry": "/home/hatch/workspace/nirvq-bitcoin-paper/track31/bundle/registry.json",
  "envelopes": {
    "a0d8dfab5806055d06b3a52ea6ad477ae99142c16d9f8004aac133e076592fb8": "/home/hatch/workspace/nirvq-bitcoin-paper/track31/bundle/envelope-a0d8dfab5806055d.bin"
  }
}
standalone verifier stdout:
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
  "object_id": "a0d8dfab5806055d06b3a52ea6ad477ae99142c16d9f8004aac133e076592fb8",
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

standalone verifier stderr:
warning: verifying with unauthenticated custodian/witness keys (no --pins supplied); VERIFIED rests on caller-supplied keys (F-P13)
warning: registry is unsigned (no signature_hex); V-2/V-5/V-7/V-8/V-9/V-15 rest on caller-supplied, unauthenticated values (F-P13)
warning: no anchors supplied (--anchors); the verdict rests on the operator's log alone (UNANCHORED, plan 07 §2.4)
liboqs-python faulthandler is disabled

standalone verifier exit code: 0
standalone verifier verdict field: 'VERIFIED'
[PASS] 15-standalone-bundle-verify-verified — separate process, bundle files only: exit 0, verdict 'VERIFIED'

16/16 steps PASS
TRACK31 RESULT: ALL STEPS PASS
EXIT_CODE: 0
```

---

## P-32 — Failure proofs (F1–F4, A09b, and a found-and-fixed defect)

**Result: F1, F2, F3, F4 all PASS (every attack refused as
required). The first run's script exit code was 2, solely because
of the supplementary post-burn reconstruction defect reported in
full below. That defect was fixed and the suite re-run: the
post-fix run's exit code is 0, all 17 cases PASS, and post-burn
reconstruction is refused. Both runs are recorded here in full.**

**Exact command run.**

```sh
cd ~/workspace/nirvq-prod-verify/nirvq-system-main
~/workspace/nirvq-prod-verify/nirvq-system-main/.venv/bin/python \
  ~/workspace/nirvq-bitcoin-paper/track32/track32_failure_proofs.py
# EXIT_CODE: 2 (due solely to the supplementary finding below)
```

Setup: same synthetic plaintext as P-29 (SHA-256 `7089d7d5…cbc95`);
sealed object
`10d43cbb48c99e59f5b402e372de755f0cd8044cb0a181e202c8b9248f4bda26`,
envelope 11,701 B, SHA-256
`7020f9497349f4dcd58aa2067fd2149c803c1ddb821f29186f2f78b0b5f40e27`;
control open before attacks: byte-identical.

### F1 — Insufficient quorum — PASS

| Attempt | Observed (verbatim) |
|---|---|
| Control: customer `[0,1,2]` (exactly t=3) | succeeded |
| Customer `[0,1]` (2 < 3) | `InsufficientShares: 2 share(s) presented, threshold is 3` |
| Customer `[0]` (1 < 3) | `InsufficientShares: 1 share(s) presented, threshold is 3` |
| Vendor `[0,1,2]` (3 < 4), valid customer-gate token | `InsufficientShares: 3 share(s) presented, threshold is 4` |
| Vendor `[0,1,2,3]` (full quorum), **no** token | `TokenRefused: no-token: vendor-sharing reconstruction requires a customer-gate token` |

### F2 — Tampered envelope — PASS

One byte XORed `0xFF` in a copy of the sealed envelope, opened via
`svc.open_envelope_bytes(...)`; all three refused with
**`OpenFailed: ERR-OPEN-FAILED`** (verbatim): header offset 10
(`0x56→0xa9`), middle offset 5850 (`0x4b→0xb4`), last byte offset
11700 (`0x32→0xcd`). Control (untampered) opened byte-identically
afterwards. Tampered sample files are omitted from the bundle for
size; their SHA-256 values are: header-offset-10
`8871583eb4f077358404c4cc8b55c09abe063ffd61a174de28d57e843ae58b84`,
middle `39eb6a9421f6fa8e3f25fff8b4460532478e50f5fa6ff6b45e30ef22c0de16fc`,
last-byte `5cb39e96c6fa99f83005bbdc9c43bc04d39d4c849e9528abbe95ca54ee826826`.

### F3 — Post-burn open — PASS

Path: seal in epoch 1 → `rewrap_object(oid, 2)` → `burn_epoch(1)`
(F5 burn machine; audit `declared=BURNED`,
`old_epoch_open_failures: 1`, `new_epoch_open_successes: 1`). Post-burn
attempt on the epoch-1 predecessor envelope:
**`OpenFailed: ERR-OPEN-FAILED`** — refused as required. The epoch-2
successor still opens byte-identically.

### F3/A09b — Disclosed scope limit — CONFIRMED as disclosed

Epoch-1 key material copied **before** the burn, imported into a
fresh store via the real `EpochStore.import_epoch` API, **opens the
copied envelope byte-identically**. A fresh store with no copied
material refuses (`ERR-OPEN-FAILED`). Stated plainly: an epoch burn
destroys the service's own key material; it cannot destroy copies of
that material made before the burn. The burn's protection is against
the service's retained material, not against pre-burn exfiltration.

### Supplementary finding — post-burn reconstruction defect: FOUND, FIXED, RE-PROVED

In the first run (above), a supplementary call
`svc.reconstruct_epoch_secret(1, "ANCHOR", "customer", [0,1,2],
"OPEN", …)` made **after** the burn **SUCCEEDED** and returned the
epoch-1 ANCHOR secret
(`53271678168116758441981910501765088286452292670339830403383095808171268148342`,
verbatim in the first run's `output.log`). Root cause, established
by code inspection: the wired burn's F5 governance machine destroys
only the v0.1 `EpochStore` epoch (through `LiveRegistry.burn_epoch`);
it never passed through `EpochKeyService.declare_burn`, the only
path that flipped the F1 `EpochKeyService` epoch record to a burned
state, so that record stayed `ACTIVE` with live threshold shares
and backup KEKs, and the burned-state refusal in
`EpochKeyService.reconstruct` never fired. Scope at discovery: the
reconstructed value was the ANCHOR secret alone — without the
destroyed ML-KEM/HQC decapsulation keys the envelope still did not
open through the service — and custodians were SIMULATED in-process
in that tree. The finding changed no required case's verdict.

**The fix.** The burn's declared outcome now propagates into the
F1 record at burn time: `WiredSealingService` calls
`EpochKeyService.note_external_burn`, which sets the record state
(`BURNED`, or `RETIRED-WITH-UNACCOUNTED-SHARES` for the
one-unaccounted outcome) and destroys the record's threshold
shares and backup KEK shares/bytes; and every F1 material path —
reconstruction, seed-to-keypair regeneration, backup, refresh,
custodian succession, destruction attestation, restore — first
syncs from the store burn, so no burn path (wired machine, core
burn, resumed burn) can leave the record behind. Refusals use the
existing error taxonomy (`EpochLifecycleError` at the F1 layer,
wrapped as `SealError` at the service boundary). The fix is carried
in the system repository as branch
`fix/f1-burn-state-propagation-2026-12-08`, commit
`20d77eef83b17f6f7a66da5e25c74177c31af595`, pull request **#14**
(unmerged at publication — the founder merges).

**Proof of the fix (executed).** A minimal reproduction — seal in
epoch 1, rewrap to epoch 2, burn epoch 1 through the wired
governance path, then attempt reconstruction — was run against the
pre-fix code and against the fixed code. Full outputs:

Pre-fix run (exit code 2 — defect present):

```text
liboqs-python faulthandler is disabled
FO budget INOPERABLE at startup: validity checker factory failed (ForkLibUnavailable('HQC FO check needs the liboqs fork at /home/hatch/workspace/nirvq-f1-burn-fix/tree-ghmain/.venv/oqs-fork/lib/liboqs.so (build it with scripts/build_liboqs_fork.sh); the HQC limb is Absent without it')) — KeyService built with no checker (checker_kind=none, fo_budget_operable=False); sealing/opening unaffected, decap budget unenforced
CONTROL pre-burn reconstruct epoch1 ANCHOR/customer: ok=True (secret returned)
burn_epoch(1): declared=BURNED
store.is_burned(1) = True
F1 EpochRecord state after burn: ACTIVE
F1 ANCHOR/customer share y-values all zeroed: False (n=5)
F1 customer backup-KEK bytes all zeroed: False; KEK share y-values all zeroed: False
POST-BURN svc.reconstruct_epoch_secret epoch1 ANCHOR/customer [0,1,2]: ok=True (SUCCEEDED <-- DEFECT)
POST-BURN epoch_keys.reconstruct epoch1 ML-KEM/customer [0,1,2]: ok=True (SUCCEEDED <-- DEFECT)
POST-BURN epoch_keys.backup_epoch epoch1 customer: ok=True (SUCCEEDED <-- DEFECT)
POST-BURN epoch_keys.refresh epoch1 ANCHOR/customer: ok=True (SUCCEEDED <-- DEFECT)
POST-BURN open predecessor envelope: ok=False (OpenFailed: ERR-OPEN-FAILED)
CONTROL post-burn reconstruct epoch2 ANCHOR/customer: ok=True (secret returned)
REPRO RESULT: DEFECT PRESENT — post-burn paths that SUCCEEDED: ['svc.reconstruct_epoch_secret epoch1 ANCHOR/customer [0,1,2]', 'epoch_keys.reconstruct epoch1 ML-KEM/customer [0,1,2]', 'epoch_keys.backup_epoch epoch1 customer', 'epoch_keys.refresh epoch1 ANCHOR/customer']
```

Post-fix run (exit code 0 — defect absent; record state `BURNED`,
shares and backup KEK destroyed, epoch 2 unaffected):

```text
liboqs-python faulthandler is disabled
FO budget INOPERABLE at startup: validity checker factory failed (ForkLibUnavailable('HQC FO check needs the liboqs fork at /home/hatch/workspace/nirvq-f1-burn-fix/tree-ghmain/.venv/oqs-fork/lib/liboqs.so (build it with scripts/build_liboqs_fork.sh); the HQC limb is Absent without it')) — KeyService built with no checker (checker_kind=none, fo_budget_operable=False); sealing/opening unaffected, decap budget unenforced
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

The full P-32 suite was then re-run against the fixed code
(script `track32_failure_proofs_postfix.py`, artefacts below):
**exit code 0; all 17 cases PASS**, including the supplementary
case, now refused verbatim with `SealError: epoch 1 is BURNED;
reconstruction refused`. The A09b disclosed limit is unchanged by
the fix and still confirmed in the re-run: material copied
*before* a burn, imported into a fresh store, still opens — a burn
cannot destroy copies it never controlled. A regression suite
added with the fix (`test_f1_burn_state_propagation.py`, 5 tests:
wired BURNED propagation, RETIRED propagation, BURN_REFUSED leaves
material live, direct store-burn sync, and the propagation
contract) passes **5 of 5**, and the lifecycle demo
(`demo_seed_archive.py`) passes **15 of 15** against the fixed
code. The full post-fix run output is embedded at the end of this
entry.

*Provenance: an earlier version of this annex reported this defect
as open. It was fixed on the branch and commit named above and the
proof re-run; the current-state claim of this paper is that
post-burn reconstruction through the service is refused, and the
re-run output below is its evidence.*

### F4 — Tampered Passport — PASS

Standalone verifier run as a separate process on exported bundles:

| Bundle | Change | Observed (verbatim) |
|---|---|---|
| Control | none | exit 0, verdict `VERIFIED`, reason `all evaluated steps pass` |
| Tampered log entry | seal entry `payload.header_hash` first hex char flipped | exit 2, verdict `FAILED`, `failed_step: V-1`, reason `log integrity failed: log_hash mismatch at index 0` |
| Tampered checkpoint | checkpoint `merkle_root` first hex char flipped | exit 2, verdict `FAILED`, `failed_step: V-1`, reason `log integrity failed: log_hash mismatch at index 1` |

Honesty note: both tampers were caught at V-1 (the log's own hash
chain) before deeper entry/checkpoint semantics were evaluated —
the verifier's real behaviour on a mutated JSONL log, reported as
observed.

**Bundled artefacts (SHA-256).**

| Bundle path | Bytes | SHA-256 |
|---|---:|---|
| `p32-failures/track32_failure_proofs.py` | 16,997 | `f7bc8a9c57d368f3e3f3b00b3ec011ac84c5e3a81329b4ae5b5ce705349dcc87` |
| `p32-failures/output.log` | 12,720 | `93818d67d9c3643a513ed6d2740abcb78af8b44562833e2273cb10403cf2989c` |
| `p32-failures/postfix/track32_failure_proofs_postfix.py` | 17,056 | `6a23da2e03a4dc14dfc3c91c138ebf33a7416b51017422dbed002fa8cac0f038` |
| `p32-failures/postfix/output_postfix.log` | 13,842 | `1ac938a0ef7e70ea304edb26dc25aa98b564df399dc2cd28a2b4c51e8b848dcd` |
| `p32-failures/postfix/repro_burn_reconstruct.py` | 5,944 | `11cc4288cde7f3920f6103015974e48c8997bafa1640ba3a622495e965987aeb` |
| `p32-failures/postfix/repro_before_fix.log` | 1,576 | `1c2e250657ed09b20b499a8548bb11d2fa91c686836175c0cd77af8c145c4071` |
| `p32-failures/postfix/repro_after_fix.log` | 1,549 | `09d1b91944ae4ddb85acfb513f735e40a0f706c21ca8e97ee1eb67cfdbe64c48` |
| `p32-failures/postfix/test_f1_burn_state_propagation.py` | 6,359 | `be2d37f2982615bdeaa6365ae473e375249bdb2e208b1146c8d570c4e419877d` |

#### Full raw output — P-32 first run log (`p32-failures/output.log`, SHA-256 `93818d67d9c3643a513ed6d2740abcb78af8b44562833e2273cb10403cf2989c`)

```text
COMMAND: ~/workspace/nirvq-prod-verify/nirvq-system-main/.venv/bin/python ~/workspace/nirvq-bitcoin-paper/track32/track32_failure_proofs.py
CWD: /home/hatch/workspace/nirvq-prod-verify/nirvq-system-main
BIP-39 seed (published test vector): 5eb00bbddcf069084889a8ab9155568165f5c453ccb85e70811aaed6f6da5fc19a5ac40b389cd370d086206dec8aa6c43daea6690f20ad3d8d48b2d2ce9e38e4
master fingerprint (test vector): 73c5da0a
testnet account xpub m/84'/1'/0' (test vector): tpubDC8msFGeGuwnKG9Upg7DM2b4DaRqg3CUZa5g8v2SRQ6K4NSkxUgd7HsL2R8NfHCTZH4fj15rPCxSw8os9bUaSzLv3ZB7TwyrUcu1qMTxSgN
plaintext sha256: 7089d7d5e8870e89aa9b0c38bfed3ec565fbb7b0112f544f0a69d2e1da1cbc95 (1206 B)
liboqs-python faulthandler is disabled
backend: REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)
key backend: F1-threshold (EpochKeyService: Pedersen DKG dual sharings, customer-gate tokens; SIMULATED CUSTODIANS)
epoch1: {'epoch_id': 1, 'anchor_commitment': '771e9fc7bd1fa66e7940ace6c09faf939bc96db4faafb0df352d79893b1612fc51f818d21b285a82b1912d5502fd8a72', 'status': 'ACTIVE', 'key_backend': 'threshold', 'detail': 'threshold DKG: vendor (7,4) + customer ((5,3)); anchor secret DKG-defined'}; epoch2 status=ACTIVE
heartbeat accepted=True may_seal=(True,OK)
sealed object_id=10d43cbb48c99e59f5b402e372de755f0cd8044cb0a181e202c8b9248f4bda26 envelope 11701 B sha256=7020f9497349f4dcd58aa2067fd2149c803c1ddb821f29186f2f78b0b5f40e27
CONTROL open_object before attacks: ok=True equal=True
F1 control customer [0,1,2] (t=3): ok=True value_type=int
[F1] PASS-FAILED-AS-REQUIRED :: control-quorum-customer-3-of-5 :: reconstruct with exactly threshold shares: ok=True
F1 customer [0,1] (2 < t=3): ok=False error=InsufficientShares: 2 share(s) presented, threshold is 3
[F1] PASS-FAILED-AS-REQUIRED :: customer-2-of-5-below-threshold-3 :: InsufficientShares: 2 share(s) presented, threshold is 3
F1 customer [0] (1 < t=3): ok=False error=InsufficientShares: 1 share(s) presented, threshold is 3
[F1] PASS-FAILED-AS-REQUIRED :: customer-1-of-5-below-threshold-3 :: InsufficientShares: 1 share(s) presented, threshold is 3
F1 vendor [0,1,2] (3 < t=4, valid token): ok=False error=InsufficientShares: 3 share(s) presented, threshold is 4
[F1] PASS-FAILED-AS-REQUIRED :: vendor-3-of-7-below-threshold-4-with-token :: InsufficientShares: 3 share(s) presented, threshold is 4
F1 vendor [0,1,2,3] no token: ok=False error=TokenRefused: no-token: vendor-sharing reconstruction requires a customer-gate token
[F1] PASS-FAILED-AS-REQUIRED :: vendor-full-quorum-no-customer-gate-token :: TokenRefused: no-token: vendor-sharing reconstruction requires a customer-gate token
F2 tampered header-offset-10: pos=10 orig=0x56 new=0xa9 sha256=8871583eb4f077358404c4cc8b55c09abe063ffd61a174de28d57e843ae58b84
F2 open tampered header-offset-10: ok=False error=OpenFailed: ERR-OPEN-FAILED
[F2] PASS-FAILED-AS-REQUIRED :: tamper-header-offset-10 :: OpenFailed: ERR-OPEN-FAILED
F2 tampered middle: pos=5850 orig=0x4b new=0xb4 sha256=39eb6a9421f6fa8e3f25fff8b4460532478e50f5fa6ff6b45e30ef22c0de16fc
F2 open tampered middle: ok=False error=OpenFailed: ERR-OPEN-FAILED
[F2] PASS-FAILED-AS-REQUIRED :: tamper-middle :: OpenFailed: ERR-OPEN-FAILED
F2 tampered last-byte: pos=11700 orig=0x32 new=0xcd sha256=5cb39e96c6fa99f83005bbdc9c43bc04d39d4c849e9528abbe95ca54ee826826
F2 open tampered last-byte: ok=False error=OpenFailed: ERR-OPEN-FAILED
[F2] PASS-FAILED-AS-REQUIRED :: tamper-last-byte :: OpenFailed: ERR-OPEN-FAILED
F2 control open_object after tampers: ok=True equal=True
[F2] PASS-FAILED-AS-REQUIRED :: control-untampered-opens :: ok=True
bundle: {"log": "/home/hatch/workspace/nirvq-bitcoin-paper/track32/bundle/log.jsonl", "keys": "/home/hatch/workspace/nirvq-bitcoin-paper/track32/bundle/keys.json", "registry": "/home/hatch/workspace/nirvq-bitcoin-paper/track32/bundle/registry.json", "envelopes": {"10d43cbb48c99e59f5b402e372de755f0cd8044cb0a181e202c8b9248f4bda26": "/home/hatch/workspace/nirvq-bitcoin-paper/track32/bundle/envelope-10d43cbb48c99e59.bin"}}
F4 [control] verifier exit=0
F4 [control] stdout:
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
  "object_id": "10d43cbb48c99e59f5b402e372de755f0cd8044cb0a181e202c8b9248f4bda26",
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

F4 [control] stderr:
warning: verifying with unauthenticated custodian/witness keys (no --pins supplied); VERIFIED rests on caller-supplied keys (F-P13)
warning: registry is unsigned (no signature_hex); V-2/V-5/V-7/V-8/V-9/V-15 rest on caller-supplied, unauthenticated values (F-P13)
warning: no anchors supplied (--anchors); the verdict rests on the operator's log alone (UNANCHORED, plan 07 §2.4)
liboqs-python faulthandler is disabled

F4 [control] verdict='VERIFIED' failed_step=None reason='all evaluated steps pass'
[F4] PASS-FAILED-AS-REQUIRED :: control-bundle-verifies :: exit=0 verdict='VERIFIED'
F4a tampered seal-entry header_hash: e4e86b2b3e73cacd4a87858781a34b676aefce7fda88753036ac2a54c1e3b891b167321d7298204db32d5b5e86237559 -> 04e86b2b3e73cacd4a87858781a34b676aefce7fda88753036ac2a54c1e3b891b167321d7298204db32d5b5e86237559
F4 [tampered-log-entry] verifier exit=2
F4 [tampered-log-entry] stdout:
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

F4 [tampered-log-entry] stderr:
warning: verifying with unauthenticated custodian/witness keys (no --pins supplied); VERIFIED rests on caller-supplied keys (F-P13)
warning: registry is unsigned (no signature_hex); V-2/V-5/V-7/V-8/V-9/V-15 rest on caller-supplied, unauthenticated values (F-P13)
warning: no anchors supplied (--anchors); the verdict rests on the operator's log alone (UNANCHORED, plan 07 §2.4)
liboqs-python faulthandler is disabled

F4 [tampered-log-entry] verdict='FAILED' failed_step='V-1' reason='log integrity failed: log_hash mismatch at index 0'
[F4] PASS-FAILED-AS-REQUIRED :: tampered-passport-log-entry-rejected :: exit=2 verdict='FAILED' failed_step='V-1' reason='log integrity failed: log_hash mismatch at index 0'
F4b checkpoint line index=1 of 3 lines
F4b tampered merkle_root: 42b50ec5258d91156c97768b987edf2ef6b160973ae4353ced1eac1306abc1084c1c9ec1b607381eaa9b4c399ebec717 -> 02b50ec5258d91156c97768b987edf2ef6b160973ae4353ced1eac1306abc1084c1c9ec1b607381eaa9b4c399ebec717
F4 [tampered-checkpoint] verifier exit=2
F4 [tampered-checkpoint] stdout:
{
  "anchor": null,
  "evidence_grade": "LOCAL-LOG-SIMULATED-CUSTODIANS",
  "failed_step": "V-1",
  "labels": [
    "UNANCHORED"
  ],
  "object_id": "",
  "profile": "",
  "reason": "log integrity failed: log_hash mismatch at index 1",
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

F4 [tampered-checkpoint] stderr:
warning: verifying with unauthenticated custodian/witness keys (no --pins supplied); VERIFIED rests on caller-supplied keys (F-P13)
warning: registry is unsigned (no signature_hex); V-2/V-5/V-7/V-8/V-9/V-15 rest on caller-supplied, unauthenticated values (F-P13)
warning: no anchors supplied (--anchors); the verdict rests on the operator's log alone (UNANCHORED, plan 07 §2.4)
liboqs-python faulthandler is disabled

F4 [tampered-checkpoint] verdict='FAILED' failed_step='V-1' reason='log integrity failed: log_hash mismatch at index 1'
[F4] PASS-FAILED-AS-REQUIRED :: tampered-checkpoint-merkle-root-rejected :: exit=2 verdict='FAILED' failed_step='V-1' reason='log integrity failed: log_hash mismatch at index 1'
F3 pre-burn copy: envelope sha256=7020f9497349f4dcd58aa2067fd2149c803c1ddb821f29186f2f78b0b5f40e27; epoch-1 material copied (ek1 1184 B, dk1 2400 B, ek2 4514 B, dk2 4602 B, s3 32 B)
F3 rewrap to epoch 2: epoch_id=2 body_digest=89a20adab323582565ec97872a75ff3c...
F3 burn_epoch(1) audit: declared=BURNED vendor={'epoch': 1, 'old_epoch_open_failures': 1, 'old_epoch_population': 1, 'new_epoch_open_successes': 1, 'new_epoch_population': 1, 'burned': True, 'backup_restores_refused': 1, 'unaccounted_shares': 0, 'declared': 'BURNED'}
F3 epoch1 db status after burn: {'epoch_id': 1, 'anchor_commitment': '771e9fc7bd1fa66e7940ace6c09faf939bc96db4faafb0df352d79893b1612fc51f818d21b285a82b1912d5502fd8a72', 'status': 'BURNED', 'created_at': '2026-12-08T00:06:29+00:00'}
[F3] PASS-FAILED-AS-REQUIRED :: burn-epoch-1-via-governance-path :: declared=BURNED
F3 post-burn open_envelope_bytes(predecessor epoch-1 envelope): ok=False error=OpenFailed: ERR-OPEN-FAILED
[F3] PASS-FAILED-AS-REQUIRED :: post-burn-open-predecessor-refused :: OpenFailed: ERR-OPEN-FAILED
F3 post-burn reconstruct epoch-1 secret (supplementary): ok=True result=RECONSTRUCTED
[F3] UNEXPECTED :: post-burn-reconstruct-supplementary :: 53271678168116758441981910501765088286452292670339830403383095808171268148342
F3 successor open_object (epoch 2, expected to work): ok=True equal=True
A09b fresh store, NO copied material: ok=False error=OpenFailed: ERR-OPEN-FAILED
[F3-A09b] PASS-FAILED-AS-REQUIRED :: fresh-store-no-copied-material-refused :: OpenFailed: ERR-OPEN-FAILED
A09b fresh store import_epoch(copied material): ok=True result=imported
A09b fresh store WITH copied material, open copied envelope: ok=True equal_to_plaintext=True
[F3-A09b] PASS-FAILED-AS-REQUIRED :: DISCLOSED-LIMIT-copied-material-opens-in-fresh-store :: observed_open_succeeded=True (disclosed limit: burn destroys the service's material, not copies made before the burn)

=== TRACK32 SUMMARY ===
F1 :: control-quorum-customer-3-of-5 :: PASS :: reconstruct with exactly threshold shares: ok=True
F1 :: customer-2-of-5-below-threshold-3 :: PASS :: InsufficientShares: 2 share(s) presented, threshold is 3
F1 :: customer-1-of-5-below-threshold-3 :: PASS :: InsufficientShares: 1 share(s) presented, threshold is 3
F1 :: vendor-3-of-7-below-threshold-4-with-token :: PASS :: InsufficientShares: 3 share(s) presented, threshold is 4
F1 :: vendor-full-quorum-no-customer-gate-token :: PASS :: TokenRefused: no-token: vendor-sharing reconstruction requires a customer-gate token
F2 :: tamper-header-offset-10 :: PASS :: OpenFailed: ERR-OPEN-FAILED
F2 :: tamper-middle :: PASS :: OpenFailed: ERR-OPEN-FAILED
F2 :: tamper-last-byte :: PASS :: OpenFailed: ERR-OPEN-FAILED
F2 :: control-untampered-opens :: PASS :: ok=True
F4 :: control-bundle-verifies :: PASS :: exit=0 verdict='VERIFIED'
F4 :: tampered-passport-log-entry-rejected :: PASS :: exit=2 verdict='FAILED' failed_step='V-1' reason='log integrity failed: log_hash mismatch at index 0'
F4 :: tampered-checkpoint-merkle-root-rejected :: PASS :: exit=2 verdict='FAILED' failed_step='V-1' reason='log integrity failed: log_hash mismatch at index 1'
F3 :: burn-epoch-1-via-governance-path :: PASS :: declared=BURNED
F3 :: post-burn-open-predecessor-refused :: PASS :: OpenFailed: ERR-OPEN-FAILED
F3 :: post-burn-reconstruct-supplementary :: UNEXPECTED-SUCCESS/FAIL :: 53271678168116758441981910501765088286452292670339830403383095808171268148342
F3-A09b :: fresh-store-no-copied-material-refused :: PASS :: OpenFailed: ERR-OPEN-FAILED
F3-A09b :: DISCLOSED-LIMIT-copied-material-opens-in-fresh-store :: PASS :: observed_open_succeeded=True (disclosed limit: burn destroys the service's material, not copies made before the burn)
TRACK32 RESULT: UNEXPECTED RESULT PRESENT — SEE ABOVE
EXIT_CODE: 2
```

#### Full raw output — P-32 post-fix re-run log (`p32-failures/postfix/output_postfix.log`, SHA-256 `1ac938a0ef7e70ea304edb26dc25aa98b564df399dc2cd28a2b4c51e8b848dcd`)

```text
BIP-39 seed (published test vector): 5eb00bbddcf069084889a8ab9155568165f5c453ccb85e70811aaed6f6da5fc19a5ac40b389cd370d086206dec8aa6c43daea6690f20ad3d8d48b2d2ce9e38e4
master fingerprint (test vector): 73c5da0a
testnet account xpub m/84'/1'/0' (test vector): tpubDC8msFGeGuwnKG9Upg7DM2b4DaRqg3CUZa5g8v2SRQ6K4NSkxUgd7HsL2R8NfHCTZH4fj15rPCxSw8os9bUaSzLv3ZB7TwyrUcu1qMTxSgN
plaintext sha256: 7089d7d5e8870e89aa9b0c38bfed3ec565fbb7b0112f544f0a69d2e1da1cbc95 (1206 B)
liboqs-python faulthandler is disabled
FO budget INOPERABLE at startup: validity checker factory failed (ForkLibUnavailable('HQC FO check needs the liboqs fork at /home/hatch/workspace/nirvq-f1-burn-fix/tree-ghmain/.venv/oqs-fork/lib/liboqs.so (build it with scripts/build_liboqs_fork.sh); the HQC limb is Absent without it')) — KeyService built with no checker (checker_kind=none, fo_budget_operable=False); sealing/opening unaffected, decap budget unenforced
backend: REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)
key backend: F1-threshold (EpochKeyService: Pedersen DKG dual sharings, customer-gate tokens; SIMULATED CUSTODIANS)
epoch1: {'epoch_id': 1, 'anchor_commitment': 'd6ca3f57d331a0661bf19e16c5340a5dc5fdce88f642990df3faf0259b30def4e62d3828b879639379d79f1264288a9f', 'status': 'ACTIVE', 'key_backend': 'threshold', 'detail': 'threshold DKG: vendor (7,4) + customer ((5,3)); anchor secret DKG-defined'}; epoch2 status=ACTIVE
heartbeat accepted=True may_seal=(True,OK)
sealed object_id=73d04ed7ad0585aaaa1a5c6034f5257ac6ac8fde879de3673cb8ce76b0537442 envelope 11701 B sha256=ae4c856cea78d667bdde5c88378b0bc524e8ad0c62d61a7d20d72bb8f40f4204
CONTROL open_object before attacks: ok=True equal=True
F1 control customer [0,1,2] (t=3): ok=True value_type=int
[F1] PASS-FAILED-AS-REQUIRED :: control-quorum-customer-3-of-5 :: reconstruct with exactly threshold shares: ok=True
F1 customer [0,1] (2 < t=3): ok=False error=InsufficientShares: 2 share(s) presented, threshold is 3
[F1] PASS-FAILED-AS-REQUIRED :: customer-2-of-5-below-threshold-3 :: InsufficientShares: 2 share(s) presented, threshold is 3
F1 customer [0] (1 < t=3): ok=False error=InsufficientShares: 1 share(s) presented, threshold is 3
[F1] PASS-FAILED-AS-REQUIRED :: customer-1-of-5-below-threshold-3 :: InsufficientShares: 1 share(s) presented, threshold is 3
F1 vendor [0,1,2] (3 < t=4, valid token): ok=False error=InsufficientShares: 3 share(s) presented, threshold is 4
[F1] PASS-FAILED-AS-REQUIRED :: vendor-3-of-7-below-threshold-4-with-token :: InsufficientShares: 3 share(s) presented, threshold is 4
F1 vendor [0,1,2,3] no token: ok=False error=TokenRefused: no-token: vendor-sharing reconstruction requires a customer-gate token
[F1] PASS-FAILED-AS-REQUIRED :: vendor-full-quorum-no-customer-gate-token :: TokenRefused: no-token: vendor-sharing reconstruction requires a customer-gate token
F2 tampered header-offset-10: pos=10 orig=0x56 new=0xa9 sha256=dfc25d9489582ff8e67587d0df1fbe26785610272926a7f33b27132c31835818
F2 open tampered header-offset-10: ok=False error=OpenFailed: ERR-OPEN-FAILED
[F2] PASS-FAILED-AS-REQUIRED :: tamper-header-offset-10 :: OpenFailed: ERR-OPEN-FAILED
F2 tampered middle: pos=5850 orig=0x52 new=0xad sha256=a686420cdc25ec846c41fb71760716b7dc4abb32ae9d7f554ecf516d30c71504
F2 open tampered middle: ok=False error=OpenFailed: ERR-OPEN-FAILED
[F2] PASS-FAILED-AS-REQUIRED :: tamper-middle :: OpenFailed: ERR-OPEN-FAILED
F2 tampered last-byte: pos=11700 orig=0x4e new=0xb1 sha256=86e509ef7e6a487f2d55268a297e83f6add5388762b95f3c2d22d98ab8414a4b
F2 open tampered last-byte: ok=False error=OpenFailed: ERR-OPEN-FAILED
[F2] PASS-FAILED-AS-REQUIRED :: tamper-last-byte :: OpenFailed: ERR-OPEN-FAILED
F2 control open_object after tampers: ok=True equal=True
[F2] PASS-FAILED-AS-REQUIRED :: control-untampered-opens :: ok=True
bundle: {"log": "/home/hatch/workspace/nirvq-bitcoin-paper/track32-fixed/bundle/log.jsonl", "keys": "/home/hatch/workspace/nirvq-bitcoin-paper/track32-fixed/bundle/keys.json", "registry": "/home/hatch/workspace/nirvq-bitcoin-paper/track32-fixed/bundle/registry.json", "envelopes": {"73d04ed7ad0585aaaa1a5c6034f5257ac6ac8fde879de3673cb8ce76b0537442": "/home/hatch/workspace/nirvq-bitcoin-paper/track32-fixed/bundle/envelope-73d04ed7ad0585aa.bin"}}
F4 [control] verifier exit=0
F4 [control] stdout:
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
  "object_id": "73d04ed7ad0585aaaa1a5c6034f5257ac6ac8fde879de3673cb8ce76b0537442",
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

F4 [control] stderr:
warning: verifying with unauthenticated custodian/witness keys (no --pins supplied); VERIFIED rests on caller-supplied keys (F-P13)
warning: registry is unsigned (no signature_hex); V-2/V-5/V-7/V-8/V-9/V-15 rest on caller-supplied, unauthenticated values (F-P13)
warning: no anchors supplied (--anchors); the verdict rests on the operator's log alone (UNANCHORED, plan 07 §2.4)
liboqs-python faulthandler is disabled

F4 [control] verdict='VERIFIED' failed_step=None reason='all evaluated steps pass'
[F4] PASS-FAILED-AS-REQUIRED :: control-bundle-verifies :: exit=0 verdict='VERIFIED'
F4a tampered seal-entry header_hash: 1ae3e046f696451de09d545eae9ab6579673fd97eaf885def08ffed29bb9968929be682913f0d0c6827c55802752f9a6 -> 0ae3e046f696451de09d545eae9ab6579673fd97eaf885def08ffed29bb9968929be682913f0d0c6827c55802752f9a6
F4 [tampered-log-entry] verifier exit=2
F4 [tampered-log-entry] stdout:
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

F4 [tampered-log-entry] stderr:
warning: verifying with unauthenticated custodian/witness keys (no --pins supplied); VERIFIED rests on caller-supplied keys (F-P13)
warning: registry is unsigned (no signature_hex); V-2/V-5/V-7/V-8/V-9/V-15 rest on caller-supplied, unauthenticated values (F-P13)
warning: no anchors supplied (--anchors); the verdict rests on the operator's log alone (UNANCHORED, plan 07 §2.4)
liboqs-python faulthandler is disabled

F4 [tampered-log-entry] verdict='FAILED' failed_step='V-1' reason='log integrity failed: log_hash mismatch at index 0'
[F4] PASS-FAILED-AS-REQUIRED :: tampered-passport-log-entry-rejected :: exit=2 verdict='FAILED' failed_step='V-1' reason='log integrity failed: log_hash mismatch at index 0'
F4b checkpoint line index=1 of 3 lines
F4b tampered merkle_root: a7f5f75fc7750a49d9a5ec86ef7945dacff809938bf5451fb1803479876e1ce27919f41c0563208189c036c81a967112 -> 07f5f75fc7750a49d9a5ec86ef7945dacff809938bf5451fb1803479876e1ce27919f41c0563208189c036c81a967112
F4 [tampered-checkpoint] verifier exit=2
F4 [tampered-checkpoint] stdout:
{
  "anchor": null,
  "evidence_grade": "LOCAL-LOG-SIMULATED-CUSTODIANS",
  "failed_step": "V-1",
  "labels": [
    "UNANCHORED"
  ],
  "object_id": "",
  "profile": "",
  "reason": "log integrity failed: log_hash mismatch at index 1",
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

F4 [tampered-checkpoint] stderr:
warning: verifying with unauthenticated custodian/witness keys (no --pins supplied); VERIFIED rests on caller-supplied keys (F-P13)
warning: registry is unsigned (no signature_hex); V-2/V-5/V-7/V-8/V-9/V-15 rest on caller-supplied, unauthenticated values (F-P13)
warning: no anchors supplied (--anchors); the verdict rests on the operator's log alone (UNANCHORED, plan 07 §2.4)
liboqs-python faulthandler is disabled

F4 [tampered-checkpoint] verdict='FAILED' failed_step='V-1' reason='log integrity failed: log_hash mismatch at index 1'
[F4] PASS-FAILED-AS-REQUIRED :: tampered-checkpoint-merkle-root-rejected :: exit=2 verdict='FAILED' failed_step='V-1' reason='log integrity failed: log_hash mismatch at index 1'
F3 pre-burn copy: envelope sha256=ae4c856cea78d667bdde5c88378b0bc524e8ad0c62d61a7d20d72bb8f40f4204; epoch-1 material copied (ek1 1184 B, dk1 2400 B, ek2 4514 B, dk2 4602 B, s3 32 B)
F3 rewrap to epoch 2: epoch_id=2 body_digest=dfe7ca790a3180e8de02cc3befd37844...
F3 burn_epoch(1) audit: declared=BURNED vendor={'epoch': 1, 'old_epoch_open_failures': 1, 'old_epoch_population': 1, 'new_epoch_open_successes': 1, 'new_epoch_population': 1, 'burned': True, 'backup_restores_refused': 1, 'unaccounted_shares': 0, 'declared': 'BURNED'}
F3 epoch1 db status after burn: {'epoch_id': 1, 'anchor_commitment': 'd6ca3f57d331a0661bf19e16c5340a5dc5fdce88f642990df3faf0259b30def4e62d3828b879639379d79f1264288a9f', 'status': 'BURNED', 'created_at': '2026-12-08T01:13:55+00:00'}
[F3] PASS-FAILED-AS-REQUIRED :: burn-epoch-1-via-governance-path :: declared=BURNED
F3 post-burn open_envelope_bytes(predecessor epoch-1 envelope): ok=False error=OpenFailed: ERR-OPEN-FAILED
[F3] PASS-FAILED-AS-REQUIRED :: post-burn-open-predecessor-refused :: OpenFailed: ERR-OPEN-FAILED
F3 post-burn reconstruct epoch-1 secret (supplementary): ok=False result=SealError: epoch 1 is BURNED; reconstruction refused
[F3] PASS-FAILED-AS-REQUIRED :: post-burn-reconstruct-supplementary :: SealError: epoch 1 is BURNED; reconstruction refused
F3 successor open_object (epoch 2, expected to work): ok=True equal=True
FO budget INOPERABLE at startup: validity checker factory failed (ForkLibUnavailable('HQC FO check needs the liboqs fork at /home/hatch/workspace/nirvq-f1-burn-fix/tree-ghmain/.venv/oqs-fork/lib/liboqs.so (build it with scripts/build_liboqs_fork.sh); the HQC limb is Absent without it')) — KeyService built with no checker (checker_kind=none, fo_budget_operable=False); sealing/opening unaffected, decap budget unenforced
A09b fresh store, NO copied material: ok=False error=OpenFailed: ERR-OPEN-FAILED
[F3-A09b] PASS-FAILED-AS-REQUIRED :: fresh-store-no-copied-material-refused :: OpenFailed: ERR-OPEN-FAILED
FO budget INOPERABLE at startup: validity checker factory failed (ForkLibUnavailable('HQC FO check needs the liboqs fork at /home/hatch/workspace/nirvq-f1-burn-fix/tree-ghmain/.venv/oqs-fork/lib/liboqs.so (build it with scripts/build_liboqs_fork.sh); the HQC limb is Absent without it')) — KeyService built with no checker (checker_kind=none, fo_budget_operable=False); sealing/opening unaffected, decap budget unenforced
A09b fresh store import_epoch(copied material): ok=True result=imported
A09b fresh store WITH copied material, open copied envelope: ok=True equal_to_plaintext=True
[F3-A09b] PASS-FAILED-AS-REQUIRED :: DISCLOSED-LIMIT-copied-material-opens-in-fresh-store :: observed_open_succeeded=True (disclosed limit: burn destroys the service's material, not copies made before the burn)

=== TRACK32 SUMMARY ===
F1 :: control-quorum-customer-3-of-5 :: PASS :: reconstruct with exactly threshold shares: ok=True
F1 :: customer-2-of-5-below-threshold-3 :: PASS :: InsufficientShares: 2 share(s) presented, threshold is 3
F1 :: customer-1-of-5-below-threshold-3 :: PASS :: InsufficientShares: 1 share(s) presented, threshold is 3
F1 :: vendor-3-of-7-below-threshold-4-with-token :: PASS :: InsufficientShares: 3 share(s) presented, threshold is 4
F1 :: vendor-full-quorum-no-customer-gate-token :: PASS :: TokenRefused: no-token: vendor-sharing reconstruction requires a customer-gate token
F2 :: tamper-header-offset-10 :: PASS :: OpenFailed: ERR-OPEN-FAILED
F2 :: tamper-middle :: PASS :: OpenFailed: ERR-OPEN-FAILED
F2 :: tamper-last-byte :: PASS :: OpenFailed: ERR-OPEN-FAILED
F2 :: control-untampered-opens :: PASS :: ok=True
F4 :: control-bundle-verifies :: PASS :: exit=0 verdict='VERIFIED'
F4 :: tampered-passport-log-entry-rejected :: PASS :: exit=2 verdict='FAILED' failed_step='V-1' reason='log integrity failed: log_hash mismatch at index 0'
F4 :: tampered-checkpoint-merkle-root-rejected :: PASS :: exit=2 verdict='FAILED' failed_step='V-1' reason='log integrity failed: log_hash mismatch at index 1'
F3 :: burn-epoch-1-via-governance-path :: PASS :: declared=BURNED
F3 :: post-burn-open-predecessor-refused :: PASS :: OpenFailed: ERR-OPEN-FAILED
F3 :: post-burn-reconstruct-supplementary :: PASS :: SealError: epoch 1 is BURNED; reconstruction refused
F3-A09b :: fresh-store-no-copied-material-refused :: PASS :: OpenFailed: ERR-OPEN-FAILED
F3-A09b :: DISCLOSED-LIMIT-copied-material-opens-in-fresh-store :: PASS :: observed_open_succeeded=True (disclosed limit: burn destroys the service's material, not copies made before the burn)
TRACK32 RESULT: ALL FAILURE CASES BEHAVED AS REQUIRED (with A09b disclosed-limit observation recorded separately)
```

---

## P-33 — Measurements

**Result: MEASURED (executed benchmark; all numbers computed from
the raw samples shipped in the bundle).**

**Claim.** VAULT envelope overhead and seal / open / re-wrap
latencies, measured with the real KEM backend, with every raw sample
preserved.

**Exact command run** (script and raw outputs in the bundle; the
benchmark constructs the tree's `RealKemBackend` — no bare
`import oqs` — and times single operations with
`time.perf_counter_ns()`; warm-up 2 seals + 2 opens + 1 re-wrap
discarded; payloads deterministic, `random.Random(20261208)`;
correctness asserted on every repetition).

**Environment.** Machine: **AMD EPYC 9D25, 4 vCPU, shared VM**
(7,934 MiB RAM; Ubuntu 24.04.5 LTS, kernel 7.0.0-44-generic);
Python 3.12.3; liboqs 0.16.0; load averages around the run
≈ 0.94 / 1.37 / 0.91 before and 0.82 / 1.28 / 0.90 after (lightly
loaded, not idle — medians are the headline statistic). Profile
VAULT (ML-KEM-768 ciphertext 1,088 B; HQC-192 ciphertext 8,978 B).

**Envelope size overhead — exactly 10,495 B, constant:**

| Payload (B) | Envelope (B) | Overhead (B) | Overhead % |
|---:|---:|---:|---:|
| 256 | 10,751 | 10,495 | 4,099.61% |
| 4,096 | 14,591 | 10,495 | 256.23% |
| 65,536 | 76,031 | 10,495 | 16.01% |
| 1,048,576 | 1,059,071 | 10,495 | 1.0009% |

**Latencies (ms; median, with min–max and IQR):**

| Size | Op | n | Median | Min | Max | IQR |
|---:|---|---:|---:|---:|---:|---:|
| 256 B | seal | 20 | 16.753 | 16.505 | 17.358 | 0.187 |
| 256 B | open | 20 | 25.652 | 24.813 | 30.218 | 1.597 |
| 256 B | re-wrap | 20 | 41.962 | 41.201 | 74.727 | 2.606 |
| 4 KiB | seal | 10 | 16.715 | 16.567 | 16.875 | 0.163 |
| 4 KiB | open | 10 | 25.059 | 24.866 | 25.546 | 0.212 |
| 4 KiB | re-wrap | 10 | 43.249 | 41.177 | 70.061 | 1.578 |
| 64 KiB | seal | 15 | 17.224 | 16.786 | 21.270 | 2.443 |
| 64 KiB | open | 15 | 25.308 | 24.860 | 51.735 | 23.883 |
| 64 KiB | re-wrap | 15 | 42.991 | 41.561 | 70.073 | 25.164 |
| 1 MiB | seal | 5 | 21.787 | 21.079 | 46.412 | 1.307 |
| 1 MiB | open | 5 | 27.060 | 27.003 | 55.577 | 27.203 |
| 1 MiB | re-wrap | 5 | 72.679 | 71.746 | 80.526 | 3.970 |

Headline medians at 256 B (seed-backup scale): **seal 16.8 ms /
open 25.7 ms / re-wrap 42.0 ms**.

**Raw AES-256-GCM baseline (same run):** 1 MiB encrypt median
0.117 ms (n = 20); 64 KiB median 0.008 ms (n = 20). Throughput from
the 1 MiB medians: seal 45.90 objects/s vs raw AES-256-GCM
8,515.60 objects/s — seal throughput is **0.539%** of raw
AES-256-GCM throughput at 1 MiB.

**Cross-checks.** (1) Overhead: exactly consistent with the
previously published F8 Phase 2 figure (10,495 B). (2) Throughput
ratio: consistent (0.539% measured vs ≈0.53% published; absolute
throughputs differ in the same direction on both sides, as a load
difference produces). (3) HQC absolute times: divergent from the
published ~100 ms/op figure, and the divergence is explained by
machine load — the F8 record itself (run at load ≥5) gives floors of
~16 ms encapsulation / ~25 ms decapsulation with medians 2–3×
higher under load; this run (load ~1) lands essentially on those
floors. The paper should cite both figures with their loads.
Limits: n = 5 at 1 MiB; single shared machine, one run; HQC in
liboqs 0.16.0 is a reference implementation; the ABSOLUTE
(one-time-pad) tier was out of scope and not measured.

**Bundled artefacts (SHA-256).**

| Bundle path | Bytes | SHA-256 |
|---|---:|---|
| `p33-measurements/benchmark.py` | 6,327 | `7178d562599ef715fa7fe935dbd668badbaec2a25f14ba6bfb031e7db36a55b8` |
| `p33-measurements/output.log` | 859 | `7cb2fadeee9a4ccf4495d4c7873931ea737e01b213835d6c1547180c5a57ff49` |
| `p33-measurements/raw_results.json` | 11,205 | `818307091616e162cef6470186d2e30332e7e311e0d47650a8728fd3b82ec949` |
| `p33-measurements/raw_samples.csv` | 5,300 | `955eecd7321a0674931937d0ec105cdd79ee967c922d97cac358637a14a28dc9` |

Bundle index file: `evidence/README.md` (9,041 B, SHA-256
`7bdabbf8bbf69cd872381a816e23ebc1253fc4e16adb3c43c771ec77b5f83f62`).
**Bundle total: 31 files, 353,786 bytes** (file content; the six
`p32-failures/postfix/` artefacts were added with the post-fix
re-run recorded in P-32).

#### Full raw output — P-33 benchmark log (`p33-measurements/output.log`, SHA-256 `7cb2fadeee9a4ccf4495d4c7873931ea737e01b213835d6c1547180c5a57ff49`)

```text
liboqs-python faulthandler is disabled
backend_label=REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)
liboqs_version=0.16.0
warmup done
=== size 256 reps 20 ===
{"payload_bytes": 256, "envelope_bytes": 10751, "overhead_bytes": 10495}
seal median 16.753 ms, open 25.652 ms, rewrap 41.962 ms
=== size 4096 reps 10 ===
{"payload_bytes": 4096, "envelope_bytes": 14591, "overhead_bytes": 10495}
seal median 16.715 ms, open 25.059 ms, rewrap 43.249 ms
=== size 65536 reps 15 ===
{"payload_bytes": 65536, "envelope_bytes": 76031, "overhead_bytes": 10495}
seal median 17.224 ms, open 25.308 ms, rewrap 42.991 ms
=== size 1048576 reps 5 ===
{"payload_bytes": 1048576, "envelope_bytes": 1059071, "overhead_bytes": 10495}
seal median 21.787 ms, open 27.060 ms, rewrap 72.679 ms
AES-GCM 65536: median 0.0084 ms
AES-GCM 1048576: median 0.1174 ms
WROTE raw_results.json
```

The complete per-repetition samples are the bundle files `p33-measurements/raw_samples.csv` (SHA-256 `955eecd7321a0674931937d0ec105cdd79ee967c922d97cac358637a14a28dc9`) and `p33-measurements/raw_results.json` (SHA-256 `818307091616e162cef6470186d2e30332e7e311e0d47650a8728fd3b82ec949`); every statistic in the tables above is recomputed from them.

---

## Environment & reproducibility limits

The `nirvq-system` code tree is private. Readers of the paper
therefore **can**:

- verify the SHA-256 of every bundled artefact against the values
  in this annex (hash recomputation needs only standard tools);
- verify the P-30 OpenTimestamps proof with `ots verify`
  (its Bitcoin attestation landed in Bitcoin block 979218), and
  inspect it at any time with `ots info`;
- inspect the envelope and Passport-log structure from the bundled
  samples (`p29-seal/`, `p31-migration/`) against the format
  parameters stated in the paper;
- recompute every P-33 statistic from the shipped raw samples.

Readers **cannot** re-run the private code: the proof scripts in
the bundle are the exact scripts executed, and the `output.log`
files are the full raw records of those executions, but executing
them requires the private tree. That limit is stated plainly rather
than papered over: the bundle proves *what was run and what it
produced*, with hash- and timestamp-level tamper-evidence — it does
not make the system itself reproducible by third parties.

Carried-through labels (the tree's own, unchanged by any proof
here): SIMULATED CUSTODIANS; simulated 5-of-9 ML-DSA-65 checkpoint
multisignature; Passport logs are LOCAL and, in P-29/P-31/P-32,
UNANCHORED (P-30 anchors the P-29 log's manifest; that anchor is
confirmed in Bitcoin block 979218, as stated); burn authorisation in P-31/P-32 is the
tree's in-process simulated-curator procedure (evidence grade
PROCEDURE-ONLY). No proof in this annex upgrades any of these
labels.
