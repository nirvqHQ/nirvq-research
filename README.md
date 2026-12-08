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
| *Sealing Bitcoin's Long-Lived Secrets* — post-quantum archive protection for Bitcoin operators' seed backups, signing keys and recovery material, without a protocol change | Published here | [`bitcoin/`](bitcoin/) |
| *Sealing the Bank Archive* — post-quantum protection for banking's long-lived records: key-ceremony archives, retained KYC and core-banking records | Published here | [`banking/`](banking/) |
| *Sealing Solana's Long-Lived Secrets* — post-quantum archive protection for validator, staking, protocol and custody infrastructure, without a protocol change | Published here | [`solana/`](solana/) |
| *Sealing the Record of AI* — post-quantum archive protection for the AI ecosystem's long-lived secrets: training-data archives, provenance and release-signing records | Published here | [`ai/`](ai/) |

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
# expect: all 58 entries OK
```

A matching hash proves the file you hold is byte-identical to the file the
proof runs produced. It does not, by itself, re-run the private code — the
reproducibility limits are stated in the paper and its Proof Annex.

*Publication note:* the bundle's binary artefacts (the sealed envelopes,
the Proof-B database) and the paper's PDF are added by a separate upload
step. Until they land, their manifest lines cannot yet verify.

**Bitcoin paper:** its bundle ships no single manifest file — every
artefact's SHA-256 is printed in
[`bitcoin/PROOF-ANNEX.md`](bitcoin/PROOF-ANNEX.md), and
[`bitcoin/evidence/README.md`](bitcoin/evidence/README.md) gives worked
`sha256sum` examples with expected values. Recompute any artefact's hash
and compare it with the annex, e.g.:

```sh
cd bitcoin/evidence
sha256sum p29-seal/synthetic_seed_backup.json
# expect 7089d7d5e8870e89aa9b0c38bfed3ec565fbb7b0112f544f0a69d2e1da1cbc95
```

*Publication note:* the Bitcoin bundle's binary artefacts (the sealed
envelopes, the two `.ots` proofs) and the paper's PDF are added by a
separate upload step. Until they land, those hashes cannot yet be
recomputed from this repository.

**Banking paper:** its bundle ships a single manifest file, like the
Ethereum bundle:

```sh
cd banking/evidence
sha256sum -c BUNDLE-SHA256-MANIFEST.txt
# expect: all 64 entries OK
```

*Publication note:* the Banking bundle's binary artefacts (the sealed
envelopes and payloads, the Proof-B and repro databases, the two `.ots`
proofs) and the paper's PDF are added by a separate upload step. Until
they land, their manifest lines cannot yet verify.

**Solana paper:** its bundle ships a single manifest file, like the
Ethereum and Banking bundles:

```sh
cd solana/evidence
sha256sum -c BUNDLE-SHA256-MANIFEST.txt
# expect: all 85 entries OK
```

*Publication note:* the Solana bundle's binary artefacts (the sealed
envelopes, the Proof-B and wired-store databases) and the paper's PDF
are added by a separate upload step. Until they land, their manifest
lines cannot yet verify.

**AI paper:** its bundle ships a single manifest file, like the
Ethereum, Banking and Solana bundles:

```sh
cd ai/evidence
sha256sum -c SHA256-MANIFEST.txt
# expect: all 64 entries OK
```

*Publication note:* the AI bundle's binary artefacts (the sealed and
tampered envelopes, the synthetic checkpoint tar, the two `.ots`
proofs) and the paper's PDF are added by a separate upload step. Until
they land, their manifest lines cannot yet verify.

### (b) Timestamp anchoring

**Ethereum paper:** the anchoring demonstration (Proof E) comprises a
**local EVM execution** — ephemeral Ganache instances, chainId 1337; those
transaction hashes resolve on no public explorer and their gas figures are
the local chain's accounting — **and an executed broadcast of the same
demo root on Sepolia**, the public Ethereum test network (chainId
11155111): transaction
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
**mainnet anchoring was not performed**. The recorded local transaction,
receipt and block JSON in
[`ethereum/evidence/proof-e/`](ethereum/evidence/proof-e/) can be re-checked
against the scripts in the same directory. The Bitcoin block-979115
precedent belongs to an earlier, different manifest and does not transfer
to this paper.

**Bitcoin paper:** its anchoring proof (Annex P-30) has two parts, which
must not be conflated.

The paper's own anchor is **CONFIRMED**. The manifest stamped for this
paper, [`bitcoin/evidence/p30-anchor/ANCHOR-MANIFEST.json`](bitcoin/evidence/p30-anchor/ANCHOR-MANIFEST.json),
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

The **precedent** anchor is a separate, earlier manifest — shipped as
[`bitcoin/evidence/p30-anchor/PRECEDENT-979115-ANCHOR-MANIFEST.json`](bitcoin/evidence/p30-anchor/PRECEDENT-979115-ANCHOR-MANIFEST.json)
with its proof `PRECEDENT-979115-ANCHOR-MANIFEST.json.ots` — confirmed
in **Bitcoin block [979115](https://mempool.space/block/979115)**:

```sh
ots verify -f PRECEDENT-979115-ANCHOR-MANIFEST.json PRECEDENT-979115-ANCHOR-MANIFEST.json.ots
```

which checks the proof's Bitcoin block-header attestation against the
Bitcoin blockchain. This precedent belongs to that earlier manifest only;
it is distinct from the confirmed P-30 anchor above.

*Publication note:* the two `.ots` proofs are binary artefacts added by
a separate upload step; until they land, the `ots` commands above cannot
yet be run from this repository.

**Banking paper:** its anchoring demonstration (Proof E) stamped two
evidence manifests —
[`banking/evidence/proof-e/BANKING-EVIDENCE-MANIFEST.json`](banking/evidence/proof-e/BANKING-EVIDENCE-MANIFEST.json)
and the final
[`banking/evidence/proof-e/FINAL-EVIDENCE-MANIFEST.json`](banking/evidence/proof-e/FINAL-EVIDENCE-MANIFEST.json) —
with OpenTimestamps. Both proofs are **calendar-attested /
Bitcoin-pending**: they carry calendar `PendingAttestation`s and **no
Bitcoin block attestation — no block is claimed for either**. The
block-979115 precedent above belongs to an earlier, different manifest
and does not transfer to these stamps; the banking bundle ships the
decoded verification output of that precedent check
([`banking/evidence/proof-e/precedent-979115-verify-output.log`](banking/evidence/proof-e/precedent-979115-verify-output.log)).
The two `.ots` proofs are binary artefacts added by the separate upload
step.

**Solana paper:** its anchoring demonstration (Proof E) is **EXECUTED on
Solana devnet** — a public test network whose SOL is valueless. The Memo
transaction carrying the Passport root was broadcast via public devnet
RPC and recorded at `finalized` commitment: signature
`4kwhHob5AshLfA54dvR7SkFqxh26FLaNrYhbxN5StGYshnbtAfhrq8m8aivRCGFrTr7YCSpMFc1qzhB4eNZ8Dps7`,
slot 530683591, fee 5,000 lamports — checkable on the public explorer at
[explorer.solana.com](https://explorer.solana.com/tx/4kwhHob5AshLfA54dvR7SkFqxh26FLaNrYhbxN5StGYshnbtAfhrq8m8aivRCGFrTr7YCSpMFc1qzhB4eNZ8Dps7?cluster=devnet),
and the full RPC record ships in
[`solana/evidence/proof-e/devnet/devnet_anchor_result.json`](solana/evidence/proof-e/devnet/devnet_anchor_result.json).
Mainnet anchoring was not performed. The long-horizon anchor remains
Bitcoin/OpenTimestamps; the block-979115 precedent above belongs to an
earlier, different manifest and does not transfer to this paper.

**AI paper:** its anchoring demonstration (P-AI-5) stamped this paper's
evidence manifest —
[`ai/evidence/p5-anchor/ANCHOR-MANIFEST.json`](ai/evidence/p5-anchor/ANCHOR-MANIFEST.json)
— with OpenTimestamps. The proof is **calendar-attested /
Bitcoin-pending**: it carries calendar `PendingAttestation`s and **no
Bitcoin block attestation — no block is claimed for it**. At
publication, the alice calendar reports its aggregation transaction
([`62bb86d8cc6c9a9ce0682a21c2777c49fefe933d6468be4d36430757f8bd94f8`](https://mempool.space/tx/62bb86d8cc6c9a9ce0682a21c2777c49fefe933d6468be4d36430757f8bd94f8))
as confirmed in Bitcoin block 979233, but the OpenTimestamps client
requires six confirmations before it will upgrade a proof, so the
shipped `.ots` remains in its pending form and the paper's P-AI-5
statement is unchanged. The block-979115 precedent above belongs to an
earlier, different manifest and does not transfer to this stamp; the AI
bundle ships that precedent's artefacts separately
(`ai/evidence/p5-anchor/PRECEDENT-979115-ANCHOR-MANIFEST.json` and its
`.ots`). The two `.ots` proofs are binary artefacts added by the
separate upload step.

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
  evidence/                   — the Proof A–E evidence bundle (58 hashed artefacts)
bitcoin/
  NIRVQ-BITCOIN-PAPER.md      — the paper (PDF added by separate upload)
  PROOF-ANNEX.md              — claim → script → artefacts → hashes → result (P-29 – P-33)
  evidence/                   — the P-29 – P-33 evidence bundle (31 artefacts; hashes in the annex)
banking/
  NIRVQ-BANKING-PAPER.md      — the paper, 40 pages (PDF added by separate upload)
  PROOF-ANNEX.md              — claim → script → artefacts → hashes → result (Proofs A–E)
  evidence/                   — the Proof A–E evidence bundle (64 hashed artefacts)
solana/
  NIRVQ-SOLANA-PAPER.md       — the paper, 56 pages (PDF added by separate upload)
  PROOF-ANNEX.md              — claim → script → artefacts → hashes → result (Proofs A–E)
  evidence/                   — the Proof A–E evidence bundle (85 hashed artefacts)
ai/
  NIRVQ-AI-PAPER.md           — the paper, 43 pages (PDF added by separate upload)
  PROOF-ANNEX.md              — claim → script → artefacts → hashes → result (P-AI-1 – P-AI-5)
  evidence/                   — the P-AI-1 – P-AI-5 evidence bundle (64 hashed artefacts)
```

© 2026 NIRVQ
