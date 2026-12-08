# Sealing Solana's Long-Lived Secrets

## Post-quantum archive protection for validator, staking, protocol and custody infrastructure — without a protocol change

**NIRVQ Team** · December 2026

## Status & Limits (index)

- **Status:** December 2026. NIRVQ is a **pre-production reference
  implementation**, pre-revenue, with no customers and no letters of
  intent. An independent security and cryptographic review package
  has been **prepared; no firm has been engaged** and no review has
  taken place.
- **The envelope claim, at its graded strength:** the NVQ4 envelope
  (ML-KEM-768 + HQC-192 + a threshold-held anchor secret) holds if
  **at least one of its three legs stays secret** — a **plausible
  conjecture, not a proven theorem** (§4.1, §9.2). ML-KEM is
  FIPS 203; HQC is NIST-selected and is **not** a FIPS standard.
- **Custody as shipped:** custodian processes separated on **one
  machine**, one operator; the file key store is cleartext (0600);
  the PKCS#11/HSM seam is untested and fails closed; epoch-key
  persistence (G6) is opt-in, default-off, and its wired-CLI port is
  pending (§4.6, §9.3).
- **What the proofs are:** §8's demonstrations were executed against
  the reference implementation with **synthetic test data only** and
  are reproduced in full in Appendix A. The verifier's own labels
  (e.g. `LOCAL-LOG-SIMULATED-CUSTODIANS`, `UNANCHORED`) are carried
  verbatim wherever a verdict is quoted.
- **What this paper never claims:** that NIRVQ makes Solana
  transactions quantum-resistant (it does not touch transaction
  authorisation — §2.4, §8 of the argument in §2.6), that sealing a
  backup extends an Ed25519 authority's own life against a quantum
  adversary (the public key is already public — §2.1), or that epoch
  burn erases copies made before the burn (it is application-level
  revocation — §5.6).

## Abstract

Solana has two distinct quantum problems, and they are usually
conflated. The first is authorisation: every Solana signature is
Ed25519, and — unlike Bitcoin's hashed output types or Ethereum's
hash-derived addresses — a Solana address *is* the raw public key, so
every account's key is exposed from the moment of creation, with no
hash-hiding period at any point in its life. Replacing Ed25519 is
the protocol's problem, and the protocol has begun it: a Falcon
verification precompile was proposed and closed unmerged in 2026, a
scheme-agnostic Keccak syscall sits at status Idea, and the Solana
Foundation's December 2026 roadmap targets a post-quantum
recovery-key program for Q1 2027 and hash-based consensus for the
end of 2027. This paper is about the second problem, which no
protocol change reaches: the **archives**. Solana's standard key
artefact is a plaintext JSON file — the toolchain offers no
encrypted keystore format at all — and the keys that matter most
(a validator's authorised withdrawer, a program's upgrade
authority, mint and multisig-member keys) must keep that plaintext
secret, through decades of host migrations, snapshot sprawl and
staff turnover, while every legitimate copy is indistinguishable
from a stolen one. Where those files are wrapped for storage, the
wraps are the classical public-key schemes — RSA, ECDH, X25519 —
that a cryptographically relevant quantum computer opens
retroactively.

We present NIRVQ, a post-quantum archive-sealing system, applied to
Solana's data classes: an NVQ4 envelope combining ML-KEM-768,
HQC-192 and a threshold-held anchor secret; header-only re-wrap
migration that moves a sealed archive to a new epoch and key set
**without decrypting it**; a per-object Ciphertext Passport whose
hash-chained record a third party can verify; epoch burn as
governed, auditable revocation; and an information-theoretic
one-time-pad tier for the smallest crown-jewel backups. We map each
Solana key class to a tier — and name the poor fits plainly: keys in
live signing service are not archive objects and are out of scope.
We design anchoring of Passport checkpoints to Solana itself (a
Memo-program transaction, recorded only at `finalized` commitment)
dual-anchored to Bitcoin via OpenTimestamps, following the
programme's block-979115 precedent. And we execute the
demonstrations rather than assert them: a synthetic validator
keypair backup sealed, reopened byte-identically and verified
through the third-party Passport path; a re-wrap executed with the
decryption entry point disabled; failure proofs in which
below-quorum opening, a tampered envelope, a post-burn opening and
a tampered log are all refused — including a re-run of the
burn-propagation regression whose original discovery, in the
Bitcoin programme, produced a real defect, a fix, and a merged
pull request; measurements confirming a constant 10,495-byte
envelope overhead from a 230-byte keypair file to 1 MiB; and a
Solana anchoring demonstration executed end-to-end on public
devnet: a Memo transaction carrying the root was broadcast and
recorded at `finalized` commitment (§8.5). The limitations are argued at full strength in
§9, including the strongest case against the paper's own premise;
§11 states the narrowed scope that survives it.

## 1. Introduction

### 1.1 Two problems, one adjective

"Quantum" names two different failures for Solana. In the first, a
future cryptographically relevant quantum computer (CRQC) runs
Shor's algorithm against Ed25519 public keys and forges signatures:
for ordinary accounts, for validator votes, and for the authorities
that control programs and mints. Solana is maximally exposed to
this failure *by design*: the address is the public key (32 bytes,
base58), so there is no point in any account's life at which its key
is hidden (§2.1). In the second failure, nothing is forged and
nothing on-chain happens at all: a backup file copied today — from
a validator host, a cloud snapshot, a CI artefact store, a
teammate's laptop — is read, either immediately (it is plaintext)
or years later (its public-key wrap is opened by the same CRQC).
The first failure belongs to the protocol. The second belongs to
whoever holds the archives, and it is already in progress under
purely classical attack.

### 1.2 What this paper does

This paper (i) inventories Solana's long-lived secret data and its
secrecy horizons (§2); (ii) states a threat model (§3); (iii)
describes the NIRVQ construction exactly as verified in the
reference build, at its graded claim strength (§4); (iv) maps
Solana's key classes to NIRVQ tiers, with the auditor's
verification protocol, custody topology, a worked 30-year
lifecycle, burn semantics and integration patterns (§5); (v)
designs dual anchoring — Solana for cadence, Bitcoin for horizon
(§6); (vi) specifies a bounded, test-keys-only pilot (§7);
(vii) executes its demonstrations and prints them in full (§8,
Appendix A); and (viii) argues its own limitations before its
conclusion (§§9–11).

### 1.3 What this paper does not claim

NIRVQ does not make Solana transactions quantum-resistant, does
not participate in signing, and does not extend the life of any
Ed25519 authority against a CRQC — an authority's public key is
on-chain, and sealing its backup protects the *backup*. NIRVQ is
not production software: §9.3 catalogues the shipped gaps (one
machine, one operator, cleartext file key store, an open seal/burn
deadlock) that block real authority backups today. Where the
protocol's own post-quantum programme is the right answer —
transaction authorisation, consensus signing — this paper concedes
the ground without reservation (§2.6).

## 2. The two quantum problems for Solana

### 2.1 Authorisation: the address is the public key

Solana's documentation states it without ornament: the public key
*is* the wallet's address — 32 bytes, base58-encoded — and every
account address is either an Ed25519 public key or a
program-derived address (PDA). A keypair file is the 32-byte secret
seed concatenated with the 32-byte public key, so the address is
byte-for-byte the public key. Keypair creation is local and the
address must be shared before the account can be funded: the
public key is public from creation. There is no hash-hiding period
at any lifecycle stage — not the qualified shelter Bitcoin's
hashed output types give an unspent output (the key appears only
at spend), nor Ethereum's (the address is a hash of the key until
the first outgoing transaction makes the key recoverable from its
signature). Dormancy adds nothing; rotation to a fresh Ed25519
keypair adds nothing, because the new address exposes the new key
identically. Shor's algorithm needs only the public key.

Three classes follow. **(a) Ordinary funded accounts** are exposed
by design; their protection is the protocol's migration problem.
**(b) Long-lived authorities** are the worst case: an upgrade
authority sits as an `Option<Pubkey>` in the program's ProgramData
account, and mint and freeze authorities sit in the mint account —
named on-chain, dormant for years, and each sufficient, if its
private half is ever recovered or its backup read, to seize what
it governs. **(c) PDAs are not directly Shor-exposed**: a PDA is
guaranteed off the Ed25519 curve, no private key exists, there is
no discrete logarithm to solve, and PDAs authorise through
`invoke_signed`, not signatures. But PDAs inherit exposure through
their control chain: break a program's Ed25519 upgrade authority
and you can replace the program and wield its PDAs. Ed25519 itself
is classically sound — RFC 8032 assigns it roughly 128-bit
classical security while conceding the quantum break — so the
exposure question of this section is purely the quantum one, and
its remedy is purely the protocol's (§2.4, §2.6). The archive
problem begins where that remedy cannot reach.

### 2.2 The validator key inventory

A Solana validator is not one key but a small, sharply
differentiated inventory, and any sealing scheme must be tiered by
its asymmetries. At the hot end, the **validator identity
keypair** must live as a plaintext file on the validator host —
the Agave documentation is explicit that it signs potentially
multiple times per second and must be stored as a hot wallet in a
keypair file on the same system the validator process runs — and
the **vote authority**, which signs every vote, is under the same
constraint and by default *is* the identity keypair. At the cold
end, the **authorised withdrawer** of the vote account controls
all accumulated rewards and every configurable aspect of the vote
account, including replacing itself; it is never needed in
operation, must not be stored on the validator, and its compromise
is the one failure in the inventory from which the operator has
no on-chain recovery. Between these poles sit keys that look like
secrets but are not (the vote-account and stake-account keypairs,
whose private halves confer no authority after account creation;
the deliberately disposable unstaked identity used for failover),
a consensus-safety state file that is not a key at all (the tower
file, whose value is freshness and singularity, not secrecy), and
— for an operator who self-stakes — the stake account's **staker**
and **withdrawer**, which replicate the vote account's hot/cold
split in miniature.

Every one of these keys shares one file format — a 64-byte JSON
array, secret seed concatenated with public key, stored as plain
text — with a BIP39 seed phrase as an equivalent second copy:
sealing one encoding and not the other seals nothing. Rotation is
real, asymmetric, and withdrawer-rooted. Identity rotation is
documented but is signed by the authorised withdrawer and leaves
the old identity in the leader schedule for up to two epochs;
vote-authority rotation is limited to once per epoch and takes
effect only at the next epoch boundary, so a compromised voter
cannot be revoked mid-epoch; withdrawer rotation, by contrast,
has no special handling or timing considerations. The hierarchy
is a tree rooted at the withdrawer: it can repair compromise of
every other key, and nothing can repair compromise of it. The
keys with the longest secrecy horizons are precisely the ones
used least often, held coldest, and most likely to exist as a
seed phrase on paper or a forgotten JSON file on an old
workstation.

### 2.3 Program and token authorities: the defining archive class

On Solana, upgradeability is not a pattern a developer adopts; it
is the default state the loader creates. A deployment produces
two accounts — an immutable program account whose address is the
program ID, and a ProgramData account holding the executable
bytecode, the last-deployed slot, and a single optional field:
the **upgrade authority**. Whoever signs as that authority can
copy new bytecode from a staged buffer account into the
ProgramData account, replacing the program's logic at an
unchanged address; can transfer the authority; and can close the
program and reclaim its rent. No timelock, quorum or delay exists
at the loader level; all governance is a property of the account
that holds the authority — a keypair file (the CLI default), a
hardware-wallet key, a Squads multisig vault PDA, or a governance
program's PDA. Setting the field to `None`
(`set-upgrade-authority --final`) is irreversible. Every
long-lived Solana program therefore sits in exactly one of three
archival states — rewritable by a secret, rewritable by an
on-chain quorum, or not rewritable at all — and the state is
publicly readable with `solana program show`. Buffers belong in
the threat model: because a transaction is capped in size, new
code reaches the chain through a buffer account written in chunks
under a buffer authority, and the buffer is the last point at
which the exact bytes of a future program exist on-chain before
they become the program; a sound pipeline has signers verify the
staged bytes *after* buffer authority is transferred to the
upgrade authority, since verifying before the transfer proves
nothing. Retained upgradeability also has the strongest
primary-source defence in the ecosystem's record: in its
incident report for 2 February 2022, Wormhole records that an
attacker minted 120,000 unbacked wrapped ETH through a
signature-verification bug, and that the vulnerability was closed
by an upgrade executed the following day — an approximately
16-hour incident closed at the original address. A finalised
program could not have been patched this way. The archival
question is therefore not whether upgradeability is dangerous —
it is, in proportion to the weakness of its custody — but which
failure a protocol prefers to be unable to survive: a key it
cannot revoke, or a bug it cannot fix.

The token side is a portfolio of the same shape. A mint account
names **mint** and **freeze** authorities, each independently
transferable and each permanently revocable by setting it to
none. Token-2022 appends an authority per extension: a
transfer-hook authority that can substitute the program every
transfer invokes; a transfer-fee authority; and, at the extreme,
a **permanent delegate** that can transfer or burn the balance of
every account of the mint — a power Solana's own documentation
summarises as "a permanent delegate can empty any account."
Metaplex adds an update authority in a further program, which
cannot move a token but can rename it and re-point the URI every
wallet displays. None of these keys expires; each must remain
secret from the mint's creation until its role is revoked, and
for the tokens that dominate value the mint and freeze roles are
never revoked, because revoking them ends the issuer's business.

Multisig moves the secret; it does not retire it. The token
programs' own m-of-n multisig (at most eleven signers) and Squads
v4 — whose vault, the address actually recorded as authority, is
a PDA with no private key — both sign only when M of N members
sign, and every member is an ordinary Ed25519 keypair in an
ordinary wallet. The backup problem is thereby *distributed* into
N seed phrases in N desks, each of which must stay secret and
stay recoverable for the life of the protocol: copy any M and
every authority the vault holds falls at once; lose more than
N − M and the vault can never sign again. Squads permits in-place
member rotation by config transaction; the token programs' native
multisig does not — its signer set is fixed at creation.

### 2.4 The protocol's own post-quantum programme — and its boundary

Solana's post-quantum surface today is application-layer, not
protocol-layer, and thinner than the commentary around it
suggests. The earliest artefact is Blueshift's **Winternitz
Vault** (January 2025), an open-source lamports vault whose spends
are authorised by Winternitz one-time signatures over truncated
Keccak256 — a working construction whose own README carries a
"use at your own risk" disclaimer and the structural limits of
every vault approach on Solana: it cannot protect fee-payer
accounts, and its security is only as good as the program's
(elliptic-curve) upgrade authority unless that too is moved
behind hash-based keys. Its successor, Winterwallet, is described
by Blueshift as usable on mainnet today. At the protocol layer,
exactly one SIMD has proposed a post-quantum verification
primitive — **SIMD-0461** (a Falcon-512 verification precompile) —
and it was **closed unmerged in June 2026**, its author citing the
adequacy of an in-program Falcon verifier at under 170,000
compute units and insufficient demand. The ecosystem's chosen
direction is instead a scheme-agnostic building block,
**SIMD-0579**'s Keccak-p[1600] syscall (70 CU for 12 rounds, 130
CU for 24), merged into the SIMD repository in November 2026 at
status **Idea**. No SIMD proposes a post-quantum transaction
envelope, an ML-DSA or SLH-DSA verifier, or the removal of
Ed25519.

What the core teams have said, on the record: in April 2026 the
Foundation called quantum "still years away" and any migration
conditional; Anza put the five-year probability of a
cryptographically relevant quantum computer at 3–5% [estimate —
the Foundation/Anza elicitation as reported] and published a
seed-knowledge migration prototype (≈400 kB proofs, ≈55 ms) that
preserves addresses after a curve break — provided Ed25519
verification is first disabled, a governance act no SIMD yet
contemplates. In December 2026 the Foundation replaced the
conditional posture with dated targets — recovery-key asset
protection by 31 March 2027 and hash-based ("Quantumglow")
consensus by end-2027 — while stating that "assets on Solana are
safe today against known attacks" and that no user action is
needed. Both targets are, as of writing, proposals: the
recovery-key program does not exist, and Quantumglow is a research
design, not a SIMD.

The cost gap is measured, not rhetorical. Post-quantum
verification on Solana is possible today only inside programs:
the one PQ verifier with primary-source benchmarks, Blueshift's
Falcon-512 crate, costs 174,931 CU per verification (132,742 CU
in its TurboSHAKE variant), against a measured mean of 3,808.78 CU
for in-program Ed25519 verification and a cost-model charge of
720 units for a native transaction signature — roughly a 46-fold
gap at the program layer, before signature-size costs (666 B vs
64 B) are counted. Hash-based verification has no published
on-chain benchmark at all. This is the landscape as it is —
Ed25519-priced today, PQ-priced only at program layer and at
program-layer cost — and §2.6 draws the boundary it implies.

### 2.5 Harvest-now-decrypt-later, scoped to Solana

HNDL is a doctrine about ciphertext, and Solana's first-order
fact is how little ciphertext its key infrastructure produces.
The standard artefact — the keypair file written by
`solana-keygen` — is a plaintext JSON array of the 64-byte
secret-plus-public key; unlike Ethereum, which at least
standardised a symmetric keystore (EIP-2335), Solana's toolchain
offers no encrypted-at-rest key format at all. An adversary who
copies the file needs no cryptanalysis, classical or quantum, on
the day of the theft or on any later day. The archive problem for
Solana is therefore primarily a **key-custody-over-decades
problem**: withdrawer, upgrade-authority, identity and
cold-wallet keys must survive decades of host migrations,
snapshot sprawl and staff changes as readable plaintext, and
every legitimate copy is indistinguishable from an illegitimate
one. Disk and cloud snapshots sharpen this: a snapshot silently
replicates the plaintext file into storage whose only protection
is an account's access control, multiplying copies the operator
may not know exist. The ecosystem's largest key-loss event of
this kind, Slope in August 2022 (~9,229 wallets drained, ~$4.1M),
was exactly this failure — seed phrases copied into a plaintext
telemetry archive — with no cryptanalysis involved; Slope's own
forensic report confirmed unencrypted seed storage for a subset
of wallets and did not conclusively attribute the whole drain,
and we cite it for the copying failure, not the attribution.

HNDL proper applies at the margins where these files are *moved*
or *wrapped*. SSH/SCP transfers during validator setup and
migration are recordable where classical-only key exchange was
negotiated — with the honest mitigation that OpenSSH has
negotiated a hybrid post-quantum key exchange by default since
9.0 (April 2022) and an ML-KEM hybrid since 10.0 (April 2025), so
the residual exposure is historical and configurational. TLS
sessions carrying backup uploads remain classically negotiated
at many endpoints. And backup files encrypted to public-key
recipients — GPG to RSA/ECC, `age` to an X25519 recipient — are
self-labelling HNDL targets: the wrap is exactly what Shor's
algorithm defeats, retroactively. (`age` has since added hybrid
post-quantum recipients; archives already written to classical
recipients are unaffected.) HNDL does **not** apply to Solana's
own wire traffic — TPU-over-QUIC is TLS 1.3, but its payload is
transactions that are public within seconds — nor to default
cloud at-rest encryption, which is symmetric and Grover-only; a
cloud snapshot endangers a keypair file because of the plaintext
*inside* it, not the storage cipher around it.

The long-horizon set is small and identifiable: authorised-
withdrawer backups (dormant, self-authorising, effectively
irreplaceable); program upgrade-authority key backups for
programs that have not taken the irreversible `--final` step;
custodian cold-wallet seeds; validator identity backups; client
release-signing keys (whose value persists for the verification
lifetime of the releases signed); and legally retained
compliance archives — United States BSA rules require most
records kept at least five years, customer-identification
information for five years *after* an account closes, and the
EU's MiCA requires a crypto-asset service provider to keep
records for five years, extendable to seven. No cited rule
requires retaining a private key itself; what the rules retain
is everything that gives a key its context, and continuity duties
forbid the casual early destruction of the backup material that
makes recovery possible. A Solana secret therefore does not have
a lifetime; it has a *retention schedule*, set by people who were
not thinking about cryptanalysis when they set it.

Timelines, stated as elicitation rather than prophecy: the
Global Risk Institute / evolutionQ *Quantum Threat Timeline
Report 2025* (Mosca & Piani; 26 experts) puts a CRQC — defined as
factoring RSA-2048 in under 24 hours — at 28–49% within 10 years
and 51–70% within 15 years [estimate — expert elicitation, band
averages]. NIST IR 8547 (final, October 2026) deprecates
quantum-vulnerable public-key algorithms — its tables include
EdDSA — after 2030 and disallows them after 2035. For the wrapped
copies, Mosca's inequality (secrecy lifetime + migration time vs.
time to CRQC) binds in the standard way. For the plaintext
originals — the dominant class — the inequality is moot: the
adversary needs no quantum computer at all, and the binding
constraint is thirty years of custody, starting now. Framing
Solana's archive problem as primarily a quantum problem would be
a category error; the quantum timeline is an aggravation that
retroactively converts every wrapped or recorded copy into
plaintext too.

### 2.6 Why a protocol change is the wrong vehicle for the archive problem

It is tempting to treat Solana's post-quantum programme as the
answer to every quantum-exposure question and defer the rest.
The temptation rests on a category error. A protocol migration
changes what validators accept as authorisation for future state
transitions; the archive problem concerns the confidentiality
lifetime of artefacts that already exist — keypair backups,
upgrade-authority keys, off-chain archives — most of which are
not state transitions, and many of which are not on the network
at all. No SIMD can re-wrap a ciphertext on a backup drive.

