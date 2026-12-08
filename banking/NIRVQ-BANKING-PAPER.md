# Sealing the Bank Archive: Post-Quantum Protection for Banking's Long-Lived Records

## The banking system's quantum exposure, the retained-archive problem, and a demonstrated — not asserted — response

**Author:** NIRVQ Team
**Status:** December 2026. The system described is a **pre-production
reference implementation**. An independent security review package has been
prepared, but it has **never been sent and no firm has been engaged**. The
vendor is pre-revenue, with no customers and no letters of intent. Nothing
in this paper should be read as a production-readiness claim, and for a
regulated institution the headline limitation is stated now, not buried:
**the system's PKCS#11 / HSM integration seam is untested against any
hardware**, and its custody is separated processes on a single machine.
**Evidence:** The bundled demonstrations (Proofs A–E) are backed by the
accompanying Proof Annex (`PROOF-ANNEX.md`, reproduced as Appendix A) and
evidence bundle (`evidence/`), whose artefacts are SHA-256-manifested so a
reader can check them — by hash recomputation, log consistency and
measurement recomputation — **without access to the NIRVQ source
repository, which is private**. Other results cited in the paper — the
test-suite result and the Gate verifications — are asserted from internal
records and have **no artefacts in this bundle**; they are labelled
*asserted — not independently checkable* where they appear. External
figures are cited and marked [estimate] where they are estimates, and
expert timeline figures are labelled elicitations, never predictions.

**© kaveyjoe**

## Status & Limits (index)

