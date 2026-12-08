# NIRVQ Research

NIRVQ research papers and their verifiable evidence — post-quantum archive
protection for long-lived secrets.

**Author:** NIRVQ Team

This repository is the public home of NIRVQ's research papers together with
the evidence bundles that back their executed claims. The `nirvq-system`
source repository is private; everything here is designed to be checked
**without access to it**, using only standard tools.

## Papers

| Paper | Status | Location |
|---|---|---|
| *Sealing Ethereum's Long-Lived Secrets* — post-quantum archive protection for validator, staking and custody infrastructure, without a protocol change | Published here | [`ethereum/`](ethereum/) |
| *Sealing Bitcoin's Long-Lived Secrets* | Forthcoming | — |

## Status — read this first

- NIRVQ is a **pre-production reference implementation**. Nothing in this
  repository should be read as a production-readiness claim. There are no
  deployed users or archives.
- An independent security review package has been prepared, but it has
  **never been sent and no review firm has been engaged**.
- All key, seed and secret material in the evidence bundles is published
  test-vector, dummy-fixture or simulated material. Nothing in these
  bundles is a real secret or protects real funds — see the safety
  statement in [`ethereum/evidence/README.md`](ethereum/evidence/README.md).

## How to verify

### (a) Recompute the evidence bundle's SHA-256 manifest

```sh
cd ethereum/evidence
sha256sum -c BUNDLE-SHA256-MANIFEST.txt
# expect: all 57 entries OK
```

A matching hash proves the file you hold is byte-identical to the file the
proof runs produced. It does not, by itself, re-run the private code — the
reproducibility limits are stated in the paper and its Proof Annex.

*Publication note:* the bundle's binary artefacts (the sealed envelopes,
the Proof-B database) and the paper's PDF are added by a separate upload
step. Until they land, their manifest lines cannot yet verify.

### (b) Timestamp anchoring

**Ethereum paper:** the anchoring demonstration (Proof E) was executed on a
**local EVM only** — ephemeral Ganache instances, chainId 1337. **No
public-chain anchor was performed**: the transaction hashes resolve on no
public explorer, no Sepolia transaction exists (the blocked Sepolia
attempt is recorded in
[`ethereum/evidence/proof-e/route2-sepolia-attempt.json`](ethereum/evidence/proof-e/route2-sepolia-attempt.json)),
and the gas figures are the local chain's accounting, not mainnet costs.
The recorded transaction, receipt and block JSON in
[`ethereum/evidence/proof-e/`](ethereum/evidence/proof-e/) can be re-checked
against the scripts in the same directory.

**Bitcoin paper (forthcoming):** its evidence bundle includes
OpenTimestamps proofs anchored in **Bitcoin block 979115**. Once published,
verify them with the [OpenTimestamps client](https://opentimestamps.org):

```sh
ots verify <artefact>.ots
```

which checks the proof's Bitcoin block-header attestation against the
Bitcoin blockchain.

### (c) What the labels mean

- **Asserted — not independently checkable:** results cited from internal
  records for which **no artefacts are included** in a bundle — for
  example the test-suite result, the Gate proofs, NAAS-1, and (in the
  Ethereum paper) the Bitcoin precedent anchor. They are labelled this way
  wherever they appear, and a reader holding only this repository cannot
  check them.
- **[estimate]:** external figures that are estimates, cited to their
  sources in the papers' references.
- **Pre-production reference implementation / independent review not
  engaged:** see *Status — read this first* above. These disclosures apply
  to every claim in every paper in this repository.

## Layout

```text
README.md                     — this file
ethereum/
  NIRVQ-ETHEREUM-PAPER.md     — the paper (PDF added by separate upload)
  PROOF-ANNEX.md              — claim → script → artefacts → hashes → result
  evidence/                   — the Proof A–E evidence bundle (57 hashed artefacts)
```

© 2026 NIRVQ