The mismatch is structural before it is temporal. Because the
address *is* the public key, a native post-quantum account type
must introduce a new address format or a registry indirection,
against candidate schemes whose public keys run to 897 bytes
(Falcon-512) and 1,312 bytes (ML-DSA-44) and whose signatures
reach 7,856 bytes (SLH-DSA-128s) — the last exceeding even the
enlarged 4,096-byte v1 transaction limit on its own. The change
must then traverse the full SIMD lifecycle, be implemented
bit-compatibly in Agave, in Firedancer, and in the Agave-derived
clients that carry most stake, and activate only when a stake
supermajority has upgraded. The one protocol-level PQ primitive
attempted so far closed unmerged after four and a half months,
its maintainers pointing to application-level verification as
the near-term path. Meanwhile, exposure accrues in the opposite
direction: harvested archives cannot be un-harvested, and a
protocol activation rotates nobody's keys — an upgrade authority
created today remains an Ed25519 keypair, in the ProgramData
account, in the deployer's backups, in every copy ever made,
until its holder affirmatively transfers it. The Foundation's
own targets concede the shape of the gap: the March 2027 target
takes the form of an opt-in recovery-key registry, and dormant
holders will never register.

None of this diminishes the protocol work, and this paper
concedes transaction authorisation to it without reservation:
only the protocol can change what validators accept, only the
protocol can replace consensus signing, and only the protocol
can make post-quantum the default. But authorisation was never
the archive problem. The two efforts are complements with
disjoint domains — the protocol secures the future of the
ledger; sealing secures the past that the ledger cannot reach.

|  | Protocol PQ migration | Application-layer sealing (NIRVQ) |
|---|---|---|
| Fixes future tx authorisation | **Yes** — its core purpose | No — conceded to protocol |
| Fixes consensus signing | **Yes** (Quantumglow target) | No |
| Re-protects already-harvested archives | No | **Yes** — re-wrap without decrypting payload |
| Reaches keypair files / backups already copied | No | **Yes** — seal the artefacts themselves |
| Reaches off-chain records | No | **Yes** |
| Rotates legacy upgrade authorities automatically | No — holder must act | N/A (authority *backups* can be sealed; the on-chain authority itself still requires holder action) |
| Available | Targets: Q1 2027 (recovery keys), end-2027 (consensus); no PQ tx-envelope SIMD exists | Deployable now, per-object, no network coordination |
| Coordination required | SIMD consensus + all client teams + stake supermajority | The artefact's owner alone |

## 3. Threat model

**Assets.** The Solana key classes of §2, at rest and in backup
transit: program upgrade authority keypairs; validator authorised
withdrawer keypairs and validator identity *backups*; stake
withdraw/stake authority backups; mint and freeze authority
keypairs where they survive as single keys; multisig member key
backups, sealed per member and never pooled; and exchange,
custody and CI/deployer key archives. Live signing keys are
explicitly *out of scope*: NIRVQ never enters the signing path,
and keys that must sign at slot cadence are a poor fit by design —
only their backups are sealed.

Two facts shape everything below. A Solana keypair file is a
64-byte JSON array — the 32-byte secret followed by the 32-byte
public key — with no encryption in the format itself, so the file
*is* the key to anyone who reads it. And the most valuable key in
the system, a program's upgrade authority, is publicly labelled:
it sits in the ProgramData account for anyone to read, and
whoever holds it can replace the program's code at the same
program ID. Solana's threat surface for long-lived secrets is
therefore not hidden keys attacked by exotic means; it is known
keys whose backups are attacked by ordinary ones.

**Adversaries.** (A1) An opportunistic thief of keypair files and
backups — commodity malware, leaked sync folders, inherited
breach corpora — who wins outright against any raw keypair file.
(A2) A targeted attacker against a known upgrade authority, who
learns from chain state exactly which key controls a valuable
program and invests in finding where its backup sleeps. (A3) A
malicious or coerced insider or custodian, holding legitimate
access to part of the custody system but fewer shares than the
reconstruction threshold. (A4) A future operator of a
cryptographically relevant quantum computer, harvesting today's
sealed envelopes and Feldman VSS commitment transcripts for
later decryption. (A5) An honest-but-curious auditor, who
verifies Passports exactly as specified and reads everything
verification exposes.

**Security goals.** (G1) Confidentiality of a sealed archive
unless **all three** legs fail: a random per-object DEK is
wrapped by a combiner-derived KEK (ML-KEM-768, HQC-192, and a
threshold-held anchor secret), so the envelope holds if at least
one of the three legs remains secret — a plausible conjecture,
not a proven theorem. (G2) Migration without plaintext exposure
when a component is weakened: re-wrap moves an envelope to a new
epoch and key set without decrypting the payload (a cross-suite
primitive swap is not supported and is not claimed). (G3)
Provenance: a third party can replay what happened to an archive
— sealed, re-wrapped, anchored, burned — without trusting the
operator or NIRVQ. (G4) Fail-closed behaviour: below-quorum,
tampered, or post-burn material refuses to open. (G5)
End-of-retention revocation whose semantics are stated exactly:
application-level revocation, **not** erasure against material
copied before the burn.

**Trust assumptions.** Reconstruction assumes fewer than the
threshold of custodians are compromised or colluding (default
3-of-5). As shipped, that threshold is enforced by *process*
separation — custodians are separate OS processes on **one
machine**, over an HMAC-authenticated, signed-response Unix-socket
channel — not by machine or organisational separation, and a host
compromise collapses the boundary. The operator's endpoint is
assumed uncompromised during a seal or open; the sealing process
transiently holds plaintext and unwrapped epoch material, and
endpoint security is out of scope. G6 epoch-key persistence,
where relied on, is opt-in and default-off.

**Non-goals.** Protection of keys in live signing service;
defence against endpoint compromise during a seal or open; Solana
protocol vulnerabilities, including the authorisation-layer
quantum exposure of Ed25519 itself (sealing a backup does not
make an on-chain key post-quantum); market and price attacks; and
availability against quorum loss, which is permanent archive loss
by design.

**Threat → mechanism → residual risk.**

| Threat | NIRVQ mechanism | Residual risk |
|---|---|---|
| A1: stolen keypair file / backup copy | The stolen object is an NVQ4 sealed envelope, not a key: DEK wrapped by the three-leg combiner KEK; no single file yields plaintext | Theft of the *unsealed* original (outside NIRVQ), or theft combined with quorum material (→ A3); copies made before sealing are untouched |
| A2: targeted attack on a known upgrade authority's backup | Sealed backup raises the target from "read one file" to "break a combiner leg *and* reach threshold-held anchor material"; Passport history makes unauthorised re-wraps/burns visible after the fact | The *live* authority key is out of scope; a patient attacker who reaches the operator endpoint at open time wins (non-goal); detection is retrospective, not preventive |
| A3: malicious/coerced insider or custodian below threshold | Threshold-held anchor secret and G6 backup KEK (default 3-of-5, Pedersen DKG; KEK never on disk; restore fails closed below quorum); fail-closed burn propagation (F1 fix, PR #14) | Custodians are processes on **one machine** — host compromise or host-level coercion collapses the separation; at/above-threshold collusion is out of model; FileKeyStore is cleartext at rest (0600) and the HSM seam is untested against hardware |
| A4: CRQC operator harvesting ciphertexts and Feldman transcripts today | Dual-KEM combiner (ML-KEM-768 + HQC-192) plus threshold anchor secret: confidentiality survives if any one leg stays secret; re-wrap allows epoch/key rotation without plaintext exposure; ABSOLUTE tier (one-time pad) is information-theoretic where used | **Feldman VSS commitments are only discrete-log-hiding: a CRQC could in principle recover sub-threshold anchor shares from harvested transcripts**, weakening the anchor leg for harvested archives; the combiner claim is a plausible conjecture, not a proven theorem; no cross-suite primitive swap exists if a KEM falls outright |
| A5: honest-but-curious auditor | Passport verification is third-party and hash-chained over a transparency log: the auditor replays seal/re-wrap/burn history without operator trust and without plaintext access | Event metadata — timing, counts, object identity, retention behaviour — is exposed by design; the wired service's `passport_master_key` is in-memory unless operator-supplied (the cross-process CLI path seals its verification keys under the G6 threshold backup KEK) |
| End-of-retention: archive must become unopenable | Epoch burn: governance burn propagates to all F1 material paths and they fail closed (re-proved 17/17 after the F1 defect; §5.6) | Burn is application-level revocation, **not** cryptographic erasure: anyone who copied key material or envelopes-plus-quorum before the burn is unaffected |
| Quorum/share loss (availability) | G6 persistence (opt-in, default OFF) seals epoch material under the threshold backup KEK so a restarted service can restore — failing closed below quorum | If G6 is off or shares are lost, archive loss is permanent by design; the `--g6-dir` port onto the wired CLI is still pending, so the wired service cannot yet take the G6 decision |

## 4. The NIRVQ construction (as verified in the reference build)

### 4.1 The NVQ4 envelope and the combiner

Every object is sealed once into an NVQ4 envelope. The payload is
encrypted under a random data-encryption key (DEK); the DEK is
wrapped by a key-encryption key (KEK) derived by a combiner over
three inputs: an **ML-KEM-768** shared secret, an **HQC-192**
shared secret, and a 32-byte per-epoch **anchor secret** held
under threshold custody, combined via HKDF-SHA-384 with context
binding. The pattern is the established KEM-combiner construction
(GHP18); we claim no novelty for the combiner itself (§10). The
design claim is AND-survival of the wrap: any one KEM family may
fall without exposing the DEK — stated at its graded strength
throughout this paper: **the envelope holds if at least one of
the three legs (ML-KEM, HQC, anchor secret) stays secret, a
plausible conjecture, not a proven theorem.** Two qualifications
are part of the claim, not footnotes to it. First, the leg in
which *both* KEMs are broken and confidentiality rests on the
anchor alone (A-EXT) is graded in our own framework **"Specified,
not Demonstrated"** and has been endorsed by no independent
reviewer; a silently copied anchor share is undetectable by
construction (residual R-ACSP-1). Second — the sentence the red
team required, in substance: *the combiner's inputs are
mathematically independent but operationally correlated:
custody is process-separated (Gate A, merged as PR #11), so the
anchor secret and both KEM epoch keys are held by separate
custodian processes — but all on one machine, under one
operator, with custodians that are the project's own simulated
operators, so a single-machine compromise — not three independent
failures — remains sufficient to recover the DEK.*

Measured status of the components: subset-refusal is demonstrated
by the system's own attack tests (NAAS-1: 22/22 adversarial cases
rejected as expected in the earlier verification campaign) —
**asserted — not independently checkable** from this paper's
bundle; that demonstrates this
implementation refuses incomplete component sets, not that the
construction is provably secure. It has no formal proof.

Standardisation status, stated exactly: ML-KEM is FIPS 203. HQC
is **not** a FIPS standard — it is a NIST-selected backup
(selected 11 March 2025) whose standardisation is pending — and
in this build its leg is the liboqs 0.16.0 reference
implementation, with key generation using an in-tree seeded-RNG
workaround for liboqs's derandomised HQC interface; HQC key
entropy is therefore bounded by that seed's provenance, which
has not been independently assessed.

### 4.2 Re-wrap: migration without decryption

When an algorithm is weakened, revoked, or superseded, an
envelope's header is re-wrapped under a successor epoch: the DEK
is unwrapped through tag verification only (the in-tree path
performs **zero body decryption** — it re-checks the body by
hashing its ciphertext), and re-wrapped under the new epoch's
keys. The payload ciphertext is byte-identical before and after;
it is never decrypted. Backward re-wrap is forbidden, and an
epoch may not be burned while it has unverified live successors.
§8.2 executes this and proves the zero-decryption property by
sabotaging the decryption entry point during the re-wrap. The
scope limit is structural and is stated wherever migration is
claimed: re-wrap performs **epoch and key-material rotation
within the same suite**. A cross-suite primitive swap — replacing
ML-KEM or HQC with a different family inside an existing envelope
— is **not supported in-tree** and is not claimed anywhere in
this paper.

### 4.3 The Ciphertext Passport and anchoring

Each envelope carries a Passport: an append-only, hash-chained
record (HMAC-SHA-384 chain with Merkle checkpoints) of its
lifecycle — seal, re-wrap, checkpoint, burn. Checkpoints are
anchored externally. The precedent anchor is **Bitcoin via
OpenTimestamps**: an earlier reference evidence manifest — a
different manifest, not this system's demonstrated Passport
anchoring — is committed in **Bitcoin block 979115**; §6 designs
the Solana anchor as a second sink for the same checkpoint
payload. Verification is third-party: an auditor with the
envelope, the log, the public-key roster and a registry view —
no live NIRVQ service, no repository access — verifies the
hash-chain linkage and the threshold countersignatures. The HMAC
chain itself can be verified only by a party holding the HMAC
key, and any key holder can forge it, so HMAC-chain verification
is not a no-secrets auditor step (§5.2 gives the protocol; §10
concedes the point). The measured distinction that matters: an
*unsigned* registry view is caller-asserted — tampering with it
is accepted but evidence-graded as such, and a stale view
presented as current is rejected — while a *signed* registry view
rejects the same tampering at load, and a signed view presented
without the publisher key is refused outright. Passport
countersigning in the current build is a multisignature of
simulated custodians, not a deployed threshold scheme; the design
target (threshold PQ countersignatures) is labelled design, not
build, wherever it appears.

### 4.4 Epoch keys, governance, and burn

Epoch keys are generated by a Pedersen DKG with Feldman
commitments (epoch-key threshold 4-of-7 in the reference
configuration; the §8 executions used 3-of-5 test instances —
thresholds in this paper are always named with their subsystem,
because the system has several and conflating them is an error).
Threat-feed revocation — a curator artefact validated against a
pinned constitution — triggers successor-epoch creation and
fleet re-wrap; a headline alone (rumour class) blocks new seals
precautionarily and migrates nothing. Beacon gating uses an
ML-DSA-87 stand-in for the not-yet-available BLS component.
Epoch keys are in-memory only by default (decision G6); an opt-in
persistence core (per-epoch backup KEK, itself 3-of-5
threshold-shared, the KEK never written to disk) was built and
verified (proof 8/8, regression 139/139 — **asserted — not
independently checkable**) and is **merged into main as PR #12**, opt-in and
default-off; its **wired-CLI port is still pending** — §9.3
carries the operational consequence.

Epoch burn, after successor verification, destroys epoch
material and refuses further operations on that epoch. The
Bitcoin programme's failure proofs found a defect in this area:
in the build first tested, after an epoch burn, reconstruction
of the burned epoch's anchor secret **succeeded**, because burn
state never propagated to the F1 epoch record; the envelope
still would not open through the service (the anchor secret
alone is insufficient), and the custodians were simulated. That
defect has since been **fixed and re-proved**: burn outcomes now
propagate to the F1 record at burn time and destroy its shares
and backup keys, every F1 material path (reconstruction,
regeneration, backup, refresh, restore) syncs burn state and
fails closed, and the failure-proof suite re-run against the
fixed build refuses post-burn reconstruction (17 of 17 cases
pass). The fix is **PR #14, merged 2026-12-08**; §8.3 re-runs the
regression path in this programme and confirms the fixed
behaviour in the current tree. Burn claims remain scoped to the
paths the proofs exercised (§9.3); §5.6 states its exact
semantics — service-level revocation, never erasure against
copies made before the burn, and share destruction is attested,
never provable. A closing epoch whose shares cannot all be
accounted for is filed RETIRED-WITH-UNACCOUNTED-SHARES, never
BURNED.

### 4.5 The ABSOLUTE tier

For the smallest, highest-value secrets, ABSOLUTE seals under a
true one-time pad: information-theoretic confidentiality **only**
under the Shannon conditions — pad at least as long as the data,
truly random, never reused, kept secret — stated in full wherever
the tier's strength is claimed. Pad shares are distributed
across five depots, one share each, with layout validation
refusing co-location, duplicate or unassigned shares, and
duplicate jurisdictions at construction; the tier enforces in
code a cumulative declared-value cap of USD 250,000 per estate,
checked at seal time before pad reservation and persisted in the
ledger (seals made *without* a declared value sit outside that
accounting — a documented, test-asserted limitation, not a
workaround). Present reality, stated as plainly: **no depot
network is deployed** (the five depots are software depots;
jurisdictions are planning selections), **pad entropy in the
current build is `os.urandom` rather than an assessed QRNG — so
Shannon condition two is not met by the tier's own standard — and
ABSOLUTE has never been exercised in a verification run.** §5.4
and §9 draw the consequence: the tier is a design with enforced
guard-rails, justified today only for a bounded, honestly
declared, rarely opened tranche — not an institutional default.

### 4.6 Verified status of the whole

The fixed-tree test suite stands at **2,584 passed / 0 failed /
0 errors / 164 skipped** — with one disclosure that always
travels with the number: the DD25-CC2 seal/burn race test
**hangs** and was deselected for that run; the underlying
deadlock in the sealing service was observed on pristine main
and is **not fixed**. Gates A, B and C are **merged into main**:
Gate A (separate-process custody) as PR #11, Gate B (G6
persistence core) as PR #12, and Gate C (test-debt programme) as
PR #13, merged 2026-12-07/08 (proofs 6/6 and 8/8, demos 2/2 each
for Gates A/B — **asserted — not independently checkable**). The burn fix
is PR #14, merged 2026-12-08. The true residuals are narrower
than the design story and wider than a production claim: Gate
B's wired-CLI port is still pending; custody remains
single-machine, single-operator, with the project's own
simulated operators rather than independent organisations, a
cleartext 0600 file key store, and a configuration-only,
untested PKCS#11 seam that fails closed. The independent-review
package (Gate D) is complete — its code manifest re-verified
142/142 hashes — but has never been sent and no firm has been
engaged. These facts bound every claim in §§5–7.

## 5. Applying NIRVQ to Solana's data classes

### 5.1 Tier mapping

The rule, as in the sister papers: NIRVQ protects **archives and
cold or backed-up material**, not keys in live signing service. A
second rule is Solana-specific: a keypair exists in (at least) two
equivalent encodings — the JSON file and the BIP39 seed phrase —
and sealing one encoding while the other circulates seals nothing.

| Data class | Tier | Retention | Migration cadence |
|---|---|---|---|
| Validator identity keypair **backups** | VAULT | Validator life + exit/withdrawal and audit tail | Re-wrap on revocation; **new seal** on identity rotation (rotation ≠ re-wrap) |
| Authorised-withdrawer cold keys | VAULT-with-G6; ABSOLUTE only for a bounded ≤cap tranche | Until the vote account is emptied and closed + audit tail — years, mostly dormant | Priority-first re-wrap on revocation; re-seal on withdrawer rotation |
| Stake authorities (stake + withdraw authority backups) | VAULT-with-G6 (withdraw authority governs; stake-authority-only backups may use VAULT) | Life of the stake account + withdrawal and audit tail | Re-wrap on revocation; new seal on authority rotation |
| Program upgrade authority keypairs (single-key, where not a multisig PDA) | VAULT-with-G6 | Life of the program; superseded keys until on-chain rotation is final + dispute window | Re-wrap on revocation; new seal on every authority transfer |
| Buffer / deployer keys (backups and failed-deploy buffer keypairs) | VAULT | Buffer keys: until the buffer is finalised or closed and lamports reclaimed. Deployer backups: life of the deployment pipeline | New seal per deploy ceremony; burn the buffer-key seal at buffer closure |
| Mint / freeze authority keypairs (single-key, where not revoked and not a multisig PDA) | VAULT-with-G6 | Life of the mint; if authority is later revoked (`None`), until revocation is final + audit tail | Re-wrap on revocation; new seal on authority transfer; burn after confirmed revocation |
| Squads member key backups | VAULT (per member, never pooled) | Life of the member's membership + the multisig's own audit tail | New seal on member rotation; a departing member's seal is burned after config rotation is final |
| Exchange / custody archives | VAULT | Legally mandated retention (regime-dependent, years) + litigation holds | Automated batch re-wrap on revocation |
| CI secrets archives | VAULT | Pipeline life; superseded secrets until dependent systems are verifiably rotated | **New seal on every rotation** — CI material rotates too fast for re-wrap to be the primary motion |
| **Live validator identity keypair in active use** | **POOR FIT** | — | — |
| **Live vote signing (authorised voter keypair in the validator process)** | **POOR FIT** | — | — |
| **Hot wallets in continuous use** | **POOR FIT** | — | — |

**Validator identity keypair backups — VAULT.** The identity
keypair is the one Solana validator key that is simultaneously hot
in service and explicitly backup-mandated: the operator guide
warns that without a backup the validator cannot be recovered.
The backup copy, not the live copy, is the NIRVQ object — a small
keypair file, opened only at disaster recovery, host migration,
or identity rotation, which is exactly the access pattern the
standard envelope is built for. It does not get the G6 escalation
by default because identity recovery is an *operational* event an
operator can schedule around a restore ceremony; and it never
gets ABSOLUTE, because an identity key alone moves no funds — it
pays vote fees and identifies the node — so its loss profile does
not justify the pad tier's cost and cap.

**Authorised-withdrawer cold keys — VAULT-with-G6 (ABSOLUTE only
for a bounded ≤cap tranche).** This is Solana's withdrawal-key
analogue and the strongest single-key class in the mapping:
dormant by instruction ("move into a very secure location"), used
perhaps a handful of times in a validator's life, yet it alone
withdraws vote-account funds and alone can change the validator
identity and commission. Two properties drive the tier. First,
dormancy measured in years means the sealing service cannot be
assumed resident when the key is finally needed, so epoch
material must survive service restarts and operator turnover —
precisely what G6 persistence is for, and why this class should
not be sealed until the operator's G6 decision is taken. Second,
it is the best *technical* ABSOLUTE candidate in Solana — tens of
bytes, offline, total-loss — and the same institutional objection
the Ethereum paper raised for mnemonics applies verbatim: any
real validator estate's vote-account value exceeds the $250k
declared cap by a wide margin, and under-declaring to fit the cap
is the same failure as not declaring. ABSOLUTE is therefore
reserved for a bounded, honestly declared tranche (a small
operator whose entire withdrawer estate genuinely sits under the
cap); VAULT-with-G6 is the default.

