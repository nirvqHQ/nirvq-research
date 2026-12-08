# NIRVQ Research

**Post-quantum data sealing for long-lived records — published papers with complete, hash-verifiable evidence.**

NIRVQ is a post-quantum data-sealing system for records that must remain
confidential and provably intact for decades: seed and key backups,
signing-key archives, ceremony records, and regulated archives whose
retention periods will outlive the arrival of cryptographically relevant
quantum computers. This repository is the public home of the NIRVQ
research papers, published together with the complete evidence bundles
that back their executed claims — the proof scripts' outputs, the sealed
artefacts, the hash manifests, and the public timestamp records — so that
any reader can check the claims without trusting the authors.

The `nirvq-system` source repository is private. Everything here is
designed to be checked **without access to it**, using only standard
tools: `sha256sum`, the OpenTimestamps client, and public blockchain
explorers.

> **Status — read this first.** NIRVQ is a **pre-production reference
> implementation**. Nothing in this repository should be read as a
> production-readiness claim; there are no deployed users or archives. An
> independent security review package has been prepared, but it has
> **never been sent and no review firm has been engaged**. All key, seed
> and secret material in the evidence bundles is published test-vector,
> dummy-fixture or simulated material — nothing in these bundles is a
> real secret or protects real funds (see the safety statement in
> [`ethereum/evidence/README.md`](ethereum/evidence/README.md)).

**Author:** NIRVQ Team · December 2026

---

## The papers

Five papers apply the same sealing system to five ecosystems. Each paper
carries its proofs inside the document and ships its full evidence bundle
in this repository.

| Paper | Pages | Evidence bundle | Public anchor | Read |
|---|---|---|---|---|
| *Sealing Bitcoin's Long-Lived Secrets* — post-quantum archive protection for the Bitcoin ecosystem, without a protocol change | 70 | 31 artefacts; hashes printed in the Proof Annex (no single manifest file) | **Confirmed** — Bitcoin block [979218](https://mempool.space/block/979218) | [Folder](bitcoin/) · [PDF](https://nirvq.xyz/docs/NIRVQ-BITCOIN-PAPER.pdf) · [DOI](https://doi.org/10.5281/zenodo.24963103) |
| *Sealing Ethereum's Long-Lived Secrets* — post-quantum archive protection for validator, staking and custody infrastructure, without a protocol change | 49 | 58 artefacts, SHA-256 manifest — all 58 entries verify OK | **Executed** — Sepolia testnet, block [12292921](https://sepolia.etherscan.io/tx/0x53ebd0cf740756147cc488ea25c3b935d78467e78e9ff645b5b5caa792fd5d99) (testnet) | [Folder](ethereum/) · [PDF](https://nirvq.xyz/docs/NIRVQ-ETHEREUM-PAPER.pdf) · [DOI](https://doi.org/10.5281/zenodo.24963115) |
| *Sealing Solana's Long-Lived Secrets* — post-quantum archive protection for validator, staking, protocol and custody infrastructure, without a protocol change | 56 | 85 artefacts, SHA-256 manifest — all 85 entries verify OK | **Executed** — Solana devnet, slot [530683591](https://explorer.solana.com/tx/4kwhHob5AshLfA54dvR7SkFqxh26FLaNrYhbxN5StGYshnbtAfhrq8m8aivRCGFrTr7YCSpMFc1qzhB4eNZ8Dps7?cluster=devnet) (devnet) | [Folder](solana/) · [PDF](https://nirvq.xyz/docs/NIRVQ-SOLANA-PAPER.pdf) · [DOI](https://doi.org/10.5281/zenodo.24963128) |
| *Sealing the Bank Archive* — post-quantum protection for banking's long-lived records: key-ceremony archives, retained KYC and core-banking records | 44 | 65 artefacts, SHA-256 manifest — all 65 entries verify OK | Confirmed — Bitcoin block [979233](https://mempool.space/block/979233) | [Folder](banking/) · [PDF](https://nirvq.xyz/docs/NIRVQ-BANKING-PAPER.pdf) · [DOI](https://doi.org/10.5281/zenodo.24963149) |
| *Sealing the Record of AI* — post-quantum archive protection for the AI ecosystem's long-lived secrets: training-data archives, provenance and release-signing records | 46 | 65 artefacts, SHA-256 manifest — all 65 entries verify OK | Confirmed — Bitcoin block [979233](https://mempool.space/block/979233) | [Folder](ai/) · [PDF](https://nirvq.xyz/docs/NIRVQ-AI-PAPER.pdf) · [DOI](https://doi.org/10.5281/zenodo.24963176) |

