# NIRVQ–AI paper — evidence bundle

Machine-readable companion to *Sealing the Record of AI: Post-Quantum
Archive Protection for the AI Ecosystem's Long-Lived Secrets*
(NIRVQ Team). The paper's Appendix A (Proof Annex) embeds the full
text of the key artefacts; this bundle holds the files themselves.

Layout:

- `p1-seal/` — P-AI-1: synthetic model-checkpoint seal / open /
  Passport-verify proof (script, payload, envelope, bundle, run log).
- `p2-measurements/` — P-AI-2: large-payload measurement harness, raw
  samples (CSV/JSON), and run logs, including the as-shipped 16 MiB
  cap probes and the separately labelled cap-lifted supplementary runs.
- `p3-migration/` — P-AI-3: re-wrap migration proof (scripts,
  envelopes before/after, Passport log, run log).
- `p4-failures/` — P-AI-4: failure proofs (scripts, sealed and
  tampered artefacts, Passport logs, run log).
- `p5-anchor/` — P-AI-5: OpenTimestamps anchoring (manifest, `.ots`
  proof — upgraded; Bitcoin attestation, block 979233 — precedent
  block-979115 artefacts, run logs, `upgrade-verify.log`).
- `SHA256-MANIFEST.txt` — SHA-256 of every file in this bundle
  (regenerate/verify with `sha256sum -c SHA256-MANIFEST.txt` from
  this directory; the manifest does not list itself).

Safety basis: every payload is synthetic and fabricated for this
programme (fixed-seed PRNG bytes and invented manifests). No real
model weights, datasets, keys, or personal data appear anywhere in
this bundle. Custodians in all runs are the tree's simulated demo
custodians, labelled as such in the logs.
