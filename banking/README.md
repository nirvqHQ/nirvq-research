# Sealing the Bank Archive: Post-Quantum Protection for Banking's Long-Lived Records

**Author:** NIRVQ Team

Banking's long-lived records — key-ceremony archives, retained KYC files,
core-banking records, ceremony and HSM artefacts — are retained for years to
decades, and much of their protection wraps data keys under RSA/ECDH or
derives keys from passphrases: the layer a future quantum computer breaks,
while AES-256 itself stands. This paper maps nine classes of bank archive to
protection tiers (including classes it marks NOT A FIT, such as live traffic
captures), sets out a migration programme and the burn-versus-legal-hold
problem, and demonstrates NIRVQ — a diversified post-quantum envelope
(ML-KEM-768 + HQC-192 + a threshold-held anchor secret), threshold custody,
header-only re-wrap migration, and a Ciphertext Passport provenance log —
against synthetic ceremony and KYC archives. Its anchoring posture for
regulated institutions is deliberately not "put it on a public chain": the
log's home is WORM storage with qualified trust-service timestamping and an
external witness set, with public-chain anchoring optional and root-only.

## The paper

- [NIRVQ-BANKING-PAPER.pdf](NIRVQ-BANKING-PAPER.pdf) — the typeset paper, 44 pages
- [NIRVQ-BANKING-PAPER.md](NIRVQ-BANKING-PAPER.md) — the same paper in Markdown
- [PROOF-ANNEX.md](PROOF-ANNEX.md) — the proof annex (Appendix A of the paper)
- [evidence/](evidence/) — the evidence bundle (65 hashed artefacts)

## Proof results (executed, Proofs A–E)

- **Proof A — PASS 3/3.** A synthetic key-ceremony record and a synthetic
  KYC archive sealed, opened byte-identical, and verified operator-absent
  (labels `UNANCHORED`, `LOCAL-LOG-SIMULATED-CUSTODIANS`, reproduced
  verbatim).
- **Proof B — PASS 11/11.** Re-wrap migration with the decryption tripwire
  called exactly 0 times; payload byte-identical. Same-suite rotation only,
  as stated in the paper.
- **Proof C — all refused as required.** Quorum, tamper, post-burn open and
  tampered-log cases all fail; the post-burn regression suite (the PR #14
  burn-state fix) reproduces at 5/5 against the merged tree.
- **Proof D — measurements.** Envelope overhead confirmed at exactly
  10,495 bytes by this programme's own measurement (96.0% is the two KEM
  ciphertexts). Latency runs were VM-contended and are labelled upper
  bounds.
- **Proof E — anchoring: CONFIRMED in Bitcoin block 979233** (see below).

## Anchoring

Two evidence manifests —
[evidence/proof-e/BANKING-EVIDENCE-MANIFEST.json](evidence/proof-e/BANKING-EVIDENCE-MANIFEST.json)
and the final
[evidence/proof-e/FINAL-EVIDENCE-MANIFEST.json](evidence/proof-e/FINAL-EVIDENCE-MANIFEST.json)
— were stamped with [OpenTimestamps](https://opentimestamps.org). Both
proofs were upgraded after the calendars' aggregation transactions
accumulated six confirmations, and both are now **CONFIRMED in Bitcoin
block [979233](https://mempool.space/block/979233)** (2026-12-08
03:26:01 UTC), reached through the bob calendar's aggregation
transaction
[9764a1f2612272c86ad273644449e83d40748ce4061001df6a33c4fa268f51c3](https://mempool.space/tx/9764a1f2612272c86ad273644449e83d40748ce4061001df6a33c4fa268f51c3);
the alice calendar's aggregation transaction
[62bb86d8cc6c9a9ce0682a21c2777c49fefe933d6468be4d36430757f8bd94f8](https://mempool.space/tx/62bb86d8cc6c9a9ce0682a21c2777c49fefe933d6468be4d36430757f8bd94f8)
was confirmed in the same block. The full upgrade record — decoded
proofs and an independent explorer cross-check — is in the bundle at
[evidence/proof-e/upgrade-verify.log](evidence/proof-e/upgrade-verify.log).
A separate, earlier precedent manifest is confirmed in
Bitcoin block [979115](https://mempool.space/block/979115); it belongs to
that earlier manifest only and does not transfer to these stamps. The bundle
ships the decoded verification output of that precedent check
([evidence/proof-e/precedent-979115-verify-output.log](evidence/proof-e/precedent-979115-verify-output.log)).

## Verify the evidence

```sh
cd evidence
sha256sum -c BUNDLE-SHA256-MANIFEST.txt
# expect: all 65 entries OK
```

A matching hash proves the file you hold is byte-identical to the file the
proof runs produced. It does not, by itself, re-run the private code — the
reproducibility limits are stated in the paper and its Proof Annex.

## Status

NIRVQ is a **pre-production reference implementation**. An independent
security review package has been prepared, but it has **never been sent and
no review firm has been engaged**. Headline limitation, carried in the
paper's own front matter: the PKCS#11 / HSM seam is **untested against real
hardware**.
