# NIRVQ Banking paper — evidence bundle

Artefacts of the five executed demonstrations (Proofs A–E) summarised in §8
of *Sealing the Bank Archive* and reproduced in full in its Appendix A
(also issued standalone as `PROOF-ANNEX.md` in the paper's directory).

- `proof-a/` — seal → open → operator-absent Passport verification of a
  synthetic key-ceremony record + synthetic KYC-style archive (PASS 3/3).
- `proof-b/` — re-wrap migration with the decryption entry point disabled
  (PASS 11/11; VERIFIED-LOCAL).
- `proof-c/` — failure proofs: quorum, tamper, post-burn, tampered log,
  and the PR #14 burn-reconstruction regression (all refuse as required).
- `proof-d/` — measurement harness + three runs' raw data (Run 2 primary;
  Run 1 contended, preserved). Overhead confirmed at 10,495 B.
- `proof-e/` — OpenTimestamps: interim manifest stamp, final evidence
  manifest + stamp (both upgraded and CONFIRMED in Bitcoin block
  979233 — see `upgrade-verify.log`), and the decoded block-979115
  precedent verification output.

Verify: `cd evidence && sha256sum -c BUNDLE-SHA256-MANIFEST.txt`
(65 files listed). All payloads are synthetic. Runtime lock
sidecars (`*.lock`, 0 bytes) are writer artefacts and are not listed.
