# Proof Annex — NIRVQ–Ethereum Paper

Companion to *Sealing Ethereum's Long-Lived Secrets*. For each executed demonstration: the claim,
the script that ran it, the artefacts in `evidence/`, their SHA-256 hashes,
and the result. **Every artefact hash is recomputable by the reader**:
`cd evidence/ && sha256sum -c BUNDLE-SHA256-MANIFEST.txt` (58 files).
The NIRVQ source repository is private and was **not** needed for any check
in this annex: the demonstrations' inputs, outputs, scripts and logs are
bundled. Claims about the in-tree code that produced them are marked
*asserted — not independently checkable* where they rest on code inspection
alone (the reader can verify artefact consistency, not code provenance).

**Environment (all proofs):** main code tree `nirvq-system-main`
(reference build), `.venv` Python 3.12.3, liboqs 0.16.0 (real-KEM backend
`RealKemBackend` / `VaultKEMBackend`); host AMD EPYC 9D25, 4 shared vCPUs,
~7.7 GiB RAM (shared VM — see Proof D contention note). All data synthetic;
no real keys anywhere. Proofs ran 2026-12-08.

---

## Proof A — Seal → open → third-party Passport verification (Track 23)

**Claim.** An NVQ4/VAULT envelope seals a synthetic validator-keystore-style
backup; the backup opens byte-identical; an independent third-party verifier
process verifies the Ciphertext Passport from public artefacts alone.

**Script.** `evidence/proof-a/proof_a.py` (seal/open) +
`nirvq verify-from-log` (third-party verify, separate process).

