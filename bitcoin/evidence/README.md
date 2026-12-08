# NIRVQ Evidence Bundle — README

This directory is the standalone evidence bundle for the NIRVQ Bitcoin
paper's Proof Annex (P-29 – P-33). The `nirvq-system` source tree is
private, so this bundle is designed to be checked **without repo
access**: every artefact is listed with its SHA-256 in the Proof Annex
(`../PROOF-ANNEX.md`), and the checks below need only standard tools
(`sha256sum`, Python 3, and — for P-30 — the OpenTimestamps client).

## Safety statement — test-vector material only

All key and seed material in this bundle is test-vector or simulated
material. Nothing in this bundle is a real secret, protects real
funds, or should be used for any other purpose.

- **Plaintext / mnemonic:** the only mnemonic material anywhere in
  this bundle is the **published BIP-39 test vector for 128-bit
  all-zero entropy** — `"abandon" ×11 + "about"` — as recorded in
  `p29-seal/synthetic_seed_backup.json` (which labels itself
  `SYNTHETIC SEED-BACKUP RECORD — TEST VECTOR ONLY`, `synthetic: true`,
  testnet descriptor only, no private keys stored). Its derived BIP-39
  seed and testnet tpub are the published values for that public
  vector.
- **Custodian keys:** the custodian keys in
  `p29-seal/bundle/keys.json` are **simulated demo keys from the
  tree's demo construction** — the tree labels the custodian set
  SIMULATED CUSTODIANS throughout (see the `output.log` files and the
  Proof Annex). They are verification (public) keys generated
  in-process for the demonstration runs; they guard nothing.
- **Epoch / threshold material:** all epoch keys, threshold sharings
  and checkpoint signatures were generated in-process for these runs
  under the tree's own SIMULATED CUSTODIANS / simulated-signer labels,
  and lived only in memory for the life of each run.

A safety grep of this bundle for real-secret markers (extended
private keys, PEM private-key blocks, cloud/API credential patterns)
was run during assembly (Track 34) and found none; the only mnemonic
present is the published test vector above.

## Layout

```text
evidence/
  README.md                     — this file
  p29-seal/                     — P-29: seal / open / verify proof
    track29_seed_backup_seal_proof.py   — executed proof script
    output.log                          — full raw run output (8/8 PASS)
    synthetic_seed_backup.json          — synthetic plaintext document
    sealed_envelope.bin                 — sealed VAULT envelope (11,701 B)
    bundle/
      log.jsonl                         — Passport transparency log
      keys.json                         — simulated demo custodian keys
      registry.json                     — registry view used by the verifier
      envelope-c90b265c07c94fd0.bin     — bundle copy of the envelope
  p30-anchor/                   — P-30: Bitcoin anchor proof (CONFIRMED, block 979218)
    track30_build_anchor_manifest.py    — executed manifest builder
    output.log                          — full raw run output (Steps 1–10)
    ANCHOR-MANIFEST.json                — the stamped manifest
    ANCHOR-MANIFEST.json.ots            — OpenTimestamps proof (upgraded; Bitcoin attestation, block 979218)
    upgrade-verify.log                  — upgrade + verification record (2026-12-08)
    PRECEDENT-979115-ANCHOR-MANIFEST.json     — precedent manifest (earlier run)
    PRECEDENT-979115-ANCHOR-MANIFEST.json.ots — precedent proof, confirmed in Bitcoin block 979115
  p31-migration/                — P-31: migration (re-wrap) proof
    track31_migration_rewrap_proof.py   — executed proof script
    output.log                          — full raw run output (16/16 PASS)
    envelope_before_rewrap.bin          — predecessor envelope (epoch 1)
    envelope_after_rewrap.bin           — successor envelope (epoch 2)
  p32-failures/                 — P-32: failure proofs F1–F4
    track32_failure_proofs.py           — executed proof script
    output.log                          — full raw run output (mandatory
                                          evidence; tampered sample files
                                          are omitted for size — their
                                          SHA-256 values are in the annex)
    postfix/                            — P-32 post-fix re-run (the first
                                          run found a post-burn
                                          reconstruction defect; it was
                                          fixed and the suite re-run)
      track32_failure_proofs_postfix.py — re-run proof script
      output_postfix.log                — full raw re-run output
                                          (exit 0, 17/17 PASS)
      repro_burn_reconstruct.py         — minimal burn→reconstruct repro
      repro_before_fix.log              — repro on pre-fix code (defect)
      repro_after_fix.log               — repro on fixed code (refused)
      test_f1_burn_state_propagation.py — regression suite added with
                                          the fix (5/5 PASS)
  p33-measurements/             — P-33: measurements
    benchmark.py                        — executed benchmark script
    output.log                          — console record of the run
    raw_results.json                    — full results + every raw sample
    raw_samples.csv                     — same samples, flat CSV (190 rows)
```

