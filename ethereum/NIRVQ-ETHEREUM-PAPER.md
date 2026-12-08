# Sealing Ethereum's Long-Lived Secrets

## Post-quantum archive protection for validator, staking and custody infrastructure — without a protocol change

**Author:** NIRVQ Team
**Status:** December 2026. The system described is a **pre-production
reference implementation**. An independent security review package has been
prepared, but it has **never been sent and no firm has been engaged**. Nothing in this paper should
be read as a production-readiness claim.
**Evidence:** The bundled demonstrations (Proofs A–E) are backed by the
accompanying Proof Annex (`PROOF-ANNEX.md`) and evidence bundle (`evidence/`),
whose artefacts are SHA-256-manifested so a reader can check them — by hash
recomputation, log consistency and measurement recomputation — **without
access to the NIRVQ source repository, which is private**. Other results
cited in the paper — the test-suite result, the Gate proofs, NAAS-1 and the
Bitcoin precedent anchor — are asserted from internal records and have **no
artefacts in this bundle**; they are labelled *asserted — not independently
checkable* where they appear. External figures are cited and marked
[estimate] where they are estimates.

**© kaveyjoe**

## Status & Limits (index)

Recurring caveats are stated once here and cross-referred to, not repeated:
(1) NIRVQ is pre-production, with no deployed users or archives; the
independent review package was prepared but never sent, and no firm is
engaged. (2) Gates A/B/C are merged into main (PRs #11/#12/#13,
2026-12-07/08), but custody is single-machine and the custodians are the
project's own simulated operators, not independent organisations; Gate B's
wired-CLI port is still pending. (3) The Ethereum anchoring
demonstration in this paper comprises a local EVM execution (ephemeral
Ganache, chainId 1337) and a broadcast of the same demo root on the
Sepolia public test network (chainId 11155111; tx `0x53ebd0cf…`, block
12292921 — §8.5). Sepolia is a test network whose ETH is valueless; no
mainnet anchor has been performed. (4) The combiner claim
is a specified construction and a plausible conjecture, pending a formal
proof and independent review (§§3, 4.1, 9). (5) Burn and re-wrap are not
retroactive against copies or harvested envelopes made beforehand (§§4.4,
5.5, 9.3), and the F1 burn defect disclosed in §§4.4/9.3 is open.

---

## Abstract

Ethereum has two distinct quantum problems, and they are routinely conflated.
The first is **authorisation**: ECDSA externally-owned accounts expose their
public key the first time they send a transaction, and consensus itself signs
with BLS — both are broken by Shor's algorithm on a cryptographically relevant
quantum computer (CRQC). Two autumn-2026 counts — one blog recount and one
press-covered census, not two peer-grade censuses — put ≈41.9–42M ETH
behind already-exposed public keys, on different denominators (54.7%
outside the staking deposit contract; 54.6% of execution-layer ether)
[estimate]. Fixing that is Ethereum's
protocol problem, and credible work exists: hash-based validator signature
research (LeanSig/leanXMSS), ERC-4337 smart accounts that can verify
Lamport/Winternitz signatures today, and draft native PQ account proposals.

The second problem is **archive secrecy**, and it is this paper's subject.
Its proven instance leads: an Ethereum Foundation programme (ELCIP)
transferred live validator mnemonics via PGP and retained copies in cold
storage. More broadly, the Ethereum ecosystem holds long-lived secret *data* — EIP-2335 validator
keystore backups, EIP-2333 operator mnemonics that regenerate every signing
and withdrawal key, withdrawal-key backups, L2 sequencer and bridge-operator
key archives, release-signing key backups, and legally-mandated compliance
archives. Wherever this material is wrapped, transferred or stored under
RSA/ECC public-key cryptography — PGP-encrypted mnemonic transfers are a
documented, real example — it is exposed to harvest-now-decrypt-later:
copy the ciphertext today, decrypt it the day a CRQC exists, retroactively
and silently. The incumbent archive stack offers no migration path short of
decrypting the crown jewels, and produces no provenance an auditor can check
years later.