**Inputs (bundled).** `original_backup.json` — fabricated EIP-2335-style
keystore (scrypt n=262144, AES-128-CTR, 64-byte fake secret; `TEST DATA
ONLY` markers) + backup manifest embedding the published BIP-39 test-vector
mnemonic (the published BIP-39 test vector actually used in the artefact:
"legal winner thank year wave sausage worth useful legal winner thank year
wave sausage worth useful legal will") as inert text. Plaintext 1,489 B,
SHA-256 `51f23e57…a28cf4`.

**Artefacts & hashes** (`evidence/proof-a/`, manifest in-dir `SHA256SUMS.txt`):

| File | SHA-256 (prefix) | Role |
|---|---|---|
| original_backup.json | `51f23e57…` | plaintext input |
| envelope.bin | `f8dc75ef…` | NVQ4 envelope, 11,984 B |
| opened_backup.json | `51f23e57…` | opened output — identical hash |
| log.jsonl | `00778dfa…` | Passport log (also Proof E anchor input) |
| registry.json / keys.json | — | auditor inputs (unsigned registry, public keys) |
| verify_stdout.txt / verify_stderr.txt | — | auditor output |
| proof_a.py / proof_a_run.log | — | script + run log |

**Result — PASS 3/3.** Seal exit 0 (11,984 B envelope, profile VAULT, epoch 1,
backend `RealKemBackend`, 2 components). Open exit 0, byte-identical
(`sha256sum` match; `cmp` clean). Verify exit 0, **VERIFIED** — chain,
custodian quorum, registry all consistent. Auditor labels carried verbatim:
`Anchor: UNANCHORED`, grade `LOCAL-LOG-SIMULATED-CUSTODIANS`, warnings:
custodian keys unauthenticated, registry unsigned. **The verdict is a
local-log verification with simulated custodians — it is not an externally
anchored verification**, and the paper (§8.1) says so.

## Proof B — Re-wrap migration without decryption (Track 24)

**Claim.** An envelope's header re-wraps to a successor epoch while the
payload is never decrypted; body bytes and opened payload are unchanged;
the Passport records the migration and verifies.

**Script.** `evidence/proof-b/proof_b_rewrap.py`. Path: `nirvq.rewrap.rewrap()`
(service-level equivalent `WiredSealingService.rewrap_object`; code paths
*asserted — not independently checkable* from the bundle).

**Method highlights.** The decryption entry point `open_envelope` was
monkeypatched to raise `AssertionError` during the re-wrap — re-wrap
succeeded anyway (it unwraps the DEK via tag verification only). Payload
SHA-256 `259835a9…5685` before and after; `cmp` on opened payloads clean.

**Result — PASS 11/11 checks.** Header invariants: body ciphertext, body
digest, object id, nonce, profile identical; wrap version, epoch (1→2),
DEK digest, both KEM ciphertexts, anchor ciphertext, header MAC all
changed. Passport log: `seal` (seq 0) + `rewrap` (seq 1, references
successor envelope hash = actual successor hash). Third-party verify:
VERIFIED-LOCAL, SUCCESSOR-BINDING = PASS.
**Caveats (carried into the paper, §8.2):** same-suite epoch rotation only —
no cross-KEM-suite migration API exists in-tree; the wired service path
transiently opens the *successor* inside the boundary (the predecessor body
is never decrypted).

## Proof C — Failure proofs (Track 25)

**Claim.** The system refuses: below-quorum opens, tampered envelopes,
post-burn opens, and tampered Passport logs.

**Script.** `evidence/proof-c/proof_c.py` (+ auditor invocation). Manifest
`MANIFEST.sha256` verified OK after the run.

**Results — all four tests run refused, as required.** Scope: Proof C
never called the `reconstruct_epoch_secret` path; the disclosed F1 burn
defect (paper §§4.4, 9.3), in which that path succeeded for a burned epoch
in the same build, is not covered by these four tests. Positive control:
untampered envelope opens byte-exact first.

| Test | Artefact | Observed refusal |
|---|---|---|
| T1 quorum (2 of 3-of-5) | threshold_blob.bin | `InsufficientShares` raised in the threshold layer before combining; no plaintext produced |
| T2 tampered envelope (final/tag byte flipped, offset 10554) | envelope_tampered.bin | `OpenFailed: ERR-OPEN-FAILED`; no plaintext |
| T3 post-burn (legitimate re-wrap → successor verified → epoch-1 burn, then open original) | envelope.bin / envelope_epoch2.bin | `OpenFailed: ERR-OPEN-FAILED`; epoch-2 successor still opens byte-exact |
| T4 tampered log (one `log_hash` hex char flipped) | tampered Passport bundle | Auditor exit 2, `V-1 FAIL: log_hash mismatch at index 0`; untampered log passes (exit 0, V-1…V-15 all PASS) |

T4 ran without out-of-band pins or anchors (auditor labels the run
UNANCHORED); the V-1 rejection does not depend on pins/anchors.

## Proof D — Measurements (Track 26)

**Claim.** Envelope overhead is constant; seal/open/re-wrap latencies are
KEM-bound at archive sizes.

**Script.** `evidence/proof-d/bench_track26.py`. Method: fresh envelope per
repetition; seal/open/re-wrap timed separately; sizes 1,024 / 16,384 /
262,144 B; 10 reps after warm-up; two runs preserved (Run 1 under parallel
load, Run 2 quieter — headline). Raw data: `raw_results.json`,
`raw_timings.csv` (×3 incl. smoke run).

**Results (Run 2 medians).** Overhead **+10,495 B constant** at all sizes
(identical across all 60 envelopes in both runs). 1 KB: seal 16.74 ms /
open 24.93 ms / re-wrap 43.41 ms. 256 KB: 18.86 / 29.64 / 44.22 ms.
Passport `seal` entry 475 B serialised, payload-independent (+32 B stub).
Run 1 (contended) small-payload medians up to ~4× higher (1 KB re-wrap
168.5 ms) — preserved, not discarded. Reference-implementation numbers on
one shared VM: indicative, not production benchmarks.

## Proof E — Ethereum anchoring (Track 27 + coordinator anchor)

**Claim (as executed).** A Passport root hash can be committed in an
Ethereum-format transaction and verified from chain data. **Chain status:
local EVM execution (Ganache, chainId 1337, ephemeral, single-node) plus
an executed broadcast of the same demo root on the Sepolia public test
network (chainId 11155111). No mainnet anchor was performed.** The
programme-time Sepolia attempt is recorded in
`route2-sepolia-attempt.json` (blocked: all usable faucets required an
account, a mainnet balance, or an interactive browser session); the
founder then funded a fresh address and the broadcast below was executed
and confirmed.

**Scripts.** `evidence/proof-e/anchor.js` (demo root),
`evidence/proof-e/anchor2.js` (Passport-log root).

| Anchor | Payload | Tx hash | Block | Status | Gas | Verification |
|---|---|---|---|---|---|---|
| 1 (demo root) | SHA-256("NIRVQ-ETHEREUM-PAPER-ANCHOR-DEMO") = `0x443af1a3…bcdcde` | `0x5df9109b…f4fea` | 1 | 1 | 21,512 | tx calldata re-read from chain == root |
| 2 (Passport log) | SHA-256 of Proof-A `log.jsonl` = `0x00778dfa…303731` | `0x777ed1d0…2e5f4` | 1 | 1 | 21,500 | calldata == artefact hash; artefact hash recomputable from the bundle by any reader |
| 3 (demo root, Sepolia) | SHA-256("NIRVQ-ETHEREUM-PAPER-ANCHOR-DEMO") = `0x443af1a3…bcdcde` | [`0x53ebd0cf…5d99`](https://sepolia.etherscan.io/tx/0x53ebd0cf740756147cc488ea25c3b935d78467e78e9ff645b5b5caa792fd5d99) | 12292921 | 1 | 14,048 | tx `input` re-read from the public chain == root |

Artefacts: `anchor-result.json`, `anchor2-result.json`, `tx.json`,
`receipt.json`, `block.json`, `verification.json`, `README.txt`, and
`sepolia/sepolia_anchor_result.json` (summary + full receipt/transaction
objects for anchor 3; from `0x3Fa90bE0cbDa31709627dd3c8a600A1967bCe2c7`,
to itself, calldata = the root).
**Labels (mandatory, carried into the paper §8.5):** the two Ganache
transaction hashes resolve on no public explorer; their gas figures are
Ganache's accounting, not mainnet costs (mainnet figures in §6.2 are
schedule-derived estimates); the Sepolia transaction resolves on the
public testnet explorer
([sepolia.etherscan.io](https://sepolia.etherscan.io/tx/0x53ebd0cf740756147cc488ea25c3b935d78467e78e9ff645b5b5caa792fd5d99))
and its 14,048 gas is a real testnet figure — still not a mainnet cost.
Sepolia is a public test network whose ETH is valueless; **no mainnet
anchor was performed**. Finality/reorg behaviour of a real L1 anchor is
analysed in §6.3. **Disclosure:** Proof E's
second anchor (the Passport-log root) has **no** raw tx/receipt/block
artefacts in the bundle — only the summary JSON (`anchor2-result.json`) and
its script — and the two local anchors ran on **separate** ephemeral Ganache
instances (each records block 1 on its own instance).

---

## Claims-audit summary (Track 28)

134 load-bearing claims inventoried across Tracks 01–27:
**60 [sourced] · 31 [estimate] · 26 [executed] · 10 [asserted — not
independently checkable] · 7 [UNSOURCED — excluded from the paper]**.
Excluded: the Pittsburgh/SeQure arXiv ID; any BLS12-381-specific CRQC
costing; institutional mnemonic/HSM/MPC specifics in Track 04; L2 signer
backup/destruction documentation in Track 05 (used only as a documented
*absence*); any "% of archives PQ-vulnerable" figure; the ABSOLUTE depot
Shamir threshold as stated in secondary summaries (design sources do not
state it); one stale cross-reference. 16 cross-track contradictions were
surfaced (C1–C16) and resolved in the paper text per §9.4 — none silently.
Full inventory: `track28/REPORT.md`. Bibliography: 169 entries, 14 flagged
(`track29/REPORT.md`, copied to `REFERENCES.md`).