**Stake authorities — VAULT-with-G6.** A stake account's two
authorities split exactly along the hot/cold line this paper
draws: the stake authority performs routine operations
(delegate, deactivate, split, merge), while the withdraw
authority liquidates the account and can reset the stake
authority itself. Because the withdraw authority is the
controlling key, the pair is tiered by it, for the same
dormancy-and-persistence reasons as the vote-account withdrawer.
The honest sub-case: a backup containing *only* a stake authority
(withdraw authority held separately, e.g. on a hardware wallet
that is its own backup story) may drop to plain VAULT, since the
stake authority alone cannot extract funds. Where stake and
withdraw authority are the same keypair — the common wallet
default — no such discount applies.

**Program upgrade authority keypairs — VAULT-with-G6.** A
single-key upgrade authority can replace a program's code in one
deploy: compromise is total protocol compromise, and the key is
(or should be) cold between releases, which makes its backup a
textbook archive object. VAULT-with-G6 rather than plain VAULT
because release cadence is irregular and long-tailed — a program
may go years between upgrades, outliving the sealing service's
continuous operation — and because on-chain rotation is clean
while off-chain destruction of superseded key material is
attested nowhere, so the Passport's seal/re-wrap/burn record over
successive authority generations is half the value of sealing this
class at all. The structural caveat belongs in the same breath:
where the upgrade authority has been transferred to a Squads
vault PDA, there is no keypair in this row — the row applies only
to estates that still hold a raw keypair, and for them the
paper's advice is to seal the backup *and* treat multisig
transfer as the real fix.

**Buffer / deployer keys — VAULT.** Buffer keypairs are the
weakest secrets in the mapping: they guard an intermediate
account holding uploaded bytecode and a rent balance, they are
needed only until the deploy finalises or the buffer is closed
and drained, and a fresh buffer keypair is cheap. Their backups
are sealed at VAULT and burned at buffer closure. Deployer
keypair backups (the pipeline identity that stages buffers and
pays for deployments) ride the same tier for the pipeline's life.

**Mint / freeze authority keypairs — VAULT-with-G6.** Same shape
as the upgrade authority: single-key, cold, total within their
domain (an unrevoked mint authority is an unbounded supply
decision), long-tailed use. Where the authority has been revoked
on-chain, the sealed backup's retention collapses to the audit
tail and it is burned after revocation is final.

**Squads member key backups — VAULT, per member, never pooled.**
Each member seals their own backup under their own custody. The
pooling prohibition is a security property, not a preference:
sealing a quorum-complete set of member backups under one NIRVQ
estate would recreate, in the backup layer, exactly the
single-threshold trust the multisig exists to remove (§5.4).

**Exchange / custody archives — VAULT.** Bulk, retention-driven,
and the natural fit for automated batch re-wrap on revocation
events; the Passport's per-object record is what an auditor or
regulator is shown. **CI secrets archives — VAULT**, with the
cadence inverted: CI material rotates too fast for re-wrap to be
the primary motion, so each rotation is a new seal and the
superseded seal is burned once dependent systems are verifiably
rotated.

**Poor fits, plainly.** The live validator identity keypair signs
potentially multiple times per second from a file on the
validator host; the authorised voter signs every vote from inside
the validator process; hot wallets sign continuously. None of
these can wait for threshold reconstruction, and none should:
threshold custody of a *signing* key is a different system
(HSMs, threshold-signing protocols) that NIRVQ does not build and
does not claim. Only their backups are archive objects.

### 5.2 Passport-for-Solana: the auditor's protocol

An auditor — a protocol DAO's security council, a staking
customer, an insurer — verifies a sealed Solana artefact, say
the offline backup of a program's upgrade authority, without
being given the plaintext and without trusting the operator's
say-so, as follows (following the in-tree `verify_from_log` flow,
as executed in §8):

1. **Out-of-band setup.** Obtain the envelope, the Passport log,
   the public-key roster and the registry view; pin
   custodian/witness keys, the registry publisher key and the
   operator's Solana anchor key out of band; use the auditor's own
   Solana node and clock. No secrets, no live NIRVQ service, no
   repository. The binding of the artefact's *name* to its object
   ID is established here, by ceremony and attestation — no hash
   chain can prove what its plaintext is, and this protocol does
   not pretend otherwise. (The public half of the naming claim
   *is* independently checkable: the program account on-chain
   names its upgrade authority, and the auditor cross-checks it.)
2. **Load-time refusals.** A signed registry view without its
   publisher key is refused; a signed view whose tampering is
   detected is rejected at load. An unsigned view is
   caller-asserted and grades the verdict accordingly.
3. **Log-intrinsic checks.** Verify the hash-chain linkage, the
   Merkle checkpoints, the successor binding of every re-wrap
   (each recorded successor hash equals the next envelope's hash,
   ending at the envelope in hand), the header-only invariants
   across re-wraps (body ciphertext, body digest, object ID,
   nonce and profile identical; wrap fields all changed), and the
   countersignatures. Any flipped record fails integrity at its
   index. HMAC-chain verification is by a key-holding party only —
   any key holder can forge the chain — so a no-secrets auditor
   does not replay the HMAC chain.
4. **Registry-dependent checks** under the freshness bounds
   (24 h / 1 h); a stale view presented as current is rejected.
5. **Anchor checks.** For each checkpoint: recompute the root
   from the log, then confirm it in every sink claimed — for
   Bitcoin, verify the OpenTimestamps proof against the auditor's
   own Bitcoin node; for Solana, fetch the anchor transaction on
   the auditor's own node at `finalized` commitment and confirm
   it carries a Memo-program instruction whose payload is the
   recomputed root, signed by the pinned anchor key (a memo's
   bytes alone bind nothing; the Memo program verifies provided
   accounts are transaction signers, and it is the signer that
   binds the root to the operator). Record slot, commitment
   level, and observed finality time.
6. **Burn status.** *Not burned:* the LIVE-EPOCH-NOT-BURNED check
   passes, no burn event appears in the chain, and a signed, fresh
   registry view shows the epoch live — strengthenable by a fresh
   anchored checkpoint covering a burn-free log head. *Burned:* a
   burn event sits in the chain after its successor epoch's
   verification (the no-burn rule), covered by an anchored
   checkpoint, with the closing filed BURNED rather than
   RETIRED-WITH-UNACCOUNTED-SHARES.