Each folder also carries its own README with the paper's proof verdicts,
its anchoring record, and its verification commands.

---

## Verify it yourself

Three independent checks are available to any reader. None of them
requires access to the private source repository.

### 1. Recompute the evidence bundles' SHA-256 manifests

A matching hash proves the file you hold is byte-identical to the file
the proof runs produced. It does not, by itself, re-run the private
code — the reproducibility limits are stated in each paper and its Proof
Annex.

**Ethereum** (58 entries):

```sh
cd ethereum/evidence
sha256sum -c BUNDLE-SHA256-MANIFEST.txt
# expect: all 58 entries OK
```

**Banking** (65 entries):

```sh
cd banking/evidence
sha256sum -c BUNDLE-SHA256-MANIFEST.txt
# expect: all 65 entries OK
```

**Solana** (85 entries):

```sh
cd solana/evidence
sha256sum -c BUNDLE-SHA256-MANIFEST.txt
# expect: all 85 entries OK
```

**AI** (65 entries; note this bundle's manifest filename differs):

```sh
cd ai/evidence
sha256sum -c SHA256-MANIFEST.txt
# expect: all 65 entries OK
```

**Bitcoin** (no single manifest file): every artefact's SHA-256 is
printed in [`bitcoin/PROOF-ANNEX.md`](bitcoin/PROOF-ANNEX.md), and
[`bitcoin/evidence/README.md`](bitcoin/evidence/README.md) gives worked
`sha256sum` examples with expected values. Recompute any artefact's hash
and compare it with the annex, e.g.:

```sh
cd bitcoin/evidence
sha256sum p29-seal/synthetic_seed_backup.json
# expect 7089d7d5e8870e89aa9b0c38bfed3ec565fbb7b0112f544f0a69d2e1da1cbc95
```

*Publication note:* each bundle's binary artefacts (the sealed envelopes,
databases and `.ots` proofs) and each paper's PDF are added by a separate
upload step. Until they land, their manifest lines — or, for Bitcoin,
their annex hashes — cannot yet verify from this repository.

### 2. Verify the OpenTimestamps proofs