Recurring caveats are stated once here and cross-referred to, not repeated:
(1) NIRVQ is pre-production, with no deployed users or archives; the
independent review package was prepared but never sent, and no firm is
engaged. (2) The production-gates work is merged into the system's main
branch (Gates A/B/C as PRs #11/#12/#13; the F1 burn-state fix as PR #14,
re-proved in this paper's Proof C), but custody remains single-machine,
the custodians are the project's own simulated operators rather than
independent organisations, Gate B's wired-CLI port is still pending, and
the DD25-CC2 seal/burn race test still hangs and is deselected in the
green suite run (§§4.6, 9.3). (3) The combiner claim is a plausible
conjecture, specified but not demonstrated, with no formal proof and no
independent review (§4.1). (4) This paper's own anchors are two
OpenTimestamps stamps, both **confirmed in Bitcoin block
[979233](https://mempool.space/block/979233)**; the confirmation is
established by decoding the upgraded proofs and cross-checking the
block against a public explorer, this machine having no local Bitcoin
node. The block-979115 anchor cited as precedent belongs to an
earlier, different evidence manifest and is likewise established by
decoding its proof, not by a node-backed verification (§§6, 8, A.5). (5) Burn and re-wrap are not
retroactive against copies or harvested material made beforehand (§§4.4,
9.3). (6) The PKCS#11 seam is configuration-only and untested against
hardware or SoftHSM; the file key store is cleartext at rest (§§4.6, 9.3).

---

## Abstract

Banking has two distinct quantum problems, and they are routinely
conflated. The first is **live systems**: TLS sessions, interbank
messaging, IPsec links and code-signing, where RSA and elliptic-curve
cryptography authenticate and establish keys today. That problem is real,
regulators and central banks are already working on it, and it is not this
paper's subject. The second is **retained archives**: the KYC dossiers,
core-banking backups, loan files, trade records, key-ceremony records and
key-component archives that banking law requires institutions to keep for
years to decades. Where the confidentiality of those archives traces —
through key transport, wrapping, or recorded channels — to RSA or
elliptic-curve key establishment, an adversary who captures the ciphertext
and the asymmetric artefacts today can decrypt after a
cryptographically relevant quantum computer (CRQC) exists:
harvest now, decrypt later. Retention law sets the shelf life; Mosca's
inequality does the arithmetic; for the long-retention classes the
arithmetic already fails (§§2–3).

This paper describes NIRVQ, a post-quantum archive-sealing system, as a
candidate response for that second problem — and it is equally specific
about what NIRVQ is not. It is not a transaction system: live HSM
operations, hot signing and payment processing are explicitly out of scope
(§5). It adds **no confidentiality** to a correctly built AES-256 archive
whose keys never touched a public-key scheme; we concede that in the body
of the paper, at the point where the threat is introduced (§2.2). Its
custody is single-machine and its HSM seam is untested (§§4.6, 9.3).

What the paper offers instead of assertion is demonstration. A synthetic
key-ceremony record and a synthetic KYC-style archive are sealed, opened
byte-identically, and verified by a third party without the operator
present (Proof A). Migration to a new epoch is executed with the
decryption path disabled, proving the payload is never decrypted during
re-wrap (Proof B). Every failure case that must fail — insufficient
quorum, tampered envelope, post-burn open, tampered provenance log, and
post-burn reconstruction of key material — is executed and refuses
(Proof C). Performance and overhead are measured, not estimated, on a
contended machine and reported as upper bounds (Proof D). And the
paper's evidence root is timestamped through OpenTimestamps and
**confirmed in Bitcoin block
[979233](https://mempool.space/block/979233)** (Proof E). The one defect this programme's proofs previously found in
the system — burn state not propagating to the threshold epoch record —
was fixed, merged, and is re-proved closed in Proof C.

The paper's centre of gravity for a banking reader is §6: the Ciphertext
Passport — a per-object, hash-chained provenance record — evaluated as
**regulatory evidence**: what a supervisor can verify from the artefact
alone, what it cannot prove, and an anchoring posture (institution log,
dual qualified timestamps, optional witnessed checkpoints) that a
conservative institution could actually sign. A 90-day, test-archives-only
pilot design with numbered entry, success and kill criteria (§7) is the
strongest engagement this paper proposes. Production use by a regulated
institution is not proposed, and §9 explains, in the sceptic's own terms,
why it should not be.

## 1. Introduction

### 1.1 Two problems, one adjective

"Quantum risk" in banking covers two exposures with different clocks,
different owners, and different remedies. The **live-system exposure** —
the cryptography that authenticates sessions and signs transactions —
fails in the future, at the moment a CRQC exists, and is addressed by
migrating protocols to post-quantum algorithms: hybrid key exchange in
TLS and IPsec, post-quantum signatures in payment infrastructures. That
migration is under way: NIST has standardised ML-KEM, ML-DSA and SLH-DSA
(FIPS 203/204/205, August 2024); the BIS Innovation Hub's Project Leap
has run post-quantum cryptography over interbank payment messages in a
test environment (§10); regulators from the G7 Cyber Expert Group to the
Monetary Authority of Singapore have published migration timelines and
advisories (§2.3).

The **archive exposure** fails retrospectively. It concerns data whose
confidentiality must outlive the cryptography that currently protects it.
Its clock is not the CRQC's arrival but the retention schedule: a KYC
file kept five years after a thirty-year customer relationship ends, a
mortgage servicing record kept until a year after discharge, a swap
record kept for the life of the swap plus five years (§2.3). For these
classes, the question is not whether the institution will migrate its
live systems in time. It is whether ciphertext that exists **today** —
in backups, in vendor archives, in recorded traffic — remains secret for
as long as the law and the data's sensitivity require.

### 1.2 What this paper does

The paper (i) maps where RSA/ECC actually sit in banking, layer by layer,
separating what is quantum-exposed from what is not (§2); (ii) applies
Mosca's inequality to the retention classes with sourced shelf lives and
sourced migration durations (§§2–3); (iii) describes the NIRVQ
construction exactly as verified in the reference build, with its
central claim stated at one graded strength (§4); (iv) maps banking data
classes to its tiers, including the classes it refuses (§5); (v)
evaluates its provenance mechanism as regulatory evidence and designs an
anchoring posture for regulated institutions (§6); (vi) specifies a
bounded pilot (§7); and (vii) reports executed demonstrations with their
full outputs (Appendix A). Section 9 prints the case against the paper's
own premise, the concessions the evidence forces, and the conditions
under which the premise survives.

### 1.3 What this paper does not claim

NIRVQ does not make bank transactions quantum-resistant, does not replace
HSMs, and does not improve on AES-256 where AES-256 was correctly used
(§2.2). The combiner at its centre is a plausible conjecture, not a
theorem (§4.1). The system's custody, persistence and HSM-integration
state is that of a reference implementation (§4.6). No supervisor has
accepted, reviewed or endorsed anything in this paper; the pilot in §7 is
a design, and a pilot is not an endorsement (§7). Where a number in this
paper comes from the project's internal records rather than the bundled
evidence, it is labelled *asserted — not independently checkable*.

## 2. The two quantum problems for banking

### 2.1 Live systems: where RSA and ECC actually sit

Precision about layers is the difference between a migration programme
and a panic. The programme's mapping (Track 01–03 reports) separates
banking's cryptography into what a CRQC breaks, and what it does not.

**Exposed — key establishment and signatures.** TLS for retail and
corporate e-banking and open banking: TLS 1.3 removed static RSA key
transport and mandates ephemeral (EC)DHE — but forward secrecy is a
*classical* property. The ephemeral shares are recorded with the session,
and Shor's algorithm recovers the discrete logarithms from them, so a
recorded TLS 1.3 session is retrospectively decryptable until hybrid
post-quantum key exchange (now standardised for TLS; RFC 10024 profiles
X25519MLKEM768) is actually deployed. Certificates (RSA-PSS/ECDSA) are a
live-only forgery risk. SWIFT: SWIFT's own developer documentation
states its API JWTs are always RS256, signed via HSM or channel
certificate; the LAU mechanism is HMAC-SHA-256 and is not Shor-exposed;
and RMA is an authorisation relationship, not cryptography — a
distinction much commentary gets wrong. IPsec/IKEv2 between data centres
is the cleanest retrospective case: (EC)DH in IKE_SA_INIT protects
replication and backup traffic whose recordings are exactly the archive
problem in transit (hybrid key exchange is specified in RFC 9370).
Code-signing is live-only forgery with a decade-class tail: firmware and
boot chains on ATMs, POS terminals and HSMs that cannot be re-rooted, and
classical RFC 3161 timestamps cannot retrospectively rescue a classical
signature whose chain has fallen.

**Exposed — the card estate's offline layer.** EMV offline data
authentication (SDA/DDA/CDA) is RSA signature-with-recovery under a
scheme-CA → issuer → card hierarchy; EMV Book 2 caps moduli at 248 bytes
(1,984 bits) — not the RSA-2048/4096 of popular accounts. A CRQC enables
*forgery* (factoring an issuer or CA key is systemic), but EMVCo's own
analysis is explicit that harvest-now-decrypt-later does not apply to
chip transactions, and its published position puts the threat "not until
at least 2040", with monitoring since 2016, a crypto-agility principle,
and **no post-quantum algorithm selected and no PQ specification
published**. The newer Kernel 8 / Book C-8 migration to ECC card
authentication is, against a CRQC, no progress at all: ECC is as
Shor-broken as RSA.

**Not exposed — the symmetric core.** Online EMV cryptograms (ARQC/ARPC)
are TDES/AES. DUKPT (ANSI X9.24-3) is a symmetric derivation tree whose
base key exists only inside HSMs. Online PIN blocks (ISO 9564) and HSM
PIN verification are symmetric end to end. Payment HSM estates
(payShield-class) run symmetric key hierarchies under ANSI X9.24 /
ISO 11568 discipline. Mainstream database TDE is likewise mostly
symmetric — Oracle TDE's master key is AES-256 with no RSA in that layer;
the genuine exception is configurations such as SQL Server EKM with an
asymmetric protector, where factoring the protector unwraps everything
beneath it. And inside HSM estates the asymmetric exposure concentrates
at the **edges**: TR-34 RSA key exchange between institutions, RSA-wrapped
key transport, and pre-PQC HSM cloning/backup channels. (TR-31 key blocks
themselves are symmetric — a correction this programme verified against
the standard; the RSA wrapping belongs to TR-34.)

The pattern matters for everything that follows: banking's *core* is
largely symmetric and comparatively quantum-tough. Its *edges* —
transport, wrapping, exchange, recording — are where public-key
cryptography touches data that must stay secret for decades.

### 2.2 The archive problem — and the concession

Harvest-now-decrypt-later requires a pair: the ciphertext, and the
asymmetric artefact that protects its keys — an RSA-transported session
or archive key, recorded (EC)DH shares, or a DEK/KEK wrapped under RSA or
ECC. Where both halves exist today, confidentiality has an expiry date
set by the CRQC's arrival, regardless of when the institution migrates
its live systems. Recorded interbank traffic is the purest case (it
self-contains both halves); archived S/MIME is another (the CMS envelope
*is* the recording). Backups are prime *conditionally* — on whether their
wrap chain ever passed through public-key hands.

> **Concession.** For an archive encrypted under AES-256 whose keys were
> generated at full entropy and have been generated, held, transported,
> and recovered only by symmetric means within validated HSMs — never
> wrapped, exchanged, or escrowed under RSA, Diffie–Hellman, or any
> other public-key scheme, and whose data never traversed a recorded
> channel protected by such a scheme — a quantum computer poses no
> threat to confidentiality. Grover's algorithm reduces the effective
> strength of AES-256 only to approximately 128 bits, which remains
> infeasible to search, and NIST accordingly does not expect any
> transition away from AES as part of the post-quantum migration, a
> position the NSA's CNSA 2.0 suite reflects by retaining AES-256
> unchanged. For such an archive, NIRVQ provides no additional
> confidentiality, and this paper claims none. What NIRVQ provides for
> that archive is what it otherwise lacks: a verifiable provenance
> record of its cryptographic history and a mechanism for migrating its
> protection — without exposing plaintext — when the next transition,
> quantum or otherwise, requires it. NIRVQ's confidentiality claims are
> confined to archives outside the conditions above: those whose keys
> or data were at any point exposed to public-key key establishment,
> wrapping, or transport, and those whose long-term integrity rests on
> public-key signatures alone.

Three boundary cases keep the concession from swallowing the paper.
First, **lineage**: an archive inherits the weakest wrapping it ever
passed through — a backup generated inside an HSM estate but exported to
a vendor, a DR provider, or an escrow package under RSA transport is
outside the concession even if its at-rest form is AES-256. Second,
**key records are information, not ciphertext**: ceremony records,
component shares and key inventories, if they leak, leak the symmetric
keys themselves — classically, today, with no quantum computer required;
protecting them is an archive problem in its own right (§5.3). Third,
**integrity**: an archive whose decades-long evidentiary value rests on
RSA/ECDSA signatures and classical PKI decays retrospectively in effect,
because re-anchoring has a hard deadline — it must happen while the
original chain still stands.

How much of real banking archive estates is asymmetrically wrapped? This
paper does not know, and says so: no citable census exists, and official
guidance concedes that institutions lack complete cryptographic
inventories — which is why every regulator's first instruction is to
build one. The defensible claim is conditional: exposure concentrates at
the edges (transfer channels, vendor and DR copies, enveloped exports,
escrow packages), and an institution cannot know its own position until
its inventory distinguishes wrap lineage, not merely algorithms.

### 2.3 Retention: the shelf-life side of the arithmetic

Retention law is what turns a cryptographic weakness into an archive
emergency. The programme verified the following from primary sources
(Track 04 report, 25-row table): the AML baseline is **five years after
the relationship ends** in the EU (AMLD Art. 40, extendable by five),
the US (BSA/CIP) and the UK (MLR 2017 Reg. 40, with a ten-year ceiling
and a delete-after-expiry duty); OFAC records moved to **ten years**
(31 CFR 501.601, effective March 2025); MiFID II records run five years,
at most seven; SEC Rule 17a-4 runs six years for core records and the
life of the enterprise for organisational records; SOX's seven years
binds the *auditor's* workpapers, not the bank's general records; PCI DSS
mandates only twelve months of audit logs and partly mandates *deletion*
— it is not a long-retention regime, and BCBS 239 contains **no retention
period at all** (it is a risk-data-aggregation standard, and this paper
does not stretch it).

The Mosca-relevant set is created by clock-start, not headline years.
Because AML clocks start at relationship *end*, a thirty-year customer's
file is retained for ~35 years. Reg X servicing records run until one
year after discharge — ≈31 years for a thirty-year mortgage. CFTC swap
records run the life of the swap plus five — 15–35+ years for long-tenor
books. German books and bank vouchers run ten years. And **legal hold
overrides everything**: it has no fixed period, suspends even AML
deletion duties, and converts retention from a schedule into an open-ended
obligation (§5.5 designs the burn controls around it).

### 2.4 The timeline side: elicitations, deadlines, and what officials actually say

Mosca's inequality: if shelf life **X** plus migration time **Y** exceeds
the threat timeline **Z**, the time to act has already passed (Mosca,
*IEEE Security & Privacy*, 2018). Every input must be handled honestly.
**Z is an elicitation, not a prediction.** The Global Risk Institute's
Quantum Threat Timeline Report 2025 (26 experts) elicits a **28–49%**
probability of a CRQC within 10 years ("quite possible") and **51–70%**
within 15 years ("likely"). NSA's published position is not a date at
all: "NSA does not know when there will be a CRQC. Expert assessments
disagree significantly about timing" — and it mandates transition anyway.
**Y is empirically long.** NIST IR 8547's history puts
standardisation-to-integration at 10–20 years; SHA-1's deprecation ran
19 years with phase-out still completing; the US EMV migration took 11
years to reach 87% of card-present transactions; the PCI SSL/early-TLS
deadline slipped from a planned ~14 months to ~38 actual. This paper uses
Y = 5 (optimistic) and Y = 10 (central) as scenarios, labelled as such.

Run the arithmetic per class at Z = 10 and Z = 15: payment records
(X = 5) pass only in the single most optimistic cell, with zero margin
elsewhere. Every class with X ≥ 10 — KYC files on long relationships,
credit files, settlement archives, mortgages, core ledgers — fails in
essentially all cells, by margins of 5 to 30 years. That is the whole
argument for acting on archives *before* the live-system migration
finishes: the archives cannot be re-protected retroactively once the
harvest has happened, and the harvest, per NSA/CISA's published warnings,
should be assumed to be under way — a position the G7 Cyber Expert
Group's January 2026 financial-sector roadmap (2035 overall, 2030–32 for
critical functions; expressly non-prescriptive) and the Bank of England's
November 2026 Financial Stability Report both reinforce from the official
side.

### 2.5 The guidance landscape — and its gap

What banks are actually being told (Track 07–08 reports, 24-item verified
inventory): inventory your cryptography (NIST IR 8547; FS-ISAC's
crypto-agility work; CBOM as the format), prioritise, migrate live
systems to FIPS 203/204/205, stay agile. CNSA 2.0's deadlines bind US
national-security systems and their vendors — not banks, a correction
this paper makes explicitly because the confusion is common. The BIS
experiments point the same direction: Project Leap Phase 1 ran hybrid
PQC over an IPsec VPN carrying test payment messages; Phase 2 (December
2025) signed interbank liquidity-transfer headers with
CRYSTALS-Dilithium — Round 3 parameters, explicitly *not* the
standardised ML-DSA — in a test environment. Every one of these
programmes governs **systems, protocols and future traffic**. Argued
item-by-item from the inventory, none prescribes treatment for
already-existing ciphertext: archives under keys scheduled for
deprecation, wrapping keys already retired or destroyed, copies outside
the institution's control. The BIS's own FuSSE report states the gap in
one sentence: *"The PoC does not specify a signature-evidence archiving
approach."* That gap — not the live-system migration, which has owners,
standards and deadlines — is the one this paper addresses.

## 3. Threat model

**Adversaries.** (A1) A harvest adversary: records ciphertext and
asymmetric artefacts at scale today (network captures, breached backup
repositories, vendor/DR copies, insider exfiltration) and decrypts after
a CRQC. Patient, well-resourced, indifferent to which decade pays off.
(A2) A future forger: uses a CRQC against signature hierarchies (EMV
offline authentication, code-signing, document signing) — addressed here
only where archives carry the evidence. (A3) The classical adversary of
today, against whom the archive system's own key records are the prize
(§2.2). (A4) The operator itself: for provenance claims, the institution
(or vendor) that holds the log's key is inside the threat model — a
provenance record that its own operator can rewrite proves consistency,
not history (§§4.3, 6).

**Assets.** Archive plaintexts (KYC/PII, backups, loan and trade files);
key material and its records (ceremony artefacts, component shares,
inventories); and the *provability* of an archive's history — the asset a
supervisor, successor institution, insurer or court will price decades
from now.

**Assumptions.** At least one of the NVQ4 combiner's three input families
survives for envelopes sealed under it (§4.1, at conjecture grade).
Hash functions (SHA-384/512) retain preimage resistance at the levels
NIST projects. The institution can assemble a threshold of its own
custodians at sealing and at opening — and accepts the design's failure
direction: below quorum, archives **do not open**; the system refuses
rather than weakens. Availability engineering is the operator's layer,
not the cryptography's.

**Out of scope.** Live transaction security; endpoint compromise at the
moment of legitimate opening; adversaries who obtain plaintext by any
means other than breaking the sealed artefacts; and retroactive
protection of copies already harvested — no system, including this one,
can un-harvest a copy (§9.1).

## 4. The NIRVQ construction (as verified in the reference build)

### 4.1 The NVQ4 envelope and the combiner

An NVQ4 envelope carries a header (profile, epoch, parameter identifiers,
both KEM ciphertexts, an anchor commitment, a wrapped data-encryption
key) and the payload ciphertext. Sealing generates a random per-object
DEK, encrypts the payload under it, and wraps the DEK under a
combiner-derived KEK. Two post-quantum KEMs — ML-KEM-768 (FIPS 203) and
HQC-192 (NIST-selected backup KEM; no FIPS exists yet) — are used through
liboqs 0.16.0, together with a per-epoch anchor secret held under
threshold custody. The claim for this construction is stated once, at one
strength, and the rest of the paper — including its abstract and tables —
is held to it:

> **The NVQ4 combiner claim.** NVQ4 derives a key-encryption key as
> KEK = HKDF-SHA-384 over the concatenation of an ML-KEM-768 shared
> secret, an HQC-192 shared secret and a 32-byte per-epoch anchor secret
> held under threshold custody, with the HKDF context bound to the
> envelope header hash, both KEM ciphertexts, the parameter identifiers
> and the epoch; the KEK wraps an independently random per-object
> data-encryption key, and the implementation refuses to open an envelope
> when any one of the three inputs is absent. We claim, at exactly one
> strength — **a plausible conjecture, specified but not demonstrated,
> with no formal proof and no independent review** — that the payload
> remains confidential provided at least one of the three inputs remains
> secret *and* unknown to the adversary, the inputs are not reused
> outside this construction, and HKDF-SHA-384 behaves as the split-key
> pseudorandom function the conjecture assumes. No sub-case of this claim
> carries a higher grade: in particular the case in which both KEMs have
> fallen and confidentiality rests on the anchor secret alone is part of
> the same conjecture, not a demonstrated property. The conjecture is
> about mathematically independent inputs; in the current build the
> inputs are operationally correlated — the anchor secret and both KEM
> epoch keys are held by separate custodian processes on a single
> machine, under a single operator, staffed by the project's own
> simulated operators — so a single-machine compromise, not three
> independent failures, is sufficient to recover the wrapped
> data-encryption key today. The implementation's refusal of incomplete
> input sets has been exercised by the project's own adversarial tests
> (subset-refusal, NAAS-1); those tests demonstrate that this code
> refuses partial inputs, not that the construction is secure.

Two precisions a review board would demand, stated here rather than
discovered there. First, the construction *follows the hybrid pattern* of
the published combiner literature (GHP18 and successors); it does not
instantiate, and cannot inherit, any published combiner theorem — among
other reasons because no security game in that literature covers a
KEM+KEM+symmetric-secret combiner of this shape, a gap NIST SP 800-227
§4.6 also notes for secrets-only KDF combiners (Track 19 report, R-1–R-7).
Second, the threshold layer's verifiable secret sharing uses
Feldman-style commitments, whose hiding is only discrete-log-based: a
CRQC that obtains a sharing's **transcript** (the coefficient
commitments — public-by-design verification data that lives in logs,
ceremony records and backups) recovers **the shared secret itself, and
every share**; the threshold becomes irrelevant for that sharing. Share
refresh does not remediate a harvested transcript (same secret, new
polynomial), and burn does not reach transcripts. The documents also use
"Pedersen DKG" and "Feldman commitments" loosely for different sharings,
and the two have opposite CRQC failure modes (Pedersen hiding survives;
its binding fails) — a per-sharing inventory from code is a precondition
of the independent review, and this paper does not pretend otherwise.
Mitigations (hash-based commitments, transcript hygiene, rotation with
re-wrap) are unbuilt or partial, and are labelled as such in §9.2.

### 4.2 Re-wrap: migration without decryption

Re-wrap migrates an envelope to a new epoch by replacing its header —
new KEM ciphertexts, new wrapped DEK — **without decrypting the
payload**, whose ciphertext is byte-identical before and after. It is
the mechanism that lets an archive's protection move when governance
decides a primitive or epoch must be retired, at fleet scale, without a
plaintext window. Its scope is stated exactly: epoch and key-material
rotation **within** the current suite is implemented and demonstrated
(Proof B). A cross-suite primitive swap — re-wrapping *away from* a
broken family to a different one — is **not supported in the current
tree**; the fallback for an affected tranche is supervised open-and-reseal,
with the plaintext exposure and ceremony pace that implies (§5.4 prices
this honestly as programme risk).

### 4.3 The Ciphertext Passport

Every sealed object carries a Passport: an append-only, hash-chained
(HMAC-SHA-384) lifecycle log recording seal, re-wrap and burn events,
each re-wrap binding predecessor to successor; Merkle checkpoints are
countersigned by the custodian/witness set, and a standalone verifier
lets a third party check a bundle **without the operator present** —
demonstrated in Proofs A–C. Three limits are part of the construction,
not footnotes: the chain is keyed under an operator-held master key, so
it proves consistency, and against the operator itself it proves nothing
without external anchoring (§6); checkpoints are periodic, so events
after the last anchored checkpoint are covered only at the next anchor;
and the countersignatures are a multisignature of (currently simulated)
custodians, not a true threshold signature scheme.

### 4.4 Epochs, governance, and burn

Epoch keys are generated by threshold DKG and held by custodians;
governance artefacts (threat-feed revocations, burn decisions) require
curator/board quorums bound to a pinned constitution — in the integrated
build those authorisation paths are exercised with simulated curators and
caller-asserted thresholds, i.e. the *logic* is demonstrated and the
*authority* is not (§4.6). **Burn** is governance-quorum revocation of an
epoch: afterwards the service refuses all operations under it, including
reconstruction of its key material. That sentence is load-bearing and
was once false: the Bitcoin paper's failure proofs found that burn state
did not propagate to the threshold epoch record, so post-burn
reconstruction, backup and refresh still succeeded. The defect was
fixed (every F1 material path now syncs burn state and fails closed),
merged as PR #14, and re-proved 17/17 there; this paper's Proof C
reproduces the case against the merged tree and finds the defect absent
(§8, A.3). Burn's own limit is equally explicit (A09b): it is revocation,
not erasure — material copied before the burn still opens elsewhere, and
no honest system can claim otherwise.

### 4.5 The ABSOLUTE tier

For the smallest, highest-consequence tranche, ABSOLUTE seals with a
one-time pad and Wegman–Carter authentication: information-theoretic
confidentiality under its Shannon conditions (pad truly random, never
reused, consumed 1:1 with plaintext). Five depots hold one Shamir share
each (3-of-5); layout validation refuses co-location; a cumulative
operator-declared value cap (USD 250,000) is enforced in code at seal
time — with the documented bypass that an *undeclared* seal sits outside
the accounting, and the deeper misfit that key material's value is not
monetary at all (§5.3 proposes consequence-class governance instead).
Depots are **not real-world deployed**, pad entropy is `os.urandom` (not
an assessed QRNG), and the tier has never been exercised in a
verification run. ABSOLUTE's only migration path is fresh-pad re-seal.

### 4.6 Verified status of the whole

What is demonstrated, and where: separate custodian *processes* on one
machine with fail-closed quorum behaviour (Gate A, proof 6/6 —
*asserted, from internal records*); opt-in epoch persistence under a
threshold backup KEK, default off (Gate B — core merged; **not yet wired
into the production service's CLI**); a full test suite at **2,584
passed / 0 failed / 0 errors** with the DD25-CC2 seal/burn race test
deselected because it hangs — a known, open defect in the service's lock
ordering, disclosed here as it was in the suite record (*asserted*).
FileKeyStore is cleartext at rest (0600). **PKCS#11 is a
configuration-only seam: it raises `KeyStoreUnavailable` and fails
closed, and it has never been run against hardware or SoftHSM.** For a
banking audience this is the single most important sentence in the
section: the component that would connect this system to the HSM estate
described in §2.1 is, today, an untested interface definition.
Governance authority in the integrated build is simulated. The
independent review package exists (frozen manifest, 142/142 hashes
verified — *asserted*) and has never been sent; no firm is engaged; no
outsider has reviewed the code.

## 5. Applying NIRVQ to banking's data classes

### 5.1 First, the refusals

NIRVQ is an archive system. It does not participate in live HSM
operations (its PKCS#11 seam is untested — §4.6), hot transaction
signing, sub-second online access at scale, or live payment processing;
its opens are quorum ceremonies measured in tens of milliseconds of
cryptography plus human process, and its failure direction on quorum
loss is permanent refusal. Every assignment below covers the
**archive or backup copy** of a class, never the live instance. A mapping
that began anywhere else would not survive a bank's first due-diligence
meeting (Track 13 report lists 21 questions this project cannot yet
answer; §9.3 carries the material ones).

### 5.2 The mapping

| # | Data class | Tier | Why (compressed) |
|---|---|---|---|
| 1 | KYC / PII dossiers | **VAULT** | Shelf life = relationship + retention tail (decades in effect, §2.3); identity data cannot be re-issued; dormant access pattern fits quorum opens |
| 2 | Core-banking backups | **VAULT — archival snapshots only** | Period-end / pre-migration / wind-down snapshots are the long-lived class; operational short-rotation backups are excluded |
| 3 | HSM key-ceremony records | **VAULT** (ABSOLUTE-eligible tranche) | Life of the keys created plus audit tail; the records are both evidence and a targeting map (§5.3) |
| 4 | Key-component archives | **VAULT** (ABSOLUTE-eligible tranche) | Extreme value per byte; negligible volume; ceremonial access only |
| 5 | Loan / mortgage files | **VAULT** | Life-of-loan plus tail (≈31 y servicing horizon, §2.3); dormant after origination |
| 6 | Trade records | **VAULT** | Years of retention, extendable by hold; binding requirement is integrity + producibility, which the Passport serves directly |
| 7 | Recorded interbank traffic | **NOT A FIT** (bulk) | Line-rate write side; diffuse decaying value; sealing a copy does nothing about the harvestable transport. Extracted *evidence bundles* from captures map to VAULT |
| 8 | Code-signing key backups | **VAULT** (ABSOLUTE-eligible tranche) | Must outlive every artefact the key ever signed — effectively unbounded shelf life |
| 9 | SWIFT / institution PKI key backups | **VAULT — backups only** | Live keys sign continuously and are never a NIRVQ class; their backups and ceremony records are |

ABSOLUTE is assigned **no default class**: it appears only as a bounded
tranche inside classes 3, 4 and 8, and only once depots are deployed and
pad entropy is assessed — neither is true today (§4.5). Fresh-pad
re-seal is its only migration path.

### 5.3 Ceremony records and key components: the information archive

A key ceremony produces two things: key material, and the *evidence*
that the material was made correctly — scripts, transcripts, attendance
and attestation records, audit-log exports, component-checksum (KCV)
manifests. The evidence is itself a targeting map: custodian ↔ component
↔ safe ↔ KCV. It needs decades-long confidentiality *and* decades-long
provability, which is precisely the Passport's shape: ceremony evidence
bundles seal to VAULT on ceremony day (seal-before-dispersal as a
scripted phase, with named Sealing Officer roles), and a tiny root
manifest (hashes + combined KCV) is the ABSOLUTE-eligible tranche —
the artefact a decade-later recovery drill checks a re-formed key
against, inside a successor HSM (Track 11 report's drill design).

Two disciplines are non-negotiable. **Paper components are not digitised
by default**: a component exists on paper precisely so that no digital
copy exists; pooled digitisation silently collapses split knowledge
(payment-estate components are n-of-n XOR shares, not threshold shares —
conflating the two is an error this paper avoids). If a backup copy of a
component is genuinely required, it is per-custodian, alone-with-witness,
a standalone object, never a pooled scan. And **the $250k cap does not
fit key material**: its value is consequential, not monetary, and an
honest declaration always exceeds the cap while silence bypasses it.
The governance this paper proposes instead is mandatory signed
consequence-class declarations (C1–C4) with rationing by class and
count — a design proposal, labelled as such, requiring code changes
that do not exist today. One further blocker is stated plainly:
ceremonies happen in air-gapped rooms, and the reference build's
beacon-gated sealing assumes connectivity; an offline sealing mode is
unbuilt, and networking the ceremony room to fix that is rejected.

### 5.4 The migration programme: inventory, triage, factory, decades

Sealing is the last step of a programme, not the first (Track 14
report). **Inventory**: an archive-extended cryptographic inventory
(retention-schedule-led discovery, wrap *lineage* per collection, signed
"not found" attestations as the phase gate) — the CBOM discipline every
regulator already demands, extended to stored data. **Triage** by the
Mosca arithmetic of §2.4, with three honest dispositions: seal (the
W1–W4 tranche of §9.1); **re-encrypt natively** — for many collections
plain AES-256 re-encryption inside the existing HSM estate is sufficient
against HNDL, and this paper says so rather than selling sealing where
symmetric re-encryption answers; and leave-and-expire, as a signed
decision. **Factory**: throughput is not the constraint — from Proof D's
measured rates, even derated by half as a planning figure [estimate],
sealing ten million objects is ~100 core-hours of cryptography; the
bottlenecks are ingest, verification sampling and ceremony pace.
Containerisation (256 KB–4 MiB objects) keeps the measured 10,495-byte
per-object overhead at ~4% instead of the ~1,025% it represents on a
1 KB object. **Decades**: two-year epochs, periodic anchored
checkpoints, annual canary verification (verifier-held objects whose
failure to open is a severity-1 event), stratified restore sampling,
and the trigger ladder — credible weakness report → governance
revocation artefact → re-wrap campaign → burn of the retired epoch.
The programme's binding production gate is stated in §7's terms:
independent review reported, an accepted custody rung (§6/Track 13
stages), and the DD25-CC2 and Gate-B gaps closed or formally
risk-accepted — else the fallback is native AES-256 at scale.

### 5.5 Burn under banking law: the legal-hold controls

Burn (§4.4) meets two legal forces pulling opposite ways. **Retention
expiry** makes burn valuable: GDPR Art. 5(1)(c)/(e) and Art. 17 duties
are enforceable minimisation, and key destruction is a recognised
erasure mechanism — with the honest limit (NIST SP 800-88's condition,
and §4.4's A09b) that erasure can only be claimed when *all* key copies
are accounted for. **Legal hold** makes burn dangerous: destroying the
key *is* destroying the record for preservation purposes, and
destruction under hold is spoliation (FRCP 37(e)). The control design
(Track 15 report; **design, not demonstrated behaviour** — the reference
build's governance authority is simulated) therefore puts the hold check
*inside* the burn path, fail-closed, propagated to every burn route —
explicitly the organisational form of the F1 defect, in which one route
did not know about the burn state. Around it: hold state as Passport
events (`HOLD_PLACED` / `HOLD_RELEASED`, opaque matter references); dual
authorisation (board quorum *plus* a legal/records clearance certificate
bound to the registry checkpoint hash); a two-phase burn with a veto
window and quarantine as the default state; and an eight-item burn
attestation bundle, retained **outside** the burnable system, as what
the institution can prove to a supervisor (population + process) or a
court (single event) years later. This section is control design, not
legal advice.

## 6. Anchoring and audit evidence in a regulated institution

### 6.1 What the Passport proves — and what it does not

For a supervisor, the question is never "is the cryptography elegant"
but "what can my technical team verify, from artefacts, without trusting
you?" The handover (Track 10 report): the sealed envelope, the Passport
bundle, anchor receipts, the pinned custodian/witness roster with its
signed-vs-unsigned grading, the governance artefacts behind each event,
an independent inventory to reconcile against, and the verifier with a
hash manifest. From those, a supervisor's team can verify: post-anchor
tamper-evidence of the chain; internal completeness (every event in the
chain accounted for); migration history — that object X was re-wrapped
from epoch N to N+1 under governance artefact G, with the payload
byte-identical and no decryption in the path (Proof B's property,
replayable); and burn attestations, including the post-burn refusal
probe (Proof C's property). They cannot verify, and the paper does not
claim: that the plaintext was what the institution says it was; that no
other copies exist; anything about the pre-seal history; or external
completeness — that *every* archive that should have been sealed was —
which is why the protocol reconciles the Passport population against an
inventory the bank produces independently, with sampling from the
inventory side. Mapped to how supervisors already examine this ground —
FFIEC key-management lifecycle expectations, OCC third-party lifecycle
guidance, PRA operational-resilience self-assessment, DORA Art. 9
protection/prevention and the Art. 6–7 classification and
crypto-agility expectations of its RTS — the Passport is *evidence for*
those examinations. It is not a DORA Art. 28(3) register of information,
and the fail-closed design has an honest resilience tension a bank must
own in its impact-tolerance analysis: below quorum, the archives do not
open, by design (§3).

### 6.2 Anchoring options, compared without advocacy

| Option | Proves | Does not prove | Metadata leaked | Regulatory posture |
|---|---|---|---|---|
| **0. eIDAS qualified TSA (RFC 3161)** — the incumbent baseline | Time + integrity with a statutory presumption (eIDAS Art. 41(2)) | Fork/split-view detection; anything if the single provider is dishonest or gone | None public; provider sees submission timing | Strongest in an EU court; the option to beat |
| **A. Institution transparency log (CT-style)** | Inclusion/consistency — *only if* an outsider continuously pins tree heads; unwitnessed, it restates the operator problem with better data structures | Event truth; completeness against a shadow log | Internal | Neutral; a control, not evidence, until witnessed |
| **B. Multi-party witnessed log** | Non-equivocation, if witnesses are genuinely independent authorities (an institution's own auditor is expressly disqualified — self-review) | Event truth | Witness set sees cadence | Novel for supervisors; governance and liability must be designed |
| **C. Public-chain roots only (e.g. Bitcoin via OpenTimestamps)** | Operator-independent existence of the root by time T, durable beyond any provider | Legal presumption of time; event truth; precise time | Cadence/tempo, permanently and publicly, unless batched, padded and fixed-cadence | No prohibition on root-only anchoring was found, but a bank holding its own wallet/keys for fees imports the full cryptoasset control stack for a 32-byte hash — indefensible; intermediated submission is the only sane form |

GDPR disciplines all of it: under EDPB Guidelines 02/2025, a salted or
keyed hash of personal data **is** personal data, and "technical
impossibility" cannot be invoked against erasure duties — so per-artefact
hashes of personal-data objects are never anchored; aggregate roots over
system events, with the link data held off-chain and destructible, are
the defensible pattern, and even that is a documented DPIA argument,
untested, not a fact (Track 20 report).

### 6.3 The signable posture

The posture this paper recommends — and the one its red team could not
break (Tracks 12, 20): the log stays home on WORM storage; the **primary
anchor is dual independent eIDAS qualified timestamps**; an **external
witness set** (never the institution's own auditor) cosigns checkpoints
where the institution's scale justifies it — the G-SIB pattern, with the
mid-size pattern stopping at A + dual QTSP; and a **public-chain anchor
is optional**, root-only, batched and fixed-cadence, submitted through a
fiat-paid aggregator, with a kill switch — a 30-year backstop whose
residual value is exactly one thing: an operator-independent existence
proof for the log's state at time T, verifiable without trusting the
bank or the vendor. Not truth, not precise time, not admissibility.
This paper's own demonstrations use OpenTimestamps because the mechanism
needed proving in public (Proof E); §6.3 is the deployment answer, and
the two are not in tension once the demo's purpose is stated.

## 7. Deployment & pilot design

The strongest engagement this paper proposes is a **90-day,
test-archives-only design-partner pilot** with one institution (Track 16
report, from which the criteria below are drawn). It is designed so that
its failure is informative and its success is checkable by the bank's own
Internal Audit function acting as independent verifier (IV).

**Entry criteria (E1–E8)** include: a cryptographic inventory, or Phase 0
builds one as its first deliverable (failure to produce it ends the
pilot at the gate); a single named accountable key-management owner;
**test-data certification** — synthetic or *irreversibly* anonymised
archives only, pseudonymised data with any re-linkage path expressly
excluded, certified per item by the data owner and the Data Protection
function; a written risk acceptance naming every pre-production limit in
§4.6; a written G6 persistence decision; and a legal-hold/retention
register for the tranche. **The tranche**: 200–400 items — synthetic
key-ceremony records and anonymised KYC-style files — on a signed,
IV-countersigned inventory with a pre-seal SHA-256 per item.
**Phases**: 0 inventory & triage (weeks 1–2); 1 sealing in IV-verified
batches (weeks 3–6, first-item proof, shrink-don't-relax on any
shortfall); 2 migration drill — a governed re-wrap campaign (weeks 7–8);
3 failure drills (weeks 9–11): quorum-loss fail-closed behaviour,
burn-under-legal-hold including a mandatory *refusal* leg (a held item
deliberately left in the epoch must block the burn), restore-from-G6;
4 supervisor-evidence rehearsal (weeks 12–13): Internal Audit verifies
the evidence pack **alone**, after the service is shut down, and answers
the supervisor's question set from the pack alone.
**Success criteria (S1–S10)** are objectively checkable: complete sealing
of the inventoried tranche; end-to-end seal/open/verify with a ≥20% IV
sample; independent Passport verification; anchors confirmed; byte-identical
zero-decryption re-wrap; quorum-loss fail-closed plus recovery; the
five-leg burn test; restore-from-G6; pack-alone re-check; and a joint
report. **Kill criteria (K1–K12)**: K1 — production keys or real
customer data entering the pilot — is an immediate stop with no
"remove and carry on" variant; the rest cover any below-quorum or subset
open (K2), plaintext exposure (K3), provenance forgery accepted (K4),
Critical/High findings on the bank's own scale (K5), drill failure on
second attempt (K6), legal-hold breach (K7), unplanned quorum loss (K8),
verification requiring a live NIRVQ service or loss of the vendor (K9),
and scope pressure to promote the pilot into production (K11). On any
stop, the terminated-pilot evidence pack and joint report are still
produced. **What the pilot does not establish** (§9.1 returns to this):
not production readiness, not certification, not supervisor approval —
neither party may represent it as supervisor-reviewed — not a security
proof, and not protection outside the pilot's shape.

## 8. Executed demonstrations

All five demonstrations ran against the real reference code (liboqs
0.16.0 backend, VAULT profile) on 2026-12-08. Full outputs are in
Appendix A; artefacts are in the evidence bundle. The verifier's own
labels are reported verbatim and never upgraded: these are
**local-log** demonstrations with **simulated custodians**, and the
Passport verifications say so.

**Proof A — seal, open, third-party verify: PASS, 3/3.** A synthetic
banking archive (fabricated key-ceremony record `CER-SYNTHETIC-2026-0001`,
custodians "A"–"E", pattern-hex component checksums; fabricated KYC-style
record, invented person, document `P0000000`; both labelled SYNTHETIC in
the payload), 4,082 B, sealed to a 14,577 B NVQ4 envelope — the 10,495 B
overhead of Proof D, exactly. Opened byte-identical (SHA-256
`009b64a3…2464ac` on both sides, confirmed in-script and by `cmp`).
Operator-absent Passport verification: exit 0, verdict **VERIFIED**,
steps V-1–V-5, V-7–V-10, V-12–V-15 PASS, V-6 and V-11 NOT-EVALUATED,
labels `UNANCHORED`, `LOCAL-LOG-SIMULATED-CUSTODIANS` (A.1).

**Proof B — re-wrap migration: PASS, 11/11.** Epoch 1 → 2 re-wrap with
the decryption entry point replaced by a counting tripwire: it was
called **exactly 0 times**. Payload hash identical at all three
checkpoints; body ciphertext byte-identical before/after (1,445 B) while
header, both KEM ciphertexts, wrapped DEK and tag all changed; Passport
holds exactly one seal and one re-wrap entry with all four binding checks
true, including the successor binding recomputed independently.
Third-party verdict: **VERIFIED-LOCAL**, labels `['UNANCHORED',
'LOCAL LOG']` (A.2). Scope: same-suite epoch/key rotation only — no
cross-KEM-suite migration exists in the tree to demonstrate (§4.2).

**Proof C — failure proofs: all refuse, as required.** Positive control
opened exactly. T1: 2-of-3-of-5 custodians refused with
`InsufficientShares` (3-custodian sub-control opened). T2: a one-byte
flip at offset 10,587 refused with `ERR-OPEN-FAILED`. T3: post-burn
epoch-1 open refused, `is_burned(1) = True`, epoch-2 successor
unaffected. T4: tampered Passport `log_hash` — auditor exit 2, verdict
FAILED at V-1. And the regression that matters most to this series: the
**PR #14 burn case**, reproduced against the local tree (fix verified
present by inspection: `note_external_burn`, `epoch_service.py`) — after
a wired burn, `reconstruct`, `backup_epoch` and `refresh` on the burned
epoch are **all refused**, its shares and backup KEKs zeroed, epoch 2
unaffected; the in-tree regression suite for the fix passes 5/5 (A.3).
Not re-run, and not claimed either way: the A09b copied-material limit
(§4.4), which no burn can close.

**Proof D — measurements.** Constant envelope overhead **10,495 B**,
confirmed by this programme's own runs at all four sizes and decomposed
by parsing an envelope: ML-KEM-768 ciphertext framed 1,092 B + HQC-192
ciphertext framed 8,982 B = 10,074 B (96.0%); all remaining framing,
hashes, wrapped DEK and tags 421 B. Re-wrap is exactly size-neutral;
a Passport seal entry is 475 B of JSON. Latencies (medians, n = 10 per
cell, real liboqs backend): the machine was shared throughout (load
7.0–11.6 on 4 vCPUs), so three runs are kept and labelled — Run 1 heavily
contended (preserved), Run 2 primary, Run 3 confirmatory — and medians
are **upper bounds**. Run 2 medians: seal 18.7 / 17.0 / 17.9 / 23.8 ms
and re-wrap 78.2 / 71.1 / 71.3 / 73.6 ms at 1 KB / 16 KB / 256 KB /
1 MB; open medians were contention-inflated (27.4–47.5 ms) while open
*minimums* (24.9–27.0 ms) and re-wrap minimums (42.3–45.5 ms) match the
sister papers' uncontended values. The paper reports the measured
medians and the contention, not a corrected figure (A.4).

**Proof E — anchoring: CONFIRMED in Bitcoin block 979233, twice; the
precedent verified by decoding.** An interim evidence manifest was
stamped before the other proofs existed (and says so in its own
`proof_a_status: ABSENT` field); a final manifest binding the artefacts
of Proofs A–D and the interim manifest was then stamped as its successor
(SHA-256 `4cdce118…d6d11c9`). Both stamps were first submitted as
calendar-attested / Bitcoin-PENDING and were upgraded once the
calendars' aggregation transactions had accumulated six confirmations:
each proof now carries a `BitcoinBlockHeaderAttestation(979233)` —
[block 979233](https://mempool.space/block/979233), 2026-12-08
03:26:01 UTC, reached through the bob calendar's aggregation
transaction
[9764a1f2…51c3](https://mempool.space/tx/9764a1f2612272c86ad273644449e83d40748ce4061001df6a33c4fa268f51c3);
the alice calendar's aggregation transaction
[62bb86d8…94f8](https://mempool.space/tx/62bb86d8cc6c9a9ce0682a21c2777c49fefe933d6468be4d36430757f8bd94f8)
was confirmed in the same block. The confirmation is established by
decoding the upgraded proofs and cross-checking the block against a
public explorer; this machine has no local Bitcoin node, so no
node-backed `ots verify` is claimed — stated here because the
distinction is exactly the kind this paper exists to preserve. The
earlier manifest whose proof decodes to
`BitcoinBlockHeaderAttestation(979115)` remains what it was: a
precedent on a different, earlier manifest, verified by decoding
(A.5). The first `ots verify` attempt crashed on a network disconnect;
the failure is retained verbatim in the log (A.5), because an evidence
bundle that hides its own tooling failures would fail the paper's own
standard.

## 9. Limitations and open problems

### 9.1 The case against the premise, fairly stated

The red team's verdict (Track 21 report) deserves print, not burial:
*most bank archives do not need NIRVQ; most that might do not need it
yet; and no regulated bank can buy it from this vendor, in this state,
today.* Its pillars: **Timeline scepticism** — no CRQC exists; the honest
Shor factoring record remains trivial; GRI's figures are a 26-expert
elicitation whose 10-year band sits below a coin flip and moved sharply
in a year; unlike Y2K, Z has no date. **The minority tranche** — the
vulnerable set must be wrapped *and* capturable *and* still sensitive;
no census sizes it; most retention is 5–7 years; hybrid TLS is shrinking
the recorded-traffic tranche (though PFS reprices harvest rather than
zeroing it, §2.1). **Institutional reality** — DORA's third-party regime
(register, due diligence, concentration risk, exit strategies) cuts
against a pre-production, pre-revenue, single-team vendor, and exiting
this system at scale is itself the mass-plaintext migration §5.4 calls
dangerous. **Process may suffice** — WORM storage, ceremony records and
HSM audit logs are already examiner-accepted provenance of a kind.
**Opportunity cost** — live-system PQC migration is regulator-prioritised
and unfinished, and realised bank crypto losses to date are operational,
not primitive failures.

The premise survives only as a conjunction — the archive must satisfy
**W1** (decades-long binding retention with persistent value) **and W2**
(actually public-key-wrapped or recorded, capturably) **and W3**
(provenance demanded beyond what process records supply — a successor,
insurer, resolution authority or litigant will need portable lineage)
**and W4** (later migration impossible — the load-bearing wall: waiting
means mass plaintext exposure, unassemblable custodians, or a harvest
already made). **W5** (the system crosses the maturity gap: review
engaged and published, custody and PKCS#11 findings fixed, FIPS 140-3
key custody, an approvable vendor posture) and **W6** (a pilot, not
production, proving net benefit over the AES-256 + WORM + ceremony-record
stack after counting the new risks) are debts of the system, not
properties of the archive. Today **W5 is unmet on the project's own
record and W6 has never been run.** The paper claims W1–W4 exist for
named tranches (§5.2). It does not claim the position wins.

### 9.2 Cryptographic open problems

(i) The combiner has no proof and no independent review; the review
demands are enumerated (Track 19, R-1–R-7), including a security
definition for KEM+KEM+secret combiners that the literature does not yet
supply, and reconciliation of a specification discrepancy this programme
found between the sister documents (KEK-wraps-random-DEK vs direct-DEK
derivation) against the code — the banking paper follows the wrap model,
as instructed by the construction's ground truth, and flags the
discrepancy rather than resolving it by assertion. (ii) The Feldman
transcript exposure of §4.1 — including the correlated-harvest case, in
which one ceremony's transcript archive can compromise several legs of
an epoch retroactively — with mitigations unbuilt. (iii) HQC: selected,
not standardised; no CMVP-validated module can exist for it yet, which
is a procurement blocker in regulated estates regardless of its
cryptographic merit; the liboqs HQC record includes 2025 CVE disclosures
(CVE-2025-48946, CVE-2025-52473) whose applicability to the pinned
0.16.0 build must be established at build level, not assumed in either
direction; the in-tree seeded-RNG workaround for HQC key generation is
unassessed; and the FO-checker's 1,000-invalid-per-epoch decapsulation
budget — which doubles as a reaction-attack defence and an
epoch-quarantine denial-of-service lever — has never been measured at
full count. (iv) The threat feed that triggers migrations is itself an
attack surface: a forged or captured feed is a migration weapon, and its
governance is part of the construction's trusted base.

### 9.3 System limitations, as shipped

Single-machine custody with simulated operators (§4.6); cleartext
FileKeyStore; **PKCS#11 untested against hardware or SoftHSM** — for
this audience, the headline item; G6 persistence not wired into the
production service's CLI, its share bundles still simulated files; the
Passport log local to one operator, its chain keyed by that operator
(§6.1), its checkpoint countersignatures a multisig of simulated
custodians; governance authority simulated with caller-asserted
thresholds; the DD25-CC2 seal/burn race deadlock, open, its test
deselected; ABSOLUTE undeployed with unassessed entropy and a value cap
that does not fit key material (§5.3); no offline sealing mode for
air-gapped ceremony rooms (§5.3); beacon signatures use an ML-DSA-87
stand-in for the specified (liboqs-unavailable) BLS scheme; and the
vendor facts themselves — pre-production, pre-revenue, no customers, no
independent review engaged — which under DORA-style third-party
assessment are limitations, not biography.

### 9.4 Claims discipline

This paper's load-bearing claims were audited before typesetting against
the standard its sister papers were held to: every claim is (a)
demonstrated by the bundled evidence and checkable without the private
repository, (b) sourced to a cited primary reference, (c) explicitly
labelled [estimate] or elicitation, or (d) labelled *asserted — not
independently checkable* where it rests on internal records (the suite
result, the Gate proofs, the review-package manifest). Claims that met
none of these were cut, including: any percentage for the
asymmetrically-wrapped share of bank archives (unknown, §2.2); any
universal ceremony-record retention period (none exists in primary
sources); EMV RSA-2048/4096 figures (the cap is 1,984 bits); a PQC
successor standard to TR-34 (none found); and any statement that a
supervisor has accepted the Passport as evidence (none has). The
combiner claim appears at exactly one strength (§4.1) everywhere it is
mentioned, and no anchor in this paper is described at a state above its
attestation (Status & Limits (4)).

## 10. Related work

The landscape a bank reviewer would name (Track 22 report, statuses as of
2026-12-08, evidence-labelled): HSM vendors ship post-quantum
*primitives* — Thales Luna (ML-KEM/ML-DSA in firmware 7.9, its FIPS 140-3
validation for that firmware in progress at release; payShield PQC is
roadmap, not shipped), Entrust nShield (ML-DSA from firmware 13.7,
ML-KEM/SLH-DSA from 13.8, uneven per-API coverage), IBM (CCA 8.4 ML-KEM/
ML-DSA on CEX8S; its 2022 fleet shipped pre-standard Kyber parameters, so
"FIPS 203 in the estate" is a per-firmware question), Utimaco Quantum
Protect (GA). Cloud KMS is asymmetric: AWS KMS has ML-DSA (GA June 2025)
and ML-KEM keys (GA October 2026) — the latter ENCAPSULATE_DECAPSULATE
only, so the wrap construction is the customer's to build, and automatic
rotation re-encrypts nothing; Google Cloud KMS has PQC signatures GA with
ML-KEM at lesser maturity; **Azure Key Vault has no post-quantum key
types at all**. None of these documents post-quantum re-wrapping *of
archives* with third-party-verifiable provenance; the one genuine
re-encryption product found (Thales CipherTrust transparent encryption)
re-encrypts live and restored data under *symmetric* key versioning —
a partial answer to a different sub-problem, conceded in §9.1's terms.
Preservation platforms (Preservica, Arkivum) prove bit-integrity and
custody under the OAIS model, not confidentiality migration.
Crypto-agility platforms (SandboxAQ, InfoSec Global/Keyfactor,
CryptoNext, IBM Quantum Safe tooling) do discovery and orchestration —
the inventory this paper's §5.4 programme starts from — and none operates
archive re-sealing. Guardtime's KSI is the sharpest provenance prior
art: hash-only, already quantum-resistant, proving integrity and time —
not identity, and not encryption.

> **Positioning and prior art.** NIRVQ does not introduce new
> cryptographic primitives. Its key-encapsulation and signature
> algorithms are the NIST standards FIPS 203 (ML-KEM), FIPS 204 (ML-DSA),
> and FIPS 205 (SLH-DSA), now available in commercial HSMs (Entrust
> nShield, Utimaco, Thales Luna) and, with differing maturity, in cloud
> key management — ML-KEM key operations are generally available in AWS
> KMS, in preview in Google Cloud KMS, and not yet available as key types
> in Azure Key Vault. Its hybrid key establishment follows the published
> combiner results of Giacon, Heuer, and Poettering and the IETF X-Wing
> construction; its discovery and migration programme follows NIST NCCoE
> SP 1800-38; its fixity and records-provenance vocabulary follows the
> OAIS model (ISO 14721) as implemented by preservation platforms such
> as Preservica and Arkivum; and its external time-anchoring follows the
> established practice of RFC 3161 timestamping — including eIDAS
> qualified timestamps — and hash-calendar systems such as Guardtime's
> KSI, whose hash-only proofs are already resistant to quantum attack.
> Envelope re-wrapping without exposure of plaintext is a standard
> key-management operation, and threshold proxy re-encryption has been
> known since 1998. What we have not found in a shipped product, and what
> NIRVQ contributes as a combination — subject to a professional
> prior-art and patent search, which remains a precondition of any
> filing — is a single system for long-lived archives in which (i) a
> signed, governed feed of algorithm-status events triggers, without the
> data owner's presence and without exposing plaintext, the re-wrapping
> of an archived record's data-key envelope across successive algorithm
> families, and (ii) every such transformation is appended to a portable
> provenance record for that record — the Ciphertext Passport — anchored
> to an external time source, so that an auditor, insurer, or regulator
> can later replay the record's complete envelope lineage, including the
> event that triggered each step, without trusting NIRVQ or any single
> key holder. Each element of that combination is prior art. We claim
> novelty, provisionally, only in the combination and in its application
> to the survival of confidential bank archives across cryptographic
> generations.

One element of that paragraph is a forward claim the current build only
partially honours: trigger (i) speaks of re-wrapping *across successive
algorithm families*, while §4.2 records that cross-suite re-wrap is not
yet implemented — the demonstrated mechanism is within-suite rotation,
and the feed-triggered governance path is exercised with simulated
authority (§4.6). The combination is claimed as the system's design and
direction, with its demonstrated subset stated in §8; a reader who
weights only demonstrated behaviour should read (i) as "within-suite
today".

## 11. Conclusion

Banking's quantum problem splits in two, and the split decides the work.
Live systems have standards, vendors, regulators and deadlines; they
will be migrated, late and expensively, like every migration before
them. Retained archives have a retention schedule, a harvest adversary,
and — as the official record itself concedes — no prescribed treatment
for ciphertext that already exists. For the narrow tranche that is
long-retained, asymmetrically touched, and provenance-demanded, waiting
is the one option the arithmetic forecloses, because the migration that
is cheap today (re-wrap without decryption, provenance from birth) is
impossible later, after the harvest or after the custodians disperse.

NIRVQ, as demonstrated in this paper, performs the archive-side
mechanics correctly on synthetic banking artefacts: it seals, opens,
migrates without plaintext, refuses what it must refuse — including,
now, reconstruction after burn — and produces a provenance record a
third party can check without the operator in the room. It is also,
today, a pre-production reference implementation with single-machine
custody, an untested HSM seam, an unproven combiner and no independent
review; §9's win conditions W5 and W6 stand between it and any
production conversation, and this paper does not minimise them. The
offer is therefore exactly the one in §7: a bounded pilot on test
archives, judged by the bank's own auditors, against numbered criteria
— after which the institution will know, from evidence rather than from
this paper, whether the narrow claim deserves to grow.

## References

Primary and near-primary sources for the external claims; programme
track reports (cited in the text as "Track NN report") carry the full
per-claim source lists and are part of the accompanying programme record.

1. NIST, FIPS 203 / 204 / 205 (ML-KEM, ML-DSA, SLH-DSA), August 2024.
2. NIST, "NIST Selects HQC as Fifth Algorithm for Post-Quantum Encryption", March 2025; NIST IR 8545 (HQC selection report), 2025.
3. NIST IR 8547, *Transition to Post-Quantum Cryptography Standards* (initial public draft Nov 2024; final Oct 2026).
4. NIST SP 1800-38, *Migration to Post-Quantum Cryptography* (NCCoE practice guide); NIST SP 800-57 (key management); NIST SP 800-88 Rev. 2 (media sanitisation); NIST SP 800-227 (KEM recommendations), §4.6.
5. NSA, CNSA Suite 2.0 advisory (2022) and FAQ v2.1 (incl. the CRQC-timing statement quoted in §2.4).
6. CISA/NSA/NIST, *Quantum-Readiness: Migration to Post-Quantum Cryptography* factsheet, August 2023.
7. M. Mosca, "Cybersecurity in an Era with Quantum Computers", *IEEE Security & Privacy* 16(5), 2018 (Mosca's inequality).
8. Global Risk Institute, *Quantum Threat Timeline Report 2025* (Mosca & Piani, eds.) — expert elicitation; figures labelled as such in §2.4.
9. BIS Innovation Hub, *Project Leap — Phase 1* (2023) and *Project Leap — Phase 2* (December 2025); BIS Papers No 149 (2024) and No 158 (2025); BIS FuSSE report (2026), Appendix D.
10. G7 Cyber Expert Group, *Roadmap for the financial sector's transition to post-quantum cryptography*, January 2026 (expressly non-prescriptive).
11. Bank of England, *Financial Stability Report*, November 2026; PRA PS6/21 / SS1/21 / SS2/21 (operational resilience).
12. EMVCo, EMV Book 2 (Security and Key Management) v4.3; EMV Book C-8 / Kernel 8; EMVCo statements on quantum computing and crypto-agility.
13. ANSI X9.24-3 (DUKPT); ANSI X9 TR-31 / TR-34 (key blocks / RSA key exchange); ISO 11568 (key management — retail banking); ISO 9564 (PIN); ISO 14721 (OAIS).
14. PCI Security Standards Council, PCI DSS v4 (incl. Req. 10.5.1, 12.3.3); PCI PIN v3.1.
15. Regulation (EU) 2016/679 (GDPR), Arts. 5, 17; Directive (EU) 2015/849 (AMLD) Art. 40, as amended; Regulation (EU) 2024/1624 (AMLR) Art. 77.
16. UK Money Laundering Regulations 2017, Reg. 40; US BSA/CIP rules (FFIEC BSA/AML Manual, App. P); 31 CFR 501.601 (OFAC, 10-year rule, 2025).
17. MiFID II record-keeping (5–7 years; ESMA Q&A); SEC Rule 17a-4; CFTC Rule 1.31; Regulation X §1024.38(c)(1); Regulation Z retention provisions; Sarbanes-Oxley §802 / SEC Rule 2-06.
18. Regulation (EU) 910/2014 (eIDAS), Arts. 41–42; RFC 3161 (Time-Stamp Protocol); RFC 6962 / RFC 9162 (Certificate Transparency); EDPB Guidelines 02/2025 on blockchain and personal data.
19. Regulation (EU) 2022/2554 (DORA), Arts. 6–9, 28–30; Commission Delegated Regulation (EU) 2024/1774 (ICT risk-management RTS).
20. FFIEC IT Examination Handbook, *Information Security*, §II.C.19; OCC Bulletin 2023-17 (third-party risk management).
21. MAS Circular MAS/TCRS/2024/01, *Advisory on Addressing Quantum Computing Risks*, February 2024.
22. FS-ISAC, *Building Cryptographic Agility* (2024) and *The Timeline for Post-Quantum Cryptographic Migration* (September 2025).
23. F. Giacon, F. Heuer, B. Poettering, "KEM Combiners", PKC 2018 (IACR ePrint 2018/024); Bindel et al., "Hybrid Key Encapsulation" (ePrint 2018/903); Campagna & Petcher (ePrint 2020/1364); X-Wing (IETF draft / CiC 2024).
24. RFC 9370 (multiple key exchanges in IKEv2); RFC 10024 (TLS hybrid key-exchange profiles, incl. X25519MLKEM768).
25. SWIFT, developer documentation (API authentication, RS256) and *Perspectives* (November 2026); SWIFT Operations Forum (SwiftNet 8.0).
26. Vendor primary documentation as cited per claim in Tracks 03/17/22 reports: Thales (Luna firmware 7.9; payShield roadmap), Entrust (nShield firmware 13.7/13.8), IBM (CCA 8.4, CEX8S), Utimaco (Quantum Protect), AWS KMS, Google Cloud KMS, Microsoft Learn (Azure Key Vault), Guardtime (KSI), Preservica, Arkivum.
27. Federal Rules of Civil Procedure, Rule 37(e); NIST/industry ceremony practice as cited in Track 11 (ISO 11568:2023; CA/Browser Forum Baseline Requirements §6.1.1.1; IANA KSK Ceremony materials).

---
## Appendix A — Embedded proof annex: full in-document evidence

This appendix reproduces the complete outputs of the five demonstrations
summarised in §8. A reader holding only this paper can follow every proof;
the accompanying evidence bundle (`evidence/`) is the machine-readable
companion — scripts, envelopes, raw timing data and manifests — and is not
required to check anything stated here. Every artefact named below is
SHA-256-listed in `evidence/BUNDLE-SHA256-MANIFEST.txt`. All payloads are
synthetic: a fabricated key-ceremony record and a fabricated KYC-style
archive, labelled SYNTHETIC inside the payloads themselves. No real key
material, no real personal data.

Common environment (Proofs A–D): reference tree
`nirvq-system-main`, Python 3.12.3, `PYTHONPATH=src`, the tree's own
virtualenv, real KEM backend via liboqs 0.16.0 (ML-KEM-768 + HQC-192),
profile VAULT. Custodians in these demonstrations are the project's
simulated operators on one machine; the verifier's own labels say so, and
they are reproduced verbatim wherever they appear.


### A.1 Proof A — seal, open, third-party verify (full outputs)

**Run log** (`evidence/proof-a/proof_a_run.log`):

```text
liboqs-python faulthandler is disabled
liboqs version: 0.16.0
python: 3.12.3
[setup] original bundle: 4082 B, sha256=009b64a3141f550a5d02231f941490d569fc3f7a42e36358a9188019cb2464ac
[step1] SEAL: envelope 14577 B, magic=b'NVQ4', object_id=92264f3c4a60d2db..., header_hash=a7633ddf5a089e9c...
[step2] OPEN: opened 4082 B, byte-identical to original: True, sha256 match: True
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
  "object_id": "92264f3c4a60d2db4184a49c6a7fbd66ff4d4089af28227cb99802d7d4f82e16",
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

**Verifier stdout** (`evidence/proof-a/verify_stdout.txt`):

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
  "object_id": "92264f3c4a60d2db4184a49c6a7fbd66ff4d4089af28227cb99802d7d4f82e16",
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

**Verifier stderr** (`evidence/proof-a/verify_stderr.txt`):

```text
warning: verifying with unauthenticated custodian/witness keys (no --pins supplied); VERIFIED rests on caller-supplied keys (F-P13)
warning: registry is unsigned (no signature_hex); V-2/V-5/V-7/V-8/V-9/V-15 rest on caller-supplied, unauthenticated values (F-P13)
warning: no anchors supplied (--anchors); the verdict rests on the operator's log alone (UNANCHORED, plan 07 §2.4)
liboqs-python faulthandler is disabled
```

### A.2 Proof B — re-wrap migration, decryption disabled (full outputs)

**Run log** (`evidence/proof-b/run1.log`):

```text
repo: /home/hatch/workspace/nirvq-prod-verify/nirvq-system-main
payload (1429 B) sha256=00db269332a09704c31ce8af408615eb67ead53f0caac1cf45f5f81b66e91432

== Part A: core nirvq.rewrap.rewrap (epoch 1 -> 2), decryption DISABLED ==
liboqs-python faulthandler is disabled
[PASS] A1-seal-epoch1 -- envelope 11924 B, object_id=905268a8558c1f90..., epochs=[1, 1, 1], payload sha256=00db269332a09704c31ce8af408615eb67ead53f0caac1cf45f5f81b66e91432
[PASS] A2-rewrap-with-decryption-disabled -- rewrap() succeeded with open_envelope tripwired to raise; decryption entry-point calls during rewrap = 0 (body was hashed for the digest check, never decrypted)
[PASS] A3-header-only-invariants -- body_ciphertext byte-identical (1445 B, sha256 7b70b87bc9145299b9676fc31224451ac1ad91babc28c94592d7746b813d8bce == 7b70b87bc9145299b9676fc31224451ac1ad91babc28c94592d7746b813d8bce), body_digest, object_id, nonce_b, profile identical
[PASS] A4-header-changed -- new epoch=2, new ct_1/ct_2, new wrapped_dek, new tag, new header_hash
[PASS] A5-open-migrated-byte-identical -- opened sha256=00db269332a09704c31ce8af408615eb67ead53f0caac1cf45f5f81b66e91432 == payload sha256 before migration

== Part B: WiredSealingService + F2 Passport log ==
backend: REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192); key backend: v0.1 EpochStore (Phase 1 in-memory path)
[PASS] B1-create-epochs -- epoch1=ACTIVE, epoch2=ACTIVE
[PASS] B2-seal-wired -- object_id=a6ad8d7aaa32be8c..., envelope 11924 B, payload sha256=00db269332a09704c31ce8af408615eb67ead53f0caac1cf45f5f81b66e91432
[PASS] B3-rewrap-wired-epoch2 -- metadata epoch_id=2, body_ciphertext byte-identical (1445 B, sha256 61163726a2e5de69575469bb53ef9af7e069740ff687d9e717d755301adb394b), body_digest unchanged, header re-wrapped
[PASS] B4-open-migrated-byte-identical -- opened sha256=00db269332a09704c31ce8af408615eb67ead53f0caac1cf45f5f81b66e91432 == payload sha256 before migration
log records=4, events found=['seal', 'rewrap']
[PASS] B5-passport-log-records-seal-and-rewrap -- events=['seal', 'rewrap']; seal entries=1, rewrap entries=1; rewrap prev_hash == seal entry_hash: True; rewrap header_hash == predecessor header_hash: True; rewrap epoch == 2: True; rewrap extra[0] == SHA-384(successor envelope): True
[PASS] B6-verify-from-log -- verdict=VERIFIED-LOCAL, labels=['UNANCHORED', 'LOCAL LOG'], SUCCESSOR-BINDING=PASS, V-7=PASS

11/11 steps PASS
PROOF-B RESULT: ALL STEPS PASS
```

**Third-party verification record** (`evidence/proof-b/verify_from_log.json`):

```json
{
  "object_id": "a6ad8d7aaa32be8cf14f38340b558b16e68c3cc2d5c152273ca9e8234f1502d8",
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

### A.3 Proof C — failure proofs (full outputs)

**Complete run output** (`evidence/proof-c/run_output.txt`):

```text
liboqs-python faulthandler is disabled
SEALED object_id=3792a2fb806a180006bad72bedeab1203d665c244ce54c74aecf43c884a05a96 envelope_len=10588 epoch=1 profile=VAULT
ENVELOPE_SHA256 a6965dfea3259e12388fdd49b108ad7775250201864cd85649bdee11e314b123
RESULT POS_positive_control: PASS :: open_envelope returned exact payload (93 B)
T1 sub-control full-quorum (3) open: OK exact
Traceback (most recent call last):
  File "/home/hatch/workspace/nirvq-banking-paper/evidence/proof-c/proof_c.py", line 77, in run
    pt2 = svc.open("track25-banking-k1", blob, custodians=[0, 1])
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/src/nirvq/threshold_service.py", line 1312, in open
    raise InsufficientShares(
nirvq.threshold.InsufficientShares: 2 custodian(s) presented, threshold is 3
RESULT T1_insufficient_quorum: PASS :: refused with InsufficientShares: 2 custodian(s) presented, threshold is 3 (isinstance InsufficientShares=True)
T2 tamper: flipped last byte offset 10587; tampered_sha256=4e4ce840da21978336686347b097b4d8b4027bce00ff35c3a8614eda4b6d2564
Traceback (most recent call last):
  File "/home/hatch/workspace/nirvq-banking-paper/evidence/proof-c/proof_c.py", line 96, in run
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
  File "/home/hatch/workspace/nirvq-banking-paper/evidence/proof-c/proof_c.py", line 125, in run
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
  "object_id": "3792a2fb806a180006bad72bedeab1203d665c244ce54c74aecf43c884a05a96",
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
T4 original first log line (first 300 chars): {"index": 0, "log_hash": "11ce996dcf8dad3481f99eae2c5ce25292e71ae89e4d0b4ea1d32ef8be6264ab6b8bea6772030a2e541b50d41a341443", "payload": {"entry_hash": "96553a1b2b0309404a9218e0264bca481835f4ba2840237cae5951d8e36cfa8a1f2fdaf9d36d87753ed5076b050a47f9", "epoch": 1, "event": "seal", "extra": [], "header
T4 log_hash tamper: 11ce996dcf8dad3481f99eae2c5ce25292e71ae89e4d0b4ea1d32ef8be6264ab6b8bea6772030a2e541b50d41a341443 -> 01ce996dcf8dad3481f99eae2c5ce25292e71ae89e4d0b4ea1d32ef8be6264ab6b8bea6772030a2e541b50d41a341443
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
    "detail": "open_envelope returned exact payload (93 B)"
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

**PR #14 burn-reconstruction reproduction, output** (`evidence/proof-c/repro_burn_output.txt`):

```text
liboqs-python faulthandler is disabled
CONTROL pre-burn reconstruct epoch1 ANCHOR/customer: ok=True (secret returned)
burn_epoch(1): declared=BURNED
store.is_burned(1) = True
F1 EpochRecord state after burn: BURNED
F1 ANCHOR/customer share y-values all zeroed: True (n=5)
F1 customer backup-KEK bytes all zeroed: True; KEK share y-values all zeroed: True
POST-BURN svc.reconstruct_epoch_secret epoch1 ANCHOR/customer [0,1,2]: ok=False (SealError: epoch 1 is BURNED; reconstruction refused)
POST-BURN epoch_keys.reconstruct epoch1 ML-KEM/customer [0,1,2]: ok=False (EpochLifecycleError: epoch 1 is BURNED; reconstruction refused)
POST-BURN epoch_keys.backup_epoch epoch1 customer: ok=False (EpochLifecycleError: epoch 1 is BURNED; backup_epoch refused)
POST-BURN epoch_keys.refresh epoch1 ANCHOR/customer: ok=False (EpochLifecycleError: epoch 1 is BURNED; refresh refused)
POST-BURN open predecessor envelope: ok=False (OpenFailed: ERR-OPEN-FAILED)
CONTROL post-burn reconstruct epoch2 ANCHOR/customer: ok=True (secret returned)
REPRO RESULT: DEFECT ABSENT — all post-burn epoch-1 material paths refused; epoch 2 unaffected
```

**Summary** (`evidence/proof-c/summary.json`):

```json
{
  "POS_positive_control": {
    "failed_as_required_or_passed": true,
    "detail": "open_envelope returned exact payload (93 B)"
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
```

### A.4 Proof D — measurements (summary tables; raw data in the bundle)

Environment: AMD EPYC 9D25 126-Core Processor, 4 vCPUs visible, load at start [7.93359375, 5.9375, 2.70166015625]; backend REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192); 10 repetitions per cell after 2 warm-ups; timer `time.perf_counter_ns`. Three runs were kept: Run 1 (heavily contended, preserved as honesty evidence), Run 2 (primary, reproduced below), Run 3 (confirmatory). Latency medians on this shared machine are upper bounds.

```json
{
 "1024": {
  "payload_bytes": 1024,
  "seal": {
   "n": 10,
   "median_ms": 18.7278,
   "min_ms": 16.4761,
   "max_ms": 63.1321,
   "mean_ms": 27.7275
  },
  "envelope_bytes": 11519,
  "overhead_bytes": 10495,
  "overhead_pct_of_payload": 1024.9023,
  "open": {
   "n": 10,
   "median_ms": 47.2187,
   "min_ms": 25.3725,
   "max_ms": 94.8306,
   "mean_ms": 53.4224
  },
  "rewrap": {
   "n": 10,
   "median_ms": 78.2307,
   "min_ms": 42.2636,
   "max_ms": 145.4534,
   "mean_ms": 73.8022
  },
  "successor_envelope_bytes": 11519,
  "passport_stub_bytes_in_envelope": 32,
  "passport_seal_entry_json_bytes": 475
 },
 "16384": {
  "payload_bytes": 16384,
  "seal": {
   "n": 10,
   "median_ms": 17.002,
   "min_ms": 16.5572,
   "max_ms": 56.3925,
   "mean_ms": 27.3554
  },
  "envelope_bytes": 26879,
  "overhead_bytes": 10495,
  "overhead_pct_of_payload": 64.0564,
  "open": {
   "n": 10,
   "median_ms": 29.6587,
   "min_ms": 24.9095,
   "max_ms": 76.0118,
   "mean_ms": 41.9675
  },
  "rewrap": {
   "n": 10,
   "median_ms": 71.0573,
   "min_ms": 43.0885,
   "max_ms": 82.9367,
   "mean_ms": 66.6127
  },
  "successor_envelope_bytes": 26879,
  "passport_stub_bytes_in_envelope": 32,
  "passport_seal_entry_json_bytes": 475
 },
 "262144": {
  "payload_bytes": 262144,
  "seal": {
   "n": 10,
   "median_ms": 17.8495,
   "min_ms": 17.6198,
   "max_ms": 45.3344,
   "mean_ms": 23.2785
  },
  "envelope_bytes": 272639,
  "overhead_bytes": 10495,
  "overhead_pct_of_payload": 4.0035,
  "open": {
   "n": 10,
   "median_ms": 47.5266,
   "min_ms": 25.7645,
   "max_ms": 73.987,
   "mean_ms": 48.0546
  },
  "rewrap": {
   "n": 10,
   "median_ms": 71.3323,
   "min_ms": 43.3078,
   "max_ms": 92.5388,
   "mean_ms": 65.7078
  },
  "successor_envelope_bytes": 272639,
  "passport_stub_bytes_in_envelope": 32,
  "passport_seal_entry_json_bytes": 475
 },
 "1048576": {
  "payload_bytes": 1048576,
  "seal": {
   "n": 10,
   "median_ms": 23.8371,
   "min_ms": 21.4183,
   "max_ms": 55.9802,
   "mean_ms": 31.793
  },
  "envelope_bytes": 1059071,
  "overhead_bytes": 10495,
  "overhead_pct_of_payload": 1.0009,
  "open": {
   "n": 10,
   "median_ms": 27.4363,
   "min_ms": 27.0253,
   "max_ms": 57.5417,
   "mean_ms": 38.4087
  },
  "rewrap": {
   "n": 10,
   "median_ms": 73.5699,
   "min_ms": 45.523,
   "max_ms": 98.9322,
   "mean_ms": 71.9498
  },
  "successor_envelope_bytes": 1059071,
  "passport_stub_bytes_in_envelope": 32,
  "passport_seal_entry_json_bytes": 475
 }
}
```

Overhead decomposition (measured by parsing an envelope and summing its wire fields): {"magic_plus_version_unframed": 6, "profile_framed": 9, "slot_map_framed": 5, "object_id_framed": 36, "epochs_framed_total": 24, "ct_1_mlkem768_framed": 1092, "ct_2_hqc192_framed": 8982, "anchor_commitment_framed": 52, "params_framed_total": 25, "param_values": {"1": "ML-KEM-768", "2": "HQC-192"}, "nonce_b_framed": 16, "stub_framed": 36, "wrapped_dek_framed": 52, "body_ciphertext_framing_plus_gcm_tag": 20, "body_digest_framed": 52, "header_hash_framed": 52, "tag_framed": 36, "slot4_annex_len": 0, "ct_1_raw_len": 1088, "ct_2_raw_len": 8978, "body_ciphertext_raw_len_at_this_size": 1040, "overhead_sum_from_fields": 10495}

### A.5 Proof E — anchoring (full outputs)

**Interim manifest: stamp + verify attempts (complete log, including the first attempt's tooling failure)** (`evidence/proof-e/output.log`):

```text
=== tool versions ===
which ots (system PATH): absent on PATH
ots used: /home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/.venv/bin/ots
v0.8.0
opentimestamps 0.5.0
opentimestamps-client 0.8.0
Python 3.12.3
=== STEP: ots stamp BANKING-EVIDENCE-MANIFEST.json ===
2026-12-08T02:47:23Z
Submitting to remote calendar https://a.pool.opentimestamps.org
Submitting to remote calendar https://b.pool.opentimestamps.org
Submitting to remote calendar https://a.pool.eternitywall.com
Submitting to remote calendar https://ots.btc.catallaxy.com
STAMP_EXIT_CODE: 0
total 24
-rw-rw---- 1 root nogroup 2056 Dec  8 02:47 BANKING-EVIDENCE-MANIFEST.json
-rw-rw---- 1 root nogroup  532 Dec  8 02:47 BANKING-EVIDENCE-MANIFEST.json.ots
-rw-rw---- 1 root nogroup 2928 Dec  8 02:47 build_banking_manifest.py
-rw-rw---- 1 root nogroup  559 Dec  8 02:47 output.log
-rw-rw---- 1 root nogroup 5335 Dec  8 02:47 precedent-979115-verify-output.log
=== ots info ===
File sha256 hash: 6cbd2e7fc2b78fb121ee8e6e8a84d8fd53fdf4f916a4b4a24bfc072a4778dd66
Timestamp:
append df2a880718c45185aa9cf2702ac8de42
sha256
 -> append 555ba52f1206ac25
    sha256
    append a610d3ce734881b681f2a21c35dcf5b2f56742c4696545522078cb06881f7dfc
    sha256
    prepend 96a3cde612d138ce52b9fc6a8148c20a180a699fe498d50b9e8baf0670e7d61d
    sha256
    append 09f5a5f60d04997f2f67568bd02f4fd0
    sha256
    append 8a7da6aff0d93967c83440fa69c2848474b4398070689f0fe06797fc5eb32faa
    sha256
    append 2858242e18ab450e6f75282c392de385ee1c78099b13eb4dd5eb09d86d905460
    sha256
    prepend 6b176fc0
    append eae2efec7404894d
    verify PendingAttestation('https://bob.btc.calendar.opentimestamps.org')
 -> append b9248d71ead45321
    sha256
    append 0f67dbce332018cfd223ccf5ef687c96fa091eb189096e9d826bfa5e6adcaa00
    sha256
    append 3a8f23dd912116fa577d5b655f1d91ad
    sha256
    append cde73580de0a7c0ccd9c0cf078e7f7d1a0a9a4c10b92e477b8fb63b56f753ca7
    sha256
    append 59363d99883472d826e6d725cae9545e6992463fc277edc4b43342ab710cf8b0
    sha256
    prepend 6b176fc0
    append e88407c39d1fa81d
    verify PendingAttestation('https://alice.btc.calendar.opentimestamps.org')

INFO_EXIT_CODE: 0
=== ots verify (expected: pending) ===
Traceback (most recent call last):
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/.venv/bin/ots", line 8, in <module>
    sys.exit(main())
             ^^^^^^
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/.venv/lib/python3.12/site-packages/otsclient/ots.py", line 34, in main
    args.cmd_func(args)
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/.venv/lib/python3.12/site-packages/otsclient/cmds.py", line 527, in verify_command
    if not verify_timestamp(detached_timestamp.timestamp, args):
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/.venv/lib/python3.12/site-packages/otsclient/cmds.py", line 424, in verify_timestamp
    upgrade_timestamp(timestamp, args)
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/.venv/lib/python3.12/site-packages/otsclient/cmds.py", line 332, in upgrade_timestamp
    upgraded_stamp = get_timestamp_within(calendar, commitment, args.timeout)
                     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/.venv/lib/python3.12/site-packages/otsclient/cmds.py", line 254, in get_timestamp_within
    raise exp
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/.venv/lib/python3.12/site-packages/otsclient/cmds.py", line 241, in get_timestamp_async
    results.put((calendar.get_timestamp(commitment, timeout=timeout), None))
                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/.venv/lib/python3.12/site-packages/opentimestamps/calendar.py", line 109, in get_timestamp
    with _opener.open(req, timeout=timeout) as resp:
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/lib/python3.12/urllib/request.py", line 515, in open
    response = self._open(req, data)
               ^^^^^^^^^^^^^^^^^^^^^
  File "/usr/lib/python3.12/urllib/request.py", line 532, in _open
    result = self._call_chain(self.handle_open, protocol, protocol +
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/lib/python3.12/urllib/request.py", line 492, in _call_chain
    result = func(*args)
             ^^^^^^^^^^^
  File "/usr/lib/python3.12/urllib/request.py", line 1392, in https_open
    return self.do_open(http.client.HTTPSConnection, req,
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/lib/python3.12/urllib/request.py", line 1348, in do_open
    r = h.getresponse()
        ^^^^^^^^^^^^^^^
  File "/usr/lib/python3.12/http/client.py", line 1457, in getresponse
    response.begin()
  File "/usr/lib/python3.12/http/client.py", line 336, in begin
    version, status, reason = self._read_status()
                              ^^^^^^^^^^^^^^^^^^^
  File "/usr/lib/python3.12/http/client.py", line 305, in _read_status
    raise RemoteDisconnected("Remote end closed connection without"
http.client.RemoteDisconnected: Remote end closed connection without response
VERIFY_EXIT_CODE: 1
=== hashes ===
6cbd2e7fc2b78fb121ee8e6e8a84d8fd53fdf4f916a4b4a24bfc072a4778dd66  BANKING-EVIDENCE-MANIFEST.json
15f63058358c560a4212684a45aa2cd819fea6dcd26de3e4882b86aabc2594c4  BANKING-EVIDENCE-MANIFEST.json.ots
=== ots verify SECOND ATTEMPT (first attempt crashed with RemoteDisconnected - see above, retained verbatim) ===
Calendar https://bob.btc.calendar.opentimestamps.org: Pending confirmation in Bitcoin blockchain
Calendar https://alice.btc.calendar.opentimestamps.org: Pending confirmation in Bitcoin blockchain
VERIFY2_EXIT_CODE: 1
```

**Precedent verification — `ots info` decode of the block-979115 artefacts** (`evidence/proof-e/precedent-979115-verify-output.log`):

```text
=== ots info PRECEDENT ===
File sha256 hash: 0ebeb56c4edd38cb153e18bdd879da7cd0a7f15e9a1265269448251124853585
Timestamp:
append d6feea443fa907d47bc9d20667560fcf
sha256
 -> append 201905a493cf958e4904a5da611e3fdb
    sha256
    prepend 271936ae724e971c91687e6862080e55cf22b317a23ea9fe05df64e4eb886f02
    sha256
    append ca42ec73253ae3bbc197e0267f8f1cb018411469fe9404c417d60264629b3b7c
    sha256
    append 18d3eb339d550328be607446281ba4630a1713f38c4770a55525785fa4027722
    sha256
    prepend eb2a12e532ffb86bb0bb0e5fcf1df7b415c1034ece972a1e756f0e5aea2e996d
    sha256
    prepend 6b16330a
    append 0009916b368aada4
    verify PendingAttestation('https://finney.calendar.eternitywall.com')
 -> append aa5926a414b4731c8e3aedae460edb1c
    sha256
    prepend f798c20dd26b851797f32a1ebbfd6196d969db2aab6f72959af6563738c50081
    sha256
    append 65f73b92cfc8bd7d5fdae11872b94089e580fd541aeab2128acd779bb31f2d84
    sha256
    prepend 794bc210c9393cffdae60097871b4ef7c9e9d363eef36a84b419d8e601ed83d9
    sha256
    prepend 6b16330a
    append a4e110402958f52c
    verify PendingAttestation('https://btc.calendar.catallaxy.com')
 -> append c9fe41b819ad02ef
    sha256
    append d886ccfa0297fd1e8dcc51f179f0942c355b5a255a4dc877654e6f8a815d87b3
    sha256
    append 4693369452344182580ce63ed756caf9
    sha256
    prepend 2b428fcf87ca901851bf1df4ca9acc08508a657eea7ccaeeec5d3fcbbc6da15d
    sha256
    append 82e3dd5d119de2855060d05e29af059265fd04a2edc29c09bcd749361bd479a7
    sha256
    append b893848566904985e0bbde35bb11eb01f7932cf7fc9a8de2ba0ddce986b94c56
    sha256
    prepend 6b16330b
    append 37cef8b5e6b059e0
    verify PendingAttestation('https://bob.btc.calendar.opentimestamps.org')
    sha256
    prepend 774342cb46601a7c46aaa95d90e79f115700f4428cef24ef5bf2de0031893af9
    sha256
    append 4c8d5191482269d12d78b665e5fafaee72d178cb6cdfd4761c914dfae84268ee
    sha256
    prepend f5e93420dc0afdb11d6870abdee54206d64abf067a43600273b48f6680d3725d
    sha256
    append 43e9cde413157d076358a07d715d35e44899599e3b2504cba4fb8fbd1bd8e3df
    sha256
    prepend 61aa4c1d6b8845c10c798e6c14b9721eccc574e9f4477082b1fd28567d15ca28
    sha256
    append d979f71e6194cddfa462787be6c9b6161fb89c33dc548c0c5942676ea6e7b1de
    sha256
    prepend 8ed010cf0428dc7b94a626d6a6a7924ff0f558a758c45ee9a08f82f1399b7d3c
    sha256
    append 8c4d624429fc8b155b38e6bb44b0977f265c53d69168dab94551d77b2c7a05a0
    sha256
    prepend 423b68bdab580af895a2e84777a409736daac740fc9071164a2a7865776c29f4
    sha256
    append 268ff143989d40f97398a8d1b4e4d2d34ed3a8e705431811345f46f57d394ef5
    sha256
    prepend d135d0d7b7d18fcc08ecae5035ee1f233715e83c732942189bd33a24ad1322a7
    sha256
    prepend 6a887ddca8de4b613c7c2c3105caab548349fe16b99a2eb183efb338fdfe25c8
    sha256
    append b54dd4b1c18f53a71b106f41674595640f7d6549e5bec735e3c5a50d2e9a425a
    sha256
    prepend 0100000001638012191547ee83c92c4437a4e5342dfcb702535b8d1313108e09951e88a7a20000000000feffffff02b53d000000000000160014693d83d0b68ed29e7f86d4d2fc619aca069e13600000000000000000226a20
    append aaf00e00
    # Transaction id 836a1d7ce8373e80a533f22902110f0e1a106e7f15687cfe47b5f7af0ce47df5
    sha256
    sha256
    prepend 2cf82ce9048d501693cf4590b3b24c4deb830acaef4d0e54049cb04c371f6c1b
    sha256
    sha256
    prepend 7d13694221fb80bbd131553575bc7d992f3c54092713b57ac283061fadcab8e8
    sha256
    sha256
    prepend bf928d110fc6dabf28131c27a15721284e7ff0b2209ee0adf9d90e87964e995d
    sha256
    sha256
    append d2feb51e59ff80cacc7b53773e8ea292faef6ebfbbbe534945e7937a44c80316
    sha256
    sha256
    prepend 7a1ae35c58917fc33e3a5d98247fb34daca9ec3d59b8bc2e179ec679e463e840
    sha256
    sha256
    append 5084db53074eb813d7976d16107e1994bad1d1373ab50fa8214f38f1d2423af1
    sha256
    sha256
    prepend adef95e9b6cc0b7cb36ff27ebb42bed8e79d61e1c87caf788922cd8c11a7d7bf
    sha256
    sha256
    prepend c830f1eddc3c595073aef4ebdb81aa4184824b28c3faf2ac17be89948ca57156
    sha256
    sha256
    append 91b31683359ebab90477b7c85f1d60804cb1f1895c84753c59132d5b43673a46
    sha256
    sha256
    append 3e7ee5e93fffbd53ec5de44ca70146223b014c6f5142dec46f023978f93f5589
    sha256
    sha256
    prepend e9faf80b3c9772237a89de8c7a020c45f3b69e36ca81036cee581cb800031dbe
    sha256
    sha256
    verify BitcoinBlockHeaderAttestation(979115)
    # Bitcoin block merkle root ae82b2693663868fd8efc1a9522c56a6db1a4dfe451a1ea4d111f6eb8a54909d
 -> append f22e7fb9e86282c1
    sha256
    append dc55fddf1d177a0ba570a472a9e5a68eefdf08f2e478a5609dfecda5d00f649f
    sha256
    prepend d1652109bdc28e44161bb697347cd078714412f946d63a3aebc98b2f06fb2fb0
    sha256
    append 75788be4cd7c7dc13f07661cc5487559
    sha256
    prepend ee39be2dc1e46a7ad366d781fe0b94758733021b10b82805aab45f5195c4e109
    sha256
    append 712d7f4c1e79781f827a2102689d96856dd2e3c6ca702d2fbbca7f214e9ed917
    sha256
    append 3d852ef8d01dcf18b4e14cef2cc3d0aa1681cade324bffe3a961ebc85d5471d2
    sha256
    prepend 6b16330b
    append a7b062d1673d597d
    verify PendingAttestation('https://alice.btc.calendar.opentimestamps.org')

INFO_EXIT_CODE: 0
=== ots verify ===
Could not connect to Bitcoin node: Cookie file unusable ([Errno 2] No such file or directory: '/home/hatch/.bitcoin/.cookie') and rpcpassword not specified in the configuration file: '/home/hatch/.bitcoin/bitcoin.conf'
VERIFY_EXIT_CODE: 1
```

**Final evidence manifest: stamp submission** (`evidence/proof-e/stamp-final.log`):

```text
Submitting to remote calendar https://a.pool.opentimestamps.org
Submitting to remote calendar https://b.pool.opentimestamps.org
Submitting to remote calendar https://a.pool.eternitywall.com
Submitting to remote calendar https://ots.btc.catallaxy.com
```

The final manifest (`evidence/proof-e/FINAL-EVIDENCE-MANIFEST.json`, SHA-256 `4cdce11830362da2ef4f8f5f1b0236411e96631b262f1402aeb5b1793d6d11c9`) was submitted to four OpenTimestamps calendars; at submission its proof decoded to `PendingAttestation` branches — **calendar-attested / Bitcoin-PENDING**, and no block height was claimed for it then. Both stamps have since been upgraded and are now **CONFIRMED in Bitcoin block [979233](https://mempool.space/block/979233)** (2026-12-08 03:26:01 UTC) — see the upgrade record below. The block-979115 precedent is a different, earlier manifest, verified by decoding above; this machine has no local Bitcoin node, so the heights here are established by the decoded attestations and a public-explorer cross-check, not by a node-backed `ots verify`.


**Upgrade and confirmation — both stamps** (`evidence/proof-e/upgrade-verify.log`):

```text
=== PROOF E UPGRADE AND VERIFICATION — 2026-12-08 (post-submission) ===

Original submissions: interim manifest stamped 2026-12-08T02:47:23Z (see
output.log); final manifest stamped 2026-12-08 ~02:51Z (see stamp-final.log).
Original pending proofs:
  BANKING-EVIDENCE-MANIFEST.json.ots — 532 B, SHA-256 15f63058358c560a4212684a45aa2cd819fea6dcd26de3e4882b86aabc2594c4, PendingAttestation branches only, no Bitcoin attestation.
  FINAL-EVIDENCE-MANIFEST.json.ots   — 632 B, SHA-256 5b7dd5ffb3e5c9dabc18ad5540a9fe4f720e042c79db5890b65d386e33047baa, PendingAttestation branches only, no Bitcoin attestation.

--- ots upgrade ---
Both proofs were upgraded with the OpenTimestamps client once the
calendars' aggregation transactions had accumulated six confirmations.
In each proof the bob calendar branch now resolves to a Bitcoin block
header attestation; the remaining calendar branches remain
PendingAttestation in the upgraded proofs. One Bitcoin attestation is
sufficient.

--- sha256sum (after upgrade) ---
6cbd2e7fc2b78fb121ee8e6e8a84d8fd53fdf4f916a4b4a24bfc072a4778dd66  BANKING-EVIDENCE-MANIFEST.json
69e3a64a9ebeb4d93abccec39d5301daeb804097e481a3ccca3ed98ea202e2c2  BANKING-EVIDENCE-MANIFEST.json.ots (1,535 B)
4cdce11830362da2ef4f8f5f1b0236411e96631b262f1402aeb5b1793d6d11c9  FINAL-EVIDENCE-MANIFEST.json
fecbfff62cf0bad368b463e0c6fef2f658590cec950443f643ca15cedc80d8c9  FINAL-EVIDENCE-MANIFEST.json.ots (1,635 B)

--- ots info BANKING-EVIDENCE-MANIFEST.json.ots (full decode, upgraded proof) ---
File sha256 hash: 6cbd2e7fc2b78fb121ee8e6e8a84d8fd53fdf4f916a4b4a24bfc072a4778dd66
Timestamp:
append df2a880718c45185aa9cf2702ac8de42
sha256
 -> append 555ba52f1206ac25
    sha256
    append a610d3ce734881b681f2a21c35dcf5b2f56742c4696545522078cb06881f7dfc
    sha256
    prepend 96a3cde612d138ce52b9fc6a8148c20a180a699fe498d50b9e8baf0670e7d61d
    sha256
    append 09f5a5f60d04997f2f67568bd02f4fd0
    sha256
    append 8a7da6aff0d93967c83440fa69c2848474b4398070689f0fe06797fc5eb32faa
    sha256
    append 2858242e18ab450e6f75282c392de385ee1c78099b13eb4dd5eb09d86d905460
    sha256
    prepend 6b176fc0
    append eae2efec7404894d
    verify PendingAttestation('https://bob.btc.calendar.opentimestamps.org')
    sha256
    prepend 6161677de23d297dc982037467503c62753bc68f9a62d29b1ecc904b633969e4
    sha256
    prepend 318892d0538268a9ccc04fe1cfe9654c27c98ce7c12cd29d6a4ed4c3c61ad8d2
    sha256
    append 51c651f14db3da5b410b9be3ee81715ab65dcd31336e8e6f5204c6f9d223a599
    sha256
    append 601bb3f46b1c033a232530b8ea5a0d6ae8a2eeb120be973997c2686c8948c4be
    sha256
    prepend 97343a3f2c8a6c41cc4c81b3857dfa25817eb6ee467e846a3f7ea4912d20f797
    sha256
    prepend d84f7515b8c4416cd0f5b3a6292b239c5e21d3797a0342bd0068f7ff1d9c861e
    sha256
    append 53139e46019586058bc5efdbfb436dab66e779f57642eb9e470766c97a1033e2
    sha256
    append a5717ed1d54dc9f48b19a6b338ac03197306bce55b0343a1001c4f01b82410a6
    sha256
    prepend d7d0db00d328171a58cf83bd98b9f36ea219b003149e67ce2ad2615fe8bf50d5
    sha256
    prepend 400da9b76e17fffbee12f0ebfa85a57fc796d0b1c3431ea81f8052646c3821af
    sha256
    append 0aab869566ddcb9412729211ebf6071d934f106e5f0c53a2ab54960898783d02
    sha256
    prepend 0100000001e4833cd8661b1ad47ead6584253948487f5fd6fbbb2ff06c61101628cb42fa130000000000feffffff02aa3c0000000000001600144b445b08c41f9a8e4ee4a45162525591540f562e0000000000000000226a20
    append 1ff10e00
    # Transaction id 9764a1f2612272c86ad273644449e83d40748ce4061001df6a33c4fa268f51c3
    sha256
    sha256
    prepend 2305a9650ac26cc0d46e3aa1df590699d6a3454aa0320ca8c89288c52fc38bd8
    sha256
    sha256
    prepend f8ebe5f5efd65b1ff93d25b996c2f6c1560fb242b6e6d14659bc96d62a9af9be
    sha256
    sha256
    append f1815cf50c789ef61cb358bdca22bc448b380b4a0dcd9adbb43e866a26d5c46a
    sha256
    sha256
    prepend 5c25f3a70f3393f3a16dd865b32124609cb5d6b13fcd1dbcd686f37ddf4ea476
    sha256
    sha256
    append e0cb529d5550fcb534b77daeae79c7cc58df90a644918467ada07d784f9785db
    sha256
    sha256
    append 2246dac7e87d8814e9892485199299abb814b9a8cda89330dfda8e238059d043
    sha256
    sha256
    prepend d476f40738a0db501ea8c4eb6248f4d39fd094177dc2d5afad6f9d070f9e856b
    sha256
    sha256
    prepend 0a3cf7d5ec310de9908438aaf2c5f7c9cf1885d1be422537d7d476202520287b
    sha256
    sha256
    append 970c55e90cd4c961166b82a63625ce2350166b2d93a05b1b0fc882ce2b293b79
    sha256
    sha256
    append 933c6b7970999674e49aa974d0d095bd2c5828f3d8c7570571baeb4c5bc27f9b
    sha256
    sha256
    append 399542369518559d7f5f2fc343ebf74537cac1b67704660d53fb9a47049d5f6b
    sha256
    sha256
    append a7f9e499a051a767e4a1ce479652dabca851d9ae10374dd9e5ebdd84d1ca599f
    sha256
    sha256
    append 2585b780e6d8ef1a45e049121ec8a634b8863729d189cc3ce4725c6064ef7576
    sha256
    sha256
    append 6c4709632ebd7718718d24e4217822ba58ab9a469423b0e2d85b25ba639378d6
    sha256
    sha256
    verify BitcoinBlockHeaderAttestation(979233)
    # Bitcoin block merkle root 7d5af457eb9a457b2997adfbde25c8bf637106f8def8a9479b6805198db5a4c2
 -> append b9248d71ead45321
    sha256
    append 0f67dbce332018cfd223ccf5ef687c96fa091eb189096e9d826bfa5e6adcaa00
    sha256
    append 3a8f23dd912116fa577d5b655f1d91ad
    sha256
    append cde73580de0a7c0ccd9c0cf078e7f7d1a0a9a4c10b92e477b8fb63b56f753ca7
    sha256
    append 59363d99883472d826e6d725cae9545e6992463fc277edc4b43342ab710cf8b0
    sha256
    prepend 6b176fc0
    append e88407c39d1fa81d
    verify PendingAttestation('https://alice.btc.calendar.opentimestamps.org')


--- ots info FINAL-EVIDENCE-MANIFEST.json.ots (full decode, upgraded proof) ---
File sha256 hash: 4cdce11830362da2ef4f8f5f1b0236411e96631b262f1402aeb5b1793d6d11c9
Timestamp:
append 05a0dd042a856cf6298dc4df793763c7
sha256
 -> append 2a29a47d4830befe
    sha256
    append 325af711e1ac939ef745191539e9ec93
    sha256
    prepend 98915de3d52715098a6727ccdadb4c14fec1ed993c8f40a6c65d93b5bc88f1cb
    sha256
    append 20976213aae89022520d9f0a14e0cc9b008bda43b755ae0c43e778988161c82c
    sha256
    append 1a2c043b67c21662d42b8183df473e2715a7ec5949dbb08fd238bd0a55d35400
    sha256
    prepend 6b1770a7
    append 297f1ac1b9e81122
    verify PendingAttestation('https://bob.btc.calendar.opentimestamps.org')
    sha256
    prepend ca01c4a74c22ddb7126055eab103f6a8ee04dfe39e4bd1aaba33e5906afec8f8
    sha256
    append 0fe56e8d408c47cc7d7d6b6f8270c381b5c0306c0ba0f62da58f7aef714c7007
    sha256
    append fadd770b2368eb9d6a61e6ac8cff0c8c0aa5e558fb894cb4304aa93795313836
    sha256
    prepend 00fd710220717371399c5bc55cac2f30730ca3cd8b152ad83c4130b8125a5832
    sha256
    prepend 77fe4419c240462cc63ef66a05a598d2ceffc2ce5f03bda6e4da5d49e535a98c
    sha256
    append db17d4dcd05cc80a34629cf3a3857126ce2278f496a563e4ec4c65ce14f65294
    sha256
    append ac5a40dfcd928f14786fcb377e274d9186968785d2f19cbc82849151d231d949
    sha256
    append 9753c42a52399a48220b5f1c72ca01822fc6e8147503b3309e3ea8ca0592aa2d
    sha256
    append 357ee0dafd6665ca0aa62bb1efcbb660a29b4c1bc45b48559b4a421de21f44af
    sha256
    append 6247540444e6e35bd82f0d83f7985d8e77f37b57e8403890ebf0c866a5dee309
    sha256
    prepend 1713cff107be8e372e7590821e76a506cc0205c3b4423da2c466e99f283a7b76
    sha256
    prepend 0100000001e4833cd8661b1ad47ead6584253948487f5fd6fbbb2ff06c61101628cb42fa130000000000feffffff02aa3c0000000000001600144b445b08c41f9a8e4ee4a45162525591540f562e0000000000000000226a20
    append 1ff10e00
    # Transaction id 9764a1f2612272c86ad273644449e83d40748ce4061001df6a33c4fa268f51c3
    sha256
    sha256
    prepend 2305a9650ac26cc0d46e3aa1df590699d6a3454aa0320ca8c89288c52fc38bd8
    sha256
    sha256
    prepend f8ebe5f5efd65b1ff93d25b996c2f6c1560fb242b6e6d14659bc96d62a9af9be
    sha256
    sha256
    append f1815cf50c789ef61cb358bdca22bc448b380b4a0dcd9adbb43e866a26d5c46a
    sha256
    sha256
    prepend 5c25f3a70f3393f3a16dd865b32124609cb5d6b13fcd1dbcd686f37ddf4ea476
    sha256
    sha256
    append e0cb529d5550fcb534b77daeae79c7cc58df90a644918467ada07d784f9785db
    sha256
    sha256
    append 2246dac7e87d8814e9892485199299abb814b9a8cda89330dfda8e238059d043
    sha256
    sha256
    prepend d476f40738a0db501ea8c4eb6248f4d39fd094177dc2d5afad6f9d070f9e856b
    sha256
    sha256
    prepend 0a3cf7d5ec310de9908438aaf2c5f7c9cf1885d1be422537d7d476202520287b
    sha256
    sha256
    append 970c55e90cd4c961166b82a63625ce2350166b2d93a05b1b0fc882ce2b293b79
    sha256
    sha256
    append 933c6b7970999674e49aa974d0d095bd2c5828f3d8c7570571baeb4c5bc27f9b
    sha256
    sha256
    append 399542369518559d7f5f2fc343ebf74537cac1b67704660d53fb9a47049d5f6b
    sha256
    sha256
    append a7f9e499a051a767e4a1ce479652dabca851d9ae10374dd9e5ebdd84d1ca599f
    sha256
    sha256
    append 2585b780e6d8ef1a45e049121ec8a634b8863729d189cc3ce4725c6064ef7576
    sha256
    sha256
    append 6c4709632ebd7718718d24e4217822ba58ab9a469423b0e2d85b25ba639378d6
    sha256
    sha256
    verify BitcoinBlockHeaderAttestation(979233)
    # Bitcoin block merkle root 7d5af457eb9a457b2997adfbde25c8bf637106f8def8a9479b6805198db5a4c2
 -> append c7ac33859fdb5432d9ff528a22407f61
    sha256
    append 3f473faa8df7a8dca20589e8cf9a1c1fa58cddb285f5444a5dc58e7c46164dd0
    sha256
    prepend 2dfed77ef5d226dbe4e2b9ee1dc32f559f73406a6b50608781c86003cf8d6b73
    sha256
    prepend 6b1770a6
    append 2b7bd9c06f8e1bcd
    verify PendingAttestation('https://btc.calendar.catallaxy.com')
 -> append dfa800c6becd53812cfd7deec443be34
    sha256
    append d0217c08d5b10c132ead757acfaa66789ce8defa7b17da66d1a230e654ea3fa6
    sha256
    prepend 93288b29ec381c10f5eeca6c12d7c344c07e9415c7556cc4ec82dd3b6af62895
    sha256
    prepend 5ef65516338bf849093a0e0eb73bbc8219678c08bc81897b0e68e6593aff5a9a
    sha256
    prepend 6b1770a6
    append a96e5dd1a79a8b42
    verify PendingAttestation('https://finney.calendar.eternitywall.com')


--- Independent cross-check against the Bitcoin blockchain (mempool.space API, fetched 2026-12-08) ---
GET https://mempool.space/api/block-height/979233
000000000000000000014a5bc36fd9c386764c52025042ebbf52b5b8f91568e5

GET https://mempool.space/api/block/000000000000000000014a5bc36fd9c386764c52025042ebbf52b5b8f91568e5
{"id":"000000000000000000014a5bc36fd9c386764c52025042ebbf52b5b8f91568e5","height":979233,"timestamp":1796700361,"tx_count":8619,"merkle_root":"7d5af457eb9a457b2997adfbde25c8bf637106f8def8a9479b6805198db5a4c2","previousblockhash":"000000000000000000009c2100143872cb7a98e39346c7caf04e27fa0c9a235be"}
Block time 1796700361 = 2026-12-08 03:26:01 UTC.
The block's merkle root equals the merkle root both upgraded proofs'
BitcoinBlockHeaderAttestation(979233) paths compute (see ots info
decodes above): 7d5af457eb9a457b2997adfbde25c8bf637106f8def8a9479b6805198db5a4c2.

GET https://mempool.space/api/tx/9764a1f2612272c86ad273644449e83d40748ce4061001df6a33c4fa268f51c3
confirmed: true, block_height: 979233, block_time: 1796700361 (the bob
calendar aggregation transaction named in both proofs' attestation paths).

GET https://mempool.space/api/tx/62bb86d8cc6c9a9ce0682a21c2777c49fefe933d6468be4d36430757f8bd94f8
confirmed: true, block_height: 979233, block_time: 1796700361 (the alice
calendar aggregation transaction; the alice branches of the upgraded
proofs remain PendingAttestation — the bob attestation is the one
carried in the proofs).

CONCLUSION: Proof E is CONFIRMED. Both evidence manifests — the interim
BANKING-EVIDENCE-MANIFEST.json (SHA-256 6cbd2e7f…d66) and its successor
FINAL-EVIDENCE-MANIFEST.json (SHA-256 4cdce118…d6d11c9) — carry a
BitcoinBlockHeaderAttestation in Bitcoin block 979233
(2026-12-08 03:26:01 UTC).
Block: https://mempool.space/block/979233
Bob aggregation tx:   https://mempool.space/tx/9764a1f2612272c86ad273644449e83d40748ce4061001df6a33c4fa268f51c3
Alice aggregation tx: https://mempool.space/tx/62bb86d8cc6c9a9ce0682a21c2777c49fefe933d6468be4d36430757f8bd94f8
```