## How to check each item without repo access

### Hash recomputation (all proofs)

From this directory, recompute any artefact's SHA-256 and compare it
with the value printed in the Proof Annex, e.g.:

```sh
sha256sum p29-seal/synthetic_seed_backup.json
# expect 7089d7d5e8870e89aa9b0c38bfed3ec565fbb7b0112f544f0a69d2e1da1cbc95
sha256sum p29-seal/sealed_envelope.bin p29-seal/bundle/envelope-c90b265c07c94fd0.bin
# both expect d8f7673e13f31621ac7a6bd95c317f521b9c2031f86557334847b8882169440a
sha256sum p30-anchor/ANCHOR-MANIFEST.json
# expect 4c2a395d2757632ed5540da8818066cd9436a8841de28d9db684f87b5261399a
sha256sum p31-migration/envelope_before_rewrap.bin p31-migration/envelope_after_rewrap.bin
# expect 1f4dc153…d700 and a80585d8…7444 (full values in the annex)
```

A matching hash proves the file you hold is byte-identical to the
file the proof runs produced. It does not, by itself, re-run the
private code — see "Reproducibility limits" in the Proof Annex.

### P-30 anchor check with OpenTimestamps

The `.ots` proof was submitted on 2026-12-08 and was upgraded the
same day: it is **CONFIRMED** in Bitcoin block
[979218](https://mempool.space/block/979218) (block time
2026-12-08 00:29:06 UTC), anchoring transaction
[696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb](https://mempool.space/tx/696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb).
One calendar branch (bob) carries the Bitcoin block-header
attestation; the other three remain `PendingAttestation`. The full
upgrade and verification record is in `upgrade-verify.log`. To check
it, with the OpenTimestamps client (`ots`, opentimestamps-client)
installed:

```sh
cd p30-anchor
ots verify -f ANCHOR-MANIFEST.json ANCHOR-MANIFEST.json.ots
# success prints "Success! Bitcoin block 979218 attests existence
# as of 1796689746"
ots info ANCHOR-MANIFEST.json.ots
# inspect the proof tree at any time
```

Do not treat the precedent anchor confirmed in Bitcoin block 979115
(a different, earlier proof, described in the annex) as confirmation
of this one; the P-30 confirmation above is its own.

### Precedent anchor (block 979115) check

The precedent artefacts are shipped in this directory as
`PRECEDENT-979115-ANCHOR-MANIFEST.json` (711 B, SHA-256
`0ebeb56c4edd38cb153e18bdd879da7cd0a7f15e9a1265269448251124853585`)
and `PRECEDENT-979115-ANCHOR-MANIFEST.json.ots` (1,980 B, SHA-256
`5020b43b3f255913032d14f0ec6b3b01241294763926cc2d6cb3171427affb38`).
The `.ots` contains a Bitcoin block-header attestation at height
**979115** (inspect with `ots info PRECEDENT-979115-ANCHOR-MANIFEST.json.ots`);
`ots verify -f PRECEDENT-979115-ANCHOR-MANIFEST.json PRECEDENT-979115-ANCHOR-MANIFEST.json.ots`
checks it against a Bitcoin block source. This precedent belongs to
that earlier manifest only; it does not transfer to the P-30 anchor
above, which has since confirmed in its own right (block 979218).

### Envelope / Passport structure (P-29, P-31)

The bundled envelopes are NVQ4-format binary files and the Passport
log (`p29-seal/bundle/log.jsonl`) is plain JSON Lines: both can be
inspected with standard tools (`xxd`, `jq`, a hex editor) against the
format parameters stated in the paper (VAULT profile: ML-KEM-768 +
HQC-192, slot map 0x07). The P-31 pair lets any reader confirm the
two envelopes have the same length (11,701 B) and different SHA-256
while the annex documents the field-level comparison (payload
`body_ciphertext` SHA-256 identical) that the executed run performed
with the tree's own parser.

### Measurements (P-33)

`p33-measurements/raw_samples.csv` holds every raw latency sample
(payload_bytes, operation, rep, ms); the medians, minima, maxima and
IQRs tabulated in the annex can be recomputed from it with any
spreadsheet or a few lines of Python. `raw_results.json` carries the
same samples plus the environment metadata recorded at run time.