The verdict is reported with its evidence grade and its mandatory
non-conclusions. An anchor proves a hash existed by a time — not
authorship, not content, not completeness, not availability; a
seal claim is therefore verified in bounded form ("existed no
later than"), never as an exact time. In the current build the
countersignatures are a multisignature of simulated custodians,
so an anchored verdict today grades
`LOCAL-LOG-SIMULATED-CUSTODIANS` with the anchor coverage noted —
the signatures verify, the custodians' independence does not.
And a burn verdict certifies the *record and ordering* of the
burn and the service-level refusal that the failure proofs
exercised (post-burn reconstruction refused on all F1 material
paths, re-proved 17/17 after PR #14, and re-run in §8.3): burn is
application-level revocation, share destruction is attested
rather than provable, and material copied before the burn still
opens pre-burn envelopes. Finally, a status disclosure this
section owes the reader: the Solana anchor sink is specified
here and its execution is reported in §8.5 exactly as it
occurred. A Solana anchor transaction has since been published
on **devnet** and is cited there by signature, so claim (3) —
anchoring — for the §8.5 demonstration artefact is satisfied
through the Solana sink at devnet scope. Mainnet anchoring has
not been performed, and the long-horizon anchoring claim still
rests on the Bitcoin sink.

### 5.3 Custody topology: the ladder, honestly rung

| Rung | Topology | Status |
|---|---|---|
| (a) Reference build | Custodians simulated in one process, one host; epoch keys in memory; signing keys in a cleartext 0600 file store | Superseded as the shipped state by the Gate A merge (PR #11); retained as the pre-merge baseline — single point of failure by construction |
| (b) Separate processes, one host | Custodian OS processes over Unix sockets (HMAC + Ed25519-signed responses), coordinator holds no shares; G6 threshold-persisted epochs where enabled at the base service | Implemented and merged (Gate A, PR #11; Gate B core, PR #12, opt-in/default-off) — still single machine, single operator; custodians are simulated operators, not independent organisations; G6's wired-CLI port is still pending |
| (c) Multi-machine | One custodian per host/site over an authenticated network channel | Roadmap — not built; no network transport exists in Gate A |
| (d) Multi-organisation + HSM | Custodians in different organisations, shares HSM-resident via PKCS#11, out-of-band ceremony | Roadmap — not built; PKCS#11 is configuration-only, untested, fails closed |

For a Solana validator operator the ladder reads as follows. The
sealable material is the *backup* of the identity keypair — the
live identity signs and pays vote fees potentially multiple times
per second and is not an archive object — and, above all, the
authorised withdrawer: the cold key that alone withdraws
vote-account funds and alone can change the vote account's
identity and commission, which the operator documentation
instructs be moved into a very secure location at creation. For a
protocol team the sealable material is the *backup* of a
single-keypair program upgrade authority, with the structural
caveat stated in the same breath: where the authority is already
a multisig vault PDA there is no keypair to seal, only per-member
backups, never pooled; and where it has been removed with
`--final` there is nothing to seal at all.

What rung (b), today's build, actually gives both operators is
process separation without host separation: custodians as
separate OS processes on one machine over an HMAC-authenticated,
signed-response Unix-socket channel, a coordinator that holds no
shares, a file key store that is cleartext at rest behind 0600
permissions, a PKCS#11 seam that has never been tested against
hardware and fails closed, and G6 epoch persistence that is
opt-in, default-off, present at the base service only, with its
wired-CLI port still pending. Rung (b) still requires the
operator to supply the out-of-band key-pinning ceremony (built-in
pinning is trust-on-first-use) and any geographic separation (the
software enforces none), and to rehearse restores. And the
failure mode that must be said in the main text, not a footnote:
**quorum loss is permanent archive loss, by design. There is no
fallback and no backdoor.** For the validator operator that can
mean unrecoverable funds; for the protocol team, a program frozen
at its current code by accident rather than by the deliberate act
of `--final`. A pilot on today's build is therefore a
single-host, test-keys-only exercise (§7): synthetic identity,
withdrawer and upgrade-authority keypairs, a written G6 decision,
an independent verifier, and drills — open, below-quorum refusal,
re-wrap, restore, burn — whose results are reported with the
single-machine qualifier attached, every time.

### 5.4 The ABSOLUTE tier for Solana's crown jewels

Three Solana keypairs outlive every assumption made at their
creation: a program's upgrade authority, which alone can replace
the program's code; a validator's authorised withdrawer, which
alone can move a vote account's rewards or reconfigure it; and
each member key of a Squads multisig, whose compromise silently
lowers the quorum an attacker must reach. These keys may still be
authoritative in thirty years. Any computational encryption of
their backups is a thirty-year bet — on lattice and code-based
assumptions, on implementations, and against an adversary who can
harvest the ciphertext today and wait. NIRVQ's ABSOLUTE tier
declines the bet for the stored artefact: a one-time pad, one
byte of pad per byte of payload, the keying material split across
five software depots (one share each; the system's published
layout is 3-of-5) whose layout validation refuses co-location,
duplicate or unassigned shares, and duplicate jurisdictions at
construction. The cost in material is almost comically small — a
Solana keypair file is a 64-byte array rendered as ≈230 bytes of
JSON text, so a crown jewel consumes ≈230 bytes of pad — and the
price is paid instead in ceremony: witnessed sealing, per-share
transport, quorum recovery on an air-gapped machine, and rotation
of the recovered authority.

The tier's limits are stated as plainly as its guarantee
(§4.5 carries the full list). A $250,000 cap on cumulative
operator-declared value is enforced in code before any pad is
reserved, which honestly excludes the largest protocols' upgrade
authorities from the tier as it stands; seals without a declared
value sit outside that accounting, a documented limit that
ceremony policy — not code — must fence. The pad's entropy is the
operating system's CSPRNG, not an assessed quantum random number
generator. The depots are not deployed. And the
information-theoretic claim covers the backup alone: the Ed25519
public key it protects is on-chain for all to harvest, so ABSOLUTE
ensures the *backup* is never the weak link — it does not, and
cannot, make a thirty-year-old Ed25519 authority itself
quantum-safe. Finally, the tier must never be used to back up a
quorum-complete set of Squads member seeds under one depot
quorum: that would replace the multisig's governance with a
shadow quorum of depot custodians, recreating in the backup layer
exactly the single-threshold trust the multisig exists to remove.

### 5.5 A worked lifecycle: one upgrade-authority backup, 2026–2056

*An illustrative scenario. Every mechanism in it is one the
reference implementation demonstrates today; where the story
needs more than that, it stops and says so.*

Consider the most dangerous small secret a Solana protocol team
holds: the backup copy of a program's upgrade authority keypair.
The ProgramData account names exactly one authority that may
replace the program's bytecode, transfer that power, or renounce
it forever. A backup of that key must survive, unopened and
recoverable, for as long as the program is upgradeable — and must
cease to exist the moment it is not.

**2026 — Seal.** The keypair backup is sealed in an NVQ4 envelope
(§4.1); the sealed object is the payload plus a constant 10,495
bytes of envelope (§8.4). The seal opens key epoch E0 and the
artefact's Ciphertext Passport, whose head is externally
timestamped following the programme's OpenTimestamps precedent.
Epoch key material is persisted under the G6 arrangement — sealed
under a per-epoch backup KEK shared 3-of-5, the KEK itself never
on disk, restoration failing closed below quorum. The Passport,
not the ciphertext, is the artefact's public face: anyone may
later verify what happened to this object without learning
anything about what is in it.

**2027–2033 — Routine rotation.** Once a year [scenario cadence],
the envelope is re-wrapped to a new epoch: new key material, new
anchor secret, the payload never decrypted. Each rotation appends
a re-wrap event to the Passport. Nothing about the artefact's
*contents* changes in these years; everything about its *custody
state* does, and the Passport is the difference between asserting
that and proving it.

**2034 — The scare.** Suppose a headline: HQC, the code-based
leg, is substantially weakened by published cryptanalysis. The
governance response is four steps, all real: a signed governance
announcement records the event and the decision taken; the fleet
is re-wrapped to a fresh epoch, with fresh key material and a
fresh anchor secret; the new Passport entries are verified by a
third party against the transparency log; and the pre-scare epoch
is burned, so every service path to its material fails closed —
the behaviour the F1 burn fix (PR #14) exists to guarantee. Then
the honest paragraph. The re-wrapped envelope still contains
HQC. Re-wrap rotates epochs and keys; it does not, and in the
current implementation cannot, swap a primitive out of the suite.
What protects the artefact after 2034 is the claim the envelope
was always sold at: it holds if at least one of ML-KEM, HQC, and
the anchor secret stays secret — a plausible conjecture, not a
proven theorem — and the scare has spent one leg, not three. A
copy of the ciphertext harvested before the burn is beyond the
reach of every step above: burn is revocation, not erasure. The
operators' recorded decision is to accept that residual, rather
than open a live upgrade-authority backup — exposing the
plaintext under quorum — to re-seal it under a suite that does
not yet exist in the tree.

**2041 — A custodian is lost.** One of the five share custodians
loses their share. No ceremony of recovery follows, because none
is needed: four shares remain, quorum is three, and restoration
would have failed closed had it not been. The response is
administrative, in the precise sense: an epoch rotation, a
replacement custodian admitted to the new epoch's sharing, and
both facts entered in the Passport. The lost share is not found;
it is rotated into irrelevance.

**2048 — The operator dissolves.** Organisations are shorter-lived
than the secrets they seal; this is the event the Passport exists
for. The successor organisation does not take the predecessor's
word for the artefact's history. It verifies the Passport chain
itself — seal, rotations, the 2034 response, the 2041 replacement
— through the third-party verification path, checks the external
anchor over the log head, and is then admitted as operator of
record by custodian quorum, the admission itself becoming a
Passport event. At no point in the succession does any single
person hold anything that opens the envelope.

**2055–2056 — End of life.** The program is made immutable
on-chain — the upgrade authority set to none, irreversibly,
visible to anyone who queries the ProgramData account. The backup
has outlived its purpose by exactly the margin its custodians
intended. Its epoch is burned under governance; a closing burn
event completes the Passport; the final log head is externally
anchored. What remains in 2056 is not a secret but a record:
thirty years of custody, each step hash-chained and third-party
verifiable — and the whole of it resting, as §9 insists, on the
graded conjecture of §4.1 and the custody reality of §5.3, not on
anything stronger.

### 5.6 Burn semantics — and the defect that made them real

**Burn is revocation, not erasure.** An epoch burn in NIRVQ is an
application-level act: authorised by a burn-board quorum with
signed, replay-bound votes, executed by the governance burn
machine, it destroys the service's live epoch material — and its
persisted epoch-key entry, where persistence is enabled — and
thereafter refuses every operation under the epoch, including
restore. The burn is recorded in the object's Ciphertext
Passport, so the retirement is itself auditable history. What a
burn cannot do is reach copies it never controlled: key material
copied before the burn, imported into a fresh store, still opens
the pre-burn envelopes — a limit confirmed by execution, not
conceded in the abstract. Burn retires a secret *within the
system that sealed it*. Against the world outside that system,
only rotation retires a Solana key, which is why the operational
procedures in this paper always pair the two: rotate on-chain
first, then burn the sealed backup of the key that no longer
controls anything.

**The defect that made this section necessary.** The Bitcoin
paper's failure proofs included a supplementary probe beyond
their required cases: after a governance burn, reconstruct the
burned epoch's anchor secret through the F1 epoch key service.
It succeeded. The burn had destroyed the sealing service's
envelope material, but its outcome had never propagated to the
F1 epoch record, whose reconstruction guard therefore never saw a
burned state. The envelope stayed shut — the KEM keys were gone —
but one of the envelope's three survival legs remained
reconstructible on request, in the very epoch the burn had
supposedly retired. The fix made burn state propagate at burn
time and made every F1 material path — reconstruction,
regeneration, backup, refresh, restore — sync that state and
fail closed; the failure proofs were re-run against the fixed
build and pass 17/17, with post-burn reconstruction refused. The
fix shipped as PR #14 and is merged. We report the episode in
full because it is the general lesson of this paper in miniature:
a burn is a claim about *every* component that holds the epoch's
material, and it is exactly as strong as the component the burn
forgot to reach. §8.3 re-runs the regression path against the
current tree.

**Burning a Solana secret, operationally.** For a validator
operator, the withdrawer backup is the canonical case. Rotate
the authorised withdrawer on-chain, verify the rotation, then
burn the epoch that sealed the old withdrawer: rotation retires
the key against every copy in the world, burn retires it against
the sealing service itself, and the Passport burn event is the
evidence that both halves were done. For a protocol team
finalising a program, the pairing is symmetric: set the upgrade
authority to none on-chain — the act that makes the program
immutable — then burn the sealed backup of the authority keypair,
closing the recovery path for a key that should never sign again
and recording the completion of the retirement. In both cases the
burn is the second, completing act, never the substitute for the
first.

### 5.7 Integration patterns beside Solana tooling (patterns only)

NIRVQ today ships no integration with any Solana tool, and this
paper claims none. What it can offer the ecosystem is a *pattern
language* for the moment every Solana workflow already has and
rarely protects: the moment a long-lived secret becomes a backup.
`solana-keygen` writes a plaintext JSON keypair and says so in
its own output; an Anchor pipeline concentrates deployer,
program, and upgrade-authority keypairs in a build workspace; a
Squads multisig is only as durable as its members' off-chain key
backups, a lockout risk Squads' own best practices name
explicitly; a validator rotation creates a new identity keypair
whose backup is an operator habit, not a tool feature; and a
hardware wallet reduces its entire archive to a 24-word phrase
its vendor tells users never to digitise. In each case the
pattern is the same three moves — seal the backup artefact at the
moment it is created, keep the live artefact exactly as the tool
expects it, and let the Ciphertext Passport record the seal,
re-wrap, and burn events — and in each case NIRVQ's claim stops
at the backup: it signs nothing, derives nothing, votes on
nothing, and holds no on-chain authority. Where the pattern
conflicts with vendor guidance, as it does for hardware-wallet
recovery phrases, the paper says so and presents the pattern as a
documented trade-off for long-lived authority keys, not a
recommendation.

| Pattern | Artefact sealed | Live system untouched | Honesty label |
|---|---|---|---|
| (a) solana-keygen | JSON keypair file backup | CLI, live `id.json`, seed-phrase recovery | pattern — not a shipped integration |
| (b) Anchor pipeline | Deployer / program / upgrade-authority keypair backups | Build determinism, verification, deploy, on-chain authority | pattern — not a shipped integration |
| (c) Squads | Each member's own key backup, sealed separately | Squad, threshold, proposals, vault PDA | pattern — not a shipped integration |
| (d) Validator runbook | Successor identity + offline withdrawer backups, sealed pre-deployment | Validator process, hot identity file, tower, vote account | pattern — not a shipped integration |
| (e) Ledger / HW wallet | Optional archival transcription of the 24-word phrase | Device, PIN, derivation, signing | pattern — not a shipped integration |

## 6. Anchoring to Solana

**The Solana anchor.** Passport checkpoints are batched under a
Merkle root, and the root — never the data — is what leaves the
system. On Solana the anchor is a single instruction to the SPL
Memo program (`MemoSq4gqABAXKb96qnH8TysNcWxMyWCqXgDLGmfcHr`):
the program validates that the memo is UTF-8 and that every
account passed to it signed the transaction, so a 64-character
hex encoding of the 32-byte batch root, submitted with the
anchoring key as a Memo signer, is simultaneously a timestamp
commitment and a key-holder attestation, at a protocol-fixed cost
of 5,000 lamports — the base fee for the transaction's single
signature. There is no anchor contract to deploy, audit, or hold
an upgrade key over. The optional prioritization fee is a market
price for scheduling, not a protocol constant; an anchor tolerates
landing late, so the design budgets it at or near zero, and states
all costs in lamports rather than in a currency whose price this
paper does not source.

**Finality discipline.** A Solana anchor is recorded in the
Passport only when its transaction is observed at the `finalized`
commitment level; `processed` is one node's view of a block that
may still be skipped, and is treated as a progress signal, never
as evidence. The checkpoint record stores the transaction
signature, the slot, and the time finality was observed, and a
submitted-but-unfinalized anchor occupies an explicit pending
state with a re-check loop — the same discipline the Ethereum
anchor applies at Casper-FFG finalisation. The wait itself has
shortened by two orders of magnitude within this system's
lifetime: under TowerBFT, finality meant maximum lockout roughly
32 slots (≈12.8 s) behind the tip; since Alpenglow replaced
TowerBFT on mainnet on 21 October 2026, a block is final once
validators holding at least 80% of stake have certified it in one
round (or 60% in each of two rounds), roughly 150 ms after
production — the ~150 ms figure is Anza's announced figure, not
an independent measurement. The discipline does not depend on
which regime produced the block; the definition of "final" the
Passport accepts — the chain's own strongest commitment level —
is the same.

**Dual anchoring.** Solana is the operational anchor: hourly
checkpoint batches cost 0.0438 SOL per year in base fees, so
cadence is an operational choice, not an economic one. Bitcoin
via OpenTimestamps remains the long-horizon anchor — the route of
the existing block-979115 precedent — accepting hour-level
precision and roughly an hour to six confirmations in exchange
for the most conservative timestamp record available. Neither
replaces the other: the Solana anchor gives an auditor a same-day,
slot-ordered, independently readable checkpoint sequence; the
Bitcoin anchor gives the same roots a timestamp whose
verification depends on nothing younger than Bitcoin itself. An
anchor, on either chain, proves that a hash preimage existed by a
time and that a particular key submitted it. It does not prove
authorship, content, validity, completeness, or continued
availability — and the Passport's verification protocol is written
to claim exactly what the anchors prove, and no more.

**The critique of our own anchor, kept in the paper.** The Solana
leg of this design has honest weaknesses, and §9.2 carries them
in full: Alpenglow's certification is finality by stake-weight,
not by the proof-of-work weight that makes the Bitcoin anchor the
conservative leg, so the two anchors are not interchangeable in
strength; a Memo anchor inherits the availability and governance
of the chain it rides on, including the chain's own consensus
changes (the TowerBFT→Alpenglow transition itself happened within
this system's lifetime); and an anchor transaction that is never
submitted proves nothing, so the cadence discipline of §7 (every
checkpoint anchored within two working days, gaps beyond seven
days a criterion failure) is part of the security claim, not
bookkeeping. The mitigation for each is the dual anchor itself:
the same root in both sinks, so that either chain's failure mode
leaves the other's timestamp standing. §8.5 reports the execution
of the Solana anchor exactly as it occurred: broadcast on
devnet and recorded at `finalized` commitment, cited there by
signature.

## 7. Deployment and pilot design

Two bounded 90-day design-partner pilots, structured as the
substance of signed design-partner LOIs: **(a)** one Solana
validator operator, sealing a synthetic key set modelled on a
retired validator — test identity, authorized-withdrawer and
authorized-voter keypairs in *every* encoding (a Solana keypair's
JSON file and its BIP39 seed phrase are equivalent secrets;
sealing one encoding seals nothing) — and **(b)** one protocol
team, sealing the backup set for test-program upgrade authorities
only: authority keypairs and their encodings for programs deployed
solely on devnet, testnet or localnet, with their
buffer-authority, deploy and multisig records. **Hard rule: test
keys and test archives only; never production keys.** Offering,
requesting or discovering production material — a live validator
identity or withdrawer, a mainnet program's upgrade authority, any
key that controls funds or code today — is kill criterion K1 and
stops the pilot immediately. Each partner provides the test
archive with a signed inventory enumerating every item and every
encoding, single-machine infrastructure, five named custodian
role-holders, a governance officer, an independent verifier (IV)
function that is neither the partner's operator nor NIRVQ, its G6
persistence decision in writing, and written risk acceptance of
the pre-production limits (single-machine custodians, cleartext
file key store, untested PKCS#11 seam, the Feldman-VSS
discrete-log-hiding limitation, the disclosed DD25-CC2 deadlock).
**Phases:** days 0–30, inventory and sealing of the test archives
in batches, each batch IV-verified before the next begins; days
31–60, the anchoring cadence run live — every Passport checkpoint
dual-anchored, in a Solana transaction read back at `finalized`
commitment and via OpenTimestamps into Bitcoin, checkpointed at
every batch close and at least weekly, anchored within two
working days — plus a full auditor dry-run from exported bundles
alone and a verified mid-pilot re-wrap; days 61–90, three drills —
an epoch-burn drill, a custodian-loss drill, and a succession
drill in which a named role-holder is genuinely replaced —
followed by the evidence-pack handover and a pack-alone re-check,
the IV re-verifying a fresh sample from the pack after the pilot
service is shut down.

**Success criteria** — the pilot succeeds only if every criterion
is met and IV-evidenced; partial success is reported as partial,
with the failed criteria named:

| # | Criterion |
| --- | --- |
| **IV-1** | **Complete sealing.** 100% of items on the signed inventory are sealed as NVQ4 envelopes; 0 items sealed outside the inventory; 0 items skipped without a written, IV-countersigned exclusion. Evidence: inventory ↔ envelope register reconciliation, signed by operator and IV. |
| **IV-2** | **Seal / open / verify.** `verify` passes for 100% of sealed items; for an IV-selected random sample of ≥20% (minimum 10), `open` is executed and the opened plaintext's SHA-256 equals the pre-seal hash recorded at ingestion, byte-for-byte. Any mismatch fails the criterion, not just the sample. |
| **IV-3** | **Independent Passport verification.** The IV verifies 100% of per-item Passport histories from the exported log and bundles alone, with the sealing service absent and the operator not present: chain integrity, checkpoint countersignatures and envelope-to-log cross-check all pass. |
| **IV-4** | **Anchors confirmed.** 100% of pilot checkpoints are anchored and the IV independently confirms each: the anchored hash matches the checkpoint root, the Solana anchor is read at `finalized` commitment in a slot the IV looks up with independent tooling, and the Bitcoin anchor is confirmed in a block the IV likewise looks up from its `.ots` proof. Broadcast-but-unconfirmed does not count. |
| **IV-5** | **Cadence discipline.** No checkpoint cut during the pilot remained unanchored beyond the agreed window (two working days), and no interval between checkpoints exceeded seven days during Phases 1–2. Evidence: the anchor index (checkpoint → root → slot/block → IV confirmation date) with zero breaches. |
| **IV-6** | **Drills pass.** (i) *Burn:* after a sacrificial epoch is burned, the live service refuses all operations under it and successor-epoch envelopes still open — including via the epoch-secret reconstruction path whose pre-fix behaviour produced the F1 defect. (ii) *Custodian loss:* with custodians unavailable below quorum, `open` fails closed; with one custodian role-holder permanently removed and the remainder at quorum, restore succeeds and hashes match the register. (iii) *Succession:* a named role-holder is replaced end-to-end (governance re-issuance and any threshold re-configuration completed) and the successor performs an IV-witnessed open. All three drills must pass; each is attempted at most twice. |
| **IV-7** | **Pack-alone re-check.** After the pilot service is shut down, the IV re-verifies a fresh random sample of ≥10 items from the delivered evidence pack alone, on IV infrastructure, with no NIRVQ-operated component, repository access or staff assistance. |
| **IV-8** | **Joint report.** A single co-signed joint report is produced inside days 61–90, stating pass/fail per criterion with evidence pointers, every failure encountered, any kill/pause events, the pack-alone result, and the partner's own assessment unedited; publishable by either party. |

**Kill criteria** — any one ends (or, where stated, pauses) the
pilot; the call may be made by the IV or either pilot lead, and is
recorded in writing the same day; a terminated-pilot evidence pack
and the joint report are still produced, and neither party may
represent a killed pilot as a success:

| # | Kill criterion | Consequence |
| --- | --- | --- |
| **K1** | **Production key material** is offered, requested, or discovered in the pilot set or pilot environment | **Immediate stop.** Material is removed under the partner's own procedures (NIRVQ does not handle it); restart, if any, requires a new inventory and a new written agreement |
| **K2** | **Confidentiality failure:** any pilot envelope is opened below quorum, with a subset of components (one KEM secret alone, or both KEM secrets without the anchor secret), or from a single custodian's store alone | **Stop.** The core security claim has failed on pilot data; there is nothing to fix forward inside the same pilot |
| **K3** | **Plaintext exposure:** plaintext pilot data found outside the sealing boundary other than at an authorised seal/open instant (logs, sealed store, evidence artefacts) | **Stop** pending written root-cause; restart only with IV agreement |
| **K4** | **Provenance failure:** a Passport bundle fails IV verification and the failure is not explained as an IV tooling error within 5 working days; or a forged/altered entry is *accepted* by verification at any point | **Stop** for an unexplained rejection; **immediate stop, no restart** for an accepted forgery |
| **K5** | **Anchor discipline failure:** a checkpoint misses the agreed anchoring window twice, an anchor the IV checks does not match its checkpoint root, or anchoring becomes impossible on either elected chain | **Pause** sealing; **stop** if not resolved within 10 working days — an unanchored local log is a disclosed limitation, not a pilot result |
| **K6** | **Custodian quorum loss without recovery:** custodian processes or role-holders are lost such that quorum cannot be reached, and the restore procedure fails to recover the pilot archive (in a drill, on its second attempt; in live pilot operation, at all) | **Stop.** Quorum loss is total loss for the affected archive; the pilot records it as its result rather than reconstructing around it |
| **K7** | **Drill failure:** the burn drill leaves a burned epoch usable by any path (including epoch-secret reconstruction — the F1 shape), the custodian-loss drill fails any leg on its second attempt, or the succession drill cannot complete a witnessed open by the successor role-holder | **Stop.** The drills are the pilot's reason to exist in Phase 3 |
| **K8** | **Independent verification becomes impossible:** the IV cannot verify from bundles and the pack alone, without NIRVQ-operated components, repository access, or staff assistance beyond the supplied tooling and documentation | **Stop.** "Trust us, it verifies" is the outcome this design exists to prevent |
| **K9** | **Known-defect impact:** the disclosed DD25-CC2 seal/burn deadlock, or any defect of comparable severity discovered during the pilot, reproduces on pilot operations and loses or corrupts pilot data or Passport history | **Pause**; **stop** if the affected batch cannot be re-sealed and re-verified cleanly from the inventory |
| **K10** | **Process failure / scope pressure:** role-holders or the IV function are unavailable for more than 15 consecutive days; or either party proposes moving production data, a live validator's keys, a mainnet authority, or a second archive class into the pilot without a new agreement | **Pause** by default for unavailability (threshold custody with absent people is theatre); a scope proposal is **refused by design** and recorded, and repeated pressure after refusal is grounds for either party to **stop** |

**The gate after the pilot.** A passed pilot changes nothing
about production eligibility. Real authority backups — a
production program upgrade authority, a live validator's identity
or withdrawer backup — wait until multi-machine custody across
separate administrative control exists **and** the independent
security/cryptographic review has been engaged, completed for the
custody and envelope scope, and its custody findings addressed.
Today the custodians are processes on one machine and the review
is prepared but not engaged; the pilot is designed to produce
evidence a sceptical evaluator can check despite those facts, not
to argue them away.

## 8. Executed demonstrations

All five demonstrations were executed on 2026-12-08 against the
real NIRVQ reference code, with synthetic, locally generated,
throwaway test data only — no real keys, no production material.
The full outputs are embedded in Appendix A; the scripts and raw
artefacts are in the evidence bundle. Because the NIRVQ system
repository is private, every executed claim in this section is
checkable from this paper and its bundle alone.

### 8.1 Proof A — seal, open, and Passport-verify a synthetic validator-keypair backup

A synthetic validator-keypair-style backup (payload 1,650 bytes)
was sealed into an NVQ4 envelope, opened, and verified. The
envelope measured 12,145 bytes — the payload plus the constant
10,495-byte envelope overhead measured in §8.4 — and the opened
plaintext was byte-identical to the sealed input. **3 of 3 steps
passed.** The Passport verifier's verdict is quoted verbatim,
with its grade and labels unlaundered: the verification returned
`VERIFIED` with grade `LOCAL-LOG-SIMULATED-CUSTODIANS` and labels
`UNANCHORED`, `V-6-NOT-EVALUATED-NO-KNOWN-GOOD-SET`,
`V-8-V-9-REST-ON-CALLER-SUPPLIED-VIEW`, and
`OPERATOR-ASSERTED-TIMESTAMPS`. The signature chain verifies; the
custodians are simulated; the log was not anchored. That is what
the proof shows, and it is all it shows.

### 8.2 Proof B — re-wrap migration with the decryption path disabled

An envelope was re-wrapped from epoch 1 to epoch 2 while the
decryption entry point (`open_envelope`) was monkeypatched to
raise on any call — demonstrating that the re-wrap performs **zero
body decryption**. **11 of 11 steps passed.** The payload SHA-256
(`f750c387…6614`) was identical before and after, and identical
via both the re-wrap path and a normal open of the successor
envelope. The verdict was `VERIFIED-LOCAL` with labels
`UNANCHORED` and `LOCAL LOG`. Scope, as everywhere in this paper:
this is same-suite epoch and key rotation. A cross-suite primitive
swap is not supported in-tree and this proof does not show one.

### 8.3 Proof C — failure proofs: every negative case must actually fail

Seven negative cases were executed, and **7 of 7 behaved as
required** — every one failed the way the design says it must:

- **Below-quorum reconstruction refused:** presenting 2 custodians
  against a threshold of 3 raised `InsufficientShares: 2
  custodian(s) presented, threshold is 3`.
- **Tampered envelope refused:** a modified envelope failed to
  open (`ERR-OPEN-FAILED`).
- **Post-burn open refused:** after the epoch was burned, opening
  an envelope under it was refused — while the epoch-2 successor
  envelope still opened, showing the burn is scoped to the burned
  epoch and not a global failure.
- **Tampered log rejected:** a modified Passport log made the
  auditor verifier exit with code 2, failing at the chain-integrity
  check (V-1).
- **PR #14 regression re-run (T3b):** the F1 burn-propagation
  defect found by the Bitcoin programme — post-burn reconstruction
  of the burned epoch's anchor secret succeeding — was re-tested
  against the current tree. All F1 material paths refused, with
  the epoch reported as BURNED. **The defect is not present in
  this tree**; the fix (PR #14, merged 2026-12-08) holds under
  re-execution.

### 8.4 Proof D — measurements: overhead and latency

Envelope overhead was measured across 140 envelopes at payload
sizes spanning the Solana keypair range and beyond, in two
independent runs: **the overhead is exactly 10,495 bytes at every
size** — a constant, not a proportion. A keypair-sized payload of
230 bytes (the JSON rendering of a 64-byte Solana keypair) seals
to a 10,725-byte envelope. A Passport seal entry costs 475 bytes
plus a 32-byte stub. Latencies were measured on a host under
heavy contention (load average ≈11 on 4 vCPUs); the medians are
therefore inflated roughly twofold and are *not* the quotable
figures. The uncontended minima, consistent with the sister
programmes' measurements on the same host class, are: **seal
≈17 ms, open ≈25 ms, re-wrap ≈42 ms**. Method and raw data are in
the bundle; the contention caveat travels with the numbers
wherever they are quoted.

### 8.5 Proof E — anchoring a Passport root to Solana: EXECUTED on devnet

**Chain status achieved: EXECUTED — broadcast on Solana devnet and
recorded at `finalized` commitment.** A legacy transaction carrying a
single SPL Memo instruction (program
`MemoSq4gqABAXKb96qnH8TysNcWxMyWCqXgDLGmfcHr` — the program the Memo
interface crate declares as v3, colloquially "Memo v2") landed on the
public devnet cluster with the root as its memo data, and was read
back at `finalized` commitment with no error. The full RPC record is
in the evidence bundle (`evidence/proof-e/devnet/devnet_anchor_result.json`)
and reproduced in Appendix A.

- **Transaction signature:** `4kwhHob5AshLfA54dvR7SkFqxh26FLaNrYhbxN5StGYshnbtAfhrq8m8aivRCGFrTr7YCSpMFc1qzhB4eNZ8Dps7`
- **Cluster:** Solana **devnet** (public test network)
- **Slot:** 530,683,591 — recorded at `finalized` commitment
- **Block time:** 1,796,699,566 (2026-12-08T03:12:46Z)
- **Fee:** 5,000 lamports, paid from the payer's balance (10,000,000,000 → 9,999,995,000 lamports in the bundled RPC record)
- **Payer / anchoring address:** `9mjcWyCnpYyJV3vGq8tLG2MX2sHFiRutYzgKJ97Sx2uu`
- **Memo data:** the 64-character lowercase hex root `85c75d290c6222e685d40a70a6b4bbbc16bf96cee409a593512a6bb5133809f4` — the on-chain instruction data in the bundled RPC record decodes to exactly this string, and the Memo program's log line quotes it verbatim
- **Explorer:** [Solana Explorer — devnet transaction `4kwhHob5AshLfA54dvR7SkFqxh26FLaNrYhbxN5StGYshnbtAfhrq8m8aivRCGFrTr7YCSpMFc1qzhB4eNZ8Dps7`](https://explorer.solana.com/tx/4kwhHob5AshLfA54dvR7SkFqxh26FLaNrYhbxN5StGYshnbtAfhrq8m8aivRCGFrTr7YCSpMFc1qzhB4eNZ8Dps7?cluster=devnet)

The root is the SHA-256 of a synthetic test artefact manifest,
`85c75d290c6222e685d40a70a6b4bbbc16bf96cee409a593512a6bb5133809f4`
— a stand-in for a Passport chain head, not a NIRVQ system output.
The anchoring key was passed as a signer, so the landed transaction
attests both the root and its signer, exactly as designed in §6.

Provenance, kept honest: the programme's first attempt could not broadcast (the devnet RPC faucet was closed and the local-validator fallbacks failed); the founder then funded the anchoring address and the anchor was broadcast and finalised. The first attempt's construction work is retained in
the bundle as history: a fully constructed, signed, locally verified
Memo transaction for devnet (throwaway payer
`AvmMebfrmyMZfPAdvQ1wJRJkbJkknxGRGBWPjSbSdH28`, TEST ONLY; signature
`35HKbeUS79MGKmwpvkCHo5ndJPZrdsFUsbHnK2LvCsddxhooiAM6qoVUrjsH6LyzVUTwXGk6rjryzxxWmkaCNpEi`)
was built against a live devnet blockhash, but at that stage the
payer could not be funded in this environment — `requestAirdrop`
returned HTTP 410, "The RPC faucet is closed on this cluster", on
both devnet and testnet, four further programmatic funding routes
failed with recorded errors, and the web faucet requires
interactive, authenticated use. A local fallback was genuinely
attempted and also failed: Agave 4.4.2's `solana-test-validator`
panics at startup in this sandbox (an io_uring assertion), and
Agave 3.0.14 ran with the genuine Memo program loaded but its
faucet path failed every airdrop (`TransactionDataTooLarge(30061)`)
and no funding transaction landed. Once the founder funded the
anchoring address `9mjcWyCnpYyJV3vGq8tLG2MX2sHFiRutYzgKJ97Sx2uu`, the identical construction — same
root, same Memo convention — was rebuilt against a fresh blockhash,
signed by that address, broadcast via public devnet RPC, and
finalised as recorded above.

This is **devnet** — Solana's test network, whose SOL is valueless. The anchoring mechanism is therefore demonstrated end-to-end on a public network; **mainnet anchoring was not performed** and no mainnet claim is made. The paper's anchoring claims (§§5.2, 6) are updated
accordingly: the §6 construction is now demonstrated end-to-end on
a public network, at devnet scope; the Bitcoin evidence anchor in
block 979115 remains the long-horizon precedent, and neither anchor
is upgraded beyond what it proves (§9.4).

## 9. Limitations and the case against

### 9.1 "Just encrypt the file" — the steelman, conceded where it wins

It is the first objection any Solana operator raises, and it
deserves a direct answer rather than a dismissive one — because
for many operators it is right. A Solana keypair file is a JSON
array of 64 bytes. age will encrypt it in one command, to one or
many recipients; since v1.3.0 age ships a native hybrid
post-quantum recipient (ML-KEM-768 via HPKE, `age-keygen -pq`),
so the objection cannot be waved away on quantum grounds. GnuPG
will encrypt it under a passphrase alone. `ssss`, SLIP-39, or
Vault's Shamir seal will split the wrapping secret across
custodians at any threshold. age's plugin ecosystem will hold the
identity inside a YubiKey, a TPM, or a Secure Enclave. A single
operator with a rehearsed offline ceremony built from these tools
has, today, a *better* custody story than a pre-production system
like ours, and we say so without qualification.

What none of those tools provides is a *lifecycle*. Rotating an
age-encrypted secret means decrypting it: the plaintext exists, in
the clear, at every migration, for as many decades as the secret
must live. An age file carries no verifiable record of its own
history — no third party can check when it was sealed, re-wrapped,
or retired, except by trusting the operators' private notes. And
there is nothing to revoke: a compromised recipient decrypts every
copy of the old ciphertext forever. NIRVQ exists for the operators
for whom those three gaps are the actual risk: secrets that must
be re-wrapped to new epochs and key sets *without* decrypting the
payload, whose custody history an auditor, insurer, or successor
must be able to verify from a hash-chained, externally anchored
Passport rather than from testimony, and whose compromised epochs
must be burnable as a governance act. Where those requirements do
not hold — the solo operator, the small stable team, the
short-lived key — the honest advice of this paper is to use age,
split the secret with Shamir, rehearse the recovery, and stop.

### 9.2 The combiner, attacked

The envelope holds if at least one of the three legs (ML-KEM, HQC,
anchor secret) stays secret. We grade that statement here as we
have graded it throughout: a plausible conjecture, not a proven
theorem, and this section is where we argue against it at full
strength.

**The conjecture has no inherited proof.** The NVQ4 combiner
resembles the parallel combiners of Giacon, Heuer and Poettering,
whose theorem requires a split-key PRF core fed the ingredient
secrets with their ciphertexts. NVQ4 is not that theorem
instantiated: it adds a non-KEM symmetric third input, held per
epoch and reused across every envelope in the epoch, and it uses
HKDF-SHA-384 where the results assume a split-key PRF or a random
oracle. The case in which both KEM families fall rests on a named
assumption, A-EXT — that the key derivation, the AES-256-GCM body
and the HMAC construction leak nothing helping an adversary who
lacks the 32-byte anchor secret — which no independent reviewer
has endorsed, qualified, or rejected. The independent review has
been prepared, with published terms of reference; it has not been
engaged. Until it reports, every use of the survival statement in
this paper is a conjecture doing the work of a theorem, and
readers should discount it accordingly.

**The leg of last resort has the weakest custody in the system.**
A symmetric secret's security is its custody, and the anchor's
custody today is process separation on one machine under one
administrative domain, with custodian material in a cleartext
file store (0600) and an HSM seam untested against hardware. The
anchor is held per epoch, not per object, so one copying event
exposes it for every envelope in the epoch; a silently copied
share is undetectable by construction; and burn is revocation,
not erasure, against anyone who copied material first. An anchor
copied once, silently, retires the third leg for its epoch
forever, and no signal fires.

**The anchor's backup carries a pre-quantum assumption.** The
backup path's Feldman VSS commitments are hiding only under the
discrete-logarithm assumption. A future CRQC working from
harvested commitment transcripts could recover sub-threshold
shares of the anchor secret's backup — eroding the threshold
margin from the transcript side. Precision matters here: that
yields backup share material, not the envelope, not the KEM legs,
and not the payload; even a reconstructed anchor is one of three
inputs the KEK requires. But a transcript is as harvestable as a
ciphertext, and the leg designed to survive the KEMs' fall should
not itself depend, in its backup path, on an assumption a quantum
computer breaks. We disclose this as both sister papers do; it is
not yet mitigated.

**One leg is not yet a standard.** ML-KEM is FIPS 203. HQC was
selected by NIST on 11 March 2025 as a backup mechanism, with a
final standard planned for 2027; no FIPS standard exists, and its
parameters may change. Its history earns scrutiny rather than a
free pass: a decryption-failure attack retired the round-2
parameter set hqc-256-1 in 2020, and in 2025 liboqs disabled HQC
by default over a specification-level flaw in its
Fujisaki–Okamoto transform (CVE-2025-48946). Neither touches
HQC-192 as specified today, and NIST chose HQC over BIKE partly
for its more mature decryption-failure analysis — but a leg with
an unfinished standard and a demonstrated history of parameter
retirement is an open risk the conjecture inherits, and this
construction supports no in-tree primitive swap with which to
answer it.

**Diversity cuts both ways, and we claim only the half that is
true.** ML-KEM and HQC share no design lineage — structured
lattices against error-correcting codes — and that is the point:
it is NIST's stated reason for selecting HQC as a backup, and
correlated cryptanalysis is the failure the second leg exists to
prevent. What diversity does not cover is everything the two legs
*do* share: one library (liboqs 0.16.0), one build pipeline, one
host, one hash family. Independence holds in the algebra;
implementation, operator and host are common-mode. And the
conjunction runs against the operator as well as the attacker:
confidentiality needs one leg to survive, but opening needs all
three, so every leg added as a hedge is also a way for the
archive to become permanently unopenable.

### 9.3 Custody as shipped, not as designed

The custody claims of §5.3 describe the design. The shipped
reference implementation differs in eight catalogued respects,
none rated cosmetic. Custodians run as separate processes on one
machine — one kernel, one operator, one site — so host compromise
defeats the process separation, and multi-machine,
multi-organisation custody is unbuilt (G1). Custodian material
rests in a cleartext file store under mode 0600 (G2), and the
PKCS#11 path that would replace it is configuration-only, untested
against any hardware, and — though it fails closed — therefore not
yet a path an operator can take (G3). Epoch-key persistence (G6)
is opt-in and off by default, and its port to the wired service's
CLI is still pending, so on the production-shaped path a restart
permanently bricks prior envelopes (G4). A seal/burn race
(DD25-CC2) that can deadlock the service is open; the suite
result of 2,584 passed is reported, as it must be, with its one
deselected test — the DD25-CC2 test, which hangs indefinitely
(G5). Burn is revocation, not erasure: material copied before a
burn still opens pre-burn envelopes, a limit demonstrated in the
sister work and removable by no fix (G6). A copy of an anchor
share that is never used is undetectable by construction
(R-ACSP-1); the system detects certain uses of copied material,
never the copying (G7). Governance is single-operator: curator and
burn-board thresholds are caller-asserted, not independently held
(G8).

For Solana the consequence is sharper than for a general archive,
because the proposed sealed asset — a program upgrade authority —
is itself the power to replace live program code. We therefore
state the adoption boundary without qualification: the shipped
system supports a supervised, single-host pilot with disposable
test keys. It does not yet support backups of real upgrade
authorities, and is blocked from doing so by G1, G2/G3, G4, G5,
and G8 independently. Burn must never be presented to an operator
as remediation for a copied backup; the remediation for a
compromised authority is rotation of the authority on-chain.

| # | Gap (as shipped) | Test-key pilot | Real authority backups |
|---|---|---|---|
| G1 | Custodians: processes on one machine | Proceed (labelled single-host) | **Blocked** |
| G2 | FileKeyStore cleartext, 0600 | Proceed (disposable keys) | **Blocked** |
| G3 | PKCS#11 untested, fails closed | Proceed | **Blocked** (no alternative to G2) |
| G4 | G6 opt-in/off; wired-CLI port pending | Proceed, no restart-survival claim | **Blocked** |
| G5 | DD25-CC2 seal/burn deadlock open | Proceed, burns quiesced only | **Blocked** |
| G6 | Burn not retroactive | Proceed | Blocked if burn is the remediation plan |
| G7 | Silent anchor-share copy undetectable (R-ACSP-1) | Proceed | Proceed only with residual disclosed; copy-detection claims blocked |
| G8 | Single-operator governance | Proceed (labelled) | **Blocked** |

### 9.4 The anchoring leg, attacked

**What a Solana anchor proves — and what it does not.** A
Memo-program anchor establishes one fact: that a 32-byte hash was
included in a transaction in a block at a given slot, once that
slot is finalised. It does not establish the content the hash
commits to (which is proved only by later presentation of the
preimage), the identity of the sealer (the transaction's fee-payer
is an ordinary Ed25519 key, and anyone can anchor any hash), the
correctness of the sealing event the hash describes, or a precise
wall-clock time (a slot's Unix time is a stake-weighted estimate
by the validator set). We therefore treat the Solana anchor as a
*fast existence witness*, never as evidence of provenance.

**The quantum question, answered narrowly.** Solana anchor keys
are Ed25519 keys, and a cryptanalytically relevant quantum
computer would recover their private keys from their public keys.
That break does not reach backwards: the existence claim rests on
consensus finalisation and the block hash-chain, not on signature
unforgeability, so a 2026 anchor remains a valid 2026 timestamp in
a post-quantum world. What expires is *attribution*: after such a
break, the anchor key no longer authenticates its operator for new
anchors. Anchor keys in this design are therefore time-bounded
identities, rotated while classical assumptions hold, with
long-term authentication carried by the Passport's own signature
chain.

**Why the Solana anchor is not the only anchor.** Solana
validators prune: local ledger retention is a bounded,
FIFO-purged window, and full history survives only in separate
archival infrastructure operated as a service, not as a protocol
obligation. A timestamp whose verification depends on one
ecosystem's archive operators still existing — and still serving
2026 data — in 2056 is a weaker object than NIRVQ's decades-scale
claims require. Every Passport anchor is therefore dual-anchored:
the same hash is committed to Bitcoin via OpenTimestamps, whose
proofs verify against block headers alone and whose full history
is replicated by thousands of independent archival nodes. The
Solana anchor contributes speed and a finalised slot within a
second of the event; the Bitcoin anchor contributes the long
horizon. Neither is asked to do the other's job.

**Discipline.** An anchor is recorded in the Passport only after
the containing slot reaches `finalized`, together with the
transaction signature, slot, blockhash, and the consensus regime
that certified it. An anchor observed at any lesser commitment is
treated as not having happened; if its block is later orphaned,
the Passport gains a corrective re-anchor event rather than an
edit.

## 10. Related work and the novelty ceiling

| Existing tool | Use it for | NIRVQ is not competing with it on |
|---|---|---|
| SLIP-39 (Trezor) | Threshold mnemonic backup of a secret | Secret-sharing itself |
| age ≥ 1.3.0 | Encrypting a file, incl. to a post-quantum hybrid recipient | Single-file encryption |
| Ledger / Solana CLI | Holding and using live Solana keys | Signing and hardware isolation |
| Squads | Threshold authorisation of on-chain actions | On-chain governance of authorities |
| OpenTimestamps | Proving a digest existed by a Bitcoin block | Timestamping |
| Published key ceremonies (IANA, Zcash) | Witnessed generation of critical keys | Generation procedure |

NIRVQ introduces no new cryptographic primitive. Its envelope is a
combiner over known constructions — ML-KEM-768 (FIPS 203), HQC-192
(NIST-selected, not a FIPS standard), and a threshold-held anchor
secret — and the statement that it holds if at least one of those
three legs stays secret is a plausible conjecture, not a proven
theorem. Its secret-sharing is Shamir's; its timestamping is
OpenTimestamps; its threshold authorisation neighbour, Squads, and
its file-encryption neighbour, age — which since v1.3.0 already
ships a hybrid ML-KEM-768 post-quantum recipient — are mature prior
art that this work does not supersede. The contribution claimed is
narrower: the *combination* of two independent post-quantum KEM
families with threshold anchor custody in a single envelope for
Solana's long-lived at-rest secrets, and the *lifecycle and
verifiability layer* around that envelope — re-wrap migration to a
new epoch and key set without decrypting the payload, epoch burn
as application-level revocation, and a per-object Ciphertext
Passport whose hash-chained record of seal, re-wrap, and burn
events a third party can verify and whose log can be externally
anchored. That combination, as a single system aimed at validator
withdrawer keys, program upgrade-authority backups, and multisig
member secrets, is what is offered as new — no more. NIRVQ is a
pre-production reference implementation: its custodians run on one
machine, its epoch-key persistence is opt-in and off by default, a
cross-suite primitive swap is not supported, and independent
cryptographic review has been prepared but not engaged.

Solana's own post-quantum work (§2.4) is the closest ecosystem
neighbour and the clearest contrast: the Winternitz-vault
demonstrations, the SIMD discussions, the closed Falcon-precompile
proposal, and the Foundation's announced recovery-key and
consensus programmes all address *transaction authorisation* —
how a Solana account signs in a post-quantum world. None of them
addresses the secrecy of the keypair files, authority backups and
archives this paper is about, and this paper's construction
addresses none of theirs. The two problem spaces share a deadline
and nothing else.

## 11. Conclusion

**Scope, as narrowed by adversarial review.** This paper's claims
survive hostile scrutiny only for a narrow, identifiable set of
Solana operators: those who (i) must hold digital, replicated
backups — physical-only custody is not operationally available to
them — of (ii) authorized-withdrawer keys, single-key program
upgrade or mint authorities for live programs and tokens that have
neither been transferred to a multisig PDA nor finalised,
custodian cold-wallet seeds, or client release-signing keys,
(iii) whose compromise would be total and irreversible, whose
secrecy horizon plausibly exceeds the authority's expected
rotation or retirement, and who (iv) today store those backups as
plaintext keypair files or wrap them in RSA/ECDH-based envelope
encryption or password-derived keys. For that set, the exposure is
real and begins classically, today: Solana's default key artefact
is unencrypted plaintext, every copy is indistinguishable from a
stolen one, and a copy harvested now may additionally be opened
from its quantum-vulnerable wrap by a future CRQC, undetectably
and without remedy. For that set, and that set only, migration is
justified on precautionary grounds — first to the boring endpoints
that already exist (transfer the authority to a multisig PDA,
finalise the program, or hold the backup under AES-256 with
offline threshold-held keys), and, once independently reviewed and
production-ready, to a diversified post-quantum envelope with
header-only re-wrap of the NVQ4 kind. Everything outside that set
is adequately served by rotation, by the multisig and finalisation
exits the protocol already provides, or by ordinary key hygiene;
and no sealing of any archive extends an Ed25519 authority's own
life past a CRQC, because the public key it protects is already
public — that migration belongs to the protocol, not to this
paper.

Within that scope, the executed evidence of §8 is the paper's
centre of gravity: a synthetic validator-keypair backup sealed,
opened byte-identically, and Passport-verified with its grade and
labels quoted unlaundered; a re-wrap executed with the decryption
path sabotaged, proving migration without plaintext exposure; seven
failure cases that all failed as designed, including the re-run of
the burn-propagation regression whose fix (PR #14) this programme
independently confirmed in the current tree; measurements showing
a constant 10,495-byte envelope overhead; and a Solana anchoring
demonstration executed on public devnet and recorded at
`finalized` commitment, cited by signature in §8.5.
The system these proofs exercise remains pre-production: custody
on one machine, persistence opt-in, a disclosed deadlock open,
and an independent review prepared but not engaged. The next steps
are the ones §7 and §9 name — multi-machine, multi-organisation
custody, the engaged review, and a test-keys-only pilot whose
verifier is not us. Until those exist, this paper's recommendation
is the narrow one above, and no broader.

## References

### A. Standards & specifications

1. Josefsson, S. & Liusvaara, I. — *RFC 8032: Edwards-Curve Digital
   Signature Algorithm (EdDSA)*. IRTF, Informational, January 2017.
   https://www.rfc-editor.org/rfc/rfc8032
2. NIST — *FIPS 203: Module-Lattice-Based Key-Encapsulation
   Mechanism Standard (ML-KEM)*. FIPS Publication 203, NIST,
   2024-08-13. https://doi.org/10.6028/NIST.FIPS.203
   *(sister-verified)*
3. NIST — *FIPS 204: Module-Lattice-Based Digital Signature
   Standard (ML-DSA)*. FIPS Publication 204, NIST, 2024-08-13.
   https://doi.org/10.6028/NIST.FIPS.204 *(sister-verified)*
4. NIST — *FIPS 205: Stateless Hash-Based Digital Signature
   Standard (SLH-DSA)*. FIPS Publication 205, NIST, 2024-08-13.
   https://doi.org/10.6028/NIST.FIPS.205 *(sister-verified)*
5. NIST — *HQC selected as fifth post-quantum algorithm* (backup
   KEM; selection announcement, **not** a published FIPS standard).
   NIST, 2025-03-11.
   https://www.nist.gov/news-events/news/2025/03/nist-selects-hqc-fifth-algorithm-post-quantum-encryption
   *(sister-verified)*
6. NIST — *IR 8547: Transition to Post-Quantum Cryptography
   Standards* (final, 2026-10-27). https://doi.org/10.6028/NIST.IR.8547
   *(sister-verified)*
7. NIST — *IR 8105: Report on Post-Quantum Cryptography*. NIST,
   2016. Direct URL [unverified as cited in sister papers].
8. Krawczyk, H. & Eronen, P. — *RFC 5869: HMAC-based
   Extract-and-Expand Key Derivation Function (HKDF)*. IETF,
   May 2010. https://www.rfc-editor.org/rfc/rfc5869
   *(sister-verified)*
9. SatoshiLabs — *SLIP-39: Shamir's Secret-Sharing for Mnemonic
   Codes*. December 2017 *(sister-verified)*. Canonical URL
   [unverified as cited]; tracks cite secondary summaries —
   see C-49, C-50.
10. C2SP — *age encryption format specification, v1* (X25519 /
    scrypt recipient stanzas, ChaCha20-Poly1305 payload).
    https://age-encryption.org/v1 ; source as cited by tracks:
    https://raw.githubusercontent.com/C2SP/C2SP/8b6a842e0360d35111c46be2a8019b2276295914/age.md
11. Todd, P. — *OpenTimestamps protocol* (calendar aggregation,
    Merkle batching, OP_RETURN commitment, `.ots` proofs).
    Protocol documentation; see also B-13 and C-51.
12. Solana Improvement Documents — *SIMD-0001: Solana Proposal
    Process* (status: Living).
    https://raw.githubusercontent.com/solana-foundation/solana-improvement-documents/main/proposals/0001-simd-process.md
13. Solana Improvement Documents — *SIMD-0326 / SIMD-0525
    (Alpenglow)* — cited via the Solana finality documentation
    (C-8) for commitment/finality definitions and the stated
    2026-10-21 activation. Proposal texts not separately
    consulted; status [unverified] beyond C-8.
14. Solana Improvement Documents — *SIMD-0461* (post-quantum
    signature proposal thread, PR #461) — opened 2026-02-01,
    closed unmerged 2026-06-17 **per secondary sources C-45/C-46**;
    https://github.com/solana-foundation/solana-improvement-documents/pull/461
15. Solana Improvement Documents — *SIMD-0579: Keccak-p[1600]
    Syscall*.
    https://github.com/solana-foundation/solana-improvement-documents/blob/main/proposals/0579-keccak-p1600-syscall.md
16. Solana Improvement Documents — *SIMD-0296: Larger Transaction
    Size*.
    https://github.com/solana-foundation/solana-improvement-documents/blob/main/proposals/0296-larger-transactions.md
17. FinCEN / FFIEC — *BSA/AML Manual, Appendix P: BSA Record
    Retention Requirements* (five-year general rule).
    https://bsaaml.ffiec.gov/manual/Appendices/17
18. European Union — *Regulation (EU) 2023/1114 (MiCA), Art. 68*
    (records kept five years, up to seven on request); text as
    cited: https://www.mica.info/article/68/ ; and *Commission
    Delegated Regulation (EU) 2025/1140* (MiCA record-retention
    technical standard):
    https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32025R1140

### B. Academic papers & preprints

1. Shor, P.W. — "Algorithms for Quantum Computation: Discrete
   Logarithms and Factoring." *Proceedings of the 35th Annual
   Symposium on Foundations of Computer Science (FOCS)*, 1994,
   pp. 124–134. doi:10.1109/SFCS.1994.365700. *(verified)*
2. Shor, P.W. — "Polynomial-Time Algorithms for Prime
   Factorization and Discrete Logarithms on a Quantum Computer."
   *SIAM Journal on Computing* 26(5), 1484–1509, October 1997.
   arXiv:quant-ph/9508027. doi:10.1137/S0097539795293172.
   *(verified)*
3. Grover, L.K. — "A Fast Quantum Mechanical Algorithm for
   Database Search." *Proceedings of the 28th Annual ACM Symposium
   on the Theory of Computing (STOC)*, May 1996, pp. 212–219.
   arXiv:quant-ph/9605043. doi:10.1145/237814.237866. *(verified)*
4. Zalka, C. — "Grover's Algorithm and Quantum Counting on a
   Quantum Computer" / Grover parallelisation limits. *Physical
   Review A* 60, 1999. *(as cited in the Bitcoin paper; exact
   article title [unverified] — the Bitcoin bibliography cites it
   descriptively as "Grover parallelisation limits.")*
5. Shamir, A. — "How to Share a Secret." *Communications of the
   ACM* 22(11), 1979. *(sister-verified)*
6. Feldman, P. — "A Practical Scheme for Non-interactive
   Verifiable Secret Sharing." *Proceedings of the 28th Annual
   Symposium on Foundations of Computer Science (FOCS)*, 1987.
   [Bibliographic details from standard citation practice;
   page numbers [unverified] — not re-checked for this track.]
7. Haber, S. & Stornetta, W.S. — "How to Time-Stamp a Digital
   Document." *Journal of Cryptology* 3, 99–111, 1991.
   *(sister-verified)*
8. Giacon, F., Heuer, L. & Poettering, B. — "KEM Combiners."
   *Public-Key Cryptography — PKC 2018*; IACR ePrint 2018/024.
   [GHP18] *(sister-verified)*
9. Millerjord, [first name unverified], Stebila, D. & Steckel,
   [first name unverified] — "Split-Key PRFs and Extended Hybrid
   Security for KEM Combiners." *IACR Communications in
   Cryptology* 2(4). https://cic.iacr.org/p/2/4/17/pdf
   *(sister-verified)*
10. Roetteler, M., Naehrig, M., Svore, K.M. & Lauter, K. —
    "Quantum Resource Estimates for Computing Elliptic Curve
    Discrete Logarithms." arXiv:1706.06752, 2017.
    *(sister-verified)*
11. Gidney, C. & Ekerå, M. — "How to Factor 2048 Bit RSA Integers
    in 8 Hours Using 20 Million Noisy Qubits." *Quantum* 5, 433,
    2021; arXiv:1905.09749. *(sister-verified)*
12. Mosca, M. — "Cybersecurity in an Era with Quantum Computers:
    Will We Be Ready?" *IEEE Security & Privacy* 16(5), 38–41,
    2018. (Source of the X + Y > Z inequality.) IACR ePrint
    2015/1075. *(sister-verified)*
13. Mosca, M. & Piani, M. — *Quantum Threat Timeline Report*
    (expert-elicitation survey; Global Risk Institute /
    evolutionQ). Editions cited across the programme: 2022
    (December 2022, *sister-verified*); 2024 (32 experts):
    https://globalriskinstitute.org/publication/2024-quantum-threat-timeline-report ;
    2025 (26 experts; report dated 2026-03-09 per Track 02 —
    authorship of the 2025 edition [unverified], see §E-4).

### C. Industry & project documentation

#### C-i. Solana core documentation (solana.com / Solana Foundation)

1. Solana Developer Docs — "Accounts."
   https://solana.com/developers/docs/core/accounts
2. Solana Developer Docs — "Wallets & signatures."
   https://solana.com/developers/docs/core/wallets
3. Solana Developer Docs — "Program-Derived Addresses (PDAs)."
   https://solana.com/developers/docs/core/pda
4. Solana Developer Docs — "Transactions."
   https://solana.com/developers/docs/core/transactions
5. Solana Developer Docs — "Confirmation & finality" (commitment
   levels). https://solana.com/developers/docs/core/transactions/confirmation
6. Solana Developer Docs — "Fees" (5,000 lamports/signature base
   fee; prioritisation fees).
   https://solana.com/developers/docs/core/fees
7. Solana Developer Docs — "Deploying Programs" (upgradeable BPF
   loader; upgrade authority; `set-upgrade-authority --final`).
   https://solana.com/developers/docs/programs/deploying
8. Solana Developer Docs — "Settlement Finality and Commitment
   Levels" (Alpenglow; `finalized` = finalisation certificate).
   https://solana.com/developers/docs/defi/finality
9. Solana Developer Docs — "Solana CLI basics" (default keypair
   path, `solana-keygen`, seed-phrase recovery).
   https://solana.com/developers/docs/intro/installation/solana-cli-basics
10. Solana Developer Cookbook — "Load a keypair from file."
    https://solana.com/developers/cookbook/development/load-keypair-from-file.md
11. Solana Developer Docs — "Stake Accounts" (stake/withdraw
    authorities).
    https://solana.com/developers/docs/references/staking/stake-accounts
12. Solana Developer Docs — "EIP-1967 on Solana: Program Upgrades
    Without Proxies" (upgrade-authority mechanics; multisig
    recommendation).
    https://solana.com/developers/docs/migrate-to-solana/ethereum/standards/eip1967
13. Solana Foundation developer-content (GitHub) — "Deploying
    Programs."
    https://github.com/solana-foundation/developer-content/blob/HEAD/docs/programs/deploying.md
14. Solana Protocol Specification — ch. 6, "Validator Wire
    Protocols" (TPU/QUIC; gossip).
    https://bw-solana.github.io/solana-protocol-spec/06-validator-wire-protocols.html
15. Solana Protocol Specification — ch. 16, "Epochs, Leader
    Schedule, Stake, Fees and Rewards" (`slots_per_epoch =
    432,000`).
    https://bw-solana.github.io/solana-protocol-spec/16-epochs-leader-schedule-stake-fees-and-rewards.html
16. Solana Protocol Specification — ch. 19, "Implementation-
    Specific Interoperability Profiles" (TPU X25519 key exchange;
    TLS cipher suites).
    https://bw-solana.github.io/solana-protocol-spec/19-implementation-specific-interoperability-profiles.html

#### C-ii. Loader, validator & client sources

17. `solana-loader-v3-interface` 2.2.0 — `instruction.rs` source
    (docs.rs): UpgradeableLoaderInstruction variants.
    https://docs.rs/solana-loader-v3-interface/2.2.0/src/solana_loader_v3_interface/instruction.rs.html
18. `solana-program` — `bpf_loader_upgradeable.rs` source (docs.rs;
    versions 1.6.3 / 1.11.2 as cited by tracks).
    https://docs.rs/crate/solana-program/1.11.2/source/src/bpf_loader_upgradeable.rs
19. Agave validator guide — `validator-start.md` (anza-xyz/agave
    docs; identity keypair handling, paper wallet). **As cited via
    a personal fork mirror — see §E-1.**
    https://github.com/cavemanloverboy/gobble/blob/HEAD/agave/docs/src/operations/guides/validator-start.md
20. Vote Account Management (Solana validator documentation,
    **as cited via the Chorus One MEV repository mirror — §E-1**).
    https://github.com/ChorusOne/solana-mev/blob/HEAD/docs/src/running-validator/vote-accounts.md
21. Posthuman operator guide — "Solana Validator Keys" (three-
    keypair risk table; operator practice, secondary).
    https://hub.posthuman.digital/node-ops/solana/keys
22. Solpilled — "Solana Validators and Clients (2026): Agave to
    BAM" (client stake shares, secondary).
    https://solpilled.com/learn/validators-and-clients/
23. Grey Area Labs — "Firedancer: Solana's Second Validator Client
    vs Agave (2026)" (secondary).
    https://greyarealabs.co/2026/03/23/firedancer-explained/
24. Chainscore Labs — "Solana Feature Gate Activation Process"
    (secondary analysis).
    https://chainscorelabs.com/protocol/solana/governance-and-parameter-changes/feature-gate-activation-process

#### C-iii. SPL Token / Token-2022, SPL Memo, Metaplex

25. SPL Token Program docs — https://spl.solana.com/token/
26. Solana Program Library (GitHub) — Token program documentation
    (`token.mdx`).
    https://github.com/solana-labs/solana-program-library/blob/HEAD/docs/src/token.mdx
27. Solana Developer Docs — "Set Authority" (token basics).
    https://solana.com/developers/docs/tokens/basics/set-authority
28. Solana Developer Docs — "Thaw Account" (token basics).
    https://solana.com/developers/docs/tokens/basics/thaw-account
29. Solana Developer Docs — "Token Extensions" (Token-2022
    overview). https://solana.com/developers/docs/tokens/extensions
30. Solana Developer Docs — "Permanent Delegate" extension.
    https://solana.com/developers/docs/tokens/extensions/permanent-delegate
31. Solana Developer Docs — "Metadata" extension.
    https://solana.com/developers/docs/tokens/extensions/metadata
32. Solana Developer Docs — "Memo Transfer" extension /
    `@solana-program/memo`.
    https://solana.com/developers/docs/tokens/extensions/memo-transfer
33. SPL Memo program documentation (program
    `MemoSq4gqABAXKb96qnH8TysNcWxMyWCqXgDLGmfcHr`).
    https://www.solana-program.com/docs/memo
34. `spl-memo` crate documentation, v6.0.0 (docs.rs).
    https://docs.rs/spl-memo/6.0.0/spl_memo/
35. SPL Memo program documentation **as cited via the solana-py
    documentation site (secondary mirror — §E-1)**.
    https://michaelhly.com/solana-py/spl/memo/intro/
36. Metaplex — "Token Metadata" documentation.
    https://developers.metaplex.com/token-metadata
37. Metaplex — "Update" (Token Metadata).
    https://developers.metaplex.com/token-metadata/update
38. SPL Token authorities reference **as cited via
    solana.codeguides.io (secondary developer guide — §E-1)**.
    https://solana.codeguides.io/spl-token-program/authorities/ ;
    companion: https://solana.codeguides.io/spl-token-program/the-spl-token-program/

#### C-iv. Squads, Anchor, multisig & deployment tooling

39. Squads Protocol — v4 documentation / TypeDoc (time locks,
    roles; program deployment address). https://typedoc.squads.so/
40. Squads Protocol — v4 repository (GitHub).
    https://github.com/Squads-Protocol/v4
41. Squads — "How Squads Works" (current docs).
    https://new-docs.squads.so/getting-started/how-squads-works
42. Squads — "Multisig Best Practices" (current docs).
    https://new-docs.squads.so/resources/multisig-best-practices
43. Squads v3 docs — "What's a Squad."
    https://docs.squads.so/squads-v3-docs/basics/whats-a-squad
44. Squads v3 docs — "Manage Members."
    https://docs.squads.so/main/navigating-your-squad/members/manage-members
45. Squads Protocol v4 security configuration guide **as cited via
    a publish.obsidian.md mirror (§E-1)**.
    https://publish.obsidian.md/sos/standard/wiki/squads
46. Anchor — CLI reference.
    https://www.anchor-lang.com/docs/references/cli
47. Anchor — "Verifiable Builds."
    https://www.anchor-lang.com/docs/references/verifiable-builds
48. Chainstack Docs — "Solana: Upgrade a program from another
    program" (CPI-callable loader instructions; PDA as upgrade
    authority).
    https://docs.chainstack.com/docs/solana-upgrade-program-from-program
49. Raydium Docs — "Admin keys and multisig."
    https://docs.raydium.io/security/admin-and-multisig
50. Ledger Support — Solana keypair/derivation article (as cited,
    Track 16). https://support.ledger.com/article/8166861096349-zd

#### C-v. Post-quantum Solana landscape & incidents

51. Solana Foundation — "Solana Is Going Post-Quantum: Lands on
    Mainnet by March 2027." solana.com news, 2026-12-03.
    https://solana.com/news/solana-is-going-post-quantum
52. Solana Foundation — "Solana's Quantum Readiness." solana.com
    news, 2026-04-27. [URL as harvested — §E-3]
    https://solana.com/news/quantum-readiness
53. Anza — "Securing Solana Against a Powerful Quantum Adversary."
    2026-04-27. https://www.anza.xyz/blog/securing-solana-against-a-powerful-quantum-adversary
54. Anza — "Quantumglow: Will Solana's Performance Survive Quantum
    Computing?" 2026-07-30.
    https://www.anza.xyz/blog/quantumglow-will-solana%E2%80%99s-performance-survive-quantum-computing
55. Jump Crypto — "Quantum Migration Paths for Solana."
    2026-04-27.
    https://jumpcrypto.com/resources/quantum-migration-paths-for-solana
56. Project Eleven / Solana Foundation — press release, PR
    Newswire, 2025-12-16.
    https://www.prnewswire.com/apac/news-releases/project-eleven-to-advance-post-quantum-security-for-the-solana-network-302642878.html
57. Blueshift — "Quantum-Proofing Solana." 2026-04-27.
    https://www.blueshift.gg/research/quantum-proofing-solana
58. blueshift-gg — `solana-winternitz-vault` (GitHub; hash-based
    vault demo — **demo code, not shipped protocol**).
    https://github.com/deanmlittle/solana-winternitz-vault
59. blueshift-gg — `solana-falcon512` (GitHub; **demo/experimental**).
    https://github.com/blueshift-gg/solana-falcon512
60. solana-program — `ed25519` program repository (GitHub).
    https://github.com/solana-program/ed25519
61. Quantum Tracker — "Solana — Quantum Exposure Report"
    (secondary tracker; SIMD-0461 status).
    https://quantumtracker.org/reports/blockchains/solana.html
62. Grey, K.M. — "How Is Solana Preparing for Q-Day? A
    Layer-by-Layer Map." Substack, 2026-11-13 (secondary).
    https://katemgrey.substack.com/p/how-is-solana-preparing-for-q-day
63. Solana Foundation — "Slope Wallet Incident Update."
    2022-08-02. https://solana.com/news/8-2-2022-application-wallet-incident
    *(also in the Bitcoin paper bibliography)*
64. Seed Phrase Guide — Slope case file (forensic-report summary;
    secondary). https://seedphraseguide.com/case-files
65. Wormhole — "Incident Report, 02/02/22" (project's own report,
    Medium).
    https://wormholecrypto.medium.com/wormhole-incident-report-02-02-22-ad9b8f21eec6?ref=hackernoon.com

#### C-vi. Key-management practice & tooling (Tracks 06, 17)

66. GitHub Docs — "Using secrets in GitHub Actions"; "Configuring
    the retention period for artifacts and logs"; "Removing
    workflow artifacts."
    https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets ;
    https://docs.github.com/en/organizations/managing-organization-settings/configuring-the-retention-period-for-github-actions-artifacts-and-logs-in-your-organization ;
    https://docs.github.com/en/actions/how-tos/manage-workflow-runs/remove-workflow-artifacts
67. HashiCorp Vault — "PGP-encrypted key shares" (Shamir seal;
    default 5 shares / threshold 3).
    https://docs.hashicorp.com/vault/tutorials/archive/pgp-encrypted-key-shares
68. FiloSottile/age — releases (v1.3.0 native post-quantum
    recipients, HPKE hybrid ML-KEM-768, `age-keygen -pq`).
    https://github.com/FiloSottile/age/releases
69. `ssss-split(1)` man page (Debian) — Shamir split/combine.
    https://manpages.debian.org/bookworm/ssss/ssss-split.1.en.html
70. SLIP-39 specification summary **via DeepWiki (secondary —
    §E-1)**. https://deepwiki.com/satoshilabs/slips/3.1-slip-0039-technical-specification ;
    overview: https://encryptioncodex.org/algorithms/slip-39
71. BorgBackup documentation — age hardware identities (FIDO2,
    YubiKey PIV, TPM 2.0, Secure Enclave plugins).
    https://borgbackup.readthedocs.io/en/master/deployment/age.html
72. ShellHacks — "Configure OpenSSH for Post Quantum Key Exchange"
    (hybrid PQ key exchange defaults, OpenSSH 9.0/10.0; secondary).
    https://shellhacks.dev/library/openssh-post-quantum
73. Lamarr Labs Field Guide — "OpenSSH" (HNDL framing; secondary).
    https://fieldguide.lamarrlabs.com/OpenSSH
74. PostQuantum.com — "Quantum Threat Timeline Report 2025"
    (summary of B-13; secondary).
    https://postquantum.com/security-pqc/quantum-threat-timeline-report-2025/

> Note on Group C numbering: numbering is continuous across its
> six sub-groups — C-i 1–16, C-ii 17–24, C-iii 25–38, C-iv 39–50,
> C-v 51–65, C-vi 66–74 — for a Group C total of 74 entries.

### D. NIRVQ internal evidence (provenance only — not external bibliography)

*The NIRVQ repository is private; items below have no public URL
except D-8. They are cited as artefacts bundled with / referenced
by this paper's evidence package. NIRVQ-internal claims a reader
cannot check from the paper + evidence bundle are labelled
"asserted — not independently checkable" in the paper text.*

1. NIRVQ Team — *Shared brief, NIRVQ–Solana paper programme*
   (`BRIEF.md`): ground-truth ceiling for Gates A/B/C, PRs
   #11–#14, the DD25-CC2 test deselection, G6/FileKeyStore status,
   and the Bitcoin block-979115 OpenTimestamps anchor precedent.
   Internal, Dec 2026.
2. NIRVQ Team — *Sealing Ethereum's Long-Lived Secrets*
   (sister paper, `~/workspace/nirvq-ethereum-paper/PAPER-DRAFT.md`)
   and its Track 29 consolidated bibliography
   (`REFERENCES.md`) — source of all *(sister-verified)* entries.
3. NIRVQ Team — *Sealing Bitcoin's Long-Lived Secrets*
   (sister paper, `~/workspace/nirvq-bitcoin-paper/PAPER-DRAFT.md`),
   References and Proof Annex P-29–P-33.
4. NIRVQ — *Production Gates Recovery Report* (Gates A 6/6,
   B 8/8 + 139/139, C: 2,584 passed / 0 failed with the one
   disclosed deselection, D 142/142 manifest). Internal,
   2026-12-08.
5. NIRVQ — *F1 burn-state propagation fix* (PR #14, merged
   2026-12-08; re-proved 17/17) — fix report,
   `~/workspace/nirvq-f1-burn-fix/REPORT.md`. Internal.
6. NIRVQ — *Deep Review of nirvq-system* (internal code review,
   2026-12-07). Internal. No public URL.
7. NIRVQ — evidence manifest OpenTimestamps anchor, Bitcoin
   block 979115 (verifiable from its `.ots`). The Bitcoin paper's
   own later anchor (P-30) is **PENDING** — no block exists for
   it; do not cite it as anchored.
8. NIRVQ — public evidence page. https://nirvq.xyz/evidence
   (public URL; content not re-verified for this bibliography).

## Appendix A — Embedded Proof Annex: full in-document evidence

Companion to *Sealing Solana's Long-Lived Secrets*. For each executed demonstration: the claim, the script that ran it, the artefacts in `evidence/`, their SHA-256 hashes, and the result, with the full run outputs reproduced. **Every artefact hash is recomputable by the reader** against the bundle manifest (`evidence/BUNDLE-SHA256-MANIFEST.txt`, created at bundle assembly). The NIRVQ source repository is private and was **not** needed for any check in this annex: the demonstrations' inputs, outputs, scripts and logs are bundled. Claims about the in-tree code that produced them are marked *asserted — not independently checkable* where they rest on code inspection alone (the reader can verify artefact consistency, not code provenance).

**Environment (Proofs A–D):** main code tree `nirvq-system-main` (reference build), `.venv` Python 3.12.3, liboqs 0.16.0 (real-KEM backend; ML-KEM-768 + HQC-192), host AMD EPYC 9D25, 4 shared vCPUs (shared VM — see Proof D contention note). All data synthetic; no real keys anywhere. Proofs ran 2026-12-08.

**Verdict summary**

| Proof | Claim | Result |
|---|---|---|
| A | Seal → open → third-party Passport verification of a synthetic validator-keypair-style backup | **PASS 3/3** — verdict `VERIFIED`, grade `LOCAL-LOG-SIMULATED-CUSTODIANS`, labels quoted verbatim |
| B | Re-wrap epoch 1 → 2 with the decryption entry point disabled | **PASS 11/11** — zero body decryption; payload hash identical |
| C | Failure cases: below-quorum, tamper, post-burn, tampered log, PR #14 regression | **PASS 7/7 as required** — every negative case refused; defect not present in this tree |
| D | Envelope overhead and operation latencies | **Overhead exactly 10,495 B at every size** (140 envelopes, 2 runs); latencies under contention, minima quotable |
| E | Anchor a Passport root in a Solana transaction | **EXECUTED on devnet** — Memo transaction broadcast via public devnet RPC and recorded at `finalized` commitment, slot 530,683,591, signature `4kwhHob5AshLfA54dvR7SkFqxh26FLaNrYhbxN5StGYshnbtAfhrq8m8aivRCGFrTr7YCSpMFc1qzhB4eNZ8Dps7`; see §E |

---

### Proof A — Seal → open → third-party Passport verification (Track 23)

**Claim.** An NVQ4/VAULT envelope seals a synthetic validator-keypair-style backup; the backup opens byte-identical; a third-party verifier verifies the Ciphertext Passport from the bundled log, registry and public keys.

**Script.** `evidence/proof-a/proof_a.py`.

**Inputs (bundled).** A synthetic backup bundle of 1,650 B (SHA-256 `2ec1cfc8…ab2b8`) embedding a locally generated throwaway 64-byte Solana-style keypair file. TEST DATA ONLY; no real key material.

**Result — PASS 3/3.** Envelope 12,145 B (payload + the constant 10,495 B overhead of Proof D), magic `NVQ4`; opened output byte-identical (SHA-256 match). Auditor verdict `VERIFIED`, grade `LOCAL-LOG-SIMULATED-CUSTODIANS`, labels `UNANCHORED`, `V-6-NOT-EVALUATED-NO-KNOWN-GOOD-SET`, `V-8-V-9-REST-ON-CALLER-SUPPLIED-VIEW`, `OPERATOR-ASSERTED-TIMESTAMPS` — carried verbatim into the paper (§8.1). **The verdict is a local-log verification with simulated custodians — it is not an externally anchored verification.**

**Artefacts & hashes** (`evidence/proof-a/`):

| File | Bytes | SHA-256 (prefix) |
|---|---:|---|
| `SHA256SUMS.txt` | 909 | `d9895e8e4905cb00…` |
| `envelope.bin` | 12,145 | `ca73a7917444c497…` |
| `keys.json` | 47,163 | `18d5f48f9539d8a6…` |
| `log.jsonl` | 55,005 | `dc5ccf1d29c7e6c7…` |
| `opened_backup.json` | 1,650 | `2ec1cfc83ce1880a…` |
| `original_backup.json` | 1,650 | `2ec1cfc83ce1880a…` |
| `proof_a.py` | 7,639 | `ee898074adef4938…` |
| `proof_a_run.log` | 1,972 | `00f3c3c86fc149c8…` |
| `registry.json` | 485 | `fd1e37c77a73254f…` |
| `validator-keypair-synthetic.json` | 286 | `932c8ba684fb376a…` |
| `verify_stderr.txt` | 418 | `300e3e430ae4a9b4…` |
| `verify_stdout.txt` | 753 | `acf780e4f086ff02…` |

**Full run log** (`proof_a_run.log`):

```text
liboqs-python faulthandler is disabled
liboqs version: 0.16.0
python: 3.12.3
[setup] synthetic keypair file: 64 bytes (JSON array), sha256 of raw bytes=6c777468da1e4d54fc980a4cf1d1c252d7c0c6f0cfc73f4b1225e0f98051afa3
[setup] original bundle: 1650 B, sha256=2ec1cfc83ce1880a54c0655ee907b9e27e64b0e2b544dacf2744cf60554ab2b8
[step1] SEAL: envelope 12145 B, magic=b'NVQ4', object_id=9e1e058162b85483..., header_hash=9589c4cd789086e9...
[step2] OPEN: opened 1650 B, byte-identical to original: True, sha256 match: True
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
  "object_id": "9e1e058162b85483a4862ff31f49fda614266395c5efbcb301b13f09c8364fab",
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

**Auditor stdout** (`verify_stdout.txt`):

```text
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
  "object_id": "9e1e058162b85483a4862ff31f49fda614266395c5efbcb301b13f09c8364fab",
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

**Auditor stderr** (`verify_stderr.txt`):

```text
warning: verifying with unauthenticated custodian/witness keys (no --pins supplied); VERIFIED rests on caller-supplied keys (F-P13)
warning: registry is unsigned (no signature_hex); V-2/V-5/V-7/V-8/V-9/V-15 rest on caller-supplied, unauthenticated values (F-P13)
warning: no anchors supplied (--anchors); the verdict rests on the operator's log alone (UNANCHORED, plan 07 §2.4)
liboqs-python faulthandler is disabled
```

---

### Proof B — Re-wrap migration without decryption (Track 24)

**Claim.** An envelope's header re-wraps from epoch 1 to epoch 2 while the payload is never decrypted; body bytes and the opened payload are unchanged; the Passport records the migration and verifies from the log.

**Script.** `evidence/proof-b/proof_b_rewrap.py`. Two paths were exercised: the core `nirvq.rewrap.rewrap()` and the wired `WiredSealingService` with its F2 Passport log (code paths *asserted — not independently checkable* from the bundle).

**Method highlight.** The decryption entry point `open_envelope` was monkeypatched (tripwired) to raise during the re-wrap — the re-wrap succeeded anyway: it unwraps the DEK through tag verification only and re-checks the body by hashing its ciphertext. Payload SHA-256 `f750c387…6614` before and after, on both paths.

**Result — PASS 11/11.** Header-only invariants held (body ciphertext, body digest, object ID, nonce, profile identical); wrap fields all changed (new epoch, new KEM ciphertexts, new wrapped DEK, new tag, new header hash). Passport log records `seal` + `rewrap` with the successor binding present; third-party verify returned `VERIFIED-LOCAL` with labels `UNANCHORED`, `LOCAL LOG`, `SUCCESSOR-BINDING=PASS`. **Scope: same-suite epoch/key rotation only — no cross-suite primitive swap is shown or claimed.**

**Artefacts & hashes** (`evidence/proof-b/`):

| File | Bytes | SHA-256 (prefix) |
|---|---:|---|
| `SHA256-MANIFEST.txt` | 1,328 | `0cc37455506ad114…` |
| `envelope_after_core.bin` | 11,293 | `5d2b89e2fe429183…` |
| `envelope_after_wired.bin` | 11,293 | `73e048c90e92ecd2…` |
| `envelope_before_core.bin` | 11,293 | `b000e0cc02cb0661…` |
| `envelope_before_wired.bin` | 11,293 | `0887aed797ed3c22…` |
| `manifest.json` | 512 | `f133f819eeb9686d…` |
| `passport_events_extracted.json` | 7,862 | `e0478df0336b40a5…` |
| `payload_opened_after_core.bin` | 798 | `f750c387f3813514…` |
| `payload_opened_after_wired.bin` | 798 | `f750c387f3813514…` |
| `payload_original.bin` | 798 | `f750c387f3813514…` |
| `proof_b.db` | 77,824 | `cda940e0668d41e3…` |
| `proof_b.db.commit` | 2 | `7de1555df0c27003…` |
| `proof_b.db.lock` | 0 | `e3b0c44298fc1c14…` |
| `proof_b_passport.log.jsonl` | 62,718 | `537b62640b05fe4d…` |
| `proof_b_passport.log.jsonl.lock` | 0 | `e3b0c44298fc1c14…` |
| `proof_b_rewrap.py` | 12,020 | `fe4ca04bc3cb9186…` |
| `run1.log` | 1,670 | `612e869338c712ac…` |
| `solana_keypair_test.json` | 284 | `576bfbb1617a898a…` |
| `verify_from_log.json` | 984 | `46fdc1827a1750ed…` |

**Full run log** (`run1.log`):

```text
repo: /home/hatch/workspace/nirvq-prod-verify/nirvq-system-main
payload (798 B) sha256=f750c387f38135141722ee0fffdc648040984b7e5ef76eda80b08f1115346614

== Part A: core nirvq.rewrap.rewrap (epoch 1 -> 2) ==
liboqs-python faulthandler is disabled
[PASS] A1-seal-epoch1 -- envelope 11293 B, object_id=57de53692f6afadb..., epochs=[1, 1, 1]
[PASS] A2-rewrap-without-body-decryption -- rewrap() succeeded with open_envelope tripwired to raise; body was hashed (digest check) but never decrypted
[PASS] A3-header-only-invariants -- body_ciphertext, body_digest, object_id, nonce_b, profile identical
[PASS] A4-header-changed -- new epoch=2, new ct_1/ct_2, new wrapped_dek, new tag, new header_hash
[PASS] A5-open-migrated-byte-identical -- opened sha256=f750c387f38135141722ee0fffdc648040984b7e5ef76eda80b08f1115346614

== Part B: WiredSealingService + F2 Passport log ==
backend: REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192); key backend: v0.1 EpochStore (Phase 1 in-memory path)
[PASS] B1-create-epochs -- epoch1=ACTIVE, epoch2=ACTIVE
[PASS] B2-seal-wired -- object_id=66d07591a6ec2392..., envelope 11293 B
[PASS] B3-rewrap-wired-epoch2 -- metadata epoch_id=2, body_digest unchanged, header re-wrapped
[PASS] B4-open-migrated-byte-identical -- opened sha256=f750c387f38135141722ee0fffdc648040984b7e5ef76eda80b08f1115346614
log records=4, events found=['seal', 'rewrap']
[PASS] B5-passport-log-records-rewrap -- events=['seal', 'rewrap']; rewrap entry present=True; successor sha384 in entry=True
[PASS] B6-verify-from-log -- verdict=VERIFIED-LOCAL, labels=['UNANCHORED', 'LOCAL LOG'], SUCCESSOR-BINDING=PASS, V-7=PASS

11/11 steps PASS
PROOF-B RESULT: ALL STEPS PASS
```

**Verify-from-log output** (`verify_from_log.json`):

```text
{
  "object_id": "66d07591a6ec239253c9cf66543e20503f4031d7a1131ff2cce63c8333323dde",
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

---

### Proof C — Failure proofs (Track 25)

**Claim.** Every negative case must actually fail: below-quorum reconstruction, a tampered envelope, opening after an epoch burn, a tampered Passport log — plus the PR #14 regression re-run (post-burn F1 reconstruction must refuse in the current tree).

**Script.** `evidence/proof-c/proof_c.py`.

**Result — PASS 7/7 as required** (positive control included):

| Case | Outcome |
|---|---|
| Positive control | Open returned the exact 374 B payload |
| T1 insufficient quorum (2 of 3) | Refused: `InsufficientShares: 2 custodian(s) presented, threshold is 3` |
| T2 tampered envelope (last byte flipped) | Refused: `OpenFailed: ERR-OPEN-FAILED` |
| T3 epoch burn | Burned-epoch envelope refused (`ERR-OPEN-FAILED`); epoch-2 successor still opened exactly |
| T3b PR #14 F1 regression | Pre-burn control reconstructed; post-burn **all** F1 paths refused (`epoch 1 is BURNED…`); F1 record state BURNED, share y-values zeroed; **defect not present in this tree** |
| T4 positive control (untampered log) | Auditor exit 0, `VERIFIED` |
| T4 tampered Passport log | Auditor exit 2, `FAILED` at V-1 (`log_hash mismatch at index 0`) |

**Artefacts & hashes** (`evidence/proof-c/`):

| File | Bytes | SHA-256 (prefix) |
|---|---:|---|
| `MANIFEST.sha256` | 1,722 | `ac9e84de26db7525…` |
| `envelope.bin` | 10,869 | `9153c699e4d4cf48…` |
| `envelope_successor_epoch2.bin` | 10,869 | `64fe000d497df112…` |
| `envelope_tampered.bin` | 10,869 | `e99661bceae7503c…` |
| `envelope_wired_epoch1.bin` | 10,869 | `0b4c1cf03d201540…` |
| `passport/envelope.bin` | 10,869 | `9153c699e4d4cf48…` |
| `passport/keys.json` | 47,163 | `584452f739ab7723…` |
| `passport/log.jsonl` | 55,005 | `95024c6976ed09bd…` |
| `passport/log.jsonl.lock` | 0 | `e3b0c44298fc1c14…` |
| `passport/log_tampered.jsonl` | 55,005 | `382a157798bfd36f…` |
| `passport/log_tampered.jsonl.lock` | 0 | `e3b0c44298fc1c14…` |
| `passport/registry.json` | 475 | `27d302aa9fabe49a…` |
| `proof_c.py` | 17,352 | `ca2664b612d1f749…` |
| `run_output.txt` | 9,697 | `214a0e80314d52e8…` |
| `threshold_blob.bin` | 503 | `25acd108581963b4…` |
| `wired-store/t3b.db` | 77,824 | `cb7179f6323fbfec…` |
| `wired-store/t3b.db.commit` | 2 | `06e9d52c1720fca4…` |
| `wired-store/t3b.db.lock` | 0 | `e3b0c44298fc1c14…` |
| `wired-store/t3b.log.jsonl` | 62,718 | `bbde6129f56c608b…` |
| `wired-store/t3b.log.jsonl.lock` | 0 | `e3b0c44298fc1c14…` |

**Full run output** (`run_output.txt`):

```text
liboqs-python faulthandler is disabled
SEALED object_id=4370c2ae0c5db9f8f6407f12d35777919f315ac0b2d2c70364992d115d0b16ba envelope_len=10869 epoch=1 profile=VAULT
ENVELOPE_SHA256 9153c699e4d4cf48b946379ef4230b7dd29e1ecb86c5c0c4d7b55edc20985f6f
PAYLOAD_LEN 374 PAYLOAD_SHA256 2d3b5bd551d4ec78857aaba975d225ac4f33f94584a5a84502aa6a4f070ea19e
RESULT POS_positive_control: PASS :: open_envelope returned exact payload (374 B)
T1 sub-control full-quorum (3) open: OK exact
Traceback (most recent call last):
  File "/home/hatch/workspace/nirvq-solana-paper/evidence/proof-c/proof_c.py", line 91, in run
    pt2 = svc_t.open("track25-sol-k1", blob, custodians=[0, 1])
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/src/nirvq/threshold_service.py", line 1312, in open
    raise InsufficientShares(
nirvq.threshold.InsufficientShares: 2 custodian(s) presented, threshold is 3
RESULT T1_insufficient_quorum: PASS :: refused with InsufficientShares: 2 custodian(s) presented, threshold is 3 (isinstance InsufficientShares=True)
T2 tamper: flipped last byte offset 10868; tampered_sha256=e99661bceae7503c21649742ad16c53a4c62b854ffc1cd2be0a896448debde4a
Traceback (most recent call last):
  File "/home/hatch/workspace/nirvq-solana-paper/evidence/proof-c/proof_c.py", line 110, in run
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
  File "/home/hatch/workspace/nirvq-solana-paper/evidence/proof-c/proof_c.py", line 138, in run
    pt = open_envelope(ks, env_bytes)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/src/nirvq/envelope.py", line 795, in open_envelope
    body = _open_envelope_parsed(key_service, env, expected_profile)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/src/nirvq/envelope.py", line 887, in _open_envelope_parsed
    raise OpenFailed("tag or policy check failed")
nirvq.errors.OpenFailed: ERR-OPEN-FAILED
RESULT T3_epoch_burn: PASS :: refused with OpenFailed: ERR-OPEN-FAILED; is_burned(1)=True
T3b CONTROL pre-burn reconstruct epoch1 ANCHOR/customer: ok=True (secret returned)
T3b burn_epoch(1): declared=BURNED
T3b store.is_burned(1) = True
T3b F1 EpochRecord state after burn: BURNED
T3b F1 ANCHOR/customer share y-values all zeroed: True (n=5)
T3b POST-BURN svc.reconstruct_epoch_secret epoch1 ANCHOR/customer [0,1,2]: ok=False (SealError: epoch 1 is BURNED; reconstruction refused)
T3b POST-BURN epoch_keys.reconstruct epoch1 ML-KEM/customer [0,1,2]: ok=False (EpochLifecycleError: epoch 1 is BURNED; reconstruction refused)
T3b POST-BURN epoch_keys.backup_epoch epoch1 customer: ok=False (EpochLifecycleError: epoch 1 is BURNED; backup_epoch refused)
T3b POST-BURN epoch_keys.refresh epoch1 ANCHOR/customer: ok=False (EpochLifecycleError: epoch 1 is BURNED; refresh refused)
T3b POST-BURN open predecessor envelope: ok=False (OpenFailed: ERR-OPEN-FAILED)
T3b CONTROL post-burn reconstruct epoch2 ANCHOR/customer: ok=True (secret returned)
RESULT T3b_PR14_F1_burn_regression: PASS :: pre-burn control ok=True; post-burn defects=none; F1 state=BURNED; svc.reconstruct_epoch_secret epoch1 ANCHOR/customer [0,1,2] -> SealError: epoch 1 is BURNED; reconstruction refused | epoch_keys.reconstruct epoch1 ML-KEM/customer [0,1,2] -> EpochLifecycleError: epoch 1 is BURNED; reconstruction refused | epoch_keys.backup_epoch epoch1 customer -> EpochLifecycleError: epoch 1 is BURNED; backup_epoch refused | epoch_keys.refresh epoch1 ANCHOR/customer -> EpochLifecycleError: epoch 1 is BURNED; refresh refused | open predecessor envelope -> OpenFailed: ERR-OPEN-FAILED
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
  "object_id": "4370c2ae0c5db9f8f6407f12d35777919f315ac0b2d2c70364992d115d0b16ba",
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
T4 original first log line (first 300 chars): {"index": 0, "log_hash": "e1d73fab4f02d12d3c4f643ff8737858058c4c328db09dd95ce9d4e09ac4276a8499c375b0ab461b706d57a8e4ca59bf", "payload": {"entry_hash": "b9c63ee15e1eeae8553c749d9de8d8f9d4adf16817351196694bb9353a31e7b73c15be1be84bed09e1c21ec6afbc6366", "epoch": 1, "event": "seal", "extra": [], "header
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
    "detail": "open_envelope returned exact payload (374 B)"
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
  "T3b_PR14_F1_burn_regression": {
    "failed_as_required_or_passed": true,
    "detail": "pre-burn control ok=True; post-burn defects=none; F1 state=BURNED; svc.reconstruct_epoch_secret epoch1 ANCHOR/customer [0,1,2] -> SealError: epoch 1 is BURNED; reconstruction refused | epoch_keys.reconstruct epoch1 ML-KEM/customer [0,1,2] -> EpochLifecycleError: epoch 1 is BURNED; reconstruction refused | epoch_keys.backup_epoch epoch1 customer -> EpochLifecycleError: epoch 1 is BURNED; backup_epoch refused | epoch_keys.refresh epoch1 ANCHOR/customer -> EpochLifecycleError: epoch 1 is BURNED; refresh refused | open predecessor envelope -> OpenFailed: ERR-OPEN-FAILED"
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

---

### Proof D — Measurements: overhead and latency (Track 26)

**Claim.** NVQ4/VAULT envelope overhead is a constant; seal/open/re-wrap latencies are measured with method and raw data bundled.

**Script.** `evidence/proof-d/bench_track26.py`. Method: 7 payload sizes (230 B — a Solana keypair-file-sized payload — through 1 MiB), 10 timed repetitions per operation per size after 2 warm-ups, `time.perf_counter_ns`, single-threaded, two independent runs (140 envelopes total). Raw rows: `raw_timings*.csv`; full results: `raw_results*.json`.

**Result — overhead exactly 10,495 B at every size, in both runs.** A 230 B keypair-sized payload seals to 10,725 B. Passport seal entry: 475 B JSON + a 32 B stub carried in the envelope.

**Contention caveat (mandatory).** The host was under heavy contention throughout (load average ≈10.6–11.9 on 4 vCPUs). Medians are inflated roughly twofold and are **not** the quotable figures; the uncontended minima — seal ≈17 ms, open ≈25 ms, re-wrap ≈42 ms — are consistent across both runs and with the sister programmes on the same host class, and are the figures the paper quotes (§8.4).

**Run 2 summary** (min / median ms):

| Payload (B) | Envelope (B) | Overhead (B) | Seal | Open | Re-wrap |
|---:|---:|---:|---:|---:|---:|
| 230 | 10,725 | 10,495 | 17.2 / 18.8 | 28.8 / 37.2 | 41.5 / 47.0 |
| 256 | 10,751 | 10,495 | 16.7 / 17.3 | 24.7 / 25.0 | 44.3 / 99.1 |
| 1,024 | 11,519 | 10,495 | 16.8 / 20.5 | 26.1 / 45.8 | 43.5 / 85.1 |
| 4,096 | 14,591 | 10,495 | 19.0 / 46.5 | 25.0 / 29.4 | 41.1 / 41.3 |
| 65,536 | 76,031 | 10,495 | 16.7 / 16.9 | 24.9 / 25.0 | 41.8 / 87.2 |
| 262,144 | 272,639 | 10,495 | 20.3 / 31.6 | 26.0 / 45.9 | 55.5 / 75.6 |
| 1,048,576 | 1,059,071 | 10,495 | 21.9 / 38.6 | 30.5 / 86.8 | 120.5 / 212.9 |

**Artefacts & hashes** (`evidence/proof-d/`):

| File | Bytes | SHA-256 (prefix) |
|---|---:|---|
| `bench_track26.py` | 7,172 | `64febf6b89c72fb4…` |
| `raw_results.json` | 68,544 | `b889056f9933a4db…` |
| `raw_results_run1.json` | 68,535 | `6a7fe251975942d1…` |
| `raw_results_run2.json` | 68,544 | `b889056f9933a4db…` |
| `raw_timings.csv` | 11,455 | `7c5ae33dc46cd42f…` |
| `raw_timings_run1.csv` | 11,443 | `b0e059424581eff6…` |
| `raw_timings_run2.csv` | 11,455 | `7c5ae33dc46cd42f…` |
| `run1.log` | 5,533 | `d8ff4eea6152f829…` |
| `run2.log` | 5,530 | `603e3ea6f34ac541…` |

**Full run log, run 1** (`run1.log`):

```text
liboqs-python faulthandler is disabled
230 {'payload_bytes': 230, 'label': 'solana_keypair_file_sized', 'seal': {'n': 10, 'median_ms': 26.0432, 'min_ms': 21.081, 'max_ms': 72.6781, 'mean_ms': 36.9255}, 'envelope_bytes': 10725, 'overhead_bytes': 10495, 'overhead_pct_of_payload': 4563.0435, 'open': {'n': 10, 'median_ms': 45.7018, 'min_ms': 25.522, 'max_ms': 65.95, 'mean_ms': 46.1246}, 'rewrap': {'n': 10, 'median_ms': 43.5867, 'min_ms': 41.3448, 'max_ms': 55.705, 'mean_ms': 45.0855}, 'successor_envelope_bytes': 10725, 'passport_stub_bytes_in_envelope': 32, 'passport_seal_entry_json_bytes': 475, 'passport_seal_entry_json_bytes_all': [475, 475, 475, 475, 475, 475, 475, 475, 475, 475]}
256 {'payload_bytes': 256, 'label': '', 'seal': {'n': 10, 'median_ms': 23.6058, 'min_ms': 17.8901, 'max_ms': 48.3869, 'mean_ms': 30.0304}, 'envelope_bytes': 10751, 'overhead_bytes': 10495, 'overhead_pct_of_payload': 4099.6094, 'open': {'n': 10, 'median_ms': 31.5921, 'min_ms': 25.612, 'max_ms': 56.0878, 'mean_ms': 36.9057}, 'rewrap': {'n': 10, 'median_ms': 47.6909, 'min_ms': 42.711, 'max_ms': 71.403, 'mean_ms': 53.0155}, 'successor_envelope_bytes': 10751, 'passport_stub_bytes_in_envelope': 32, 'passport_seal_entry_json_bytes': 475, 'passport_seal_entry_json_bytes_all': [475, 475, 475, 475, 475, 475, 475, 475, 475, 475]}
1024 {'payload_bytes': 1024, 'label': '', 'seal': {'n': 10, 'median_ms': 26.2072, 'min_ms': 16.8709, 'max_ms': 35.4783, 'mean_ms': 24.9536}, 'envelope_bytes': 11519, 'overhead_bytes': 10495, 'overhead_pct_of_payload': 1024.9023, 'open': {'n': 10, 'median_ms': 24.8878, 'min_ms': 24.6554, 'max_ms': 29.9163, 'mean_ms': 26.1101}, 'rewrap': {'n': 10, 'median_ms': 86.1574, 'min_ms': 46.9617, 'max_ms': 142.0933, 'mean_ms': 87.0548}, 'successor_envelope_bytes': 11519, 'passport_stub_bytes_in_envelope': 32, 'passport_seal_entry_json_bytes': 475, 'passport_seal_entry_json_bytes_all': [475, 475, 475, 475, 475, 475, 475, 475, 475, 475]}
4096 {'payload_bytes': 4096, 'label': '', 'seal': {'n': 10, 'median_ms': 23.0148, 'min_ms': 18.227, 'max_ms': 161.9127, 'mean_ms': 43.7138}, 'envelope_bytes': 14591, 'overhead_bytes': 10495, 'overhead_pct_of_payload': 256.2256, 'open': {'n': 10, 'median_ms': 45.2553, 'min_ms': 28.117, 'max_ms': 229.8686, 'mean_ms': 67.2404}, 'rewrap': {'n': 10, 'median_ms': 113.7918, 'min_ms': 45.7388, 'max_ms': 177.2011, 'mean_ms': 115.6516}, 'successor_envelope_bytes': 14591, 'passport_stub_bytes_in_envelope': 32, 'passport_seal_entry_json_bytes': 475, 'passport_seal_entry_json_bytes_all': [475, 475, 475, 475, 475, 475, 475, 475, 475, 475]}
65536 {'payload_bytes': 65536, 'label': '', 'seal': {'n': 10, 'median_ms': 72.3922, 'min_ms': 19.5741, 'max_ms': 91.2724, 'mean_ms': 57.7266}, 'envelope_bytes': 76031, 'overhead_bytes': 10495, 'overhead_pct_of_payload': 16.0141, 'open': {'n': 10, 'median_ms': 43.4547, 'min_ms': 25.1483, 'max_ms': 77.7175, 'mean_ms': 48.5311}, 'rewrap': {'n': 10, 'median_ms': 81.8811, 'min_ms': 41.7535, 'max_ms': 113.086, 'mean_ms': 78.9404}, 'successor_envelope_bytes': 76031, 'passport_stub_bytes_in_envelope': 32, 'passport_seal_entry_json_bytes': 475, 'passport_seal_entry_json_bytes_all': [475, 475, 475, 475, 475, 475, 475, 475, 475, 475]}
262144 {'payload_bytes': 262144, 'label': '', 'seal': {'n': 10, 'median_ms': 19.5694, 'min_ms': 17.6204, 'max_ms': 55.8142, 'mean_ms': 23.9341}, 'envelope_bytes': 272639, 'overhead_bytes': 10495, 'overhead_pct_of_payload': 4.0035, 'open': {'n': 10, 'median_ms': 27.3573, 'min_ms': 26.0252, 'max_ms': 41.7644, 'mean_ms': 28.7178}, 'rewrap': {'n': 10, 'median_ms': 87.892, 'min_ms': 42.6259, 'max_ms': 102.5948, 'mean_ms': 74.2787}, 'successor_envelope_bytes': 272639, 'passport_stub_bytes_in_envelope': 32, 'passport_seal_entry_json_bytes': 475, 'passport_seal_entry_json_bytes_all': [475, 475, 475, 475, 475, 475, 475, 475, 475, 475]}
1048576 {'payload_bytes': 1048576, 'label': '', 'seal': {'n': 10, 'median_ms': 26.2785, 'min_ms': 22.7168, 'max_ms': 64.5593, 'mean_ms': 40.1749}, 'envelope_bytes': 1059071, 'overhead_bytes': 10495, 'overhead_pct_of_payload': 1.0009, 'open': {'n': 10, 'median_ms': 65.9974, 'min_ms': 28.9992, 'max_ms': 106.9724, 'mean_ms': 60.0602}, 'rewrap': {'n': 10, 'median_ms': 100.0207, 'min_ms': 56.5772, 'max_ms': 286.7479, 'mean_ms': 115.6452}, 'successor_envelope_bytes': 1059071, 'passport_stub_bytes_in_envelope': 32, 'passport_seal_entry_json_bytes': 475, 'passport_seal_entry_json_bytes_all': [475, 475, 475, 475, 475, 475, 475, 475, 475, 475]}
ENV {'started_utc': '2026-12-08T02:46:21.653565+00:00', 'cpu_model': 'AMD EPYC 9D25 126-Core Processor', 'nproc': 4, 'python_version': '3.12.3', 'python_full': '3.12.3 (main, Aug 31 2026, 10:18:26) [GCC 13.3.0]', 'platform': 'Linux-7.0.0-44-generic-x86_64-with-glibc2.39', 'liboqs_version': '0.16.0', 'cryptography_version': '51.0.1', 'backend': 'RealKemBackend (liboqs, ML-KEM-768 + HQC-3/HQC-192)', 'profile': 'VAULT', 'reps_per_cell': 10, 'warmup_per_cell': 2, 'timer': 'time.perf_counter_ns', 'single_threaded': True, 'process_state': 'warm (2 unrecorded warm-up iterations per operation per size before timing)', 'loadavg_at_start': '11.09 4.67 1.90 12/640 4287', 'sizes_bytes': [230, 256, 1024, 4096, 65536, 262144, 1048576], 'size_labels': {'230': 'solana_keypair_file_sized'}, 'finished_utc': '2026-12-08T02:46:44.387865+00:00', 'loadavg_at_end': '11.90 5.36 2.20 9/581 4530'}
WROTE /home/hatch/workspace/nirvq-solana-paper/evidence/proof-d/raw_timings.csv /home/hatch/workspace/nirvq-solana-paper/evidence/proof-d/raw_results.json
```

**Full run log, run 2** (`run2.log`):

```text
liboqs-python faulthandler is disabled
230 {'payload_bytes': 230, 'label': 'solana_keypair_file_sized', 'seal': {'n': 10, 'median_ms': 18.847, 'min_ms': 17.1675, 'max_ms': 31.239, 'mean_ms': 21.2165}, 'envelope_bytes': 10725, 'overhead_bytes': 10495, 'overhead_pct_of_payload': 4563.0435, 'open': {'n': 10, 'median_ms': 37.2197, 'min_ms': 28.7894, 'max_ms': 108.0191, 'mean_ms': 51.2392}, 'rewrap': {'n': 10, 'median_ms': 47.0074, 'min_ms': 41.4669, 'max_ms': 50.0178, 'mean_ms': 46.0968}, 'successor_envelope_bytes': 10725, 'passport_stub_bytes_in_envelope': 32, 'passport_seal_entry_json_bytes': 475, 'passport_seal_entry_json_bytes_all': [475, 475, 475, 475, 475, 475, 475, 475, 475, 475]}
256 {'payload_bytes': 256, 'label': '', 'seal': {'n': 10, 'median_ms': 17.3425, 'min_ms': 16.7103, 'max_ms': 22.2644, 'mean_ms': 18.2156}, 'envelope_bytes': 10751, 'overhead_bytes': 10495, 'overhead_pct_of_payload': 4099.6094, 'open': {'n': 10, 'median_ms': 25.008, 'min_ms': 24.6675, 'max_ms': 25.7682, 'mean_ms': 25.126}, 'rewrap': {'n': 10, 'median_ms': 99.1373, 'min_ms': 44.3213, 'max_ms': 108.9472, 'mean_ms': 89.2033}, 'successor_envelope_bytes': 10751, 'passport_stub_bytes_in_envelope': 32, 'passport_seal_entry_json_bytes': 475, 'passport_seal_entry_json_bytes_all': [475, 475, 475, 475, 475, 475, 475, 475, 475, 475]}
1024 {'payload_bytes': 1024, 'label': '', 'seal': {'n': 10, 'median_ms': 20.5233, 'min_ms': 16.7745, 'max_ms': 65.1307, 'mean_ms': 30.9697}, 'envelope_bytes': 11519, 'overhead_bytes': 10495, 'overhead_pct_of_payload': 1024.9023, 'open': {'n': 10, 'median_ms': 45.7774, 'min_ms': 26.0716, 'max_ms': 77.2396, 'mean_ms': 48.2511}, 'rewrap': {'n': 10, 'median_ms': 85.1135, 'min_ms': 43.517, 'max_ms': 268.454, 'mean_ms': 98.4284}, 'successor_envelope_bytes': 11519, 'passport_stub_bytes_in_envelope': 32, 'passport_seal_entry_json_bytes': 475, 'passport_seal_entry_json_bytes_all': [475, 475, 475, 475, 475, 475, 475, 475, 475, 475]}
4096 {'payload_bytes': 4096, 'label': '', 'seal': {'n': 10, 'median_ms': 46.4524, 'min_ms': 18.9882, 'max_ms': 97.8664, 'mean_ms': 51.0004}, 'envelope_bytes': 14591, 'overhead_bytes': 10495, 'overhead_pct_of_payload': 256.2256, 'open': {'n': 10, 'median_ms': 29.3969, 'min_ms': 25.0074, 'max_ms': 63.4717, 'mean_ms': 37.64}, 'rewrap': {'n': 10, 'median_ms': 41.3193, 'min_ms': 41.1182, 'max_ms': 47.1878, 'mean_ms': 41.8934}, 'successor_envelope_bytes': 14591, 'passport_stub_bytes_in_envelope': 32, 'passport_seal_entry_json_bytes': 475, 'passport_seal_entry_json_bytes_all': [475, 475, 475, 475, 475, 475, 475, 475, 475, 475]}
65536 {'payload_bytes': 65536, 'label': '', 'seal': {'n': 10, 'median_ms': 16.8769, 'min_ms': 16.6952, 'max_ms': 17.2565, 'mean_ms': 16.907}, 'envelope_bytes': 76031, 'overhead_bytes': 10495, 'overhead_pct_of_payload': 16.0141, 'open': {'n': 10, 'median_ms': 25.0463, 'min_ms': 24.9181, 'max_ms': 25.7726, 'mean_ms': 25.1678}, 'rewrap': {'n': 10, 'median_ms': 87.1509, 'min_ms': 41.783, 'max_ms': 113.5371, 'mean_ms': 77.6622}, 'successor_envelope_bytes': 76031, 'passport_stub_bytes_in_envelope': 32, 'passport_seal_entry_json_bytes': 475, 'passport_seal_entry_json_bytes_all': [475, 475, 475, 475, 475, 475, 475, 475, 475, 475]}
262144 {'payload_bytes': 262144, 'label': '', 'seal': {'n': 10, 'median_ms': 31.6481, 'min_ms': 20.2838, 'max_ms': 80.2726, 'mean_ms': 39.802}, 'envelope_bytes': 272639, 'overhead_bytes': 10495, 'overhead_pct_of_payload': 4.0035, 'open': {'n': 10, 'median_ms': 45.8526, 'min_ms': 26.0477, 'max_ms': 85.5538, 'mean_ms': 49.97}, 'rewrap': {'n': 10, 'median_ms': 75.6391, 'min_ms': 55.4579, 'max_ms': 196.8394, 'mean_ms': 92.8684}, 'successor_envelope_bytes': 272639, 'passport_stub_bytes_in_envelope': 32, 'passport_seal_entry_json_bytes': 475, 'passport_seal_entry_json_bytes_all': [475, 475, 475, 475, 475, 475, 475, 475, 475, 475]}
1048576 {'payload_bytes': 1048576, 'label': '', 'seal': {'n': 10, 'median_ms': 38.5746, 'min_ms': 21.8899, 'max_ms': 84.3949, 'mean_ms': 46.5202}, 'envelope_bytes': 1059071, 'overhead_bytes': 10495, 'overhead_pct_of_payload': 1.0009, 'open': {'n': 10, 'median_ms': 86.7824, 'min_ms': 30.4967, 'max_ms': 109.8381, 'mean_ms': 78.9506}, 'rewrap': {'n': 10, 'median_ms': 212.9272, 'min_ms': 120.5431, 'max_ms': 357.8089, 'mean_ms': 219.7546}, 'successor_envelope_bytes': 1059071, 'passport_stub_bytes_in_envelope': 32, 'passport_seal_entry_json_bytes': 475, 'passport_seal_entry_json_bytes_all': [475, 475, 475, 475, 475, 475, 475, 475, 475, 475]}
ENV {'started_utc': '2026-12-08T02:47:09.075148+00:00', 'cpu_model': 'AMD EPYC 9D25 126-Core Processor', 'nproc': 4, 'python_version': '3.12.3', 'python_full': '3.12.3 (main, Aug 31 2026, 10:18:26) [GCC 13.3.0]', 'platform': 'Linux-7.0.0-44-generic-x86_64-with-glibc2.39', 'liboqs_version': '0.16.0', 'cryptography_version': '51.0.1', 'backend': 'RealKemBackend (liboqs, ML-KEM-768 + HQC-3/HQC-192)', 'profile': 'VAULT', 'reps_per_cell': 10, 'warmup_per_cell': 2, 'timer': 'time.perf_counter_ns', 'single_threaded': True, 'process_state': 'warm (2 unrecorded warm-up iterations per operation per size before timing)', 'loadavg_at_start': '10.61 5.60 2.37 3/574 4932', 'sizes_bytes': [230, 256, 1024, 4096, 65536, 262144, 1048576], 'size_labels': {'230': 'solana_keypair_file_sized'}, 'finished_utc': '2026-12-08T02:47:31.785698+00:00', 'loadavg_at_end': '11.53 6.14 2.62 15/588 5277'}
WROTE /home/hatch/workspace/nirvq-solana-paper/evidence/proof-d/raw_timings.csv /home/hatch/workspace/nirvq-solana-paper/evidence/proof-d/raw_results.json
```

---

### Proof E — Solana anchoring demonstration (Track 27)

**Chain status achieved: EXECUTED — broadcast on Solana devnet and recorded at `finalized` commitment.** A legacy transaction carrying a single SPL Memo instruction whose data is the root below landed on the public devnet cluster and was read back at `finalized` commitment with no error. The full RPC record is bundled as `evidence/proof-e/devnet/devnet_anchor_result.json` and its summary is reproduced below.

**Claim.** The §6 anchoring construction — a legacy transaction with a single SPL Memo instruction whose data is a 32-byte root as 64 UTF-8 hex characters, the anchoring key passed as signer — can be built and signed for devnet, broadcast, and read back at `finalized` commitment. **All four steps were executed.**

**Root.** SHA-256 of a synthetic test artefact manifest (`test_artefact_manifest.json`), a stand-in for a Passport chain head — **not** a NIRVQ system output: `85c75d290c6222e685d40a70a6b4bbbc16bf96cee409a593512a6bb5133809f4` (independently recomputed from the saved manifest bytes, identical).

**Scripts.** `evidence/proof-e/proof_e_anchor.py` (devnet attempt), `proof_e_signed_tx.py` (signed-transaction fallback), `proof_e_local.py` + `fund_payer_local.py` (local-validator attempt). The executed broadcast's RPC record: `evidence/proof-e/devnet/devnet_anchor_result.json`.

**What happened — the executed devnet broadcast.**

- **Transaction signature:** `4kwhHob5AshLfA54dvR7SkFqxh26FLaNrYhbxN5StGYshnbtAfhrq8m8aivRCGFrTr7YCSpMFc1qzhB4eNZ8Dps7`
- **Cluster:** Solana **devnet** (public test network)
- **Slot:** 530,683,591 — recorded at `finalized` commitment
- **Block time:** 1,796,699,566 (2026-12-08T03:12:46Z)
- **Fee:** 5,000 lamports, paid from the payer's balance (10,000,000,000 → 9,999,995,000 lamports in the bundled RPC record)
- **Payer / anchoring address:** `9mjcWyCnpYyJV3vGq8tLG2MX2sHFiRutYzgKJ97Sx2uu`
- **Memo data:** the 64-character lowercase hex root `85c75d290c6222e685d40a70a6b4bbbc16bf96cee409a593512a6bb5133809f4` — the on-chain instruction data in the bundled RPC record decodes to exactly this string, and the Memo program's log line quotes it verbatim
- **Explorer:** [Solana Explorer — devnet transaction `4kwhHob5AshLfA54dvR7SkFqxh26FLaNrYhbxN5StGYshnbtAfhrq8m8aivRCGFrTr7YCSpMFc1qzhB4eNZ8Dps7`](https://explorer.solana.com/tx/4kwhHob5AshLfA54dvR7SkFqxh26FLaNrYhbxN5StGYshnbtAfhrq8m8aivRCGFrTr7YCSpMFc1qzhB4eNZ8Dps7?cluster=devnet)

Verification performed on the bundled RPC record before this annex was updated: the instruction's base58 data decodes to exactly the 64-character hex root above; the Memo program log line reads `Memo (len 64): "85c75d290c6222e685d40a70a6b4bbbc16bf96cee409a593512a6bb5133809f4"`; the transaction status is `Ok` with `err: null` at `finalized` commitment; the fee recorded in the transaction metadata is 5,000 lamports, deducted from the payer's balance.

Provenance, kept honest: the programme's first attempt could not broadcast (the devnet RPC faucet was closed and the local-validator fallbacks failed); the founder then funded the anchoring address and the anchor was broadcast and finalised.

This is **devnet** — Solana's test network, whose SOL is valueless. The anchoring mechanism is therefore demonstrated end-to-end on a public network; **mainnet anchoring was not performed** and no mainnet claim is made.

**What happened — the first attempt (history, superseded).** `getHealth` was ok throughout (cluster solana-core 4.5.0-rc.1). `requestAirdrop` returned HTTP 410, "The RPC faucet is closed on this cluster", on devnet **and** testnet (verbatim below); four further programmatic funding routes failed with recorded errors (publicnode 404 on `requestAirdrop`; dRPC "chain is not available on free plan"; ankr API-key required; Alchemy demo endpoint HTTP 429); the web faucet requires interactive authenticated use, not programmatically accessible here. The first attempt therefore delivered a signed-transaction fallback instead: built against live devnet blockhash `GCeMSKF8UWBNijkyXcmYLSkw7H1hEHdSfTRjB3wBen12` (lastValidBlockHeight 517725576 at build, 2026-12-08T03:04:23Z), signed by the throwaway payer `AvmMebfrmyMZfPAdvQ1wJRJkbJkknxGRGBWPjSbSdH28` (TEST ONLY; the keypair is bundled deliberately for reproducibility and must never be reused for anything real), signature `35HKbeUS79MGKmwpvkCHo5ndJPZrdsFUsbHnK2LvCsddxhooiAM6qoVUrjsH6LyzVUTwXGk6rjryzxxWmkaCNpEi`, base64 in `signed_transaction_base64.txt`, verified locally on the deserialised transaction (`Signature.verify` over the message bytes = true; `verify_with_results()` = `[True]`; `Transaction.verify()` completed without exception). That transaction was never broadcast; the executed anchor above is a separate transaction, from the founder-funded address, carrying the identical root and Memo convention. The first attempt's `status.json` and `signed_tx_console.txt` are retained in the bundle as the historical record of that stage and are superseded by the devnet result record below.

**What happened — local validator (attempted, failed, not an execution).** Agave 4.4.2 `solana-test-validator` panics at startup in this sandbox (`assertion failed: io_uring_supported()`; excerpt in `local_validator_v4_panic_EXCERPT.md`). Agave 3.0.14 (official release tarball) ran: the genuine Memo program ELF was dumped read-only from devnet (74 KB, SHA-256 `f520eaf096361abbb9639ea4dc3e5388a87b9330e121f476607b87c46ef67954`) and loaded with `--bpf-program`; `getHealth` ok; the Memo account read back `executable: true` under the upgradeable loader; slots were produced and finalised. But the RPC faucet failed every airdrop with `request_airdrop_transaction failed: TransactionDataTooLarge(30061)`, a signed SystemProgram transfer from the genesis faucet account was accepted by `sendTransaction` yet never landed (`getSignatureStatuses` stayed null), and a `solana` CLI transfer timed out after 60 s. With no transaction able to land, the local route was abandoned rather than forced. All local logs are bundled, labelled as a failed attempt.

**Devnet result record — summary** (`evidence/proof-e/devnet/devnet_anchor_result.json`; the full RPC response, including the complete transaction and metadata, is in the bundled file):

```json
{
  "address": "9mjcWyCnpYyJV3vGq8tLG2MX2sHFiRutYzgKJ97Sx2uu",
  "memo_hex_root": "85c75d290c6222e685d40a70a6b4bbbc16bf96cee409a593512a6bb5133809f4",
  "signature": "4kwhHob5AshLfA54dvR7SkFqxh26FLaNrYhbxN5StGYshnbtAfhrq8m8aivRCGFrTr7YCSpMFc1qzhB4eNZ8Dps7",
  "slot": 530683591,
  "blockTime": 1796699566,
  "finalized": true,
  "fee_lamports": 5000,
  "explorer": "https://explorer.solana.com/tx/4kwhHob5AshLfA54dvR7SkFqxh26FLaNrYhbxN5StGYshnbtAfhrq8m8aivRCGFrTr7YCSpMFc1qzhB4eNZ8Dps7?cluster=devnet"
}
```

**Faucet evidence** (`faucet_410_evidence.txt`):

```text
# requestAirdrop against public clusters - verbatim responses captured 2026-12-08T02:52:15Z UTC
== POST https://api.devnet.solana.com  method=requestAirdrop params=["AvmMebfrmyMZfPAdvQ1wJRJkbJkknxGRGBWPjSbSdH28",1000000000]
 {"jsonrpc":"2.0","error":{"code": 410,"message":"The RPC faucet is closed on this cluster. Request test SOL at https://faucet.solana.com"}, "id": 1 } 

HTTP_STATUS:410
== POST https://api.testnet.solana.com  method=requestAirdrop params=["AvmMebfrmyMZfPAdvQ1wJRJkbJkknxGRGBWPjSbSdH28",1000000000]
 {"jsonrpc":"2.0","error":{"code": 410,"message":"The RPC faucet is closed on this cluster. Request test SOL at https://faucet.solana.com"}, "id": 1 } 

HTTP_STATUS:410
```

**Artefacts & hashes** (`evidence/proof-e/`):

| File | Bytes | SHA-256 (prefix) |
|---|---:|---|
| `devnet/devnet_anchor_result.json` | 2,271 | `ef0292a46e648baf…` |
| `faucet_410_evidence.txt` | 693 | `776302680685bfa5…` |
| `fund_payer_local.py` | 2,599 | `c1d937b4ca8cd4b4…` |
| `local_funding_console.txt` | 1,410 | `a6d7031cdd6860a2…` |
| `local_funding_transfer.json` | 610 | `6b2b17f648901ade…` |
| `local_memo_program_account.json` | 400 | `33ae7f785b02f14f…` |
| `local_rpc_getHealth.json` | 51 | `1e6856328c00fa9e…` |
| `local_rpc_getVersion.json` | 111 | `52d6854bece0becb…` |
| `local_rpc_requestAirdrop.json` | 103 | `6f35f6a51ca5160b…` |
| `local_validator.log` | 201,324 | `5e8066e5ab257162…` |
| `local_validator_v3_excerpt.log` | 5,064 | `c19f8645ffc7607e…` |
| `local_validator_v4_panic_EXCERPT.md` | 1,462 | `ee4116d16e599a54…` |
| `payer_keypair_TEST_ONLY.json` | 734 | `4182b2570e7d0540…` |
| `proof_e_anchor.py` | 9,110 | `acb127012873e411…` |
| `proof_e_local.py` | 5,775 | `1d0263cd199aee90…` |
| `proof_e_signed_tx.py` | 4,289 | `da65eeb1df3fd8e6…` |
| `rpc_getHealth.json` | 51 | `1e6856328c00fa9e…` |
| `rpc_getLatestBlockhash_for_signed_tx.json` | 262 | `035e148c13219467…` |
| `run.log` | 1,778 | `795dc750c2a645be…` |
| `run_console.txt` | 1,778 | `795dc750c2a645be…` |
| `run_local_console.txt` | 897 | `1f460acc7713b08b…` |
| `signed_transaction_base64.txt` | 313 | `ce806b51d588d8cd…` |
| `signed_tx_console.txt` | 1,423 | `09cbea9492ff3909…` |
| `status.json` | 1,360 | `94775c27821f8fb8…` |
| `test_artefact_manifest.json` | 449 | `85c75d290c6222e6…` |
