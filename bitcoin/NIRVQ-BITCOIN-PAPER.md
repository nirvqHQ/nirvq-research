# Sealing Bitcoin's Long-Lived Secrets: Post-Quantum Archive Protection for the Bitcoin Ecosystem, Without a Protocol Change

**NIRVQ Team**

*Pre-production system; an independent-review package has been prepared; it has never been sent and no firm has been engaged*

© kaveyjoe

---

## Abstract

Executed demonstrations show seal, open, and verification; header-only re-wrap with epoch rotation; expected failure under tampering and insufficient quorum; and measured overhead of 10,495 bytes (Annex P-29–P-33). Bitcoin's post-quantum debate concerns coins: signatures that a future quantum computer could forge. This paper concerns a different asset — the off-chain archives of Bitcoin operators: seed backups, root signing keys, and recovery material held by miners, custodians, and infrastructure providers. Its central claim is that the cipher was never the vulnerable part; the key lifecycle is. AES-256 retains roughly 128-bit security against quantum search and needs no replacement. What fails is everything around it: data keys wrapped under RSA or ECDH, keys derived from human passphrases, shares delivered and reconstructed in plaintext, and rotations that require decrypting the archive they protect. A copy harvested today can therefore be opened later, undetected, and no later action can recall that copy. We scope this claim narrowly: operators who must hold digital, replicated backups of seed-equivalent material or root signing keys, whose secrecy horizon plausibly exceeds twenty years [estimate] and whose compromise would be total, and who today rely on quantum-vulnerable wrapping or password-derived keys. For that set we present NIRVQ, an off-chain sealing construction — a diversified post-quantum envelope, threshold custody with simulated custodians on a single machine, header-only re-wrap migration that never decrypts the payload, and a provenance log designed for anchoring to Bitcoin (a precedent manifest anchor is confirmed in Bitcoin block [979115](https://mempool.space/block/979115); this paper's own Annex P-30 anchor is likewise confirmed, in Bitcoin block [979218](https://mempool.space/block/979218)) — requiring no protocol change. The system is pre-production; a burn is service-level invalidation only — material copied before a burn still opens pre-burn envelopes (Annex P-32, limit A09b); the failure proofs also found a post-burn reconstruction defect in the threshold service, which was fixed and re-proved before publication (Annex P-32, post-fix re-run); independent cryptographic review is pending; no production recommendation precedes it.

---

## 1. Introduction

Bitcoin's quantum problem is usually told as a story about coins. A sufficiently large, fault-tolerant quantum computer — a cryptographically relevant quantum computer, or CRQC — running Shor's algorithm would recover a private key from an exposed public key and spend the outputs it controls. That story is real, and Section 2 summarises it. But it is not the only quantum problem Bitcoin operators have, and it is not the one this paper is about.

Operators also hold archives. A mining company holds payout-wallet backups and firmware-signing keys. A custodian holds seed backups, descriptor backups, ceremony records, and compliance archives it must retain for years after an account closes. An infrastructure provider holds builders' individual release-signing key backups, whose compromise would be a supply-chain risk for verifiers who trust those builders' attestations. A Lightning node operator holds channel backups and watchtower data. None of this material is on-chain. None of it is protected by a soft fork. All of it, where it is held digitally, can be copied silently, today, by an adversary who cannot yet read it — and read later, when the cryptography around it fails. That failure mode has a name in the official guidance: harvest now, decrypt later.
This paper's first move is a concession, made before any claim of our own, because a reader who catches us avoiding it will discount everything that follows.

**AES-256 is not the problem.** AES is a symmetric cipher; it rests on no factorisation or discrete-logarithm assumption, so Shor's algorithm does not touch it. The best generic quantum attack is Grover's search, which leaves a 256-bit key with roughly 128 bits of effective security — and even that figure flatters the attacker, since Grover's iterations parallelise badly. NIST's post-quantum guidance states that applications can continue to use AES. An operator whose backup is AES-256 under a uniformly random key, held offline under threshold custody, never wrapped under a public-key scheme, and who owes no third party an audit of its history, does not need the system described in this paper. We say so plainly, and Section 5 repeats the concession class by class.
What fails, where it fails, is the key lifecycle around the cipher. Real backup systems cannot hand a human a raw 256-bit key and stop there. They wrap data keys under key-encryption keys, and when wrapped keys must leave a single hardware boundary — as recovery material routinely must — the wrapping is usually public-key: RSA or ECDH, both of which fall completely to Shor's algorithm. They derive keys from passphrases, whose entropy is what a human can remember, not 256 bits; the best large-scale measurement, Bonneau's study of roughly 70 million Yahoo! passwords (2012), found only about 20 bits against an optimal offline attack [estimate]. They deliver threshold shares over channels protected by the same public-key cryptography, and reconstruct the full secret in plaintext on one device at recovery. And when they rotate a key, they decrypt the archive to do it. A harvested copy of such a system is not a copy of strong AES ciphertext. It is a copy of a weak wrap, a weak derivation, or a future rotation waiting to be observed. The cipher was never the vulnerable part; the key lifecycle is.
That reframing defines the thesis, which we state in its deliberately reduced form. It is the only form of the claim this paper defends:

> **Reduced premise.** For the narrow set of operators who (i) must hold digital, replicated backups — physical-only custody is not operationally available to them — of (ii) seed-equivalent material or root signing keys (iii) whose compromise would be total and irreversible and whose secrecy horizon plausibly exceeds 20 years, and who (iv) today wrap those backups in RSA/ECDH-based envelope encryption or password-derived keys, there is a real, present-day exposure: a copy harvested now may be opened by a future CRQC (or, for password-derived keys, by classical cracking now), with no detection and no remedy after the fact. For that set, and that set only, migration to AES-256 with offline threshold-held keys — available today — or, once independently reviewed and production-ready, to a diversified post-quantum envelope with header-only re-wrap, is justified on precautionary grounds, without any claim about when a CRQC will arrive. All other data classes are adequately served by existing physical, symmetric, or integrity-only mechanisms until the timeline evidence changes.

Three contributions follow, sized honestly. First, a problem framing: the long-term cryptographic decay of an encrypted operator archive is a lifecycle problem that the existing Bitcoin post-quantum programme — correctly, given its remit — does not address, because that programme governs spending authorisation for coins. Second, a construction: a key-lifecycle system for data at rest, combining a diversified post-quantum envelope, threshold custody, header-only re-wrap migration, and a provenance log anchored to Bitcoin. Every primitive in that combination is established prior art; Section 10 says which, and where. Third, executed demonstrations: a proof annex (Appendix A, entries P-29 to P-33) recording what was actually run — together with what did not complete, and with the one defect the failure proofs found, its fix, and the re-run that proved the fix.
Two disclosures belong here, not in a footnote. The authors are the NIRVQ Team: the vendor of the system described. Vendor authorship is a reason to apply this paper's claim discipline more strictly, not an exception to it, and readers should weight the paper's judgement calls accordingly. And the system is pre-production: there is no independent cryptographic review of the full construction yet — a review package has been prepared, but no review firm has been engaged — and no production recommendation in this paper precedes that review.

> ### Claim discipline — how to read this paper
>
> Every substantive claim in this paper carries one of three evidence grades. The grade is part of the claim; removing it misquotes the paper.
>
> - **[demonstrated]** — Executed in a run whose artefacts, commands, and outputs are recorded in the Proof Annex (Appendix A). Cite the entry: e.g. "seal/open/verify passed [demonstrated — Annex P-29]". A [demonstrated] claim covers exactly the configuration, scale, and labels the annex entry records — no wider.
> - **[specified]** — A property of the design as written in the specification and reference implementation, **not** yet executed in the form claimed, or not yet independently reviewed. Most of §4 is [specified]. A [specified] claim is a commitment to be tested and reviewed, not a result.
> - **[estimate]** — A figure from an external source or model: CRQC timelines, exposed-BTC censuses, resource estimates, retention horizons, costs. Always printed with its source, date, and definition or range. An [estimate] is never averaged into a single headline number and never restated without its attribution.
>
> **Self-containment rule.** A claim counts as *proved* in this paper only if a reader can check it from the paper plus its evidence bundle alone — by hash recomputation, log consistency, and measurement recomputation from the annex entries, their artefacts, and their hashes. Anything whose checking requires the private NIRVQ repository, internal gate reports, or the authors' say-so is labelled **"asserted — not independently checkable"** wherever it appears, however plausible it is. Verifier labels are reproduced as recorded (including LOCAL, UNANCHORED, and NOT-EVALUATED); a pending anchor is pending; a simulated participant is simulated.
>
> The authors are the NIRVQ Team. Vendor authorship is a reason to apply this box more strictly, not an exception to it.

> ### Status & Limits — index of recurring caveats
>
> Pre-production system; an independent-review package has been prepared, it has never been sent, and no firm has been engaged; custodians are simulated on one machine; PKCS#11 is untested; G6 is opt-in and off by default, with its wired-CLI port pending; DD25-CC2 is deselected (see Section 4.1); ABSOLUTE is simulated and undeployed, with entropy from `os.urandom`; and this paper's own Annex P-30 anchor was PENDING at first writing and is now confirmed in Bitcoin block [979218](https://mempool.space/block/979218). These caveats are stated in full where they apply in Sections 4, 8, and 9; this index lists them once for reference.

The rest of the paper is organised as follows. Section 2 separates the coin problem from the archive problem. Section 3 fixes a threat model. Section 4 specifies the construction. Section 5 applies it to Bitcoin data classes — and concedes where existing practice already wins. Section 6 explains Bitcoin anchoring, in both directions. Section 7 summarises the executed demonstrations. Section 8 describes deployment and pilot design. Section 9 collects limitations and open problems. Section 10 positions the work against prior art, and Section 11 concludes — at the scope of the reduced premise, and no wider.


---

## 2. The two quantum problems for Bitcoin

### 2.1 The coin problem: signatures, exposure, and two kinds of attack

Bitcoin authorises spending with digital signatures, not encryption. Almost all outputs are controlled by a key pair on the curve secp256k1: a private key *d* and a public key *Q = dG*. ECDSA signs in legacy and SegWit outputs; Schnorr signatures (BIP-340) sign in Taproot outputs. Both rest on the same assumption — the elliptic-curve discrete logarithm problem — and both fall together: Schnorr is not a post-quantum upgrade over ECDSA. The best classical attack, Pollard's rho, takes roughly 2^128 operations for a 256-bit curve. Shor's algorithm (Shor, 1994) solves the problem in polynomial time on a CRQC, recovering *d* from *Q*; whoever recovers *d* can sign, and spend, indistinguishably from the owner at protocol level.
Shor's algorithm needs the public key as input, so the whole exposure question is *when the public key becomes visible*. Some output types expose it from creation: a pay-to-public-key (P2PK) output's script is literally the public key; bare multisig lists its keys in cleartext; a pay-to-Taproot (P2TR) output is a tweaked public key, visible from receipt by design — and solving the discrete logarithm for that tweaked key yields a key-path spend regardless of the output's script tree. Hash-committed types — P2PKH, P2WPKH, and script-hash outputs — hide the key behind HASH160 until the first spend reveals it; from that spend onward, every unspent output at a reused address sits behind a known key. Extended public keys, descriptors, and publicly shared signed messages are further, off-chain exposure routes no chain census can see.
The literature distinguishes two attack shapes. In a **long-exposure** attack, the key is already public and the attacker copies it today and runs Shor's algorithm whenever a CRQC exists, taking as long as early machines require; early, slow, expensive machines threaten only this class, so it is first at risk. In a **short-exposure** attack, the key is hidden until the owner spends, is revealed in the broadcast transaction, and sits in mempools until confirmation — a mean of roughly one block interval, about ten minutes [estimate]; stealing then requires a machine that is not only large but fast.
How much coin sits in the long-exposure class? We present the censuses only as attributed ranges with definitions and dates, because the spread between them is mostly definitional, and exposure is a census, not a loss forecast. Estimates range from about 1.92M BTC counting only structurally exposed output types (P2PK + P2MS + P2TR: Glassnode / Project Eleven, 1,915,211 BTC; CoinShares, February 2026, ~1.6M BTC counts P2PK only), to 7.12M BTC (35.4% of supply) when coins at reused addresses are included (Glassnode update, 10 November 2026; reuse-inclusive counts also include Chaincode Labs, May 2025, whose headline is a reuse-inclusive 20–50% range, Project Eleven, February 2026, and the ChainQuery UTXO walk, 6 December 2026; cf. BIP-361, "over 34% of all bitcoin", 1 March 2026) [estimate]. 
Resource estimates tell the same two-part story: the requirement is known within a falling range, and the arrival date is not. Roetteler et al. (2017) estimated roughly 2,330 logical qubits and about 1.26×10^11 Toffoli gates for one 256-bit discrete logarithm [estimate]. Webber et al. (2022) estimated roughly 13 million physical qubits for a one-day break and roughly 317 million for a one-hour break [estimate]. Babbush et al. (2026) reduced the estimates to at most about 1,200–1,450 logical qubits and under 500,000 physical qubits under stated assumptions, with roughly 9–23 minutes per key [estimate]; their circuits were validated by zero-knowledge proof and not published, so the figures are not independently reproducible from that paper. Publicly disclosed processors are on the order of a thousand physical qubits (Babbush et al., 2026; Gershteyn and Alber, 2026) [estimate]. Timeline forecasts are model output: Gershteyn and Alber (2026) model roughly a 1-in-6 chance of a CRQC by 2035, about 30% by 2040, and about 60% by 2050 [estimate]. Aggarwal et al.'s 2017 "as early as 2027" date did not materialise — a warning against quoting any single date as a clock.
Hashes and mining are not the story: Grover's algorithm gives only a quadratic speedup against SHA-256 and HASH160, and the cited analyses treat mining and hash-committed history as far less threatened than signatures, so a hash commitment still hides a public key usefully.

### 2.2 The archive problem: harvest now, decrypt later

The archive problem has a different shape. Its adversary does not need a CRQC today, does not race a mempool, and does not appear on any chain. The adversary copies. Official guidance describes the model directly: adversaries are already collecting encrypted data for future decryption (NSA, 2026). The confidentiality failure is therefore dated to the harvest, not to the eventual decryption — a copy taken today under RSA or ECDH wrapping is, for planning purposes, already exposed; only the reading is deferred.

Mosca's inequality (Mosca & Piani, 2022) organises the planning question without predicting anything: if *X* (the time data must stay secret) plus *Y* (the time migration takes) exceeds *Z* (the time until a CRQC), migration is already late. *Z* is unknown within decades (Section 2.1). But for the reduced-premise set, *X* is unusually long — a seed backup must stay secret for as long as the funds it restores exist — and that, not a forecast, is what makes the inequality bind. Official clocks should be read the same way: CNSA 2.0's exclusive-use dates of 2030 and 2033 (NSA, 2022; NSA FAQ v2.1, 2024) and NIST IR 8547's deprecation after 2030 and disallowance after 2035 [estimate — policy deadlines] are statements of institutional conservatism, not measurements of *Z*. CISA, NSA, and NIST (2023) urged inventory and prioritisation of long-lived data from August 2023.
Data at rest is structurally worse than data in transit for this threat. Copies multiply silently by design — replication is what a backup *is*.
Honesty requires the next sentence in the same paragraph as the threat. **No completed quantum harvest-now-decrypt-later case against a Bitcoin operator archive is publicly documented.** The record is classical analogues. The canonical one is LastPass (2022): vault backups were stolen and, on researchers' and prosecutors' accounts as reported by KrebsOnSecurity (2023, 2025), opened offline over the following years — more than USD 35 million across more than 150 victims by September 2023, and a theft of roughly USD 150 million alleged in a 2025 forfeiture filing, with seed phrases the common factor [estimate — as reported; attribution disputed by LastPass]. No quantum computer was involved. The lesson — seed-bearing material behind human passwords, in replicated cloud backups, is an offline-cracking target *today* — is the strongest present-day argument in this paper. Password-derived keys are not a future risk deferred until a CRQC. They are a current one.
Finally, the division of labour. A protocol change cannot reach the archive problem: consensus rules govern which blocks and transactions node operators accept; they cannot encrypt, re-wrap, recall, or destroy anything stored off-chain (Section 10 returns to the protocol landscape). Even a fast, successful post-quantum soft fork would protect only coins owners actively move, could not be retroactive for already-exposed keys, and would leave every already-copied archive exactly as exposed as it is today. Symmetrically — Section 3 makes it a formal non-goal — an off-chain sealing system cannot protect coins. The two problems need two kinds of work, on different timescales. This paper is only about the second.


---

## 3. Threat model

A threat model is useful only if it is narrow enough that later claims can be checked against it. This section defines the adversary, the assets, the assumptions, and — at the same length — what the construction does not attempt.

**Adversary.** We consider an adversary who can silently copy digital ciphertexts and wrapped keys today, without detection, and retain them indefinitely (the harvest of Section 2.2). The adversary may obtain a CRQC at an unknown future date, and may then break any RSA, ECDH, ECDSA, or Schnorr protection on material already copied. The adversary may be, or may recruit, an insider or former custodian holding partial material — some threshold shares, copied epoch key material, knowledge of procedures — but not a full authorised quorum acting through the service. And the adversary attacks classically, now: offline attacks against password-derived keys, endpoint compromise, and supply-chain compromise — the categories that dominate the documented incident record for Bitcoin infrastructure.
**Assets in scope.** Only the reduced-premise set: digital, replicated backups of seed-equivalent material — material whose assembly meets a spending threshold — and root signing keys, with secrecy horizons plausibly exceeding 20 years [estimate — horizon]. Everything else an operator holds is handled in Section 5, where most of it is conceded to simpler incumbents or placed out of scope. In particular, live signing keys in the hot path are not an asset of this system: NIRVQ is never in the signing path [specified].

**Assumptions, stated as assumptions.** First, at least one leg of the envelope combiner remains secret (Section 4.1); the combiner's general security is a conjecture pending independent review. Second, for ABSOLUTE, pad quality and pad secrecy hold (Section 4.5). Third, no copies exist of key material supposed to have been destroyed — a custody-history claim no operation in this paper can manufacture retroactively. Fourth — and this assumption currently does real work — the host is not compromised: the only custody topology verified on the project's internal tests runs separate custodian processes on one machine (Section 4.2), and root access to that host defeats the process boundary. Any deployment claim that forgets the fourth assumption misquotes this model.
**Non-goals.** The construction does not protect coins on-chain, and makes no claim to make Bitcoin transactions or signatures resistant to a quantum adversary. It does not defend the signing path or endpoints: if the machine presenting material for sealing is compromised, the material is compromised. It does not detect silent copying — copying bits is unobservable by construction; the design can at most detect certain *uses* of copied material, such as a canary share being presented (Section 4.6). And it does not guarantee availability against quorum loss or governance deadlock.
That last non-goal deserves emphasis. The envelope is defender-OR for confidentiality — an attacker must defeat every leg — but AND for liveness: lose a required leg, a quorum, or an epoch, and the envelope refuses to open. For a backup system, fail-closed and fail-destroyed are the same outcome to an owner who cannot convene a quorum. 


---

## 4. The NIRVQ construction

This section specifies the system at design level. Unless an annex citation says otherwise, every property stated here is [specified]: a property of the design as written in the specification and reference implementation, not yet executed in the form claimed, or not yet independently reviewed. Where a part has been executed, the grade and citation travel with the sentence.

### 4.1 The VAULT envelope and the NVQ4 combiner

The default tier, VAULT, seals an object under a random per-object data-encryption key (DEK). The payload is encrypted with AES-256-GCM under the DEK, with a per-object random nonce that is never reused under the same DEK. The DEK is wrapped by a combiner-derived key-encryption key (KEK):

> KEK = HKDF-SHA-384(ML-KEM-768 secret ‖ HQC-192 secret ‖ threshold anchor secret, with context binding)

All three inputs are required to derive the KEK. There is no subset fallback: an envelope presented with any leg missing, substituted, or downgraded refuses to open. The design intent is asymmetric in the way Section 3 described: confidentiality holds if at least one of the three legs remains secret, while opening requires all three legs, so liveness is conjunctive. That survival claim is graded as a specified construction whose security argument is a plausible conjecture pending proof or independent review (see Section 9.2). Because only the wrapped DEK changes in a re-wrap, the payload ciphertext is byte-identical across a re-wrap (Annex P-31).
The two KEM legs diversify hardness assumptions. ML-KEM-768 is standardised as FIPS 203 (NIST, August 2024). HQC-192 is a code-based construction that NIST selected in March 2025 as a backup KEM on a different hardness assumption; its FIPS standard is forthcoming, so HQC is *selected*, not standardised on par with ML-KEM, and the implementation used is the reference implementation in liboqs 0.16.0 [demonstrated — Annex P-29, P-33, as the backend label recorded in those runs]. The third leg, the anchor secret, is a 32-byte symmetric secret held under threshold custody (Section 4.2) on a separate custody path from the KEM shares.
The combiner's honesty limit must be stated where the construction is stated. NVQ4 is a bespoke combiner. The canonical result, Giacon, Heuer, and Poettering (PKC 2018) [GHP18], proves security for a parallel combiner whose core function is a split-key PRF; X-Wing (Barbosa et al., 2024) is a concrete, separately proved combiner for a different component pair. NVQ4 resembles their shape — it binds both KEM ciphertexts, parameter identifiers, epoch, and header hash into the derivation [specified] — but it is not an instantiation of either: it has three inputs, one of which is not a KEM, and it uses HKDF-SHA-384 where the theorems assume a split-key PRF. A bespoke construction does not inherit a theorem by resemblance. Whether HKDF-SHA-384 over the concatenated inputs is a split-key PRF in each position, whether the context encoding is injective, and whether confidentiality survives the break of *both* KEM families on the anchor alone (assumption A-EXT) are questions for independent review [specified]. The paper claims the design intent and the tested behaviour. It does not claim the theorem.
Implementation correlation is disclosed alongside the algebraic diversity. Both KEM legs are consumed through one library (liboqs 0.16.0), in one build, on one host in the current topology [asserted — not independently checkable]. "Two hardness families" describes the mathematics; "one C library, one build pipeline, one host" describes the deployed system. A memory-safety or randomness fault in the shared library would strike both legs at once.

The envelope also carries a Fujisaki–Okamoto validity checker with a budget of 1,000 invalid attempts per epoch, after which the epoch is quarantined [specified]; the budget figure is a design target that has not been measured at full count [not yet measured], and the budget is itself an availability lever, since exhausting it suspends the epoch.

The reference implementation's overall test-suite status, where it is mentioned in this paper, is stated in full: 2,584 tests passed and 0 failed in the post-test-debt full-suite run, with one disclosed exception — the DD25-CC2 seal/burn race test *hangs* (an underlying service deadlock, also present before the fix programme) and was deselected for that run [asserted — not independently checkable; recorded in the project's solution overview]. A hanging race test in a sealing service is not a cosmetic defect, and Section 9 carries it as such.

### 4.2 Threshold custody and the topology roadmap

Epoch keys are created by Pedersen distributed key generation with Feldman verifiable secret sharing, in dual sharings: a vendor sharing of 4-of-7 and a customer sharing of 3-of-5 in the verified configuration [specified]. Reconstruction is intended to require shares from two distinct sharings, not one interchangeable pool.
Custody is described as a five-stage roadmap, and the stages must not be blurred. **Stage 0**, in-process custodians, is historical: a deep review found that collapsing threshold custody into one process was the root cause of two Critical findings, and it was replaced [asserted — not independently checkable]. **Stage 1 — separate custodian processes on one machine**, communicating over Unix sockets with HMAC-framed, Ed25519-signed responses, is the only distributed topology implemented and, on the project's internal Gate A tests, verified today [asserted — not independently checkable: from the project's Gate A proof tests, 6/6, including fail-closed open after killing custodian processes so that the verified configurations — a vendor sharing of 4-of-7 and a customer sharing of 3-of-5 — could no longer be met, and recovery after restart; not an annex entry]. Stage 1 does not defend against host compromise. **Stage 2** (separate machines), **Stage 3** (separate administrative domains, with a multi-operator Passport log), and **Stage 4** (HSM-backed stores) are not built [specified]. Stage 4 exists as a seam: a PKCS#11 path that is configuration-only and untested against hardware or even SoftHSM; its only verified property is failing closed. The current `FileKeyStore` holds key material cleartext at rest under file permissions (0600) and is evaluation-only until Stage 4 lands.
Key persistence across restarts is governed by the G6 layer. By default, epoch keys are in-memory only: a service restart loses them, and old envelopes cannot open. G6 is an opt-in persistence mode — epoch material sealed under a per-epoch backup key-encryption key, itself 3-of-5 threshold-shared and never written to disk, with unwrap failing closed below quorum [specified]. G6 is **opt-in and off by default**, and its wiring into the production (wired) command-line service is a pending port; today it is available via the service API and base CLI. The Passport master key is not G6-persisted in the current build [asserted — not independently checkable]. An adopter must make the G6 decision explicitly. 
### 4.3 Header-only re-wrap migration

Archives outlive primitives. The naive migration — decrypt everything and re-encrypt it — is the highest-risk operation in a long-lived archive's life: an estate-wide plaintext window, typically run as an urgent ceremony in response to bad news. VAULT's migration avoids it. In a **re-wrap**, the payload ciphertext stays byte-identical and is never decrypted; only the envelope header changes, as the random per-object DEK is re-wrapped under a successor epoch or component set [specified]. Epoch/key rotation by exactly this mechanism is [demonstrated — Annex P-31]. What Annex P-31 does *not* demonstrate is a primitive swap: both epochs in that run used ML-KEM-768 and HQC-192 with identical parameter-set identifiers, and the current tree does not support swapping primitives or parameter sets in a re-wrap. Any sentence implying a demonstrated ML-KEM-to-successor migration is false.
Re-wrap has a hard limit. It is not retroactive: NIRVQ re-wrap does not protect already-harvested old envelopes — an adversary holding a pre-migration envelope copy attacks the old algorithm set. It also protects the wrapping, not the payload. If the DEK itself is compromised, or if AES-256-GCM is the component that falls, re-wrap cannot help: those cases require a full **re-seal** — decryption and re-encryption under a fresh DEK, run as a bounded ceremony with a real plaintext window [specified]. The vocabulary is load-bearing: *re-wrap* is header-only; *re-seal* has a plaintext window; the two are never synonyms.
Sequencing is governed by the **no-burn rule**: a successor envelope is verified before its predecessor epoch becomes eligible for burn (Section 4.6). Because a re-wrap exposes no plaintext, its false-positive cost is operational rather than catastrophic, which justifies a trigger-sensitive posture for component events; a full re-seal demands a higher bar. Cost is real and measured: a re-wrap at seed-backup scale took a median of 42.0 ms on the lightly loaded benchmark machine of Annex P-33, and roughly 100 ms per operation under load in an earlier programme measurement campaign at load average ≥5 [asserted — not independently checkable; discussed as a cross-check in Annex P-33, whose own samples are the 16.8/25.7/42.0 ms medians].
### 4.4 The Ciphertext Passport

Every sealed object carries a **Ciphertext Passport**: an append-only, hash-chained event log recording its lifecycle — seal, re-wrap, burn, revocation — folded periodically into Merkle checkpoints. A Passport bundle can be verified in a separate process, operator absent: chain integrity, countersignatures, Merkle inclusion, and envelope-to-log cross-checks [demonstrated — Annex P-29, for the local, unanchored configuration recorded there]. Its worked value is retrospective: if a primitive is revoked in some future year, an auditor can replay whether an object was migrated before or only after the public break of a construction it once relied on, and can check that a recorded re-wrap was header-only [log-supported — Annex P-31: bundle readers can confirm equal length and differing hashes, not extract the body].
The Passport's honesty limit is structural and is stated in-line wherever its value is claimed. The chain is keyed — an HMAC under an operator-held master key — so alone it proves internal consistency, not independent historical authenticity. Countersignatures are designed to narrow that gap; in the reference build, the custodians are simulated, the countersignature is a simulated 5-of-9 ML-DSA-65 multisignature of simulated custodians rather than a true threshold signature scheme, and the log is local and single-operator [demonstrated — labels as recorded in Annex P-29: LOCAL, UNANCHORED, simulated custodians]. External time-bounding comes from anchoring the checkpoints to Bitcoin (Section 6), with its own limits stated there.
### 4.5 The ABSOLUTE tier

ABSOLUTE is a separate tier for a narrow tranche of material, built on the one-time pad, with Wegman–Carter authentication. Its confidentiality is information-theoretic only under Shannon's hypotheses: a truly random pad, never reused, with pad secrecy and custody separation. Shannon (1949) proved perfect secrecy for the pad under those hypotheses — and proved that any perfectly secret system requires key entropy at least equal to the message entropy. Those hypotheses are not currently met in a deployed system: the depots are simulated and undeployed, and current entropy is the operating system's `os.urandom` — DRBG expansion from finite seed entropy — not an assessed quantum random number generator. The tier's confidentiality is therefore stated, every time, in its conditional form: **information-theoretic, conditional on pad quality and pad secrecy**. A computational message authentication code, a reused pad, or a pseudorandomly generated pad would silently reintroduce exactly the assumptions the tier exists to remove.

The fit argument is an asymmetry: pad cost scales with plaintext size; protected value does not. For bulk archives the pad is absurd. For a seed backup — hundreds of bytes to a few kilobytes controlling an entire estate [estimate — typical object sizes] — the ratio inverts: illustratively, 100 objects of 2 KB each consume 200 KB of pad in total [estimate — arithmetic on stated assumptions]. Section 5's decision rules keep the tier confined to objects where that inversion holds.
The tier's governance and gaps are part of its specification. A cumulative declared-value cap of USD 250,000 per estate is enforced in code, checked before pad reservation and persisted in a ledger [specified]. The cap governs *declared* value only: seals without a declaration fall outside the accounting (a documented, test-asserted behaviour [asserted — not independently checkable]), an operator can under-declare, and the cap is therefore a tripwire against drift, not a bound on protected value. The depot layout — five depots, one Shamir share of the pad material per depot, jurisdictional separation, code refusal of co-located or duplicate shares [specified] — is **a design, not a deployed network: the depots are not deployed**. The depot threshold is not specified in the design sources and is not assumed in this paper. Current entropy is the operating system's `os.urandom`, not an assessed quantum random number generator; that is an open production gap. Destruction of pad material and shares is attested, never provable. Section 8 accordingly excludes ABSOLUTE from any pilot recommendation; in this paper it is a research direction with a precise theorem and undeployed logistics, not a custody plan.
### 4.6 Governance, revocation, and burn

