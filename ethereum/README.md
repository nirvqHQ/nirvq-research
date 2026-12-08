# Sealing Ethereum's Long-Lived Secrets

**Author:** NIRVQ Team

Post-quantum archive protection for Ethereum's validator, staking and
custody infrastructure — without a protocol change. Ethereum's long-lived
secrets are not the keys signing today's blocks; they are the artefacts that
must stay secret for years: validator keystores (EIP-2335), BIP-39 mnemonic
manifests, withdrawal credentials, and custody archives. Those artefacts are
routinely wrapped, backed up and migrated under RSA/ECDH-based key wrapping
and password-derived keys — exactly the layer a future quantum computer
breaks (harvest now, decrypt later), while AES-256 itself stands. The paper
maps which secret classes are genuinely exposed, and demonstrates NIRVQ — a
diversified post-quantum envelope (ML-KEM-768 + HQC-192 + a threshold-held
anchor secret), threshold custody, header-only re-wrap migration that never
decrypts the payload, and a Ciphertext Passport provenance log — against
synthetic copies of those artefacts.

## The paper

- [NIRVQ-ETHEREUM-PAPER.pdf](NIRVQ-ETHEREUM-PAPER.pdf) — the typeset paper, 49 pages
- [NIRVQ-ETHEREUM-PAPER.md](NIRVQ-ETHEREUM-PAPER.md) — the same paper in Markdown
- [PROOF-ANNEX.md](PROOF-ANNEX.md) — the embedded proof annex: full in-document evidence for Proofs A–E
- [evidence/](evidence/) — the evidence bundle (57 hashed artefacts)

## Proof results (executed, Proofs A–E)

- **Proof A — PASS 3/3.** A synthetic EIP-2335-style keystore and a BIP-39
  test-vector manifest sealed, opened byte-identical, and verified by the
  third-party Passport verifier (labels `UNANCHORED`,
  `LOCAL-LOG-SIMULATED-CUSTODIANS`, reproduced verbatim).
- **Proof B — PASS 11/11.** Re-wrap migration with the decryption entry
  point disabled — zero body decryption; payload hash identical.
  Same-suite rotation only: there is no cross-KEM-suite migration API in
  the tree, and the paper says so.
- **Proof C — all refused as required.** Insufficient quorum, tampered tag,
  post-burn open, and tampered log hash all fail; positive controls pass.
- **Proof D — measurements.** Constant envelope overhead of exactly
  10,495 bytes; raw timing samples ship in the bundle.
- **Proof E — anchoring: EXECUTED on Sepolia** (see below). The original
  programme run was a local Ganache execution only; the Sepolia broadcast
  followed once a funded address was available.

## Anchoring

The anchoring demonstration is **EXECUTED on the Sepolia test network**
(chainId 11155111). The paper's Passport root
`0x443af1a38a972a5d8aa74fdb947830d0e3546efa24740b256280e09bd2bcdcde` — the
same value the local Ganache demo anchored — was broadcast as transaction
calldata and confirmed in **block 12292921**:

- Transaction: [0x53ebd0cf740756147cc488ea25c3b935d78467e78e9ff645b5b5caa792fd5d99](https://sepolia.etherscan.io/tx/0x53ebd0cf740756147cc488ea25c3b935d78467e78e9ff645b5b5caa792fd5d99)
- Explorer: [sepolia.etherscan.io](https://sepolia.etherscan.io/tx/0x53ebd0cf740756147cc488ea25c3b935d78467e78e9ff645b5b5caa792fd5d99)

The full RPC record ships in the bundle at
[evidence/proof-e/sepolia/sepolia_anchor_result.json](evidence/proof-e/sepolia/sepolia_anchor_result.json).
Sepolia is a test network with valueless ETH. **Mainnet anchoring was not
performed.** The blocked Sepolia attempt from the original programme is
recorded in
[evidence/proof-e/route2-sepolia-attempt.json](evidence/proof-e/route2-sepolia-attempt.json),
and the long-horizon anchor in the paper's design remains
Bitcoin/OpenTimestamps.

## Verify the evidence

```sh
cd evidence
sha256sum -c BUNDLE-SHA256-MANIFEST.txt
# expect: all 57 entries OK
```

A matching hash proves the file you hold is byte-identical to the file the
proof runs produced. It does not, by itself, re-run the private code — the
reproducibility limits are stated in the paper and its Proof Annex.

## Status

NIRVQ is a **pre-production reference implementation**. An independent
security review package has been prepared, but it has **never been sent and
no review firm has been engaged**. Headline limitation, in the paper's own
terms: re-wrap migration is same-suite rotation only — no cross-KEM-suite
migration is demonstrated, because no such API exists in the tree.