The Bitcoin paper's own anchor (Annex P-30) is **confirmed**. The
manifest stamped for this paper,
[`bitcoin/evidence/p30-anchor/ANCHOR-MANIFEST.json`](bitcoin/evidence/p30-anchor/ANCHOR-MANIFEST.json),
carries an [OpenTimestamps](https://opentimestamps.org) proof
(`ANCHOR-MANIFEST.json.ots`, submitted 2026-12-08) that has since been
upgraded and verified against **Bitcoin block
[979218](https://mempool.space/block/979218)** (2026-12-08 00:29:06 UTC),
via transaction
[`696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb`](https://mempool.space/tx/696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb).
The upgrade and verification log ships in the bundle at
[`bitcoin/evidence/p30-anchor/upgrade-verify.log`](bitcoin/evidence/p30-anchor/upgrade-verify.log).
With the OpenTimestamps client (`ots`, opentimestamps-client) installed,
check it yourself:

```sh
cd bitcoin/evidence/p30-anchor
ots verify -f ANCHOR-MANIFEST.json ANCHOR-MANIFEST.json.ots
ots info ANCHOR-MANIFEST.json.ots
```

A **precedent** anchor — a separate, earlier manifest, shipped as
[`bitcoin/evidence/p30-anchor/PRECEDENT-979115-ANCHOR-MANIFEST.json`](bitcoin/evidence/p30-anchor/PRECEDENT-979115-ANCHOR-MANIFEST.json)
with its proof `PRECEDENT-979115-ANCHOR-MANIFEST.json.ots` — is confirmed
in **Bitcoin block [979115](https://mempool.space/block/979115)**:

```sh
ots verify -f PRECEDENT-979115-ANCHOR-MANIFEST.json PRECEDENT-979115-ANCHOR-MANIFEST.json.ots
```

which checks the proof's Bitcoin block-header attestation against the
Bitcoin blockchain. This precedent belongs to that earlier manifest only;
it is distinct from the confirmed P-30 anchor above, and it does not
transfer to any other paper's stamps.

*Publication note:* the two `.ots` proofs are binary artefacts added by
the separate upload step; until they land, the `ots` commands above
cannot yet be run from this repository.

The AI paper's own anchor (P-AI-5) is likewise **confirmed**. The
manifest stamped for that paper,
[`ai/evidence/p5-anchor/ANCHOR-MANIFEST.json`](ai/evidence/p5-anchor/ANCHOR-MANIFEST.json),
carries an OpenTimestamps proof (`ANCHOR-MANIFEST.json.ots`, submitted
2026-12-08) that has since been upgraded and verified against **Bitcoin
block [979233](https://mempool.space/block/979233)** (2026-12-08
03:26:01 UTC), via transaction
[`62bb86d8cc6c9a9ce0682a21c2777c49fefe933d6468be4d36430757f8bd94f8`](https://mempool.space/tx/62bb86d8cc6c9a9ce0682a21c2777c49fefe933d6468be4d36430757f8bd94f8).
The upgrade and verification log ships in the bundle at
[`ai/evidence/p5-anchor/upgrade-verify.log`](ai/evidence/p5-anchor/upgrade-verify.log).
With the OpenTimestamps client installed, check it yourself:

```sh
cd ai/evidence/p5-anchor
ots verify -f ANCHOR-MANIFEST.json ANCHOR-MANIFEST.json.ots
ots info ANCHOR-MANIFEST.json.ots
```

### 3. Check the public anchors on-chain

- **Bitcoin paper** — block
  [979218](https://mempool.space/block/979218), transaction
  [`696dac97…fccb`](https://mempool.space/tx/696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb).
- **Ethereum paper** — the anchoring demonstration (Proof E) comprises a
  **local EVM execution** (ephemeral Ganache instances, chainId 1337;
  those transaction hashes resolve on no public explorer and their gas
  figures are the local chain's accounting) **and an executed broadcast
  of the same demo root on Sepolia**, the public Ethereum test network
  (chainId 11155111): transaction
  [`0x53ebd0cf740756147cc488ea25c3b935d78467e78e9ff645b5b5caa792fd5d99`](https://sepolia.etherscan.io/tx/0x53ebd0cf740756147cc488ea25c3b935d78467e78e9ff645b5b5caa792fd5d99),
  block 12292921, status success, 14,048 gas, from
  `0x3Fa90bE0cbDa31709627dd3c8a600A1967bCe2c7` — checkable on the public
  testnet explorer, with the full receipt/transaction record in
  [`ethereum/evidence/proof-e/sepolia/sepolia_anchor_result.json`](ethereum/evidence/proof-e/sepolia/sepolia_anchor_result.json).
  During the programme the Sepolia route was blocked at the faucets (the
  attempt is recorded in
  [`ethereum/evidence/proof-e/route2-sepolia-attempt.json`](ethereum/evidence/proof-e/route2-sepolia-attempt.json));
  the founder then funded a fresh address and the broadcast was executed
  and confirmed. Sepolia is a test network whose ETH is valueless;
  **mainnet anchoring was not performed**. The recorded local
  transaction, receipt and block JSON in
  [`ethereum/evidence/proof-e/`](ethereum/evidence/proof-e/) can be
  re-checked against the scripts in the same directory.
- **Solana paper** — the anchoring demonstration (Proof E) is
  **executed on Solana devnet**, a public test network whose SOL is
  valueless. The Memo transaction carrying the Passport root was
  broadcast via public devnet RPC and recorded at `finalized`
  commitment: signature
  `4kwhHob5AshLfA54dvR7SkFqxh26FLaNrYhbxN5StGYshnbtAfhrq8m8aivRCGFrTr7YCSpMFc1qzhB4eNZ8Dps7`,
  slot 530683591, fee 5,000 lamports — checkable on the public explorer
  at [explorer.solana.com](https://explorer.solana.com/tx/4kwhHob5AshLfA54dvR7SkFqxh26FLaNrYhbxN5StGYshnbtAfhrq8m8aivRCGFrTr7YCSpMFc1qzhB4eNZ8Dps7?cluster=devnet),
  and the full RPC record ships in
  [`solana/evidence/proof-e/devnet/devnet_anchor_result.json`](solana/evidence/proof-e/devnet/devnet_anchor_result.json).
  Mainnet anchoring was not performed.
- **Banking paper** — the anchoring demonstration (Proof E) stamped two
  evidence manifests —
  [`banking/evidence/proof-e/BANKING-EVIDENCE-MANIFEST.json`](banking/evidence/proof-e/BANKING-EVIDENCE-MANIFEST.json)
  and the final
  [`banking/evidence/proof-e/FINAL-EVIDENCE-MANIFEST.json`](banking/evidence/proof-e/FINAL-EVIDENCE-MANIFEST.json)
  — with OpenTimestamps. Both proofs have since been upgraded and
  verified against **Bitcoin block [979233](https://mempool.space/block/979233)**
  (2026-12-08 03:26:01 UTC), via the bob calendar's aggregation
  transaction
  [`9764a1f2612272c86ad273644449e83d40748ce4061001df6a33c4fa268f51c3`](https://mempool.space/tx/9764a1f2612272c86ad273644449e83d40748ce4061001df6a33c4fa268f51c3);
  the alice calendar's aggregation transaction
  [`62bb86d8cc6c9a9ce0682a21c2777c49fefe933d6468be4d36430757f8bd94f8`](https://mempool.space/tx/62bb86d8cc6c9a9ce0682a21c2777c49fefe933d6468be4d36430757f8bd94f8)
  was confirmed in the same block, and the remaining calendar branches
  remain `PendingAttestation` in the upgraded proofs. The upgrade and
  verification log ships in the bundle at
  [`banking/evidence/proof-e/upgrade-verify.log`](banking/evidence/proof-e/upgrade-verify.log).
  The banking bundle also ships the decoded verification output of the
  block-979115 precedent check
  ([`banking/evidence/proof-e/precedent-979115-verify-output.log`](banking/evidence/proof-e/precedent-979115-verify-output.log)).
  The two `.ots` proofs are binary artefacts added by the separate
  upload step.
- **AI paper** — the anchoring demonstration (P-AI-5) stamped this
  paper's evidence manifest —
  [`ai/evidence/p5-anchor/ANCHOR-MANIFEST.json`](ai/evidence/p5-anchor/ANCHOR-MANIFEST.json)
  — with OpenTimestamps. The proof has since been upgraded and verified
  against **Bitcoin block [979233](https://mempool.space/block/979233)**
  (2026-12-08 03:26:01 UTC), via the alice calendar's aggregation
  transaction
  [`62bb86d8cc6c9a9ce0682a21c2777c49fefe933d6468be4d36430757f8bd94f8`](https://mempool.space/tx/62bb86d8cc6c9a9ce0682a21c2777c49fefe933d6468be4d36430757f8bd94f8);
  the catallaxy and finney branches remain `PendingAttestation` in the
  upgraded proof. The upgrade and verification log ships in the bundle
  at
  [`ai/evidence/p5-anchor/upgrade-verify.log`](ai/evidence/p5-anchor/upgrade-verify.log).
  The AI bundle ships the block-979115 precedent's artefacts separately
  (`ai/evidence/p5-anchor/PRECEDENT-979115-ANCHOR-MANIFEST.json` and its
  `.ots`). The two `.ots` proofs are binary artefacts added by the
  separate upload step.

### What the labels mean

- **Asserted — not independently checkable:** results cited from
  internal records for which **no artefacts are included** in a bundle —
  for example the test-suite result, the Gate proofs, NAAS-1, and (in
  the Ethereum paper) the Bitcoin precedent anchor. They are labelled
  this way wherever they appear, and a reader holding only this
  repository cannot check them.
- **[estimate]:** external figures that are estimates, cited to their
  sources in the papers' references.
- **Pre-production reference implementation / independent review not
  engaged:** see *Status — read this first* above. These disclosures
  apply to every claim in every paper in this repository.

---

## Anchoring model

An anchor is a single 32-byte hash — of an evidence manifest or of a
Ciphertext Passport log root — witnessed inside a public blockchain
block, either directly as transaction data or through an
OpenTimestamps calendar proof upgraded to a Bitcoin block-header
attestation. An anchor proves exactly one thing: that the hashed bytes
existed, in exactly that form, no later than that block — so any later
alteration of the manifest or log is detectable by re-hashing. It does
not prove that the sealed data is safe, that the system works as
described, or who created the hash, and it carries no secret material,
so there is nothing in an anchor for a future attacker to decrypt.
Bitcoin is the long-horizon leg of the model, because its proof-of-work
history is the deepest and hardest to rewrite; the confirmed Bitcoin
paper anchor stands on it directly. The Sepolia and devnet anchors are
labelled mechanism demonstrations: they execute the identical procedure
end-to-end on public networks, but test chains can be reset, so their
stamps carry less long-term weight — the papers state this wherever the
testnet anchors are cited.

---

## Repository layout

```text
README.md                     — this file
LICENSE                       — CC BY 4.0 (see Licence below)
bitcoin/
  README.md                   — this paper's verdicts, anchor record, verification commands
  NIRVQ-BITCOIN-PAPER.md      — the paper, 70 pages (PDF added by separate upload)
  PROOF-ANNEX.md              — claim → script → artefacts → hashes → result (P-29 – P-33)
  evidence/                   — the P-29 – P-33 evidence bundle (31 artefacts; hashes in the annex)
ethereum/
  README.md                   — this paper's verdicts, anchor record, verification commands
  NIRVQ-ETHEREUM-PAPER.md     — the paper, 49 pages (PDF added by separate upload)
  PROOF-ANNEX.md              — claim → script → artefacts → hashes → result (Proofs A–E)
  evidence/                   — the Proof A–E evidence bundle (58 hashed artefacts)
banking/
  README.md                   — this paper's verdicts, anchor record, verification commands
  NIRVQ-BANKING-PAPER.md      — the paper, 40 pages (PDF added by separate upload)
  PROOF-ANNEX.md              — claim → script → artefacts → hashes → result (Proofs A–E)
  evidence/                   — the Proof A–E evidence bundle (64 hashed artefacts)
solana/
  README.md                   — this paper's verdicts, anchor record, verification commands
  NIRVQ-SOLANA-PAPER.md       — the paper, 56 pages (PDF added by separate upload)
  PROOF-ANNEX.md              — claim → script → artefacts → hashes → result (Proofs A–E)
  evidence/                   — the Proof A–E evidence bundle (85 hashed artefacts)
ai/
  README.md                   — this paper's verdicts, anchor record, verification commands
  NIRVQ-AI-PAPER.md           — the paper, 46 pages (PDF added by separate upload)
  PROOF-ANNEX.md              — claim → script → artefacts → hashes → result (P-AI-1 – P-AI-5)
  evidence/                   — the P-AI-1 – P-AI-5 evidence bundle (65 hashed artefacts)
```

---

## Citation

Please cite the paper(s) you use, with their DOIs:

```bibtex
@misc{nirvq_bitcoin_2026,
  author       = {NIRVQ Team},
  title        = {Sealing Bitcoin's Long-Lived Secrets: Post-Quantum Archive Protection for the Bitcoin Ecosystem, Without a Protocol Change},
  year         = {2026},
  month        = dec,
  howpublished = {NIRVQ Research},
  doi          = {10.5281/zenodo.24963103},
  url          = {https://doi.org/10.5281/zenodo.24963103}
}

@misc{nirvq_ethereum_2026,
  author       = {NIRVQ Team},
  title        = {Sealing Ethereum's Long-Lived Secrets},
  year         = {2026},
  month        = dec,
  howpublished = {NIRVQ Research},
  doi          = {10.5281/zenodo.24963115},
  url          = {https://doi.org/10.5281/zenodo.24963115}
}

@misc{nirvq_solana_2026,
  author       = {NIRVQ Team},
  title        = {Sealing Solana's Long-Lived Secrets},
  year         = {2026},
  month        = dec,
  howpublished = {NIRVQ Research},
  doi          = {10.5281/zenodo.24963128},
  url          = {https://doi.org/10.5281/zenodo.24963128}
}

@misc{nirvq_banking_2026,
  author       = {NIRVQ Team},
  title        = {Sealing the Bank Archive},
  year         = {2026},
  month        = dec,
  howpublished = {NIRVQ Research},
  doi          = {10.5281/zenodo.24963149},
  url          = {https://doi.org/10.5281/zenodo.24963149}
}

@misc{nirvq_ai_2026,
  author       = {NIRVQ Team},
  title        = {Sealing the Record of AI},
  year         = {2026},
  month        = dec,
  howpublished = {NIRVQ Research},
  doi          = {10.5281/zenodo.24963176},
  url          = {https://doi.org/10.5281/zenodo.24963176}
}
```

---

## Licence

The papers and evidence in this repository are licensed under the
[Creative Commons Attribution 4.0 International Licence (CC BY
4.0)](LICENSE). You may share and adapt the material for any purpose,
provided you give appropriate credit to the NIRVQ Team.

---

## Contact and links

- **Website:** [nirvq.xyz](https://nirvq.xyz)
- **Evidence page:** [nirvq.xyz/evidence](https://nirvq.xyz/evidence)
- **Email:** [contact@nirvq.xyz](mailto:contact@nirvq.xyz)
- **GitHub organisation:** [github.com/nirvqHQ](https://github.com/nirvqHQ)

© 2026 NIRVQ