Three distinct operations are routinely conflated in systems of this kind; the construction separates them, and the paper keeps them separate.

**Primitive revocation** is a governance act: a curator-threshold artefact, validated against a pinned constitution (7-of-9 in the verified configuration [asserted — not independently checkable]), declares a component weakened or withdrawn. Incomplete artefacts are ignored by design. A revocation triggers governed re-wrap of affected envelopes (Section 4.3): the archive survives, migrated. A feed-act revocation blocking new seals in an epoch, and clearing to restore sealing, is [demonstrated — Annex P-31, step 12]. Governance authority in the demonstrations is exercised with simulated curators and, in parts of the programme, caller-asserted thresholds [specified — disclosure]; the logic is implemented, the independent authority is not yet real.
**Epoch burn** is termination. A 5-of-9 burn-board quorum, with signed, replay-bound votes, authorises it [specified — the design; in the reference build the threshold is caller-asserted, not independently held (Section 9.3)]; the service then destroys its live epoch material and, if G6 is enabled, deletes the persisted G6 entry in the same step, and thereafter refuses all operations under the epoch — including restore-through-service [demonstrated — Annex P-32, case F3, through the service]. Burn authorisation in those demonstrations is the tree's in-process simulated-curator procedure (evidence grade PROCEDURE-ONLY). Burn is **revocation plus service-level invalidation**. It is not erasure. Material copied before a burn, imported into a fresh store, still opens pre-burn envelopes [demonstrated — Annex P-32, limit A09b]: a burn destroys the service's own material, and cannot destroy copies it never controlled. Annex P-32's failure proofs found a defect in the build they first ran against: post-burn reconstruction of the anchor secret through the threshold service succeeded even though envelope opening through the service correctly failed, because the burn had not propagated to the threshold service's epoch record. That defect was fixed (burn outcomes now propagate to the threshold record and destroy its shares and backup keys at burn time) and the failure proofs were re-run against the fixed build: post-burn reconstruction is now refused, and Section 7.4 states the finding, the fix, and the re-run in full. Burn claims in this paper cover exactly the components the re-run exercised — no wider.
**Quarantine** is the reversible first response, distinct from both: exhaustion of the invalid-attempt budget (Section 4.1) or a canary event suspends an epoch, returnable only via attested operator review [specified]. The canary mechanism detects *use* of a canary share; a silent copy of an anchor share, never used, is undetected by construction — a property of copying bits, not a defect awaiting a patch, but one that means no sentence in this paper may claim that copying is detected.
The safeguards run in both directions, because a wrongful burn destroys an archive as surely as an attack does: quorum authorisation, replay-bound votes, separation of burn, curator, and custodian authorities, and quarantine as the reversible response before any irreversible one. A compromised coin key is neutralised by moving the asset on a public ledger; an archive's plaintext cannot move away from its copies. Archive protection therefore rests on threshold custody and honestly scoped revocation — there is no sweep transaction for a secret.


---

## 5. Applying NIRVQ to Bitcoin data classes

A construction specified in the abstract becomes honest only when it is applied class by class — and concedes, class by class, where the incumbent already wins. This section applies the tier mapping developed for this programme to eleven Bitcoin data classes. Two tiers are in play: VAULT (Section 4.1) and ABSOLUTE (Section 4.5). Every assignment is driven by five ordered questions, applied in order, where an early "no" is usually decisive:

1. **Volume.** Is the object small and bounded — kilobytes, not gigabytes — so that one-to-one pad consumption is a trivial cost? If no, VAULT.
2. **Stasis.** Will the object remain essentially unchanged for its whole life, accessed rarely and only exceptionally? If it is refreshed, appended to, or routinely opened, VAULT.
3. **Horizon and irreversibility.** Is the secrecy horizon effectively unbounded, and is compromise total and irreversible — funds gone, or a trust root poisoned for every verifier, with no rotation that repairs the past? If compromise is bounded, rotatable, or primarily a privacy or compliance harm, VAULT is proportionate.
4. **Cap fit.** Does the object's honestly declared value fit, together with all other ABSOLUTE seals in the estate, under the cumulative USD 250,000 declared-value cap per estate? If the estate cannot declare honestly within the cap, ABSOLUTE is a tranche for a bounded subset only, never the class as a whole.
5. **Provenance need.** Is the primary requirement tamper-evident history — who sealed, migrated, or attested what, and when — rather than confidentiality? If yes, VAULT, whose Passport is the relevant mechanism, regardless of the other answers.

A class receives **VAULT-with-ABSOLUTE-tranche** when most instances fail a rule but a small, identifiable, static subset passes all five. **NOT-ABSOLUTE** is stated explicitly where applying the pad tier would be affirmatively wrong, not merely unnecessary. Horizons in this section are [estimate] unless evidenced, and two cross-cutting rules bind every row: the USD 250,000 cap is cumulative per estate across *all* ABSOLUTE tranches, and no single sealed object, in either tier, may contain a threshold-complete set of shares — sealing one recreates inside the envelope the single point of failure the sharing scheme existed to remove.
### 5.1 The in-scope core

**Seed and descriptor backups, including multisig cosigner descriptors — VAULT-with-ABSOLUTE-tranche.** The strongest ABSOLUTE candidate in any estate. The objects are tiny, static for years to decades, opened only for recovery, and seed compromise is total, silent, irreversible theft, over precisely the harvest window of Section 2.2. Two refinements matter. A single multisig cosigner descriptor — typically an extended public key with path and fingerprint — leaks privacy and targeting information, not funds: VAULT. A backup set that, assembled, meets the spending threshold is seed-equivalent: that is the ABSOLUTE tranche, only insofar as its honestly declared value fits the shared cap; the remainder carries VAULT.
**SLIP-39 / Shamir share records — VAULT-with-ABSOLUTE-tranche, per share.** The sealing unit is the individual share record, never a reconstruction set. Each share is tiny, static, and rarely accessed; its compromise is partial below threshold and total at threshold. ABSOLUTE applies only to shares in the same bounded, cap-fitting tranche as the seed backups; VAULT otherwise. Shamir sharing itself is information-theoretic and is not broken by a CRQC; its harvest exposure is operational — shares copied, photographed, or stored encrypted under passwords or public keys — which is why the records, not the scheme, are the object here.
**Release and code-signing key backups — VAULT-with-ABSOLUTE-tranche.** Bitcoin Core has no master or root release-signing key: Guix reproducible builds are attested and signed by multiple independent builders, each with an individual key. Developer infrastructure therefore splits into two horizons that must not be merged. An individual builder's signing key has a *confidentiality* horizon that is effectively unbounded: the key is trustworthy for as long as anyone verifies that builder's old attestations, and a leaked backup is a supply-chain weapon against verifiers who trust that builder. The NIRVQ use case here is sealing builders' individual signing-key backups and attestation archives. An individual builder's key backup is tiny, static, and almost never opened, so that tranche is ABSOLUTE, with day-to-day signing backups, HSM exports, and rotation records in VAULT. The cap caveat is real: a builder key's "value" is ecosystem trust, which a declared-value field only approximates; the honest response is conservative declaration and a tranche limited to builders' individual signing-key backups.
**Build and attestation archives — VAULT (NOT-ABSOLUTE).** Guix attestations, reproducible-build records, and key-rotation records exist to be checked. Their horizon is an *integrity and provenance* horizon — indefinite, and requiring no secrecy — a different problem from the release key's, with a different tier. Much of the material is ultimately public; a one-time pad would harm the class's purpose, independent verification, while consuming pad against a history-rewriting harm that the Passport and Bitcoin-anchored checkpoints address directly. This class already has a partial incumbent: Bitcoin Core release directories are OpenTimestamps-anchored on upload. The retired alert key is the precedent at the opposite end-state: withdrawn in software, then deliberately published in 2018 to destroy its authority after unknown dissemination (bitcoin.org, 2018).


### 5.2 Mining operations

Mining archives must not be presented as a uniformly long-lived class; most of what a mining operation holds rotates.

**Mining payout-wallet backups — VAULT-with-ABSOLUTE-tranche.** In the cold case, a payout-wallet backup is direct-theft data — it *is* a seed or descriptor backup, with an indefinite horizon for as long as the wallet holds funds. But payout wallets rotate, addresses cycle, and warm descriptors refresh. Only the static, deep-cold reserve tranche that fits the shared estate cap qualifies for ABSOLUTE, by the same test as Section 5.1; routine descriptors and operator records are VAULT. Listed miners hold treasuries in the tens of thousands of BTC (MARA was reported at 53,822 BTC held at 31 December 2025 [estimate — secondary summary of company filings]). Against the USD 250,000 ABSOLUTE cap, that tranche covers a negligible fraction of such a treasury; for listed miners the operative recommendation is therefore VAULT, with ABSOLUTE confined to a negligible tranche, and materiality argues for that tranche discipline, not against it.
**Firmware-signing key archives — VAULT-with-ABSOLUTE-tranche.** Operational keys — used per release, rotated per fleet generation — are VAULT. But most fleets also have a root firmware key: tiny, static, rarely used, whose compromise is fleet-wide and effectively irreversible, because field devices trust its signatures for their service life and cannot all be recalled. That profile is indistinguishable from the master release key of Section 5.1, so consistency requires ABSOLUTE for the root-key tranche, subject to the shared cap; VAULT for operational keys and signing records. Antminer S19-family secure boot is described as an RSA-verified chain anchored in eFuses, and Bitmain's 2022 Security Firmware added signature verification and disabled root SSH (D-Central, 2026 — vendor-consultancy documentation, graded accordingly). Antbleed demonstrated in 2017 that stock firmware telemetry and a remote-stop capability existed at fleet scale over an unauthenticated channel before Bitmain patched it (CoinDesk, 2017; The Register, 2017; Bitmain, 2017). MicroBT's and Bitmain's signing-key custody practices are not public, and are presented as such. Hosted mining compounds the spread: one listed miner disclosed hosts powering more than 85% of its operational hashrate and holding first liens on hosted machines [estimate — Bitmine Immersion Technologies, FY2024 Form 10-K, 2024, via filing summary].
### 5.3 Custody, exchange, and compliance archives

**Cold-storage and signing-ceremony records — VAULT (NOT-ABSOLUTE).** Derivation paths, vault policies, ceremony transcripts, and hardware inventories are long-lived, but compromise is not by itself theft: it teaches an attacker how to target signing. The defender's need is integrity and provenance, and the records are reopened for audits and signer replacement. They fail the stasis and provenance questions for ABSOLUTE; VAULT, with the Passport as the core value.

**Audit, KYC, and compliance archives — VAULT (NOT-ABSOLUTE).** This class inverts the seed profile. Retention is mandated, but measured in years with mandated destruction at the end; volume is high and growing; and auditors must open the records. Identity retention runs five years *after closure* in the United States and the European Union — a ten-year relationship yields a roughly fifteen-year archive [estimate — arithmetic on the cited rules] (FinCEN/FFIEC, 2015; Directive (EU) 2015/849, Art. 40). MiCA requires records kept at least five years, extendable to seven (Regulation (EU) 2023/1114, Art. 68). OFAC sanctions records are retained ten years in the United States, effective March 2025 (OFAC, 2025). GDPR erasure does not shorten AML retention: Article 17(3)(b) subordinates erasure to a legal obligation. Audit workpapers for issuers are retained seven years (SEC, 17 CFR 210.2-06), while proof-of-reserves reports are not audits and give no meaningful assurance (PCAOB Investor Advisory, March 2023); their retained value is as an unaltered historical snapshot. No regulator was found requiring post-quantum protection specifically for retained compliance archives; DORA and NIS2 impose only generic cryptography-policy duties — that gap is itself a finding.
The realistic adversary for this class is a conventional breach today. Coinbase's 2025 incident (69,461 affected; estimated cost USD 180–400 million [estimate — Form 8-K, May 2025]) was bribed-insider exfiltration through authorised access, not a cryptographic break. Ledger's 2020 breach was an e-commerce database accessed via a third-party API key, with 272,853 detailed records later dumped [estimate — Ledger, 2020] — not a wallet breach, yet it created a physical-targeting dossier. The Binance 2019 episode remains attribution-disputed (Binance, 2019) — vendor copies are archive surface. WORM storage gives integrity and non-deletion, not confidentiality — and guarantees the ciphertext survives the full harvest window (SEC Rule 17a-4; AWS S3 Object Lock documentation). Where these archives use envelope encryption, the failure point is the usual one: RSA/ECDH wrapping is the harvest target (AWS KMS documentation; NIST FIPS 203, 2024). VAULT's contribution here is retention-period migration by re-wrap and Passport provenance — not the pad tier, where one-to-one consumption at archive scale is physically absurd.

**Disaster-recovery procedures and runbooks — VAULT (NOT-ABSOLUTE).** Runbooks must be correct, current, and openable under duress: integrity first, confidentiality second. (Key material inside a runbook is a design error, not a tiering problem.) They are revised whenever infrastructure changes, failing the stasis question, and an ABSOLUTE seal that cannot be opened because depot logistics fail during the disaster it describes is a self-defeating control.
### 5.4 Lightning

Lightning data is where a long-lived-secrets paper most needs restraint, because most of it is not long-lived.

