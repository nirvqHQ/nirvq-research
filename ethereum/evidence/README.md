# NIRVQ Evidence Bundle — README

This directory is the standalone evidence bundle for the NIRVQ Ethereum
paper's Proof Annex (Proofs A–E). The `nirvq-system` source tree is
private, so this bundle is designed to be checked **without repo access**:
every artefact except this README is listed with its SHA-256 in
`BUNDLE-SHA256-MANIFEST.txt`, and the checks below need only standard
tools (`sha256sum`, Python 3).

## Safety statement — test-vector / dummy data only

All key, seed and secret material in this bundle is published test-vector,
dummy-fixture or simulated material. Nothing in this bundle is a real
secret, protects real funds, or should be used for any other purpose.

- **Mnemonic:** the only mnemonic material anywhere in this bundle is the
  **published BIP-39 test vector** actually used in the Proof-A artefact —
  "legal winner thank year wave sausage worth useful legal winner thank
  year wave sausage worth useful legal will" — embedded as inert text in
  `proof-a/original_backup.json`, which labels itself
  `TEST DATA ONLY - published BIP-39 test vector + dummy keystore fields;
  no real keys, no real funds`. The keystore beside it is a fabricated
  EIP-2335-style fixture with dummy (all-zero / repeated-pattern) values.
- **Custodian keys:** the `keys.json` files in `proof-a/` and
  `proof-c/passport/` contain **simulated custodian keys** generated for
  the demonstration runs (the runs' own labels say
  LOCAL-LOG-SIMULATED-CUSTODIANS). They are the project's simulated
  operators' keys; they guard nothing. They are described here, in this
  README, rather than labelled in-file, because editing them would break
  the bundle's SHA-256 manifest.
- **Epoch / threshold material:** all epoch keys, threshold sharings and
  checkpoint signatures were generated for these runs under the simulated
  custodian setup and lived only for the life of each run.

## Layout

```text
evidence/
  README.md                     — this file (not part of the hash manifest)
  BUNDLE-SHA256-MANIFEST.txt    — SHA-256 for all 57 hashed artefacts
  proof-a/  (11 files)          — Proof A: seal / open / third-party verify
  proof-b/  (17 files)          — Proof B: re-wrap migration
  proof-c/  (12 files)          — Proof C: failure proofs (incl. passport/)
  proof-d/  (7 files)           — Proof D: measurements (both runs)
  proof-e/  (10 files)          — Proof E: local-EVM anchoring (see below)
```

## How to verify the hashes

From this directory:

```sh
sha256sum -c BUNDLE-SHA256-MANIFEST.txt
# expect: all 57 entries OK
```

A matching hash proves the file you hold is byte-identical to the file the
proof runs produced. It does not, by itself, re-run the private code —
see the reproducibility limits stated in the paper and the Proof Annex.

## Proof E — local-chain artefacts only

The `proof-e/` artefacts record **local EVM executions only**: ephemeral
Ganache instances, chainId 1337. The transaction hashes resolve on no
public explorer; **no public-chain anchor was performed**, no Sepolia
transaction exists (the blocked Sepolia attempt is recorded in
`proof-e/route2-sepolia-attempt.json`), and the gas figures are Ganache's
accounting, not mainnet costs. The two anchors ran on **separate**
ephemeral Ganache instances, and the second anchor (the Proof-A
Passport-log root) has **no** raw tx/receipt/block artefacts in this
bundle — only its summary JSON (`anchor2-result.json`) and script
(`anchor2.js`).
