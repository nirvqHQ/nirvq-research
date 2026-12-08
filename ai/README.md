# Sealing the Record of AI: Post-Quantum Archive Protection for the AI Ecosystem's Long-Lived Secrets

**Author:** NIRVQ Team

The AI ecosystem's long-lived secrets split in two, and this paper's
organising distinction is that they fail differently. **Confidentiality:**
proprietary checkpoint archives, training / fine-tuning / RLHF datasets
(including PII and licensed corpora), embedding stores, inference and
conversation logs, and MLOps backups — recorded or archived today under
RSA/ECC wrapping, and readable by whoever holds a copy once that wrapping
falls. **Provenance:** ECDSA-based model signing and release credentials,
whose forgery problem arrives with the same machine. The paper answers the
obvious objection head-on — model weights depreciate in months — with the
classes whose horizons are long: capability has a half-life of months;
liability (PII datasets, provenance records, regulated logs) has a half-life
of a decade or more. It then demonstrates NIRVQ against synthetic
checkpoint-shaped archives — and reports, as a headline finding, where the
shipped system refuses to go.

## The paper

- [NIRVQ-AI-PAPER.pdf](NIRVQ-AI-PAPER.pdf) — the typeset paper, 46 pages
- [NIRVQ-AI-PAPER.md](NIRVQ-AI-PAPER.md) — the same paper in Markdown
- [PROOF-ANNEX.md](PROOF-ANNEX.md) — the proof annex (Appendix A of the paper)
- [evidence/](evidence/) — the evidence bundle (65 hashed artefacts)

## Proof results (executed, P-AI-1 – P-AI-5)

- **P-AI-1 — PASS 8/8.** A synthetic checkpoint archive (163,840 B) sealed
  to a 174,335 B envelope — overhead exactly 10,495 B — opened
  byte-identical; standalone bundle VERIFIED.
- **P-AI-2 — measurements, with the headline negative.** Overhead stays
  exactly 10,495 B at every scale from 1 KB to 1 GB, and re-wrap does not
  grow it — **but the as-shipped tree refuses payloads over 16 MiB**
  (`MAX_BODY_BYTES`). With the cap lifted in-process only (labelled as
  such): 100 MB seal ≈1.4 s; 1 GB seal ≈10.6 s / open ≈4.2 s /
  re-wrap ≈11.3 s; successor verification at 1 GB did not complete on the
  test machine (out of memory). Bulk classes are mapped
  **[capability-gated]** in the paper.
- **P-AI-3 — PASS 15/15.** Re-wrap with the decryption entry point
  monkeypatched to raise — 0 invocations; body ciphertext identical;
  successor binding verified.
- **P-AI-4 — PASS, all refused.** Sub-threshold quorums, byte-flip
  tampering and tampered logs refused; post-burn refusal verified at three
  levels (service error, epoch error, and the record itself showing
  `state=BURNED` with shares and backup KEKs zeroed — the PR #14 fix).
- **P-AI-5 — anchoring: CONFIRMED, Bitcoin block 979233** (see below).

## Anchoring

This paper's own anchor is **CONFIRMED**. The evidence manifest stamped
for this paper —
[evidence/p5-anchor/ANCHOR-MANIFEST.json](evidence/p5-anchor/ANCHOR-MANIFEST.json)
— carries an [OpenTimestamps](https://opentimestamps.org) proof that has
been upgraded and verified against **Bitcoin block
[979233](https://mempool.space/block/979233)** (2026-12-08 03:26:01 UTC),
via transaction
[62bb86d8cc6c9a9ce0682a21c2777c49fefe933d6468be4d36430757f8bd94f8](https://mempool.space/tx/62bb86d8cc6c9a9ce0682a21c2777c49fefe933d6468be4d36430757f8bd94f8).
The upgrade completed the alice calendar branch; the catallaxy and finney
branches remain `PendingAttestation` in the upgraded proof — one Bitcoin
attestation is sufficient. The upgrade and verification log ships in the
bundle at
[evidence/p5-anchor/upgrade-verify.log](evidence/p5-anchor/upgrade-verify.log).

A separate, earlier **precedent** manifest is confirmed in Bitcoin block
[979115](https://mempool.space/block/979115). It belongs to that earlier
manifest only and does not transfer to this stamp. The bundle ships that
precedent's artefacts separately (`evidence/p5-anchor/PRECEDENT-979115-*`).

## Verify the evidence

```sh
cd evidence
sha256sum -c SHA256-MANIFEST.txt
# expect: all 65 entries OK
```

Note this bundle's manifest is named `SHA256-MANIFEST.txt`. A matching hash
proves the file you hold is byte-identical to the file the proof runs
produced. It does not, by itself, re-run the private code — the
reproducibility limits are stated in the paper and its Proof Annex.

## Status

NIRVQ is a **pre-production reference implementation**. An independent
security review package has been prepared, but it has **never been sent and
no review firm has been engaged**. Headline limitation, from the paper's own
proofs: NIRVQ as shipped refuses payloads over 16 MiB, so bulk AI artefacts
are capability-gated until that cap is properly raised — and the ABSOLUTE
tier's $250k declared-value cap makes it a stated poor fit for crown-jewel
model weights.