We present NIRVQ, a post-quantum data-sealing system, applied to Ethereum's
archive classes: a dual-KEM envelope (ML-KEM-768 + HQC-192) combined with a
threshold-held anchor secret; header-only re-wrap that rotates archives to a
successor epoch under the same suite **without decrypting the payload** (no
cross-KEM-suite migration API exists in-tree); a Ciphertext Passport
carrying portable, replayable provenance; and anchoring of Passport roots —
an earlier, precedent evidence manifest (a different manifest, not this
system's Passport anchoring) was anchored on Bitcoin via OpenTimestamps
(block 979115), and anchoring is designed here for Ethereum, where we
execute an anchoring transaction on a local EVM (ephemeral Ganache,
chainId 1337) and — after the programme's faucet-blocked attempt —
broadcast the same root on the Sepolia public test network, labelling
each exactly what it is; no mainnet Ethereum anchor exists. We execute the paper's central claims: sealing and
re-opening a synthetic validator-keystore backup, Passport verification by a
third party, re-wrap migration, four failure proofs (insufficient quorum,
tampered envelope, post-burn open, tampered log — all refuse), an Ethereum
anchoring transaction executed and verified on a local EVM (ephemeral
Ganache, chainId 1337) and the same root broadcast on the Sepolia public
test network (tx
[0x53ebd0cf…5d99](https://sepolia.etherscan.io/tx/0x53ebd0cf740756147cc488ea25c3b935d78467e78e9ff645b5b5caa792fd5d99),
block 12292921), and performance measurements
(constant 10,495-byte envelope overhead; seal ≈17 ms, open ≈25–30 ms,
re-wrap ≈43 ms at the sizes measured — headline medians from the quieter of
two runs; the bundle preserves a contended run with re-wrap ≈168.5 ms).

We are equally explicit about what does not survive scrutiny. The combiner
has no formal proof and no independent review; Gate A process-separated
custody is implemented and merged (PR #11), but it runs on a single machine
and its custodians are the project's own simulated operators, not
independent organisations, so the threshold the security argument assumes
is not yet realised as independent custody; the strongest honest advice to an
operator *today* is a rehearsed offline Shamir ceremony, not this system.
The paper's claim is narrower and, we argue, the one that matters over a
30-year horizon: the archive gaps — public-key-wrapped backups,
single-algorithm bets, no migration path, no provenance — are real,
demonstrated, and not closed by operational excellence with incumbent tools.

---

## 1. Introduction

### 1.1 Two problems, one adjective

"Quantum risk to Ethereum" is usually discussed as a single problem: quantum
computers break the signatures. That framing hides a second, quieter
exposure. Ethereum's security-critical *data at rest* — the backups and
archives from which keys are regenerated, ceremonies reconstructed, and
audits performed — has its own cryptographic lifetime, and for much of it
that lifetime is measured in decades. A validator mnemonic written down in
2021 must still be secret when the last validator it controls exits; a
custodian's compliance archive must be retained five years *after* the
customer relationship ends, and cannot be re-keyed if it leaks.

The two problems have different shapes. Authorisation failure is active and
forward-looking: a CRQC counterfeits signatures. Archive failure is passive
and retroactive: the adversary copies ciphertext now and decrypts later, and
nobody ever learns it happened. They also have different owners. The
authorisation problem belongs to the protocol and is being worked on there
(§2.3). The archive problem belongs to operators — staking firms, custodians,
L2 operators, client teams — and, as §2 and §9 show, their current tooling
leaves four specific gaps.

### 1.2 What this paper does

- Separates the authorisation and archive problems precisely, with sourced
  exposure figures for the former (§2) and a data-class catalogue for the
  latter (§2.4, §5).
- Restates the NIRVQ construction as verified in its reference build (§4),
  including the honesty sentences its own red team required.
- Maps NIRVQ's tiers to Ethereum's archive classes, including the classes
  it is a *poor* fit for (§5).
- Designs Ethereum anchoring of Passport roots, compares it fairly with the
  Bitcoin/OpenTimestamps route (used for one self-evidence manifest
  timestamped via OpenTimestamps; the system is pre-production, with no
  deployed users or archives), and
  executes the Ethereum variant on a local EVM and on the Sepolia public
  test network (§6, §8).
- Reports executed demonstrations and measurements (§8, Proof Annex), a
  bounded pilot design (§7), and limitations written by attacking the paper
  itself (§9).

### 1.3 What this paper does not claim

NIRVQ does not make Ethereum transactions, accounts, or consensus
quantum-resistant, and nothing here proposes a protocol change. It does not
replace HSMs, remote signers, or MPC custody for live keys — it never enters
the signing path. It is not production software: it is a pre-production
reference implementation whose independent review has not been engaged, and
§9 states the consequences of that without softening them.

---

## 2. The two quantum problems for Ethereum

### 2.1 Authorisation I: ECDSA accounts and exposed public keys

An Ethereum address is the last 20 bytes of `keccak256(pubkey)`. The address
alone reveals nothing — but the first outgoing transaction's signature makes
the full secp256k1 public key recoverable by anyone (`ecrecover`), permanently
and retrospectively. From that moment the account's only protection against a
future CRQC is that no such machine exists yet: with the public key known,
Shor's algorithm recovers the private key in polynomial time.

How much value sits behind exposed keys? Two autumn-2026 counts — one blog
recount and one press-covered census, not two peer-grade censuses —
converge: ≈41.9–42M ETH in sent-from accounts — 34.3% of total
supply; their denominators differ and are stated explicitly: 54.7% of ether
outside the staking deposit contract in one, 54.6% of execution-layer ether
in the other [estimate].
A balance-ranked study of the top-1,000 wallets found 20.5M ETH exposed as a
floor [estimate]; a larger top-1,000 figure is not cited,
because it could not be sourced in this paper's bibliography. Older figures — Deloitte's ">65% of all
Ether" (2021, pre-staking denominators) and a 2026 reconstruction estimating
50–65% — are not comparable as current shares and are not used as headlines.
All censuses count native ETH only; ERC-20 and DeFi value controlled by the
same exposed keys is strictly larger and unquantified, and off-chain-only
signatures (permits, EIP-712) expose keys without an on-chain trace, so every
figure here is a floor.

The same study programme priced the attack: breaking secp256k1 needs on the
order of ≤1,200–1,450 logical qubits / ≤70–90M Toffoli gates under stated
error assumptions [estimate]. Never-sent accounts are not
Shor-exposed; only Grover search against the address hash applies, which is
not a practical threat. ECDSA nonce reuse — a classical, present-day defect —
has yielded only 119 Ethereum keys chain-wide in the measured study and is a
wallet bug, not part of the quantum census.

### 2.2 Authorisation II: BLS consensus signatures

Consensus-layer validators sign with BLS over BLS12-381, chosen because
signatures aggregate: N signatures collapse to one 96-byte aggregate,
verified as a pairing product — a product of pairings (at least two
pairings) equalling the pairing of the aggregate — not a single pairing
check. BLS is pairing-based and equally Shor-vulnerable:
a CRQC derives a validator's secret key from its *on-chain* public key — no
breach or file theft required — and forges attestations and proposals
indistinguishably. Compromise alone is not a slashable offence — slashing requires the
compromised key being *used* to sign conflicting messages; a compromised
key can be used to grief that validator;
beyond 1/3 of stake weight, Gasper's finality assumptions break; at ≥2/3 an
attacker holds a forgeable finality supermajority. We found **no
primary-source BLS-specific CRQC resource costing**, and assert none; the
logical-qubit figures in §2.1 are for ECDSA and must not be transplanted.

Two structural facts matter for this paper. First, signing keys are *hot by
design* — attestations every epoch, stored as EIP-2335 keystores or in remote
signers, with no in-place re-keying. Second, withdrawal credentials bound the
damage of a signing-key break: under 0x01/0x02 credentials a forged exit pays
the validator's own execution address, so signing-key compromise ≠ theft;
under legacy 0x00 credentials the withdrawal key itself is the prize, and its
exposure is conditional — the credentials commit to a hash of the withdrawal
public key (the residual 0x00 cohort was estimated at ~13,394 validators,
1.15%, in January 2025 [estimate]).

The separation that organises this paper: **BLS/ECDSA exposure is an
authorisation failure — active, forward-looking, and the protocol's to fix.
Archive exposure is a secrecy failure — passive, retroactive, and the
operator's to fix.** The mnemonic is the one object that collapses the
separation, because it derives both key families (§2.4).

### 2.3 The protocol's own PQ programme (and its boundary)

Ethereum's authorisation-side responses are real and progressing: hash-based
validator signature research (LeanSig/leanXMSS with STARK aggregation) is a
funded research programme with PQ devnets, though BLS remains live;
EIP-8141 is scheduled-for-inclusion in Hegotá (targeted 2027) and the EF's
stated goal is PQ security before end-2027 — scheduled-for-inclusion is not
a shipped fork commitment; ERC-4337 (Final) makes Lamport/Winternitz-verifying
smart accounts deployable *today* with no protocol change — though every
implementation we found is a self-described unaudited prototype; EIP-7702
(Final, live in Pectra) does **not** by itself provide PQ authorisation, since
its delegation is authorised by secp256k1 `ecrecover` and the EOA key retains
re-delegation authority; native PQ account proposals (e.g. EIP-8141)
remain drafts with target dates, not mainnet features; EIP-8292 is not an
account proposal — it is Post-Quantum Attestation Aggregators, a
consensus-layer proposal. NIST
has finalised FIPS 203 (ML-KEM), FIPS 204 (ML-DSA) and FIPS 205 (SLH-DSA),
published 2024-08-13; HQC was *selected* on 2025-03-11 as the backup KEM —
standardisation pending, not yet a FIPS.

Every one of these mechanisms is a *signature* mechanism. None of them
encrypts an archive. That is not a criticism — it is the boundary this paper
respects: **the protocol programme solves authorisation; the archive problem
remains, and it is not the protocol's job.**

### 2.4 The archive problem: Ethereum's long-lived secret data

The catalogue (condensed):

| Data class | Horizon | Compromise means | Status quo protection |
|---|---|---|---|
| Operator mnemonic (BIP-39 → EIP-2333) | Indefinite — life of all derived validators | Re-derives **every** signing and withdrawal key: total loss, all at once | Offline generation, paper/steel; institutional practice largely undocumented |
| EIP-2335 keystore backups | Validator life + audit tail | Slash / force-exit that validator (cannot redirect 0x01/0x02 withdrawals) | scrypt/PBKDF2 + AES-128-CTR (see below) |
| Keystore passwords | Same as keystores | With the keystore: the signing key in clear | Often plaintext files beside the keystores in unattended setups; the clients differ — Lighthouse and Prysm can read a password file for unattended startup, Teku supports password files or a remote signer, and remote-signer deployments keep keystores in the signer's own store |
| DVT (SSV/Obol) share backups | Validator life | A quorum of shares reconstructs or re-signs for the validator | Operator-held share backups; protection varies and is largely undocumented |
| Remote-signer (e.g. Web3Signer) key stores | Validator life | The signing keys the remote signer holds, in one store | Signer-side keystore/password storage, access-controlled by the signer |
| Withdrawal-key backups | Years–decades, mostly dormant | Pre-conversion: sign `BLSToExecutionChange`, steal all withdrawals | Usually exists only as the mnemonic |
| Slashing-protection DB / EIP-3076 exports | Validator life; needed at every migration | Not secrecy — **integrity**: stale/truncated history → double-signing → slashing. The format has no signature or encryption in its schema | Procedural (stop-first migration, dual DBs) |
| Pre-signed exit messages | **Perpetually valid** since EIP-7044 | Bearer instrument: holder can force-exit (funds still go to the withdrawal address) | One major provider encrypts them to the customer's own GPG/RSA key — a public-key wrap (see §2.5) |
| L2 sequencer / bridge / admin key backups | Life of the chain/config | Upgrade authority, batch submission, bridge control | On-chain roles/thresholds are well documented (L2Beat); how the private material is *backed up* is documented almost nowhere |
| Release-signing key backups (client teams) | As long as old releases are verified | Supply-chain weapon against every verifier | Varies; largely undocumented |
| Compliance / KYC archives | ≥5 years **after** the relationship ends (US BSA; UK/EU AML); cannot be erased in that window; identity cannot be re-keyed | Irreversible identity↔holdings linkage | Institution-side encryption [general practice] |

On EIP-2335 itself, precision matters, because the steelman case (§9.2)
depends on it: the keystore is *purely symmetric* — scrypt (n=262144 in the EIP-2335 test
vectors and the deposit-cli default — a default, not a spec mandate) or
PBKDF2 → AES-128-CTR + a SHA256 checksum that doubles as an offline
password-guessing oracle; the EIP's Security Considerations section is,
literally, "None." (EIP-2335, https://eips.ethereum.org/EIPS/eip-2335).
Grover nominally halves AES-128 to ~64-bit effective —
not practically breakable (Grover is serial and parallelises poorly, and NIST
keeps AES-128 as its Category-1 floor) — but it is a thin 30-year margin when
AES-256 would have cost nothing, and the frozen KDF parameters are frozen in
every archived copy forever. The binding constraint in practice is password
entropy. The keystore's cryptography is *adequate-but-thin*; it is not the
failure point. The failure point is everything around it — above all the
mnemonic, which bypasses the file entirely, and the CRQC fact that even a
perfect keystore buys no safety for the *key inside it*, whose public half is
on-chain.

### 2.5 Harvest-now-decrypt-later, scoped honestly

HNDL against Ethereum archives is real but narrow, and the paper scopes it to
where it actually applies: material that is **digitised and wrapped in
public-key cryptography**. The documented exemplar is not hypothetical: an
EF programme (ELCIP) transferred live validator mnemonics via PGP and
retained copies in cold storage . Add RSA/ECC-wrapped backup
exports, GPG-delivered pre-signed exits (§2.4), and TLS-recorded key
ceremonies (TLS 1.2 RSA key transport worst; (EC)DHE sessions remain
Shor-breakable per recorded session). Retention clocks guarantee the overlap:
MiCA requires 5 years (extendable to 7), other regimes 8–10; validator
mnemonics live for the validator's whole active life plus exit and sweep
tails; wind-down archives outlive the firm.

The honest counterweight, stated once and carried through the paper: the
*default* paths are not the vulnerable ones. A keystore is symmetric and
Grover-only; a paper mnemonic produces no ciphertext at all; rotation, exit
and withdrawal decay much archived value. The vulnerable set is the exception
path — digitisation and transfer moments — and there is no public census of
it; we claim none. Adversaries are also broader than signals-intelligence
collectors: criminal exfiltrators of self-labelling "encrypted seed backup"
files, departing insiders who need only *retain* ceremony records, and lawful
successors and litigants who inherit archives with their ciphertext intact.

On timelines, we cite elicitation, not prophecy: the Global Risk Institute /
evolutionQ Quantum Threat Timeline puts a CRQC (RSA-2048 in 24 h) at 28–49%
within 10 years and 51–70% within 15 years in its 2025 edition (26 experts)
[estimate]; NIST IR 8547 deprecates RSA/ECC after 2030 and disallows them
after 2035. Archives created today routinely expire inside that window. §9.1
gives the red team's reply — timelines have slipped for two decades — in full.

---

## 3. Threat model

**Assets.** The data classes of §2.4, at rest and in backup transit. Live
signing keys are explicitly *out of scope*: NIRVQ never enters the signing
path, and §5 marks hot keys a poor fit by design.

**Adversaries.** (A1) Bulk collectors recording ciphertext today for future
decryption (HNDL). (A2) Criminal exfiltrators who obtain archive copies by
ordinary breaches, insider action, or inherited leak corpora. (A3) A future
adversary with a CRQC, against whatever A1/A2 collected. (A4) A malicious or
compromised insider at the operator or a custodian. (A5) A coercive/legal
successor who lawfully obtains archives — relevant to provenance and burn
semantics, not to confidentiality promises we cannot keep.

**Security goals.** (G1) Confidentiality of a sealed archive unless **all
three** legs fail: a random per-object DEK is wrapped by a combiner-derived
KEK (HKDF over ML-KEM secret ‖ HQC secret ‖ anchor secret, context-bound),
so confidentiality holds if at least one of the three legs remains secret
(the combiner claim, §4.1 — a specified construction and a plausible
conjecture pending proof or independent review, with its
operational-correlation caveat stated there and in §9).
(G2) Migration without plaintext exposure when a component is weakened.
(G3) Provenance: a third party can replay what happened to an archive —
sealed, re-wrapped, anchored, burned — without trusting the operator or
NIRVQ. (G4) Fail-closed behaviour: below-quorum, tampered, or post-burn
material refuses to open (executed, §8.3). (G5) End-of-retention revocation
whose semantics are stated exactly (service-level revocation, **not**
erasure against pre-copied material).

**Non-goals.** Protection of live keys; defence against an adversary who
compromises the sealing host *during* a seal/open operation (the sealing
process transiently holds unwrapped epoch material — §9); availability
against quorum loss, which is permanent archive loss by design (§9);
any change to Ethereum itself.

---

## 4. The NIRVQ construction (as verified in the reference build)

### 4.1 The NVQ4 envelope and the combiner

Every object is sealed once into an NVQ4 envelope. The payload is encrypted
under a random data-encryption key (DEK); the DEK is wrapped by a
key-encryption key (KEK) derived by a combiner over three inputs: an **ML-KEM-768** shared secret, an **HQC-192** shared
secret, and a 32-byte per-epoch **anchor secret** held under threshold
custody, combined via HKDF-SHA-384 with context binding. The pattern is the
established KEM-combiner construction (GHP18); we claim no novelty for the
combiner itself (§10). The design claim is AND-survival of the wrap: any one
KEM family may fall without exposing the DEK. Two qualifications are part of
the claim, not footnotes to it. First, the leg in which *both* KEMs are
broken and confidentiality rests on the anchor alone (A-EXT) is graded in our
own framework **"Specified, not Demonstrated"** and has been endorsed by no
independent reviewer; a silently copied anchor share is undetectable by
construction (residual R-ACSP-1). Second — the sentence the red team
required, verbatim in substance: *the combiner's inputs are mathematically
independent but operationally correlated: Gate A process-separated custody
is implemented and merged (PR #11), so the anchor secret and both KEM epoch
keys are held by separate custodian processes — but all on one machine,
under one operator, with custodians that are the project's own simulated
operators, so a single-machine compromise — not three independent failures
— remains sufficient to recover the DEK.*
Measured status of the components: subset-refusal is demonstrated by the
system's own attack tests (NAAS-1: 22/22 adversarial cases rejected as
expected in the earlier verification campaign); that demonstrates this
implementation refuses incomplete component sets, not that the construction
is provably secure. It has no formal proof.

Standardisation status, stated exactly: ML-KEM is FIPS 203. HQC is **not** a
FIPS standard — it is a NIST-selected backup whose standardisation is
pending — and in this build its leg is the liboqs 0.16.0 reference
implementation, with key generation using an in-tree seeded-RNG workaround
for liboqs's derandomised HQC interface; HQC key entropy is therefore bounded
by that seed's provenance, which has not been independently assessed.

### 4.2 Re-wrap: migration without decryption

When an algorithm is weakened, revoked, or superseded, an envelope's header
is re-wrapped under a successor epoch: the DEK is unwrapped through tag
verification only (the in-tree path performs **zero body decryption** —
Proof B's log records that the body was hashed for a digest check but never
decrypted), and
re-wrapped under the new epoch's keys. The payload ciphertext is
byte-identical before and after; it is never decrypted. Backward re-wrap is
forbidden, and an epoch may not be burned while it has unverified live
successors. §8.2 executes this and proves the zero-decryption property by
sabotaging the decryption entry point during the re-wrap.

### 4.3 The Ciphertext Passport and anchoring

Each envelope carries a Passport: an append-only, hash-chained record
(HMAC-SHA-384 chain with Merkle checkpoints) of its lifecycle — seal,
re-wrap, checkpoint, burn. Checkpoints are anchored externally. The
precedent anchor is **Bitcoin via OpenTimestamps**: an earlier reference
evidence manifest — a different manifest, not this system's demonstrated
Passport anchoring — is committed in **Bitcoin block 979115**, and §6 designs
the Ethereum anchor as a second sink for the same checkpoint payload, with
§8.5 executing it on a local EVM and broadcasting the same demo root on
the Sepolia public test network. Verification is third-party: an auditor
with the envelope, the log, the public-key roster and a registry view —
no live NIRVQ service, no repository access — verifies the hash-chain
linkage and the threshold countersignatures. The HMAC chain itself can be
verified only by a party holding the HMAC key, and any key holder can forge
it, so HMAC-chain verification is not a no-secrets auditor step (§5.3 gives
the protocol; §10 concedes the point). The measured distinction that matters: an
*unsigned* registry view is caller-asserted — tampering with it is accepted
but evidence-graded as such, and a stale view presented as current is
rejected — while a *signed* registry view rejects the same tampering at
load, and a signed view presented without the publisher key is refused
outright. Passport countersigning in the current build is a multisignature
of simulated custodians, not a deployed threshold scheme; the design target
(threshold PQ countersignatures) is labelled design, not build, wherever it
appears.

### 4.4 Epoch keys, governance, and burn

Epoch keys are generated by a Pedersen DKG with Feldman commitments
(epoch-key threshold 4-of-7 in the reference configuration; the Proof-C
execution used a 3-of-5 test instance — thresholds in this paper are always
named with their subsystem, because the system has several and conflating
them is an error). Threat-feed revocation — a curator artefact validated
against a pinned constitution at 7-of-9 — triggers successor-epoch creation
and fleet re-wrap; a headline alone (rumour class) blocks new seals
precautionarily and migrates nothing. Beacon gating uses an ML-DSA-87
stand-in for the not-yet-available BLS component. Epoch keys are in-memory
only by default (decision G6); an opt-in persistence core (per-epoch backup
KEK, itself 3-of-5 threshold-shared) was built and verified (proof 8/8,
regression 139/139); Gate B's core is **merged into main as PR #12**,
opt-in and default-off, but its **wired-CLI port is still pending** — §9
carries the operational consequence. Epoch burn,
after successor verification, destroys epoch material and refuses further
operations on that epoch through the service's envelope path. The Bitcoin
programme's failure proofs found a defect in this area: in the build first
tested, after an epoch burn, `reconstruct_epoch_secret` for the burned
epoch **succeeded**, because burn state never propagated to the F1 epoch
record; the envelope still would not open through the service (the anchor
secret alone is insufficient), and the custodians were simulated. That
defect has since been **fixed and re-proved**: burn outcomes now propagate
to the F1 record and destroy its shares and backup keys at burn time, and
the failure-proof suite re-run against the fixed build refuses post-burn
reconstruction (17 of 17 cases pass; Bitcoin paper, Annex P-32 post-fix
re-run; fix carried as PR #14, branch
`fix/f1-burn-state-propagation-2026-12-08`, unmerged at publication).
Burn claims remain scoped to the paths the proofs exercised (§9.3);
§3/G5 states its exact
semantics — service-level revocation, never erasure against copies made
before the burn, and share destruction is attested, never provable. A
closing epoch whose shares cannot all be accounted for is filed
RETIRED-WITH-UNACCOUNTED-SHARES, never BURNED.

### 4.5 The ABSOLUTE tier

For the smallest, highest-value secrets, ABSOLUTE seals under a true
one-time pad: information-theoretic confidentiality **only** under the
Shannon conditions — pad at least as long as the data, truly random, never
reused, kept secret — stated in full wherever the tier's strength is claimed.
Pad shares are distributed across five depots, one share each, in separated
jurisdictions, with layout validation refusing co-location; the tier enforces
in code a cumulative declared-value cap of USD 250,000 per estate, checked
at seal time (seals made *without* a declared value sit outside that
accounting — a documented, test-asserted limitation, not a workaround).
Present reality, stated as plainly: **no depot network is deployed, the
reconstruction threshold is not specified in the design sources and is
not assumed here, pad entropy in the current build is `os.urandom`
rather than an assessed QRNG — so Shannon condition two is not met by the
tier's own standard — and ABSOLUTE has never been exercised in a
verification run.** §5 and §9 draw the consequence: the tier is a design
with enforced guard-rails, justified today only for a bounded, honestly
declared, rarely opened tranche — not an institutional default.

### 4.6 Verified status of the whole

The fixed-tree test suite stands at **2,584 passed / 0 failed / 0 errors /
164 skipped** — with one disclosure that always travels with the number: the
DD25-CC2 seal/burn race test **hangs** and was deselected for that run; the
underlying deadlock in the sealing service was observed on pristine main and
is **not fixed**. Gates A, B and C are **merged
into main**: Gate A (separate-process custody) as PR #11, Gate B (G6
persistence core) as PR #12, and Gate C as PR #13, merged 2026-12-07/08
(proofs 6/6 and 8/8, demos 2/2 each for Gates A/B). The true residuals are
narrower: Gate B's wired-CLI port is still pending; custody remains
single-machine, single-operator, with the project's own simulated
operators rather than independent organisations, a cleartext
0600 file key store and a configuration-only, untested PKCS#11 seam that
fails closed. The independent-review package (Gate D) is complete — its
code manifest re-verified 142/142 hashes — but has never been sent and no
firm has been engaged. These
facts bound every claim in §§5–7.

---

## 5. Applying NIRVQ to Ethereum's data classes

### 5.1 Tier mapping

| Data class | Tier | Retention | Migration cadence |
|---|---|---|---|
| EIP-2335 keystore backup sets | NVQ4 standard | Validator life + exit/withdrawal + audit tail | Re-wrap on revocation; review at epoch rotation |
| Keystore passwords | As keystore backups | Same as keystores | Sealed with the keystore set |
| Pre-signed exit messages | NVQ4 standard | Perpetually valid (EIP-7044) | Sealed at creation; re-seal on rotation |
| DVT (SSV/Obol) share backups | NVQ4 standard | Validator life | Re-wrap on revocation; new seal on share refresh |
| Remote-signer key stores | NVQ4 standard (backups only) | Validator life | Backup-job sealing on schedule |
| Operator mnemonics (EIP-2333 roots) | NVQ4 standard; ABSOLUTE only for a bounded ≤cap tranche (§4.5) | Effectively indefinite | NVQ4: priority-first re-wrap. ABSOLUTE: none — fresh-pad re-seal only on suspected compromise |
| Withdrawal-key backups | As mnemonics | Until all derived validators exited + claimed + audit tail (years–decades, mostly dormant) | As mnemonics |
| Slashing-protection DBs (EIP-3076) | **Poor fit live**; NVQ4 for exported snapshots only | Validator life; post-exit until finality + dispute window | Snapshot at client migration / host move — not on the crypto cadence |
| Deposit / validator lifecycle records | NVQ4 standard | Years–decades; deposit provenance indefinite | Batch re-wrap on revocation |
| L2 sequencer / bridge admin key **backups** | NVQ4 standard | Life of the configuration; superseded keys until on-chain rotation is final + dispute window | Re-wrap on revocation; **new seal** on every rotation (rotation ≠ re-wrap) |
| Release-signing key backups | NVQ4 standard (ABSOLUTE only for a small offline master tranche) | As long as old releases are verified — effectively unbounded | Priority re-wrap on revocation; re-seal on succession |
| EF / infra operational archives | NVQ4 standard | Per policy — years; historical subset indefinite | Batch re-wrap |
| Exchange / custodian compliance archives | NVQ4 standard | Legally mandated 5–10 years + litigation holds | Automated batch re-wrap on revocation |

The reasoning in one paragraph per hard case. **Mnemonics** are the best
*technical* ABSOLUTE fit — tens of bytes, offline, dormant, total-loss — and
the worst *institutional* fit: one root derives every current and future
validator (under the pre-MaxEB picture, 100 validators at 32 ETH =
3,200 ETH under one root; since EIP-7251/MaxEB, 0x02 compounding
credentials allow up to 2,048 ETH per validator, so one root can control
far more), so any real estate
exceeds the $250k declared cap by a wide margin, and under-declaring
to fit the cap is the same failure as not declaring. NVQ4 is therefore the
default even here. **Slashing-protection data** is the integrity case:
sealing a snapshot buys confidentiality and Passport provenance, but the
catastrophic axis is *freshness* — restoring a stale sealed snapshot
re-opens the double-signing window — so the fit is snapshot-only, at
migration moments, never the live database. **Hot keys** — validator signing
keys in the signing path, live sequencer keys — are not a NIRVQ class at
all: they must stay hot, NIRVQ fails closed by design, and only their
*backups* are sealed.

### 5.2 The L2 archive gap the mapping rests on

The L2 row deserves its evidence. Across the major L2s, the *public* layer
is excellently documented — L2Beat records signer addresses, thresholds,
delays and exit windows for each system. The *private* layer is documented
almost nowhere: how the corresponding key material is backed up, where, and
how its destruction is proved on rotation. On-chain rotation is clean
everywhere we looked; off-chain destruction attestation exists nowhere we
looked, so the set of ever-valid keys grows monotonically across HSM/KMS
versions, node-config artefacts and signer backups over a 10–30-year
horizon. Proof archives are split the same way: verification keys and
prestate hashes are small and pinned, while proving-system setup material
and trace archives are large, cloud-held, and retention-unspecified — a
verifier in 2040 may be unable to re-prove or re-dispute old batches. And
sunset concentrates rather than ends the risk: one major zkEVM's wind-down
collapsed bridge-state authority to a single 1/1 signer EOA, and no major
L2 we surveyed publishes a wind-down key escrow or destruction plan. This
is a provenance-and-lifecycle gap, not a cipher gap — which is precisely
the shape of problem §4.3's Passport exists for. (claims tagged [documented] / [not documented] in the underlying research).

### 5.3 Passport-for-Ethereum: the auditor's protocol

An auditor — a custodian's regulator, an L2 security council, a staking
client — verifies a sealed archive as follows (following the
in-tree `verify_from_log` flow):

1. **Out-of-band setup.** Obtain the envelope, the Passport log, the
   public-key roster and the registry view; pin custodian/witness keys and
   the registry publisher key out of band; use the auditor's *own* chain
   nodes and clock. No secrets, no live NIRVQ service, no repository.
2. **Load-time refusals.** A signed registry view without its publisher key
   is refused; a signed view whose tampering is detected is rejected at
   load (§4.3).
3. **Log-intrinsic checks.** Verify the hash-chain linkage, the Merkle
   checkpoints and the threshold countersignatures; HMAC-chain verification
   is by a key-holding party only (any key holder can forge the chain), so
   a no-secrets auditor does not replay the HMAC chain. Any flipped record
   fails integrity at its index (executed, §8.3/T4 — tamper-detection
   against a fixed key holder).
4. **Registry-dependent checks** under the freshness bounds (24 h / 1 h);
   a stale view presented as current is rejected.
5. **Anchor checks.** For each checkpoint anchor: recompute the root from
   the log, then confirm it on the anchor chain — for Ethereum, read the
   committed root from a **finalised** block via the auditor's own node
   (§6.3); for Bitcoin, verify the OpenTimestamps proof. The verdict is
   reported with its evidence grade and its mandatory non-conclusions: an
   anchor proves a hash existed by a time — not authorship, not content,
   not completeness, not availability (§6.4).

### 5.4 Custody topology: the ladder, honestly rung

| Rung | Topology | Status |
|---|---|---|
| (a) Reference build (pre-merge baseline) | Custodians simulated in one process, one host; epoch keys in memory; signing keys in a cleartext 0600 file store | **Superseded as the shipped state by the Gate A merge (PR #11); retained as the pre-merge baseline — single point of failure by construction** |
| (b) Separate processes, one host | Custodian OS processes over Unix sockets (HMAC + Ed25519-signed responses), coordinator holds no shares; G6 threshold-persisted epochs | **Implemented and merged into main (Gate A, PR #11; Gate B core, PR #12, opt-in/default-off) — still single machine/operator; custodians are the project's own simulated operators, not independent organisations; G6's wired-CLI port is still pending** |
| (c) Multi-machine | One custodian per host/site over an authenticated network channel | **Roadmap — not built; no network transport exists in Gate A** |
| (d) Multi-organisation + HSM | Custodians in different organisations, shares HSM-resident via PKCS#11, out-of-band ceremony | **Roadmap — not built; PKCS#11 is configuration-only, untested, fails closed** |

For a staking operator the consequences are concrete: rung (a) bars sealing
long-lived exit/withdrawal material at all; rung (b) still requires the
operator to supply the out-of-band key-pinning ceremony (built-in pinning is
trust-on-first-use), geographic share separation (the software enforces
none), and restore drills. And the failure mode that must be said in the
main text, not a footnote: **quorum loss is permanent archive loss, by
design. There is no fallback and no backdoor.** Over a 20–30-year archive
life, that availability risk is the price of the confidentiality claim, and
§9 weighs it against the CRQC risk it buys down.

### 5.5 Lifecycle: thirty years, worked

Policy, not mechanism: archive epochs are long (2 years in the worked
configuration) in place of the reference build's 30-day cadence. The
lifecycle is seal → monthly anchored checkpoints → scheduled epoch rotation
→ custodian re-sharing at epoch boundaries → event-driven migration →
end-of-retention burn. The event-driven case, worked: a 2036
headline claims an HQC break — rumour class: new seals block
precautionarily, nothing migrates. Independent confirmation produces a
7-of-9 curator revocation artefact validated against the pinned
constitution; successor epochs are created; the fleet (≈19,800 objects in
the worked example) is re-wrapped with **zero payload decryptions**; the
REWRAP evidence is anchored; only then are the HQC-192 epochs burned.
Re-wrap is not retroactive: it does not protect already-harvested copies of
old envelopes, which remain exposed to whatever the old epoch's legs
eventually suffer. A
validator exit starts its retention clock and its records are sealed and
anchored *before* the operational keys retire; a signing-key compromise is
handled by emergency witness-key rotation with the exposure window stated,
not declared "resolved"; suspected epoch-material compromise invokes the
full revocation → re-wrap → burn machinery. At end of retention the burn
machine runs its full ceremony; objects under legal stay are re-wrapped
out first; the closing epoch in the worked example ends
RETIRED-WITH-UNACCOUNTED-SHARES under exactly that label, and the final
compliance package makes no erasure claim.

### 5.6 Integration patterns (patterns, not integrations)

Thirteen patterns, each specified by insertion point, data flow, and what
the operator does and does not change. The archetypes:
**seal-at-creation** (deposit-cli / Wagyu keygen output sealed as it is
written); **backup-job** (validator-client keystore backups and EIP-3076
snapshot exports sealed on schedule, composed into a migration bundle with
an explicit never-run-two-signers warning); **ceremony bundle** (sequencer,
bridge-admin and guardian key ceremonies; per-owner multisig material,
never pooled); **archive-behind-custody** (NIRVQ as the archive layer
*behind* HSM/KMS estates and MPC custodians, for their recovery and
ceremony material — it holds no shares, signs nothing, authorises nothing,
and replaces none of them); and **release provenance** (offline
release-signing key backups with fingerprint-verification drills). No
integration, partnership or endorsement is claimed for any named tool or
team; these are patterns an operator could adopt unilaterally.

---

## 6. Anchoring to Ethereum

### 6.1 Why a second anchor

The precedent anchor — an earlier, different evidence manifest, not this
system's demonstrated Passport anchoring — is Bitcoin/OpenTimestamps
(block 979115):
approximately free at the margin, maximally conservative, with hour-level
timestamp precision and ~60 minutes to six confirmations. An Ethereum anchor
buys different properties: explicit finality in ~13 minutes, EVM-native
verifiability (the auditor's existing node infrastructure reads it), and
composability for on-chain consumers. Neither dominates; §6.4 gives the fair
comparison, and the design dual-anchors.

### 6.2 Mechanisms and costs

Costs below are computed from the protocol gas schedule (intrinsic 21,000;
calldata 16 gas/non-zero byte, 4 per zero byte, EIP-2028; LOG 375 + 375/topic
+ 8/byte; fresh SSTORE 22,100 cold) — arithmetic on sourced constants, with
contract-exact figures marked [not yet measured]:

| Mechanism | Gas (schedule-derived) | Notes |
|---|---|---|
| Root in calldata to an address | ~22,280 (EIP-7623 all-non-zero-byte floor binds; the actual Passport root has a leading zero byte, so its floor is 22,250) | Cheapest; root recoverable from the tx forever while history is served |
| Event log via a minimal anchor contract | ~23,000–24,500 [not yet measured] | Root in log data/topics; the recommended default (§6.5) |
| Anchor contract: store + emit (append-only) | ~45,000–47,000 [not yet measured] | Required only where on-chain *contracts* must read roots |

No dollar conversion is stated: the ETH price input previously used here
($1,450) was uncited and below this paper's own November-2026 sources
(≈$1,659–$1,726), so the dollar range is deleted rather than recomputed on
an unsourced input. The event-log and store+emit gas ranges above are
schedule-derived only and are marked [not yet measured]. Our executed local-EVM anchor used
21,512 gas (string root) and 21,500 gas (Passport-log root) — Ganache's
accounting, **not** a mainnet figure, and the paper never presents it as one
(§8.5). The same demo root broadcast on Sepolia used 14,048 gas — a real
public-testnet figure, and likewise not a mainnet figure (§8.5). L2 anchoring costs < $0.01 via blob inclusion, but a sequencer's
confirmation is a single-operator promise: an L2 anchor becomes a real
anchor only when its batch sits in an L1-finalised block (and optimistic
state finality adds a 7-day challenge window); blobs alone are never an
anchor — they are pruned in ~18 days.

### 6.3 Finality discipline

An Ethereum anchor has three states, and the Passport records which one it
is in: **included** (in a block, ~12 s — reorg-exposed), **anchored** (the
block is finalised by Casper FFG — justification ≈1 epoch, finalisation ≈2
epochs, ~13 minutes — after which reversal requires ≥1/3 of stake to be
slashed), and only the second may be called anchored. The verification
protocol (§5.3) binds the block hash, gates on finalisation, and runs a
re-check/re-anchor loop with an explicit PENDING_FINALITY state for
checkpoints whose anchor has not finalised. This is the Ethereum-specific
addition to the existing anchor checks; the Bitcoin anchor's discipline
(confirmation depth) is different in kind, not in rigour.

### 6.4 What an anchor does not prove — and the fair comparison

An anchor proves that a hash preimage existed by a time. It does **not**
prove authorship, content, validity of the sealed data, completeness
(nothing about omitted checkpoints), exact creation time, uniqueness, or
continued availability. Commitments must therefore be signed and salted, and
the salt discipline is part of the protocol, because a public anchor also
*leaks*: that an archive existed, its cadence, and timing correlation —
mitigated by salted, fixed-cadence batched roots, not eliminated.

| | Bitcoin / OpenTimestamps | Ethereum (this design) |
|---|---|---|
| Marginal cost | ≈0 (calendar aggregation) | Schedule-derived gas only; no $ figure stated (§6.2) |
| Time to strong assurance | ~60 min (6 conf.), hour-level precision | ~13 min to finalisation, block-exact |
| Verifiability | OTS proof + any Bitcoin node | Auditor's own Ethereum node; EVM-composable |
| Failure modes | Calendar availability; fee spikes delay aggregation | Gas volatility can price out cadence; pre-finality reorgs (§6.3) |
| Track record | Precedent only: an earlier, different manifest anchored via this system (block 979115) | Executed on a local EVM and on the Sepolia public test network (§8.5); mainnet not performed |

### 6.5 Recommendation

Keep Bitcoin/OTS primary. Add L1 event-log anchoring of batch Merkle roots
as the second anchor; reserve store+emit for roots that on-chain contracts
must read; treat L2 anchors as provisional checkpoints rolled into the next
L1/Bitcoin anchor. One internal disagreement is recorded rather than
resolved silently: the anchoring red team argues storage-first
for long-term retrievability, since log/calldata retrieval depends on
history-serving nodes; the design tracks argue log-first on cost. The
pilot (§7) is where that gets settled with operating data.

---

## 7. Deployment and pilot design

A bounded 90-day design-partner pilot, structured as the
substance of a signed design-partner LOI (the project's G-0 gate is two
such LOIs). **Scope:** one closed archive class only — a retired-validator
keystore backup set (EIP-2335 keystores + password records + an EIP-3076
export) with its withdrawal records, NVQ4 tier. **Hard rule: test archives
only, synthetically generated; never production keys.** Offering or
discovering production material is kill criterion K1 and stops the pilot
immediately. The partner provides the test archive with a signed inventory,
single-machine infrastructure, named custodian/governance role-holders, an
independent verifier (IV) function, its G6 persistence decision in writing,
and written risk acceptance of the pre-production limits (single-machine
custodians, cleartext file key store, untested PKCS#11, the disclosed
DD25-CC2 deadlock). **Phases:** scoping (1–10) → deployment and first-item
proof (11–25) → sealing batches, each IV-verified before the next begins
(26–60) → drills: restore-from-quorum, re-wrap with byte-identical payload,
epoch burn (61–80) → evidence-pack handover and a pack-alone re-check —
the IV re-verifies everything from the pack after the pilot service is shut
down (81–90). **Success** is seven measurable IV-verified criteria, from
100% inventory sealed to the pack-alone re-check passing. **Kill criteria**
(ten) include any below-quorum open (K2), any accepted forgery (K4), anchor
failure (K5), and scope pressure toward production data (K10); any stop
still produces a terminated-pilot evidence pack and a joint report, and
neither party may represent a killed pilot as a success.

---

## 8. Executed demonstrations

All demonstrations ran against the real reference code (liboqs 0.16.0,
Python 3.12.3) on synthetic test data only. Full scripts, logs and artefacts:
Proof Annex + `evidence/`. Environment for the measurements: AMD EPYC 9D25,
4 shared vCPUs, ~7.7 GiB RAM — a shared, contended VM; a second,
quieter run is the headline and the contended first run is preserved in the
bundle as contention evidence.

### 8.1 Proof A — seal, open, third-party verify (PASS, 3/3)

A fabricated EIP-2335-style keystore plus a backup manifest carrying the
published BIP-39 test-vector mnemonic (test data; no real keys) — 1,489
bytes — was sealed under NVQ4/VAULT (real-KEM backend) into an 11,984-byte
envelope; opened back byte-identical (SHA-256 match both sides); and its
Passport was verified by the third-party verifier in a separate process
from only the log, public keys, envelope and registry: exit 0, **VERIFIED**.
The auditor's own labels on that verdict are part of the result:
`UNANCHORED`, grade `LOCAL-LOG-SIMULATED-CUSTODIANS`, with warnings that the
keys were unauthenticated and the registry unsigned — a local-log
verification, honestly graded, not an externally anchored one.

### 8.2 Proof B — re-wrap migration (PASS — 11 recorded steps: A1–A5 core + B1–B6 wired)

A sealed payload was re-wrapped from epoch 1 to epoch 2 through the in-tree
re-wrap path (`nirvq.rewrap.rewrap`; service-level `rewrap_object`). To
prove the no-decryption property rather than assert it, the decryption entry
point was monkeypatched to raise during the re-wrap — the re-wrap still
succeeded: it unwraps the DEK through tag verification only and performs
zero body decryption (the body was hashed for a digest check but never
decrypted). Header invariants held (body ciphertext, body digest, object
id, nonce, profile identical; wrap fields all changed); the opened payload
is byte-identical (SHA-256 `259835a9…` before and after, `cmp`-verified);
the Passport log records `seal` (seq 0) and `rewrap` (seq 1) with the
successor-envelope hash matching, and third-party verification returned
VERIFIED-LOCAL with SUCCESSOR-BINDING = PASS. Caveat carried: the migration
exercised is an epoch rotation under the same suite — **no cross-KEM-suite
migration API exists in-tree**, and the wired path's successor check
transiently opens the *successor* inside the boundary by design (the
predecessor body is never decrypted).

### 8.3 Proof C — failure proofs (all refuse, as required)

Positive control first: the untampered envelope opens exactly, so the
refusals are meaningful.

| Test | Operation | Result |
|---|---|---|
| T1 Insufficient quorum | Open presenting 2 of a 3-of-5 threshold key service | **Refused** — `InsufficientShares` raised before combining; no plaintext |
| T2 Tampered envelope | Open a copy with the final (tag) byte flipped | **Refused** — `OpenFailed: ERR-OPEN-FAILED` |
| T3 Post-burn open | Burn epoch 1 via the legitimate path (re-wrap → successor verified → burn), then open the original envelope | **Refused** — `OpenFailed`; the epoch-2 successor still opens exactly |
| T4 Tampered Passport log | Independent auditor on a copy with one `log_hash` character flipped | **Rejected** — auditor exit 2, V-1 FAIL, "log_hash mismatch at index 0" (the untampered log passes, exit 0) |

None of the four negative tests run here unexpectedly succeeded. Scope:
Proof C never called the `reconstruct_epoch_secret` path; the F1 burn
defect (§§4.4, 9.3) — in which that reconstruction path succeeded for a
burned epoch in the build first tested, since fixed and re-proved — is
not covered by, and does not contradict, these four tests. T4 ran without pins/anchors (the
auditor's UNANCHORED label applies); the V-1 integrity rejection does not
depend on them.

### 8.4 Proof D — measurements

Median of 10 timed repetitions after warm-up (Run 2; raw per-run data for
both runs in the bundle):

| Payload | Seal | Open | Re-wrap | Envelope | Overhead |
|---|---|---|---|---|---|
| 1,024 B | 16.7 ms | 24.9 ms | 43.4 ms | 11,519 B | +10,495 B (1024.9%) |
| 16,384 B | 17.3 ms | 28.2 ms | 43.0 ms | 26,879 B | +10,495 B (64.1%) |
| 262,144 B | 18.9 ms | 29.6 ms | 44.2 ms | 272,639 B | +10,495 B (4.0%) |

Envelope overhead is a **constant 10,495 bytes** (VAULT profile) at every
size — identical across all 60 envelopes in both runs — so cost is a
fixed per-object tax, dominated by the KEM ciphertexts, and latency is
KEM-bound: 256× the data moves seal time by ≈2 ms. A Passport `seal` entry
is 475 bytes as serialised, payload-independent. The contended first run
gave small-payload medians up to ~4× higher (1 KB re-wrap: 168.5 ms) with
identical sizes — the honest spread of a shared VM, preserved in the data.
These are reference-implementation numbers on one machine: indicative, not
production benchmarks.

---

### 8.5 Proof E — Ethereum anchoring (local EVM execution + Sepolia public-testnet broadcast; no mainnet anchor was performed)

On a local Ganache chain (chainId 1337, ephemeral): (i) the demo root
SHA-256("NIRVQ-ETHEREUM-PAPER-ANCHOR-DEMO") = `0x443af1a3…` was committed as
transaction calldata — tx `0x5df9109b…`, block 1, status 1, **21,512 gas** —
and re-read from the chain with calldata matching the root exactly;
(ii) the Proof-A Passport log's SHA-256 (`0x00778dfa…`) was committed the
same way — tx `0x777ed1d0…`, block 1, status 1, **21,500 gas**,
calldata verified against the artefact, whose hash any reader can recompute
from the bundle. Both are **local-chain executions**, labelled as such in
every artefact; the gas figures are Ganache's accounting and are never
presented as mainnet costs (§6.2's mainnet figures are schedule-derived
estimates). The same demo root was subsequently broadcast on a public
chain: on **Sepolia** (chainId 11155111), transaction
[0x53ebd0cf740756147cc488ea25c3b935d78467e78e9ff645b5b5caa792fd5d99](https://sepolia.etherscan.io/tx/0x53ebd0cf740756147cc488ea25c3b935d78467e78e9ff645b5b5caa792fd5d99),
block 12292921, status 1, **14,048 gas**, sent from
`0x3Fa90bE0cbDa31709627dd3c8a600A1967bCe2c7` to itself with the root as
calldata — re-read from the public chain with `input` matching the root
exactly (`evidence/proof-e/sepolia/sepolia_anchor_result.json`).
Provenance, stated plainly: during the programme a public Sepolia anchor
was attempted and **blocked** — every usable faucet required an account, a
mainnet balance, or an interactive browser session, and no Sepolia
transaction was made then (`route2-sepolia-attempt.json`); afterwards the
founder funded a fresh address and the anchor was broadcast and
confirmed. Sepolia is a public **test network** whose ETH is valueless;
**no mainnet anchor has been performed**. The paper's anchoring claims
rest on §6's design, this local execution, and this testnet broadcast —
nothing more.

## 9. Limitations

This section was written by attacking the paper (Tracks 17–22). It is part
of the paper, not an appendix to it.

### 9.1 The case against the premise

1. **No CRQC exists.** Expert timelines span decades to never, and
   forecasts have slipped for twenty years. This paper cites elicited
   ranges (§2.5) and NIST's deprecation schedule, not a date — but any
   date-free argument must still justify present cost against an unbounded
   horizon.
2. **HNDL needs a harvest that mostly hasn't happened.** The doctrine fits
   transit traffic; a competently offline backup fails step one (capture)
   by construction. Theft is not cryptanalysis, and §2.5's vulnerable set
   is the exception path.
3. **Ethereum's realised losses are operational** — key theft, phishing,
   bridge and logic bugs. Losses to broken primitives are zero. Security
   budgets are finite, and this paper competes with controls that map to
   actual losses.
4. **Risk inversion is the central objection.** Moving crown-jewel,
   total-loss material into a pre-production, unreviewed system trades a
   speculative deferred risk for a concrete immediate one. An independent
   assessment of the underlying project rated proposal quality 7.5/10 and
   demonstrated maturity 4/10. Internal review found the ABSOLUTE tier's
   threshold custody collapsed, in the build, to one process (shares
   co-located, pad material in one file) — design said threshold,
   implementation said single point of total compromise. That gap, not
   any equation, is what an operator is asked to trust.
5. **Quorum loss = total loss** (§5.4). Over 20–30 years, the probability
   of losing a quorum, a process, or an institution plausibly exceeds the
   probability of a CRQC arriving inside the same window. The paper does
   not pretend to have run that comparison with real numbers; nobody has
   the base rates.
6. **Complexity is attack surface.** The governance/threat feed is a
   fleet-wide remote-influence channel; a subverted migration trigger
   re-seals to the attacker. The combiner is unproven; the Passport's
   current countersigning is simulated (§4.3).
7. **On-chain dormant-key exposure (§2.1) cannot motivate this remedy.**
   Archive encryption does nothing for keys already exposed on-chain. The
   two problems share an adjective and nothing else.

**What would have to be true for the paper's position to win anyway:**
long binding retention with persistent value (W1) **and** the status-quo
archive actually being public-key-wrapped (W2) **and** credible harvest or
future exposure (W3) **and** migration being impossible later — the
load-bearing wall (W4) **and** the system crossing the maturity gap:
independent review, a combiner argument, custody findings fixed (W5)
**and** demonstrated net-of-complexity superiority over the boring stack
(W6). Where those hold jointly, the red-team case collapses to a timing
argument. Where they don't, §9.2's advice governs. The pilot in §7 is
designed against W5 and W6 in particular.

| Win condition | Requirement |
|---|---|
| W1 | Long binding retention with persistent value |
| W2 | The status-quo archive is actually public-key-wrapped |
| W3 | Credible harvest or future exposure |
| W4 | Migration impossible later (the load-bearing wall) |
| W5 | The system crosses the maturity gap: independent review, a combiner argument, custody findings fixed |
| W6 | Demonstrated net-of-complexity superiority over the boring stack |

### 9.2 The steelman, and what we concede to it

The strongest form of "you don't need this": EIP-2335 keystores are already
symmetrically encrypted and have no Shor exposure (§2.4); password entropy,
not cipher choice, is the bottleneck, and no new system manufactures
entropy; `age --passphrase`, `gpg -c` with AES-256, or an AES-256 outer
envelope fixes the Grover margin in an afternoon with audited tools;
SLIP-39 Shamir splitting solves single-point-of-failure
information-theoretically, with 1979 mathematics and no vendor; HSMs and
remote signers handle live keys better than any file format; offline media
deny the harvest step entirely; and the ecosystem migrates by itself —
EIP-2335 is modular, and `age` has itself shipped hybrid ML-KEM-768+X25519
recipients (indeed, since age 1.3 a native hybrid PQ recipient exists, so
even "PQ-wrapped file encryption" as a standalone claim is occupied
territory).

**Conceded, without reservation:** a well-run offline Shamir ceremony —
air-gapped generation, rehearsed 3-of-5 restoration, AES-256 wrapping —
beats pre-production NIRVQ for an operator deciding *this quarter*, on
today's evidence. Any sentence implying EIP-2335 keystores are
"quantum-vulnerable" would be wrong and has been struck. Password entropy
and operations dominate today's risk ranking.

**Where the steelman fails** is the archive's timescale, on four specific
points. (i) Its safety holds only in passphrase mode, while the defaults
operators actually use — `age` X25519 recipients, GnuPG RSA/ECC recipients —
are exactly the public-key wraps HNDL defeats, retroactively; new hybrid
releases protect new encryptions, not the existing corpus. (ii) Every layer
is a single-algorithm bet with no tripwire: nothing in the incumbent stack
notices a degrading assumption or fires a pre-agreed response. (iii) There
is no migration path: real migration means assembling every keystore,
presenting every password, exposing plaintext, re-encrypting, and
destroying old copies including the unenumerated ones — the most dangerous
operation in a key's life, unauditable as a set, and rationally deferred
until too late for harvested copies. Tools upgrade; ciphertexts don't.
(iv) There is no provenance: a keystore's self-referential checksum attests
nothing about when, under what algorithms, or by whom an archive was kept —
and for institutional staking, custody, estates, incident response or
insurance, that evidence, never created, cannot be reconstructed. No amount
of operational excellence with incumbent tools closes (iii) and (iv),
because the tools do not emit the evidence or the migration path. That —
not necessity today — is the paper's claim, and §9.1/W5–W6 state what the
system still owes before the claim can be cashed.

### 9.3 System limitations (as shipped, not as designed)

From the operational catalogue, no item rated cosmetic:
custodians are separate processes on one machine (Gate A merged, PR #11)
but are the project's own simulated operators, not independent
organisations — a single-machine compromise remains sufficient against the
threshold-custody claim (**blocker** for independent custody); epoch keys
in-memory only by default —
a restart permanently bricks prior envelopes unless G6 persistence is
enabled, the only other workaround being
re-presentation of regeneration material (blocker); G6 persistence core
merged (Gate B, PR #12, opt-in/default-off) but its wired-CLI port still
pending (blocker on the wired path); the F1 burn defect
(§4.4) — `reconstruct_epoch_secret` succeeded for a burned epoch because
burn state never propagated to the F1 epoch record; the envelope still
would not open through the service, but the epoch was not fully retired —
**fixed and re-proved since** (PR #14, branch
`fix/f1-burn-state-propagation-2026-12-08`, unmerged at publication;
post-fix re-run refuses post-burn reconstruction), so it no longer blocks
burn claims scoped to the exercised paths, and stands as a warning that
components a burn does not reach keep what it was meant to retire;
cross-process Passport verification only half-closed — the wired service's
Passport master key is fresh per process, so old entries fail verification
in a new process unless the operator re-supplies the key or exported a
bundle (blocker on the wired audit path); custodian secrets rest in a
cleartext 0600 file key store, the PKCS#11 path configuration-only and
untested (blocker for at-rest custody); the DD25-CC2 deadlock (§4.6)
unfixed (blocker — a service race, not only a test defect); ABSOLUTE
undeployable today (§4.5); and no installer, scheduler, automated backup,
monitoring or deputy operator — detailed runbooks exist and no drill
(D-1–D-6) has ever been run. Net: today the system supports at most a
supervised single-host NVQ4 pilot of the §7 shape. Two further residuals:
a silently copied anchor share is undetectable by construction (R-ACSP-1;
the ACSP detection gate did not pass), and burn is not retroactive against
store copies made before the burn. A further limitation: the anchor backup
path uses Pedersen DKG with Feldman VSS; Feldman verification data is only
discrete-log-hiding, so a CRQC could recover sub-threshold shares from
harvested transcripts — a pre-quantum assumption inside the anchor leg's
backup path.

### 9.4 Claims discipline

Of the 134 load-bearing claims inventoried for this paper: 60
are externally sourced, 31 are marked estimates, 26 are executed in this
paper's own proof tracks, 10 are *asserted — not independently checkable*
(they rest on internal NIRVQ documents a reader cannot access; the paper
uses them only where labelled, chiefly in §4's status reporting), and 7
were **excluded** as unsourced — among them any BLS-specific CRQC costing
(none exists in the primary literature we found), any "% of Ethereum
archives that are PQ-vulnerable" figure (no census exists), and the
Pittsburgh/SeQure preprint's arXiv identifier (unrecovered; the census is
cited via its press coverage and an independent recount that corroborates
it). Sixteen cross-track contradictions were surfaced and resolved in the
text — the exposed-ETH headline uses the two direct censuses with the
older/reconstruction figures demoted (§2.1); anchoring gas is split into
schedule-derived mainnet estimates vs measured local-Ganache figures
(§6.2/§8.5) — and, since the audit, one measured Sepolia testnet figure
(§8.5); the ABSOLUTE depot threshold is stated as *not stated in the
design sources* rather than assumed (§4.5); thresholds are always named
with their subsystem (§4.4).

---

## 10. Related work

**Combiners and hybrids.** NVQ4 is **not** a GHP18 split-key-PRF
instantiation and cannot inherit GHP18's theorem. It follows the two-family
hybrid pattern the IETF standardised and browsers shipped as
X25519MLKEM768, with a combiner-derived KEK (HKDF over ML-KEM secret ‖ HQC
secret ‖ anchor secret, context-bound) wrapping a random per-object DEK.
NIRVQ's combiner adds a symmetric anchor input and a
governed lifecycle; it invents no primitive.

**Crypto-agility doctrine.** NIST SP 1800-38 and IR 8547/CSWP 39 prescribe
inventory, prioritisation and migration to PQC on exactly the timelines
§2.5 cites; this paper is an application of that doctrine to one
ecosystem's archives, with the migration mechanism (re-wrap) made a system
property rather than an operator project.

**Timestamping and provenance.** OpenTimestamps (hash-commit + calendar
aggregation on Bitcoin) is the anchor route used for one self-evidence
manifest timestamped by this pre-production system — there is no production
anchor, and NIRVQ has no deployed users or archives; Sigstore Rekor,
Certificate Transparency, and in-toto/SLSA are the transparency-log and
artefact-provenance lineage the Passport follows — with the caveat that an
HMAC-chained log is not third-party-verifiable by itself, which is why the
Passport's verification story (§5.3) leans on signed registry views and
external anchoring.

**Encrypted backup tooling.** restic (AES-256-CTR + Poly1305, scrypt) and
Borg are password-derived symmetric systems — sound, and without
PQ wrap, lineage, or revocation. age is the moving baseline: X25519
recipients classically, and a native hybrid ML-KEM-768+X25519 recipient
since 1.3 — which is why §9.2 concedes the standalone "PQ file encryption"
claim to it. The Web3 Secret Storage / EIP-2335 keystore is the incumbent
this paper measures against throughout.

**Hash-based and other PQ signatures.** LMS/XMSS (RFC 8554/8391, SP 800-208) and
SLH-DSA (FIPS 205) are the standardised hash-based signatures; Ethereum's
LeanSig/leanXMSS research (§2.3) adapts the idea to validator aggregation.
ERC-4337 PQ account experiments (Falcon verifier accounts — Falcon is
lattice-based, not hash-based; WOTS-39
Winternitz+Lamport wallets) are adjacent scope — live transaction signing,
not archive-at-rest.

**The honest novelty statement** (adopted verbatim as this
paper's ceiling): NIRVQ introduces no new cryptographic primitive. What it
claims — and all it claims — is a specific *combination, packaged as a
default lifecycle for Ethereum archives*: a dual-KEM wrap of the archive
data key with a threshold-held anchor; a re-wrap lifecycle that migrates
the wrap without exposing plaintext when a component is weakened; a
Passport carrying that wrap lineage as portable, replayable provenance;
and feed-driven revocation that triggers re-wrap on a governed artefact
rather than an operator's calendar. No incumbent surveyed ships that
combination, for that artefact, as the default. It is a systems claim; it
is falsifiable; and it stands or falls on the implementation and its
evaluation — which §9 has graded as not yet sufficient.

---

## 11. Conclusion

Ethereum's quantum conversation is about signatures, and it should be —
≈42M ETH behind exposed keys is the protocol's problem, and the protocol is
working on it. This paper has argued for attention to the quieter half: the
archives from which the ecosystem's keys, ceremonies and compliance
obligations are reconstructed, kept for decades, wrapped too often in the
public-key cryptography that harvest-now-decrypt-later defeats, with no
migration path and no provenance. NIRVQ's answer — dual-KEM sealing with a
threshold anchor, header-only re-wrap, a verifiable Passport, and anchoring
on Bitcoin today and Ethereum by design — is executed in this paper for
every claim that can be executed: sealing, opening, third-party
verification, migration, four refusals, an anchoring execution on a local
EVM (ephemeral Ganache, chainId 1337) and a broadcast of the same demo
root on the Sepolia public test network (block 12292921) after the
programme's faucet-blocked attempt — Sepolia is a test network, and no
mainnet anchor exists — and the measurements. Its red team then graded the result: the gaps are real and
demonstrated; the system meant to close them is pre-production, unreviewed,
single-machine, and — for an operator deciding today — second to a
rehearsed offline Shamir ceremony. Both halves are the finding. The pilot
in §7 is designed to earn the second half away, one verified batch at a
time, or to kill the claim trying.

---

## References

The full bibliography (169 entries, ≈190 sources — some entries bundle
multiple URLs — compiled and deduplicated from all 29
research tracks, with 14 flagged/uncertain citations) is bundled with this
paper as `REFERENCES.md` and indexed in the Proof Annex. Groups: A —
standards & specifications (39: EIPs 2333/2334/2335/3076/4337/7702, FIPS
203/204/205, NIST IR 8547, SP 1800-38, SP 800-208, SLIP-39, OpenTimestamps,
31 CFR §1010.430, MiCA Art. 68); B — academic & preprints (16: the Google
Quantum AI / EF / Stanford resource-estimate paper, PRX Quantum 7, 031001
(2026); the Pittsburgh/SeQure census preprint, cited via coverage, arXiv ID
unverified; Poncelet's independent BigQuery recount; Quantum Horizon;
GRI/evolutionQ Quantum Threat Timeline 2024/2025; Drake et al., ePrint
2025/055 and 2025/1332; GHP18; Mosca's X+Y>Z); C — industry & project
documentation (103: ethereum.org, consensus specs, client books
(Lighthouse/Prysm/Teku/Web3Signer), L2Beat/ETHBEAT and L2 operator docs,
Deloitte, CoinDesk, Figment, the EF Besu ELCIP programme document);
D — NIRVQ internal evidence (11: the architecture and solution documents,
the production-gates report, the deep reviews, and this paper's own proof
bundles A–E — cited as bundled artefacts because the repository is
private). Flagged items include the unverified arXiv ID, the undated
Deloitte page, mirror URLs for several EIPs (canonical eips.ethereum.org
URLs to be substituted at publication), and the standing warning that
Proof E's two Ganache anchors are local-chain artefacts that resolve on
no public explorer (its third anchor, on Sepolia, resolves on the public
testnet explorer).

## Appendix A — Embedded Proof Annex: full in-document evidence

This appendix reproduces the proof material **inside the paper itself**. It
folds in the whole of the companion `PROOF-ANNEX.md` and the underlying
recorded outputs for Proofs A–E: the exact commands, the environment, the
complete key outputs, the full measurement tables, and all SHA-256 hashes.
A reader holding only this document can see and check every proof record
below. The `evidence/` bundle remains the machine-readable companion —
referenced for the binary artefacts themselves, never required to read,
follow, or check the proof records reproduced here.

**Standing labels (unchanged from §8 and the annex).** All data are
synthetic; no real keys anywhere. Proofs ran 2026-12-08. Proof A's verdict
is a **local-log verification with simulated custodians** (`UNANCHORED`).
Proof E comprises a **local EVM execution** (Ganache, chainId 1337) and an
executed broadcast of the same demo root on the **Sepolia public test
network** (chainId 11155111, block 12292921): during the programme the
Sepolia route was blocked at the faucets, and the broadcast was completed
afterwards with founder-funded test ETH. **No mainnet anchor was
performed.**
Claims about the in-tree code that produced the artefacts are marked
*asserted — not independently checkable* where they rest on code inspection
alone (a reader can verify artefact consistency, not code provenance).

**Environment (all proofs).** Main code tree `nirvq-system-main`
(reference build), `.venv` Python 3.12.3, liboqs 0.16.0 (real-KEM backend
`RealKemBackend` / `VaultKEMBackend`); host AMD EPYC 9D25, 4 shared vCPUs,
~7.7 GiB RAM (shared VM — see Proof D's contention note).

**Hash check.** Every artefact hash is recomputable from the companion
bundle: `cd evidence/ && sha256sum -c BUNDLE-SHA256-MANIFEST.txt`
(58 files). The complete bundle manifest is reproduced verbatim here:

```text
54c05ceb6780c0eed1dde80dffad165707a7d1470aad455242f3342e1253c29e  ./proof-a/SHA256SUMS.txt
f8dc75efe5a84ff1b95f0df55e8b0f4cf01886f5c2f38e419cadb10042730366  ./proof-a/envelope.bin
439bc0480a1b8afc685795f64de16d050296b766f219a53fe89f673b50fd21c7  ./proof-a/keys.json
00778dfa295c7e40ecc6ff864db68cc1018962b30493fe749eeaca6f1a303731  ./proof-a/log.jsonl
51f23e570670ff1da1c11d4780ac29d15f4a4fdd511598707e63ec9bd4a28cf4  ./proof-a/opened_backup.json
51f23e570670ff1da1c11d4780ac29d15f4a4fdd511598707e63ec9bd4a28cf4  ./proof-a/original_backup.json
2879a4c505a802c23614543d7f4de50caaa5caa6451839a6657d6dfb3798bfce  ./proof-a/proof_a.py
172207e2c37ac5e539a228e356fbeb78cebec1ebddae86cb418777adf36186c4  ./proof-a/proof_a_run.log
81ecb8e7c03f0f788eb717bbe9513dbaf871eb8f1e69cfc2a044be427959a06b  ./proof-a/registry.json
300e3e430ae4a9b429f0971d6f1122a62f1e7bf83181a1a809e47cdd9b8b0485  ./proof-a/verify_stderr.txt
72790b1a806c14032bf61ef3b52ca74972ac62d6209468a12b009492d579ed28  ./proof-a/verify_stdout.txt
2a0ef5c462b5a0255c78eeadd3b8f28166a2c40ad879079039d2d62667e6e0a9  ./proof-b/SHA256-MANIFEST.txt
c3ad547fe2eec99720135ff5cf2101f4bb22e279ae3b841bcb4998b3ad7dbcd8  ./proof-b/envelope_after_core.bin
27c08156a5d411dfb45289e23eb9b4ea6b7b3773292a5b80eb3b62b96efebf66  ./proof-b/envelope_after_wired.bin
b1cb085546b4240d5a5760a0fc12511f6d3f77784df585fcda8bf257c32067e9  ./proof-b/envelope_before_core.bin
0338afe11692ed5be48a2fd3b06aca4b59f3c0ab623098b532a4e91fceb58674  ./proof-b/envelope_before_wired.bin
e1b712451abe6ee306744174571a47b8cde04f1459cafbba33955d76ed839291  ./proof-b/passport_events_extracted.json
259835a98e9cac041bb5019a2199fcc373b7365bac64b188cde43b4925cf5685  ./proof-b/payload_opened_after_core.bin
259835a98e9cac041bb5019a2199fcc373b7365bac64b188cde43b4925cf5685  ./proof-b/payload_opened_after_wired.bin
259835a98e9cac041bb5019a2199fcc373b7365bac64b188cde43b4925cf5685  ./proof-b/payload_original.bin
ce4e62b4221d026dd7700b90fe638b5845a303694542d83d65bf76bf844259c7  ./proof-b/proof_b.db
7de1555df0c2700329e815b93b32c571c3ea54dc967b89e81ab73b9972b72d1d  ./proof-b/proof_b.db.commit
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  ./proof-b/proof_b.db.lock
6ccdb88d41fac29bc95b82913576bec0e585771a6c559f4b14cd327aad6952ca  ./proof-b/proof_b_passport.log.jsonl
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  ./proof-b/proof_b_passport.log.jsonl.lock
a3984b8aa82b7cd18bd35a509a6885ad6ffd0267345cbd53fc583ac7d7dd9fa8  ./proof-b/proof_b_rewrap.py
05bf0b6dde5217dc4e92ab25ce53509b688a6158c971a42cd423df0b65ee384e  ./proof-b/run1.log
adc50bbd633ee610d85b1dd555bd3deb008e7137072a886b58a8d3bcdfa25fd7  ./proof-b/verify_from_log.json
af4dd661fe0c036963a0f83340d0b17122e407274d7ab7dbe8c6e14d338c51f7  ./proof-c/MANIFEST.sha256
e31ec45fd38a941f2d1e86a726f36477741b71080baa62cb03ca4d879229ab56  ./proof-c/envelope.bin
7c646d06b23c78fb879bdcaa6b68e2247b6b9ad640b4d50572c56f5f053849f7  ./proof-c/envelope_successor_epoch2.bin
7a829428eb3a84582ebecc28c3a9e2caae46446934dec56bd3c3b75373ca0014  ./proof-c/envelope_tampered.bin
e31ec45fd38a941f2d1e86a726f36477741b71080baa62cb03ca4d879229ab56  ./proof-c/passport/envelope.bin
8e43913be2ce1e3e7e7b3bb27ef694af127469d3b2e9909a30a774c05c8e1876  ./proof-c/passport/keys.json
7ec196a12a9e8f1eb4b6b51cad70b88bf6e5b21b475458962e8099e76d259cb6  ./proof-c/passport/log.jsonl
99681c5daab1371c6f071aba042cb564f5cebff0a92c160bcc13d99ecb17d91c  ./proof-c/passport/log_tampered.jsonl
005977591d63553ef2b290bff4c1349cd1e20665128da2048151730ed812d0df  ./proof-c/passport/registry.json
23d3fe21270f5245b581e277d72b81fa31f87a361d1031560f0d3631e858d735  ./proof-c/proof_c.py
a4f4b5875ea83dbe8038caab26fdbe9a2682416bcf30914583a2fb81866028d4  ./proof-c/run_output.txt
4b95bd26dcbfa49ba75015dfd03ffc5e6c910f72e4dfde64faa5608536bb8674  ./proof-c/threshold_blob.bin
87b038d297a3a551b4909913f70a16161298c63625a6183a7ffa441f1c4e006a  ./proof-d/bench_track26.py
8f4f65bcd81f252974810e230c0958a73abe52bfd682598227d0fc2c2bb4acca  ./proof-d/raw_results.json
8808887fd58b50f31d603c60c59db36c0f3e94907683350b7c52d7f714a21d4d  ./proof-d/raw_results_run1.json
8f4f65bcd81f252974810e230c0958a73abe52bfd682598227d0fc2c2bb4acca  ./proof-d/raw_results_run2.json
64bf1b0459caf62265712501ee2b503818e78157a17061d7087fe9609b5d032d  ./proof-d/raw_timings.csv
abee2244949c4cfd9a195a12c7eef7a3ea63a55fb9acb9d04a31c84a1b44d4e3  ./proof-d/raw_timings_run1.csv
64bf1b0459caf62265712501ee2b503818e78157a17061d7087fe9609b5d032d  ./proof-d/raw_timings_run2.csv
58f3924a0ac7adbbbdf74067b174aff30d38616f80f32d047833b768c78ee8b4  ./proof-e/README.txt
38e239a3f623adc9576bb302689050d73a2d73e84f1e01677abb06bfe1be0f86  ./proof-e/anchor-result.json
6bfbee178b3d4a13a8ba930b4a2fdefbbf7928ddd875e1fb56749e1173394f4e  ./proof-e/anchor.js
2c0862645adb20a6c575baacbaa753c03ba5424f9c42fb9e34ce1f527e2196f6  ./proof-e/anchor2-result.json
42eafe37d090bc2ec1b8572f552d8bee0e0c8c9f78e270f5624c8852fdecafc9  ./proof-e/anchor2.js
9c77dbe1da6e9e4992b3fb2ab7646890d59c24ca2896c46327df6234c29c5f3a  ./proof-e/block.json
a70c9ead21628cb66151a0c90e1d8e9fdc876732bd4a056d782c48e1dc0e2559  ./proof-e/receipt.json
701d4edb7c8b11c61285c5956377e28001456841d2bf32a959d108cc5502d5f6  ./proof-e/route2-sepolia-attempt.json
bc0a6b92e1a7f80311d964cbd262cafe42c5920de5d2afa740056f8271dad41d  ./proof-e/sepolia/sepolia_anchor_result.json
f6aff98454bf54a93e564ba24119950c163cf5e978eaa27e4bf618c049606fc9  ./proof-e/tx.json
0aecb5be1f014c4b03fee4c8b7c48f640d2c085bb77b53fe84d55245feb06682  ./proof-e/verification.json
```
---

### A.1 Proof A — Seal → open → third-party Passport verification (Track 23)

**Claim.** An NVQ4/VAULT envelope seals a synthetic validator-keystore-style
backup; the backup opens byte-identical; an independent third-party verifier
process verifies the Ciphertext Passport from public artefacts alone.

**Script.** `evidence/proof-a/proof_a.py` (seal/open) +
`nirvq verify-from-log` (third-party verify, separate process).

**Inputs.** `original_backup.json` — fabricated EIP-2335-style keystore
(scrypt n=262144, AES-128-CTR, 64-byte fake secret; `TEST DATA ONLY`
markers) + backup manifest embedding the published BIP-39 test-vector
mnemonic (the published BIP-39 test vector actually used in the artefact:
"legal winner thank year wave sausage worth useful legal winner thank year
wave sausage worth useful legal will") as inert text. Plaintext 1,489 B,
SHA-256 `51f23e570670ff1da1c11d4780ac29d15f4a4fdd511598707e63ec9bd4a28cf4`.
The complete input is reproduced here:

```json
{
  "keystore": {
    "crypto": {
      "checksum": {
        "function": "sha256",
        "message": "0000000000000000000000000000000000000000000000000000000000000000",
        "params": {}
      },
      "cipher": {
        "function": "aes-128-ctr",
        "message": "0000000000000000000000000000000000000000000000000000000000000000",
        "params": {
          "iv": "00000000000000000000000000000000"
        }
      },
      "kdf": {
        "function": "scrypt",
        "message": "",
        "params": {
          "dklen": 32,
          "n": 262144,
          "p": 1,
          "r": 8,
          "salt": "0000000000000000000000000000000000000000000000000000000000000000"
        }
      }
    },
    "description": "SYNTHETIC TEST ONLY - fabricated EIP-2335-style keystore, dummy values, no real key",
    "pubkey": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "uuid": "00000000-0000-4000-8000-000000000023",
    "version": 4
  },
  "manifest": {
    "backup_type": "validator-keystore-style backup (SYNTHETIC TEST)",
    "chain": "ethereum-test-fixture",
    "files": [
      "keystore-synthetic.json"
    ],
    "test_mnemonic_bip39_published_vector": "legal winner thank year wave sausage worth useful legal winner thank year wave sausage worth useful legal will",
    "validator_index": 0,
    "warning": "TEST DATA ONLY - published BIP-39 test vector + dummy keystore fields; no real keys, no real funds"
  }
}
```
**Exact commands.**

```bash
cd ~/workspace/nirvq-prod-verify/nirvq-system-main
PYTHONPATH=src .venv/bin/python ~/workspace/nirvq-ethereum-paper/evidence/proof-a/proof_a.py \
  --out ~/workspace/nirvq-ethereum-paper/evidence/proof-a \
  > ~/workspace/nirvq-ethereum-paper/evidence/proof-a/proof_a_run.log 2>&1
# exit code 0
```

Step 3's auditor ran as a separate subprocess inside the script:
`python -m nirvq.passport.verify_from_log --log log.jsonl --keys keys.json --envelope envelope.bin --registry registry.json`
(public keys + log only, no key-service state).

**Complete run log** (`proof_a_run.log`):

```text
liboqs-python faulthandler is disabled
liboqs version: 0.16.0
python: 3.12.3
[setup] original bundle: 1489 B, sha256=51f23e570670ff1da1c11d4780ac29d15f4a4fdd511598707e63ec9bd4a28cf4
[step1] SEAL: envelope 11984 B, magic=b'NVQ4', object_id=c76446cdbcae8599..., header_hash=1329d3d09e6f5480...
[step2] OPEN: opened 1489 B, byte-identical to original: True, sha256 match: True
[step3] PASSPORT: log records=3, checkpoints=1, head_attestations=3
[step3] auditor stdout:
{
  "anchor": null,
  "evidence_grade": "LOCAL-LOG-SIMULATED-CUSTODIANS",
  "failed_step": null,
  "labels": [
    "UNANCHORED",
    "V-6-NOT-EVALUATED-NO-KNOWN-GOOD-SET",
    "V-8-V-9-REST-ON-CALLER-SUPPLIED-VIEW",
    "OPERATOR-ASSERTED-TIMESTAMPS"
  ],
  "object_id": "c76446cdbcae859928a1f153c65b139d360bf8b57a402246cb534ba8a80ca1c9",
  "profile": "VAULT",
  "reason": "all evaluated steps pass",
  "steps": {
    "V-1": "PASS",
    "V-10": "PASS",
    "V-11": "NOT-EVALUATED",
    "V-12": "PASS",
    "V-13": "PASS",
    "V-14": "PASS",
    "V-15": "PASS",
    "V-2": "PASS",
    "V-3": "PASS",
    "V-4": "PASS",
    "V-5": "PASS",
    "V-6": "NOT-EVALUATED",
    "V-7": "PASS",
    "V-8": "PASS",
    "V-9": "PASS"
  },
  "verdict": "VERIFIED"
}
[step3] auditor stderr (tail): warning: verifying with unauthenticated custodian/witness keys (no --pins supplied); VERIFIED rests on caller-supplied keys (F-P13)
warning: registry is unsigned (no signature_hex); V-2/V-5/V-7/V-8/V-9/V-15 rest on caller-supplied, unauthenticated values (F-P13)
warning: no anchors supplied (--anchors); the verdict rests on the operator's log alone (UNANCHORED, plan 07 §2.4)
liboqs-python faulthandler is disabled
[step3] auditor exit code: 0
[step3] verdict='VERIFIED'
[PASS] 1-seal-NVQ4
[PASS] 2-open-byte-compare
[PASS] 3-passport-third-party-verify
PROOF-A RESULT: 3/3 PASS
```
**Complete auditor stdout** (`verify_stdout.txt`):

```json
{
  "anchor": null,
  "evidence_grade": "LOCAL-LOG-SIMULATED-CUSTODIANS",
  "failed_step": null,
  "labels": [
    "UNANCHORED",
    "V-6-NOT-EVALUATED-NO-KNOWN-GOOD-SET",
    "V-8-V-9-REST-ON-CALLER-SUPPLIED-VIEW",
    "OPERATOR-ASSERTED-TIMESTAMPS"
  ],
  "object_id": "c76446cdbcae859928a1f153c65b139d360bf8b57a402246cb534ba8a80ca1c9",
  "profile": "VAULT",
  "reason": "all evaluated steps pass",
  "steps": {
    "V-1": "PASS",
    "V-10": "PASS",
    "V-11": "NOT-EVALUATED",
    "V-12": "PASS",
    "V-13": "PASS",
    "V-14": "PASS",
    "V-15": "PASS",
    "V-2": "PASS",
    "V-3": "PASS",
    "V-4": "PASS",
    "V-5": "PASS",
    "V-6": "NOT-EVALUATED",
    "V-7": "PASS",
    "V-8": "PASS",
    "V-9": "PASS"
  },
  "verdict": "VERIFIED"
}
```
**Complete auditor stderr** (`verify_stderr.txt`):

```text
warning: verifying with unauthenticated custodian/witness keys (no --pins supplied); VERIFIED rests on caller-supplied keys (F-P13)
warning: registry is unsigned (no signature_hex); V-2/V-5/V-7/V-8/V-9/V-15 rest on caller-supplied, unauthenticated values (F-P13)
warning: no anchors supplied (--anchors); the verdict rests on the operator's log alone (UNANCHORED, plan 07 §2.4)
liboqs-python faulthandler is disabled
```
**Complete artefact hashes** (`SHA256SUMS.txt`):

```text
2879a4c505a802c23614543d7f4de50caaa5caa6451839a6657d6dfb3798bfce  proof_a.py
172207e2c37ac5e539a228e356fbeb78cebec1ebddae86cb418777adf36186c4  proof_a_run.log
51f23e570670ff1da1c11d4780ac29d15f4a4fdd511598707e63ec9bd4a28cf4  original_backup.json
f8dc75efe5a84ff1b95f0df55e8b0f4cf01886f5c2f38e419cadb10042730366  envelope.bin
51f23e570670ff1da1c11d4780ac29d15f4a4fdd511598707e63ec9bd4a28cf4  opened_backup.json
00778dfa295c7e40ecc6ff864db68cc1018962b30493fe749eeaca6f1a303731  log.jsonl
439bc0480a1b8afc685795f64de16d050296b766f219a53fe89f673b50fd21c7  keys.json
81ecb8e7c03f0f788eb717bbe9513dbaf871eb8f1e69cfc2a044be427959a06b  registry.json
72790b1a806c14032bf61ef3b52ca74972ac62d6209468a12b009492d579ed28  verify_stdout.txt
300e3e430ae4a9b429f0971d6f1122a62f1e7bf83181a1a809e47cdd9b8b0485  verify_stderr.txt
```
**Result — PASS 3/3.** Seal exit 0 (11,984 B envelope, profile VAULT, epoch 1,
backend `RealKemBackend`, 2 components). Open exit 0, byte-identical
(`sha256sum` match; `cmp` clean). Verify exit 0, **VERIFIED** — chain,
custodian quorum, registry all consistent. Auditor labels carried verbatim:
`Anchor: UNANCHORED`, grade `LOCAL-LOG-SIMULATED-CUSTODIANS`, warnings:
custodian keys unauthenticated, registry unsigned. **The verdict is a
local-log verification with simulated custodians — it is not an externally
anchored verification**, and the paper (§8.1) says so.

---

### A.2 Proof B — Re-wrap migration without decryption (Track 24)

**Claim.** An envelope's header re-wraps to a successor epoch while the
payload is never decrypted; body bytes and opened payload are unchanged;
the Passport records the migration and verifies.

**Script.** `evidence/proof-b/proof_b_rewrap.py`. Path: `nirvq.rewrap.rewrap()`
(service-level equivalent `WiredSealingService.rewrap_object`; code paths
*asserted — not independently checkable* from the bundle).

**Payload (complete, synthetic).** `payload_original.bin` (103 B):

```text
NIRVQ TRACK24 PROOF-B SYNTHETIC TEST PAYLOAD -- dummy text, not real data -- migration test 2026-12-08
```
**Exact command.**

```bash
cd ~/workspace/nirvq-prod-verify/nirvq-system-main
.venv/bin/python ~/workspace/nirvq-ethereum-paper/evidence/proof-b/proof_b_rewrap.py
# exit code 0; output tee'd to evidence/proof-b/run1.log
```

**Method highlights.** The decryption entry point `open_envelope` was
monkeypatched to raise `AssertionError` during the re-wrap — re-wrap
succeeded anyway (it unwraps the DEK via tag verification only). Payload
SHA-256 `259835a98e9cac041bb5019a2199fcc373b7365bac64b188cde43b4925cf5685`
before and after; `cmp` on opened payloads clean.

**Complete run log** (`run1.log`):

```text
repo: /home/hatch/workspace/nirvq-prod-verify/nirvq-system-main
payload (103 B) sha256=259835a98e9cac041bb5019a2199fcc373b7365bac64b188cde43b4925cf5685

== Part A: core nirvq.rewrap.rewrap (epoch 1 -> 2) ==
liboqs-python faulthandler is disabled
[PASS] A1-seal-epoch1 -- envelope 10598 B, object_id=be5e123e22ab47de..., epochs=[1, 1, 1]
[PASS] A2-rewrap-without-body-decryption -- rewrap() succeeded with open_envelope tripwired to raise; body was hashed (digest check) but never decrypted
[PASS] A3-header-only-invariants -- body_ciphertext, body_digest, object_id, nonce_b, profile identical
[PASS] A4-header-changed -- new epoch=2, new ct_1/ct_2, new wrapped_dek, new tag, new header_hash
[PASS] A5-open-migrated-byte-identical -- opened sha256=259835a98e9cac041bb5019a2199fcc373b7365bac64b188cde43b4925cf5685

== Part B: WiredSealingService + F2 Passport log ==
backend: REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192); key backend: v0.1 EpochStore (Phase 1 in-memory path)
[PASS] B1-create-epochs -- epoch1=ACTIVE, epoch2=ACTIVE
[PASS] B2-seal-wired -- object_id=091b0edf29f5cd72..., envelope 10598 B
[PASS] B3-rewrap-wired-epoch2 -- metadata epoch_id=2, body_digest unchanged, header re-wrapped
[PASS] B4-open-migrated-byte-identical -- opened sha256=259835a98e9cac041bb5019a2199fcc373b7365bac64b188cde43b4925cf5685
log records=4, events found=['seal', 'rewrap']
[PASS] B5-passport-log-records-rewrap -- events=['seal', 'rewrap']; rewrap entry present=True; successor sha384 in entry=True
[PASS] B6-verify-from-log -- verdict=VERIFIED-LOCAL, labels=['UNANCHORED', 'LOCAL LOG'], SUCCESSOR-BINDING=PASS, V-7=PASS

11/11 steps PASS
PROOF-B RESULT: ALL STEPS PASS
```
**Complete third-party verification record** (`verify_from_log.json`):

```json
{
  "object_id": "091b0edf29f5cd7295feec377114a9710a92d5253d7204b48f925a20ca38df70",
  "verdict": "VERIFIED-LOCAL",
  "labels": [
    "UNANCHORED",
    "LOCAL LOG"
  ],
  "steps": {
    "V-1": "PASS",
    "V-2": "NOT-EVALUATED",
    "V-3": "PASS",
    "V-4": "PASS",
    "V-5": "NOT-EVALUATED",
    "V-6": "NOT-EVALUATED",
    "V-7": "PASS",
    "V-8": "NOT-EVALUATED",
    "V-9": "NOT-EVALUATED",
    "V-10": "PASS",
    "V-11": "NOT-EVALUATED",
    "V-12": "PASS",
    "V-13": "PASS",
    "V-14": "PASS",
    "V-15": "NOT-EVALUATED",
    "SUCCESSOR-BINDING": "PASS",
    "LIVE-EPOCH-NOT-BURNED": "PASS"
  },
  "failed_step": null,
  "failure": null,
  "note": "Phase 2 verification via F2 ThirdPartyVerifier (V-1\u2013V-15): log + public keys alone. Threshold PQ signatures are the F2 simulated 5-of-9 ML-DSA-65 multisignature; external anchoring Absent \u2014 the log is LOCAL (OP-07 OPEN). V-11 NOT-EVALUATED (no BLS evidence, F3). This is NOT a bare VERIFIED Passport verdict."
}
```
**Complete extracted Passport events** (`passport_events_extracted.json` —
the `seal` entry at seq 0 and the `rewrap` entry at seq 1, whose
`extra[0]` is the SHA-384 of the successor envelope,
`dcb37cc7a9690f0d878d0c901e269c53cc244d064e147aa519b21ee6cb6b24442072ab8bbca68197e8f3472188d495ab`,
exactly the `successor_envelope_hash` in the log's rewrap entry):

```json
[
  {
    "entry_hash": "1a1e00e6a890e507a72c56a2389467d782dd27ea35f8a5d5aae8fc8f18b31987a176dec0ba31fa45a3cad5465b2e8892",
    "epoch": 1,
    "event": "seal",
    "extra": [],
    "header_hash": "bd7d94adb4297e6d6c6b921f19fd95def9ea96f091676816fe2c269473df400fdf5ba1a7c75369029658173c249eed2d",
    "object_id": "091b0edf29f5cd7295feec377114a9710a92d5253d7204b48f925a20ca38df70",
    "prev_hash": "000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000",
    "seq": 0
  },
  {
    "entry_hash": "b83bf6289d9c0c38c218e44c59bcd6121d32dea66ac3379677f927708ae0d06485b11ea29996a00499da8e35a7dd94a7",
    "epoch": 2,
    "event": "rewrap",
    "extra": [
      "dcb37cc7a9690f0d878d0c901e269c53cc244d064e147aa519b21ee6cb6b24442072ab8bbca68197e8f3472188d495ab",
      "000000164e495256512d5245575241502d4154544553542d76310000000b637573746f6469616e2d3000000ced3a66962983c87bcf093ee3d1437c5cdeb5e8c64a52b03ef62152c89d78882f83bcd7a0bf9565d1010b0e09f2b64a11db9563138adec470c08e6d2965d7670946164c15cb6af36c41e95b630ddfc16d898deba0084bccf25d9e728384beeeb961b10c2051266a4736b3445904800065a7c8941c09b2c2daeec6094929f2668e1b0eabe00c46360914bd7c7907f3849a92cbe92ba913b47f050f7f4119cf4df3bf7d8d705ce11b7a9b4dddc4cf46355768596b14411e75a9f7aabccfbb31db30d9fad425d70aad0e7fc75f170851e2d4ef329e691d0084a8845664cdfd85b943d794afcdf6d3c7f5dd3256c63ad15fda7878fff0c74509d904b17340efbb94a88b0cb9993a3c5fb02d32d4a2c7f21fdc9b12ea71592f114e37e076a555b5aa43deffb422a2bbe8ac85138ef39607265427b30f9d9eb40e71388f975a83f4d13e42800f8c7a78991ebe3638cbba724e20ea240b5837fa84e0015cfdf32bde24f3f577c19ecb9c2f4ef51d401eea61e641661935f6078b953518fe8b895915125becdaa51cf0bd6407940d34edbe523dc368a7b8d0a53a855ef1aeca4c980662b9938957283f56ecbf25701c388329bda22427baac940ff8688444619c1dd2f1b94a22e67ada1312318a07010fee66ab758c81c702cae5b5d12f142a8c0e0afbfdeaa2552ef061d86284a1182f5704b65788788cfa4de76976e3978afce4082e87eec99414b71b5752e1bf44ba6dae3a3aa46ea202da919250d722fbfef7e709a8b1874116db9c9270ca7f92533a05a30da72a0518c398bffef7fc7362262c3f3c35c7743474dec29750fcbf1b28d6fc094002da021a283538443a10b4383db0c50fd42c5b6c396e7a48a97213f52bbf671807c05766c443e9914a56824cd287b040e51b451be70886d67a4ecc3f84f9bc2ec670f298d22645cbc7e1af59ac869c3a7127cbbd886fca02a5832826206fa90e07281e213575de3b7588ac2d2acd277229ed10a177094d9de2fbfc0a2e3a33a0dd498cf9061b1c4fa03f487f84c5a3df9c659638995df19cec00e4e95273e5f0c5fb00a283d2c1ea9d833d21c50669b8da3dfb910208bac4dce9554bbea1c0ffd467166333ab0fbba9f8ccbd752fdebe3c043bc4d51755b34d3453f455e0f59f4a8e6a2a2e3a6be113d9f191bfed83ea9acc7645b81d684b07c1b9ba0a8090b7858fb6839834cbd81e8bb6ea9d644dab324e1ecd82aeefd136af0815154aedd2857f28fcf9346b77940bd077541ca5823c2437964981e91eff2e605cd566b32929b9dd8c819d2ea376e778ad68efbda8efce655fc3aaebb50dd47c21d87aad1aee5e26f6433faa899a2fb80cf872f4f5220b29f936c8254b7f47b898e4d3104620c54bd6b7375b71b3d36458fd98fab949dd08ff4e52cb7977dde2caa3f8e8cf71d5bd4f960f8a517316760777bffe9e7b47a98bb7c57328fe9c1d9460cc474ac315b0ab4967b035e99cdaa45ac503b9c6e5ffc893cec36250c9dd4ed4eeb73b45fe629efcdd735aa8dec3b2a937ea25bad4ceb7174d583df0d8a8dbca542b93706b51a3f79503f667e4ec89fb413c977a215df868137bae63837d3322b7ecd953af7ea360ffe5dcc954115e84471ecf573434909845b3a4ee7c867765103d71df568181199c5dadd962116bb5fd2c071b244c2f2cc074c64a9c3e99de8091a207e738b8365912a4edea4bf01bbed6b0f0a7cf41cc54b3dd963527d119e5f156a6bdf35295bb631004cc6304c5f28b7d03d103fbdaa22577a90d328133b1a341c1e8719c9e481d00f2aaae9f153f2c2dfa5564812525245241d967c5b8d5d444c68494c90943b8bdb0b13619d3a21381e3335a87345529217f2de7d63242b62c2524aeda3fbe934c5cbb084a7318d47d64a733dfcec3d7a3e84e43497aa8978a3972db709303d43663d5732481e696f3a1a198000fcda9ddbdeeb4cd3a64ff3670de78a1d1928d3331d64aaec979dc5de03be278d9911aada45afca67a9bdfaad615e6728da18f51d2b894ab527ba441593d49d265f475e4fe83f2fc63cbf2b02196e497b0f32a0276876e9e44edf2bfcf7d8f471b19f5b6d6d31bb38e7e5bfe0c28199be42b38c1f4a99af4c0d80b8d6fa9735548e61d41e7f5c2483410ba660b42fd2a1bd6f09c56dd4c391cc0c3c3b0f58e91269b2cd8c2b23362c615aa5eed6ca2bd5ec808c8129b54ab29f08329b1cf19014226c948fe6172ed344123891d55ef11f12e768f2a8182228786bad6c66a2f17d4c0064d8ad2c0cc28041a2c48604cb65e2b44134a36ef27700822a3f6948bb1e06faed0c883fe5241752465090e120355b10fd6213b36e988c94347bb028e675fb7613d9dbac2e69d22265c4f54b0f5a5390ac304040f643cec83cb6e1ede7f57a71a5bce6d2103319081060b6d7c5fe11ad68fdb037a72d2dcf665b11ec4d8d9f245d0e5d7226f43dd4bb3f276952cd3cfdeddf4dbaddddad45acc3883346eb97f1d24b5abf0103f52a1b46a5828a90085fe78f49f81a1e7dc83647883f76c754355588076032ffa389604d376cb35d0fe2a5275421055edd818cfb0ac634501708ce8cff6f0f24b147637a802345250e04db44d62c1611b8a291d535c389e1b542daa08a49466c6bcad9f255aa333dc44e5dbcb025ca00065108496a082e562739d9568531d2ddb65a8241fd3443857a3d5fbd2073bfbe0b9855cf8ba5332b2829eef34104194ba68e4122c69eaaa24fd72ad6d38ae7b35014f78ee802d4f17f528a37c4e7085896cacea512fb88abd100493516d3935af896424ac998e19624288fcd47cc3505285c0e174f9a104b291d444bbefc414c59b93087fb69c28a3fb7241a07cb57bc0e7f6fbbc3732d9aeace98d1eafc0e4a08ba2c5b78732f5b66fc81320f56cfb73e44dda5cdc0ca06709a3e6c6882f2c2c5445bb2620266ccc24610e399def33be01f0378c983b1468770a80c26751686217847374d9867bc05cae5522356ba1bc814feeec8d1dc7084ca405a97af7e1a56a953117cb56c56ffebd0228c91f3a4f2ae1a26f3f988869f9d68ce5710ae4e545883030f9be6ce7d78a2535dba3c15877fb22d061601a3af9be8ca93dcba862253a9a326cafcd898888c76d7da3bc7e8af307d836ae7997b4c408de5c29b5031393814617ab367d37d8b6125aa012701950c15cf1f398ee21d375ebc335ca5483e915aa0a04febc98ff074d839e9bd1bc3eadcebf3cf127bff637a0e2c918a279d5a3ff7ec779ffde3d477750d88c51c8b52b5def56950b1430c047428b1663bcebd14295b18bf9deb04514217d43199255b27fa6ac87c7e83bf103640e6f3d569e6a38cc42209154b9cb5e7e1a8a36ef8351abd8f98224671887c1998278ee6d9813f44b557b4bf3f02331d40d2ebe0498e57d6a92247d91994ec03da4819485febab86b67a2941e3e4be112af0b382538e3bef17545bb23afecd0f8836f56bd618a36fa7f0720f574864381c7db865f8e70f58d50b569cbefe5dbbd5de95bb9d513ccd1b012b885c1bd23138a8b2480e5c0a8f57f2d4c742d7948d4a6e17aff28a45683270476c9211dc3083a6047dcfd7d216013ec5578e81557dd89741c7dbfe182ef814897ea3c05dbb14943ccbf7c836672859d31db21cb7258b240af36990c22b75bddc37aa63ee524fcc4cc7fd7fa405d3e3262272d7cd98b681136b816e1376fd0abdf008f91a3ea8a32def5564faee92eee24867163c138fa62c7d19ab7aeeb938d5b2e216267f64a7e623f313b8d97b9c90ccb1b62672ad103b70d9d5608ba28e5baed3e33ec53bd9d124f9e977a42bb2a30b44111bf99b1eddf6d51b456d86bc8ac76c5ccd553cdae9da51737b587c6dc29c30de8adf2a34a2f873089f5df776f576c6c1e02427c405c71a7100eb884cf7c656d3cdfc37a2cdc988fc055c342d26c180c19e3d5595df8908b815c016be5c429e498a30b2132acb46196be06984347beacc2f67d89e272595fa31abf912680b61f99f1dedf64543446f7cb3cd16a951ccba80e7107177d9223893baea021b25f84b8b3ebcbc7922c08c168dc06258eff4ac4f53a846a78f3aa48c873feaef2b57b74249c0b4bfd2c2b05af923a3f55d8e0d7ecf7cbb9fd69f3519f42d276be2074d00690e47df1a62b80dfe76d17e34483f6ae390b8eca0f32536b0d278b8b2b182d354dd1e53b4b72dea6dcce136792246ce62fee91058921d63cc8f07194485bfaaf446d2446315a70046fda1e117e3f474079980a8ca9c0bc63fe81da412a92e58fb998c011c74c9f404e95acaba07cc00c5fa1d210f926c12e8722a11040d797fa7bfa506cd2650153f86ee5eb0bda73c4075b86bd3299ce6132286966b26d98e5cdf3f690e3721861786fe906011a46e72998b05dff2c905c548606af43712d9fe7be84c3b77cd1d8fba4ebcd6a66c7637b5b3b0d11fbe3d671468e24086d394c6fdc66bb8559703ce1ec32ade02b4b6f151062f9f881e71b1ee91c9eb3f2d4f4ef4d6090d1ced3a495aced2221c6c527d2f136d4c0e478cc2381d0211183aae1ca81cf1bfa7bcaa55b14003e212114cfe114df39295197222e2f627eaecbd841696e9cb2c5f00591c4f00813666f8b9bacd1dc0f697d9aa1cb78b2c4d2d3db000000000000000000000000000000080f131c2228"
    ],
    "header_hash": "bd7d94adb4297e6d6c6b921f19fd95def9ea96f091676816fe2c269473df400fdf5ba1a7c75369029658173c249eed2d",
    "object_id": "091b0edf29f5cd7295feec377114a9710a92d5253d7204b48f925a20ca38df70",
    "prev_hash": "1a1e00e6a890e507a72c56a2389467d782dd27ea35f8a5d5aae8fc8f18b31987a176dec0ba31fa45a3cad5465b2e8892",
    "seq": 1
  }
]
```
**Complete artefact hashes** (`SHA256-MANIFEST.txt`):

```text
a3984b8aa82b7cd18bd35a509a6885ad6ffd0267345cbd53fc583ac7d7dd9fa8  proof_b_rewrap.py
05bf0b6dde5217dc4e92ab25ce53509b688a6158c971a42cd423df0b65ee384e  run1.log
259835a98e9cac041bb5019a2199fcc373b7365bac64b188cde43b4925cf5685  payload_original.bin
259835a98e9cac041bb5019a2199fcc373b7365bac64b188cde43b4925cf5685  payload_opened_after_core.bin
259835a98e9cac041bb5019a2199fcc373b7365bac64b188cde43b4925cf5685  payload_opened_after_wired.bin
b1cb085546b4240d5a5760a0fc12511f6d3f77784df585fcda8bf257c32067e9  envelope_before_core.bin
c3ad547fe2eec99720135ff5cf2101f4bb22e279ae3b841bcb4998b3ad7dbcd8  envelope_after_core.bin
0338afe11692ed5be48a2fd3b06aca4b59f3c0ab623098b532a4e91fceb58674  envelope_before_wired.bin
27c08156a5d411dfb45289e23eb9b4ea6b7b3773292a5b80eb3b62b96efebf66  envelope_after_wired.bin
ce4e62b4221d026dd7700b90fe638b5845a303694542d83d65bf76bf844259c7  proof_b.db
6ccdb88d41fac29bc95b82913576bec0e585771a6c559f4b14cd327aad6952ca  proof_b_passport.log.jsonl
e1b712451abe6ee306744174571a47b8cde04f1459cafbba33955d76ed839291  passport_events_extracted.json
adc50bbd633ee610d85b1dd555bd3deb008e7137072a886b58a8d3bcdfa25fd7  verify_from_log.json
```
**Result — PASS, 11 recorded steps (A1–A5 core + B1–B6 wired).** The
header-invariant field checks within those steps are 5 fields identical
(body ciphertext, body
digest, object id, nonce, profile) and 7 fields changed (wrap version, epoch (1→2),
DEK digest, both KEM ciphertexts, anchor ciphertext, header MAC) — 12 field
checks in total, distinct from the 11 step count. Passport log: `seal` (seq 0) + `rewrap` (seq 1, references
successor envelope hash = actual successor hash). Third-party verify:
VERIFIED-LOCAL, SUCCESSOR-BINDING = PASS.
**Caveats (carried into the paper, §8.2):** same-suite epoch rotation only —
no cross-KEM-suite migration API exists in-tree; the wired service path
transiently opens the *successor* inside the boundary (the predecessor body
is never decrypted).

---

### A.3 Proof C — Failure proofs (Track 25)

**Claim.** The system refuses: below-quorum opens, tampered envelopes,
post-burn opens, and tampered Passport logs.

**Script.** `evidence/proof-c/proof_c.py` (+ auditor invocation). Manifest
`MANIFEST.sha256` verified OK after the run. Synthetic payload (60 B):
`track25-synthetic-test-payload: not-a-real-secret-0123456789`. Script exit
code: **0** ("OVERALL: ALL AS REQUIRED").

**Exact command.**

```bash
cd ~/workspace/nirvq-prod-verify/nirvq-system-main && .venv/bin/python ~/workspace/nirvq-ethereum-paper/evidence/proof-c/proof_c.py
```

**Complete run output** (`run_output.txt` — including the tracebacks, the
positive control, both T4 auditor outputs, and the summary JSON):

```text
liboqs-python faulthandler is disabled
SEALED object_id=de7e7226a71f493ed7bc2eab6fdaa987c1cbe545fd015a8e78dad5df24bf29ee envelope_len=10555 epoch=1 profile=VAULT
ENVELOPE_SHA256 e31ec45fd38a941f2d1e86a726f36477741b71080baa62cb03ca4d879229ab56
RESULT POS_positive_control: PASS :: open_envelope returned exact payload (60 B)
T1 sub-control full-quorum (3) open: OK exact
Traceback (most recent call last):
  File "/home/hatch/workspace/nirvq-ethereum-paper/evidence/proof-c/proof_c.py", line 77, in run
    pt2 = svc.open("track25-k1", blob, custodians=[0, 1])
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/src/nirvq/threshold_service.py", line 1312, in open
    raise InsufficientShares(
nirvq.threshold.InsufficientShares: 2 custodian(s) presented, threshold is 3
RESULT T1_insufficient_quorum: PASS :: refused with InsufficientShares: 2 custodian(s) presented, threshold is 3 (isinstance InsufficientShares=True)
T2 tamper: flipped last byte offset 10554; tampered_sha256=7a829428eb3a84582ebecc28c3a9e2caae46446934dec56bd3c3b75373ca0014
Traceback (most recent call last):
  File "/home/hatch/workspace/nirvq-ethereum-paper/evidence/proof-c/proof_c.py", line 96, in run
    pt = open_envelope(ks, bad_bytes)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/src/nirvq/envelope.py", line 795, in open_envelope
    body = _open_envelope_parsed(key_service, env, expected_profile)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/src/nirvq/envelope.py", line 887, in _open_envelope_parsed
    raise OpenFailed("tag or policy check failed")
nirvq.errors.OpenFailed: ERR-OPEN-FAILED
RESULT T2_tampered_envelope: PASS :: refused with OpenFailed: ERR-OPEN-FAILED
T3 verify_successor(epoch2) returned: True
T3 epoch 1 burned: store.is_burned(1)=True
T3 successor (epoch2) open after burn: OK exact
Traceback (most recent call last):
  File "/home/hatch/workspace/nirvq-ethereum-paper/evidence/proof-c/proof_c.py", line 125, in run
    pt = open_envelope(ks, env_bytes)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/src/nirvq/envelope.py", line 795, in open_envelope
    body = _open_envelope_parsed(key_service, env, expected_profile)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/src/nirvq/envelope.py", line 887, in _open_envelope_parsed
    raise OpenFailed("tag or policy check failed")
nirvq.errors.OpenFailed: ERR-OPEN-FAILED
RESULT T3_epoch_burn: PASS :: refused with OpenFailed: ERR-OPEN-FAILED; is_burned(1)=True
T4 log records=3 checkpoints=1
T4-POS auditor stdout:
{
  "anchor": null,
  "evidence_grade": "LOCAL-LOG-SIMULATED-CUSTODIANS",
  "failed_step": null,
  "labels": [
    "UNANCHORED",
    "V-6-NOT-EVALUATED-NO-KNOWN-GOOD-SET",
    "V-8-V-9-REST-ON-CALLER-SUPPLIED-VIEW",
    "OPERATOR-ASSERTED-TIMESTAMPS"
  ],
  "object_id": "de7e7226a71f493ed7bc2eab6fdaa987c1cbe545fd015a8e78dad5df24bf29ee",
  "profile": "VAULT",
  "reason": "all evaluated steps pass",
  "steps": {
    "V-1": "PASS",
    "V-10": "PASS",
    "V-11": "NOT-EVALUATED",
    "V-12": "PASS",
    "V-13": "PASS",
    "V-14": "PASS",
    "V-15": "PASS",
    "V-2": "PASS",
    "V-3": "PASS",
    "V-4": "PASS",
    "V-5": "PASS",
    "V-6": "NOT-EVALUATED",
    "V-7": "PASS",
    "V-8": "PASS",
    "V-9": "PASS"
  },
  "verdict": "VERIFIED"
}
T4-POS exit=0 stderr=warning: verifying with unauthenticated custodian/witness keys (no --pins supplied); VERIFIED rests on caller-supplied keys (F-P13)
warning: registry is unsigned (no signature_hex); V-2/V-5/V-7/V-8/V-9/V-15 rest on caller-supplied, unauthenticated values (F-P13)
warning: no anchors supplied (--anchors); the verdict rests on the operator's log alone (UNANCHORED, plan 07 §2.4)
liboqs-python faulthandler is disabled
RESULT T4POS_untampered_log_verifies: PASS :: auditor exit=0
T4 original first log line (first 300 chars): {"index": 0, "log_hash": "f8c6d7f9ef33a4ad06e4ebde85a310773c843d805be6258c0916509d75caef0dc26b4593c887883672ee58635f74db3c", "payload": {"entry_hash": "81e3a2ef5e3f2976ef12fb0957a94ccd413227e4142a6bcfec9b9ea7e33e2bdb193f77667b32e4409f954033c71b0245", "epoch": 1, "event": "seal", "extra": [], "header
T4 tampered field (first string >=8 chars, first char flipped): log_hash
T4 auditor stdout:
{
  "anchor": null,
  "evidence_grade": "LOCAL-LOG-SIMULATED-CUSTODIANS",
  "failed_step": "V-1",
  "labels": [
    "UNANCHORED"
  ],
  "object_id": "",
  "profile": "",
  "reason": "log integrity failed: log_hash mismatch at index 0",
  "steps": {
    "V-1": "FAIL",
    "V-10": "NOT-EVALUATED",
    "V-11": "NOT-EVALUATED",
    "V-12": "NOT-EVALUATED",
    "V-13": "NOT-EVALUATED",
    "V-14": "NOT-EVALUATED",
    "V-15": "NOT-EVALUATED",
    "V-2": "NOT-EVALUATED",
    "V-3": "NOT-EVALUATED",
    "V-4": "NOT-EVALUATED",
    "V-5": "NOT-EVALUATED",
    "V-6": "NOT-EVALUATED",
    "V-7": "NOT-EVALUATED",
    "V-8": "NOT-EVALUATED",
    "V-9": "NOT-EVALUATED"
  },
  "verdict": "FAILED"
}
T4 exit=2 stderr=warning: verifying with unauthenticated custodian/witness keys (no --pins supplied); VERIFIED rests on caller-supplied keys (F-P13)
warning: registry is unsigned (no signature_hex); V-2/V-5/V-7/V-8/V-9/V-15 rest on caller-supplied, unauthenticated values (F-P13)
warning: no anchors supplied (--anchors); the verdict rests on the operator's log alone (UNANCHORED, plan 07 §2.4)
liboqs-python faulthandler is disabled
RESULT T4_tampered_passport_log: PASS :: auditor exit=2 (expected non-zero/FAILED); stdout_head='{\n  "anchor": null,\n  "evidence_grade": "LOCAL-LOG-SIMULATED-CUSTODIANS",\n  "failed_step": "V-1",\n  "labels": [\n    "UNANCHORED"\n  ],\n  "object_id": "",\n  "profile": "",\n  "reason": "log integrity failed: log_hash mismatch at index 0",\n  "steps": {\n    "V-1": "FAIL",\n    "V-10": "NOT-EVALUATED",\n   '

SUMMARY_JSON {
  "POS_positive_control": {
    "failed_as_required_or_passed": true,
    "detail": "open_envelope returned exact payload (60 B)"
  },
  "T1_insufficient_quorum": {
    "failed_as_required_or_passed": true,
    "detail": "refused with InsufficientShares: 2 custodian(s) presented, threshold is 3 (isinstance InsufficientShares=True)"
  },
  "T2_tampered_envelope": {
    "failed_as_required_or_passed": true,
    "detail": "refused with OpenFailed: ERR-OPEN-FAILED"
  },
  "T3_epoch_burn": {
    "failed_as_required_or_passed": true,
    "detail": "refused with OpenFailed: ERR-OPEN-FAILED; is_burned(1)=True"
  },
  "T4POS_untampered_log_verifies": {
    "failed_as_required_or_passed": true,
    "detail": "auditor exit=0"
  },
  "T4_tampered_passport_log": {
    "failed_as_required_or_passed": true,
    "detail": "auditor exit=2 (expected non-zero/FAILED); stdout_head='{\\n  \"anchor\": null,\\n  \"evidence_grade\": \"LOCAL-LOG-SIMULATED-CUSTODIANS\",\\n  \"failed_step\": \"V-1\",\\n  \"labels\": [\\n    \"UNANCHORED\"\\n  ],\\n  \"object_id\": \"\",\\n  \"profile\": \"\",\\n  \"reason\": \"log integrity failed: log_hash mismatch at index 0\",\\n  \"steps\": {\\n    \"V-1\": \"FAIL\",\\n    \"V-10\": \"NOT-EVALUATED\",\\n   '"
  }
}
OVERALL: ALL AS REQUIRED
```
**Complete artefact hashes** (`MANIFEST.sha256`):

```text
e31ec45fd38a941f2d1e86a726f36477741b71080baa62cb03ca4d879229ab56  ./envelope.bin
7c646d06b23c78fb879bdcaa6b68e2247b6b9ad640b4d50572c56f5f053849f7  ./envelope_successor_epoch2.bin
7a829428eb3a84582ebecc28c3a9e2caae46446934dec56bd3c3b75373ca0014  ./envelope_tampered.bin
e31ec45fd38a941f2d1e86a726f36477741b71080baa62cb03ca4d879229ab56  ./passport/envelope.bin
8e43913be2ce1e3e7e7b3bb27ef694af127469d3b2e9909a30a774c05c8e1876  ./passport/keys.json
7ec196a12a9e8f1eb4b6b51cad70b88bf6e5b21b475458962e8099e76d259cb6  ./passport/log.jsonl
99681c5daab1371c6f071aba042cb564f5cebff0a92c160bcc13d99ecb17d91c  ./passport/log_tampered.jsonl
005977591d63553ef2b290bff4c1349cd1e20665128da2048151730ed812d0df  ./passport/registry.json
23d3fe21270f5245b581e277d72b81fa31f87a361d1031560f0d3631e858d735  ./proof_c.py
a4f4b5875ea83dbe8038caab26fdbe9a2682416bcf30914583a2fb81866028d4  ./run_output.txt
4b95bd26dcbfa49ba75015dfd03ffc5e6c910f72e4dfde64faa5608536bb8674  ./threshold_blob.bin
```
**Results — all four tests run refused, as required.** Scope: Proof C
never called the `reconstruct_epoch_secret` path; the F1 burn
defect (§§4.4, 9.3), in which that path succeeded for a burned epoch in the
build first tested (since fixed and re-proved), is not covered by these
four tests. Positive control:
untampered envelope opens byte-exact first.

| Test | Artefact | Observed refusal |
|---|---|---|
| T1 quorum (2 of 3-of-5) | threshold_blob.bin | `InsufficientShares` raised in the threshold layer before combining; no plaintext produced |
| T2 tampered envelope (final/tag byte flipped, offset 10554) | envelope_tampered.bin | `OpenFailed: ERR-OPEN-FAILED`; no plaintext |
| T3 post-burn (legitimate re-wrap → successor verified → epoch-1 burn, then open original) | envelope.bin / envelope_epoch2.bin | `OpenFailed: ERR-OPEN-FAILED`; epoch-2 successor still opens byte-exact |
| T4 tampered log (one `log_hash` hex char flipped) | tampered Passport bundle | Auditor exit 2, `V-1 FAIL: log_hash mismatch at index 0`; untampered log passes (exit 0, V-1…V-15 all PASS) |

T4 ran without out-of-band pins or anchors (auditor labels the run
UNANCHORED); the V-1 rejection does not depend on pins/anchors.

---

### A.4 Proof D — Measurements (Track 26)

**Claim.** Envelope overhead is constant; seal/open/re-wrap latencies are
KEM-bound at archive sizes.

**Script.** `evidence/proof-d/bench_track26.py`. Method: fresh envelope per
repetition; seal/open/re-wrap timed separately; sizes 1,024 / 16,384 /
262,144 B; 10 reps after 2 warm-up iterations per cell; timer
`time.perf_counter_ns`; single-threaded; two runs preserved (Run 1 under
parallel load, Run 2 quieter — headline). Every timed open was asserted
byte-equal to the input; every re-wrap successor was opened and asserted
byte-equal.

**Exact command** (per the harness's own header).

```bash
~/workspace/nirvq-prod-verify/nirvq-system-main/.venv/bin/python ~/workspace/nirvq-ethereum-paper/evidence/proof-d/bench_track26.py
```

**Complete environment** (identical in both runs, as recorded in
`raw_results.json`):

| Item | Value |
|---|---|
| CPU | AMD EPYC 9D25 126-Core Processor |
| vCPUs visible | 4 (shared) |
| Platform | Linux-7.0.0-44-generic-x86_64-with-glibc2.39 |
| Python | 3.12.3 (main, Aug 31 2026, 10:18:26) [GCC 13.3.0] |
| liboqs | 0.16.0 |
| liboqs-python | 0.16.0.2 (pip list) |
| `cryptography` | 51.0.1 |
| Backend | RealKemBackend (liboqs, ML-KEM-768 + HQC-3/HQC-192) |
| Profile | VAULT |
| Repetitions | 10 per cell after 2 warm-up iterations |
| Timer | `time.perf_counter_ns` |
| Single-threaded | true |

**Size table (both runs identical).**

| Payload (B) | Envelope (B) | Overhead (B) | Overhead (% of payload) | Successor envelope (B) | Passport stub (B) | Passport `seal` entry (B) |
|---|---|---|---|---|---|---|
| 1,024 | 11,519 | 10,495 | 1024.9023 | 11,519 | 32 | 475 |
| 16,384 | 26,879 | 10,495 | 64.0564 | 26,879 | 32 | 475 |
| 262,144 | 272,639 | 10,495 | 4.0035 | 272,639 | 32 | 475 |

**Complete summary statistics — Run 2 (headline, quieter)** (n = 10 per cell; ms).

| Payload (B) | Operation | Median | Min | Max | Mean |
|---|---|---|---|---|---|
| 1,024 | seal | 16.7408 | 16.4605 | 20.0319 | 17.2662 |
| 1,024 | open | 24.9323 | 24.7213 | 39.9818 | 26.692 |
| 1,024 | rewrap | 43.4109 | 42.1802 | 65.8828 | 45.9934 |
| 16,384 | seal | 17.2634 | 16.8907 | 17.8432 | 17.313 |
| 16,384 | open | 28.1457 | 25.5118 | 71.1642 | 35.2403 |
| 16,384 | rewrap | 43.0183 | 41.7666 | 68.8133 | 45.4166 |
| 262,144 | seal | 18.8583 | 18.5078 | 21.4371 | 19.2157 |
| 262,144 | open | 29.6413 | 26.1134 | 59.2369 | 34.6436 |
| 262,144 | rewrap | 44.216 | 43.1556 | 64.8838 | 46.6077 |

**Complete summary statistics — Run 1 (contended, preserved)** (n = 10 per cell; ms).

| Payload (B) | Operation | Median | Min | Max | Mean |
|---|---|---|---|---|---|
| 1,024 | seal | 72.0724 | 18.8927 | 92.1309 | 56.4164 |
| 1,024 | open | 93.0585 | 26.8425 | 205.0997 | 101.9217 |
| 1,024 | rewrap | 168.5161 | 97.1471 | 200.6938 | 155.7556 |
| 16,384 | seal | 82.4628 | 19.9146 | 96.8764 | 63.9418 |
| 16,384 | open | 65.6694 | 26.4306 | 89.54 | 58.1888 |
| 16,384 | rewrap | 85.3898 | 53.2825 | 101.7672 | 80.8781 |
| 262,144 | seal | 19.1114 | 18.0695 | 30.2016 | 20.7303 |
| 262,144 | open | 26.754 | 25.3679 | 29.9751 | 27.2206 |
| 262,144 | rewrap | 44.6398 | 42.8807 | 113.0955 | 57.6254 |

**Complete raw timing records — Run 2** (`raw_timings_run2.csv`,
120 rows: 90 timed + 30 Passport-size):

```csv
payload_bytes,operation,rep,latency_ns,latency_ms,envelope_bytes,passport_entry_json_bytes
1024,seal,0,16545908,16.5459,11519,
1024,seal,1,16575443,16.5754,11519,
1024,seal,2,16460471,16.4605,11519,
1024,seal,3,17197766,17.1978,11519,
1024,seal,4,20031918,20.0319,11519,
1024,seal,5,17362404,17.3624,11519,
1024,seal,6,18453941,18.4539,11519,
1024,seal,7,16867862,16.8679,11519,
1024,seal,8,16613740,16.6137,11519,
1024,seal,9,16552909,16.5529,11519,
1024,open,0,25311257,25.3113,11519,
1024,open,1,25037897,25.0379,11519,
1024,open,2,24819840,24.8198,11519,
1024,open,3,24721272,24.7213,11519,
1024,open,4,24826660,24.8267,11519,
1024,open,5,24826599,24.8266,11519,
1024,open,6,24749213,24.7492,11519,
1024,open,7,39981773,39.9818,11519,
1024,open,8,25107892,25.1079,11519,
1024,open,9,27537837,27.5378,11519,
1024,rewrap,0,45709824,45.7098,11519,
1024,rewrap,1,42458748,42.4587,11519,
1024,rewrap,2,43445278,43.4453,11519,
1024,rewrap,3,65882834,65.8828,11519,
1024,rewrap,4,43992278,43.9923,11519,
1024,rewrap,5,47420340,47.4203,11519,
1024,rewrap,6,42877446,42.8774,11519,
1024,rewrap,7,43376495,43.3765,11519,
1024,rewrap,8,42590416,42.5904,11519,
1024,rewrap,9,42180160,42.1802,11519,
1024,passport_seal_entry_size,0,,,11519,475
1024,passport_seal_entry_size,1,,,11519,475
1024,passport_seal_entry_size,2,,,11519,475
1024,passport_seal_entry_size,3,,,11519,475
1024,passport_seal_entry_size,4,,,11519,475
1024,passport_seal_entry_size,5,,,11519,475
1024,passport_seal_entry_size,6,,,11519,475
1024,passport_seal_entry_size,7,,,11519,475
1024,passport_seal_entry_size,8,,,11519,475
1024,passport_seal_entry_size,9,,,11519,475
16384,seal,0,16950696,16.9507,26879,
16384,seal,1,17172258,17.1723,26879,
16384,seal,2,17843205,17.8432,26879,
16384,seal,3,17216595,17.2166,26879,
16384,seal,4,17212349,17.2123,26879,
16384,seal,5,17761532,17.7615,26879,
16384,seal,6,17310196,17.3102,26879,
16384,seal,7,17358928,17.3589,26879,
16384,seal,8,16890706,16.8907,26879,
16384,seal,9,17413250,17.4133,26879,
16384,open,0,28670415,28.6704,26879,
16384,open,1,31600811,31.6008,26879,
16384,open,2,27505257,27.5053,26879,
16384,open,3,26010346,26.0103,26879,
16384,open,4,45117637,45.1176,26879,
16384,open,5,27620911,27.6209,26879,
16384,open,6,71164236,71.1642,26879,
16384,open,7,26140010,26.14,26879,
16384,open,8,25511757,25.5118,26879,
16384,open,9,43061352,43.0614,26879,
16384,rewrap,0,41766599,41.7666,26879,
16384,rewrap,1,68813349,68.8133,26879,
16384,rewrap,2,42229604,42.2296,26879,
16384,rewrap,3,43275543,43.2755,26879,
16384,rewrap,4,42890095,42.8901,26879,
16384,rewrap,5,42999639,42.9996,26879,
16384,rewrap,6,43036995,43.037,26879,
16384,rewrap,7,43380320,43.3803,26879,
16384,rewrap,8,43663585,43.6636,26879,
16384,rewrap,9,42110655,42.1107,26879,
16384,passport_seal_entry_size,0,,,26879,475
16384,passport_seal_entry_size,1,,,26879,475
16384,passport_seal_entry_size,2,,,26879,475
16384,passport_seal_entry_size,3,,,26879,475
16384,passport_seal_entry_size,4,,,26879,475
16384,passport_seal_entry_size,5,,,26879,475
16384,passport_seal_entry_size,6,,,26879,475
16384,passport_seal_entry_size,7,,,26879,475
16384,passport_seal_entry_size,8,,,26879,475
16384,passport_seal_entry_size,9,,,26879,475
262144,seal,0,20322574,20.3226,272639,
262144,seal,1,21437146,21.4371,272639,
262144,seal,2,18596975,18.597,272639,
262144,seal,3,18956945,18.9569,272639,
262144,seal,4,18507751,18.5078,272639,
262144,seal,5,18759700,18.7597,272639,
262144,seal,6,19145949,19.1459,272639,
262144,seal,7,18596515,18.5965,272639,
262144,seal,8,18723034,18.723,272639,
262144,seal,9,19110796,19.1108,272639,
262144,open,0,26485458,26.4855,272639,
262144,open,1,26289233,26.2892,272639,
262144,open,2,26129564,26.1296,272639,
262144,open,3,41387391,41.3874,272639,
262144,open,4,33627110,33.6271,272639,
262144,open,5,31854261,31.8543,272639,
262144,open,6,47884796,47.8848,272639,
262144,open,7,26113390,26.1134,272639,
262144,open,8,59236855,59.2369,272639,
262144,open,9,27428393,27.4284,272639,
262144,rewrap,0,44494692,44.4947,272639,
262144,rewrap,1,49668613,49.6686,272639,
262144,rewrap,2,64883785,64.8838,272639,
262144,rewrap,3,44364286,44.3643,272639,
262144,rewrap,4,43155583,43.1556,272639,
262144,rewrap,5,44067701,44.0677,272639,
262144,rewrap,6,43541783,43.5418,272639,
262144,rewrap,7,43280710,43.2807,272639,
262144,rewrap,8,45028863,45.0289,272639,
262144,rewrap,9,43590966,43.591,272639,
262144,passport_seal_entry_size,0,,,272639,475
262144,passport_seal_entry_size,1,,,272639,475
262144,passport_seal_entry_size,2,,,272639,475
262144,passport_seal_entry_size,3,,,272639,475
262144,passport_seal_entry_size,4,,,272639,475
262144,passport_seal_entry_size,5,,,272639,475
262144,passport_seal_entry_size,6,,,272639,475
262144,passport_seal_entry_size,7,,,272639,475
262144,passport_seal_entry_size,8,,,272639,475
262144,passport_seal_entry_size,9,,,272639,475
```
**Complete raw timing records — Run 1 (contended)** (`raw_timings_run1.csv`,
120 rows: 90 timed + 30 Passport-size):

```csv
payload_bytes,operation,rep,latency_ns,latency_ms,envelope_bytes,passport_entry_json_bytes
1024,seal,0,71044176,71.0442,11519,
1024,seal,1,18892729,18.8927,11519,
1024,seal,2,75630335,75.6303,11519,
1024,seal,3,24842073,24.8421,11519,
1024,seal,4,78137505,78.1375,11519,
1024,seal,5,22553891,22.5539,11519,
1024,seal,6,73100571,73.1006,11519,
1024,seal,7,21616675,21.6167,11519,
1024,seal,8,92130865,92.1309,11519,
1024,seal,9,86214992,86.215,11519,
1024,open,0,205099657,205.0997,11519,
1024,open,1,192237555,192.2376,11519,
1024,open,2,104856394,104.8564,11519,
1024,open,3,98417065,98.4171,11519,
1024,open,4,87699850,87.6998,11519,
1024,open,5,26842523,26.8425,11519,
1024,open,6,87569344,87.5693,11519,
1024,open,7,79122804,79.1228,11519,
1024,open,8,29113069,29.1131,11519,
1024,open,9,108258778,108.2588,11519,
1024,rewrap,0,190458677,190.4587,11519,
1024,rewrap,1,169599048,169.599,11519,
1024,rewrap,2,167433239,167.4332,11519,
1024,rewrap,3,97147140,97.1471,11519,
1024,rewrap,4,109336373,109.3364,11519,
1024,rewrap,5,200693829,200.6938,11519,
1024,rewrap,6,189346078,189.3461,11519,
1024,rewrap,7,122981912,122.9819,11519,
1024,rewrap,8,109916965,109.917,11519,
1024,rewrap,9,200642793,200.6428,11519,
1024,passport_seal_entry_size,0,,,11519,475
1024,passport_seal_entry_size,1,,,11519,475
1024,passport_seal_entry_size,2,,,11519,475
1024,passport_seal_entry_size,3,,,11519,475
1024,passport_seal_entry_size,4,,,11519,475
1024,passport_seal_entry_size,5,,,11519,475
1024,passport_seal_entry_size,6,,,11519,475
1024,passport_seal_entry_size,7,,,11519,475
1024,passport_seal_entry_size,8,,,11519,475
1024,passport_seal_entry_size,9,,,11519,475
16384,seal,0,23562514,23.5625,26879,
16384,seal,1,82805458,82.8055,26879,
16384,seal,2,19914572,19.9146,26879,
16384,seal,3,88763965,88.764,26879,
16384,seal,4,82120230,82.1202,26879,
16384,seal,5,22350205,22.3502,26879,
16384,seal,6,91175372,91.1754,26879,
16384,seal,7,90874151,90.8742,26879,
16384,seal,8,96876353,96.8764,26879,
16384,seal,9,40974942,40.9749,26879,
16384,open,0,58851537,58.8515,26879,
16384,open,1,79276324,79.2763,26879,
16384,open,2,32003205,32.0032,26879,
16384,open,3,89540009,89.54,26879,
16384,open,4,80845638,80.8456,26879,
16384,open,5,36789614,36.7896,26879,
16384,open,6,72487281,72.4873,26879,
16384,open,7,27020170,27.0202,26879,
16384,open,8,78643775,78.6438,26879,
16384,open,9,26430556,26.4306,26879,
16384,rewrap,0,53282543,53.2825,26879,
16384,rewrap,1,97708762,97.7088,26879,
16384,rewrap,2,96021121,96.0211,26879,
16384,rewrap,3,92087971,92.088,26879,
16384,rewrap,4,101767160,101.7672,26879,
16384,rewrap,5,89734972,89.735,26879,
16384,rewrap,6,67628101,67.6281,26879,
16384,rewrap,7,81044646,81.0446,26879,
16384,rewrap,8,66720300,66.7203,26879,
16384,rewrap,9,62785468,62.7855,26879,
16384,passport_seal_entry_size,0,,,26879,475
16384,passport_seal_entry_size,1,,,26879,475
16384,passport_seal_entry_size,2,,,26879,475
16384,passport_seal_entry_size,3,,,26879,475
16384,passport_seal_entry_size,4,,,26879,475
16384,passport_seal_entry_size,5,,,26879,475
16384,passport_seal_entry_size,6,,,26879,475
16384,passport_seal_entry_size,7,,,26879,475
16384,passport_seal_entry_size,8,,,26879,475
16384,passport_seal_entry_size,9,,,26879,475
262144,seal,0,18104727,18.1047,272639,
262144,seal,1,18607241,18.6072,272639,
262144,seal,2,18069514,18.0695,272639,
262144,seal,3,18506790,18.5068,272639,
262144,seal,4,18901602,18.9016,272639,
262144,seal,5,20751848,20.7518,272639,
262144,seal,6,19623855,19.6239,272639,
262144,seal,7,19321222,19.3212,272639,
262144,seal,8,25214802,25.2148,272639,
262144,seal,9,30201553,30.2016,272639,
262144,open,0,29473780,29.4738,272639,
262144,open,1,26463615,26.4636,272639,
262144,open,2,29975133,29.9751,272639,
262144,open,3,27044396,27.0444,272639,
262144,open,4,27354541,27.3545,272639,
262144,open,5,28792138,28.7921,272639,
262144,open,6,26088873,26.0889,272639,
262144,open,7,25879209,25.8792,272639,
262144,open,8,25367932,25.3679,272639,
262144,open,9,25766309,25.7663,272639,
262144,rewrap,0,49362713,49.3627,272639,
262144,rewrap,1,43174942,43.1749,272639,
262144,rewrap,2,43033019,43.033,272639,
262144,rewrap,3,42880741,42.8807,272639,
262144,rewrap,4,113095522,113.0955,272639,
262144,rewrap,5,45906149,45.9061,272639,
262144,rewrap,6,64089033,64.089,272639,
262144,rewrap,7,88148753,88.1488,272639,
262144,rewrap,8,43373530,43.3735,272639,
262144,rewrap,9,43189343,43.1893,272639,
262144,passport_seal_entry_size,0,,,272639,475
262144,passport_seal_entry_size,1,,,272639,475
262144,passport_seal_entry_size,2,,,272639,475
262144,passport_seal_entry_size,3,,,272639,475
262144,passport_seal_entry_size,4,,,272639,475
262144,passport_seal_entry_size,5,,,272639,475
262144,passport_seal_entry_size,6,,,272639,475
262144,passport_seal_entry_size,7,,,272639,475
262144,passport_seal_entry_size,8,,,272639,475
262144,passport_seal_entry_size,9,,,272639,475
```
**Results (Run 2 medians).** Overhead **+10,495 B constant** at all sizes
(identical across all 60 envelopes in both runs). 1 KB: seal 16.74 ms /
open 24.93 ms / re-wrap 43.41 ms. 256 KB: 18.86 / 29.64 / 44.22 ms.
Passport `seal` entry 475 B serialised, payload-independent (+32 B stub).
Run 1 (contended) small-payload medians up to ~4× higher (1 KB re-wrap
168.5 ms) — preserved, not discarded. Reference-implementation numbers on
one shared VM: indicative, not production benchmarks.

---

### A.5 Proof E — Ethereum anchoring (Track 27 + coordinator anchor)

**Claim (as executed).** A Passport root hash can be committed in an
Ethereum-format transaction and verified from chain data. **Chain status:
local EVM execution (Ganache, chainId 1337, ephemeral, single-node) plus
an executed broadcast of the same demo root on the Sepolia public test
network (chainId 11155111). No mainnet anchor was performed.** The
programme-time Sepolia attempt is recorded in full below (blocked: all
usable faucets required an account, a mainnet balance, or an interactive
browser session); the founder then funded a fresh address and the
broadcast recorded below was executed and confirmed.

**Scripts.** `evidence/proof-e/anchor.js` (demo root),
`evidence/proof-e/anchor2.js` (Passport-log root).

**Exact commands.**

```bash
cd ~/workspace/nirvq-ethereum-paper/track27
npm init -y && npm install ganache ethers@6
node anchor.js
node anchor2.js
printf "NIRVQ-ETHEREUM-PAPER-ANCHOR-DEMO" | sha256sum
# → 443af1a38a972a5d8aa74fdb947830d0e3546efa24740b256280e09bd2bcdcde (independent root check)
```

**Recorded run summary** (`README.txt`):

```text
LOCAL-CHAIN execution — Ganache local EVM, NOT mainnet, NOT Sepolia
Root: 0x443af1a38a972a5d8aa74fdb947830d0e3546efa24740b256280e09bd2bcdcde
TxHash: 0x5df9109bb11d1813ac7f4dc4173146b596915f04e4e4c95867f61ace047f4fea
Block: 1
GasUsed: 21512
Status: 1
Calldata matches root: true
Note: signed raw tx bytes were not exposed by the JsonRpcSigner path; raw_rpc_transaction in anchor-result.json / tx.json is the chain-returned transaction object (v/r/s included in raw RPC where provided by Ganache).
```
**Complete anchor record 1 — demo root** (`anchor-result.json`: chain,
root, transaction response, raw RPC transaction, receipt, raw RPC receipt,
block, raw RPC block, and verification):

```json
{
  "label": "LOCAL-CHAIN execution — Ganache local EVM, NOT mainnet, NOT Sepolia",
  "chain": {
    "type": "LOCAL-CHAIN",
    "engine": "ganache",
    "chainId": 1337,
    "rpc": "http://127.0.0.1:8545 (local process, ephemeral)",
    "blockNumberBefore": 0
  },
  "anchor_input": {
    "type": "string",
    "value": "NIRVQ-ETHEREUM-PAPER-ANCHOR-DEMO",
    "note": "evidence/proof-a/ was absent at run time (checked 2026-12-08), so no Passport file hash was anchored; string root only, per task instruction."
  },
  "root_hash_sha256": "0x443af1a38a972a5d8aa74fdb947830d0e3546efa24740b256280e09bd2bcdcde",
  "root_hash_bytes32": "0x443af1a38a972a5d8aa74fdb947830d0e3546efa24740b256280e09bd2bcdcde",
  "from": "0xDF1E60955bACAB359DA11A90aeB7E755a1eA5d65",
  "to": "0x000000000000000000000000000000000000dEaD",
  "tx_hash": "0x5df9109bb11d1813ac7f4dc4173146b596915f04e4e4c95867f61ace047f4fea",
  "transaction_response": {
    "hash": "0x5df9109bb11d1813ac7f4dc4173146b596915f04e4e4c95867f61ace047f4fea",
    "to": "0x000000000000000000000000000000000000dEaD",
    "from": "0xDF1E60955bACAB359DA11A90aeB7E755a1eA5d65",
    "nonce": 0,
    "data": "0x443af1a38a972a5d8aa74fdb947830d0e3546efa24740b256280e09bd2bcdcde",
    "value": "0",
    "chainId": "1337",
    "gasLimit": "21512",
    "gasPrice": "1107421875"
  },
  "raw_rpc_transaction": {
    "type": "0x2",
    "hash": "0x5df9109bb11d1813ac7f4dc4173146b596915f04e4e4c95867f61ace047f4fea",
    "chainId": "0x539",
    "nonce": "0x0",
    "blockHash": "0x0a55260f55680a1c6e79da5909ce2807aa777e28ababe048d43680783a14dd76",
    "blockNumber": "0x1",
    "transactionIndex": "0x0",
    "from": "0xdf1e60955bacab359da11a90aeb7e755a1ea5d65",
    "to": "0x000000000000000000000000000000000000dead",
    "value": "0x0",
    "maxPriorityFeePerGas": "0x3b9aca00",
    "maxFeePerGas": "0x4201eab3",
    "gasPrice": "0x4201eab3",
    "gas": "0x5408",
    "input": "0x443af1a38a972a5d8aa74fdb947830d0e3546efa24740b256280e09bd2bcdcde",
    "accessList": [],
    "v": "0x1",
    "r": "0xcc900cdecf8b115eb97e09e4151238f7e8d3ae6c80535239753919fffad5ee96",
    "s": "0x366c7b5d6b7a38be2d6727784a041e8999c326fe0ed05529076424ace72fb9fb",
    "yParity": "0x1"
  },
  "receipt": {
    "transactionHash": "0x5df9109bb11d1813ac7f4dc4173146b596915f04e4e4c95867f61ace047f4fea",
    "blockNumber": 1,
    "blockHash": "0x0a55260f55680a1c6e79da5909ce2807aa777e28ababe048d43680783a14dd76",
    "status": 1,
    "gasUsed": "21512",
    "cumulativeGasUsed": "21512",
    "gasPrice": "1107421875",
    "from": "0xDF1E60955bACAB359DA11A90aeB7E755a1eA5d65",
    "to": "0x000000000000000000000000000000000000dEaD",
    "index": 0
  },
  "raw_rpc_receipt": {
    "transactionHash": "0x5df9109bb11d1813ac7f4dc4173146b596915f04e4e4c95867f61ace047f4fea",
    "transactionIndex": "0x0",
    "blockNumber": "0x1",
    "blockHash": "0x0a55260f55680a1c6e79da5909ce2807aa777e28ababe048d43680783a14dd76",
    "from": "0xdf1e60955bacab359da11a90aeb7e755a1ea5d65",
    "to": "0x000000000000000000000000000000000000dead",
    "cumulativeGasUsed": "0x5408",
    "gasUsed": "0x5408",
    "contractAddress": null,
    "logs": [],
    "logsBloom": "0x00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000",
    "status": "0x1",
    "effectiveGasPrice": "0x4201eab3",
    "type": "0x2"
  },
  "block": {
    "number": 1,
    "hash": "0x0a55260f55680a1c6e79da5909ce2807aa777e28ababe048d43680783a14dd76",
    "parentHash": "0x519d7482086b9be535382ce80e482723d4c7001b565ac587e389911a88ccb0dd",
    "timestamp": 1796688563,
    "transactions": [
      "0x5df9109bb11d1813ac7f4dc4173146b596915f04e4e4c95867f61ace047f4fea"
    ]
  },
  "raw_rpc_block": {
    "hash": "0x0a55260f55680a1c6e79da5909ce2807aa777e28ababe048d43680783a14dd76",
    "parentHash": "0x519d7482086b9be535382ce80e482723d4c7001b565ac587e389911a88ccb0dd",
    "sha3Uncles": "0x1dcc4de8dec75d7aab85b567b6ccd41ad312451b948a7413f0a142fd40d49347",
    "miner": "0x0000000000000000000000000000000000000000",
    "stateRoot": "0xed1d03cff3ceaa0ba5ada626035e5bec81335bf326f73f2599d1de03640bc65d",
    "transactionsRoot": "0x428377ce3b35304bca7956bb95bdc0b5703943d05e3d338c4fde766359a4fefb",
    "receiptsRoot": "0xb9782414b4a013cd1eade976f53d1af080f0b2aeb145fa47dac8e30b5fcf159f",
    "logsBloom": "0x00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000",
    "difficulty": "0x0",
    "number": "0x1",
    "gasLimit": "0x1c9c380",
    "gasUsed": "0x5408",
    "timestamp": "0x6b174ab3",
    "extraData": "0x",
    "mixHash": "0x2dce560685d667188424ae2080cfa4d3092b09b56bdfaaa8de90dca604ba02e5",
    "nonce": "0x0000000000000000",
    "totalDifficulty": "0x0",
    "baseFeePerGas": "0x342770c0",
    "withdrawalsRoot": "0x56e81f171bcc55a6ff8345e692c0f86e5b48e01b996cadc001622fb5e363b421",
    "size": "0x2b8",
    "transactions": [
      {
        "type": "0x2",
        "hash": "0x5df9109bb11d1813ac7f4dc4173146b596915f04e4e4c95867f61ace047f4fea",
        "chainId": "0x539",
        "nonce": "0x0",
        "blockHash": "0x0a55260f55680a1c6e79da5909ce2807aa777e28ababe048d43680783a14dd76",
        "blockNumber": "0x1",
        "transactionIndex": "0x0",
        "from": "0xdf1e60955bacab359da11a90aeb7e755a1ea5d65",
        "to": "0x000000000000000000000000000000000000dead",
        "value": "0x0",
        "maxPriorityFeePerGas": "0x3b9aca00",
        "maxFeePerGas": "0x4201eab3",
        "gasPrice": "0x4201eab3",
        "gas": "0x5408",
        "input": "0x443af1a38a972a5d8aa74fdb947830d0e3546efa24740b256280e09bd2bcdcde",
        "accessList": [],
        "v": "0x1",
        "r": "0xcc900cdecf8b115eb97e09e4151238f7e8d3ae6c80535239753919fffad5ee96",
        "s": "0x366c7b5d6b7a38be2d6727784a041e8999c326fe0ed05529076424ace72fb9fb",
        "yParity": "0x1"
      }
    ],
    "uncles": [],
    "withdrawals": []
  },
  "balance_before_wei": "1000000000000000000000",
  "verification": {
    "calldata_in_reread_tx": "0x443af1a38a972a5d8aa74fdb947830d0e3546efa24740b256280e09bd2bcdcde",
    "expected_root": "0x443af1a38a972a5d8aa74fdb947830d0e3546efa24740b256280e09bd2bcdcde",
    "calldata_matches_root": true,
    "reread_from": "0xDF1E60955bACAB359DA11A90aeB7E755a1eA5d65",
    "reread_to": "0x000000000000000000000000000000000000dEaD",
    "reread_blockNumber": 1,
    "receipt_status": 1,
    "receipt_blockNumber": 1
  },
  "verified_at_note": "Re-read performed in same run via eth_getTransactionByHash / provider.getTransaction(txHash) against the local Ganache chain; calldata equality checked programmatically."
}
```
**Complete anchor record 2 — Proof-A Passport log root**
(`anchor2-result.json`):

```json
{
  "label": "LOCAL-CHAIN execution — Ganache local EVM, NOT mainnet, NOT Sepolia",
  "anchored_artefact": "evidence/proof-a/log.jsonl (Passport log of the Proof-A sealed keystore-style backup)",
  "passport_log_sha256": "0x00778dfa295c7e40ecc6ff864db68cc1018962b30493fe749eeaca6f1a303731",
  "envelope_sha256": "0xf8dc75efe5a84ff1b95f0df55e8b0f4cf01886f5c2f38e419cadb10042730366",
  "from": "0x31629dA51551dF2ee1AE3aa351210F50AE84004c",
  "to": "0x000000000000000000000000000000000000dEaD",
  "tx_hash": "0x777ed1d084ebf54c3b40f968ee409c11afc91d6837bbd3804d4001eefc92e5f4",
  "block_number": 1,
  "block_hash": "0x5cd9375193b185f51571d5cc4051dfa85d7278c007ff30b6e905f2252660f4a4",
  "status": 1,
  "gas_used": "21500",
  "calldata_in_reread_tx": "0x00778dfa295c7e40ecc6ff864db68cc1018962b30493fe749eeaca6f1a303731",
  "calldata_matches_log_root": true
}
```
**Complete Sepolia attempt record** (`route2-sepolia-attempt.json` —
programme-time outcome: BLOCKED; no Sepolia ETH obtained, no Sepolia
transaction sent. This record is reproduced verbatim as the programme's
own log of the attempt; it is superseded by the executed broadcast
recorded after the table below):

```json
{
  "label": "Route 2 — public Sepolia attempt, NO public-chain anchor performed",
  "date_checked": "2026-12-08",
  "constraint_applied": "No account creation with real credentials, no private key accepted/used, no stored credential used, per task instructions.",
  "address_considered": "0xDF1E60955bACAB359DA11A90aeB7E755a1eA5d65 (Ganache local account; fresh, no mainnet history, no mainnet balance known/used)",
  "faucets_checked_via_public_sources": [
    {"name": "Google Cloud Web3 Faucet", "requirement": "Sign in with a Google account; rate-limited per Google account and address; FAQ/mainnet check of 0.001 ETH may apply", "blocked_by": "Requires Google account sign-in — an account/secret flow prohibited in this task."},
    {"name": "Alchemy Sepolia Faucet", "requirement": "No Alchemy account, but receiving address must hold >=0.001 ETH on Ethereum mainnet, have real mainnet transaction activity, and low testnet balance", "blocked_by": "Fresh local address has no mainnet balance/history; obtaining mainnet ETH would require real funds / an external funded account, which was not used."},
    {"name": "QuickNode", "requirement": "Small mainnet balance check", "blocked_by": "Same mainnet-balance gate."},
    {"name": "Chainstack", "requirement": "Chainstack API key + 0.08 ETH on mainnet per cited comparison", "blocked_by": "API key (credential) + mainnet-balance gate."},
    {"name": "LearnWeb3", "requirement": "GitHub authentication", "blocked_by": "GitHub account auth — prohibited account flow in this task."},
    {"name": "Chainlink Faucet", "requirement": "Connect a wallet (MetaMask / WalletConnect / Coinbase Wallet) in a live browser", "blocked_by": "Requires live-browser wallet interaction; this subagent cannot operate a live browser."},
    {"name": "pk910 PoW Faucet (sepolia-faucet.pk910.de)", "requirement": "No account and no mainnet balance in cited sources; instead browser-based proof-of-work mining in an interactive session", "blocked_by": "Only nominally no-account route found, but it requires an interactive live-browser mining/claim session. This subagent has no live-browser control, so no claim could be executed or verified from here; no funds were obtained via this route in this run."}
  ],
  "outcome": "BLOCKED — no Sepolia ETH obtained, no Sepolia transaction sent, no public-chain anchor performed.",
  "sources_note": "Requirements summarised from public faucet-comparison pages checked 2026-12-08 via web search (onchainwiki Sepolia faucet page checked Dec 7 2026, Metana faucet comparison checked Nov 12 2026, MEXC guide checked Nov 16 2026); faucet terms change, pages themselves are final authority."
}
```
| Anchor | Payload | Tx hash | Block | Status | Gas | Verification |
|---|---|---|---|---|---|---|
| 1 (demo root) | SHA-256("NIRVQ-ETHEREUM-PAPER-ANCHOR-DEMO") = `0x443af1a38a972a5d8aa74fdb947830d0e3546efa24740b256280e09bd2bcdcde` | `0x5df9109bb11d1813ac7f4dc4173146b596915f04e4e4c95867f61ace047f4fea` | 1 | 1 | 21,512 | tx calldata re-read from chain == root |
| 2 (Passport log) | SHA-256 of Proof-A `log.jsonl` = `0x00778dfa295c7e40ecc6ff864db68cc1018962b30493fe749eeaca6f1a303731` | `0x777ed1d084ebf54c3b40f968ee409c11afc91d6837bbd3804d4001eefc92e5f4` | 1 | 1 | 21,500 | calldata == artefact hash; artefact hash recomputable from the bundle by any reader |
| 3 (demo root, Sepolia) | SHA-256("NIRVQ-ETHEREUM-PAPER-ANCHOR-DEMO") = `0x443af1a38a972a5d8aa74fdb947830d0e3546efa24740b256280e09bd2bcdcde` | [`0x53ebd0cf…5d99`](https://sepolia.etherscan.io/tx/0x53ebd0cf740756147cc488ea25c3b935d78467e78e9ff645b5b5caa792fd5d99) | 12292921 | 1 | 14,048 | tx `input` re-read from the public chain == root; record in `proof-e/sepolia/sepolia_anchor_result.json` |

**Executed Sepolia broadcast record** (`proof-e/sepolia/sepolia_anchor_result.json`,
summary reproduced verbatim; the artefact also carries the full receipt
and transaction objects):

```json
{
  "network": "sepolia",
  "chainId": 11155111,
  "address": "0x3Fa90bE0cbDa31709627dd3c8a600A1967bCe2c7",
  "root_bytes32": "0x443af1a38a972a5d8aa74fdb947830d0e3546efa24740b256280e09bd2bcdcde",
  "tx_hash": "0x53ebd0cf740756147cc488ea25c3b935d78467e78e9ff645b5b5caa792fd5d99",
  "block_number": 12292921,
  "status": 1,
  "gas_used": 14048,
  "input_matches_root": true,
  "explorer": "https://sepolia.etherscan.io/tx/0x53ebd0cf740756147cc488ea25c3b935d78467e78e9ff645b5b5caa792fd5d99"
}
```

Sepolia is a public **test network** whose ETH is valueless; this
broadcast demonstrates inclusion and confirmation on a public network.
**No mainnet anchor was performed.**

**Labels (mandatory, carried into the paper §8.5):** the two Ganache
transaction hashes resolve on no public explorer, and their gas figures
are Ganache's accounting, not mainnet costs (mainnet figures in §6.2 are
schedule-derived estimates); the Sepolia transaction resolves on the
public testnet explorer
([sepolia.etherscan.io](https://sepolia.etherscan.io/tx/0x53ebd0cf740756147cc488ea25c3b935d78467e78e9ff645b5b5caa792fd5d99))
and its 14,048 gas is a real testnet figure — still not a mainnet cost.
Finality/reorg behaviour of a real L1 anchor is analysed in §6.3; the
Sepolia broadcast demonstrates inclusion and confirmation on a public
network, not mainnet anchoring. **Disclosure:** Proof E's
second anchor (the Passport-log root) has **no** raw tx/receipt/block
artefacts in the bundle — only the summary JSON (`anchor2-result.json`) and
its script — and the two local anchors ran on **separate** ephemeral Ganache
instances (each records block 1 on its own instance).

---

### A.6 Claims-audit summary (Track 28)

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

### A.7 The companion bundle

The machine-readable companion remains `evidence/`, SHA-256-manifested in
`evidence/BUNDLE-SHA256-MANIFEST.txt` (reproduced in full at the head of
this appendix; recompute with `sha256sum -c BUNDLE-SHA256-MANIFEST.txt`
from inside `evidence/`): `proof-a/` (11 files) seal/open/verify artefacts and
scripts; `proof-b/` (17 files) re-wrap artefacts, envelopes before/after, Passport
log; `proof-c/` (12 files) failure-proof artefacts and manifest; `proof-d/`
(7 files)
benchmark harness and raw timing data, both runs; `proof-e/` (11 files) anchoring
artefacts for both local-chain transactions, both anchor scripts, the
Sepolia-blockage record, and the executed Sepolia broadcast record
(`proof-e/sepolia/`); plus the manifest itself (58 hashed files in
total). The Proof-A `envelope.bin` hash prefix is `f8dc75ef…`, as the
bundle and manifest agree. Track reports for all
29 tracks are in `track01/`–`track29/`; the claims inventory is
`track28/REPORT.md`; the bibliography is `track29/REPORT.md` (also copied
to `REFERENCES.md`). Nothing in §§1–11 depends on opening the bundle: the
proof records themselves are reproduced above.
