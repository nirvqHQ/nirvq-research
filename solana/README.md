# Sealing Solana's Long-Lived Secrets

**Author:** NIRVQ Team

Post-quantum archive protection for Solana's validator, staking, protocol
and custody infrastructure — without a protocol change. Solana signs
everything with Ed25519, and an account address is the raw public key: there
is no hash hiding between a harvested keypair file and a future quantum
attacker. The long-lived material at stake is mostly files — validator
identity keypairs, vote and withdrawer authority backups, stake authority
keys, program upgrade-authority keypairs, mint authorities, multisig member
backups, and operator archives — retained for years and routinely protected
by exactly the wrapping and password derivation that harvest-now-decrypt-later
defeats. The paper maps those classes honestly (hot validator identity keys
in live use are a stated poor fit), surveys the PQ-Solana landscape from
primary sources, and demonstrates NIRVQ — a diversified post-quantum
envelope, threshold custody, header-only re-wrap migration, and a Ciphertext
Passport provenance log — against synthetic operator backups.

## The paper

- [NIRVQ-SOLANA-PAPER.pdf](NIRVQ-SOLANA-PAPER.pdf) — the typeset paper, 56 pages
- [NIRVQ-SOLANA-PAPER.md](NIRVQ-SOLANA-PAPER.md) — the same paper in Markdown
- [PROOF-ANNEX.md](PROOF-ANNEX.md) — the proof annex (Appendix A of the paper)
- [evidence/](evidence/) — the evidence bundle (85 hashed artefacts)

## Proof results (executed, Proofs A–E)

- **Proof A — PASS 3/3.** A synthetic validator-keypair-style backup sealed,
  opened byte-identical, and Passport-verified (grade
  `LOCAL-LOG-SIMULATED-CUSTODIANS`, labels quoted verbatim).
- **Proof B — PASS 11/11.** Re-wrap with the open entry point tripwired to
  raise — payload SHA-256 identical; `VERIFIED-LOCAL`.
- **Proof C — PASS 7/7 as required.** Quorum refusal, tamper refusal,
  post-burn refusal, tampered-log exit 2; the PR #14 burn-regression case
  confirms the defect is not present in this tree.
- **Proof D — measurements.** Envelope overhead and timings measured from
  raw samples in the bundle.
- **Proof E — anchoring: EXECUTED on devnet** (see below). The programme's
  first attempt could not broadcast (the devnet RPC faucet is closed and
  local-validator fallbacks failed — recorded in the bundle); the anchor was
  broadcast and finalised after the founder funded the address.

## Anchoring

The anchoring demonstration is **EXECUTED on Solana devnet** — a public
test network whose SOL is valueless. The Memo transaction carrying the
Passport root (`85c75d29…809f4`) was broadcast via public devnet RPC and
recorded at `finalized` commitment: **slot 530683591**, fee 5,000 lamports.

- Transaction: [4kwhHob5AshLfA54dvR7SkFqxh26FLaNrYhbxN5StGYshnbtAfhrq8m8aivRCGFrTr7YCSpMFc1qzhB4eNZ8Dps7](https://explorer.solana.com/tx/4kwhHob5AshLfA54dvR7SkFqxh26FLaNrYhbxN5StGYshnbtAfhrq8m8aivRCGFrTr7YCSpMFc1qzhB4eNZ8Dps7?cluster=devnet)
- Explorer: [explorer.solana.com](https://explorer.solana.com/tx/4kwhHob5AshLfA54dvR7SkFqxh26FLaNrYhbxN5StGYshnbtAfhrq8m8aivRCGFrTr7YCSpMFc1qzhB4eNZ8Dps7?cluster=devnet)

The full RPC record ships in the bundle at
[evidence/proof-e/devnet/devnet_anchor_result.json](evidence/proof-e/devnet/devnet_anchor_result.json).
**Mainnet anchoring was not performed.** The long-horizon anchor remains
Bitcoin/OpenTimestamps; a separate, earlier precedent manifest is confirmed
in Bitcoin block [979115](https://mempool.space/block/979115) and does not
transfer to this paper.

## Verify the evidence

```sh
cd evidence
sha256sum -c BUNDLE-SHA256-MANIFEST.txt
# expect: all 85 entries OK
```

A matching hash proves the file you hold is byte-identical to the file the
proof runs produced. It does not, by itself, re-run the private code — the
reproducibility limits are stated in the paper and its Proof Annex.

## Status

NIRVQ is a **pre-production reference implementation**. An independent
security review package has been prepared, but it has **never been sent and
no review firm has been engaged**. Headline limitation, in the paper's own
terms: threshold custody currently runs as separate processes on a single
machine — multi-machine and multi-organisation custody is roadmap, not
shipped.
