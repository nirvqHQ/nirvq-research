# Sealing Bitcoin's Long-Lived Secrets: Post-Quantum Archive Protection for the Bitcoin Ecosystem, Without a Protocol Change

**Author:** NIRVQ Team

This paper concerns a different asset from the one Bitcoin's post-quantum
debate usually addresses. That debate concerns coins — signatures a future
quantum computer could forge. This paper concerns the off-chain archives of
Bitcoin operators: seed backups, root signing keys, and recovery material
held by miners, custodians, and infrastructure providers. Its central claim
is that the cipher was never the vulnerable part; the key lifecycle is.
AES-256 retains roughly 128-bit security against quantum search — what fails
is everything around it: data keys wrapped under RSA or ECDH, keys derived
from human passphrases, shares delivered and reconstructed in plaintext, and
rotations that require decrypting the archive they protect. For the narrow
set of operators who must hold digital, replicated backups of seed-equivalent
material or root signing keys with a secrecy horizon plausibly exceeding
twenty years, the paper presents NIRVQ — a diversified post-quantum envelope,
threshold custody, header-only re-wrap migration that never decrypts the
payload, and a provenance log anchored to Bitcoin — requiring no protocol
change, no soft fork, and nothing merged into Bitcoin Core.

## The paper

- [NIRVQ-BITCOIN-PAPER.pdf](NIRVQ-BITCOIN-PAPER.pdf) — the typeset paper, 70 pages
- [NIRVQ-BITCOIN-PAPER.md](NIRVQ-BITCOIN-PAPER.md) — the same paper in Markdown
- [PROOF-ANNEX.md](PROOF-ANNEX.md) — claim → script → artefacts → hashes → result (Annex P-29–P-33, embedded in the paper as Appendix A)
- [evidence/](evidence/) — the evidence bundle

## Proof results (executed, Annex P-29–P-33)

- **P-29 — PASS 8/8.** Seal / open / verify of a synthetic seed backup
  (published BIP-39 test vector only) through the real wired sealing service;
  opened byte-identical.
- **P-30 — anchoring: CONFIRMED** (see below).
- **P-31 — PASS 16/16.** Migration scoped exactly to epoch/key-material
  rotation; payload ciphertext byte-identical. No primitive swap is
  demonstrated, because the current tree does not support one — the paper
  says so.
- **P-32 — failure proofs.** Tampering, insufficient quorum and post-burn
  access refused as required. The proofs also found a real defect — after a
  burn, the epoch service could still reconstruct the burned epoch's anchor
  secret; it was fixed (PR #14, merged) and the failure suite re-run at
  **17/17 PASS** against the corrected behaviour.
- **P-33 — measurements.** Constant envelope overhead of exactly 10,495
  bytes; seed-backup-scale medians: seal 16.8 ms / open 25.7 ms /
  re-wrap 42.0 ms. Raw samples are in the bundle.

## Anchoring

This paper's own anchor is **CONFIRMED**. The manifest stamped for this
paper carries an [OpenTimestamps](https://opentimestamps.org) proof that has
been upgraded and verified against **Bitcoin block
[979218](https://mempool.space/block/979218)** (2026-12-08 00:29:06 UTC),
via transaction
[696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb](https://mempool.space/tx/696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb).
The upgrade and verification log ships in the bundle at
[evidence/p30-anchor/upgrade-verify.log](evidence/p30-anchor/upgrade-verify.log).

A separate, earlier **precedent** manifest is confirmed in Bitcoin block
[979115](https://mempool.space/block/979115). It belongs to that earlier
manifest only and must not be conflated with the P-30 anchor above.

## Verify the evidence

This bundle ships no single manifest file — every artefact's SHA-256 is
printed in [PROOF-ANNEX.md](PROOF-ANNEX.md), and
[evidence/README.md](evidence/README.md) gives worked `sha256sum` examples
with expected values. Recompute any artefact's hash and compare it with the
annex, e.g.:

```sh
cd evidence
sha256sum p29-seal/synthetic_seed_backup.json
# expect 7089d7d5e8870e89aa9b0c38bfed3ec565fbb7b0112f544f0a69d2e1da1cbc95
```

With the OpenTimestamps client installed, check the anchor yourself:

```sh
cd evidence/p30-anchor
ots verify -f ANCHOR-MANIFEST.json ANCHOR-MANIFEST.json.ots
ots info ANCHOR-MANIFEST.json.ots
```

## Status

NIRVQ is a **pre-production reference implementation**. An independent
security review package has been prepared, but it has **never been sent and
no review firm has been engaged**. Headline limitation, in the paper's own
terms: a burn is service-level invalidation only — material copied before a
burn still opens pre-burn envelopes.