A static channel backup (SCB) contains only static channel metadata — funding outpoint, short channel ID, capacity, peer identity public key and addresses, key derivation paths, and CSV/HTLC parameters — and no private funds keys, balances, or commitment transactions (LND safety and recovery documentation). SCB recovery does not restore channels; it invokes the Data Loss Protection procedure of BOLT #2 so each peer force-closes with its latest commitment, returning settled funds after `to_self_delay`, and requires the peer to be online. LND encrypts the SCB under a seed-derived key; Core Lightning's equivalent is its encrypted emergency-recovery file. Old channel states are toxic: BOLT #3 revocation gives the counterparty the revocation key for a revoked commitment, letting it sweep the broadcaster's output within the BOLT #5 delay window, so restoring a stale channel database can forfeit the balance. A watchtower holds only fixed-size encrypted blobs indexed by a 16-byte transaction-ID prefix; much of that material is already encrypted to the tower's key, and the tower's use of a blob is triggered when the corresponding revoked commitment appears on-chain, so before a breach the tower learns no channel identity, balances, or payment history beyond what that encrypted-to-the-tower design already gives it. 
Calibration follows. The node seed — LND's 24-word aezeed or Core Lightning's 32-byte `hsm_secret` — is the only Lightning-related secret whose decryption decades later is directly fund-catastrophic, and full recovery needs both the seed and the SCB. The node identity key (BOLT #8) enables impersonation on compromise, not direct spending. A decrypted SCB alone enables privacy loss and griefing context, not theft. Live channel and revocation state is fund-critical only until closure plus sweep windows — months, realistically [estimate]. Hence:
**Lightning SCBs — VAULT (NOT-ABSOLUTE).** An SCB is small, which tempts the pad tier, but size is only the first decision question. SCBs regenerate as channels open and close, must be current, and are needed urgently at recovery — the worst moment for five-depot pad logistics. Channels close, keys rotate, and the data expires.

**Watchtower data — VAULT (NOT-ABSOLUTE).** Separated from SCBs because the reasoning differs though the tier does not: watchtower material is operational, high-churn, partly held *for* a third party needing timely availability and integrity, and much of it is already encrypted to the tower's key. NIRVQ would add a post-quantum layer plus retention provenance. Volume, refresh, and availability fail the decision questions.

And a boundary that Section 8 repeats as a deployment rule: sealing, where used for Lightning artefacts, is archival only. The payment path must never depend on NIRVQ.

### 5.5 The mapping table, and the concessions

| Bitcoin data class | Tier | Decisive reasons |
|---|---|---|
| Seed & descriptor backups (incl. multisig cosigner descriptors) | **VAULT-with-ABSOLUTE-tranche** | Tiny, static, rarely opened; compromise = total, irreversible theft. ABSOLUTE only for a threshold-meeting, cap-fitting tranche; single cosigner descriptors are VAULT |
| SLIP-39 / Shamir share records | **VAULT-with-ABSOLUTE-tranche** (per share) | As seeds, but sealed one share per object; a threshold-complete set in one object is prohibited |
| Cold-storage & signing-ceremony records | **VAULT** (NOT-ABSOLUTE) | Compromise enables targeting, not theft; accessed for audit; provenance is the primary need |
| Lightning SCBs | **VAULT** (NOT-ABSOLUTE) | Small but frequently refreshed; needed urgently at recovery; expires with the channel |
| Watchtower data | **VAULT** (NOT-ABSOLUTE) | High-churn, multi-channel volume; availability and integrity dominate |
| Audit / KYC / compliance archives | **VAULT** (NOT-ABSOLUTE) | High, growing volume — one-to-one pad consumption infeasible; retention-period migration and Passport provenance are the need |
| Disaster-recovery procedures / runbooks | **VAULT** (NOT-ABSOLUTE) | Must stay current and openable under duress; integrity over confidentiality |
| Release / code-signing key backups | **VAULT-with-ABSOLUTE-tranche** | Builders' individual keys: tiny, static, unbounded verification horizon. Operational key backups and attestation archives: VAULT |
| Build / attestation archives | **VAULT** (NOT-ABSOLUTE) | Purpose is independent verifiability and tamper-evident history; confidentiality secondary |
| Mining payout-wallet backups | **VAULT-with-ABSOLUTE-tranche** | Direct-theft data; ABSOLUTE only for the static deep-cold reserve fitting the shared estate cap; routine payout material: VAULT |
| Firmware-signing key archives | **VAULT-with-ABSOLUTE-tranche** | Root key: tiny, static, fleet-wide irreversible compromise — parity with release keys. Operational keys and signing logs: VAULT |

The concessions are part of the table, not a qualification of it. Physical backup — a seed on steel, SLIP-39 shares in physical custody — has no cryptographic expiry and produces no harvestable ciphertext; it remains the correct technology for operators with real physical custody, and for their offline cold seeds this paper has no better offer. AES-256 with an offline, threshold-held random key is sufficient for single-operator estates (Section 1). Integrity-only incumbents — Git history, multi-party attestation, OpenTimestamps anchoring as Bitcoin Core already practises it — serve the provenance-first classes today. The reduced premise survives these concessions because it was drawn around them: it claims only the operators who *must* hold digital, replicated backups, and for the bulk of the eleven classes above, the honest output of the decision rules is VAULT at most — and frequently, in practice, the incumbent the operator already runs.


---

## 6. Anchoring to Bitcoin

The Passport (Section 4.4) has a structural weakness: its hash chain is keyed under an operator-held key, so against the operator itself it proves consistency, not truth-in-history. Anchoring is the compensating control. This section explains the mechanism, the recommended policy, and — at equal length, following the red-team discipline this programme applied to its own anchoring claims — what an anchor does not prove. Only the claims cleared for use are made here.

### 6.1 Mechanism

Periodically, the Passport's Merkle checkpoint root and the evidence manifest built over it are hash-committed to Bitcoin using OpenTimestamps (OTS) by default. The client hashes locally — in NIRVQ's case the input is already the manifest digest — and submits the digest to several independent public calendars. Each calendar aggregates digests from many unrelated submitters into a Merkle tree and commits only the root in a Bitcoin transaction it funds itself; thousands of timestamps share one transaction, so there is no per-submitter fee. Submission returns within seconds a proof holding a *pending attestation*: a path to a root the calendar promises to commit. That promise, alone, proves nothing against Bitcoin. Later, an upgrade step extends the proof to a Bitcoin block-header attestation, whose block height is the timestamp.
The trust placement is the point. Calendars are availability conveniences, not trust anchors: they can delay or refuse a submission, or go offline before an upgrade, but a completed OpenTimestamps proof, once upgraded and verified against a Bitcoin block header, cannot be forged or backdated without breaking Bitcoin's proof-of-work assumptions [specified — completed-proof-conditional], because a completed proof verifies against Bitcoin block headers alone, with every contributing calendar offline, under several independent implementations. Verification needs only the manifest, the proof file, and a block-header source — ideally the verifier's own node.

Timing and cost must be stated honestly, because OTS is routinely oversold as instant. It is not instant: budget roughly 1–6 hours to a completed, upgraded attestation [estimate — operational experience reported in the OpenTimestamps literature]. The direct alternative — the operator broadcasting its own `OP_RETURN` transaction carrying the root — reaches a first confirmation in roughly one block interval at a competitive feerate (ten-minute mean, exponentially distributed), at the full fee for that transaction [not yet measured — the 153 vB / 765-sat figures previously stated here are unverified and are not relied on]. The often-quoted "80-byte OP_RETURN limit" is historical relay policy, not consensus, and Bitcoin Core v30.0 (October 2025) raised the default data-carrier size to 100,000 bytes; a 32-byte root fits the old limit trivially, and the design deliberately stays within it. By convention here, an anchor is *attested* at one confirmation and *settled* at six confirmations [unverified — the earlier attribution of this convention to Section 11 of the Bitcoin whitepaper is not relied on]; irreversible actions, such as an epoch burn citing an anchor, should cite only settled anchors.
The mechanism completes in practice. As precedent [demonstrated]: an earlier programme evidence manifest was confirmed in Bitcoin block [979115](https://mempool.space/block/979115), and its proof verifies by the procedure above (precedent manifest and proof shipped in the evidence bundle as `p30-anchor/PRECEDENT-979115-ANCHOR-MANIFEST.json` and its `.ots`; hashes recorded in Annex P-30). That precedent belongs to that manifest. It does not transfer to any other anchor — in particular not to this paper's own demonstration anchor (Annex P-30), which has since confirmed in Bitcoin block [979218](https://mempool.space/block/979218), as reported in Section 7.2.

### 6.2 What an anchor proves

The claims this paper may make are these, and only these. A completed anchor establishes that the checkpoint or manifest hash existed **no later than** a specific Bitcoin block — block height, not wall-clock time, is the primary statement, because block timestamps are miner-chosen within a window (strictly greater than the median time past of the previous eleven blocks, and rejected if more than two hours ahead of network-adjusted time), so "anchored at 14:03 UTC" is unsupportable while "anchored in block *N*" is exact. Any alteration of the history committed under an anchored root, made after that anchor, is detectable by a verifier holding the anchored root and the presented history. Verification of a completed anchor is independent of NIRVQ and of the calendars. If the calendars disappear, completed proofs still verify; only new anchoring falls back to direct broadcast at prevailing fees. In short: the Bitcoin anchor fixes *what the operator claimed, and by when* — no later than a named block.
### 6.3 What an anchor does not prove

Whether the claim was true is a different question, and anchoring does not answer it. An anchor binds a hash; the hash binds a sequence of recorded events. Nothing in the anchoring path checks whether any event happened as described, or at all. An operator who logs a seal under a stronger profile than was used, logs a re-wrap that never occurred, omits a compromise, or backdates an event before checkpointing it, produces a root that anchors — and decades later verifies — flawlessly. Anchoring compensates only for post-hoc rewriting; against prospective falsehood it compensates for nothing, and it lends the falsehood the weight of Bitcoin's proof-of-work. What narrows that gap is witnessing: countersignatures by parties who independently observed the event and sign at reputational or legal cost. In the reference build that control is designed but not yet real — the custodians are simulated and single-machine (Sections 4.2, 4.4) — so the demonstrated countersignatures carry no independent weight yet.
Completeness is equally unprovable. Between checkpoints, events sit in an unanchored tail that the operator — who holds the chain key — can rewrite, delete, insert into, or reorder, re-chaining the result in milliseconds, undetectably in principle. At an hourly cadence the worst-case rewrite window is one hour of events; at a daily cadence, a day; at a weekly cadence, a week [estimate — arithmetic on cadence]. A re-wrap performed during an incident sits in that tail for the whole window. Worse, the operator can maintain two internally consistent Passports, anchor only the presentable one, and pass every verification of it: Bitcoin makes *one* history immutable, not *the only* history, and uniqueness is what an auditor needs. Detection requires machinery outside Bitcoin — independent retention of earlier roots, per-event receipts, an observer collecting all of an operator's anchors — none deployed beyond the checkpoint mechanism itself.
Ordering and granularity are coarser than intuition suggests. Ordering within the Passport comes from its hash chain, not from Bitcoin; the anchor orders checkpoints relative to blocks, nothing finer, and two checkpoints in the same block are unordered by the anchor. 
Durability has an artefact problem. An anchor is verifiable decades later only if several artefacts survive, and Bitcoin's persistence covers only one of them. Lose the proof file, and the anchor, though still on-chain, is practically undiscoverable: the calendar transaction commits to an aggregate root over thousands of unrelated digests, and without the path nobody can connect a given manifest to it. Verification also needs the manifest itself, parsers for the proof and manifest formats — formats outlive implementations only if specified, so a published, versioned specification is a longevity requirement of this design [specified] — and a block-header source, where an SPV-style header chain is strictly weaker than a full node. The direct-broadcast mode has the symmetric problem: the root is on-chain and anonymous, so absent an off-chain index of which transaction carries which root, a future verifier faces a chain-wide search. The anchor is durable; the *proof* is an artefact that must itself be preserved, replicated, format-specified, and inventoried.
Finally, an anchor touches hashes of lifecycle metadata only. It proves nothing about any plaintext or ciphertext, secures neither, and — to state the boundary this whole paper observes — it does not make any Bitcoin transaction, signature, or coin resistant to a quantum adversary.

### 6.4 Recommended anchoring policy

The following policy is labelled as what it is: **[design recommendation]**, not deployed behaviour.

1. **Default: OpenTimestamps, every checkpoint.** Submit each digest to at least three independent public calendars (plus a self-run calendar where infrastructure exists), at checkpoint creation and no less than hourly while sealing. Automate upgrade polling until every proof carries a Bitcoin attestation; alarm on any proof still pending after 24 hours, and treat an un-upgraded checkpoint as unanchored.
2. **Hybrid backstop: periodic direct OP_RETURN.** Broadcast the operator's own OP_RETURN transaction carrying the latest Passport root weekly by default (daily for high-value estates), and immediately for exceptional, later-disputable events: epoch burns, governance revocations, quarantines.
3. **Payload discipline.** An optional short tag plus the 32-byte root, within the historical 80-byte data limit.
4. **Depth.** Settled at six confirmations; never act irreversibly on a zero- or one-confirmation anchor.

---

## 7. Executed demonstrations

This section summarises the Proof Annex (Appendix A) in the body, so a reader who never opens the annex still sees exactly what was executed, what passed, what is pending, and what failed or surprised. No status is upgraded in the summarising. The common environment, unless an entry says otherwise: the production-verification tree, Python 3.12.3, the real KEM backend — liboqs 0.16.0, labelled by the service itself "REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)" — profile VAULT, threshold key backend with simulated custodians, that label carried through unchanged. The only mnemonic material used anywhere was the published BIP-39 test vector for 128-bit all-zero entropy; no real seed, key, or entropy was used. 
### 7.1 Annex P-29 — Seal, open, verify: PASS

A synthetic seed-backup document (1,206 bytes) was sealed under the wired sealing service (VAULT, threshold backend, real ML-KEM-768 + HQC-192), opened back byte-identically, and verified from its Passport log both in-process and operator-absent from an exported bundle in a separate process [demonstrated — Annex P-29]. The run passed 8 of 8 steps on its first run. The in-process verifier's verdict was **VERIFIED-LOCAL**, with labels **UNANCHORED** and **LOCAL LOG** carried, not hidden; one verifier step (V-11) was recorded NOT-EVALUATED. The standalone bundle verifier returned verdict **VERIFIED**, with evidence grade LOCAL-LOG-SIMULATED-CUSTODIANS and its warnings recorded verbatim in the run log — unauthenticated caller-supplied keys, an unsigned registry, and no anchors supplied. The claim covers exactly that configuration, and nothing wider.
### 7.2 Annex P-30 — Bitcoin anchor: CONFIRMED (block 979218)

The Passport checkpoint from Annex P-29 — a single-entry batch, so the Merkle root equals the seal entry's hash — was packaged into an anchor manifest built with the tree's own Merkle code, and the manifest was stamped with OpenTimestamps on 8 December 2026, submitting to three calendar pools (four calendar endpoints) [demonstrated — Annex P-30]. At first verification the proof held exactly four pending attestations and no Bitcoin block-header attestation. On upgrade later on 8 December 2026 the bob calendar branch completed to a Bitcoin block-header attestation: **Annex P-30 is confirmed in Bitcoin block [979218](https://mempool.space/block/979218)** (block time 2026-12-08 00:29:06 UTC), in anchoring transaction [696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb](https://mempool.space/tx/696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb), and the proof's computed merkle root matches the block's. The other three calendar branches remain pending in the upgraded proof; one completed attestation is sufficient, and no more is claimed. The earlier, separate precedent anchor confirmed in Bitcoin block [979115](https://mempool.space/block/979115) (Section 6.1) remains a distinct anchor for a distinct manifest; Annex P-30's confirmation is its own and does not rest on it.

### 7.3 Annex P-31 — Migration by re-wrap: PASS, epoch rotation only

An object sealed in epoch 1 was migrated to epoch 2 by header-only re-wrap, where epoch 2 carried independently threshold-generated key material [demonstrated — Annex P-31]. The run passed 16 of 16 steps on its first run. The payload body ciphertext was byte-identical before and after [log-supported — Annex P-31: bundle readers can confirm equal length and differing hashes, not extract the body]; only header and wrapping fields changed. The Passport log contains a REWRAP entry binding predecessor to successor, its successor reference independently recomputed and matched. The migrated object opened byte-identically; a governance revocation artefact blocked new VAULT seals in epoch 2 and, once cleared, sealing was restored; and after epoch 1 was burned, the predecessor envelope no longer opened while the successor still opened byte-identically. The limit is stated with the result: **no primitive swap was demonstrated.** Both epochs used ML-KEM-768 + HQC-192 with identical parameter-set identifiers. Annex P-31 demonstrates epoch and key rotation only.
### 7.4 Annex P-32 — Failure proofs: PASS, with the A09b limit and a found-and-fixed defect

Four failure cases were executed against a freshly sealed object, with a control open succeeding byte-identically before and after [demonstrated — Annex P-32]. **F1, insufficient quorum:** presentations below threshold were refused (2 of a required 3; 1 of 3; 3 of a required 4 on the second sharing), as was a full-quorum presentation without the required customer-gate token. **F2, tampered envelope:** a single byte inverted at each of three offsets — header, middle, and last byte — was refused in every case with the uniform open-failed error. **F3, post-burn open:** after re-wrap to epoch 2 and burn of epoch 1, the predecessor envelope was refused as required, and the successor still opened byte-identically. **F4, tampered Passport:** the standalone verifier passed the unmodified bundle and failed both a tampered log entry and a tampered checkpoint, both caught at the first verification step, the log's own hash chain — the verifier's real behaviour on a mutated log, reported as observed.
Two disclosures travel with this result wherever it is summarised. First, the **A09b limit, confirmed**: epoch-1 key material copied *before* the burn, imported into a fresh store, opened the copied pre-burn envelope byte-identically, while a fresh store with no copied material refused. A burn destroys the service's own key material; it cannot destroy copies made before the burn. Second, an **unexpected-success finding in the build first tested**: after the burn, a supplementary call reconstructing the epoch-1 anchor secret through the threshold key service *succeeded* and returned the secret. The burn had destroyed the envelope key material held by the sealing service — hence envelope opening correctly failed — but had not marked the threshold key service's epoch record as burned, so its burned-state refusal never fired for the sharings held in the same process. The reconstructed value was the anchor secret alone, which without the destroyed KEM decapsulation keys does not open the envelope through the service, and custodians in this tree are simulated in-process. The finding changed no required case's verdict. It was then fixed: the wired burn now propagates its declared outcome into the threshold service's epoch record and destroys that record's shares and backup keys at burn time, and every threshold reconstruction path additionally syncs from the store burn before serving. The full failure-proof suite was re-run against the fixed build (Annex P-32, post-fix re-run): all 17 cases pass, the supplementary post-burn reconstruction is refused (`epoch 1 is BURNED; reconstruction refused`), and the regression suite added for the defect passes 5 of 5. The fix is carried as a pull request against the system repository (branch `fix/f1-burn-state-propagation-2026-12-08`, PR #14), unmerged at publication; the annex records the exact artefacts and hashes.

### 7.5 Annex P-33 — Measurements

Envelope overhead and operation latencies were measured with the real KEM backend, every raw sample preserved [demonstrated — Annex P-33]. The VAULT envelope overhead is a constant **10,495 bytes**, independent of payload size. At seed-backup scale (256-byte payload) on the benchmark machine — an AMD EPYC 9D25 shared virtual machine, 4 vCPUs, lightly loaded (load averages around 1) — median latencies were: seal 16.8 ms, open 25.7 ms, re-wrap 42.0 ms. These are measurements of that machine and that reference liboqs build, not platform guarantees; the earlier under-load campaign (load average ≥5) reported roughly 100 ms per operation with floors near these medians [asserted — not independently checkable; discussed as a cross-check in Annex P-33, whose own samples are the 16.8/25.7/42.0 ms medians], and both figures should be cited with their load context. Sealing throughput at 1 MiB was about 0.54% of raw AES-256-GCM throughput on the same machine [demonstrated — Annex P-33]. The ABSOLUTE tier was out of scope for this benchmark and was not measured [not yet measured].
Taken together, the annex supports the lifecycle claims at demonstration scale — and no more than that. It does not demonstrate a primitive swap, a completed Bitcoin anchor for this paper's own manifest, multi-machine custody, hardware-backed key storage, or production governance by independent parties. Those remain [specified], pending, or unbuilt, exactly as Sections 4 and 6 graded them.


---

## 8. Deployment and pilot design

Nothing in this section is an adoption claim. It describes how an operator inside the reduced-premise set would deploy and pilot the system *as an additional copy beside a standard recovery path, never the sole copy* — with readiness gates that must be met before sole reliance is even discussed.

### 8.1 Placement

NIRVQ integrates by placement, not embedding: beside existing stacks, receiving artefacts at hand-off points the operator already runs, and never in the signing path [specified]. Plaintext exists inside the sealing boundary only at the seal and open instants. Three placement patterns cover the estates of Section 5, and every one is a **[pattern — not an implemented integration]**; no existing integration or partnership is claimed for any of them.

*Beside an HSM signing stack:* the service receives key-backup exports at the export hand-off the operator already performs, seals them, and returns envelopes to ordinary backup storage; the HSM stack is untouched. *Beside Lightning node operations:* sealing is event-driven and archival — a refreshed SCB is sealed as it is produced, and unsealing feeds the node's own restore flow; the payment path must never depend on NIRVQ. *Beside Bitcoin Core-based vault operations:* artefacts are sealed at ceremony close and opened into the ceremony's own recovery procedure.
The hand-off point is the security-critical seam in all three patterns, and it carries layered attestation: the producer attests production of the artefact, the wrapper attests receipt by hash, and the Passport attests sealing. Ceremony participants acting as Passport witnesses would strengthen the seam, but that is a [design extension]: the reference log is local and single-operator, and multi-operator witnessing is unbuilt.
One constraint governs every pattern. The sealing API has no per-caller identity model: attribution and authorisation live in the operator's perimeter authentication. Exposing the API without it is the most dangerous misdeployment this design admits. The remaining governing anti-patterns: sealing in the signing path; co-locating the service with hot keys; mistaking the sealing layer for a backup target (envelopes still need ordinary backup — sealing is not storage); and skipping the drills of Section 8.3.
### 8.2 Which custody stage for which operator

The stage mapping of Section 4.2, offered as [design recommendation]: a solo operator pilots at Stage 1, with the host-compromise limit stated in writing — for many such operators Section 5's concessions will correctly end the evaluation at physical backup or offline AES-256 instead. A mid-size operator should treat Stage 2 as the minimum for production reliance — which means, today, waiting for it to be built. A large custodian's target is Stage 3 with Stage 4.
### 8.3 Pilot shape

The pilot design is a 90-day design-partner pilot whose purpose is to produce evidence a sceptical evaluator can check, not a demonstration. Its scope is deliberately narrow:

- **One archive class** from the partner's estate — a bounded tranche of descriptor backups is the natural first candidate; an SCB and watchtower archive class is an acceptable lower-stakes alternative. The highest-value seed material goes *last*, once procedure is proven, not first. The pilot seals under VAULT only; ABSOLUTE is excluded.
- **Deployment** of the sealing service and custodian processes on partner infrastructure, in the Stage 1 topology (the single-machine topology of Section 4.2, whose verification is asserted — not independently checkable), with its limits stated in the pilot agreement in writing.
- **Batched sealing**, with batches sized by *verification* capacity: every batch independently verified from its log and bundles, operator absent, before the next batch begins.
- **Two drills, executed and evidenced:** one governed re-wrap migration drill (payload ciphertext byte-identical; pre- and post-migration verification both pass) and one epoch-burn drill (the burned epoch refused by the live service for envelope operations through the service; successor epochs unaffected) — run only after readiness gate 2 (Section 8.4) is met: that gate exists because Annex P-32's failure proofs found a post-burn anchor-reconstruction path the burn did not reach; the defect was fixed and the proof re-run before publication (Annex P-32, post-fix re-run), so the gate stands met; and evidencing service-level invalidation only, never erasure: material copied before a burn still opens pre-burn envelopes (Annex P-32, limit A09b) — both run into the partner's real restore flows.
- **Anchoring** of all pilot Passport checkpoints to Bitcoin under the policy of Section 6.4 [design recommendation], independently verified against the public chain.
The partner provides the archive class and its data; infrastructure; named custodian and governance role-holders — real people, holding governance keys independently, replacing the reference build's simulated participants for the pilot's own procedures; an independent verifier function to check batches and bundles; and written risk acceptance of the pre-production status and of Sections 3 and 4's limits, including the test-suite status stated in full where it is relied on: 2,584 passed / 0 failed [asserted — not independently checkable], with the DD25-CC2 seal/burn race test hanging and deselected, disclosed.
Success criteria are measurable and evidenced: 100% of in-scope items sealed, with per-item Passport histories the partner's verifier checks from the log and bundles alone; all pilot checkpoints anchored and independently verified; both drills passed as specified; and a joint pilot report — including every failure encountered and the partner's own assessment — publishable by either party.
### 8.4 Minimum operational conditions and readiness gates

From the operational analysis underlying this paper, defensible adoption — beyond a pilot of additional copies — requires all of the following, as gates rather than aspirations. **This is the one canonical gate list for this paper; Section 9.4 cross-refers to it and does not maintain a separate list.**

1. **Independent cryptographic review published**, ruling on the combiner questions listed in Section 4.1 and completed and shared per Section 9.2. No production recommendation precedes it.
2. **The Annex P-32 post-burn reconstruction defect fixed and re-tested** to annex standard. **Met** — fixed on branch `fix/f1-burn-state-propagation-2026-12-08` (PR #14, unmerged at publication) and re-tested: the post-fix failure-proof re-run passes all 17 cases with post-burn reconstruction refused (Annex P-32). The remaining gates below are not met.
3. **G6 on, and proven**: enabled before the first production seal, with a restart-and-recover drill executed and evidenced. Given the pending wired command-line port (Section 4.2), this gate is not met by the current build.
4. **Hardware-backed key storage**: the PKCS#11 path tested against the actual hardware in use; cleartext file key storage prohibited outside evaluation.
5. **Anchoring completing routinely**: Annex P-30-class anchors upgrading to Bitcoin attestations as a matter of course, with pending-proof alarming in place.
6. **Succession and vendor-exit recovery demonstrated** — not designed: quorum-loss and deadlock runbooks exercised, an organisational-continuity plan for a decades-lived format, and a documented, permissively licensed reference opener, so recovery never depends on one company's survival.
7. **A standing drill programme with evidence**: scheduled open, re-wrap, and burn drills, each producing a Passport-verifiable artefact witnessed by someone other than its performer, with a missed drill causing the archive's stated assurance to expire.
8. **Multi-machine, multi-domain custody**; single-machine mode is never production.
9. **Shares held by roles, not people** — succession documented, joiner/leaver re-sharing, obligations surviving wind-down.
10. **Quorum-health monitoring** alerting before attrition reaches threshold.
11. **Real, independently held governance authority**; caller-asserted thresholds prohibited.
12. **A tested beacon exit plan** (the beacon is the freshness service the seal/open path gates on; the exit must be tested, not assumed).
13. **DD25-CC2 fixed**, its regression test in the green suite, before any non-duplicated archive is sealed.
14. **Exit and escrow**: a frozen envelope specification sufficient for an independent opener, escrowed implementation, a demonstrated baseline-format export, and pilot archives kept openable even if the project is abandoned.
15. **ABSOLUTE deferred** until depots exist, pad logistics are exercised at pilot scale, and entropy comes from an assessed source.
16. **Duplication throughout any pilot**: NIRVQ is the second copy, never the only one.

Until these gates are met, the correct posture is the pilot posture: NIRVQ-sealed copies, if any, as additional copies beside a standard recovery path.


---

## 9. Limitations and open problems

This section collects, at full strength, every material limitation. The system is a pre-production reference implementation, authored by the NIRVQ Team, not independently reviewed. No production recommendation precedes that review.

### 9.1 What this paper does not claim

**This paper does not protect coins.** Nothing in NIRVQ makes a Bitcoin transaction, signature, or on-chain output quantum-resistant, and nothing here proposes or requires a protocol change. The coin-side problem belongs to Bitcoin's own migration process (Section 9.6).

**AES-256 does not need replacing.** It is symmetric: Shor's algorithm does not apply, and Grover search leaves it with roughly 128 bits of effective security, which NIST's post-quantum guidance treats as durable. We concede without qualification: a backup encrypted with AES-256 in a sound mode, under a uniformly random key — never wrapped under RSA or ECDH, never derived from a human-chosen passphrase, never carried over a quantum-vulnerable channel, never reconstructed in plaintext outside trusted hardware — has no quantum problem. It needs no ML-KEM, no HQC, no combiner, and no NIRVQ. The exposure here lives in the key lifecycle: public-key wrapping, passphrase derivation, share delivery and reconstruction, rotation requiring decryption, and the absence of transferable provenance.

Whole profiles are therefore out of scope by design: a single operator holding their own backup, with no threshold, succession, or audit requirement, whose key is generated uniformly at random — or generated, not invented, at Diceware-class entropy through a memory-hard KDF — held offline or inside a single HSM/KMS boundary it never leaves in wrapped-export form, accepting re-encryption with plaintext exposure as rotation. For them: you do not need us.

**Physical backups have no cryptographic decay, and in their classes they win.** A seed on steel, or SLIP-39 shares in physical custody, is not encrypted at all: no ciphertext to harvest, nothing for a future algorithm to open. Harvest-now-decrypt-later presupposes a copyable digital ciphertext; steel creates none, and its risks — theft, fire, flood, coercion, loss — are mitigated by threshold splitting and geographic distribution. NIRVQ's case begins only where physical-only custody is not operationally available — where backups must be digital, replicated, and held across sites and custodians.

### 9.2 Cryptographic open problems

**The NVQ4 combiner has no inherited proof.** It derives a key-encryption key as `KEK = HKDF-SHA-384(ML-KEM-768 secret ‖ HQC-192 secret ‖ threshold anchor secret, with context binding)`, all three required, no subset fallback; the KEK wraps a random per-object DEK. That resembles Giacon, Heuer and Poettering's parallel combiners (GHP18), whose theorem requires a split-key PRF core fed the secrets with the ciphertexts. NVQ4 is not that theorem instantiated: it adds a non-KEM symmetric third input and uses HKDF-SHA-384 where the results assume a split-key PRF or random oracle. What has been executed in this paper's annex is whole-envelope behaviour (Annex P-29, P-32). The stronger behavioural claim — that no single KEM secret, and neither pair of KEM secrets without the anchor, recovers the key — rests on programme-internal tests that are not in the annex [asserted — not independently checkable]. The general claim — confidentiality holds if at least one of the three legs remains secret — is a plausible conjecture, graded [specified], pending proof or review.

**The strongest claim rests on an unendorsed assumption, and on the weakest leg.** Confidentiality after *both* KEM families fall rests on A-EXT: that the key derivation, the AES-256-GCM body, and the HMAC construction leak nothing helping an adversary who lacks the 32-byte anchor secret. No independent reviewer has endorsed, qualified, or rejected A-EXT. A symmetric secret has no hardness assumption to hide behind — its security is its custody — which today is the weakest in the system (Section 9.3), and it is held per epoch set, not per object, so one copying event exposes it for every envelope in that epoch.

**Feldman-VSS disclosure for the anchor backup path.** The anchor secret's backup path uses Pedersen DKG with Feldman VSS; Feldman verification data (g^share) is only discrete-log-hiding, so a cryptographically relevant quantum computer could recover shares below threshold from harvested transcripts — the anchor leg's backup path therefore carries a pre-quantum assumption, disclosed here as a limitation / open problem.

We publish the terms of reference for an independent review; a review not answering each item has not reviewed the combiner. (1) Split-key suitability of HKDF-SHA-384 as instantiated, in each position, classically and quantumly — or must the construction change? (2) Injectivity of the context encoding across profiles, epochs, and envelopes. (3) A-EXT, ruled on directly. (4) The Fujisaki–Okamoto validity checker: re-encryption validity for both KEMs, implicit rejection preserved, no new timing/error distinctions — and is its 1,000-attempt budget per epoch (a target never measured at full count) correctly enforced and chosen given HQC's non-zero decoding failure rate? (5) Oracle composition against failure-oracle and reaction attacks on each KEM. (6) liboqs 0.16.0 fitness, side-channel caveats, and HQC parameter finalisation. (7) Key reuse against the theorems' hypotheses, as tightened in recent work on GHP18. (8) Re-wrap soundness: can any chain yield an envelope depending on a subset, or a broken component? (9) Custody as assumption: what must hold for A-EXT to be a deployment claim, not a modelling convenience?

**HQC is not yet a standard.** ML-KEM is FIPS 203; HQC was selected by NIST in March 2025 as a backup mechanism, but no FIPS standard exists yet, its parameters may change, and the implementation here is the liboqs reference implementation, not side-channel-hardened. Both KEMs share one library, build pipeline, host, and the SHA-2 family: independence holds in the algebra, while implementation, operator, and hash family are shared. **Side-channel evaluation is likewise narrow:** one campaign on one limb of HQC decapsulation [asserted — not independently checkable; no citable report is included in this paper's evidence], not an evaluation of the full open path. We claim only uniform API errors, unconditional dual decapsulation, and budgeted attempts; that the oracle surface is closed has not been shown.

### 9.3 System limitations as demonstrated

**Custody is single-machine.** Custodians are simulated; the distributed mode verified today separates custodian processes on one machine under one administrative domain (Stage 1, Section 4.2). Host compromise defeats the separation, and multi-machine, multi-domain custody is unbuilt. The `FileKeyStore` holds material **cleartext at rest** under file permissions (0600). PKCS#11 is configuration-only, untested against any HSM or even SoftHSM.

**Persistence is opt-in, off by default, and unwired where it matters.** With G6 off, a restart loses the epoch keys and the Passport master key: old envelopes cannot open, old entries fail verification. In the wired service G6 is not yet ported to the CLI, its share-bundle custody is simulated, and its Passport master key is not G6-persisted [asserted — not independently checkable]. Section 9.4 makes G6-on-and-proven a condition of adoption.

**The Passport, as demonstrated, is a local, single-operator log.** Its HMAC-SHA-384 chain is keyed under a master key the operator holds in-process, so against the operator it provides no integrity: the unanchored tail can be rewritten, re-chained trivially, with negligible computation, and checkpointed. Checkpoint countersignatures — the designed control — are a multisignature of simulated custodians, not a true threshold scheme, and carry no independent weight. Anchoring is periodic, so events are tamper-evident against the operator only after the first anchor committing to them; the rewrite window is the anchor interval. What anchoring proves must be stated narrowly: a hash existed no later than a named block, and alteration of the history under that root is thereafter detectable. It does not prove any event happened as described — a false entry anchored promptly verifies flawlessly for thirty years — proves nothing about any plaintext, cannot prove completeness (a second, unanchored history is unconstrained), and supplies no fine-grained time: block timestamps are miner assertions bounded by the median time past and a two-hour forward tolerance, so "anchored in block *N*" is supportable, an exact wall-clock time is not, and a pending calendar attestation is a promise, not a Bitcoin timestamp. Verifiability in thirty years requires preserving the proof artefact itself; lose the `.ots` proof file and the commitment is practically undiscoverable.

**Governance authority is simulated:** curator and burn-board thresholds are caller-asserted numbers, not independently held authority. For ABSOLUTE, the five-depot pad network is a design, not deployed; entropy is `os.urandom`, not an assessed quantum random number generator; coverage is capped at USD 250,000 *declared* value per estate — declared value only: seals without a declaration fall outside the accounting, so the cap is a tripwire against drift, not a bound on protected value (Section 4.5).

**A silent copy of an anchor share is undetectable by construction (R-ACSP-1).** The system detects *use* of a canary share, not a copy made and never used — and for a "copy now, use in twenty years" threat model the dormant copy is the central case.

**Burn is not erasure, confirmed by execution (A09b).** A burn destroys the service's own key material and refuses opens through the service [demonstrated — Annex P-32, F3]. Material copied *before* the burn, imported into a fresh store through the system's import path, opens the pre-burn envelopes byte-identically [demonstrated — Annex P-32, F3/A09b]. Burn is revocation plus service-level invalidation, never erasure against a prior-copy holder.

**A further defect was found by the failure proofs — and fixed before publication.** After the burn in Annex P-32 had destroyed the key service's envelope material — so opening the pre-burn envelope through the service correctly failed — a supplementary call to the F1 threshold key service, `reconstruct_epoch_secret` for that same burned epoch, succeeded and returned the epoch's anchor secret. The burn had not marked the F1 epoch record as burned, so the burned-state refusal in that service's reconstruction path never fired. Scope at discovery: the anchor secret alone was returned; without the destroyed KEM decapsulation keys the envelope did not open through the service. But a burn that retires an epoch in one component while a sibling component still reconstructs that epoch's anchor secret on request has not retired the epoch. The fix propagates the burn's declared outcome into the F1 record at burn time — destroying its threshold shares and backup keys — and makes every F1 material path (reconstruction, seed-to-keypair regeneration, backup, refresh, restore) sync from the store burn before serving, so no burn path can leave the record behind. The failure proof was re-run against the fix (Annex P-32, post-fix re-run): post-burn reconstruction is refused, and the added regression suite passes 5 of 5. Every burn claim here remains a service-level claim about the components the proofs exercised — no wider — and the episode is itself the standing warning: components the burn does not reach keep whatever the burn was supposed to retire, which is why the production gates in Section 8.4 stand unchanged.

**A known deadlock is open.** DD25-CC2, a seal/burn race that can deadlock the service, was observed on pristine main; its test is deselected from the green suite rather than passing in it [asserted — not independently checkable]. The early-exit classes — burned epoch, malformed envelope — are grossly timing-distinguishable from decapsulation failure; whether to pad them is undecided (CC-4).

### 9.4 Operational limitations

**Every failure direction is refusal.** Quorum lost, beacon stale, budget exhausted, epoch burned, G6 off at restart: the system does not fall back. That is correct for confidentiality and dangerous for an archive. The construction is defender-OR for confidentiality and AND for liveness. NIRVQ provides no availability layer; availability is the operator's problem by design.

**The binding constraint over thirty years is organisational.** A secret sealed in 2027 must be openable in 2057 by an organisation that may have changed name, owners, jurisdiction, and entire staff. Holders retire, resign, die, lose passphrases, become unlocatable; holder organisations dissolve. Lose three of five holders, slowly and innocently, and those epochs are permanently unopenable. Departures cut the other way: copies taken are undetectably retained (R-ACSP-1); shares surrendered were destroyed only by attestation. Re-sharing needs a quorum of remaining holders, so an operator can learn it is below effective quorum only when it tries to open something — plausibly during the incident the archive was sealed for. Shares must therefore be held by roles with institutional succession, with joiner/leaver re-sharing.

**The ceremony and drill burden is permanent, and decayed discipline is worse than none.** Operators must sustain for decades: share-holder assembly, re-wrap and burn-board quorums, restore drills, and anchor verification. Drills are meaningful only if each produces independently checkable evidence, witnessed by someone other than its performer, and a missed drill expires the archive's stated assurance until re-performed.

Adoption is defensible only when **every** item in the one canonical gate list in Section 8.4 holds; any unchecked item is recorded, accepted residual risk. Section 8.4's list is the governing list — this section does not maintain a separate checklist.

### 9.5 Evidence limitations

The Proof Annex establishes less than a casual reading of its pass results suggests. The demonstrations ran on the reference build, on one machine, with simulated custodians — the backend's own label, carried through unchanged, is SIMULATED CUSTODIANS; the checkpoint countersignature is a simulated multisignature; the Passport logs in the seal, migration, and failure proofs are local and unanchored; verifier step V-11 is NOT-EVALUATED; burn authorisation is the in-process simulated-curator procedure, graded PROCEDURE-ONLY. It demonstrates the specified lifecycle in that configuration: a synthetic seed backup sealed, opened byte-identically, and verified; an epoch rotation re-wrapping the header with the payload ciphertext byte-identical — no primitive swap demonstrated, because the current tree does not support one; failure under insufficient quorum, tampering, and post-burn opening through the service; and Section 9.3's two disclosures. It does not demonstrate distributed custody, hardware-backed keys, independent governance, or security against a compromised host, because none was present.

The paper's own demonstration anchor has confirmed since first writing: Annex P-30 is confirmed in Bitcoin block [979218](https://mempool.space/block/979218) (anchoring transaction [696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb](https://mempool.space/tx/696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb)); it does not inherit the separate precedent anchor in Bitcoin block [979115](https://mempool.space/block/979115) (precedent manifest and proof shipped in the evidence bundle; see Annex P-30). Annex P-33's measurements came from one shared virtual machine (AMD EPYC 9D25, 4 vCPU, lightly loaded): the constant 10,495-byte envelope overhead is a construction fact, but the latencies (medians 16.8 ms seal, 25.7 ms open, 42.0 ms re-wrap) measure that machine in that run and are not platform guarantees.

Finally, the authorship discount, stated by the authors. Problem statement, horizons, tier mapping, and solution are all the vendor's. What would retire the discount: an independent review by named external reviewers, answering Section 9.2 and published in full; published negative results, including Section 9.3's defect and Section 9.1's concessions, falsifiable claims a sceptic can check and the authors can lose on; and a credible exit — an open envelope format and permissively licensed reference opener. Until those exist, the discounted weight is the correct one.

### 9.6 Open problems for the field

**Archive-focused post-quantum research is thin where this paper needs it thick.** The literature and deployments concentrate on data in transit — TLS, messaging, SSH. Data at rest over decades has no counterparty and no handshake, and its problems are comparatively unworked: combiners analysed for the multi-input, non-KEM-component, epoch-reuse setting of Section 9.2; failure-oracle and side-channel evaluation of composed open paths; provenance constructions giving a single-operator log independent authenticity without a trusted party; and empirical retention evidence — operators do not publish how long each archive class is kept or under what wrapping, so this paper's horizons are in the main [estimate].

**No regulator yet requires any of this.** Searching the retention regimes governing these operators — US BSA/FinCEN and OFAC record-keeping, SEC rules, and in the EU MiCA, the AML Regulation, DORA, and NIS2 — found no rule naming a post-quantum algorithm, hybrid wrap, or re-wrapping deadline for retained records. The nearest pressure is indirect: DORA and NIS2 require cryptography policies tracking the state of the art, without naming post-quantum cryptography or a date; PCI DSS requires an inventory, not migration.

**The coin-side migration is others' work, and unfinished.** Bitcoin's own post-quantum path is a consensus process this paper does not participate in and cannot complete; its proposals remain drafts, and no deployed mechanism today moves an exposed coin to post-quantum safety. The archive problem neither waits for it nor is solved by it: even a successful coin-side migration leaves every already-copied archive exactly as exposed, because consensus governs what the chain accepts, not what an adversary has harvested off it. And the reverse holds: sealing an operator's backups with NIRVQ does nothing for that operator's coins.

---

## 10. Related work

Every primitive used in this paper is established, in several cases decades old and in production at internet scale. This section positions the work against that prior art and states, at the end, the maximum novelty claim the evidence supports.

**Hybrid KEM combiners.** Giacon, Heuer, and Poettering (PKC 2018) formalised KEM combiners: if the core function is a split-key PRF, the combined construction is IND-CCA secure as long as at least one ingredient KEM is — that property is their theorem, refined by Don, Fehr, and Huang (TCC 2022) and by Millerjord, Stebila, and Steckel (2025). Production hybrids run at internet scale for data *in transit*: TLS 1.3's X25519MLKEM768 group (RFC 10024, 2026; general design in RFC 9954), OpenSSH's default hybrid, Signal's PQXDH, and Apple's PQ3. X-Wing (Barbosa et al., 2024) is a concrete, proved combiner for ML-KEM-768 with X25519. NIRVQ instantiates a combiner for data *at rest* — no live counterparty, no handshake — with more components, including a symmetric anchor leg the published theorems do not cover. It does not invent combining, and Section 4.1 explains why it cannot borrow the theorems' authority by resemblance. Our answer to why the standardised alternatives do not serve is the at-rest lifecycle — governed re-wrap of a stored wrap, over decades, with no counterparty — and reviewers should judge whether that answer suffices.
**Bitcoin protocol-layer post-quantum work.** As of the research cut-off, 8 December 2026, Bitcoin has no activated post-quantum consensus rule, no chosen post-quantum signature scheme, and no scheduled soft fork for quantum resistance. BIP-360 (Draft, v0.12.1, 24 July 2026) is now **Pay-to-Merkle-Root (P2MR)** — renamed from Pay-to-Quantum-Resistant-Hash via Pay-to-Tapscript-Hash — and adds *no* post-quantum signature: it removes Taproot's key-path spend so an output commits only to a script-tree Merkle root, resisting long-exposure but not short-exposure (mempool) attacks. ML-DSA and SLH-DSA are named only as candidates for a separate, future signature proposal; secondary coverage describing BIP-360 as "Bitcoin's post-quantum signature proposal" describes the superseded 2024 draft. BIP-361 (Draft, Informational) proposes migration and legacy-signature sunset — stopping sends to vulnerable outputs roughly three years after its activation and encumbering legacy spends with a quantum-safe rescue protocol roughly five years after activation — and lists its dependency on the unwritten signature proposal as "TBD". Around those drafts sit SHRINCS (a draft specification, not a BIP: a stateful hash-based scheme with a stateless SLH-DSA fallback, 48-byte public key and 548–4,619-byte stateful signatures in the current draft; its widely quoted 324-byte figure is superseded) and SHRIMPS; commit–delay–reveal migration (Stewart et al., 2018); Winternitz signatures via `OP_CAT` (BIP-347, unactivated; conduition, 2025); and Hourglass and QRAMP. Candidate sizes explain the pace: against Schnorr's 32-byte public key and 64-byte signature, Falcon-512 offers an 897-byte key and roughly 666-byte signatures, ML-DSA-44 a 1,312-byte key and 2,420-byte signatures, and SLH-DSA-128s a 32-byte key and 7,856-byte signatures (Chaincode Labs, May 2025; FIPS 204; FIPS 205) [estimate — as published]. All of this work is scoped, in its own texts, to on-chain spending authorisation; none addresses off-chain archives as the protected asset — a gap of remit, not of competence: a consensus protocol cannot legislate what operators store off-chain.
**Timestamping and anchoring.** Haber and Stornetta (1991) introduced hash-linked timestamping with public witnessing; RFC 3161 (2001) standardised trusted timestamp authorities; Guardtime's KSI has provided hash-only timestamping at national-registry scale from 2008; OriginStamp has sold Bitcoin-anchored existence proofs since 2013; and OpenTimestamps (Todd, 2016) is the mechanism Section 6 uses. NIRVQ is a user of a thirty-year-old practice, not its inventor; the only claim available is about *what* is anchored — the lineage of wrap events for a specific sealed object.
**Backup and threshold practice.** BIP-39 (2013), SLIP-39 (SatoshiLabs, 2017) over Shamir's scheme (1979), Codex32 / BIP-93 (2023), output descriptors (BIP-380 series), and PSBT are boring, multiply implemented standards whose recovery does not depend on one vendor — the bar any new format must clear, and the reason Section 8 demands an open format and a reference opener. Steel media solve media durability while storing the secret in the clear. LND's static channel backups (2019) are the closest Bitcoin-native precedent for a small encrypted operator-data object whose loss costs money — with no migration story, because channels are short-lived. Scripted key ceremonies are likewise prior art: the IANA DNSSEC root ceremonies (from 2010), the Zcash Sprout and Powers of Tau ceremonies (2016; 2017–2018), and the Glacier Protocol (2017). NIRVQ's procedural claim, if any, is adding a *recurring maintenance* ceremony to a one-off setup. Threshold signing by multi-party computation (for example MPC-CMP) answers a different question — how several parties sign repeatedly, online, without assembling the key — and must not be conflated with threshold archive sealing. Owner-absent re-encryption also has prior art: proxy re-encryption (Blaze, Bleumer, and Strauss, 1998; Ateniese et al., 2005). NIRVQ's re-wrap is simpler — it re-wraps a 32-byte DEK header, not bulk data — and "simpler application of a known operation to a smaller object" is the correct framing.
**One-time pads.** Miller described the pad in 1882; Vernam patented the teleprinter version in 1919; Shannon proved perfect secrecy in 1949, conditional on key length, randomness, single use, and secrecy. The ABSOLUTE tier is engineering around a known construction, under Shannon's conditions, stated every time the conclusion is.
**The defensible novelty statement.** Hybrid KEM combiners (Giacon, Heuer, and Poettering, 2018), Bitcoin-anchored timestamping (Haber and Stornetta, 1991; OpenTimestamps, Todd, 2016), Shamir threshold sharing (1979; SLIP-39, SatoshiLabs, 2017), and scripted key ceremonies (IANA, from 2010; Glacier Protocol, 2017) are all established practice, and this paper introduces none of them. To the authors' knowledge, prior Bitcoin backup practice addresses loss, theft, and media decay, but does not treat the long-term cryptographic decay of an encrypted operator-data archive as a lifecycle problem to be managed after sealing. The contribution claimed here, if any, is the combination, applied to that neglected object: a diversified post-quantum envelope for data at rest, header-only governed re-wrap as the archive's default lifecycle, and a per-object provenance chain anchored to Bitcoin. Mostly recombined, not wholly new — printed here, not buried.


---

## 11. Conclusion

For the reduced-premise set only — operators who must hold digital, replicated backups of seed-equivalent material or root signing keys, with secrecy horizons plausibly exceeding twenty years [estimate — horizon], compromise total and irreversible, and who today rely on quantum-vulnerable wrapping or password-derived keys — a present-day exposure exists. Copies can be harvested now, undetectably, and opened later by a future CRQC; password-derived copies can be opened now, classically, as the LastPass record shows. That exposure justifies migration on precautionary grounds, without any claim about when a CRQC will arrive.
The migration available *today* is AES-256 with offline, threshold-held random keys — sufficient against the harvest for the copies an operator controls. A diversified post-quantum envelope with header-only re-wrap becomes the recommendation only once it is independently reviewed and production-ready; as of this paper it is neither. What was executed (Annex P-29 to P-33) supports the lifecycle claims at demonstration scale: seal, open, and verification passed (Annex P-29); epoch rotation completed with a byte-identical payload and no primitive swap (Annex P-31); failure behaviour was as required, with the A09b prior-copy limit confirmed and a post-burn reconstruction defect found by the failure proofs, fixed, and re-proved (Annex P-32); the demonstration anchor is confirmed in Bitcoin block 979218 (Annex P-30); and the measured cost is a constant 10,495-byte envelope overhead with tens-of-milliseconds operations at seed-backup scale on the benchmark machine (Annex P-33). No more than that is claimed, and summaries that claim more misquote this paper.
The open gates are restated as commitments: independent cryptographic review of the combiner, engaged and published; anchoring of the Annex P-30 class completing routinely; succession, quorum-loss, and vendor-exit recovery demonstrated rather than designed; and an open envelope format with a permissively licensed reference opener, so trusting this paper never requires trusting its authors' company to survive. The archive problem will still be there when those gates are met — it predates this system, is independent of any protocol change, and survives the removal of every product reference in this paper. 


---

## References

Adams, C., Cain, P., Pinkas, D. & Zuccherato, R. (2001). *RFC 3161: Internet X.509 Public Key Infrastructure Time-Stamp Protocol (TSP).* IETF.

Aggarwal, D., Brennen, G.K., Lee, T., Santha, M. & Tomamichel, M. (2017). "Quantum Attacks on Bitcoin, and How to Protect Against Them." arXiv:1710.10377.

Ateniese, G., et al. (2005). Proxy re-encryption. *NDSS 2005.*

AWS (2024). KMS envelope-encryption documentation; S3 Object Lock documentation.

Babbush, R., et al. (Google Quantum AI, Stanford, Ethereum Foundation) (2026). *Securing Elliptic Curve Cryptocurrencies against Quantum Vulnerabilities: Resource Estimates and Mitigations.* 30 March 2026. arXiv:2603.28846.

Barbosa, M., et al. (2024). "X-Wing: The Hybrid KEM You've Been Looking For." *IACR Communications in Cryptology* 1(1); IACR ePrint 2024/039.

Barmes, I., Bosch, B. & Haalstra, O. (Deloitte) (2020). *Quantum Computers and the Bitcoin Blockchain.* Republished December 2020. [unverified — cited via secondary sources; no live URL verified for this entry]

Beast, H. (2025). Hourglass. bitcoindev mailing list, April 2025. Beast, H. & Casey, M. (2026). Hourglass V2. bitcoindev mailing list, February 2026.

Beast, H., Heilman, E. & Foxen Duke, I. (2024–2026). *BIP-360: Pay-to-Merkle-Root (P2MR)*, v0.12.1 (24 July 2026), Status: Draft. bitcoin/bips repository.

Bendiksen, C. (CoinShares) (2026). *Quantum Vulnerability in Bitcoin: A Manageable Risk.* 6 February 2026.

Binance (2019). Statements of 7 August 2019 and 23 August 2019.

Bitcoin Core project (2016– ). *doc/release-process.md* (master). https://github.com/bitcoin/bitcoin/blob/master/doc/release-process.md

Bitcoin Core project (2025). *Bitcoin Core v30.0 release notes.*

bitcoin.org (2018). *Alert Key and Alert System Vulnerabilities Disclosure.* https://bitcoin.org/en/posts/alert-key-and-vulnerabilities-disclosure

Bitmain (2017). "Antminer Firmware Update — April 2017" statement. With CoinDesk, "Antbleed: Bitcoin's Newest Controversy Explained," 27 April 2017, and *The Register*, Antbleed report, 27 April 2017.

Bitmine Immersion Technologies (2024). FY2024 Form 10-K, risk factors (cited via filing summary).

Blaze, M., Bleumer, G. & Strauss, M. (1998). Proxy re-encryption / atomic proxy cryptography. *Advances in Cryptology — EUROCRYPT 1998.*

BOLT #2. *Peer Protocol for Channel Management.* lightning/bolts. https://github.com/lightning/bolts/blob/master/02-peer-protocol.md

BOLT #3. *Bitcoin Transaction and Script Formats.* lightning/bolts. https://github.com/lightning/bolts/blob/master/03-transactions.md

BOLT #5. *Recommendations for On-chain Transaction Handling.* lightning/bolts. https://github.com/lightning/bolts/blob/master/05-onchain.md

BOLT #8. *Encrypted and Authenticated Transport.* lightning/bolts. https://github.com/lightning/bolts/blob/master/08-transport.md

Bonneau, J. (2012). Password study of ~70 million Yahoo! passwords. *IEEE Symposium on Security and Privacy (IEEE S&P) 2012.*

Cambridge Centre for Alternative Finance (CCAF) (2025). *Cambridge Digital Mining Industry Report.* April 2025.

Canetti, R., Makriyannis, N. & Peled, O. (2020). *MPC-CMP* (threshold ECDSA).

CISA, NSA & NIST (2023). *Quantum-Readiness: Migration to Post-Quantum Cryptography.* 21 August 2023.

Coinbase (2025). Form 8-K, 15 May 2025 (customer-data incident).

conduition (2025). "OP_CAT Enables Winternitz Signatures." bitcoindev mailing list, 8 June 2025.

conduition, Heilman, E., Kudinov, M., Kurbatov, Nick, J., remix7531, et al. (2025–2026). *SHRINCS* draft specification; Delving Bitcoin thread on the SHRINCS draft specification (thread title carries the superseded 324-byte figure; see Section 10 — the current draft's stateful signatures are 548–4,619 bytes).

Connolly, D., et al. (2024–2026). *draft-connolly-cfrg-xwing-kem* (X-Wing). IETF CFRG Internet-Draft.

D-Central (2026). "ASIC Firmware Lock Tracker"; "Mining Firmware Security"; "How to Verify Mining Firmware Authenticity"; "Secure Boot"; Whatsminer M60S signature-error documentation.

Don, J., Fehr, S. & Huang, Y.-H. (2022). Quantum security of a split-key PRF. *TCC 2022*; arXiv:2206.08132.

European Union — legal instruments (Official Journal texts): Directive (EU) 2015/849, Art. 40; Directive (EU) 2018/843; Regulation (EU) 2023/1114 (MiCA), Art. 68; Regulation (EU) 2016/679 (GDPR), Art. 17(3)(b); Regulation (EU) 2022/2554 (DORA); Directive (EU) 2022/2555 (NIS2).

FATF (2012/2019). *Recommendations* 11, 16; *Guidance on Virtual Assets and VASPs.*

FinCEN / FFIEC (2015). *BSA/AML Manual*, App. P; 31 CFR 1010.430, 1020.220, 1020.320.

Gershteyn, I.M. & Alber, J.A. (2026). *Quantum Horizon: An Evaluation of Quantum Computing as a Threat to Bitcoin and Ethereum.* arXiv:2606.14484.

Giacon, F., Heuer, L. & Poettering, B. (2018). "KEM Combiners." *Public-Key Cryptography — PKC 2018*; IACR ePrint 2018/024. [GHP18]

Gidney, C. (2025). "How to Factor 2048 Bit RSA Integers with Less Than a Million Noisy Qubits." arXiv:2505.15917.

Gidney, C. & Ekerå, M. (2021). "How to Factor 2048 Bit RSA Integers in 8 Hours Using 20 Million Noisy Qubits." *Quantum* 5, 433; arXiv:1905.09749.

Glacier Protocol (2017). v0.92+.

Grover, L.K. (1996). Fast quantum mechanical search algorithm. arXiv:quant-ph/9605043.

Haber, S. & Stornetta, W.S. (1991). "How to Time-Stamp a Digital Document." *Journal of Cryptology* 3, 99–111.

Heilman, E. & Sabouri, A. (2024). *BIP-347: OP_CAT in Tapscript* (assigned April 2024). Status: Complete.

IANA / ICANN (2010–2018). DNSSEC Root KSK ceremony scripts & SysTrust reports.

Kaspersky (2019). *Operation ShadowHammer.* https://securelist.com/operation-shadowhammer/89992/

Krawczyk, H. (2010). "Cryptographic Extraction and Key Derivation: The HKDF Scheme." *CRYPTO 2010.*

KrebsOnSecurity (2023; 2025). LastPass vault-theft reporting, September 2023 and March 2025.

Kwiatkowski, K., Kampanakis, P., Westerbaan, B., Stebila, D., et al. (2026). *RFC 10024* (hybrid TLS key-exchange groups). IETF, August 2026. With *RFC 9954* (2026), general hybrid design.

LastPass (2022–2023). Breach disclosures. UK Information Commissioner's Office (ICO) (2025), enforcement outcome.

Ledger (2020). July breach notice; CEO update, 21 December 2020.

Lightning Labs (2019). LND v0.6-beta — Static Channel Backups (SCB) introduced.

LND project. *Recovering Funds From lnd* (`docs/recovery.md`); *Operational Safety Guidelines* (`docs/safety.md`).

Lopp, J., Papathanasiou, C., Smith, I., Ross, J., Vaile, S. & Dallaire-Demers, P.-L. (2026). *BIP-361: Post Quantum Migration and Legacy Signature Sunset.* Status: Draft; Type: Informational; assigned 2026-02-11. bitcoin/bips repository.

Mandiant / Google Cloud (2024). *M-Trends 2024.*

Mascelli, J. & Rodden, M. (2025). "'Harvest Now Decrypt Later': Examining Post-Quantum Cryptography and the Data Privacy Risks for Distributed Ledger Networks." Federal Reserve FEDS 2025-093, September 2025.

Millerjord, Stebila, D. & Steckel (2025). "Split-key PRFs and Extended Hybrid Security for KEM Combiners." *IACR Communications in Cryptology* 2(4).

Milton, A. & Shikhelman, C. (Chaincode Labs) (2025). *Bitcoin and Quantum Computing: Current Status and Future Directions.* May 2025. chaincode.com/bitcoin-post-quantum.pdf

Mosca, M. & Piani, M. (2022). *2022 Quantum Threat Timeline Report.* Global Risk Institute, Toronto, December 2022. [primary — GRI report] (Source of the Mosca inequality, X + Y > Z, and the Global Risk Institute expert survey; see also Mosca, M. (2018), "Cybersecurity in an Era with Quantum Computers: Will We Be Ready?", *IEEE Security & Privacy* 16(5), 38–41.)

Myers, S. & Shull, A. (2018). Plaintext-free rotation. *CT-RSA 2018.*

Nakamoto, S. (2008). *Bitcoin: A Peer-to-Peer Electronic Cash System.* §8, §11.

National Institute of Standards and Technology (NIST) (2024). *FIPS 203: Module-Lattice-Based Key-Encapsulation Mechanism Standard (ML-KEM).* Final, 13 August 2024.

NIST (2024). *FIPS 204: Module-Lattice-Based Digital Signature Standard (ML-DSA).* Final, 13 August 2024.

NIST (2024). *FIPS 205: Stateless Hash-Based Digital Signature Standard (SLH-DSA).* Final, 13 August 2024.

NIST (2016). *IR 8105: Report on Post-Quantum Cryptography.*

NIST (2025). *IR 8545: Status Report on the Fourth Round of the NIST Post-Quantum Cryptography Standardization Process.*

NIST (2026). *IR 8547: Transition to Post-Quantum Cryptography Standards.* Final, 27 October 2026. doi:10.6028/NIST.IR.8547.

National Security Agency (NSA) (2022). *Announcing the Commercial National Security Algorithm Suite 2.0 (CNSA 2.0).* September 2022.

NSA (2024). *CNSA 2.0 FAQ*, v2.1, December 2024.

NSA (2026). NSS PQC advisory, 2 December 2026; *Post-Quantum Cryptography: A Digital Armor* (resource hub article, accessed 2026).

OFAC (2025). Final rule, *Federal Register* Vol. 90, 21 March 2025.

OpenTimestamps project. opentimestamps.org — calendar model; public calendars (Alice, Bob, Finney, Catallaxy).

Ounsworth, M., et al. *draft-ounsworth-cfrg-kem-combiners.* IETF CFRG Internet-Draft.

PCAOB Office of the Investor Advocate (2023). *Investor Advisory: Proof of Reserve Reports.* 8 March 2023. With SEC, 17 CFR 240.17a-4; 17 CFR 210.2-06.

Project Eleven (2025–2026). *Quantum Vulnerability of Bitcoin Addresses*; *Bitcoin Risq List* (February / April 2026).

Roasbeef (ed.) (2026). "Bitcoin Post-Quantum: Active Work and Discussion Tracker." Updated 13 April 2026.

Roetteler, M., Naehrig, M., Svore, K.M. & Lauter, K. (2017). "Quantum Resource Estimates for Computing Elliptic Curve Discrete Logarithms." arXiv:1706.06752.

SatoshiLabs (2017). *SLIP-0039 / SLIP-39: Shamir's Secret-Sharing for Mnemonic Codes.* December 2017.

Shamir, A. (1979). "How to Share a Secret." *Communications of the ACM* 22(11).

Shannon, C.E. (1949). "Communication Theory of Secrecy Systems." *Bell System Technical Journal* 28(4), 656–715.

Shor, P.W. (1994). "Algorithms for Quantum Computation: Discrete Logarithms and Factoring." *Proceedings of the 35th Annual Symposium on Foundations of Computer Science (FOCS).*

Solana Foundation (2022). "Slope Wallet Incident Update." 2 August 2022. https://solana.com/news/8-2-2022-application-wallet-incident

Stewart, D., Ilie, D., Zamyatin, A., Werner, S., Torshizi & Knottenbelt, W. (2018). "Committing to Quantum Resistance: A Slow Defence for Bitcoin Against a Fast Quantum Computing Attack." *Royal Society Open Science* 5:180410. With Ilie, Knottenbelt & Stewart (2019), "Committing to Quantum Resistance, Better."

Todd, P. (2016). "OpenTimestamps: Scalable, Trust-Minimized, Distributed Timestamping with Bitcoin." petertodd.org.

Vernam, G.S. (1919). US Patent 1,310,719.

Webber, M., Elfving, V., Weidt, S. & Hensinger, W. (2022). "The Impact of Hardware Specifications on Reaching Quantum Advantage in the Fault Tolerant Regime." *AVS Quantum Science* 4, 013801.

Wegman, M.N. & Carter, J.L. (1981). "New Hash Functions and Their Use in Authentication and Set Equality." *Journal of Computer and System Sciences* 22(3), 265–279.

Zalka, C. (1999). Grover parallelisation limits. *Physical Review A* 60.

Zcash (2016; 2017–2018). Sprout ceremony (2016); Powers of Tau (2017–2018, Zcash Foundation / Bowe, S.).

### Secondary compilations cited with that label

Axis Intelligence, tabulation of mempool.space 7-day pool shares, 17 July 2026 [estimate] [secondary] · ChainQuery, "Bitcoin Quantum Exposure," UTXO walk at block 978,978, 6 December 2026; "OP_RETURN: Bitcoin's Data Layer"; "Taproot Activation" [secondary] · Glassnode figures, May 2026 / November 2026 [secondary] · Santala Research, "Bitcoin Quantum Proposals 2026: P2MR, SHRINCS, BIP-361 Explained," status as of 1 December 2026 [secondary] · Spark (Money), "Should Bitcoin Stop Changing? The Ossification Debate"; "Bitcoin OP_RETURN Data Storage." [secondary] [unverified — no URLs or access dates are given for these secondary compilations]

### Internal sources (provenance only — not external bibliography)

NIRVQ Team. *Architecture Annex for Bitcoin Infrastructure Evaluators* (`ARCHITECTURE.md`). NIRVQ Team. *NIRVQ for Bitcoin Infrastructure — Solution Overview* (`SOLUTION.md`), including §6, the 90-day design-partner pilot drawn on in Section 8.3. Programme research and adversarial tracks 01–24 and Proof Annex entries P-29–P-33 (tracks 29–33), on file with the authors.

---

*End of paper. Appendix A (Proof Annex, entries P-29–P-33) follows below and is part of this document; the standalone evidence bundle (`evidence/`) accompanies it.*

---

## Appendix A — Proof Annex

### Proof Annex: Executed Evidence (P-29 – P-33)

This annex records five executed-evidence proofs for the NIRVQ
system, run on 2026-12-08 against the production-verification tree
(`nirvqHQ/nirvq-system`, private). Each entry states the claim, the
exact commands run, the environment, the key outputs quoted verbatim,
the SHA-256 of every artefact shipped in the standalone evidence
bundle (`evidence/`, see `evidence/README.md`), and the result.

**Common environment (P-29, P-31, P-32 unless noted):** code tree
`~/workspace/nirvq-prod-verify/nirvq-system-main` (unmodified; all
state written inside the track directories); interpreter: the tree's
`.venv/bin/python`, **Python 3.12.3**; KEM backend reached only
through the tree's own `RealKemBackend` path — **real liboqs 0.16.0**,
backend label quoted by the service itself:
`REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)`; service:
`WiredSealingService`, profile **VAULT**, key backend **threshold**
(F1 `EpochKeyService`, Pedersen DKG dual sharings, SIMULATED
CUSTODIANS — the tree's own label, carried through unchanged).

**Safety basis (all proofs):** the only mnemonic material used is the
published BIP-39 test vector for 128-bit all-zero entropy
(`"abandon" ×11 + "about"`), self-checked in-script
(SHA-256(16 zero bytes)[0] = `0x37`, top nibble `0x3` → last word
"about"). No real seed, key, or entropy was used anywhere. All
custodian keys are simulated demo keys from the tree's demo
construction.

---

### P-29 — Seal / open / verify proof

**Result: PASS (8/8 steps, exit code 0, first run, no retries).**

**Claim.** A synthetic seed-backup document sealed under the wired
sealing service (VAULT, threshold backend, real ML-KEM-768 + HQC-192)
opens back byte-identically, and its Passport transparency-log chain
verifies both in-process and operator-absent from an exported bundle
in a separate process.

**Exact commands run.**

```sh
cd ~/workspace/nirvq-prod-verify/nirvq-system-main
~/workspace/nirvq-prod-verify/nirvq-system-main/.venv/bin/python \
  ~/workspace/nirvq-bitcoin-paper/track29/track29_seed_backup_seal_proof.py
# stdout/stderr captured to output.log; EXIT_CODE: 0

# step 7, run by the script as a subprocess (PYTHONPATH=<tree>/src):
.venv/bin/python -m nirvq.passport.verify_from_log \
  --log track29/bundle/log.jsonl --keys track29/bundle/keys.json \
  --envelope track29/bundle/envelope-c90b265c07c94fd0.bin \
  --registry track29/bundle/registry.json
# exit code 0
```

**Key outputs (quoted).**

- Plaintext: 1,206 B; `plaintext sha256:
  7089d7d5e8870e89aa9b0c38bfed3ec565fbb7b0112f544f0a69d2e1da1cbc95`
- `[PASS] 5-open-byte-identical — opened 1206 B, plaintext 1206 B,
  equal=True, opened sha256=7089d7d5…cbc95`
- Object `c90b265c07c94fd0e2f7f520d7cf0372d25469c43603aeabc7d0ebb22d0a78ac`,
  epoch 1, envelope 11,701 B, envelope SHA-256
  `d8f7673e13f31621ac7a6bd95c317f521b9c2031f86557334847b8882169440a`;
  Passport head
  `d00ced0a6ffa28064dac8fbd8cdd77e0494d86b9a0fc03d0a0f1a77836384ceb0f23b25169098e608084768c304f4042`
- In-process verifier (F2 `ThirdPartyVerifier`): verdict
  **`VERIFIED-LOCAL`**, labels `UNANCHORED`, `LOCAL LOG`; steps
  V-1 – V-10, V-12 – V-15, SUCCESSOR-BINDING and
  LIVE-EPOCH-NOT-BURNED all PASS; V-11 NOT-EVALUATED.
- Standalone bundle verifier (separate process, bundle files only):
  exit 0, verdict **`VERIFIED`**, reason `all evaluated steps pass`,
  evidence grade `LOCAL-LOG-SIMULATED-CUSTODIANS`, with the F-P13
  warnings recorded verbatim in `output.log` (unauthenticated
  caller-supplied keys; unsigned registry; no anchors supplied).

**Bundled artefacts (SHA-256).**

| Bundle path | Bytes | SHA-256 |
|---|---:|---|
| `p29-seal/track29_seed_backup_seal_proof.py` | 14,735 | `29add3927a159eeb51d4bb0dd60dd9306bf83d7668a6e97214c218ff10c5a76b` |
| `p29-seal/output.log` | 6,288 | `b96e07747b089aaadf8290dcf328872006adcee898d5551b771b224ad8e461a0` |
| `p29-seal/synthetic_seed_backup.json` | 1,206 | `7089d7d5e8870e89aa9b0c38bfed3ec565fbb7b0112f544f0a69d2e1da1cbc95` |
| `p29-seal/sealed_envelope.bin` | 11,701 | `d8f7673e13f31621ac7a6bd95c317f521b9c2031f86557334847b8882169440a` |
| `p29-seal/bundle/envelope-c90b265c07c94fd0.bin` | 11,701 | `d8f7673e13f31621ac7a6bd95c317f521b9c2031f86557334847b8882169440a` |
| `p29-seal/bundle/log.jsonl` | 55,005 | `b744fa513adfb771947bda23deeab763b09ec9347fb400dedb94458bdafea319` |
| `p29-seal/bundle/keys.json` | 47,163 | `8ae1799d0f8fca8321455873ec0acb0ce96852f1ddacf631e5db2bd593ceea37` |
| `p29-seal/bundle/registry.json` | 470 | `27d68f4454d34117200fc15572414366ae12fcc5b53206ae35130926c6985793` |

#### Full raw output — P-29 run log (`p29-seal/output.log`, SHA-256 `b96e07747b089aaadf8290dcf328872006adcee898d5551b771b224ad8e461a0`)

```text
COMMAND: ~/workspace/nirvq-prod-verify/nirvq-system-main/.venv/bin/python ~/workspace/nirvq-bitcoin-paper/track29/track29_seed_backup_seal_proof.py
CWD: /home/hatch/workspace/nirvq-prod-verify/nirvq-system-main
[PASS] 0-test-vector-checksum — SHA-256(16 zero bytes)[0]=0x37 (top nibble 0x3 -> last word index 3 = 'about'), 12 words
BIP-39 seed (published test vector): 5eb00bbddcf069084889a8ab9155568165f5c453ccb85e70811aaed6f6da5fc19a5ac40b389cd370d086206dec8aa6c43daea6690f20ad3d8d48b2d2ce9e38e4
master fingerprint (test vector): 73c5da0a
testnet account xpub m/84'/1'/0' (test vector): tpubDC8msFGeGuwnKG9Upg7DM2b4DaRqg3CUZa5g8v2SRQ6K4NSkxUgd7HsL2R8NfHCTZH4fj15rPCxSw8os9bUaSzLv3ZB7TwyrUcu1qMTxSgN
plaintext document: /home/hatch/workspace/nirvq-bitcoin-paper/track29/synthetic_seed_backup.json (1206 B)
plaintext sha256: 7089d7d5e8870e89aa9b0c38bfed3ec565fbb7b0112f544f0a69d2e1da1cbc95
liboqs-python faulthandler is disabled
backend: REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)
key backend: F1-threshold (EpochKeyService: Pedersen DKG dual sharings, customer-gate tokens; SIMULATED CUSTODIANS)
store: /home/hatch/workspace/nirvq-bitcoin-paper/track29/store/track29.db
passport log: /home/hatch/workspace/nirvq-bitcoin-paper/track29/store/track29.log.jsonl
[PASS] 1-service-constructed-real-kem-threshold — backend_label='REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)'
[PASS] 2-create-threshold-epoch-1 — status=ACTIVE; detail=threshold DKG: vendor (7,4) + customer ((5,3)); anchor secret DKG-defined
[PASS] 3-beacon-heartbeat-accepted-may-seal — heartbeat accepted=True, may_seal=(True, OK)
sealed object metadata: {
  "object_id": "c90b265c07c94fd0e2f7f520d7cf0372d25469c43603aeabc7d0ebb22d0a78ac",
  "profile": "VAULT",
  "epoch_id": 1,
  "envelope_bytes": 11701,
  "body_digest": "62f3f7036242b4c78128a9074466050bcd023b50b6154af2a24e861f15a26bf523c1c5e0053c1501b5881a9a6a2ede93",
  "stub": "ea6a45471ed7b9df56b3d600ed02f4984a7e105a42eb0127b5c5e94a0613132a",
  "label": "seed-backup-track29",
  "chain": "bitcoin",
  "status": "LIVE",
  "passport_version": "NIRVQ-PASSPORT-v0.1-LOCAL",
  "passport_head": "d00ced0a6ffa28064dac8fbd8cdd77e0494d86b9a0fc03d0a0f1a77836384ceb0f23b25169098e608084768c304f4042",
  "anchoring": "UNANCHORED \u2014 LOCAL LOG only; threshold PQ signatures + external anchoring Absent (F2 not landed); beacon staleness gate Absent (F3)",
  "backend": "REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)",
  "key_backend": "F1-threshold (EpochKeyService: Pedersen DKG dual sharings, customer-gate tokens; SIMULATED CUSTODIANS)"
}
sealed envelope: /home/hatch/workspace/nirvq-bitcoin-paper/track29/sealed_envelope.bin (11701 B)
envelope sha256: d8f7673e13f31621ac7a6bd95c317f521b9c2031f86557334847b8882169440a
[PASS] 4-seal-seed-backup-vault-epoch-1 — object_id=c90b265c07c94fd0e2f7f520d7cf0372d25469c43603aeabc7d0ebb22d0a78ac, envelope_bytes=11701, body_digest=62f3f7036242b4c78128a9074466050b…
[PASS] 5-open-byte-identical — opened 1206 B, plaintext 1206 B, equal=True, opened sha256=7089d7d5e8870e89aa9b0c38bfed3ec565fbb7b0112f544f0a69d2e1da1cbc95
verify_from_log verdict (in-process, F2 ThirdPartyVerifier):
{
  "object_id": "c90b265c07c94fd0e2f7f520d7cf0372d25469c43603aeabc7d0ebb22d0a78ac",
  "verdict": "VERIFIED-LOCAL",
  "labels": [
    "UNANCHORED",
    "LOCAL LOG"
  ],
  "steps": {
    "V-1": "PASS",
    "V-2": "PASS",
    "V-3": "PASS",
    "V-4": "PASS",
    "V-5": "PASS",
    "V-6": "PASS",
    "V-7": "PASS",
    "V-8": "PASS",
    "V-9": "PASS",
    "V-10": "PASS",
    "V-11": "NOT-EVALUATED",
    "V-12": "PASS",
    "V-13": "PASS",
    "V-14": "PASS",
    "V-15": "PASS",
    "SUCCESSOR-BINDING": "PASS",
    "LIVE-EPOCH-NOT-BURNED": "PASS"
  },
  "failed_step": null,
  "failure": null,
  "note": "Phase 2 verification via F2 ThirdPartyVerifier (V-1\u2013V-15): log + public keys alone. Threshold PQ signatures are the F2 simulated 5-of-9 ML-DSA-65 multisignature; external anchoring Absent \u2014 the log is LOCAL (OP-07 OPEN). V-11 NOT-EVALUATED (no BLS evidence, F3). This is NOT a bare VERIFIED Passport verdict."
}
[PASS] 6-verify-from-log-verified-local — verdict=VERIFIED-LOCAL, labels=['UNANCHORED', 'LOCAL LOG'], evaluated steps=['LIVE-EPOCH-NOT-BURNED', 'SUCCESSOR-BINDING', 'V-1', 'V-10', 'V-12', 'V-13', 'V-14', 'V-15', 'V-2', 'V-3', 'V-4', 'V-5', 'V-6', 'V-7', 'V-8', 'V-9']
bundle: {
  "log": "/home/hatch/workspace/nirvq-bitcoin-paper/track29/bundle/log.jsonl",
  "keys": "/home/hatch/workspace/nirvq-bitcoin-paper/track29/bundle/keys.json",
  "registry": "/home/hatch/workspace/nirvq-bitcoin-paper/track29/bundle/registry.json",
  "envelopes": {
    "c90b265c07c94fd0e2f7f520d7cf0372d25469c43603aeabc7d0ebb22d0a78ac": "/home/hatch/workspace/nirvq-bitcoin-paper/track29/bundle/envelope-c90b265c07c94fd0.bin"
  }
}
standalone verifier stdout:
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
  "object_id": "c90b265c07c94fd0e2f7f520d7cf0372d25469c43603aeabc7d0ebb22d0a78ac",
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

standalone verifier stderr:
warning: verifying with unauthenticated custodian/witness keys (no --pins supplied); VERIFIED rests on caller-supplied keys (F-P13)
warning: registry is unsigned (no signature_hex); V-2/V-5/V-7/V-8/V-9/V-15 rest on caller-supplied, unauthenticated values (F-P13)
warning: no anchors supplied (--anchors); the verdict rests on the operator's log alone (UNANCHORED, plan 07 §2.4)
liboqs-python faulthandler is disabled

standalone verifier exit code: 0
standalone verifier verdict field: 'VERIFIED'
[PASS] 7-standalone-bundle-verify-verified — separate process, bundle files only: exit 0, verdict 'VERIFIED'

8/8 steps PASS
TRACK29 RESULT: ALL STEPS PASS
EXIT_CODE: 0
```

---

### P-30 — Bitcoin anchor proof (OpenTimestamps)

**Result: CONFIRMED — proof created and submitted
2026-12-08T00:05:59Z; upgraded the same day to a Bitcoin
block-header attestation: Bitcoin block [979218](https://mempool.space/block/979218)
(block time 2026-12-08 00:29:06 UTC), anchoring transaction
[696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb](https://mempool.space/tx/696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb).**

**Claim.** The P-29 Passport checkpoint (Merkle root, SHA-384:
`d00ced0a6ffa28064dac8fbd8cdd77e0494d86b9a0fc03d0a0f1a77836384ceb0f23b25169098e608084768c304f4042`
— single-entry batch, so root == SEAL entry_hash == Passport head)
was packaged into an anchor manifest built with the tree's own
Merkle code, and the manifest was stamped with OpenTimestamps on
**2026-12-08T00:05:59Z**, submitting to 3 calendar pools (4 calendar
endpoints).

**Exact commands run.**

```sh
# build the manifest (tree Merkle code, copies only) — exit 0, PASS
~/workspace/nirvq-prod-verify/nirvq-system-main/.venv/bin/python \
  track30_build_anchor_manifest.py
# stamp — exit 0
ots stamp ANCHOR-MANIFEST.json
ots info ANCHOR-MANIFEST.json.ots        # exit 0
ots verify -f ANCHOR-MANIFEST.json ANCHOR-MANIFEST.json.ots
# exit 1 — per calendar: "Pending confirmation in Bitcoin blockchain" ×4
ots upgrade ANCHOR-MANIFEST.json.ots
# exit 1 — "Failed! Timestamp not complete" (nothing to upgrade yet)
```

Tooling: `ots` v0.8.0 (opentimestamps-client 0.8.0, opentimestamps
0.5.0, python-bitcoinlib 0.12.2), Python 3.12.3, from the tree's venv
(`ots` is absent from the system PATH).

**Key outputs (quoted).**

- Manifest SHA-256 (the hash OpenTimestamps commits):
  `4c2a395d2757632ed5540da8818066cd9436a8841de28d9db684f87b5261399a`;
  `ots info` independently reports the same file hash.
- `.ots` SHA-256 (upgraded proof, as now bundled):
  `cbdb5b992691dfeee14b99b47f7de3b535d6eb8e51d1546218c2dc2a8dbf4b89`
  (1,772 B). The original pending proof was 805 B, SHA-256
  `d2a0e822f167418e92476d08508d8c8c5bcda5778233ea20a3d40d73b071f6d0`.
- State at submission: exactly **4 `PendingAttestation`s**
  (calendars `alice.btc.calendar.opentimestamps.org`,
  `bob.btc.calendar.opentimestamps.org`,
  `btc.calendar.catallaxy.com`,
  `finney.calendar.eternitywall.com`); no
  BitcoinBlockHeaderAttestation was present at that time.
- State after the 2026-12-08 upgrade (the bundled proof): the bob
  branch carries a `BitcoinBlockHeaderAttestation` at height
  **979218** — block [979218](https://mempool.space/block/979218), block merkle root
  `4e8ef3692b6beba11a5b95a27a411105c26ce4080f63ca30ae75eb3db1d24bb7`
  (matching the block's published merkle root), anchoring
  transaction [696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb](https://mempool.space/tx/696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb).
  The alice, catallaxy and finney branches remain
  `PendingAttestation`; one completed attestation is sufficient.
- Precedent (a different, earlier proof, **not** this anchor): the
  tree's precedent anchor was confirmed in **Bitcoin block
  [979115](https://mempool.space/block/979115)**. This track's proof does not inherit that
  confirmation; its block-979218 confirmation above is its own.

**Reader's verification.** The calendars aggregated the submission
into Bitcoin block 979218, and the bundled proof has already been
upgraded; a reader verifies it with:

```sh
cd evidence/p30-anchor
ots upgrade ANCHOR-MANIFEST.json.ots
ots verify -f ANCHOR-MANIFEST.json ANCHOR-MANIFEST.json.ots
# success prints "Success! Bitcoin block <height> attests existence
# as of <unix time>" — that height is this anchor's confirmation
sha256sum ANCHOR-MANIFEST.json
# must equal 4c2a395d2757632ed5540da8818066cd9436a8841de28d9db684f87b5261399a
```

The correct label is now **Bitcoin-confirmed (block 979218)**;
before the upgrade it was calendar-attested / Bitcoin-pending, and
the run log below records that earlier state. The confirmation can
also be inspected directly on a public block explorer: block
[979218](https://mempool.space/block/979218), anchoring transaction [696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb](https://mempool.space/tx/696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb).

**Bundled artefacts (SHA-256).**

| Bundle path | Bytes | SHA-256 |
|---|---:|---|
| `p30-anchor/track30_build_anchor_manifest.py` | 7,225 | `18931cda461a6d74b03976fa4a663181a9f95c28781c20499bab6e75b94ffa44` |
| `p30-anchor/output.log` | 11,178 | `440aec993a54364acbcb40d563845b2c9b21d18b251a9b0142c4d627bec39f1c` |
| `p30-anchor/ANCHOR-MANIFEST.json` | 3,396 | `4c2a395d2757632ed5540da8818066cd9436a8841de28d9db684f87b5261399a` |
| `p30-anchor/ANCHOR-MANIFEST.json.ots` | 1,772 | `cbdb5b992691dfeee14b99b47f7de3b535d6eb8e51d1546218c2dc2a8dbf4b89` |
| `p30-anchor/upgrade-verify.log` | 7,521 | `e3b29bc768c55d169642c3ac54e30da1ee89425dbecdf4679a21fd84c4246b7f` |

**Precedent artefacts (shipped, RF-2).** The separate precedent anchor
cited in the paper (Section 6.1) — an earlier programme evidence
manifest confirmed in **Bitcoin block [979115](https://mempool.space/block/979115)** — is shipped in this
bundle so the claim is checkable from the paper plus bundle alone.
Parsing the `.ots` with the OpenTimestamps library shows a
`BitcoinBlockHeaderAttestation` at height **979115**, and the proof's
file hash equals the precedent manifest's SHA-256 below. This
precedent belongs to that manifest only; the P-30 anchor above
has since confirmed in its own right (Bitcoin block [979218](https://mempool.space/block/979218))
and does not inherit this precedent.

| Bundle path | Bytes | SHA-256 |
|---|---:|---|
| `p30-anchor/PRECEDENT-979115-ANCHOR-MANIFEST.json` | 711 | `0ebeb56c4edd38cb153e18bdd879da7cd0a7f15e9a1265269448251124853585` |
| `p30-anchor/PRECEDENT-979115-ANCHOR-MANIFEST.json.ots` | 1,980 | `5020b43b3f255913032d14f0ec6b3b01241294763926cc2d6cb3171427affb38` |

#### Post-upgrade record — `p30-anchor/upgrade-verify.log` (SHA-256 `e3b29bc768c55d169642c3ac54e30da1ee89425dbecdf4679a21fd84c4246b7f`)

The upgrade and verification recorded above, in full:

```text
=== P-30 UPGRADE AND VERIFICATION — 2026-12-08 (post-submission) ===

Original submission: 2026-12-08T00:05:59Z (see output.log).
Original pending proof: 805 B, SHA-256 d2a0e822f167418e92476d08508d8c8c5bcda5778233ea20a3d40d73b071f6d0, 4 PendingAttestations, no Bitcoin attestation.

--- ots upgrade (calendar https://bob.btc.calendar.opentimestamps.org) ---
Got 1 attestation(s) from https://bob.btc.calendar.opentimestamps.org
Success! Timestamp complete
(A whole-proof upgrade attempt against all four calendars aborted on a dropped connection from one calendar; the per-calendar upgrade against bob completed the bob branch. The alice, catallaxy and finney branches remain PendingAttestation in the upgraded proof; one Bitcoin attestation is sufficient.)

--- sha256sum (after upgrade) ---
4c2a395d2757632ed5540da8818066cd9436a8841de28d9db684f87b5261399a  ANCHOR-MANIFEST.json
cbdb5b992691dfeee14b99b47f7de3b535d6eb8e51d1546218c2dc2a8dbf4b89  ANCHOR-MANIFEST.json.ots

--- ots info ANCHOR-MANIFEST.json.ots (full decode, upgraded proof) ---
File sha256 hash: 4c2a395d2757632ed5540da8818066cd9436a8841de28d9db684f87b5261399a
Timestamp:
append 7e8a93ceb8810b20b7e5b4420c21df6d
sha256
 -> append 5f3b00c2eacadedf
    sha256
    append deba264edd8036545ad45b9cdcc48611
    sha256
    prepend b95c273b5a4e23c1710d8e28047dbee8ef81e3f7885ebdc6f3b8bd05195b4a63
    sha256
    append 2507919a49d6b0b35cad3d0a2c1c8254cc556b842dc2bd4803abe0dc2cf517db
    sha256
    append a574b6b7ca8e15821b61fb2b3357bfa58276f1700ae245a4b6731a9a99423c68
    sha256
    prepend 6b1749eb
    append 42c86d309fd4d366
    verify PendingAttestation('https://bob.btc.calendar.opentimestamps.org')
    sha256
    append bdee3854a98396959134de0d167b18ad98c53354fb4f85b8a61f3da2f84ec7a0
    sha256
    prepend c51edb18450588f809753537dd0db121b2420c6cd1cd2fe21c4fe29707ae0917
    sha256
    append e48b800218193b8ef2dc7e43da7fa5c9059301fdf8342fecf31fa30b85e68784
    sha256
    append efa707e70a475966dbd3d83532f97c8a0cf8a76c35ec776bb2d58dbd49434366
    sha256
    append ec0c38ad5072faf423a1ea51203396ba7016b017af1d6f31c6a87d0bef0ffd68
    sha256
    append 9c47e7009500842cbf34672a3f4b59d1eb7a9b91cfb062fa4c9ecf90e51fb07b
    sha256
    prepend 24800bf4ded56f432808f084927c311438cde75619124c7dd297a64a919b545c
    sha256
    prepend 9e1b51b905c8dfd8b073ef5c37dfbc7cadd5bde4dc340790922b617ee4719f8e
    sha256
    append 46144429d68bcfa8964f8bdf535c0feb5572e42ec0359bab70fd97069a506146
    sha256
    prepend b0987236f323490937a024a3fb13f17f6481a2d34ab0dc1fb14f4b7fa838d1b4
    sha256
    append 3248d7c9c5d11e7ccdaa2e0b3ecb2c1f410ba5ca459990eed0ae1679ec8e2617
    sha256
    prepend 01000000012662bc40186a9b6962f27a488af3fece403fd86c4314f840152bb54b4fbc47060000000000feffffff02dc3c0000000000001600147d2361da0de4096762db963ff6eb15a7e94b34fa0000000000000000226a20
    append 11f10e00
    # Transaction id 696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb
    sha256
    sha256
    prepend 0e7c9ab1e2e6f0d7d6c826ce9dc23ebd8cbdeb3e828b90a1f6b27322150b7a01
    sha256
    sha256
    append bb0785e27071708e622f3ebc1b16508d424b0d545a95e0e93cbcf0a68092fff2
    sha256
    sha256
    append 7a403d70090d5057947b6eb1274d6ce45dd35d79812861871d71f769871865c0
    sha256
    sha256
    prepend d536f1813ac45715315ad93db9888afa8cd2d38f78c9867dd9d667f1e891b5f1
    sha256
    sha256
    prepend 2cbbaf6c7bdf97de417ef72939a8585c5c86012f51dbda61864fe07599e5ed54
    sha256
    sha256
    append 158d3d5f5569df951cf2030b31bdcbda4d4d34fa6493bb4030598c909b92c6a0
    sha256
    sha256
    append 1d9fb53b3f066ee7d5d55df6c2b721704c229b25788ab51b06f832489675aa75
    sha256
    sha256
    prepend 467731d9597ed1d67668510d71474dcf3a6e8e935624c2ab058794929f618293
    sha256
    sha256
    prepend f99c0bb094e7d2bb0f689ebf57af2055889884df2d3623bc80722366ebbd9a1e
    sha256
    sha256
    append 30f4c8dec729613290829853acf8d094ab27804005ab286c161e7e61e6a5270f
    sha256
    sha256
    append a4d667b899ed4b53c59766358381dbaaa4379388de732029e3b9efd6da0ce127
    sha256
    sha256
    append 350fea67c0a693ee464e556a851f78ae39852fab961739aa70d78905f3f9472e
    sha256
    sha256
    append 3dde0616fd6f642dfdd85100bd2545a58644a95594b68b3535f3f10d43b7125a
    sha256
    sha256
    verify BitcoinBlockHeaderAttestation(979218)
    # Bitcoin block merkle root 4e8ef3692b6beba11a5b95a27a411105c26ce4080f63ca30ae75eb3db1d24bb7
 -> append 977f358ab3ff785b2009fbc8c0d77327
    sha256
    append 601f21bec8eb83f7fe15e86f470717f796a2991ef4d59b1be483573385698686
    sha256
    append 464910eb57822ecaf53ed75eba093f0c3d69e0b7db38109a83a6522e5e201dab
    sha256
    prepend 6b1749ea
    append e0f2b5294a0d6e7d
    verify PendingAttestation('https://btc.calendar.catallaxy.com')
 -> append aeef9ae46e8c49f7
    sha256
    append cf09399ac8f73586131e636ce26330c74c2f6e77742d8aa864d7ab155ce787a8
    sha256
    append 335beeab8762c515f009fc92447592cf
    sha256
    prepend b91e4c6b2f58e7e8a785be55c364cacacd9517cd22688b274ae9cb265ac77e9a
    sha256
    prepend 6b1749ea
    append 83bfc799f3a5325d
    verify PendingAttestation('https://alice.btc.calendar.opentimestamps.org')
 -> append dc6d340979d7df075930808f6cd3e4e5
    sha256
    append 7b8e21b4bbbd5dec029eac3b4fccfc9d9d943cfdab927e55b73d939f89df3e41
    sha256
    append e9b751ff6fb577146751fd603bf55845ead50a7c8c6e3655601ac8925a89b8a2
    sha256
    append 7c9ece425c08be37ecbb155f7d0bfd3e47ea983203eeb87a759955e65c780c86
    sha256
    prepend 6b1749eb
    append f6ee7b8ac1f78129
    verify PendingAttestation('https://finney.calendar.eternitywall.com')


--- Independent cross-check against the Bitcoin blockchain (mempool.space API, fetched 2026-12-08 ~03:17-03:19 UTC) ---
GET https://mempool.space/api/block-height/979218
00000000000000000001307bb8fc4984f36c51a2839f57e6783bac8bafe4d836

GET https://mempool.space/api/block/00000000000000000001307bb8fc4984f36c51a2839f57e6783bac8bafe4d836
{"id":"00000000000000000001307bb8fc4984f36c51a2839f57e6783bac8bafe4d836","height":979218,"timestamp":1796689746,"tx_count":7213,"merkle_root":"4e8ef3692b6beba11a5b95a27a411105c26ce4080f63ca30ae75eb3db1d24bb7","previousblockhash":"0000000000000000000102f7a2660011086afbc5d84f71b0d1c1a9ad63e0d38a"}
Block time 1796689746 = 2026-12-08 00:29:06 UTC.
The block's merkle_root 4e8ef3692b6beba11a5b95a27a411105c26ce4080f63ca30ae75eb3db1d24bb7 equals the merkle root the upgraded proof's BitcoinBlockHeaderAttestation(979218) path computes (see ots info decode above).

GET https://mempool.space/api/tx/696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb
{"txid":"696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb","status":{"confirmed":true,"block_height":979218,"block_hash":"00000000000000000001307bb8fc4984f36c51a2839f57e6783bac8bafe4d836","block_time":1796689746}, ... vout[1] = OP_RETURN OP_PUSHBYTES_32 909c40cbe5db30504004e1f4f47708c1da90a85697c38ba8357c2dcf71bc8b7e ...}
The anchoring transaction id was recovered from the proof itself: walking the upgraded proof's operation path, the value after the transaction-template append/prepend steps and the double SHA-256 is this txid; the explorer record confirms it is in block 979218 and carries an OP_RETURN output.

CONCLUSION: Annex P-30 anchor is CONFIRMED in Bitcoin block 979218 (2026-12-08 00:29:06 UTC), anchoring transaction 696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb.
Block: https://mempool.space/block/979218
Tx:    https://mempool.space/tx/696dac97d935d7df4a44028d11b78747eab7b31b010863724beec785acb3fccb
```

#### Full raw output — P-30 run log (`p30-anchor/output.log`, SHA-256 `440aec993a54364acbcb40d563845b2c9b21d18b251a9b0142c4d627bec39f1c`)

```text
=== STEP 1: build anchor manifest (tree merkle code, copies only) ===
COMMAND: ~/workspace/nirvq-prod-verify/nirvq-system-main/.venv/bin/python track30_build_anchor_manifest.py
checkpoint: index=1 batch_index=0 signed=True valid_signers=5
entry_hashes (1): ['d00ced0a6ffa28064dac8fbd8cdd77e0494d86b9a0fc03d0a0f1a77836384ceb0f23b25169098e608084768c304f4042']
recomputed merkle_root (tree nirvq.passport.merkle.merkle_root): d00ced0a6ffa28064dac8fbd8cdd77e0494d86b9a0fc03d0a0f1a77836384ceb0f23b25169098e608084768c304f4042
checkpoint payload merkle_root:                                d00ced0a6ffa28064dac8fbd8cdd77e0494d86b9a0fc03d0a0f1a77836384ceb0f23b25169098e608084768c304f4042
[PASS] recomputed Merkle root == checkpoint merkle_root (single-leaf batch: root == entry_hash == passport_head)
[PASS] the checkpoint's sole entry is the SEAL entry for object c90b265c07c94fd0e2f7f520d7cf0372d25469c43603aeabc7d0ebb22d0a78ac; entry_hash == passport_head == d00ced0a6ffa28064dac8fbd8cdd77e0494d86b9a0fc03d0a0f1a77836384ceb0f23b25169098e608084768c304f4042
[PASS] head_attestation index=2 binds checkpoint log_hash=10d694f88a8095ce674a258a1292913a828a5462d560515430766c43f103ea8b089d9cb84e57e3e402742df96de6b4e7
  track29_passport_log_bundle: sha256=b744fa513adfb771947bda23deeab763b09ec9347fb400dedb94458bdafea319 bytes=55005
  track29_passport_log_store: sha256=b744fa513adfb771947bda23deeab763b09ec9347fb400dedb94458bdafea319 bytes=55005
  track29_sealed_envelope: sha256=d8f7673e13f31621ac7a6bd95c317f521b9c2031f86557334847b8882169440a bytes=11701
  track29_bundle_envelope: sha256=d8f7673e13f31621ac7a6bd95c317f521b9c2031f86557334847b8882169440a bytes=11701
  track29_bundle_keys: sha256=8ae1799d0f8fca8321455873ec0acb0ce96852f1ddacf631e5db2bd593ceea37 bytes=47163
  track29_bundle_registry: sha256=27d68f4454d34117200fc15572414366ae12fcc5b53206ae35130926c6985793 bytes=470
  track29_synthetic_seed_backup_plaintext: sha256=7089d7d5e8870e89aa9b0c38bfed3ec565fbb7b0112f544f0a69d2e1da1cbc95 bytes=1206
[PASS] envelope SHA-256 matches the Track 29 value; bundle log == store log
manifest written: /home/hatch/workspace/nirvq-bitcoin-paper/track30/anchor/ANCHOR-MANIFEST.json (3396 B)
manifest sha256 (THE HASH OPENTIMESTAMPS COMMITS): 4c2a395d2757632ed5540da8818066cd9436a8841de28d9db684f87b5261399a
TRACK30 MANIFEST: PASS
EXIT_CODE: 0
=== STEP 2: tool versions ===
which ots (system PATH): absent on PATH
ots used: /home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/.venv/bin/ots
v0.8.0
opentimestamps        0.5.0
opentimestamps-client 0.8.0
python-bitcoinlib     0.12.2
Python 3.12.3

=== STEP 3: ots stamp ANCHOR-MANIFEST.json ===
2026-12-08T00:05:59Z
Submitting to remote calendar https://a.pool.opentimestamps.org
Submitting to remote calendar https://b.pool.opentimestamps.org
Submitting to remote calendar https://a.pool.eternitywall.com
Submitting to remote calendar https://ots.btc.catallaxy.com
STAMP_EXIT_CODE: 0
total 8
drwxrws--- 1 root nogroup   88 Dec  8 00:06 .
drwxrws--- 1 root nogroup  118 Dec  8 00:05 ..
-rw-rw---- 1 root nogroup 3396 Dec  8 00:05 ANCHOR-MANIFEST.json
-rw-rw---- 1 root nogroup  805 Dec  8 00:06 ANCHOR-MANIFEST.json.ots
=== STEP 4: ots info ANCHOR-MANIFEST.json.ots ===
File sha256 hash: 4c2a395d2757632ed5540da8818066cd9436a8841de28d9db684f87b5261399a
Timestamp:
append 7e8a93ceb8810b20b7e5b4420c21df6d
sha256
 -> append 5f3b00c2eacadedf
    sha256
    append deba264edd8036545ad45b9cdcc48611
    sha256
    prepend b95c273b5a4e23c1710d8e28047dbee8ef81e3f7885ebdc6f3b8bd05195b4a63
    sha256
    append 2507919a49d6b0b35cad3d0a2c1c8254cc556b842dc2bd4803abe0dc2cf517db
    sha256
    append a574b6b7ca8e15821b61fb2b3357bfa58276f1700ae245a4b6731a9a99423c68
    sha256
    prepend 6b1749eb
    append 42c86d309fd4d366
    verify PendingAttestation('https://bob.btc.calendar.opentimestamps.org')
 -> append 977f358ab3ff785b2009fbc8c0d77327
    sha256
    append 601f21bec8eb83f7fe15e86f470717f796a2991ef4d59b1be483573385698686
    sha256
    append 464910eb57822ecaf53ed75eba093f0c3d69e0b7db38109a83a6522e5e201dab
    sha256
    prepend 6b1749ea
    append e0f2b5294a0d6e7d
    verify PendingAttestation('https://btc.calendar.catallaxy.com')
 -> append aeef9ae46e8c49f7
    sha256
    append cf09399ac8f73586131e636ce26330c74c2f6e77742d8aa864d7ab155ce787a8
    sha256
    append 335beeab8762c515f009fc92447592cf
    sha256
    prepend b91e4c6b2f58e7e8a785be55c364cacacd9517cd22688b274ae9cb265ac77e9a
    sha256
    prepend 6b1749ea
    append 83bfc799f3a5325d
    verify PendingAttestation('https://alice.btc.calendar.opentimestamps.org')
 -> append dc6d340979d7df075930808f6cd3e4e5
    sha256
    append 7b8e21b4bbbd5dec029eac3b4fccfc9d9d943cfdab927e55b73d939f89df3e41
    sha256
    append e9b751ff6fb577146751fd603bf55845ead50a7c8c6e3655601ac8925a89b8a2
    sha256
    append 7c9ece425c08be37ecbb155f7d0bfd3e47ea983203eeb87a759955e65c780c86
    sha256
    prepend 6b1749eb
    append f6ee7b8ac1f78129
    verify PendingAttestation('https://finney.calendar.eternitywall.com')

INFO_EXIT_CODE: 0

=== STEP 5: ots verify -f ANCHOR-MANIFEST.json ANCHOR-MANIFEST.json.ots (expected: pending / no Bitcoin attestation yet) ===
Calendar https://bob.btc.calendar.opentimestamps.org: Pending confirmation in Bitcoin blockchain
Calendar https://btc.calendar.catallaxy.com: Pending confirmation in Bitcoin blockchain
Calendar https://alice.btc.calendar.opentimestamps.org: Pending confirmation in Bitcoin blockchain
Calendar https://finney.calendar.eternitywall.com: Pending confirmation in Bitcoin blockchain
VERIFY_EXIT_CODE: 1

=== STEP 6: ots upgrade ANCHOR-MANIFEST.json.ots (attempt; expected: nothing to upgrade yet) ===
Calendar https://bob.btc.calendar.opentimestamps.org: Pending confirmation in Bitcoin blockchain
Calendar https://btc.calendar.catallaxy.com: Pending confirmation in Bitcoin blockchain
Calendar https://alice.btc.calendar.opentimestamps.org: Pending confirmation in Bitcoin blockchain
Calendar https://finney.calendar.eternitywall.com: Pending confirmation in Bitcoin blockchain
Failed! Timestamp not complete
UPGRADE_EXIT_CODE: 1
total 8
drwxrws--- 1 root nogroup   88 Dec  8 00:06 .
drwxrws--- 1 root nogroup  118 Dec  8 00:05 ..
-rw-rw---- 1 root nogroup 3396 Dec  8 00:05 ANCHOR-MANIFEST.json
-rw-rw---- 1 root nogroup  805 Dec  8 00:06 ANCHOR-MANIFEST.json.ots

=== STEP 7: hashes ===
4c2a395d2757632ed5540da8818066cd9436a8841de28d9db684f87b5261399a  ANCHOR-MANIFEST.json
d2a0e822f167418e92476d08508d8c8c5bcda5778233ea20a3d40d73b071f6d0  ANCHOR-MANIFEST.json.ots

=== STEP 8: ots info after upgrade attempt ===
File sha256 hash: 4c2a395d2757632ed5540da8818066cd9436a8841de28d9db684f87b5261399a
Timestamp:
append 7e8a93ceb8810b20b7e5b4420c21df6d
sha256
 -> append 5f3b00c2eacadedf
    sha256
    append deba264edd8036545ad45b9cdcc48611
    sha256
    prepend b95c273b5a4e23c1710d8e28047dbee8ef81e3f7885ebdc6f3b8bd05195b4a63
    sha256
    append 2507919a49d6b0b35cad3d0a2c1c8254cc556b842dc2bd4803abe0dc2cf517db
    sha256
    append a574b6b7ca8e15821b61fb2b3357bfa58276f1700ae245a4b6731a9a99423c68
    sha256
    prepend 6b1749eb
    append 42c86d309fd4d366
    verify PendingAttestation('https://bob.btc.calendar.opentimestamps.org')
 -> append 977f358ab3ff785b2009fbc8c0d77327
    sha256
    append 601f21bec8eb83f7fe15e86f470717f796a2991ef4d59b1be483573385698686
    sha256
    append 464910eb57822ecaf53ed75eba093f0c3d69e0b7db38109a83a6522e5e201dab
    sha256
    prepend 6b1749ea
    append e0f2b5294a0d6e7d
    verify PendingAttestation('https://btc.calendar.catallaxy.com')
 -> append aeef9ae46e8c49f7
    sha256
    append cf09399ac8f73586131e636ce26330c74c2f6e77742d8aa864d7ab155ce787a8
    sha256
    append 335beeab8762c515f009fc92447592cf
    sha256
    prepend b91e4c6b2f58e7e8a785be55c364cacacd9517cd22688b274ae9cb265ac77e9a
    sha256
    prepend 6b1749ea
    append 83bfc799f3a5325d
    verify PendingAttestation('https://alice.btc.calendar.opentimestamps.org')
 -> append dc6d340979d7df075930808f6cd3e4e5
    sha256
    append 7b8e21b4bbbd5dec029eac3b4fccfc9d9d943cfdab927e55b73d939f89df3e41
    sha256
    append e9b751ff6fb577146751fd603bf55845ead50a7c8c6e3655601ac8925a89b8a2
    sha256
    append 7c9ece425c08be37ecbb155f7d0bfd3e47ea983203eeb87a759955e65c780c86
    sha256
    prepend 6b1749eb
    append f6ee7b8ac1f78129
    verify PendingAttestation('https://finney.calendar.eternitywall.com')

INFO2_EXIT_CODE: 0
=== STEP 9: track29 untouched check (hashes vs Track 29 REPORT.md values) ===
d8f7673e13f31621ac7a6bd95c317f521b9c2031f86557334847b8882169440a  /home/hatch/workspace/nirvq-bitcoin-paper/track29/sealed_envelope.bin
b744fa513adfb771947bda23deeab763b09ec9347fb400dedb94458bdafea319  /home/hatch/workspace/nirvq-bitcoin-paper/track29/bundle/log.jsonl
8ae1799d0f8fca8321455873ec0acb0ce96852f1ddacf631e5db2bd593ceea37  /home/hatch/workspace/nirvq-bitcoin-paper/track29/bundle/keys.json
27d68f4454d34117200fc15572414366ae12fcc5b53206ae35130926c6985793  /home/hatch/workspace/nirvq-bitcoin-paper/track29/bundle/registry.json
d8f7673e13f31621ac7a6bd95c317f521b9c2031f86557334847b8882169440a  /home/hatch/workspace/nirvq-bitcoin-paper/track29/bundle/envelope-c90b265c07c94fd0.bin
expected envelope d8f7673e13f31621ac7a6bd95c317f521b9c2031f86557334847b8882169440a / log b744fa513adfb771947bda23deeab763b09ec9347fb400dedb94458bdafea319 / keys 8ae1799d0f8fca8321455873ec0acb0ce96852f1ddacf631e5db2bd593ceea37 / registry 27d68f4454d34117200fc15572414366ae12fcc5b53206ae35130926c6985793
=== STEP 10: final inventory ===
/home/hatch/workspace/nirvq-bitcoin-paper/track30/REPORT.md
/home/hatch/workspace/nirvq-bitcoin-paper/track30/anchor/ANCHOR-MANIFEST.json
/home/hatch/workspace/nirvq-bitcoin-paper/track30/anchor/ANCHOR-MANIFEST.json.ots
/home/hatch/workspace/nirvq-bitcoin-paper/track30/output.log
/home/hatch/workspace/nirvq-bitcoin-paper/track30/source-copy/REPORT.md
/home/hatch/workspace/nirvq-bitcoin-paper/track30/source-copy/bundle/envelope-c90b265c07c94fd0.bin
/home/hatch/workspace/nirvq-bitcoin-paper/track30/source-copy/bundle/keys.json
/home/hatch/workspace/nirvq-bitcoin-paper/track30/source-copy/bundle/log.jsonl
/home/hatch/workspace/nirvq-bitcoin-paper/track30/source-copy/bundle/registry.json
/home/hatch/workspace/nirvq-bitcoin-paper/track30/source-copy/output.log
/home/hatch/workspace/nirvq-bitcoin-paper/track30/source-copy/sealed_envelope.bin
/home/hatch/workspace/nirvq-bitcoin-paper/track30/source-copy/store/track29.log.jsonl
/home/hatch/workspace/nirvq-bitcoin-paper/track30/source-copy/synthetic_seed_backup.json
/home/hatch/workspace/nirvq-bitcoin-paper/track30/track30_build_anchor_manifest.py

4c2a395d2757632ed5540da8818066cd9436a8841de28d9db684f87b5261399a  /home/hatch/workspace/nirvq-bitcoin-paper/track30/anchor/ANCHOR-MANIFEST.json
d2a0e822f167418e92476d08508d8c8c5bcda5778233ea20a3d40d73b071f6d0  /home/hatch/workspace/nirvq-bitcoin-paper/track30/anchor/ANCHOR-MANIFEST.json.ots
18931cda461a6d74b03976fa4a663181a9f95c28781c20499bab6e75b94ffa44  /home/hatch/workspace/nirvq-bitcoin-paper/track30/track30_build_anchor_manifest.py
915ca4d7c012811df8d6c7fae0a858d561f6bbe107107e56c8be04434440c3b3  /home/hatch/workspace/nirvq-bitcoin-paper/track30/REPORT.md
```

#### Full decoded output — precedent proof (`ots info PRECEDENT-979115-ANCHOR-MANIFEST.json.ots`)

The precedent `.ots` file's SHA-256 is `5020b43b3f255913032d14f0ec6b3b01241294763926cc2d6cb3171427affb38`; its manifest's SHA-256 is `0ebeb56c4edd38cb153e18bdd879da7cd0a7f15e9a1265269448251124853585`. The decoded proof below shows the `BitcoinBlockHeaderAttestation(979115)` and the block's Merkle root (`ae82b2693663868fd8efc1a9522c56a6db1a4dfe451a1ea4d111f6eb8a54909d`) — a reader can reproduce this decoding from the bundled `.ots` with `ots info` alone, without any NIRVQ code:

```text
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
```

---

### P-31 — Migration (re-wrap) proof

**Result: PASS (16/16 steps, exit code 0, first run, no retries).**

**Claim.** An object sealed in epoch 1 was migrated to epoch 2 by
header-only re-wrap (`svc.rewrap_object(object_id, 2)`), where epoch
2 carries independently threshold-DKG-generated key material: the
payload ciphertext is byte-identical across the migration
[log-supported — bundle readers can confirm equal length and
differing hashes, not extract the body], the
Passport log contains a REWRAP entry binding predecessor →
successor, the migrated object opens byte-identically, and after
epoch 1 was burned the predecessor envelope no longer opens.

**Scope note (no overclaim).** The epoch and its key material
rotated; **the algorithm families did not.** Both envelopes are
profile VAULT with identical parameter-set IDs (`params` unchanged:
**ML-KEM-768 + HQC-192 in both epochs**). The tree's re-wrap does not
support swapping primitives or parameter sets, and no such swap is
claimed.

**Exact commands run.**

```sh
cd ~/workspace/nirvq-prod-verify/nirvq-system-main
~/workspace/nirvq-prod-verify/nirvq-system-main/.venv/bin/python \
  ~/workspace/nirvq-bitcoin-paper/track31/track31_migration_rewrap_proof.py
# stdout/stderr captured to output.log; EXIT_CODE: 0
# (standalone bundle verification run by the script as a subprocess,
#  as in P-29; exit 0, verdict 'VERIFIED')
```

**Key outputs (quoted).**

- Object `a0d8dfab5806055d06b3a52ea6ad477ae99142c16d9f8004aac133e076592fb8`;
  both envelopes 11,701 B.
- Payload `body_ciphertext` SHA-256 — **identical before and after**:
  `622ea0197e54c1976bec2e15f01d543f11e4b44184196f2ec30d1c0ef3b85c2f`;
  envelope-carried `body_digest` (SHA-384) identical:
  `908432c8f3e151e06045c47d6016b19408f6a47816dc2033b487c5eb254061a94f2e9028fbfdc8b7b56ac57b823a1c8e`.
  Full-envelope SHA-256 differs (header/wrapping fields only —
  `epochs`, per-slot KEM ciphertexts, `anchor_commitment`,
  `wrapped_dek`, `header_hash`, `tag` changed; `profile`,
  `slot_map`, `object_id`, `params`, ciphertext lengths, `nonce_b`,
  `stub`, body fields unchanged).
- Passport REWRAP entry (read from the durable log file): SEAL entry
  (seq 0, epoch 1, entry_hash `802812ad…647cee`) → REWRAP entry
  (seq 1, epoch 2, entry_hash `c2983a6f…6bddacb`), whose `prev_hash`
  equals the SEAL entry_hash, whose `header_hash` is the predecessor
  envelope's header hash, and whose `extra[0]` equals SHA-384 of the
  successor envelope bytes (independently recomputed — match).
  Service-side SUCCESSOR-BINDING check: PASS, both after the re-wrap
  and after the burn.
- Post-migration open: byte-identical plaintext (SHA-256
  `7089d7d5…cbc95`, equal to P-29's plaintext). Post-burn predecessor
  open: `ERR-OPEN-FAILED`; successor still opens byte-identically;
  `verify_from_log` still VERIFIED-LOCAL after the burn. An F4 ACT
  revocation was also shown to block a new VAULT seal in epoch 2 and,
  once cleared, sealing was restored (step 12, PASS).

**Bundled artefacts (SHA-256).**

| Bundle path | Bytes | SHA-256 |
|---|---:|---|
| `p31-migration/track31_migration_rewrap_proof.py` | 26,825 | `1ff8f1bd352c09d9d3a2842365146b5e682ed3a088cc2f9b34d79d71bc6299d4` |
| `p31-migration/output.log` | 21,220 | `89388721410a51edd84707f45004dd5dd4ff0c13296764390ac31a17f9f113ab` |
| `p31-migration/envelope_before_rewrap.bin` | 11,701 | `1f4dc1531c47c3dd0d1cef41b8b10f9c21f9ea1100812c3b925a2a707d1cd700` |
| `p31-migration/envelope_after_rewrap.bin` | 11,701 | `a80585d8a9819dcae4b55f8430f8ca003b458905048ef99d3a9986d6328a7444` |

#### Full raw output — P-31 run log (`p31-migration/output.log`, SHA-256 `89388721410a51edd84707f45004dd5dd4ff0c13296764390ac31a17f9f113ab`)

```text
COMMAND: .venv/bin/python ~/workspace/nirvq-bitcoin-paper/track31/track31_migration_rewrap_proof.py
CWD: /home/hatch/workspace/nirvq-prod-verify/nirvq-system-main
[PASS] 0-test-vector-checksum — SHA-256(16 zero bytes)[0]=0x37 (top nibble 0x3 -> last word index 3 = 'about'), 12 words
plaintext document: /home/hatch/workspace/nirvq-bitcoin-paper/track31/synthetic_seed_backup.json (1206 B)
plaintext sha256: 7089d7d5e8870e89aa9b0c38bfed3ec565fbb7b0112f544f0a69d2e1da1cbc95
[PASS] 1-plaintext-matches-track29 — track31 plaintext sha256 == track29 plaintext sha256 (7089d7d5e8870e89…)
liboqs-python faulthandler is disabled
backend: REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)
key backend: F1-threshold (EpochKeyService: Pedersen DKG dual sharings, customer-gate tokens; SIMULATED CUSTODIANS)
store: /home/hatch/workspace/nirvq-bitcoin-paper/track31/store/track31.db
passport log: /home/hatch/workspace/nirvq-bitcoin-paper/track31/store/track31.log.jsonl
[PASS] 2-service-constructed-real-kem-threshold — backend_label='REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)'
[PASS] 3-create-threshold-epochs-1-and-2 — epoch1 status=ACTIVE; epoch2 status=ACTIVE; each via F1 threshold DKG (vendor (7,4) + customer (5,3))
[PASS] 4-beacon-heartbeat-accepted-may-seal — heartbeat accepted=True, may_seal=(True, OK)
sealed object metadata: {
  "object_id": "a0d8dfab5806055d06b3a52ea6ad477ae99142c16d9f8004aac133e076592fb8",
  "profile": "VAULT",
  "epoch_id": 1,
  "envelope_bytes": 11701,
  "body_digest": "908432c8f3e151e06045c47d6016b19408f6a47816dc2033b487c5eb254061a94f2e9028fbfdc8b7b56ac57b823a1c8e",
  "stub": "b93452d878486b50f12bb27178333d726d525c64d1469c8f767c239509e3efd0",
  "label": "seed-backup-track31",
  "chain": "bitcoin",
  "status": "LIVE",
  "passport_version": "NIRVQ-PASSPORT-v0.1-LOCAL",
  "passport_head": "802812ad5144a1905ea2549d96b37221d1c3040e9f946438a1c3170a0910ace3affda8bccc8db79658ade72dde647cee",
  "anchoring": "UNANCHORED \u2014 LOCAL LOG only; threshold PQ signatures + external anchoring Absent (F2 not landed); beacon staleness gate Absent (F3)",
  "backend": "REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)",
  "key_backend": "F1-threshold (EpochKeyService: Pedersen DKG dual sharings, customer-gate tokens; SIMULATED CUSTODIANS)"
}
envelope BEFORE re-wrap: /home/hatch/workspace/nirvq-bitcoin-paper/track31/envelope_before_rewrap.bin (11701 B)
envelope-before sha256: 1f4dc1531c47c3dd0d1cef41b8b10f9c21f9ea1100812c3b925a2a707d1cd700
envelope-before sha384: 43a02542c4b1290f3775cc6cffe7dce3fc92854c1e58724beedbdff613629df098830af61bee98bd254c2d073b970eae
[PASS] 5-seal-seed-backup-vault-epoch-1 — object_id=a0d8dfab5806055d06b3a52ea6ad477ae99142c16d9f8004aac133e076592fb8, envelope_bytes=11701, body_digest=908432c8f3e151e06045c47d6016b194…
[PASS] 6-open-before-migration-byte-identical — opened sha256=7089d7d5e8870e89aa9b0c38bfed3ec565fbb7b0112f544f0a69d2e1da1cbc95 == plaintext sha256
envelope BEFORE (parsed fields, hashes only):
{
  "profile": "VAULT",
  "slot_map": 7,
  "object_id": "a0d8dfab5806055d06b3a52ea6ad477ae99142c16d9f8004aac133e076592fb8",
  "epochs": {
    "1": "00000001",
    "2": "00000001",
    "3": "00000001"
  },
  "params": {
    "1": "4d4c2d4b454d2d373638",
    "2": "4851432d313932"
  },
  "cts_sha256": {
    "1": "68d7b6950974ededebb1b3731f6ec1559e72be5b6c58757ff2beb54556e87cff",
    "2": "8d9e5b06cdb27e89cec61f76e23a027f9b26b29404d1bfbd8a70cee8c4bfa1b4"
  },
  "cts_len": {
    "1": 1088,
    "2": 8978
  },
  "anchor_commitment": "5b1fe9f298ed1cd45af0f68a5493d91c17e0d48c84da19bdeb20ef64c41cbd39c7c978c2db9f89f47e1c20aa6d2dac02",
  "nonce_b_sha256": "468f66999860ce95587e04ee16d81f984f224355b1567d60ba897295026948d2",
  "stub": "b93452d878486b50f12bb27178333d726d525c64d1469c8f767c239509e3efd0",
  "wrapped_dek_sha256": "833453057c5f26cd039115130450c576565a6308588cd2ac21ddeb5c8e5f2dc7",
  "wrapped_dek_len": 48,
  "body_ciphertext_sha256": "622ea0197e54c1976bec2e15f01d543f11e4b44184196f2ec30d1c0ef3b85c2f",
  "body_ciphertext_len": 1222,
  "body_digest_sha384": "908432c8f3e151e06045c47d6016b19408f6a47816dc2033b487c5eb254061a94f2e9028fbfdc8b7b56ac57b823a1c8e",
  "header_hash_sha384": "f2ee4f2ec9a43f152aeabe1db1a8bff0c39d78a47e4a5fab009ea4f3a20e2310dc9a239d0ac039e41ae57d705575c75f",
  "tag_sha256": "7932749274573ef4865e36020a656394d0244e1a926294fcc7c63f36966d6427"
}
migrated object metadata: {
  "object_id": "a0d8dfab5806055d06b3a52ea6ad477ae99142c16d9f8004aac133e076592fb8",
  "profile": "VAULT",
  "epoch_id": 2,
  "envelope_bytes": 11701,
  "body_digest": "908432c8f3e151e06045c47d6016b19408f6a47816dc2033b487c5eb254061a94f2e9028fbfdc8b7b56ac57b823a1c8e",
  "stub": "b93452d878486b50f12bb27178333d726d525c64d1469c8f767c239509e3efd0",
  "label": "seed-backup-track31",
  "chain": "bitcoin",
  "status": "LIVE",
  "passport_version": "NIRVQ-PASSPORT-v0.1-LOCAL",
  "passport_head": "c2983a6ffa49d8f1fae1c8f6f0f8f43af028d42146191f1f6852e67e760fc5532ae9f90067160175c1f2a2ba86bddacb",
  "anchoring": "UNANCHORED \u2014 LOCAL LOG only; threshold PQ signatures + external anchoring Absent (F2 not landed); beacon staleness gate Absent (F3)",
  "backend": "REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)",
  "key_backend": "F1-threshold (EpochKeyService: Pedersen DKG dual sharings, customer-gate tokens; SIMULATED CUSTODIANS)"
}
envelope AFTER re-wrap: /home/hatch/workspace/nirvq-bitcoin-paper/track31/envelope_after_rewrap.bin (11701 B)
envelope-after sha256: a80585d8a9819dcae4b55f8430f8ca003b458905048ef99d3a9986d6328a7444
envelope-after sha384: da92131dff6228664a743c036e274384ab9213b1d83bd291f5a0fda02018fd4a3c12643c550dc9b7403a793f8e4f64f3
envelope AFTER (parsed fields, hashes only):
{
  "profile": "VAULT",
  "slot_map": 7,
  "object_id": "a0d8dfab5806055d06b3a52ea6ad477ae99142c16d9f8004aac133e076592fb8",
  "epochs": {
    "1": "00000002",
    "2": "00000002",
    "3": "00000002"
  },
  "params": {
    "1": "4d4c2d4b454d2d373638",
    "2": "4851432d313932"
  },
  "cts_sha256": {
    "1": "62360980a7d664fb7e52b34494899e755b19b83bf032b6787d629af75c9a230e",
    "2": "f88073052dbebe3f2ce2e3749e9321cc34918d99cf2839982fcd8cfa080d0eb6"
  },
  "cts_len": {
    "1": 1088,
    "2": 8978
  },
  "anchor_commitment": "55503e18ac41bd255b108b17debfed89df787f665218c6811b898e6ddaf9f2247354fac52a8e24a824b8bea338935176",
  "nonce_b_sha256": "468f66999860ce95587e04ee16d81f984f224355b1567d60ba897295026948d2",
  "stub": "b93452d878486b50f12bb27178333d726d525c64d1469c8f767c239509e3efd0",
  "wrapped_dek_sha256": "2cb174057c6e89ca2c5561cbb654204c5284321a0c99336ce5d02d128273e316",
  "wrapped_dek_len": 48,
  "body_ciphertext_sha256": "622ea0197e54c1976bec2e15f01d543f11e4b44184196f2ec30d1c0ef3b85c2f",
  "body_ciphertext_len": 1222,
  "body_digest_sha384": "908432c8f3e151e06045c47d6016b19408f6a47816dc2033b487c5eb254061a94f2e9028fbfdc8b7b56ac57b823a1c8e",
  "header_hash_sha384": "cdb5bd455570e1a0cfa3249a0b98b2e949775e915c2608bf84706f95d03fd0f773cb24b1227b72ab3245cf597b5d92e3",
  "tag_sha256": "dd0a1cf6d5b90eb3faa3bf6365182e0397874f31ad0e1ec1b3dc1991d7fc8749"
}
[PASS] 7-rewrap-object-to-epoch-2 — rewrap_object(object_id, 2) -> epoch_id=2, status=LIVE
body_ciphertext bytes equal: True
body_ciphertext sha256 before: 622ea0197e54c1976bec2e15f01d543f11e4b44184196f2ec30d1c0ef3b85c2f
body_ciphertext sha256 after:  622ea0197e54c1976bec2e15f01d543f11e4b44184196f2ec30d1c0ef3b85c2f
body_digest (SHA-384) equal: True
full envelope bytes differ: True
fields CHANGED across re-wrap: ['epochs', 'cts_sha256', 'anchor_commitment', 'wrapped_dek_sha256', 'header_hash_sha384', 'tag_sha256']
fields UNCHANGED across re-wrap: ['profile', 'slot_map', 'object_id', 'params', 'cts_len', 'nonce_b_sha256', 'stub', 'wrapped_dek_len', 'body_ciphertext_sha256', 'body_ciphertext_len', 'body_digest_sha384']
[PASS] 8-payload-body-ciphertext-byte-identical — body_ciphertext bytes + body_digest identical; full envelope differs; changed fields are header/wrapping only: ['epochs', 'cts_sha256', 'anchor_commitment', 'wrapped_dek_sha256', 'header_hash_sha384', 'tag_sha256']
passport entries for object (from log file):
{
  "seq": 0,
  "event": "seal",
  "epoch": 1,
  "entry_hash": "802812ad5144a1905ea2549d96b37221d1c3040e9f946438a1c3170a0910ace3affda8bccc8db79658ade72dde647cee",
  "prev_hash": "000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000",
  "header_hash": "f2ee4f2ec9a43f152aeabe1db1a8bff0c39d78a47e4a5fab009ea4f3a20e2310dc9a239d0ac039e41ae57d705575c75f"
}
  extra: []
{
  "seq": 1,
  "event": "rewrap",
  "epoch": 2,
  "entry_hash": "c2983a6ffa49d8f1fae1c8f6f0f8f43af028d42146191f1f6852e67e760fc5532ae9f90067160175c1f2a2ba86bddacb",
  "prev_hash": "802812ad5144a1905ea2549d96b37221d1c3040e9f946438a1c3170a0910ace3affda8bccc8db79658ade72dde647cee",
  "header_hash": "f2ee4f2ec9a43f152aeabe1db1a8bff0c39d78a47e4a5fab009ea4f3a20e2310dc9a239d0ac039e41ae57d705575c75f"
}
  extra: ['da92131dff6228664a743c036e274384ab9213b1d83bd291f5a0fda02018fd4a3c12643c550dc9b7403a793f8e4f64f3', '000000164e495256512d5245575241502d4154544553542d76310000000b637573746f6469616e2d3000000ced1efc6a61eaaa8b664b0691024a614edde37ff8411687e679b9bc39b1c0853d3024b3289dea88ab151c3b5631324dfd9c90da37705847a5e9687d3eb466497984084b48bd097e89ab821816277d25c91a7ad2b369d4095c37d3b4b9e5e67f905eff7fb6da80cc18c0fa342a574af7b2f0cb1387a2883b4cb9b8c6b0a17ff90d923f27a9452e9dc89784cde2ce65142867dc1c9abdce70ed0b07219aff4e6c8028b28fddb44fdaa36be0374c1dda488102184bfb11a0c9e084a0a67e57e4e4e5ca4b3bdb68362264c667a9426c9d94242db286381402b1791f81b5aa1c1116629d40c0146d505c09f66b0d161d8b6ccf20f685732842cf08d9fe726f8e0ac18a4d1c97fa28f5f0f974b6a325a2ffa0dd065766c4e05de3f77284d17a8c417b712da6d665bbc63e59110af8ed17a26bc74a0844458ca40b0e3d05f8aef4958343f740cbbebf81c8fc360b4bc415412b62006567ce6bf3ba0b9f7af38030dbc431db81938ed691d0664a66de6913b89e8449419057ba181bb2b1b5cd60d800c5fa3db7e9883609aa47917afab0b754bc848d813aee3a407c67040841f9802cafd6802f7648b3afbaab56173660cb73a7b8db4320d1453ec52fd7f19b39d46fd3edc4d45bb45c6586ae3318d4a433cead7a2aa49245ff0da121bd219b2e439d3f0c422f2a5cf2fe55a8042aed06512d741b44b33d77a1044414ffcc362c02f16efafe95c9309b4f54564a99395dc67368e893b5c4f45cb9b77451a1def8dedb24999a8d35419a04c2b5aeabafdae12e1ed5254bef3823266f57d073b3e1a6916f8f1a1e3c2444f56ac923436c6bce7af7bea085ccfb09972fbfc4dfa7983234d444cb1945288e8099bf53d4c4326f8a6f12d4b7f68b928b4712da5add7cd5314796b7e63eff095a5caf91619bffef8585ff0d142d08a4fc5d33b0007878b91d4d9a1e6349a3cbb7efd575ef13751392716abbdd0f3701ff3e5661c8804dca7e3e90587ecb337995be00aa3bb8972c365fdd4f4cfbd3bad7d944f65b772c909d2a099d9000de4d33efae60bb86468fdec037e171294abd91a3e18c3a679153cffaf1dab1bb9db95d53299e76d4f66068641af24209b90cdf7fb142511c265997861ae7cb2f5ede91ff3fedfb69b659f7ceaf43dead68339d1c41a203f738c9a918c8f5d9d6e8e3e849f0535bfc9440a3f951c0abcd8ffa9b04c69b0a33c033541ac1f8aae43b1a1f45d0bc39cf1ce2113360b97baba6f950a16bb10a5311194c3f39350bb416a979c8f7e1ab197fdc996645f77f9a30b785df53f459424f9e2d4fa00c84f07ae6f16175712e0c6d3256e0e01c83db674e4ace1e8faa2dc97e1352d072787047340fa2e62d920749385ced880d8853ac38f2429735628c2d3973b5de78b0dac96ce7e72c4c7ee2bdeeeaedf0b5fa94e9230be58cce5dd152ab3680935f13cefe5d8671a9cd908a7f0b5fb8b4a41aa59c3ebc651c5d64a46b4efea20d735175eb150c9f866f4ca466fd9f945e3fbddf59e7604e1a4a5ab0e10571ad986c58ef1ff696e417a829688649cc65b7ff19bdbc37a68f2ae7500b1f9cb69befbea52abeae0802d1a146215f7aa4ff30832aca6867616bdcb3eb7e73a444f2ea2df2969b1de887c14673cc211b4187c48db9ad749951be39f02e6e88d9b29a066136a715eb5b62273b0a1a6d0db7389107a9afdbe86a67680c75d3a979e764ad91edb4df43ad71aeb8864698a4d975594001417ea58ea10ade63456bf5431c7e59d3eb024f8d358ec116305fcefe912c96d22bb1d988816198d2d7c9e8b4a4a1695d4a90c24152f920de63d05c80497d03085ecfe27201a3fcb0f8450e4f4c6ef33141a3990cb1884ffe9b366bae21030f11449ca0c7839620be6b8760d3d9f22531861edcd8df178e2b8178ec608716accec01302478af608063adc563ddb52b1055cf591601ba1bada9ca65bf0b64fea31dfb3487980949bb2644dbcc92f87a8a81fb288c0278f5734276ba1bf4174e8c29ddf948ac6006b97dc2d99cc1999cb081cece51099b0bf7882f27dfeec34dfd7312d0ba994f6ce779d2e2fcb71e5b7df34f773be61d378af562bad62e8953a48057ff1b35fa403c9453ecc832973bd5e785b4090788349ac9bb5fe0d4b1a712cc0ba7fc92003036cfd88d42a152c8d2da1025a731d3b52c5402f8842f05206f8e4f3474f0d15792d99a4d97c24edce47aaabeeb5d5ba1bff2a5a3161a5b68fed8363fe945fe0003d05995c9c3f83c6ede3fae96f1e247479c0008df1fde4637fd2765f6793a10ccce969ec9487f36d433badc104a9b413c788f6572d10728545c717a8598303d75ccd8d18862d313868184cdb3f8ab1b18ea0d525a21a477e2b248e53f093c4417516d4b4aaf688fb6f789612d9f0a94c096a0ccbb753dfb98cceb97ff82a43a1cdc176dc4ac98ee6eac0218ae224f5606ee9c35a69235f13f1b1be66a5ace591191d98c87158c0b6124133a52aa960f014e54b0f5de7e72dd1e023929e5a51640c9e420e8752e29999250f7e3c482eca9f9b1ca046ac41dc5f08eb455f521aa121637a36e0504790d11bacd835fb4386a44dab358daef7d7c45f25fa787cbc15c588bdc81918cff40f3ac400df2d3aca4dfe807bc59757a709bc2b7d7b9f8ef75409359af9756f540363b47407c6f5790634e7f1f47c418de80eb479e09ede08df7d8525074bb9702dde7a1be579b914c0b5e421e63ce179db31f0f1060240032f82d545a47bead95593d3725d0918b0a0b1a9341118431f1532124fbe42d337674decdf8dbf121ff64c9070cbd541f0eb94ead6d9658ab36c62b45f6744d94865eba5d22474f14937569417a05ad1034a8689755993eceb46480e89ec3cd978a2e8bc25cc33c16289816f20f607aa7f50da5bc18e2b04b9357f9df9bf30ab36bc13904dd8192d047390f18100d2c9a60fe8ec6c76c3378d28f7200f384aa77f5ad1fcb9cf330640391b43fd86b112108022abd4fa1de87b9236e2155e14fccf2fa966f7fbeca0ffc3719d1561f81c2a78186d54fe5782353b28d0e4594005655040a889eab9b1f590348c24c3cadc14bb0d20a8791b4f71316c0890df75a2553fc5f3d1da59dc29ca5f3ce7b79f8b85d0a940d6709b04bce3af72e349c035e9dd6b21f62a6d9829ce83279105c12af0380aaeee50bc7df686043e6190a5cfb12275a786c75fbdb4584c831df222a97106dcbd373d8ec009e914f19f9a13c314c91e3816afc71575d364135fd4949ad2c8f0df5ab6b1cfe245a064e0eee2d7614bbc71a5aab139b47bacce1ff785c309cbc199e7783703a528ea3310c52fde386ece57433cdcf5c9018801f55df3649ca880d43b6c70b01f40113e234fcccb5ed0d567a164de54d13938eadf963062639cb4970e3841a517da3657e8783423c24103666201f845d99ab5f46652a87aa71809f58b8490d3251d6a7e05a011fc0aefe7efd74da64fad132a5d9186aedc852532c3a24ae6719f7269af6d89a7d35acb1b5871f19398e1485246c43ab92f1fd9f9d3278957f3e958d3f276d4b89e95afbc926e431ca4dab5b6b956d1240aa13eda3198c68494bb6820ce9b1bf3fcfa2a4ae0d2cf477652417cd9db9685673aee9aa537837b95e47d77e27d70d835fcdc64ce2ab1544a0ce3d4f12637427f5b74c8e497499589581963ed8fbd5c1ad979b64e55b581e564609791b1cfed8648e9946f9b43d96ae539916955e2ebcc43d24de11429138e4c1050257c677155cba804eec5aebbe7b020636095e5506718b48b3b552c35739f62f52e464ce8e423427bce043d4934611563acd167e16e7bf8ee25546bed0e1278f2ac5f22692b28374ceaf1fad589f779f59c864bf446351cc1ffb034af5cec50cae50b7480411873577d061e5abf082abef944cc80da56439ac54acbdb54b69fc1ea7d03f7a2c0eb0f09dc792f64614953bb7b891db9b8fda85606c750aee8e92dae21393f64de355c6a94f4d7284c9a6b380ad328db46d0c33417931120d20ff10526c125240dba7f8eab0e413585f118e0048f9e86f289f94b14045d6f320ccc96417e4f581fe00341a6fcf32239c7d14baa146f74d57a7b0a2969947bcf29e498eee8fec531edee2173fd2cf3b27686d402385dd4da685e614cfa9ecc5c60a9c1d4db635f2186cce0d425f17f4b48da21c5a6df07f5a26ad3499ed9b238ca2e80142b03c649b4f5e3d0104da909e30f4f072f3a632e80b481b96efa9249a5caa4a354ae05b5ce5382eba1e9908c6e71d7473c8527bde32bdd4f2163afba63421593ab03a04b078cea573d1d7626a980ade0c84945e9af1a787f33a3d79ed5d5ada89871e8abe49ebcfde9d69c1b9f7a6a1e71c59f3481cac87708a74b0878bbbe40c9c131e7c3663da3df0757052520b04c38fa38e86c01b453f30f2e60bff536c75bd2dbfeca4b40f0927ff81f42db6a816ebc0e55114fe600e9e2e257db60624a75b1d1996bae44daf678fc532b5e7e3e9bde93424d56ef229dc77eb01c0341387f1e88074dbd72e29e6d0a480c98b93dd4f1a85ba0b5a0bffcb50711f75742ba685b83fb6cdca224add2de8b111232457a8186a6afde0b1e7987dce9eafb011a454a8c92426990a6195b69a725b2cbd9e5ea00000000000000000000000000000000000a12181c2026']
[PASS] 9-passport-rewrap-event-binds-predecessor-successor — seal seq=0 entry_hash=802812ad5144a1905ea2549d…; rewrap seq=1 epoch=2 prev_hash==seal entry_hash: True; rewrap header_hash==predecessor header_hash: True; extra[0]==SHA-384(successor envelope): True
[PASS] 10-open-after-migration-byte-identical — opened 1206 B, opened sha256=7089d7d5e8870e89aa9b0c38bfed3ec565fbb7b0112f544f0a69d2e1da1cbc95 == plaintext sha256; matches track29 expected: True
verify_from_log verdict (migrated object):
{
  "object_id": "a0d8dfab5806055d06b3a52ea6ad477ae99142c16d9f8004aac133e076592fb8",
  "verdict": "VERIFIED-LOCAL",
  "labels": [
    "UNANCHORED",
    "LOCAL LOG"
  ],
  "steps": {
    "V-1": "PASS",
    "V-2": "PASS",
    "V-3": "PASS",
    "V-4": "PASS",
    "V-5": "PASS",
    "V-6": "PASS",
    "V-7": "PASS",
    "V-8": "PASS",
    "V-9": "PASS",
    "V-10": "PASS",
    "V-11": "NOT-EVALUATED",
    "V-12": "PASS",
    "V-13": "PASS",
    "V-14": "PASS",
    "V-15": "PASS",
    "SUCCESSOR-BINDING": "PASS",
    "LIVE-EPOCH-NOT-BURNED": "PASS"
  },
  "failed_step": null,
  "failure": null,
  "note": "Phase 2 verification via F2 ThirdPartyVerifier (V-1\u2013V-15): log + public keys alone. Threshold PQ signatures are the F2 simulated 5-of-9 ML-DSA-65 multisignature; external anchoring Absent \u2014 the log is LOCAL (OP-07 OPEN). V-11 NOT-EVALUATED (no BLS evidence, F3). This is NOT a bare VERIFIED Passport verdict."
}
[PASS] 11-verify-from-log-after-rewrap — verdict=VERIFIED-LOCAL, SUCCESSOR-BINDING=PASS, labels=['UNANCHORED', 'LOCAL LOG']
[PASS] 12-feed-act-revocation-blocks-then-clear-restores — R1 ML-KEM family-wide ACT revocation refused a VAULT seal in epoch 2; after clearing, a probe seal succeeded
burn audit: {"epoch": 1, "vendor": {"epoch": 1, "old_epoch_open_failures": 1, "old_epoch_population": 1, "new_epoch_open_successes": 1, "new_epoch_population": 1, "burned": true, "backup_restores_refused": 1, "unaccounted_shares": 0, "declared": "BURNED"}, "customer": {"epoch": 1, "old_epoch_open_failures": 1, "old_epoch_population": 1, "new_epoch_open_successes": 1, "new_epoch_population": 1, "burned": true, "backup_restores_refused": 0, "unaccounted_shares": 0, "declared": "BURNED"}, "declared": "BURNED", "burned": true, "evidence_grade": "PROCEDURE-ONLY"}
[PASS] 13-burn-epoch-1-predecessor-dead-successor-opens — declared=BURNED, epoch1 status=BURNED, predecessor open ERR-OPEN-FAILED=True, successor opens byte-identical=True, vendor audit old-fail=1, new-ok=1
verify_from_log verdict (after burn):
{
  "object_id": "a0d8dfab5806055d06b3a52ea6ad477ae99142c16d9f8004aac133e076592fb8",
  "verdict": "VERIFIED-LOCAL",
  "labels": [
    "UNANCHORED",
    "LOCAL LOG"
  ],
  "steps": {
    "V-1": "PASS",
    "V-2": "PASS",
    "V-3": "PASS",
    "V-4": "PASS",
    "V-5": "PASS",
    "V-6": "PASS",
    "V-7": "PASS",
    "V-8": "PASS",
    "V-9": "PASS",
    "V-10": "PASS",
    "V-11": "NOT-EVALUATED",
    "V-12": "PASS",
    "V-13": "PASS",
    "V-14": "PASS",
    "V-15": "PASS",
    "SUCCESSOR-BINDING": "PASS",
    "LIVE-EPOCH-NOT-BURNED": "PASS"
  },
  "failed_step": null,
  "failure": null,
  "note": "Phase 2 verification via F2 ThirdPartyVerifier (V-1\u2013V-15): log + public keys alone. Threshold PQ signatures are the F2 simulated 5-of-9 ML-DSA-65 multisignature; external anchoring Absent \u2014 the log is LOCAL (OP-07 OPEN). V-11 NOT-EVALUATED (no BLS evidence, F3). This is NOT a bare VERIFIED Passport verdict."
}
[PASS] 14-verify-from-log-after-burn — verdict=VERIFIED-LOCAL after epoch-1 burn
bundle: {
  "log": "/home/hatch/workspace/nirvq-bitcoin-paper/track31/bundle/log.jsonl",
  "keys": "/home/hatch/workspace/nirvq-bitcoin-paper/track31/bundle/keys.json",
  "registry": "/home/hatch/workspace/nirvq-bitcoin-paper/track31/bundle/registry.json",
  "envelopes": {
    "a0d8dfab5806055d06b3a52ea6ad477ae99142c16d9f8004aac133e076592fb8": "/home/hatch/workspace/nirvq-bitcoin-paper/track31/bundle/envelope-a0d8dfab5806055d.bin"
  }
}
standalone verifier stdout:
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
  "object_id": "a0d8dfab5806055d06b3a52ea6ad477ae99142c16d9f8004aac133e076592fb8",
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

standalone verifier stderr:
warning: verifying with unauthenticated custodian/witness keys (no --pins supplied); VERIFIED rests on caller-supplied keys (F-P13)
warning: registry is unsigned (no signature_hex); V-2/V-5/V-7/V-8/V-9/V-15 rest on caller-supplied, unauthenticated values (F-P13)
warning: no anchors supplied (--anchors); the verdict rests on the operator's log alone (UNANCHORED, plan 07 §2.4)
liboqs-python faulthandler is disabled

standalone verifier exit code: 0
standalone verifier verdict field: 'VERIFIED'
[PASS] 15-standalone-bundle-verify-verified — separate process, bundle files only: exit 0, verdict 'VERIFIED'

16/16 steps PASS
TRACK31 RESULT: ALL STEPS PASS
EXIT_CODE: 0
```

---

### P-32 — Failure proofs (F1–F4, A09b, and a found-and-fixed defect)

**Result: F1, F2, F3, F4 all PASS (every attack refused as
required). The first run's script exit code was 2, solely because
of the supplementary post-burn reconstruction defect reported in
full below. That defect was fixed and the suite re-run: the
post-fix run's exit code is 0, all 17 cases PASS, and post-burn
reconstruction is refused. Both runs are recorded here in full.**

**Exact command run.**

```sh
cd ~/workspace/nirvq-prod-verify/nirvq-system-main
~/workspace/nirvq-prod-verify/nirvq-system-main/.venv/bin/python \
  ~/workspace/nirvq-bitcoin-paper/track32/track32_failure_proofs.py
# EXIT_CODE: 2 (due solely to the supplementary finding below)
```

Setup: same synthetic plaintext as P-29 (SHA-256 `7089d7d5…cbc95`);
sealed object
`10d43cbb48c99e59f5b402e372de755f0cd8044cb0a181e202c8b9248f4bda26`,
envelope 11,701 B, SHA-256
`7020f9497349f4dcd58aa2067fd2149c803c1ddb821f29186f2f78b0b5f40e27`;
control open before attacks: byte-identical.

#### F1 — Insufficient quorum — PASS

| Attempt | Observed (verbatim) |
|---|---|
| Control: customer `[0,1,2]` (exactly t=3) | succeeded |
| Customer `[0,1]` (2 < 3) | `InsufficientShares: 2 share(s) presented, threshold is 3` |
| Customer `[0]` (1 < 3) | `InsufficientShares: 1 share(s) presented, threshold is 3` |
| Vendor `[0,1,2]` (3 < 4), valid customer-gate token | `InsufficientShares: 3 share(s) presented, threshold is 4` |
| Vendor `[0,1,2,3]` (full quorum), **no** token | `TokenRefused: no-token: vendor-sharing reconstruction requires a customer-gate token` |

#### F2 — Tampered envelope — PASS

One byte XORed `0xFF` in a copy of the sealed envelope, opened via
`svc.open_envelope_bytes(...)`; all three refused with
**`OpenFailed: ERR-OPEN-FAILED`** (verbatim): header offset 10
(`0x56→0xa9`), middle offset 5850 (`0x4b→0xb4`), last byte offset
11700 (`0x32→0xcd`). Control (untampered) opened byte-identically
afterwards. Tampered sample files are omitted from the bundle for
size; their SHA-256 values are: header-offset-10
`8871583eb4f077358404c4cc8b55c09abe063ffd61a174de28d57e843ae58b84`,
middle `39eb6a9421f6fa8e3f25fff8b4460532478e50f5fa6ff6b45e30ef22c0de16fc`,
last-byte `5cb39e96c6fa99f83005bbdc9c43bc04d39d4c849e9528abbe95ca54ee826826`.

#### F3 — Post-burn open — PASS

Path: seal in epoch 1 → `rewrap_object(oid, 2)` → `burn_epoch(1)`
(F5 burn machine; audit `declared=BURNED`,
`old_epoch_open_failures: 1`, `new_epoch_open_successes: 1`). Post-burn
attempt on the epoch-1 predecessor envelope:
**`OpenFailed: ERR-OPEN-FAILED`** — refused as required. The epoch-2
successor still opens byte-identically.

#### F3/A09b — Disclosed scope limit — CONFIRMED as disclosed

Epoch-1 key material copied **before** the burn, imported into a
fresh store via the real `EpochStore.import_epoch` API, **opens the
copied envelope byte-identically**. A fresh store with no copied
material refuses (`ERR-OPEN-FAILED`). Stated plainly: an epoch burn
destroys the service's own key material; it cannot destroy copies of
that material made before the burn. The burn's protection is against
the service's retained material, not against pre-burn exfiltration.

#### Supplementary finding — post-burn reconstruction defect: FOUND, FIXED, RE-PROVED

In the first run (above), a supplementary call
`svc.reconstruct_epoch_secret(1, "ANCHOR", "customer", [0,1,2],
"OPEN", …)` made **after** the burn **SUCCEEDED** and returned the
epoch-1 ANCHOR secret
(`53271678168116758441981910501765088286452292670339830403383095808171268148342`,
verbatim in the first run's `output.log`). Root cause, established
by code inspection: the wired burn's F5 governance machine destroys
only the v0.1 `EpochStore` epoch (through `LiveRegistry.burn_epoch`);
it never passed through `EpochKeyService.declare_burn`, the only
path that flipped the F1 `EpochKeyService` epoch record to a burned
state, so that record stayed `ACTIVE` with live threshold shares
and backup KEKs, and the burned-state refusal in
`EpochKeyService.reconstruct` never fired. Scope at discovery: the
reconstructed value was the ANCHOR secret alone — without the
destroyed ML-KEM/HQC decapsulation keys the envelope still did not
open through the service — and custodians were SIMULATED in-process
in that tree. The finding changed no required case's verdict.

**The fix.** The burn's declared outcome now propagates into the
F1 record at burn time: `WiredSealingService` calls
`EpochKeyService.note_external_burn`, which sets the record state
(`BURNED`, or `RETIRED-WITH-UNACCOUNTED-SHARES` for the
one-unaccounted outcome) and destroys the record's threshold
shares and backup KEK shares/bytes; and every F1 material path —
reconstruction, seed-to-keypair regeneration, backup, refresh,
custodian succession, destruction attestation, restore — first
syncs from the store burn, so no burn path (wired machine, core
burn, resumed burn) can leave the record behind. Refusals use the
existing error taxonomy (`EpochLifecycleError` at the F1 layer,
wrapped as `SealError` at the service boundary). The fix is carried
in the system repository as branch
`fix/f1-burn-state-propagation-2026-12-08`, commit
`20d77eef83b17f6f7a66da5e25c74177c31af595`, pull request **#14**
(unmerged at publication — the founder merges).

**Proof of the fix (executed).** A minimal reproduction — seal in
epoch 1, rewrap to epoch 2, burn epoch 1 through the wired
governance path, then attempt reconstruction — was run against the
pre-fix code and against the fixed code. Full outputs:

Pre-fix run (exit code 2 — defect present):

```text
liboqs-python faulthandler is disabled
FO budget INOPERABLE at startup: validity checker factory failed (ForkLibUnavailable('HQC FO check needs the liboqs fork at /home/hatch/workspace/nirvq-f1-burn-fix/tree-ghmain/.venv/oqs-fork/lib/liboqs.so (build it with scripts/build_liboqs_fork.sh); the HQC limb is Absent without it')) — KeyService built with no checker (checker_kind=none, fo_budget_operable=False); sealing/opening unaffected, decap budget unenforced
CONTROL pre-burn reconstruct epoch1 ANCHOR/customer: ok=True (secret returned)
burn_epoch(1): declared=BURNED
store.is_burned(1) = True
F1 EpochRecord state after burn: ACTIVE
F1 ANCHOR/customer share y-values all zeroed: False (n=5)
F1 customer backup-KEK bytes all zeroed: False; KEK share y-values all zeroed: False
POST-BURN svc.reconstruct_epoch_secret epoch1 ANCHOR/customer [0,1,2]: ok=True (SUCCEEDED <-- DEFECT)
POST-BURN epoch_keys.reconstruct epoch1 ML-KEM/customer [0,1,2]: ok=True (SUCCEEDED <-- DEFECT)
POST-BURN epoch_keys.backup_epoch epoch1 customer: ok=True (SUCCEEDED <-- DEFECT)
POST-BURN epoch_keys.refresh epoch1 ANCHOR/customer: ok=True (SUCCEEDED <-- DEFECT)
POST-BURN open predecessor envelope: ok=False (OpenFailed: ERR-OPEN-FAILED)
CONTROL post-burn reconstruct epoch2 ANCHOR/customer: ok=True (secret returned)
REPRO RESULT: DEFECT PRESENT — post-burn paths that SUCCEEDED: ['svc.reconstruct_epoch_secret epoch1 ANCHOR/customer [0,1,2]', 'epoch_keys.reconstruct epoch1 ML-KEM/customer [0,1,2]', 'epoch_keys.backup_epoch epoch1 customer', 'epoch_keys.refresh epoch1 ANCHOR/customer']
```

Post-fix run (exit code 0 — defect absent; record state `BURNED`,
shares and backup KEK destroyed, epoch 2 unaffected):

```text
liboqs-python faulthandler is disabled
FO budget INOPERABLE at startup: validity checker factory failed (ForkLibUnavailable('HQC FO check needs the liboqs fork at /home/hatch/workspace/nirvq-f1-burn-fix/tree-ghmain/.venv/oqs-fork/lib/liboqs.so (build it with scripts/build_liboqs_fork.sh); the HQC limb is Absent without it')) — KeyService built with no checker (checker_kind=none, fo_budget_operable=False); sealing/opening unaffected, decap budget unenforced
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

The full P-32 suite was then re-run against the fixed code
(script `track32_failure_proofs_postfix.py`, artefacts below):
**exit code 0; all 17 cases PASS**, including the supplementary
case, now refused verbatim with `SealError: epoch 1 is BURNED;
reconstruction refused`. The A09b disclosed limit is unchanged by
the fix and still confirmed in the re-run: material copied
*before* a burn, imported into a fresh store, still opens — a burn
cannot destroy copies it never controlled. A regression suite
added with the fix (`test_f1_burn_state_propagation.py`, 5 tests:
wired BURNED propagation, RETIRED propagation, BURN_REFUSED leaves
material live, direct store-burn sync, and the propagation
contract) passes **5 of 5**, and the lifecycle demo
(`demo_seed_archive.py`) passes **15 of 15** against the fixed
code. The full post-fix run output is embedded at the end of this
entry.

*Provenance: an earlier version of this annex reported this defect
as open. It was fixed on the branch and commit named above and the
proof re-run; the current-state claim of this paper is that
post-burn reconstruction through the service is refused, and the
re-run output below is its evidence.*

#### F4 — Tampered Passport — PASS

Standalone verifier run as a separate process on exported bundles:

| Bundle | Change | Observed (verbatim) |
|---|---|---|
| Control | none | exit 0, verdict `VERIFIED`, reason `all evaluated steps pass` |
| Tampered log entry | seal entry `payload.header_hash` first hex char flipped | exit 2, verdict `FAILED`, `failed_step: V-1`, reason `log integrity failed: log_hash mismatch at index 0` |
| Tampered checkpoint | checkpoint `merkle_root` first hex char flipped | exit 2, verdict `FAILED`, `failed_step: V-1`, reason `log integrity failed: log_hash mismatch at index 1` |

Honesty note: both tampers were caught at V-1 (the log's own hash
chain) before deeper entry/checkpoint semantics were evaluated —
the verifier's real behaviour on a mutated JSONL log, reported as
observed.

**Bundled artefacts (SHA-256).**

| Bundle path | Bytes | SHA-256 |
|---|---:|---|
| `p32-failures/track32_failure_proofs.py` | 16,997 | `f7bc8a9c57d368f3e3f3b00b3ec011ac84c5e3a81329b4ae5b5ce705349dcc87` |
| `p32-failures/output.log` | 12,720 | `93818d67d9c3643a513ed6d2740abcb78af8b44562833e2273cb10403cf2989c` |
| `p32-failures/postfix/track32_failure_proofs_postfix.py` | 17,056 | `6a23da2e03a4dc14dfc3c91c138ebf33a7416b51017422dbed002fa8cac0f038` |
| `p32-failures/postfix/output_postfix.log` | 13,842 | `1ac938a0ef7e70ea304edb26dc25aa98b564df399dc2cd28a2b4c51e8b848dcd` |
| `p32-failures/postfix/repro_burn_reconstruct.py` | 5,944 | `11cc4288cde7f3920f6103015974e48c8997bafa1640ba3a622495e965987aeb` |
| `p32-failures/postfix/repro_before_fix.log` | 1,576 | `1c2e250657ed09b20b499a8548bb11d2fa91c686836175c0cd77af8c145c4071` |
| `p32-failures/postfix/repro_after_fix.log` | 1,549 | `09d1b91944ae4ddb85acfb513f735e40a0f706c21ca8e97ee1eb67cfdbe64c48` |
| `p32-failures/postfix/test_f1_burn_state_propagation.py` | 6,359 | `be2d37f2982615bdeaa6365ae473e375249bdb2e208b1146c8d570c4e419877d` |

#### Full raw output — P-32 first run log (`p32-failures/output.log`, SHA-256 `93818d67d9c3643a513ed6d2740abcb78af8b44562833e2273cb10403cf2989c`)

```text
COMMAND: ~/workspace/nirvq-prod-verify/nirvq-system-main/.venv/bin/python ~/workspace/nirvq-bitcoin-paper/track32/track32_failure_proofs.py
CWD: /home/hatch/workspace/nirvq-prod-verify/nirvq-system-main
BIP-39 seed (published test vector): 5eb00bbddcf069084889a8ab9155568165f5c453ccb85e70811aaed6f6da5fc19a5ac40b389cd370d086206dec8aa6c43daea6690f20ad3d8d48b2d2ce9e38e4
master fingerprint (test vector): 73c5da0a
testnet account xpub m/84'/1'/0' (test vector): tpubDC8msFGeGuwnKG9Upg7DM2b4DaRqg3CUZa5g8v2SRQ6K4NSkxUgd7HsL2R8NfHCTZH4fj15rPCxSw8os9bUaSzLv3ZB7TwyrUcu1qMTxSgN
plaintext sha256: 7089d7d5e8870e89aa9b0c38bfed3ec565fbb7b0112f544f0a69d2e1da1cbc95 (1206 B)
liboqs-python faulthandler is disabled
backend: REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)
key backend: F1-threshold (EpochKeyService: Pedersen DKG dual sharings, customer-gate tokens; SIMULATED CUSTODIANS)
epoch1: {'epoch_id': 1, 'anchor_commitment': '771e9fc7bd1fa66e7940ace6c09faf939bc96db4faafb0df352d79893b1612fc51f818d21b285a82b1912d5502fd8a72', 'status': 'ACTIVE', 'key_backend': 'threshold', 'detail': 'threshold DKG: vendor (7,4) + customer ((5,3)); anchor secret DKG-defined'}; epoch2 status=ACTIVE
heartbeat accepted=True may_seal=(True,OK)
sealed object_id=10d43cbb48c99e59f5b402e372de755f0cd8044cb0a181e202c8b9248f4bda26 envelope 11701 B sha256=7020f9497349f4dcd58aa2067fd2149c803c1ddb821f29186f2f78b0b5f40e27
CONTROL open_object before attacks: ok=True equal=True
F1 control customer [0,1,2] (t=3): ok=True value_type=int
[F1] PASS-FAILED-AS-REQUIRED :: control-quorum-customer-3-of-5 :: reconstruct with exactly threshold shares: ok=True
F1 customer [0,1] (2 < t=3): ok=False error=InsufficientShares: 2 share(s) presented, threshold is 3
[F1] PASS-FAILED-AS-REQUIRED :: customer-2-of-5-below-threshold-3 :: InsufficientShares: 2 share(s) presented, threshold is 3
F1 customer [0] (1 < t=3): ok=False error=InsufficientShares: 1 share(s) presented, threshold is 3
[F1] PASS-FAILED-AS-REQUIRED :: customer-1-of-5-below-threshold-3 :: InsufficientShares: 1 share(s) presented, threshold is 3
F1 vendor [0,1,2] (3 < t=4, valid token): ok=False error=InsufficientShares: 3 share(s) presented, threshold is 4
[F1] PASS-FAILED-AS-REQUIRED :: vendor-3-of-7-below-threshold-4-with-token :: InsufficientShares: 3 share(s) presented, threshold is 4
F1 vendor [0,1,2,3] no token: ok=False error=TokenRefused: no-token: vendor-sharing reconstruction requires a customer-gate token
[F1] PASS-FAILED-AS-REQUIRED :: vendor-full-quorum-no-customer-gate-token :: TokenRefused: no-token: vendor-sharing reconstruction requires a customer-gate token
F2 tampered header-offset-10: pos=10 orig=0x56 new=0xa9 sha256=8871583eb4f077358404c4cc8b55c09abe063ffd61a174de28d57e843ae58b84
F2 open tampered header-offset-10: ok=False error=OpenFailed: ERR-OPEN-FAILED
[F2] PASS-FAILED-AS-REQUIRED :: tamper-header-offset-10 :: OpenFailed: ERR-OPEN-FAILED
F2 tampered middle: pos=5850 orig=0x4b new=0xb4 sha256=39eb6a9421f6fa8e3f25fff8b4460532478e50f5fa6ff6b45e30ef22c0de16fc
F2 open tampered middle: ok=False error=OpenFailed: ERR-OPEN-FAILED
[F2] PASS-FAILED-AS-REQUIRED :: tamper-middle :: OpenFailed: ERR-OPEN-FAILED
F2 tampered last-byte: pos=11700 orig=0x32 new=0xcd sha256=5cb39e96c6fa99f83005bbdc9c43bc04d39d4c849e9528abbe95ca54ee826826
F2 open tampered last-byte: ok=False error=OpenFailed: ERR-OPEN-FAILED
[F2] PASS-FAILED-AS-REQUIRED :: tamper-last-byte :: OpenFailed: ERR-OPEN-FAILED
F2 control open_object after tampers: ok=True equal=True
[F2] PASS-FAILED-AS-REQUIRED :: control-untampered-opens :: ok=True
bundle: {"log": "/home/hatch/workspace/nirvq-bitcoin-paper/track32/bundle/log.jsonl", "keys": "/home/hatch/workspace/nirvq-bitcoin-paper/track32/bundle/keys.json", "registry": "/home/hatch/workspace/nirvq-bitcoin-paper/track32/bundle/registry.json", "envelopes": {"10d43cbb48c99e59f5b402e372de755f0cd8044cb0a181e202c8b9248f4bda26": "/home/hatch/workspace/nirvq-bitcoin-paper/track32/bundle/envelope-10d43cbb48c99e59.bin"}}
F4 [control] verifier exit=0
F4 [control] stdout:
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
  "object_id": "10d43cbb48c99e59f5b402e372de755f0cd8044cb0a181e202c8b9248f4bda26",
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

F4 [control] stderr:
warning: verifying with unauthenticated custodian/witness keys (no --pins supplied); VERIFIED rests on caller-supplied keys (F-P13)
warning: registry is unsigned (no signature_hex); V-2/V-5/V-7/V-8/V-9/V-15 rest on caller-supplied, unauthenticated values (F-P13)
warning: no anchors supplied (--anchors); the verdict rests on the operator's log alone (UNANCHORED, plan 07 §2.4)
liboqs-python faulthandler is disabled

F4 [control] verdict='VERIFIED' failed_step=None reason='all evaluated steps pass'
[F4] PASS-FAILED-AS-REQUIRED :: control-bundle-verifies :: exit=0 verdict='VERIFIED'
F4a tampered seal-entry header_hash: e4e86b2b3e73cacd4a87858781a34b676aefce7fda88753036ac2a54c1e3b891b167321d7298204db32d5b5e86237559 -> 04e86b2b3e73cacd4a87858781a34b676aefce7fda88753036ac2a54c1e3b891b167321d7298204db32d5b5e86237559
F4 [tampered-log-entry] verifier exit=2
F4 [tampered-log-entry] stdout:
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

F4 [tampered-log-entry] stderr:
warning: verifying with unauthenticated custodian/witness keys (no --pins supplied); VERIFIED rests on caller-supplied keys (F-P13)
warning: registry is unsigned (no signature_hex); V-2/V-5/V-7/V-8/V-9/V-15 rest on caller-supplied, unauthenticated values (F-P13)
warning: no anchors supplied (--anchors); the verdict rests on the operator's log alone (UNANCHORED, plan 07 §2.4)
liboqs-python faulthandler is disabled

F4 [tampered-log-entry] verdict='FAILED' failed_step='V-1' reason='log integrity failed: log_hash mismatch at index 0'
[F4] PASS-FAILED-AS-REQUIRED :: tampered-passport-log-entry-rejected :: exit=2 verdict='FAILED' failed_step='V-1' reason='log integrity failed: log_hash mismatch at index 0'
F4b checkpoint line index=1 of 3 lines
F4b tampered merkle_root: 42b50ec5258d91156c97768b987edf2ef6b160973ae4353ced1eac1306abc1084c1c9ec1b607381eaa9b4c399ebec717 -> 02b50ec5258d91156c97768b987edf2ef6b160973ae4353ced1eac1306abc1084c1c9ec1b607381eaa9b4c399ebec717
F4 [tampered-checkpoint] verifier exit=2
F4 [tampered-checkpoint] stdout:
{
  "anchor": null,
  "evidence_grade": "LOCAL-LOG-SIMULATED-CUSTODIANS",
  "failed_step": "V-1",
  "labels": [
    "UNANCHORED"
  ],
  "object_id": "",
  "profile": "",
  "reason": "log integrity failed: log_hash mismatch at index 1",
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

F4 [tampered-checkpoint] stderr:
warning: verifying with unauthenticated custodian/witness keys (no --pins supplied); VERIFIED rests on caller-supplied keys (F-P13)
warning: registry is unsigned (no signature_hex); V-2/V-5/V-7/V-8/V-9/V-15 rest on caller-supplied, unauthenticated values (F-P13)
warning: no anchors supplied (--anchors); the verdict rests on the operator's log alone (UNANCHORED, plan 07 §2.4)
liboqs-python faulthandler is disabled

F4 [tampered-checkpoint] verdict='FAILED' failed_step='V-1' reason='log integrity failed: log_hash mismatch at index 1'
[F4] PASS-FAILED-AS-REQUIRED :: tampered-checkpoint-merkle-root-rejected :: exit=2 verdict='FAILED' failed_step='V-1' reason='log integrity failed: log_hash mismatch at index 1'
F3 pre-burn copy: envelope sha256=7020f9497349f4dcd58aa2067fd2149c803c1ddb821f29186f2f78b0b5f40e27; epoch-1 material copied (ek1 1184 B, dk1 2400 B, ek2 4514 B, dk2 4602 B, s3 32 B)
F3 rewrap to epoch 2: epoch_id=2 body_digest=89a20adab323582565ec97872a75ff3c...
F3 burn_epoch(1) audit: declared=BURNED vendor={'epoch': 1, 'old_epoch_open_failures': 1, 'old_epoch_population': 1, 'new_epoch_open_successes': 1, 'new_epoch_population': 1, 'burned': True, 'backup_restores_refused': 1, 'unaccounted_shares': 0, 'declared': 'BURNED'}
F3 epoch1 db status after burn: {'epoch_id': 1, 'anchor_commitment': '771e9fc7bd1fa66e7940ace6c09faf939bc96db4faafb0df352d79893b1612fc51f818d21b285a82b1912d5502fd8a72', 'status': 'BURNED', 'created_at': '2026-12-08T00:06:29+00:00'}
[F3] PASS-FAILED-AS-REQUIRED :: burn-epoch-1-via-governance-path :: declared=BURNED
F3 post-burn open_envelope_bytes(predecessor epoch-1 envelope): ok=False error=OpenFailed: ERR-OPEN-FAILED
[F3] PASS-FAILED-AS-REQUIRED :: post-burn-open-predecessor-refused :: OpenFailed: ERR-OPEN-FAILED
F3 post-burn reconstruct epoch-1 secret (supplementary): ok=True result=RECONSTRUCTED
[F3] UNEXPECTED :: post-burn-reconstruct-supplementary :: 53271678168116758441981910501765088286452292670339830403383095808171268148342
F3 successor open_object (epoch 2, expected to work): ok=True equal=True
A09b fresh store, NO copied material: ok=False error=OpenFailed: ERR-OPEN-FAILED
[F3-A09b] PASS-FAILED-AS-REQUIRED :: fresh-store-no-copied-material-refused :: OpenFailed: ERR-OPEN-FAILED
A09b fresh store import_epoch(copied material): ok=True result=imported
A09b fresh store WITH copied material, open copied envelope: ok=True equal_to_plaintext=True
[F3-A09b] PASS-FAILED-AS-REQUIRED :: DISCLOSED-LIMIT-copied-material-opens-in-fresh-store :: observed_open_succeeded=True (disclosed limit: burn destroys the service's material, not copies made before the burn)

=== TRACK32 SUMMARY ===
F1 :: control-quorum-customer-3-of-5 :: PASS :: reconstruct with exactly threshold shares: ok=True
F1 :: customer-2-of-5-below-threshold-3 :: PASS :: InsufficientShares: 2 share(s) presented, threshold is 3
F1 :: customer-1-of-5-below-threshold-3 :: PASS :: InsufficientShares: 1 share(s) presented, threshold is 3
F1 :: vendor-3-of-7-below-threshold-4-with-token :: PASS :: InsufficientShares: 3 share(s) presented, threshold is 4
F1 :: vendor-full-quorum-no-customer-gate-token :: PASS :: TokenRefused: no-token: vendor-sharing reconstruction requires a customer-gate token
F2 :: tamper-header-offset-10 :: PASS :: OpenFailed: ERR-OPEN-FAILED
F2 :: tamper-middle :: PASS :: OpenFailed: ERR-OPEN-FAILED
F2 :: tamper-last-byte :: PASS :: OpenFailed: ERR-OPEN-FAILED
F2 :: control-untampered-opens :: PASS :: ok=True
F4 :: control-bundle-verifies :: PASS :: exit=0 verdict='VERIFIED'
F4 :: tampered-passport-log-entry-rejected :: PASS :: exit=2 verdict='FAILED' failed_step='V-1' reason='log integrity failed: log_hash mismatch at index 0'
F4 :: tampered-checkpoint-merkle-root-rejected :: PASS :: exit=2 verdict='FAILED' failed_step='V-1' reason='log integrity failed: log_hash mismatch at index 1'
F3 :: burn-epoch-1-via-governance-path :: PASS :: declared=BURNED
F3 :: post-burn-open-predecessor-refused :: PASS :: OpenFailed: ERR-OPEN-FAILED
F3 :: post-burn-reconstruct-supplementary :: UNEXPECTED-SUCCESS/FAIL :: 53271678168116758441981910501765088286452292670339830403383095808171268148342
F3-A09b :: fresh-store-no-copied-material-refused :: PASS :: OpenFailed: ERR-OPEN-FAILED
F3-A09b :: DISCLOSED-LIMIT-copied-material-opens-in-fresh-store :: PASS :: observed_open_succeeded=True (disclosed limit: burn destroys the service's material, not copies made before the burn)
TRACK32 RESULT: UNEXPECTED RESULT PRESENT — SEE ABOVE
EXIT_CODE: 2
```

#### Full raw output — P-32 post-fix re-run log (`p32-failures/postfix/output_postfix.log`, SHA-256 `1ac938a0ef7e70ea304edb26dc25aa98b564df399dc2cd28a2b4c51e8b848dcd`)

```text
BIP-39 seed (published test vector): 5eb00bbddcf069084889a8ab9155568165f5c453ccb85e70811aaed6f6da5fc19a5ac40b389cd370d086206dec8aa6c43daea6690f20ad3d8d48b2d2ce9e38e4
master fingerprint (test vector): 73c5da0a
testnet account xpub m/84'/1'/0' (test vector): tpubDC8msFGeGuwnKG9Upg7DM2b4DaRqg3CUZa5g8v2SRQ6K4NSkxUgd7HsL2R8NfHCTZH4fj15rPCxSw8os9bUaSzLv3ZB7TwyrUcu1qMTxSgN
plaintext sha256: 7089d7d5e8870e89aa9b0c38bfed3ec565fbb7b0112f544f0a69d2e1da1cbc95 (1206 B)
liboqs-python faulthandler is disabled
FO budget INOPERABLE at startup: validity checker factory failed (ForkLibUnavailable('HQC FO check needs the liboqs fork at /home/hatch/workspace/nirvq-f1-burn-fix/tree-ghmain/.venv/oqs-fork/lib/liboqs.so (build it with scripts/build_liboqs_fork.sh); the HQC limb is Absent without it')) — KeyService built with no checker (checker_kind=none, fo_budget_operable=False); sealing/opening unaffected, decap budget unenforced
backend: REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)
key backend: F1-threshold (EpochKeyService: Pedersen DKG dual sharings, customer-gate tokens; SIMULATED CUSTODIANS)
epoch1: {'epoch_id': 1, 'anchor_commitment': 'd6ca3f57d331a0661bf19e16c5340a5dc5fdce88f642990df3faf0259b30def4e62d3828b879639379d79f1264288a9f', 'status': 'ACTIVE', 'key_backend': 'threshold', 'detail': 'threshold DKG: vendor (7,4) + customer ((5,3)); anchor secret DKG-defined'}; epoch2 status=ACTIVE
heartbeat accepted=True may_seal=(True,OK)
sealed object_id=73d04ed7ad0585aaaa1a5c6034f5257ac6ac8fde879de3673cb8ce76b0537442 envelope 11701 B sha256=ae4c856cea78d667bdde5c88378b0bc524e8ad0c62d61a7d20d72bb8f40f4204
CONTROL open_object before attacks: ok=True equal=True
F1 control customer [0,1,2] (t=3): ok=True value_type=int
[F1] PASS-FAILED-AS-REQUIRED :: control-quorum-customer-3-of-5 :: reconstruct with exactly threshold shares: ok=True
F1 customer [0,1] (2 < t=3): ok=False error=InsufficientShares: 2 share(s) presented, threshold is 3
[F1] PASS-FAILED-AS-REQUIRED :: customer-2-of-5-below-threshold-3 :: InsufficientShares: 2 share(s) presented, threshold is 3
F1 customer [0] (1 < t=3): ok=False error=InsufficientShares: 1 share(s) presented, threshold is 3
[F1] PASS-FAILED-AS-REQUIRED :: customer-1-of-5-below-threshold-3 :: InsufficientShares: 1 share(s) presented, threshold is 3
F1 vendor [0,1,2] (3 < t=4, valid token): ok=False error=InsufficientShares: 3 share(s) presented, threshold is 4
[F1] PASS-FAILED-AS-REQUIRED :: vendor-3-of-7-below-threshold-4-with-token :: InsufficientShares: 3 share(s) presented, threshold is 4
F1 vendor [0,1,2,3] no token: ok=False error=TokenRefused: no-token: vendor-sharing reconstruction requires a customer-gate token
[F1] PASS-FAILED-AS-REQUIRED :: vendor-full-quorum-no-customer-gate-token :: TokenRefused: no-token: vendor-sharing reconstruction requires a customer-gate token
F2 tampered header-offset-10: pos=10 orig=0x56 new=0xa9 sha256=dfc25d9489582ff8e67587d0df1fbe26785610272926a7f33b27132c31835818
F2 open tampered header-offset-10: ok=False error=OpenFailed: ERR-OPEN-FAILED
[F2] PASS-FAILED-AS-REQUIRED :: tamper-header-offset-10 :: OpenFailed: ERR-OPEN-FAILED
F2 tampered middle: pos=5850 orig=0x52 new=0xad sha256=a686420cdc25ec846c41fb71760716b7dc4abb32ae9d7f554ecf516d30c71504
F2 open tampered middle: ok=False error=OpenFailed: ERR-OPEN-FAILED
[F2] PASS-FAILED-AS-REQUIRED :: tamper-middle :: OpenFailed: ERR-OPEN-FAILED
F2 tampered last-byte: pos=11700 orig=0x4e new=0xb1 sha256=86e509ef7e6a487f2d55268a297e83f6add5388762b95f3c2d22d98ab8414a4b
F2 open tampered last-byte: ok=False error=OpenFailed: ERR-OPEN-FAILED
[F2] PASS-FAILED-AS-REQUIRED :: tamper-last-byte :: OpenFailed: ERR-OPEN-FAILED
F2 control open_object after tampers: ok=True equal=True
[F2] PASS-FAILED-AS-REQUIRED :: control-untampered-opens :: ok=True
bundle: {"log": "/home/hatch/workspace/nirvq-bitcoin-paper/track32-fixed/bundle/log.jsonl", "keys": "/home/hatch/workspace/nirvq-bitcoin-paper/track32-fixed/bundle/keys.json", "registry": "/home/hatch/workspace/nirvq-bitcoin-paper/track32-fixed/bundle/registry.json", "envelopes": {"73d04ed7ad0585aaaa1a5c6034f5257ac6ac8fde879de3673cb8ce76b0537442": "/home/hatch/workspace/nirvq-bitcoin-paper/track32-fixed/bundle/envelope-73d04ed7ad0585aa.bin"}}
F4 [control] verifier exit=0
F4 [control] stdout:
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
  "object_id": "73d04ed7ad0585aaaa1a5c6034f5257ac6ac8fde879de3673cb8ce76b0537442",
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

F4 [control] stderr:
warning: verifying with unauthenticated custodian/witness keys (no --pins supplied); VERIFIED rests on caller-supplied keys (F-P13)
warning: registry is unsigned (no signature_hex); V-2/V-5/V-7/V-8/V-9/V-15 rest on caller-supplied, unauthenticated values (F-P13)
warning: no anchors supplied (--anchors); the verdict rests on the operator's log alone (UNANCHORED, plan 07 §2.4)
liboqs-python faulthandler is disabled

F4 [control] verdict='VERIFIED' failed_step=None reason='all evaluated steps pass'
[F4] PASS-FAILED-AS-REQUIRED :: control-bundle-verifies :: exit=0 verdict='VERIFIED'
F4a tampered seal-entry header_hash: 1ae3e046f696451de09d545eae9ab6579673fd97eaf885def08ffed29bb9968929be682913f0d0c6827c55802752f9a6 -> 0ae3e046f696451de09d545eae9ab6579673fd97eaf885def08ffed29bb9968929be682913f0d0c6827c55802752f9a6
F4 [tampered-log-entry] verifier exit=2
F4 [tampered-log-entry] stdout:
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

F4 [tampered-log-entry] stderr:
warning: verifying with unauthenticated custodian/witness keys (no --pins supplied); VERIFIED rests on caller-supplied keys (F-P13)
warning: registry is unsigned (no signature_hex); V-2/V-5/V-7/V-8/V-9/V-15 rest on caller-supplied, unauthenticated values (F-P13)
warning: no anchors supplied (--anchors); the verdict rests on the operator's log alone (UNANCHORED, plan 07 §2.4)
liboqs-python faulthandler is disabled

F4 [tampered-log-entry] verdict='FAILED' failed_step='V-1' reason='log integrity failed: log_hash mismatch at index 0'
[F4] PASS-FAILED-AS-REQUIRED :: tampered-passport-log-entry-rejected :: exit=2 verdict='FAILED' failed_step='V-1' reason='log integrity failed: log_hash mismatch at index 0'
F4b checkpoint line index=1 of 3 lines
F4b tampered merkle_root: a7f5f75fc7750a49d9a5ec86ef7945dacff809938bf5451fb1803479876e1ce27919f41c0563208189c036c81a967112 -> 07f5f75fc7750a49d9a5ec86ef7945dacff809938bf5451fb1803479876e1ce27919f41c0563208189c036c81a967112
F4 [tampered-checkpoint] verifier exit=2
F4 [tampered-checkpoint] stdout:
{
  "anchor": null,
  "evidence_grade": "LOCAL-LOG-SIMULATED-CUSTODIANS",
  "failed_step": "V-1",
  "labels": [
    "UNANCHORED"
  ],
  "object_id": "",
  "profile": "",
  "reason": "log integrity failed: log_hash mismatch at index 1",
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

F4 [tampered-checkpoint] stderr:
warning: verifying with unauthenticated custodian/witness keys (no --pins supplied); VERIFIED rests on caller-supplied keys (F-P13)
warning: registry is unsigned (no signature_hex); V-2/V-5/V-7/V-8/V-9/V-15 rest on caller-supplied, unauthenticated values (F-P13)
warning: no anchors supplied (--anchors); the verdict rests on the operator's log alone (UNANCHORED, plan 07 §2.4)
liboqs-python faulthandler is disabled

F4 [tampered-checkpoint] verdict='FAILED' failed_step='V-1' reason='log integrity failed: log_hash mismatch at index 1'
[F4] PASS-FAILED-AS-REQUIRED :: tampered-checkpoint-merkle-root-rejected :: exit=2 verdict='FAILED' failed_step='V-1' reason='log integrity failed: log_hash mismatch at index 1'
F3 pre-burn copy: envelope sha256=ae4c856cea78d667bdde5c88378b0bc524e8ad0c62d61a7d20d72bb8f40f4204; epoch-1 material copied (ek1 1184 B, dk1 2400 B, ek2 4514 B, dk2 4602 B, s3 32 B)
F3 rewrap to epoch 2: epoch_id=2 body_digest=dfe7ca790a3180e8de02cc3befd37844...
F3 burn_epoch(1) audit: declared=BURNED vendor={'epoch': 1, 'old_epoch_open_failures': 1, 'old_epoch_population': 1, 'new_epoch_open_successes': 1, 'new_epoch_population': 1, 'burned': True, 'backup_restores_refused': 1, 'unaccounted_shares': 0, 'declared': 'BURNED'}
F3 epoch1 db status after burn: {'epoch_id': 1, 'anchor_commitment': 'd6ca3f57d331a0661bf19e16c5340a5dc5fdce88f642990df3faf0259b30def4e62d3828b879639379d79f1264288a9f', 'status': 'BURNED', 'created_at': '2026-12-08T01:13:55+00:00'}
[F3] PASS-FAILED-AS-REQUIRED :: burn-epoch-1-via-governance-path :: declared=BURNED
F3 post-burn open_envelope_bytes(predecessor epoch-1 envelope): ok=False error=OpenFailed: ERR-OPEN-FAILED
[F3] PASS-FAILED-AS-REQUIRED :: post-burn-open-predecessor-refused :: OpenFailed: ERR-OPEN-FAILED
F3 post-burn reconstruct epoch-1 secret (supplementary): ok=False result=SealError: epoch 1 is BURNED; reconstruction refused
[F3] PASS-FAILED-AS-REQUIRED :: post-burn-reconstruct-supplementary :: SealError: epoch 1 is BURNED; reconstruction refused
F3 successor open_object (epoch 2, expected to work): ok=True equal=True
FO budget INOPERABLE at startup: validity checker factory failed (ForkLibUnavailable('HQC FO check needs the liboqs fork at /home/hatch/workspace/nirvq-f1-burn-fix/tree-ghmain/.venv/oqs-fork/lib/liboqs.so (build it with scripts/build_liboqs_fork.sh); the HQC limb is Absent without it')) — KeyService built with no checker (checker_kind=none, fo_budget_operable=False); sealing/opening unaffected, decap budget unenforced
A09b fresh store, NO copied material: ok=False error=OpenFailed: ERR-OPEN-FAILED
[F3-A09b] PASS-FAILED-AS-REQUIRED :: fresh-store-no-copied-material-refused :: OpenFailed: ERR-OPEN-FAILED
FO budget INOPERABLE at startup: validity checker factory failed (ForkLibUnavailable('HQC FO check needs the liboqs fork at /home/hatch/workspace/nirvq-f1-burn-fix/tree-ghmain/.venv/oqs-fork/lib/liboqs.so (build it with scripts/build_liboqs_fork.sh); the HQC limb is Absent without it')) — KeyService built with no checker (checker_kind=none, fo_budget_operable=False); sealing/opening unaffected, decap budget unenforced
A09b fresh store import_epoch(copied material): ok=True result=imported
A09b fresh store WITH copied material, open copied envelope: ok=True equal_to_plaintext=True
[F3-A09b] PASS-FAILED-AS-REQUIRED :: DISCLOSED-LIMIT-copied-material-opens-in-fresh-store :: observed_open_succeeded=True (disclosed limit: burn destroys the service's material, not copies made before the burn)

=== TRACK32 SUMMARY ===
F1 :: control-quorum-customer-3-of-5 :: PASS :: reconstruct with exactly threshold shares: ok=True
F1 :: customer-2-of-5-below-threshold-3 :: PASS :: InsufficientShares: 2 share(s) presented, threshold is 3
F1 :: customer-1-of-5-below-threshold-3 :: PASS :: InsufficientShares: 1 share(s) presented, threshold is 3
F1 :: vendor-3-of-7-below-threshold-4-with-token :: PASS :: InsufficientShares: 3 share(s) presented, threshold is 4
F1 :: vendor-full-quorum-no-customer-gate-token :: PASS :: TokenRefused: no-token: vendor-sharing reconstruction requires a customer-gate token
F2 :: tamper-header-offset-10 :: PASS :: OpenFailed: ERR-OPEN-FAILED
F2 :: tamper-middle :: PASS :: OpenFailed: ERR-OPEN-FAILED
F2 :: tamper-last-byte :: PASS :: OpenFailed: ERR-OPEN-FAILED
F2 :: control-untampered-opens :: PASS :: ok=True
F4 :: control-bundle-verifies :: PASS :: exit=0 verdict='VERIFIED'
F4 :: tampered-passport-log-entry-rejected :: PASS :: exit=2 verdict='FAILED' failed_step='V-1' reason='log integrity failed: log_hash mismatch at index 0'
F4 :: tampered-checkpoint-merkle-root-rejected :: PASS :: exit=2 verdict='FAILED' failed_step='V-1' reason='log integrity failed: log_hash mismatch at index 1'
F3 :: burn-epoch-1-via-governance-path :: PASS :: declared=BURNED
F3 :: post-burn-open-predecessor-refused :: PASS :: OpenFailed: ERR-OPEN-FAILED
F3 :: post-burn-reconstruct-supplementary :: PASS :: SealError: epoch 1 is BURNED; reconstruction refused
F3-A09b :: fresh-store-no-copied-material-refused :: PASS :: OpenFailed: ERR-OPEN-FAILED
F3-A09b :: DISCLOSED-LIMIT-copied-material-opens-in-fresh-store :: PASS :: observed_open_succeeded=True (disclosed limit: burn destroys the service's material, not copies made before the burn)
TRACK32 RESULT: ALL FAILURE CASES BEHAVED AS REQUIRED (with A09b disclosed-limit observation recorded separately)
```

---

### P-33 — Measurements

**Result: MEASURED (executed benchmark; all numbers computed from
the raw samples shipped in the bundle).**

**Claim.** VAULT envelope overhead and seal / open / re-wrap
latencies, measured with the real KEM backend, with every raw sample
preserved.

**Exact command run** (script and raw outputs in the bundle; the
benchmark constructs the tree's `RealKemBackend` — no bare
`import oqs` — and times single operations with
`time.perf_counter_ns()`; warm-up 2 seals + 2 opens + 1 re-wrap
discarded; payloads deterministic, `random.Random(20261208)`;
correctness asserted on every repetition).

**Environment.** Machine: **AMD EPYC 9D25, 4 vCPU, shared VM**
(7,934 MiB RAM; Ubuntu 24.04.5 LTS, kernel 7.0.0-44-generic);
Python 3.12.3; liboqs 0.16.0; load averages around the run
≈ 0.94 / 1.37 / 0.91 before and 0.82 / 1.28 / 0.90 after (lightly
loaded, not idle — medians are the headline statistic). Profile
VAULT (ML-KEM-768 ciphertext 1,088 B; HQC-192 ciphertext 8,978 B).

**Envelope size overhead — exactly 10,495 B, constant:**

| Payload (B) | Envelope (B) | Overhead (B) | Overhead % |
|---:|---:|---:|---:|
| 256 | 10,751 | 10,495 | 4,099.61% |
| 4,096 | 14,591 | 10,495 | 256.23% |
| 65,536 | 76,031 | 10,495 | 16.01% |
| 1,048,576 | 1,059,071 | 10,495 | 1.0009% |

**Latencies (ms; median, with min–max and IQR):**

| Size | Op | n | Median | Min | Max | IQR |
|---:|---|---:|---:|---:|---:|---:|
| 256 B | seal | 20 | 16.753 | 16.505 | 17.358 | 0.187 |
| 256 B | open | 20 | 25.652 | 24.813 | 30.218 | 1.597 |
| 256 B | re-wrap | 20 | 41.962 | 41.201 | 74.727 | 2.606 |
| 4 KiB | seal | 10 | 16.715 | 16.567 | 16.875 | 0.163 |
| 4 KiB | open | 10 | 25.059 | 24.866 | 25.546 | 0.212 |
| 4 KiB | re-wrap | 10 | 43.249 | 41.177 | 70.061 | 1.578 |
| 64 KiB | seal | 15 | 17.224 | 16.786 | 21.270 | 2.443 |
| 64 KiB | open | 15 | 25.308 | 24.860 | 51.735 | 23.883 |
| 64 KiB | re-wrap | 15 | 42.991 | 41.561 | 70.073 | 25.164 |
| 1 MiB | seal | 5 | 21.787 | 21.079 | 46.412 | 1.307 |
| 1 MiB | open | 5 | 27.060 | 27.003 | 55.577 | 27.203 |
| 1 MiB | re-wrap | 5 | 72.679 | 71.746 | 80.526 | 3.970 |

Headline medians at 256 B (seed-backup scale): **seal 16.8 ms /
open 25.7 ms / re-wrap 42.0 ms**.

**Raw AES-256-GCM baseline (same run):** 1 MiB encrypt median
0.117 ms (n = 20); 64 KiB median 0.008 ms (n = 20). Throughput from
the 1 MiB medians: seal 45.90 objects/s vs raw AES-256-GCM
8,515.60 objects/s — seal throughput is **0.539%** of raw
AES-256-GCM throughput at 1 MiB.

**Cross-checks.** (1) Overhead: exactly consistent with the
previously published F8 Phase 2 figure (10,495 B). (2) Throughput
ratio: consistent (0.539% measured vs ≈0.53% published; absolute
throughputs differ in the same direction on both sides, as a load
difference produces). (3) HQC absolute times: divergent from the
published ~100 ms/op figure, and the divergence is explained by
machine load — the F8 record itself (run at load ≥5) gives floors of
~16 ms encapsulation / ~25 ms decapsulation with medians 2–3×
higher under load; this run (load ~1) lands essentially on those
floors. The paper should cite both figures with their loads.
Limits: n = 5 at 1 MiB; single shared machine, one run; HQC in
liboqs 0.16.0 is a reference implementation; the ABSOLUTE
(one-time-pad) tier was out of scope and not measured.

**Bundled artefacts (SHA-256).**

| Bundle path | Bytes | SHA-256 |
|---|---:|---|
| `p33-measurements/benchmark.py` | 6,327 | `7178d562599ef715fa7fe935dbd668badbaec2a25f14ba6bfb031e7db36a55b8` |
| `p33-measurements/output.log` | 859 | `7cb2fadeee9a4ccf4495d4c7873931ea737e01b213835d6c1547180c5a57ff49` |
| `p33-measurements/raw_results.json` | 11,205 | `818307091616e162cef6470186d2e30332e7e311e0d47650a8728fd3b82ec949` |
| `p33-measurements/raw_samples.csv` | 5,300 | `955eecd7321a0674931937d0ec105cdd79ee967c922d97cac358637a14a28dc9` |

Bundle index file: `evidence/README.md` (9,041 B, SHA-256
`7bdabbf8bbf69cd872381a816e23ebc1253fc4e16adb3c43c771ec77b5f83f62`).
**Bundle total: 31 files, 353,786 bytes** (file content; the six
`p32-failures/postfix/` artefacts were added with the post-fix
re-run recorded in P-32).

#### Full raw output — P-33 benchmark log (`p33-measurements/output.log`, SHA-256 `7cb2fadeee9a4ccf4495d4c7873931ea737e01b213835d6c1547180c5a57ff49`)

```text
liboqs-python faulthandler is disabled
backend_label=REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)
liboqs_version=0.16.0
warmup done
=== size 256 reps 20 ===
{"payload_bytes": 256, "envelope_bytes": 10751, "overhead_bytes": 10495}
seal median 16.753 ms, open 25.652 ms, rewrap 41.962 ms
=== size 4096 reps 10 ===
{"payload_bytes": 4096, "envelope_bytes": 14591, "overhead_bytes": 10495}
seal median 16.715 ms, open 25.059 ms, rewrap 43.249 ms
=== size 65536 reps 15 ===
{"payload_bytes": 65536, "envelope_bytes": 76031, "overhead_bytes": 10495}
seal median 17.224 ms, open 25.308 ms, rewrap 42.991 ms
=== size 1048576 reps 5 ===
{"payload_bytes": 1048576, "envelope_bytes": 1059071, "overhead_bytes": 10495}
seal median 21.787 ms, open 27.060 ms, rewrap 72.679 ms
AES-GCM 65536: median 0.0084 ms
AES-GCM 1048576: median 0.1174 ms
WROTE raw_results.json
```

The complete per-repetition samples are the bundle files `p33-measurements/raw_samples.csv` (SHA-256 `955eecd7321a0674931937d0ec105cdd79ee967c922d97cac358637a14a28dc9`) and `p33-measurements/raw_results.json` (SHA-256 `818307091616e162cef6470186d2e30332e7e311e0d47650a8728fd3b82ec949`); every statistic in the tables above is recomputed from them.

---

### Environment & reproducibility limits

The `nirvq-system` code tree is private. Readers of the paper
therefore **can**:

- verify the SHA-256 of every bundled artefact against the values
  in this annex (hash recomputation needs only standard tools);
- verify the P-30 OpenTimestamps proof with `ots verify`
  (its Bitcoin attestation landed in Bitcoin block 979218), and
  inspect it at any time with `ots info`;
- inspect the envelope and Passport-log structure from the bundled
  samples (`p29-seal/`, `p31-migration/`) against the format
  parameters stated in the paper;
- recompute every P-33 statistic from the shipped raw samples.

Readers **cannot** re-run the private code: the proof scripts in
the bundle are the exact scripts executed, and the `output.log`
files are the full raw records of those executions, but executing
them requires the private tree. That limit is stated plainly rather
than papered over: the bundle proves *what was run and what it
produced*, with hash- and timestamp-level tamper-evidence — it does
not make the system itself reproducible by third parties.

Carried-through labels (the tree's own, unchanged by any proof
here): SIMULATED CUSTODIANS; simulated 5-of-9 ML-DSA-65 checkpoint
multisignature; Passport logs are LOCAL and, in P-29/P-31/P-32,
UNANCHORED (P-30 anchors the P-29 log's manifest; that anchor is
confirmed in Bitcoin block 979218, as stated); burn authorisation in P-31/P-32 is the
tree's in-process simulated-curator procedure (evidence grade
PROCEDURE-ONLY). No proof in this annex upgrades any of these
labels.
