# NIRVQ–Solana Paper — Evidence Bundle

Machine-readable companion to *Sealing Solana's Long-Lived Secrets*
(NIRVQ Team, December 2026). Every executed claim in §8 of the paper
is checkable from this bundle alone; the NIRVQ source repository is
private and is not needed for any check here.

Verify the whole bundle:

```sh
cd evidence/
sha256sum -c BUNDLE-SHA256-MANIFEST.txt
```

(85 files hashed; this README and the manifest itself are
not self-hashed.)

## Contents

- `proof-a/` — Proof A: seal → open → third-party Passport verify of
  a synthetic validator-keypair-style backup (script, artefacts,
  run log, auditor stdout/stderr). PASS 3/3.
- `proof-b/` — Proof B: re-wrap epoch 1 → 2 with the decryption
  entry point tripwired (script, envelopes before/after, Passport
  log, verify-from-log output). PASS 11/11.
- `proof-c/` — Proof C: failure proofs (script + full run output):
  below-quorum, tampered envelope, post-burn, tampered log, and the
  PR #14 F1 burn-propagation regression re-run. 7/7 as required.
- `proof-d/` — Proof D: measurements (harness, raw CSV/JSON for two
  runs, run logs). Overhead exactly 10,495 B at every size;
  latencies measured under heavy contention — see the paper §8.4
  caveat before quoting.
- `proof-e/` — Proof E: Solana anchoring demonstration. **Chain
  status: EXECUTED on devnet.** The Memo transaction carrying the
  root was broadcast via public devnet RPC from the founder-funded
  address and recorded at `finalized` commitment (signature
  `4kwhHob5AshLfA54dvR7SkFqxh26FLaNrYhbxN5StGYshnbtAfhrq8m8aivRCGFrTr7YCSpMFc1qzhB4eNZ8Dps7`, slot 530,683,591, fee 5,000 lamports; full RPC record
  in `proof-e/devnet/devnet_anchor_result.json`; explorer: [Solana Explorer — devnet transaction `4kwhHob5AshLfA54dvR7SkFqxh26FLaNrYhbxN5StGYshnbtAfhrq8m8aivRCGFrTr7YCSpMFc1qzhB4eNZ8Dps7`](https://explorer.solana.com/tx/4kwhHob5AshLfA54dvR7SkFqxh26FLaNrYhbxN5StGYshnbtAfhrq8m8aivRCGFrTr7YCSpMFc1qzhB4eNZ8Dps7?cluster=devnet)).
  Devnet is a test network with valueless SOL — mainnet anchoring
  was not performed. The first attempt's record is retained:
  devnet faucet-closure evidence (HTTP 410), the signed + locally
  verified devnet Memo transaction (base64 + console), and the
  documented local-validator attempt (Agave 3.0.14; faucet path
  failed; no local execution claimed for that attempt).

All key material in this bundle is synthetic, locally generated,
throwaway TEST data. The first attempt's Proof E payer keypair is a
devnet test key holding no funds; never reuse it for anything real.
The executed broadcast's payer was a separately generated devnet
address funded by the founder for this demonstration; its keypair
is not in this bundle.
