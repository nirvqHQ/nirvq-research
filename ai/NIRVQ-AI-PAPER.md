# Sealing the Record of AI: Post-Quantum Archive Protection for the AI Ecosystem's Long-Lived Secrets

**NIRVQ Team** · December 2026

**Status.** Pre-production reference implementation; an
independent-review package has been prepared, and no review firm
has been engaged. The system described is pre-revenue, with zero
customers and zero letters of intent. Every executed claim in this
paper is backed by the evidence bundle published with it; anything
that cannot be checked from the paper and bundle alone is labelled
*asserted — not independently checkable* where it appears.

## Abstract

The AI ecosystem keeps two kinds of long-lived secrets, and the
quantum era threatens them differently. The first is *confidential
material with a long shelf life*: not, in the main, frontier model
weights — whose commercial value decays in months — but the records
around them: training and human-feedback datasets carrying personal
data that does not depreciate, embedding stores from which source
text is recoverable, inference and safety logs under retention
duties and litigation holds, and the small root credentials on
which release integrity depends. This material is exposed today
through harvest-now-decrypt-later: transfers and archives whose
content is symmetric-encrypted but whose keys are wrapped, imported,
or transported under RSA and elliptic-curve cryptography that a
cryptographically relevant quantum computer (CRQC) would break.
The second kind is *provenance*: model-signing bundles (OpenSSF
Model Signing / Sigstore) and C2PA content credentials whose
evidentiary value rests on classical signatures. A signature scheme's
fall does not merely weaken future signatures — it retroactively
destroys the ability to distinguish genuine pre-break artefacts
from forged ones, except where the artefact's hash was anchored,
before the break, in a structure whose integrity does not depend
on that scheme.

This paper applies NIRVQ — a post-quantum archive-sealing system
built on a dual-KEM combiner (ML-KEM-768 + HQC-192) with a
threshold-held anchor secret, header-only re-wrap migration, and a
per-object, hash-chained, externally anchored lifecycle record
(the Ciphertext Passport) — to the AI ecosystem's archive classes,
class by class, with the poor fits stated as plainly as the fits.
We are equally plain about the system: its strongest confidentiality
claim is a plausible conjecture, not a proven result; its custody
today is separate processes on one machine; and its production
envelope, as shipped, refuses payloads above 16 MiB — a limit this
paper's own measurements found and report. The executed
demonstrations (Appendix A) seal a synthetic model-checkpoint
archive and reopen it byte-identically (P-AI-1), measure the
envelope from 1 KB to 1 GB and find both the constant 10,495-byte
overhead and the 16 MiB shipped cap (P-AI-2), migrate a sealed
object by re-wrap with zero payload decryption in the re-wrap
itself (P-AI-3), refuse every failure case including post-burn
reconstruction under the merged PR #14 fix (P-AI-4), and stamp this
paper's evidence root with OpenTimestamps — calendar-attested at
first writing and since confirmed in Bitcoin block
[979233](https://mempool.space/block/979233) (P-AI-5).

## 1. Introduction

Discussions of quantum risk to AI usually stop at a slogan —
"quantum computers will steal the models." This paper replaces the
slogan with an inventory. What, exactly, does an AI organisation
hold that must stay secret or stay *provable* for longer than the
plausible arrival window of a cryptographically relevant quantum
computer? The answer turns out to be uneven, and the unevenness is
the paper's organising observation: the artefact with the shortest
secrecy horizon (frontier weights) is the one the slogan names,
while the artefacts with the longest horizons (personal-data-bearing
datasets, retention-bound logs, provenance records, root
credentials) are the ones it ignores.

Two failure modes organise everything that follows.

**Confidentiality failure** is the familiar harvest-now-decrypt-later
(HNDL) pattern. An adversary records ciphertext today — a TLS
session carrying a checkpoint between a training cluster and a
cloud bucket, an exported archive whose data key was wrapped under
RSA — and decrypts it when a CRQC exists. The bulk cipher is rarely
the weak leg: AES-256 content encryption is comparatively
quantum-tough, and this paper concedes that point at full strength
(§2.1, §9). The exposure lives in the *key lifecycle around the
content*: asymmetric wrapping, key import blobs, recorded key-exchange,
and decades of copies.

**Provenance failure** is quieter and, we argue, more original to
analyse. Model signing (OpenSSF Model Signing, built on Sigstore)
and content credentials (C2PA) exist so that a future verifier can
establish that an artefact is what it claims to be. Their
signatures are classical. When the signing scheme falls, the
question is not whether new signatures can be trusted — it is
whether *old* ones can still be distinguished from forgeries minted
after the break with recovered keys. Section 2.2 shows the answer
depends entirely on what time-evidence was created *before* the
break: an unanchored signature collapses completely; a hash anchored
in a witnessed, hash-based structure survives on a different
assumption base. Evidence of this kind cannot be created
retroactively. That asymmetry — cheap to create now, impossible to
create later — is the strongest argument in this paper, and it does
not depend on any particular CRQC arrival date.

NIRVQ, the system applied here, is an archive-sealing construction:
objects are sealed once into the NVQ4 envelope (two post-quantum
KEM families plus a threshold-held anchor secret), migrated by
header-only re-wrap when a primitive is revoked (the payload
ciphertext is never decrypted in migration), and accompanied for
life by a Ciphertext Passport — a hash-chained lifecycle record,
periodically checkpointed and anchored to Bitcoin — that a third
party can verify without the operator. Section 4 describes the
construction at exactly the strength its evidence supports, which
is less than its design intends and more than a prototype usually
shows: its failure modes have been exercised, one real defect its
proofs found has been fixed and re-proved, and its measurements in
this paper include the ones that bound its claims (a 16 MiB
as-shipped payload cap, a 1 GB verification memory wall).

**Scope.** This paper is about *archives*: frozen, retained
artefacts. Live systems — inference serving, training runs in
progress, live vector indexes, operational signing keys in an HSM —
are out of scope, and §5 says so row by row. It is about the secret
classes only: open weights are public by design and need no
protection. And it is written under a discipline the reader can
check: every quantitative claim is either executed in Appendix A,
cited to a primary source, or labelled an estimate.

## 2. The two quantum problems for AI

### 2.1 Confidentiality: the archive classes and their horizons

**Weights and checkpoints.** A frontier lab's artefact inventory
includes base weights, full training checkpoints (weights plus
optimiser state plus the metadata needed to resume exactly), and
post-trained lineages (base → context extension → SFT → RL/RLHF),
plus small derived artefacts such as LoRA adapters. Weights are
genuinely crown-jewel against *conventional* theft — RAND's 2024
analysis counts 38 distinct attack vectors and notes that theft
yields complete control of the model — and they are expensive:
Epoch AI / Cottier et al. estimate [estimate] the GPT-4 final
training run at ~$40M in amortised hardware and energy, with total
development compute 1.2–4× the final run. But their *confidentiality
horizon* is short. Capability-equivalence prices fall roughly
5–10× per year [estimate], and the open-weight lag behind the
frontier is measured in months. A checkpoint's replacement value
approaches ~1% within about two years at those decay rates
[estimate]. In Mosca's terms (§3), for undifferentiated frontier
weights the shelf-life term X is plausibly 6–24 months — too short,
on its own, to carry this paper's premise. We say so here, in the
problem statement, rather than burying the concession in §9.

**Datasets.** The horizon inverts. Training, fine-tuning, and
human-feedback corpora carry personal data, and personal data does
not depreciate: a data subject is identifiable for their lifetime,
special-category data is special for as long as it exists, and the
legal exposure (GDPR Art. 83(5): €20M or 4% of global turnover)
persists with it. Memorisation couples the dataset to the weights:
Carlini et al. extracted hundreds of verbatim sequences, including
personal data, from GPT-2, and later work extracted training data
from production ChatGPT at rates far above baseline — so "we
deleted the corpus but kept the model" is not a clean separation.
Licensed corpora add a second, contractual horizon, and audit
duties (EU AI Act Arts. 10/12) a third. For PII-bearing datasets,
X is measured in years to decades, and in the limit is the data
subjects' lifetimes.

**Embeddings.** A vector store is not a safe derivative of a
corpus; on current evidence it is close to a copy of it. Song &
Raghunathan (CCS 2020) recovered 50–70% of input words from
embeddings and inferred attributes well above baseline. Morris et
al. (Vec2Text, EMNLP 2023) recovered 92.0% of 32-token inputs
*exactly* (BLEU 97.3) from GTR-base embeddings, 60.9% exactly from
OpenAI ada-002 embeddings at 32 tokens (falling to 8.0% at ~81
tokens), and 89.2% of *synthetic names inserted into* clinical
notes from their 32-token embeddings — a name-filtered sample
truncated at 32 tokens, quoted here with its construction
attached — under a stated threat model (query access to the same
embedder). Later work with the released attack code reproduces
the GTR-base result closely (98.5 BLEU / 94% exact) and shows the
effect is design-dependent (quantisation and secret per-user
transforms mitigate; noise defences are partial); but the ada-002
32-token figure did *not* replicate with the released artefacts —
4.8% exact match against the reported 60.9% — because the
original measurement used a checkpoint that was never released,
so the 60.9% figure stands here as reported, not as reproduced. The consequence for archive
classification is direct: encrypting a corpus while leaving its
embeddings in a hosted store in the clear protects the wrong copy.

**Logs, backups, and credential archives.** Inference and
conversation logs exist in several copies (provider abuse logs,
application state, customer databases, observability traces) with
retention set by a stack of drivers: provider policies (30 days to
years, varying by surface and opt-ins), EU AI Act log retention of
at least six months for high-risk systems (Arts. 19/26) against ten
years for technical documentation (Art. 18), sectoral rules (five
years under MiFID II/AMLD, six under SEC 17a-4, twenty-five for
clinical-trial master files), and litigation holds that convert
30-day logs into indefinite ones — as happened, publicly, in
*NYT v. OpenAI*. MLOps backups inherit every class they copy and
add their own clock (object-lock and legal-hold modes can make
deletion impossible even for the owner). Credential archives are
the uncontrolled mirror image: GitGuardian's 2026 report counts
28.65M new secrets in public GitHub in 2025, 1.275M of them
AI-service secrets, and 64% of the secrets that were valid in 2022 still valid in January 2026 — credentials, once archived anywhere, tend to stay
live and stay copied.

**The exposure mechanism.** None of this material is exposed
because AES is weak. It is exposed because of how it *moves and
rests*: checkpoint and dataset transfers traverse TLS (model-hub
downloads, cloud storage, CDN legs, registry pulls); archived
ciphertext in real estates is wrapped under RSA-OAEP, ECDH-ES,
X25519 (age), OpenPGP, or asymmetric KMS keys; cloud key-import
blobs are wrapped under RSA by specification (AWS's own import
documentation is a clean, checkable example). Forward secrecy does
not rescue recorded sessions: Shor's algorithm recovers the secret
from the recorded *public* ECDHE shares. The classification rule
this paper uses is therefore: an artefact's quantum exposure is
determined by its wrapping and *every* transit leg it has ever
taken — not by the label on its bulk cipher. A symmetric-only
archive (AES-256, symmetric key handling throughout its life) is,
by contrast, Grover-bounded at ~2^128 idealised work and has no
HNDL emergency of its own; §9 concedes the full strength of that
point.

### 2.2 Provenance: the failure that cannot be repaired afterwards

Model signing exists to make artefact origin checkable. The
OpenSSF Model Signing specification (OMS v1.0) composes DSSE,
in-toto, and the Sigstore bundle format over a manifest of
per-file hashes (SHA-256 by default). Its production signature
algorithms — per the Sigstore algorithm registry — are RSA, ECDSA
(P-256/384/521), and Ed25519: all factoring/discrete-log based.
ML-DSA appears in the registry as *experimental, not operational*.
Crucially, OMS has three signing methods, and only the keyless
`sigstore` method *must* include a transparency-log (Rekor) entry;
for bare-key signing, the spec states that transparency-log
entries and timestamp data "are not applicable and MAY be absent."

That detail decides the post-break analysis. Distinguish three
cases for a signature made before its scheme falls:

- **Unanchored (bare key or certificate).** Total evidentiary
  collapse. The public key is public by design; a post-break
  adversary derives the private key and mints bundles
  indistinguishable from genuine ones — for artefacts of any
  claimed age. Unlike classical key compromise, the break is
  universal, silent, and undatable: there is no "revoke from this
  date" line to draw. (Discarding an ephemeral keyless private key
  does not help; Shor needs only the published public key. This is
  harvest-now-*forge*-later, and nothing needs harvesting.)
- **RFC 3161 timestamp only.** Nearly as bad. A timestamp token is
  itself a classical signature; a recovered TSA key mints tokens
  with arbitrary past `genTime`. The timestamp inherits the failure
  it was meant to bound.
- **Anchored in a witnessed hash structure.** What survives is not
  the signature but the *inclusion proof*: the artefact's hash sat
  in a Merkle tree whose head was independently witnessed before
  the break, inside (for keyless Sigstore) the signing
  certificate's ~10-minute validity window. The inference "these
  bytes existed, bound to this identity claim, while the scheme
  was still unforgeable" then rests on hash functions and the
  witnessing — a different assumption base from the broken scheme —
  conditional on pre-break tree heads having been archived by
  parties other than the log operator, whose own checkpoint
  signatures fall with everything else.

C2PA content credentials land in the same analysis, with a version
trap to avoid: through v2.3 the C2PA claim-signature allowlist was
classical-only (ES/PS/EdDSA), but **v2.5 adds ML-DSA-44/65/87** —
optional, not mandated, and the claim signature's PQ status does
not make the certificate chain PQ. Every pre-2.5 manifest is
classically signed; the spec's longevity language ("can be
validated indefinitely") is framed around credential expiry and
revocation, never conditioned on the signing algorithm remaining
unforgeable; and the spec contains no transparency log. C2PA has
no confidentiality to lose — its manifests are plaintext by design
— so its quantum failure is purely attributional: the signer's
public key ships inside every manifest, and post-break forgery of
provenance is silent and perfect, while the SHA-2 content binding
survives (the degradation is in *who* is attested, not *what* is
bound).

The common structure: in both ecosystems, the only provenance that
survives a signature break is provenance whose *time* was fixed,
before the break, by hashes anchored in structures that do not
themselves depend on the broken scheme — and such evidence cannot
be manufactured after the fact. Section 6 returns to this with the
Passport's role stated at its demonstrated strength.

A note on the incumbent frameworks, because they define what labs currently plan against: the three frontier labs' published safety frameworks — Anthropic's Responsible Scaling Policy (v3.4), OpenAI's Preparedness Framework (v2), and Google DeepMind's Frontier Safety Framework (v3.1) — address weight security as a conventional control problem (access control, insider threat, exfiltration resistance, with RAND's SL-4/SL-5 analysis as the quantitative backbone [Nevo et al. 2024]). In full-text search of all nine published versions of the three frameworks, the words "quantum" and "post-quantum" occur zero times, and none of the three addresses archive secrecy lifetimes or harvest-now-decrypt-later at all. That is not a criticism of documents written for a different purpose; it is a measurement of the gap this paper is about: the archive-confidentiality horizon of AI's long-lived secrets is, as of December 2026, unowned by any published lab framework.

## 3. Threat model

**Adversary.** A patient, well-resourced adversary — state-level
or state-adjacent — who (i) records ciphertext and public-key
material at scale today (network observation, breach archives,
public artefact collection), (ii) stores it indefinitely, and
(iii) obtains a cryptographically relevant quantum computer at an
unknown future date. We make no prediction of that date. Expert
elicitation (Global Risk Institute, 2025 edition: 26 experts)
places a CRQC breaking RSA-2048 within 24 hours at 28–49% within
10 years and 51–70% within 15 years — elicitation, not forecast,
and cited only to show the window is inside planning horizons, not
to date it. NIST IR 8547 (final, October 2026) deprecates
quantum-vulnerable signature algorithms after 2030 and disallows
them after 2035; that is migration policy, and we cite it as such.

**Decision rule.** Mosca's inequality: if X (required secrecy
shelf life) + Y (migration time) > Z (time until the threat
arrives), the exposure exists *today*, because the recording is
happening today. This paper's work is mostly in X, per class
(§2.1): months for undifferentiated frontier weights; years to
decades for PII datasets, retention-bound logs, and provenance
records. Y for a real archive estate — inventory, re-wrap, verify —
is measured in years at institutional scale, a point the steelman
in §9 turns against us fairly (if migration is slow and expensive,
it must be spent on the right classes).

**The conjunction, stated honestly.** For any given artefact,
HNDL loss requires a conjunction: the artefact was captured (in
transit or at rest), retained by the adversary, still valuable
when a CRQC arrives, not re-protected in the interim, and worth
the adversary's prioritisation. We do not multiply invented
probabilities. The claim is narrower and, we believe, sufficient:
capture and retention are *already happening* as ordinary
intelligence practice (and, for public-key material, require no
capture at all); the classes in §2.1 with decade-scale X are
exactly the classes where the remaining terms are most plausible;
and the defensive action this paper evaluates — sealing archives
under post-quantum wrapping with a verifiable migration history —
is priced once, at archive time, against the whole conjunction.

**Out of scope.** Endpoint compromise, insiders, and conventional
intrusion dominate the real loss ledger today (§9 concedes this);
NIRVQ is not a control for them and this paper does not present it
as one. Artefacts *in use* — in GPU memory, in a training run, in
a serving path — are plaintext by necessity and out of scope.
The operator-as-adversary case bounds the Passport: a log held by
a single operator does not hold against that operator; external
anchoring is the compensating control, at the strength §6 states.

## 4. The NIRVQ construction

**The NVQ4 combiner.** The envelope's key-encryption key is
derived via HKDF-SHA-384 (Extract + Expand, RFC 5869, with
distinct labels for the KEK and the header tag key) from the
concatenation ML-KEM secret ‖ HQC secret ‖ anchor secret, bound
to context: the header hash, both KEM ciphertexts, the parameter
identifiers, and the epoch; under it sits a random per-object
data-encryption key, wrapped in the envelope header, with the body
under AES-256-GCM and an HMAC-SHA-384 tag over the canonical
header. All three inputs are required; the combiner refuses an
incomplete component set, and there is no subset fallback. The design intent is asymmetric: confidentiality is *intended* to hold if at least one of the three legs stays secret, while opening requires all three, so confidentiality is defender-OR by design intent and liveness is conjunctive. That survival property is graded, in this paper and
in the project's own framework, as a **plausible conjecture, not a
proven result**: the general AND-survival property is *Specified*,
not *Demonstrated*, and the leg on which confidentiality rests
after both KEM families have fallen — the anchor secret alone,
assumption A-EXT — has been endorsed by no independent reviewer.
NVQ4 is a bespoke combiner. It resembles the parallel combiners
analysed by Giacon, Heuer, and Poettering (GHP18) and concrete
combiners such as X-Wing, but it is an instantiation of neither —
it takes three inputs, one of which is not a KEM secret — and a
bespoke construction does not inherit a theorem by resemblance.
What has been demonstrated by testing is narrower: this
implementation refuses incomplete, substituted, or downgraded
component sets. Refusal behaviour is not a confidentiality proof,
and this paper does not present it as one. Two implementation
facts are part of the construction as built. The HQC leg
(HQC-192) is the liboqs reference implementation: HQC was selected
by NIST as a backup KEM on a code-based assumption distinct from
ML-KEM's, but it is *selected, not standardised* — ML-KEM alone is
a FIPS standard (FIPS 203) — and a reference implementation is not
a side-channel-hardened production implementation; both KEM legs
are in any case consumed through the one liboqs library (0.16.0,
pinned), so the legs are algebraically diverse but operationally
correlated. And epoch and backup keys are shared using Pedersen
distributed key generation with Feldman verifiable secret sharing,
whose commitments are only discrete-log-hiding, with the
consequence stated in full in §9.

**Threshold custody.** Epoch keys and the anchor secret are never
held whole outside the controlled reconstruction path. The
verified configurations use Pedersen DKG with dual sharings
(vendor 4-of-7, customer 3-of-5); the anchor travels a separate
custody path and enters envelopes only as a SHA-384 commitment.
In distributed mode (merged), custodian services run as separate
OS processes — on **one machine** — serving share operations over
Unix sockets with HMAC-framed requests and Ed25519-signed
responses; the sealing process holds no custodian store. Verified
behaviours (proof tests 6/6, *asserted — not independently
checkable* from this paper's bundle; they are programme results
from the production-gates verification): seal and open across
three custodian processes; killing two of three makes open fail
closed and new-epoch DKG fail; a single custodian store cannot
open; full custodian restart recovers a previously sealed
envelope. The `KeyStore` seam offers `FileKeyStore` (cleartext at
rest under 0600 — evaluation only) and a `Pkcs11KeyStore` that is
configuration-only, **untested against real or software HSM**, and
fails closed rather than falling back.

**Header-only re-wrap.** When governance revokes or rotates a
primitive, each affected envelope's *header only* is re-wrapped
under the surviving/new component set: the payload ciphertext is
byte-identical before and after (demonstrated, P-AI-3), the
payload is never decrypted in the re-wrap itself, and a REWRAP
event binding predecessor to successor is appended to the
Passport. Rotation is one-way. The demonstrated migration is
epoch/key rotation *within* the envelope's supported component
tree; **a cross-suite primitive swap is not supported in-tree** —
such a move would be a decrypt-and-reseal, and this paper does not
claim it.

**The Ciphertext Passport.** Each object carries an append-only,
hash-chained (HMAC-SHA-384) lifecycle log — SEAL, OPEN/VERIFY,
REWRAP, burn and revocation-response events — with periodic Merkle
checkpoints countersigned by the custodian/witness set, exportable
as a bundle that a standalone verifier checks without the operator
(chain integrity, checkpoint countersignatures, Merkle inclusion,
envelope↔log cross-check). In the reference build the log is local
to one operator, its countersignatures are a multisignature of
simulated custodians rather than a true threshold signature, and
the Passport master key is in-memory only (not persisted by the
opt-in G6 mechanism in the wired service). §6 takes up what this
instrument does and does not prove.

**Epoch persistence (G6).** Opt-in and **off by default**: epoch
material is sealed under a per-epoch backup KEK (Pedersen DKG,
default 3-of-5, never written to disk) so a restart can recover
epochs with a threshold of custodian share bundles, failing closed
below quorum or on a corrupted share. G6 is merged at the
core/service level; it is **not yet wired into the production
(wired) service CLI**, and share-bundle custody in the G6 path is
still simulated (JSON bundle files).

**Governance and burn.** A threat feed's curators (verified configuration 7-of-9) sign revocation artefacts validated against a pinned constitution; a burn board (5-of-9, signed votes replay-bound by per-proposal monotonic nonces) authorises epoch burns (threshold figures asserted — not independently checkable from this paper and bundle). Burning destroys the service's live epoch material (and
any G6 entry, in the same step) and refuses all later operations
under the epoch — including, since the PR #14 fix, reconstruction,
backup, refresh, and restore paths in the F1 epoch service
(P-AI-4). Governance *logic* is demonstrated end-to-end in the project's own executed demonstrations (asserted — not independently checkable from this paper and bundle; the governance demonstration artefacts are not in the bundle);
governance *authority* in the integrated build is exercised with
simulated curators and caller-asserted thresholds. Production
governance requires real, independently held keys — deployment
work, not a property of this build.

**The ABSOLUTE tier.** A separate service: one-time pad with
Wegman–Carter authentication — confidentiality information-theoretic
*conditional on pad quality and pad secrecy*. Its layout is
enforced in code: five depots, one Shamir share per depot,
jurisdictional separation required, construction refusing
co-located, duplicate, or unassigned shares. A cumulative
operator-declared value cap of **USD 250,000** per estate is
enforced in code, checked before pad reservation (seals without a
value declaration fall outside the accounting — a documented,
test-asserted limitation; the ABSOLUTE layout, cap, and test assertions in this paragraph are asserted — not independently checkable from this paper and bundle, as no ABSOLUTE demonstration is in the bundle). Entropy is `os.urandom`, not an assessed QRNG; **no real depot network is deployed**. §5 and §9
assess where this tier does and does not fit AI artefacts; the
short version is that it fits the keys to the kingdom, deliberately
not the kingdom.

**Profiles and overhead.** The VAULT profile's measured birth
overhead over payload is **10,495 B**, constant from 1 KB to 1 GB
(P-AI-2; VAULT-FEDERAL 1,502 B and CORE 1,433 B are the smaller
profiles' figures from the sister programme's F8 measurements,
*asserted — not independently checkable* here). Almost all of the
VAULT overhead is the HQC ciphertext. The as-shipped payload cap
(16 MiB body / 64 MiB envelope) is a construction fact of the
current build and is treated as one throughout §5 and §8.

## 5. Applying NIRVQ to AI data classes

The mapping below follows one rule: a class earns a sealing
recommendation only if it is *frozen* (or freezable), *retained*,
and *harmed by disclosure or by unprovable history* — and the
recommendation never exceeds what the demonstrated system can do
today, which includes the 16 MiB as-shipped payload cap: classes
whose artefacts exceed it are mapped to the tier they *would*
occupy once the cap is lifted or chunking lands, and are marked
[capability-gated] so the distinction is not blurred.

| AI data class | Recommended treatment | Decisive reasons |
|---|---|---|
| Frontier base weights (cold archive) | **VAULT** [capability-gated] (NOT-ABSOLUTE) | Irreversible if disclosed; harvest exposure lives in the wrap; header-only re-wrap migrates it without decryption; Passport proves which artefact was sealed. ABSOLUTE is a poor fit: 1:1 pad against tens–hundreds of GB, and honest declared value exceeds the USD 250,000 estate cap by orders of magnitude |
| Intermediate checkpoints | **Conventional control**; **VAULT** [capability-gated] only for deliberately retained milestone checkpoints (NOT-ABSOLUTE) | Numerous, large, short-lived, routinely opened for resumption; availability dominates. A frozen, long-retained milestone is reclassified as a cold weight archive |
| Fine-tunes / adapters | **VAULT** [capability-gated where the artefact exceeds the cap] (NOT-ABSOLUTE) | Versioned, shipped, retained for years; wrap is the harvest exposure; Passport provenance (base + data + release) is core value. Derived and retirable, so compromise is bounded — no pad case |
| Training / RLHF datasets | **VAULT** for frozen canonical snapshots [capability-gated at bulk scale]; **conventional control** for working copies (NOT-ABSOLUTE) | Bulk (GB–TB) makes 1:1 pad absurd and value exceeds the cap. Frozen snapshots need confidentiality plus provable provenance (the exact data a model was trained on); working copies are live data |
| Embedding / vector stores | **Conventional control** for the live store; **VAULT** [capability-gated] only for frozen export snapshots (NOT-ABSOLUTE) | Live index is a live system — continuous query/update, rebuildable from source. Embeddings carry source-data sensitivity (§2.1); only cold, long-retained snapshots are sealable |
| Inference logs | **Conventional control** (NOT-ABSOLUTE; not bulk-VAULT) | Highest volume and churn; routinely opened; must support search, selective disclosure, per-record erasure, and compelled production — fail-closed bulk sealing is the wrong failure direction. Integrity is met at digest granularity (anchor the segment digest), not by sealing contents |

| AI data class | Recommended treatment | Decisive reasons |
|---|---|---|
| Signing / provenance credentials | **VAULT-with-ABSOLUTE-tranche** | The one genuine ABSOLUTE fit: root/recovery credential backups are tiny (bytes–KB), static, rarely opened, and compromise poisons the trust root for every verifier — no rotation repairs the past — subject to the shared USD 250,000 estate cap, tranche confined to offline root/recovery copies. Operational keys: VAULT. Live keys stay in HSM/KMS |
| MLOps backups | **VAULT** [capability-gated] (NOT-ABSOLUTE) | Primary need is integrity/provenance of how a model was produced; material is revised with the infrastructure and must be openable under duress. Embedded weights/credentials reclassify to their own rows |
| API-key archives | **Conventional control** (NOT-ABSOLUTE) | Active keys are live credentials: their security model is scoping, rotation, and instant revocation in a secrets manager — sealing adds a harvest-shaped copy and buys nothing. Retired keys: revoke and destroy, retain metadata only. Still-valid cold break-glass roots reclassify to the credentials row |
| Hot inference-serving weights | **Out of scope** | Live system: loaded and served continuously, rolled on deployment cadence, cannot fail closed. Only a separate cold archive copy is tiered (as frontier base weights) |
| Live training runs | **Out of scope** | Live, mutating by definition. Only what a run leaves behind, once frozen and retained, enters scope |

Three cross-cutting judgements deserve prose, not just table
cells.

**The half-life synthesis.** The strongest counter to this paper
(§9, Track 11/22 research) is that frontier weights depreciate too
fast to need decade-scale protection. The synthesis the evidence
supports is a split: *capability has a half-life of months;
liability has a half-life of a decade or more.* The long tail is
real — in September 2026, 10 of the 15 most-downloaded models on
Hugging Face dated to 2022 or earlier, with BERT (2018) still at tens of millions of downloads a month [as reported in third-party telemetry summaries] —
and fine-tunes inherit the horizon of the proprietary data baked
into them. But the load-bearing classes for this paper are the
ones whose horizon is set by law and by other people's lifetimes,
not by the capability frontier: PII datasets, retention-bound
logs, and provenance records. The weights row is in the table
because cold weight archives exist and their wrap is exposed —
not because weights carry the premise.

**ABSOLUTE, plainly.** Three independent disqualifiers, each
sufficient, keep ABSOLUTE away from frontier weights and bulk
datasets: pad is consumed 1:1 and never reused (a ~140 GB 16-bit
70B-parameter weight file is ~140 GB of fresh pad *per seal*, on
elementary arithmetic); the code-enforced $250k declared-value cap (asserted — not independently checkable from this paper and bundle; no ABSOLUTE demonstration is in the bundle) would refuse an honestly valued frontier estate before pad reservation; and the tier is pre-production — depots undeployed,
entropy `os.urandom` rather than the assessed QRNG its own design
requires, so even its information-theoretic guarantee is
conditional on a premise the current build does not meet. Its
genuine AI fit is narrow and real: release-signing key archives,
root and break-glass credentials, master seeds, and the master
keys of VAULT estates — small, static, ceremony-opened, and
long-lived. A vault for the keys to the kingdom, deliberately not
a vault for the kingdom itself.

**Throughput honesty.** Bulk classes (datasets, weight archives)
are marked [capability-gated] for a measured reason: the shipped
envelope refuses bodies above 16 MiB (P-AI-2). The cap-lifted
supplementary measurements (100 MB clean; 1 GB seal/open/re-wrap
succeeding with a verification-step memory wall) show the format
is not the obstacle — but a paper that mapped TB-scale classes to
a 16 MiB-capped build without the marker would be selling, not
describing. Chunking or a considered cap change is engineering
work that has not been done.

## 6. Anchoring and provenance evidence

The Passport (§4) is a *history-integrity* instrument. For a
sealed model artefact it records the lifecycle — seal, verify/open,
re-wrap, revocation response, burn — as a hash-chained,
checkpointed log that an auditor, a release-governance board, or
an incident-response team can check **operator-absent**, from an
exported bundle, without trusting the operator's live systems.
That is a different thing from *provenance* in the origin sense,
and the distinction is load-bearing for this paper's audience:

| Layer | Instrument | Question it answers |
|---|---|---|
| Origin | Model signing (OMS/Sigstore) | Who released these bytes? |
| Content | C2PA credentials | Who attests to this media's history of edits? |
| Archive survival | Ciphertext Passport + anchoring | What happened to the sealed artefact, under whose keys, migrated how, and can that history itself survive the fall of the schemes it records? |

Neither layer may borrow another's conclusion. A Passport knows
nothing before its first SEAL event; a signature says nothing
about what happened to the archive afterwards. What the Passport
uniquely adds is the third row — and §2.2 is why it matters: when
a release's OMS bundle is bound into the artefact's SEAL event
and the Passport's checkpoints are anchored to Bitcoin *before*
any break, the bundle acquires temporal evidence (these bytes,
bound to this artefact, existed no later than block *N*) whose
assumption base — hash functions plus Bitcoin proof-of-work —
does not include the signature scheme that later fell. Six
scopings travel with that claim wherever it is made: existence is
not validity (anchoring shows the bundle existed, not that its
signature was honestly made); block height is not wall-clock time;
the un-anchored tail window equals the checkpoint cadence;
pending is not anchored (P-AI-5's own state at first writing;
it has since confirmed — §8);
the `.ots` proof artefact must itself be preserved, or the anchor
is practically undiscoverable; and the one completed anchor in
this programme's history (block 979115) attests a *different*
programme's manifest — precedent for the mechanism, never evidence
about any AI artefact.

**What anchoring proves and does not prove.** An anchor proves a
hash existed no later than its block, and gives post-anchor
tamper-evidence for the history under it. It does not prove the
recorded events were honest when recorded (a prospective falsehood
anchors flawlessly; witnessing by independent parties is the real
control, and witnessing in the reference build is still
simulated), does not prove completeness or uniqueness (an operator
can keep a shadow log), and does not order events more finely than
the checkpoint interval plus anchor-completion lag — the
*post-checkpoint tail* is the rewrite window, and incident-window
events sit inside it most exposed.

**Recommended anchoring policy for an AI lab** (design; adapted
from Track 15's twelve-item policy, stated here in brief): anchor
hashes only — checkpoint roots and domain-separated manifest
hashes, never content, ciphertext, per-object digests of guessable
material, or labels; countersigned checkpoints at event batches
and at least hourly while sealing is active; an OpenTimestamps
anchor on every checkpoint, with an un-upgraded proof after 24
hours treated as *unanchored*; a fixed-rhythm OP_RETURN backstop
(weekly; daily for high-value estates) whose cadence does **not**
change during incidents — attributable anchoring leaks existence,
timing, and tempo, and a crisis-shaped spike in that rhythm is
itself a signal; forced milestone checkpoints at data freeze,
eval-set freeze, release-candidate sealing, and incident-archive
closure; immediate anchoring for burns, revocations, and
quarantines; proof artefacts preserved with the same rigour as the
envelopes; quarterly independent verification by a party other
than the operator. The residual leakage is real — calendars see
submission rhythm even when content is aggregated — and a lab that
can accept none of it should not publicly anchor; delayed
anchoring, however, destroys the very value §2.2 identifies,
because pre-break evidence cannot be backdated into existence
after the break.

## 7. Deployment and pilot design

**Custody staging.** Only Stage 1 exists, and the paper names it
as such. *Stage 1 (exists):* custodian processes separated on one
machine; `FileKeyStore` cleartext; PKCS#11 seam untested;
governance authority simulated; role separation (security holds
keyfile passphrases, release engineering operates the sealing
service, research is keyless) is *nominal, not enforceable* — one
host, one root, is the whole vault. It fixes the single-process failure the deep review identified as the root cause of both Criticals (asserted — not independently checkable from this paper and bundle), and its fail-closed behaviours are proven in the project's own executed demonstrations; it does not fix host compromise, which is total. *Stage 2 (does not exist):*
one custodian per machine and role, real independently held
governance keys, G6 wired into the production CLI, separated
Passport custody — with a concrete allocation (e.g. security 2
shares, release engineering 2, research leadership 1 of a 3-of-5)
so no single role reaches threshold. *Stage 3 (furthest):*
HSM-born, non-exportable shares and governance keys across
administrative domains, with crown-jewel artefacts re-sealed
under fresh HSM-born epochs rather than re-homed. Gates before
trusting each stage with irreplaceable artefacts include,
respectively: SoftHSM-then-hardware PKCS#11 evidence with a
no-fallback test; multi-machine custody demonstrated, not
designed; and the DD25-CC2 seal/burn deadlock *fixed*, not managed
(§9).

**Pilot shape.** A pilot is a *shadow* deployment, and the
programme's red team (§9) is the reason for the adjective: until
independent review has engaged, NIRVQ must not be the sole
custodian of any irreplaceable artefact. Concretely: 90 days;
test and *duplicate* archives only (a synthetic estate plus
second copies of real archives whose originals remain under
existing controls); success criteria verified by executed checks,
not attestations — seal/open/verify round-trips on every class in
§5 that fits the shipped cap, one governed re-wrap drill, one
burn drill including the F3 reconstruction-refusal check, one
anchoring cycle taken from checkpoint to upgraded proof. **Kill
criteria** include: any unexpected-success failure proof; any
requirement to place production keys or sole copies in the pilot;
loss of quorum in a drill; or discovery that a mapped class's
artefacts cannot be exported from incumbent systems without
plaintext staging areas the pilot cannot protect. Standard
post-quantum migration of the incumbent estate (hybrid ML-KEM
TLS, vendor KMS PQC where genuinely shipped) proceeds *first and
independently* — it is not displaced by, and does not wait for,
this pilot.

## 8. Executed demonstrations

All five proofs ran on 2026-12-08 against the
production-verification tree (which includes PR #14 as merged),
with real liboqs 0.16.0 KEMs, the VAULT profile, the threshold key
backend, and simulated custodians — the tree's own label, carried
unchanged. Full outputs are embedded in Appendix A; artefacts are
in the evidence bundle with a SHA-256 manifest.

**P-AI-1 — Seal / open / verify: PASS (8/8).** A fabricated
synthetic checkpoint archive (163,840 B tar: invented training-run
manifest + fixed-seed PRNG tensor containers) sealed to a
174,335 B envelope (payload + the constant 10,495 B overhead),
reopened byte-identically, and its Passport verified both
in-process (`VERIFIED-LOCAL`, labels UNANCHORED / LOCAL LOG) and
operator-absent from an exported bundle (`VERIFIED`). The verdicts
are local and unanchored and are reported at exactly that grade.

**P-AI-2 — Large-payload measurements: EXECUTED, with the
programme's most consequential negative result.** Overhead is
exactly 10,495 B at every scale from 1 KB to 1 GB, and re-wrap
does not grow it. But the shipped tree **refuses bodies above
16 MiB** (`MAX_BODY_BYTES`, `envelope.py:83–84`): 16 MiB exactly
works (seal 150 ms median); 16 MiB+1, 100 MB, and 1 GB are refused
before encryption (the 1 GB refusal returns in 0.092 ms). In a
separately labelled supplementary configuration with the cap
lifted in-process only, 100 MB seals in 1,389 ms median and 1 GB
seals/opens/re-wraps in ~10.6 s / 4.2 s / 11.3 s (n=1) — while successor verification at 1 GB did not complete on this 7.7 GiB machine: OOM-killed outright (exit 137) in one run, and in the memory-lean run raising a parse-wrapped `OpenFailed` whose underlying exception the error type deliberately hides, with diagnostics attributing the wall to copy multiplicity rather than any format defect (Annex P-AI-2 gives the run-by-run account). As-shipped medians at small scale
(1 KB: seal 17.0 ms, open 27.1 ms, re-wrap 46.5 ms) sit on a
loaded shared machine and are noisier than the sister papers'.

**P-AI-3 — Migration by re-wrap: PASS (15/15), epoch rotation
only.** With `open_envelope` monkeypatched to raise in both
modules that could call it, the core re-wrap ran with **zero**
invocations; the payload ciphertext hash is identical on both
sides; the Passport REWRAP entry binds predecessor to successor;
standalone verification passes; the migrated object opens
byte-identically. Disclosed in the annex: the wired service's
separate successor-*verification* step does decrypt the successor
transiently inside the service boundary — the zero-decryption
claim covers the re-wrap operation itself.

**P-AI-4 — Failure proofs: PASS, all refusals as required.**
Sub-threshold share sets (2-of-5, 1-of-5, 3-of-7) raise
`InsufficientShares`; byte flips at three envelope offsets raise
`ERR-OPEN-FAILED`; after the epoch burn, the predecessor refuses
to open and — the PR #14 behaviour, verified at service level, F1
level, and in the F1 record itself (`state=BURNED`,
shares and backup KEKs zeroed) — reconstruction, backup, and
refresh are refused while the epoch-2 successor is unaffected;
tampered Passport entries fail verification at V-1. Positive
controls all passed.

**P-AI-5 — Anchoring: CONFIRMED (Bitcoin block 979233).** This
paper's evidence root (manifest over the P-AI-1 artefacts;
manifest SHA-256 `ad3fbf11…ac8f0f`) was stamped with
OpenTimestamps on 2026-12-08; at first verification it decoded to
three `PendingAttestation`s (calendar-attested / Bitcoin-pending,
no block claimed). On upgrade later on 2026-12-08 the alice
calendar branch completed to a Bitcoin block-header attestation:
**the anchor is confirmed in Bitcoin block
[979233](https://mempool.space/block/979233)** (block time
2026-12-08 03:26:01 UTC), in anchoring transaction
[62bb86d8cc6c9a9ce0682a21c2777c49fefe933d6468be4d36430757f8bd94f8](https://mempool.space/tx/62bb86d8cc6c9a9ce0682a21c2777c49fefe933d6468be4d36430757f8bd94f8),
and the proof's computed merkle root matches the block's. The
catallaxy and finney branches remain pending in the upgraded
proof; one completed attestation is sufficient, and no more is
claimed. The sister programme's precedent proof was re-decoded in
this programme and attests its (different) manifest in Bitcoin
block 979115 — mechanism evidence only; this anchor's
confirmation is its own and does not rest on it.

## 9. Limitations and open problems

**What this paper does not claim.** It does not claim NIRVQ is
production-ready, independently reviewed, or fit today to be the
sole custodian of any irreplaceable artefact. It does not claim
protection for live systems, for artefacts in use, or against
insiders and endpoint compromise. It does not claim a CRQC arrival
date. It does not claim the combiner's survival property as
anything above a plausible conjecture. Where a mapped class
exceeds the shipped 16 MiB envelope cap, it does not claim the
mapping is executable today.

**The case against this paper** (the red team's, at full
strength; §9 carries it because the paper's credibility depends on
answering it, and where it cannot be answered, conceding):

1. *Model half-life.* For undifferentiated frontier weights,
   X ≈ 6–24 months and Mosca's inequality does not fire. **Conceded
   for weights as lead artefact** — the premise survives only by
   demoting weights and resting on datasets/PII, retention-bound
   logs, and provenance, whose horizons are long. (§2.1, §5.)
2. *Conventional primacy.* The binding constraint on lab security
   is insiders, phishing, misconfiguration, and supply chain — not
   cryptanalysis; no public loss is attributed to cryptanalysis.
   **Conceded.** NIRVQ is an archive-layer control that must be
   additive, displace nothing conventional, and degrade to the
   incumbent baseline — which is why the pilot in §7 is a shadow.
3. *The conjunction.* HNDL loss is a multi-term conjunction, and
   this paper quantifies no product of probabilities; for
   multi-GB weights specifically, capture is the hardest term and
   we have no weights-specific recording evidence. **Conceded as
   unquantified tail-risk framing**; the answerable part is that
   capture/retention are ordinary practice and public keys need
   no capture at all (§2.2).
4. *Pre-production custody.* An unreviewed system holding crown jewels would itself be the risk. **Conceded in full** —
   hence the shadow-pilot posture and kill criteria, and the
   recommendation that standard PQ migration (hybrid ML-KEM,
   shipped vendor PQC) proceed first and independently of NIRVQ.
5. *The AES concession.* A disciplined AES-256 archive with
   symmetric-only key handling has no HNDL emergency; for such an
   estate, additional machinery adds no confidentiality.
   **Conceded** — the paper's claim is about the estates that
   actually exist (asymmetrically wrapped, multiply copied,
   migration-needing, proof-needing), and about the lifecycle
   around the cipher, not the cipher.

**Cryptographic open problems.** The combiner's strongest claim
rests on an unendorsed assumption: confidentiality holding if at
least one of the three legs stays secret is a plausible
conjecture, not a proven result — the general AND-survival
property is gated *Specified*, not *Demonstrated*, and its hardest
case, the anchor alone after both KEM families fall (A-EXT), has
been endorsed by no independent reviewer. The anchor is a 32-byte
symmetric secret held per epoch set; a single copying event
against its custody exposes every envelope in the epoch, and a
silent copy of anchor material is undetectable by construction
(the ACSP limit: canary *use* triggers response; silent copying
does not). **The Feldman-VSS transcript exposure is a separate,
precisely scoped limitation:** Feldman commitments are only
discrete-log-hiding, so an adversary who has recorded a VSS
transcript *and* later obtains a CRQC can extract sub-threshold
share material from that transcript, voiding the threshold
guarantee *for that sharing* — in this system, the epoch-key
sharings, the anchor's backup path, and the G6 backup-KEK sharing.
It requires both a harvested transcript and a quantum computer;
it is not a classical break; it does not touch ML-KEM, HQC, or
the anchor directly; and it does not attach to Pedersen
commitments (perfectly hiding) or to plain Shamir sharing.
Retiring it — replacing the Feldman commitments, or treating every
recorded transcript as future share disclosure — is open work.
Two further components are placeholders or reference code: HQC is
the liboqs reference implementation, NIST-selected but not a FIPS
standard, parameters not final; and the beacon signs with
ML-DSA-87 as a stand-in for its specified BLS scheme (unavailable
in liboqs, unimplemented; verifier step V-11 not evaluated;
accept-vs-implement is an open project decision). No claim in this
paper that touches the HQC leg, the beacon, or a Feldman-shared
secret may be read at a strength above this section.

**System limitations as demonstrated.** Custody is single-machine
(processes, not machines or administrative domains). FileKeyStore
is cleartext; the PKCS#11 seam is untested. The Passport log is
local; its countersignatures are simulated; anchoring is periodic
and the post-checkpoint tail is covered only at the next anchor.
Governance authority is simulated/caller-asserted. Burn is
service-level revocation: material copied before a burn still
opens pre-burn envelopes in a fresh store (A09b) — burn cannot
recall leaked weights, and share destruction by custodians is
attested, never provable. The **DD25-CC2 seal/burn race can
deadlock** the service (observed on pristine main; the affected
test is deselected in the green suite run — 2,584 passed / 0
failed / 0 errors with that single deselection, *asserted — not
independently checkable* from this bundle) and remains open
follow-up work. Timing: no general timing-resistance claim —
early-exit classes (burned epoch, malformed envelope) are grossly
distinguishable. Availability is the operator's problem by design:
every failure direction is refusal. ABSOLUTE: depots undeployed,
entropy `os.urandom` not QRNG, cap covers declared value only.
Secret erasure is best-effort at the CPython level. Platform:
liboqs 0.16.0 pinned; the API has no per-caller identity model.

**Evidence limitations.** The demonstrations use simulated
custodians throughout; no AI artefact larger than 163,840 B was
sealed in the shipped configuration (the cap saw to that), and no
real lab artefact of any kind was touched. P-AI-5's anchor was
pending at first writing and has since confirmed in Bitcoin block
979233 (Appendix A, P-AI-5). The production-gates results quoted (Gate A 6/6, the
2,584-test suite) are programme results carried from the sister
papers' verification, labelled *asserted — not independently
checkable* wherever they appear.

## 10. Related work

Long-term archival security is an old field, and this paper's
debts are specific. Timestamp renewal and evidence records are
standardised in RFC 4998 (Evidence Record Syntax) and its LTANS
sibling RFC 4810; Haber–Stornetta timestamping, Certificate
Transparency (RFC 6962/9162), Sigstore's Rekor, Guardtime's KSI,
ETSI/eIDAS qualified preservation, and OpenTimestamps collectively
establish hash-anchored evidence as mature practice. Dual-KEM
combining descends from Giacon–Heuer–Poettering (PKC 2018) and
concrete combiners such as X-Wing; NIST's own rationale for
selecting HQC is diversification against ML-KEM — the two-family
pairing here is NIST's argument, not ours. Header-only re-wrap is
envelope-encryption practice (AWS KMS `ReEncrypt`, proxy
re-encryption back to 1998, RFC 4998 renewal). Vendor estates are
moving: AWS KMS offers ML-KEM and ML-DSA keys in FIPS 140-3 Level
3 HSMs (its hybrid PQ TLS is transit-only, by AWS's own wording);
Google Cloud KMS has ML-DSA/SLH-DSA generally available with
ML-KEM in Preview at software protection level only; Azure Key
Vault documents no PQC key types. AI-specific neighbours include
Sigstore model signing itself (§2.2) and vendor weight-vault
offerings whose claims this survey could verify only in part.
At least one general archival product already combines ERS,
composite PQ signatures, Bitcoin anchoring, a transparency log,
and threshold quorum — so no element of the combination, taken
singly, is claimed as new.

**The honest novelty paragraph (a ceiling, not a floor).** No
component of NIRVQ is novel as a primitive, and this paper claims
none. What this survey did not find, as of December 2026, is the
specific conjunction as one artefact-centred system: a two-family
post-quantum-only wrap of a random per-object key under a
threshold-held third leg; an owner-absent, governance-triggered,
header-only re-wrap lifecycle that migrates the artefact without
decrypting it; and a per-object, externally anchored record of
that wrap lineage from which a third party can replay a
deterministic "kept-migrated" verdict — applied to multi-decade
custody of AI artefacts. That is a claim about a survey, not a
proof of non-existence; and while the Passport's authenticity
rests on a single operator's keyed HMAC chain, "vendor-independent
verification" of *history honesty* (as opposed to history
integrity) is not yet true of the deployed construction, and this
paper does not pretend otherwise. Words this paper does not use
about itself: *first*, *quantum-proof*, *unbreakable*,
*novel combiner*.

## 11. Conclusion

The AI ecosystem's quantum problem is two problems wearing one
slogan. The confidentiality problem is real but unevenly
distributed: it barely touches frontier weights, whose value
decays faster than any plausible migration, and it sits squarely
on the records whose value does not decay — PII-bearing datasets,
retention-bound logs, and the small root credentials everything
else trusts. The provenance problem is the sharper one: the
signatures the ecosystem is now, rightly, attaching to its
artefacts will not survive the fall of their schemes *as
evidence*, except where their hashes were anchored beforehand in
structures that do not share the scheme's fate — and that
evidence, uniquely among defensive measures, cannot be created
late.

NIRVQ addresses both problems at archive scale and at prototype
honesty: a dual-KEM-plus-anchor envelope whose strongest claim is
a stated conjecture; migration that does not decrypt; a passport
that lets third parties check an artefact's kept-history; and a
proof programme that has already earned its keep once — the burn
defect its failure proofs found is fixed, merged, and re-proved,
and the measurements in this paper include the cap and the memory
wall that bound its own claims. The next steps are not more
claims. They are the independent review (package prepared, firm
not engaged), multi-machine and HSM-backed custody, a considered
answer to the 16 MiB cap, and a shadow pilot on duplicate archives
— in that order, and only in that order.

## References

1. Anthropic (2026). *Responsible Scaling Policy, Version 3.4* (effective 8 July 2026). Anthropic. https://www.anthropic.com/responsible-scaling-policy
2. Carlini, N., et al. (2021). Extracting training data from large language models. *Proceedings of the 30th USENIX Security Symposium*, 2633–2650.
3. Coalition for Content Provenance and Authenticity (2026). *Content Credentials: C2PA Technical Specification, Version 2.5.* C2PA. https://spec.c2pa.org/specifications/specifications/2.5/index.html
4. Cottier, B., et al. (2024–2025). The rising costs of training frontier AI models; Epoch AI model-cost estimates. Epoch AI. [Figures cited as estimates.]
5. European Union (2024). *Regulation (EU) 2024/1689 (Artificial Intelligence Act)*, Arts. 10, 12, 18, 19, 26. Official Journal.
6. European Union (2016). *Regulation (EU) 2016/679 (General Data Protection Regulation)*, Arts. 5, 17, 32, 83. Official Journal.
7. Giacon, F., Heuer, F., & Poettering, B. (2018). KEM combiners. *Public-Key Cryptography — PKC 2018*, LNCS 10769, 190–218.
8. GitGuardian (2026). *State of Secrets Sprawl 2026.* GitGuardian.
9. Gondrom, T., Brandner, R., & Pordesch, U. (2007). *Evidence Record Syntax (ERS).* RFC 4998, IETF. https://doi.org/10.17487/RFC4998
10. Google DeepMind (2026). *Frontier Safety Framework, Version 3.1* (17 April 2026). Google DeepMind. https://deepmind.google/frontier-safety/
11. Grover, L. K. (1996). A fast quantum mechanical algorithm for database search. *Proceedings of STOC '96*, 212–219. https://doi.org/10.1145/237814.237866
12. Laurie, B., Messdaghi, E., et al. *Certificate Transparency.* RFC 6962 (2013) / RFC 9162 (2021), IETF.
13. Morris, J. X., Kuleshov, V., Shmatikov, V., & Rush, A. M. (2023). Text embeddings reveal (almost) as much as text. *Proceedings of EMNLP 2023*, 12448–12460. https://arxiv.org/abs/2310.06816
14. Mosca, M. (2018). Cybersecurity in an era with quantum computers: Will we be ready? *IEEE Security & Privacy*, 16(5), 38–41. https://doi.org/10.1109/MSP.2018.3761723
15. Mosca, M., & Piani, M. (2026). *Quantum Threat Timeline Report 2025.* Global Risk Institute / evolutionQ Inc.
16. National Institute of Standards and Technology (2024). *Module-Lattice-Based Key-Encapsulation Mechanism Standard* (NIST FIPS 203). https://doi.org/10.6028/NIST.FIPS.203
17. National Institute of Standards and Technology (2024). *Module-Lattice-Based Digital Signature Standard* (NIST FIPS 204). https://doi.org/10.6028/NIST.FIPS.204
18. National Institute of Standards and Technology (2024). *Stateless Hash-Based Digital Signature Standard* (NIST FIPS 205). https://doi.org/10.6028/NIST.FIPS.205
19. National Institute of Standards and Technology (2025). NIST selects HQC as fifth algorithm for post-quantum encryption [News release, 11 March 2025].
20. Alagic, G., et al. (2025). *Status Report on the Fourth Round of the NIST Post-Quantum Cryptography Standardization Process* (NIST IR 8545). https://doi.org/10.6028/NIST.IR.8545
21. National Institute of Standards and Technology (2026). *Transition to Post-Quantum Cryptography Standards* (NIST IR 8547, final). 
22. National Security Agency (2022, FAQ v2.1 2024). *Commercial National Security Algorithm Suite 2.0* advisory and FAQ.
23. Nevo, S., et al. (2024). *Securing AI model weights: Preventing theft and misuse of frontier models.* RAND Corporation.
24. OpenAI (2025). *Preparedness Framework, Version 2* (15 April 2025). OpenAI.
25. Open Source Security Foundation (2025). *OpenSSF Model Signing (OMS) Specification, Version 1.0.* OpenSSF. https://github.com/ossf/model-signing-spec
26. Shor, P. W. (1997). Polynomial-time algorithms for prime factorization and discrete logarithms on a quantum computer. *SIAM Journal on Computing*, 26(5), 1484–1509.
27. Song, C., & Raghunathan, A. (2020). Information leakage in embedding models. *Proceedings of ACM CCS '20*, 377–390. https://doi.org/10.1145/3372297.3417270

*Internal sources (provenance only — not external bibliography):*
NIRVQ architecture annex and production-gates report (private
repository); NIRVQ Bitcoin and Ethereum papers and their evidence
bundles (public, nirvqHQ/nirvq-research).

## Appendix A — Proof Annex: Executed Evidence (P-AI-1 – P-AI-5)

This annex records five executed-evidence proofs for the NIRVQ
system, run on 2026-12-08 against the production-verification tree
(`nirvqHQ/nirvq-system`, private). Each entry states the claim, the
exact commands run, the environment, the key outputs quoted verbatim,
the SHA-256 of the artefacts shipped in the standalone evidence
bundle (`evidence/`, see `evidence/README.md`), and the result.

**Common environment (P-AI-1 – P-AI-4):** code tree
`~/workspace/nirvq-prod-verify/nirvq-system-main` (unmodified; this
tree includes the PR #14 burn-state fix as merged — its regression
file `tests/test_f1_burn_state_propagation.py` is present in-tree);
interpreter: the tree's `.venv/bin/python`, **Python 3.12.3**; KEM
backend reached only through the tree's own `RealKemBackend` path —
**real liboqs 0.16.0**, backend label quoted by the service itself:
`REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)`; service:
`WiredSealingService`, profile **VAULT**, key backend **threshold**
(F1 `EpochKeyService`, Pedersen DKG dual sharings, SIMULATED
CUSTODIANS — the tree's own label, carried through unchanged).
Machine (P-AI-2): AMD EPYC 9D25, 4 vCPUs visible, 7.7 GiB RAM,
Linux — a loaded shared machine; timings carry that caveat wherever
they are quoted.

**Safety basis (all proofs):** every payload is synthetic and
fabricated for this programme — fixed-seed PRNG bytes and invented
manifests. No real model weights, datasets, keys, or personal data
were used anywhere. All custodian keys are simulated demo keys from
the tree's demo construction.

---

### P-AI-1 — Seal / open / verify proof (synthetic model checkpoint)

**Result: PASS (8/8 steps, exit code 0, first run, no retries).**

**Claim.** A synthetic model-checkpoint archive sealed under the
wired sealing service (VAULT, threshold backend, real ML-KEM-768 +
HQC-192) opens back byte-identically, and its Passport
transparency-log chain verifies both in-process and operator-absent
from an exported bundle in a separate process.

**Payload.** An uncompressed tar of 163,840 B, fabricated by the
proof script: `manifest.json` (invented run name
`synthetic-run-track24-llama-ish-tiny`, invented hyperparameters and
token counts, self-labelled synthetic) plus 11 `tensors/*.bin`
containers (JSON header line + fixed-seed PRNG bytes, seed
20261208). Plaintext SHA-256:
`31354026394e7a8eb16396662f1f42a5f99fa355b9fa4bb3680f7f943a0958ae`.

**Exact commands run.**

```sh
cd ~/workspace/nirvq-prod-verify/nirvq-system-main
.venv/bin/python \
  ~/workspace/nirvq-ai-paper/track24/track24_checkpoint_seal_proof.py
# stdout/stderr captured to track24/output.log; EXIT_CODE: 0

# standalone bundle verification, run by the script as a subprocess:
.venv/bin/python -m nirvq.passport.verify_from_log \
  --log <bundle>/log.jsonl --keys <bundle>/keys.json \
  --envelope <bundle>/envelope-22da5aeb81086506.bin \
  --registry <bundle>/registry.json
# exit code 0, verdict VERIFIED
```

**Key outputs (quoted).** Object
`22da5aeb81086506ae0996c1ce1a6bd6d0311065232789ba9e50febd73478c36`,
label `model-checkpoint-track24`, chain `ai`, epoch 1, state LIVE;
envelope 174,335 B (payload 163,840 B + the constant 10,495 B VAULT
overhead), envelope SHA-256
`d7e799165d92a11ba7801837545668b1fdfb8dd5650670608384faa5f12f90a4`.
Opened output byte-identical (`equal=True`, matching SHA-256).
In-process Passport verdict `VERIFIED-LOCAL` with labels
`["UNANCHORED", "LOCAL LOG"]` and V-11 NOT-EVALUATED; standalone
bundle verdict `VERIFIED`, evidence grade
`LOCAL-LOG-SIMULATED-CUSTODIANS`, V-6/V-11 NOT-EVALUATED. Both
verdicts are LOCAL and UNANCHORED and are carried at exactly that
grade — this object was not itself anchored (see P-AI-5 for the
anchoring of this proof's evidence root).

#### Full raw output — P-AI-1 run log (`evidence/p1-seal/output.log`, SHA-256 `1fa497287c9ecde77c7fc17babfc5003affae9952c583da44b5eb42a7c35b654`)

```text
COMMAND: ~/workspace/nirvq-prod-verify/nirvq-system-main/.venv/bin/python ~/workspace/nirvq-ai-paper/track24/track24_checkpoint_seal_proof.py
CWD: /home/hatch/workspace/nirvq-prod-verify/nirvq-system-main
checkpoint archive members: ['manifest.json', 'tensors/embed_tokens_weight.bin', 'tensors/layers_0_attn_q_proj_weight.bin', 'tensors/layers_0_attn_k_proj_weight.bin', 'tensors/layers_0_attn_v_proj_weight.bin', 'tensors/layers_0_attn_o_proj_weight.bin', 'tensors/layers_0_mlp_up_proj_weight.bin', 'tensors/layers_0_mlp_down_proj_weight.bin', 'tensors/layers_1_attn_q_proj_weight.bin', 'tensors/layers_1_mlp_up_proj_weight.bin', 'tensors/final_norm_weight.bin', 'tensors/lm_head_weight.bin']
payload description: /home/hatch/workspace/nirvq-ai-paper/track24/payload_description.json
[PASS] 0-synthetic-checkpoint-shape — 12 tar members (11 tensor containers + manifest), 163840 B in 50-200 KB band
plaintext archive: /home/hatch/workspace/nirvq-ai-paper/track24/synthetic_checkpoint.tar (163840 B)
plaintext sha256: 31354026394e7a8eb16396662f1f42a5f99fa355b9fa4bb3680f7f943a0958ae
liboqs-python faulthandler is disabled
backend: REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)
key backend: F1-threshold (EpochKeyService: Pedersen DKG dual sharings, customer-gate tokens; SIMULATED CUSTODIANS)
store: /home/hatch/workspace/nirvq-ai-paper/track24/store/track24.db
passport log: /home/hatch/workspace/nirvq-ai-paper/track24/store/track24.log.jsonl
[PASS] 1-service-constructed-real-kem-threshold — backend_label='REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)'
[PASS] 2-create-threshold-epoch-1 — status=ACTIVE; detail=threshold DKG: vendor (7,4) + customer ((5,3)); anchor secret DKG-defined
[PASS] 3-beacon-heartbeat-accepted-may-seal — heartbeat accepted=True, may_seal=(True, OK)
sealed object metadata: {
  "object_id": "22da5aeb81086506ae0996c1ce1a6bd6d0311065232789ba9e50febd73478c36",
  "profile": "VAULT",
  "epoch_id": 1,
  "envelope_bytes": 174335,
  "body_digest": "602a996a2b795130b7fc980328a98cb4e551f464f5126f4e21d9bf4cf9453a07ab11c45677640d6e0f6d7dc487f47a16",
  "stub": "a222cbb0dbb5ad03fd6b7cdf4443620d421b6c1045decc649a6b52e46539acd2",
  "label": "model-checkpoint-track24",
  "chain": "ai",
  "status": "LIVE",
  "passport_version": "NIRVQ-PASSPORT-v0.1-LOCAL",
  "passport_head": "47f72fa8527265527a3d77fb8a400bdbb4e2f7a5ea26fba6270a56a750f507b39893c6f49f3f029538018e83e7634b7d",
  "anchoring": "UNANCHORED \u2014 LOCAL LOG only; threshold PQ signatures + external anchoring Absent (F2 not landed); beacon staleness gate Absent (F3)",
  "backend": "REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)",
  "key_backend": "F1-threshold (EpochKeyService: Pedersen DKG dual sharings, customer-gate tokens; SIMULATED CUSTODIANS)"
}
sealed envelope: /home/hatch/workspace/nirvq-ai-paper/track24/sealed_envelope.bin (174335 B)
envelope sha256: d7e799165d92a11ba7801837545668b1fdfb8dd5650670608384faa5f12f90a4
[PASS] 4-seal-checkpoint-vault-epoch-1 — object_id=22da5aeb81086506ae0996c1ce1a6bd6d0311065232789ba9e50febd73478c36, envelope_bytes=174335, body_digest=602a996a2b795130b7fc980328a98cb4…
[PASS] 5-open-byte-identical — opened 163840 B, plaintext 163840 B, equal=True, opened sha256=31354026394e7a8eb16396662f1f42a5f99fa355b9fa4bb3680f7f943a0958ae
verify_from_log verdict (in-process, F2 ThirdPartyVerifier):
{
  "object_id": "22da5aeb81086506ae0996c1ce1a6bd6d0311065232789ba9e50febd73478c36",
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
  "log": "/home/hatch/workspace/nirvq-ai-paper/track24/bundle/log.jsonl",
  "keys": "/home/hatch/workspace/nirvq-ai-paper/track24/bundle/keys.json",
  "registry": "/home/hatch/workspace/nirvq-ai-paper/track24/bundle/registry.json",
  "envelopes": {
    "22da5aeb81086506ae0996c1ce1a6bd6d0311065232789ba9e50febd73478c36": "/home/hatch/workspace/nirvq-ai-paper/track24/bundle/envelope-22da5aeb81086506.bin"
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
  "object_id": "22da5aeb81086506ae0996c1ce1a6bd6d0311065232789ba9e50febd73478c36",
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
TRACK24 RESULT: ALL STEPS PASS
EXIT_CODE: 0
```

---

### P-AI-2 — Large-payload measurements (this paper's signature measurement)

**Result: EXECUTED, with a measured as-shipped limit that bounds the
claim.** The VAULT envelope overhead is **exactly 10,495 B at every
scale tested, 1 KB through 1 GB**, and re-wrapped successors are
byte-identical in size (overhead does not grow across epochs). The
production tree **as shipped refuses payloads above 16 MiB**; the
100 MB and 1 GB figures below were measured in a separately labelled
supplementary configuration with the cap lifted in-process only (the
tree on disk was never modified).

**The as-shipped limit (measured, not assumed).** The core library
enforces `MAX_BODY_BYTES = 16 MiB` and `MAX_ENVELOPE_BYTES = 64 MiB`
(`src/nirvq/envelope.py:83–84`, change DD25-E1), the body cap checked
in `seal()` before any encryption work. Boundary probe, as shipped:

| Payload | Result |
|---:|---|
| 16,777,216 B (16 MiB exactly) | seals, opens, re-wraps normally |
| 16,777,217 B (16 MiB + 1) | `SealError: body exceeds core cap` |
| 104,857,600 B (100 MB) | `SealError: body exceeds core cap` |
| 1,073,741,824 B (1 GB) | `SealError: body exceeds core cap`, refusal in 0.092 ms |

**As-shipped latency (median of n, ms; loaded shared machine —
small-size medians are noisier than the sister papers' Track 33):**

| Payload | n | Seal | Open | Re-wrap |
|---:|---:|---:|---:|---:|
| 1 KB | 20 | 17.036 | 27.052 | 46.462 |
| 256 KB | 10 | 23.962 | 65.440 | 87.873 |
| 1 MB | 5 | 30.511 | 78.206 | 86.607 |
| 10 MB | 5 | 94.980 | 94.078 | 289.504 |
| 16 MiB | 3 | 150.164 | 94.730 | 186.159 |

**Supplementary, cap lifted in-process only (NOT the shipped
configuration):** 100 MB — seal 1,389 ms, open 409 ms, re-wrap
1,255 ms (medians, n=3), peak RSS 733 MiB. 1 GB — seal 10,599 ms,
open 4,224 ms, re-wrap 11,284 ms (n=1). **Measured memory wall:**
successor verification at 1 GB did not complete on this machine,
in two different ways across runs: in the standard harness the
process was OOM-killed (exit 137) during the re-wrap phase; in
the memory-lean probe the re-wrap completed and `verify_successor`
then raised a parse-wrapped `OpenFailed` whose underlying
exception the error type deliberately hides; and in a further
diagnostic run holding both envelopes it was OOM-killed outright
(exit 137). Diagnostics (runs 6–7, bundled) attribute the wall to
copy multiplicity (~5–6 GiB of live copies), not a format defect —
parse and open of the successor succeed once the predecessor is
dropped. Payloads
above 128 MiB are a repeated 1 MiB random block (CPython
`randbytes(1 GiB)` overflows; AES-GCM timing is content-independent,
so the timings stand). Method: `time.perf_counter_ns` around single
operations; warm-up discarded; payloads from
`random.Random(20261208).randbytes(size)`.

#### Full raw output — P-AI-2 run 1 log (1 KB – 10 MB + first cap refusal) (`evidence/p2-measurements/run1.log`, SHA-256 `2a327166e300695a9603f4584f2045db66b2cfd7f8aeaa016f6cee7beb26ce3d`)

```text
liboqs-python faulthandler is disabled
backend_label=REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)
liboqs_version=0.16.0
warmup done
=== size 1024 (size_samples 3, seal 20, open 20, rewrap 20) ===
payload generated, peak RSS so far 33 MiB
envelope 11519 B, overhead 10495 B
seal median 17.036 ms, peak RSS 33 MiB
open median 27.052 ms, peak RSS 33 MiB
rewrap median 46.462 ms, peak RSS 33 MiB
size 1024 complete
=== size 262144 (size_samples 3, seal 10, open 10, rewrap 10) ===
payload generated, peak RSS so far 34 MiB
envelope 272639 B, overhead 10495 B
seal median 23.962 ms, peak RSS 35 MiB
open median 65.440 ms, peak RSS 35 MiB
rewrap median 87.873 ms, peak RSS 35 MiB
size 262144 complete
=== size 1048576 (size_samples 3, seal 5, open 5, rewrap 5) ===
payload generated, peak RSS so far 36 MiB
envelope 1059071 B, overhead 10495 B
seal median 30.511 ms, peak RSS 39 MiB
open median 78.206 ms, peak RSS 39 MiB
rewrap median 86.607 ms, peak RSS 40 MiB
size 1048576 complete
=== size 10485760 (size_samples 2, seal 5, open 5, rewrap 5) ===
payload generated, peak RSS so far 55 MiB
envelope 10496255 B, overhead 10495 B
seal median 94.980 ms, peak RSS 84 MiB
open median 94.078 ms, peak RSS 84 MiB
rewrap median 289.504 ms, peak RSS 105 MiB
size 10485760 complete
=== size 104857600 (size_samples 2, seal 3, open 3, rewrap 3) ===
payload generated, peak RSS so far 260 MiB
Traceback (most recent call last):
  File "/home/hatch/workspace/nirvq-ai-paper/track25/benchmark.py", line 180, in <module>
    main()
  File "/home/hatch/workspace/nirvq-ai-paper/track25/benchmark.py", line 121, in main
    env = seal(ks, PROFILE, body, 1); env_sizes.append(len(env)); del env
          ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/src/nirvq/envelope.py", line 523, in seal
    raise SealError("body exceeds core cap")
nirvq.errors.SealError: body exceeds core cap
```
#### Full raw output — P-AI-2 run 2 log (boundary probe) (`evidence/p2-measurements/run2.log`, SHA-256 `8f9473eea209e714a88422b72671c6eee0aaab8d4e954923a83a1a89c05e1c6f`)

```text
liboqs-python faulthandler is disabled
backend_label=REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)
liboqs_version=0.16.0
warmup done
=== size 16777216 (size_samples 2, seal 3, open 3, rewrap 3) ===
payload generated, peak RSS so far 66 MiB
envelope 16787711 B, overhead 10495 B
seal median 150.164 ms, peak RSS 115 MiB
open median 94.730 ms, peak RSS 115 MiB
rewrap median 186.159 ms, peak RSS 147 MiB
size 16777216 complete
=== size 16777217 (size_samples 1, seal 1, open 1, rewrap 1) ===
payload generated, peak RSS so far 147 MiB
!!! SealError at size 16777217: body exceeds core cap
=== size 104857600 (size_samples 2, seal 3, open 3, rewrap 3) ===
payload generated, peak RSS so far 289 MiB
!!! SealError at size 104857600: body exceeds core cap
=== size 1073741824 (size_samples 1, seal 1, open 1, rewrap 1) ===
!!! OverflowError at size 1073741824: Python int too large to convert to C int
WROTE raw_results.json
```
#### Full raw output — P-AI-2 run 3 log (cap-lifted 100 MB) (`evidence/p2-measurements/run3_cap_lifted_100mb.log`, SHA-256 `4e3775f8cc93ee32d3eb1ff145f5d141bdfa674afb73f00a9e596715d23c56c8`)

```text
SUPPLEMENTARY: MAX_BODY_BYTES 16777216 -> 2147483648, MAX_ENVELOPE_BYTES 67108864 -> 4294967296 (in-process only)
liboqs-python faulthandler is disabled
backend_label=REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)
liboqs_version=0.16.0
warmup done
=== size 104857600 (size_samples 2, seal 3, open 3, rewrap 3) ===
payload generated, peak RSS so far 239 MiB
envelope 104868095 B, overhead 10495 B
seal median 1389.122 ms, peak RSS 533 MiB
open median 409.105 ms, peak RSS 533 MiB
rewrap median 1255.367 ms, peak RSS 733 MiB
size 104857600 complete
WROTE raw_results.json
annotated cap_lifted/raw_results.json
```
#### Full raw output — P-AI-2 run 5 log (1 GB re-wrap probe) (`evidence/p2-measurements/run5_rewrap_1gb_probe.log`, SHA-256 `f6ddd858001bcaf1993538efe21ebf8252f0a2e45d78fb015f702d1237f341d4`)

```text
liboqs-python faulthandler is disabled
payload built, peak RSS 1055 MiB
sealed in 18538.0 ms, envelope 1073752319 B, peak RSS 4128 MiB
payload dropped, peak RSS 4128 MiB
rewrapped in 11283.6 ms, peak RSS 4129 MiB
Traceback (most recent call last):
  File "/home/hatch/workspace/nirvq-ai-paper/track25/probe_rewrap_1gb.py", line 69, in <module>
    assert verify_successor(ks, pred, new, 2)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/src/nirvq/rewrap.py", line 334, in verify_successor
    body = open_envelope(key_service, new_env_bytes,
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/src/nirvq/envelope.py", line 793, in open_envelope
    env = parse_envelope(data)  # parse failure -> immediate OpenFailed
          ^^^^^^^^^^^^^^^^^^^^
  File "/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/src/nirvq/envelope.py", line 226, in parse_envelope
    raise OpenFailed(f"parse error: {type(e).__name__}") from None
nirvq.errors.OpenFailed: ERR-OPEN-FAILED
exit=1
```
#### Full measurement table (`evidence/p2-measurements/measurements_all.csv`, SHA-256 `2a07b1001c73090cf2d10ca1c4d7c23fb4d488e153a479d8b779c7133660292d`)

```csv
configuration,payload_bytes,status,envelope_bytes,overhead_bytes,seal_n,seal_median_ms,seal_min_ms,seal_max_ms,seal_mean_ms,open_n,open_median_ms,open_min_ms,open_max_ms,open_mean_ms,rewrap_n,rewrap_median_ms,rewrap_min_ms,rewrap_max_ms,rewrap_mean_ms,error
as-shipped,1024,complete,11519,10495,20,17.036,16.549,27.128,18.776,20,27.052,24.655,71.854,32.133,20,46.462,41.41,98.681,58.392,
as-shipped,262144,complete,272639,10495,10,23.962,18.381,96.72,43.133,10,65.44,26.534,87.75,57.862,10,87.873,43.135,217.554,95.14,
as-shipped,1048576,complete,1059071,10495,5,30.511,22.428,88.199,46.299,5,78.206,53.369,132.824,83.996,5,86.607,56.305,131.31,93.866,
as-shipped,10485760,complete,10496255,10495,5,94.98,69.769,365.454,156.494,5,94.078,84.469,131.198,98.388,5,289.504,164.393,486.214,288.792,
as-shipped,104857600,FAILED_SealError,,,,,,,,,,,,,,,,,,SealError: body exceeds core cap
as-shipped,16777216,complete,16787711,10495,3,150.164,123.681,172.915,148.92,3,94.73,85.013,112.912,97.552,3,186.159,180.012,199.666,188.612,
as-shipped,16777217,FAILED_SealError,,,,,,,,,,,,,,,,,,SealError: body exceeds core cap
as-shipped,1073741824,FAILED_SealError,,,,,,,,,,,,,,,,,,SealError: body exceeds core cap
cap-lifted-supplementary,104857600,complete,104868095,10495,3,1389.122,760.846,1691.266,1280.411,3,409.105,405.254,698.293,504.217,3,1255.367,898.008,1513.579,1222.318,
cap-lifted-supplementary,1073741824,seal_open_complete_rewrap_done_verify_memory_failed,1073752319,10495,1,10599.055,10599.055,10599.055,10599.055,1,4224.353,4224.353,4224.353,4224.353,,,,,,
```

---

### P-AI-3 — Migration (re-wrap) proof

**Result: PASS (15/15 checks, first run, exit code 0).**

**Claim, scoped exactly.** A sealed synthetic checkpoint manifest
(2,803 B, SHA-256
`77e3f8d375bd8ce3ca0c382702ecaba7425ae794516bde70e0096bf8b2edc75f`)
is re-wrapped from epoch 1 to epoch 2 with **zero payload
decryption in the re-wrap itself**, the payload ciphertext
byte-identical before and after, and the Passport recording the
REWRAP with a cryptographic predecessor→successor binding. The
demonstrated migration is **epoch/key rotation only**: the parsed
algorithm parameters are identical across the two epochs, and no
cross-suite primitive swap exists in-tree; none is claimed.

**Zero-decryption evidence.** `nirvq.envelope.open_envelope` was
monkeypatched to raise, in both `nirvq.envelope` and
`nirvq.rewrap`, with an invocation counter, while the core
`nirvq.rewrap.rewrap` ran: the log records `open_envelope
invocations during core re-wrap = 0` and the re-wrap succeeded.
**Disclosed scope note:** the separate successor-verification step
inside the wired service's `rewrap_object` does decrypt the
successor body transiently inside the service boundary (the tree's
own docstring says so); the zero-decryption claim covers the
re-wrap operation itself, not that verification step.

**Key outputs (quoted).** Payload `body_ciphertext` SHA-256
`877f9c61…79ee` on both sides; full envelopes differ. The Passport
REWRAP entry's `prev_hash` equals the SEAL entry's hash, its
`header_hash` is the predecessor's, and its first extra field is
the SHA-384 of the successor envelope. `verify_from_log` returned
VERIFIED-LOCAL with SUCCESSOR-BINDING PASS; the standalone bundle
verifier exited 0 with verdict `VERIFIED`; the migrated object
opens byte-identically under epoch 2.

#### Full raw output — P-AI-3 run log (`evidence/p3-migration/output.log`, SHA-256 `32eaca75836a7fb8d4c6b566ecb8251d5fb6f76700c9325f93de3fc5a633bdf3`)

```text
payload: /home/hatch/workspace/nirvq-ai-paper/track26/part1/synthetic_checkpoint.json (2803 B) sha256=77e3f8d375bd8ce3ca0c382702ecaba7425ae794516bde70e0096bf8b2edc75f
[PASS] 0-synthetic-checkpoint-payload-built — 2803 B, sha256=77e3f8d375bd8ce3ca0c382702ecaba7425ae794516bde70e0096bf8b2edc75f
liboqs-python faulthandler is disabled
backend: REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)
key backend: F1-threshold (EpochKeyService: Pedersen DKG dual sharings, customer-gate tokens; SIMULATED CUSTODIANS)
[PASS] 1-service-constructed-real-kem-threshold — backend_label='REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)'
[PASS] 2-create-threshold-epochs-1-and-2 — each epoch via its own F1 threshold DKG (vendor (7,4) + customer (5,3)); epoch-2 keys freshly generated
[PASS] 3-beacon-heartbeat-accepted-may-seal — heartbeat accepted=True, may_seal=(True, OK)
sealed object_id=35276adb0a13c050c1370517e565a2c3b66e0e1749faf9072e1f16a5fa9f4a6d envelope 13298 B sha256=e228257aa3cd1ee32a565e61f3a20191fbba0d0bad07832ef3addefef0c23df5
[PASS] 4-seal-checkpoint-vault-epoch-1 — object_id=35276adb0a13c050c1370517e565a2c3b66e0e1749faf9072e1f16a5fa9f4a6d, envelope_bytes=13298
[PASS] 5-control-open-before-migration-byte-identical — opened sha256=77e3f8d375bd8ce3ca0c382702ecaba7425ae794516bde70e0096bf8b2edc75f == payload sha256
monkeypatch: open_envelope invocations during core re-wrap = 0
core rewrap under patch: ok=True err='' stub_registered=[('35276adb0a13c050c1370517e565a2c3b66e0e1749faf9072e1f16a5fa9f4a6d', 2)]
[PASS] 6-core-rewrap-with-decryption-entry-point-disabled — nirvq.envelope.open_envelope monkeypatched to raise; core rewrap succeeded; patch invoked 0 times — zero payload decryption in the re-wrap itself
[PASS] 6b-core-rewrap-successor-payload-byte-identical — core successor body sha256=877f9c610d02e1a57ca889e02d86dba48d549ef979ecd0c2b56b064215a279ee; full envelope sha256=9cf6aebc4981e385fbd085620285916f71313f5337ef6c3a2e36e5e563f3c967 (differs from predecessor)
migrated: epoch_id=2 envelope-after 13298 B sha256=5736dcf536e149dd70f540172ea9aa46af3d9d661c3506f543a4cd44f39430db
[PASS] 7-wired-rewrap-object-to-epoch-2 — rewrap_object(oid, 2) -> epoch_id=2
body_ciphertext sha256 before=877f9c610d02e1a57ca889e02d86dba48d549ef979ecd0c2b56b064215a279ee
body_ciphertext sha256 after =877f9c610d02e1a57ca889e02d86dba48d549ef979ecd0c2b56b064215a279ee
[PASS] 8-payload-ciphertext-byte-identical-after-migration — body_ciphertext bytes + body_digest identical; full envelope differs
[PASS] 8b-scope-epoch-key-rotation-only-params-unchanged — parsed params (parameter-set IDs: ML-KEM-768 + HQC-192) identical across epochs — epoch/key rotation only, NO cross-suite primitive swap (none exists in-tree)
passport entry seq=0 event=seal epoch=1 entry_hash=923b54bbe826c503a814c969e860d5c422d2227aab4c82ccee8aaca35cba4a9c13f7a1b7c3c8bd6fcd19be572002cbd4 prev_hash=000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000 header_hash=c27df22dc819287493d19f79bd168d756f931730236c5ce903fc7f843ebf776ef0fcd3c6037151db9bc9250e647b0ac0 extra=[]
passport entry seq=1 event=rewrap epoch=2 entry_hash=8336dace1523d2ba650535b050cfb20ff5095f6362bd4fe7809c27c9c4296038c8fa3deb8e5642752200a750fe303159 prev_hash=923b54bbe826c503a814c969e860d5c422d2227aab4c82ccee8aaca35cba4a9c13f7a1b7c3c8bd6fcd19be572002cbd4 header_hash=c27df22dc819287493d19f79bd168d756f931730236c5ce903fc7f843ebf776ef0fcd3c6037151db9bc9250e647b0ac0 extra=['448e792c664276331443b72849dc5e19722b11da3008ca9351a6e57a2f4c08e4f6d254902d44bc668f04bc27725cbfed', '000000164e495256512d5245575241502d4154544553542d76310000000b637573746f6469616e2d3000000cede96cfa53cc91b542ae48fc92abbfba0619ec589f5d65ebe7bfc96dd7d7ca993395a091b52164145cbc272a3137faa5b516f7054127e1898e151df8c5340f02a7c408b3e652a6eb05df5aa3fa756fec9389af62eece11e4bc35d142aea02287dd678acbd8b4fa2657578147baac42860f68f797c8a25b435b2d798ff8fa022c33e0e31a9d312484dd21b31e94ef99d406a2bbc36c8328c399c0489dfffebb3e1e8b66f138fef95e40d6bf8ad1ce3c86af94e66974c426c0bd3fe03e8ff3694f2fdaad238b74f4dd4cf7ecbff43b3f06ef9781780ee160cb67ad92d16c20dd923a99fb27fc89c46310dd0959825d15525e38efc872a02885d9919b03cc2e36d8247a89ed1e6547dd48e10264dccf5d42d39c573ea53bfb3d1ebc14a4b71868c73da12609de01f3310cbadbc95bc2d88fb311a9374a4a4741bb5529ced819fc6d61a59b6872908efc276e9a10600d8ea9b9d45a66189a9818dcddbc17710007417bfda128a9eb32a91acd8b64d62c6c26e237ad4b1d6f60a2012a892b3654ca77ed8929ebd9f98ebdfaf9847ade3fd72589014e05b54dc5c6e149801c17e6f3b42919f2af8f49b430e84d16854624b5d3fb6f7c152b00317123e938221f20ba15d27bd92242f01857e9463a2d91ef8e67e92e7f68986538d6fb0e28d7e1a606b8dc69c52ffbc3df206b67edae81241558775756c7ce706097a80e6aae95c0e9f451fba6984e608b07bc375da64fca5c8ba115e4e3ac9a17f935a8c43791ee1a57711980111c394512b1d72b85c545cbaf3408fce23452f12bd16d4421368aec379f0077a79756d58336ae4036a4bfd4b010e29f272bb7a11b58fa548612f810878b4d51f014e1f7e053aa8a7ddf96385c5b14c58d23f79c382754a334987c9de86537af5c1ecbd4311646381f6a678078ede59beac1f733cb835b6a68be4c35c142beaad5c5f3a61036e975688e7f62d1e8129fd4da08496fede2642e093150d6c44018d4c71045bea79993b9b8dc8e126aa5b3ca95e758a64663208beb5beb19eb7dd96f2652757c48fda442aa8b3f1233d23aad727da00b894ddf5f628e75a14bfc3242800621cf021413829b9b6ae193a1ce5ed9b63344e73ebfb45ec0d513ba5528b2f7dabe3d0bd0f8cd18c150fc41ece85db26703b361275aab3783e52b8e349f6d459af88c534cffd80f839913bcc1e6125a6c0d1cc6eb907d8c439dcac1ab1ea89c9fb398ebbb2001dec78e6143d11ddaf302bd2ab23b1a6400a7f819f9a56f399dbf4fbccc0537ada87f3bd946eb44085eb12e63bf2e518a267b3e36804edca336971d864817a4a6dbcdeb0fea2c69cb8ad485305bbd98acc4dba33d65edf333e9bb331641e93fea05494a0df5b4febe1f2b2319b6416c95ccd69f0d98ae40d90a70cccd1a9e8d7e3fdb80b6f76df232af5d1e92fad13654f5bb081b6ba2e41286d7a681e0c4e40caa8acdd293c2c9d2a59d2c4ab3329757fea78f87f5764f2278c89d68425218ed4ce5f135cca347fcdc8ac8421497222ddd032156d603d88f66fb5f4a50deb0a4d3ef27d497115c25b6224939816e5564288217fec788d1e662cc998d171ac00ecb718a487ec88fd8f48ec02263e7aa765be7161de6a796fcf7bf9bfdba302449f448aab9a5cd8cddd7aa4bc03a521ff07157e4bc1f5c5cfd240877657a6ae95aec86e644747ec306ffd7e419b9149a1e06f2e0fdd2ae1c631da17e73c296d3b22d7b2e04bface60fc8f49e66c1b0f526413bef7dfeab1e915012c7963f93113b87f10997f5a9db6171f78e17ce793e1c312a3c89482404390d122631445f81b106461d5b17f265c76f77b3f9399a89be4dfbd0ffd1c977d6f9bbcf3ddff342010ce21337c70cbce0c8d88990b856925ed38365ee952bbe09ba58cb1521c316316daf34b718140a363168b24c21cf2d503fedd34355f4b8848d056526d4487d0a902f8f33f0e8a0658c71bfec3f8e5ba0c74e1419be78ff0a57ea9b5b0e11b46a4bdbcf2f9954bdb8bbcbd28d48f3bd030ad4928782430f6c5c48f5ca970e44778590349d341552dc6fdbda515aa7101f14d3e509b99f1911669894dd09e936299e4ec08f3215e8aeab360beae39c802ed475173f13a2ce6b98129926dcb46a077e7c47216347c5509f91005555c8b5aafe1508deabfd2565828ec5e71ab5199d1fdaf6bf1b21a8be23bb8a68185d9c24f7ce9f9c0e763032a9355d4776e2553dd438c2eb7f31ff9d00325fd7d3de9f4cb00adf63b90d57448aac1e11d01b3f17a7898033f4bf49cf73e706f0fdcf691fcb7a1c8b840ac7e3aeea21a0fba4ad235e5ac601f9344728533cfb2538882d63d1bae6d6f4da99a7a97db57cb5a3dc6ac35bb10491ff213ddbb683d81a81696d94f40e1c60a3856e5d326839d01514c5d45c89b9807a01239c20ef82c74fccbb75ac2dbf850f14a6ca583136866604046481acfc27fc8447341ed5930a91686318b8d648f7f2a81541a9ae2f85ff85004b1f7afdf51c1f5e511e3168390e7066c8399b890a1ea6468a478229e8913a1a42143980aea9413594c6838abc397d2fa444aa0c7a754b88da8951ded3cf99cc1be8decc41ee0f20a6ae2e267304ef1a0e700fb8bdec4632d16c39eed1c7918f80ea5b81476a3353f34eebd258a1acbc395c2b09c8263d8a35991aaf35bad5ceee7e87f237471a04529aa88e3224a4fab8cdf2b6b27e2f43da0020a3c916a700c04556867871b13a590aedc0cf2f65eccd30132e0d2f6757ba8c9e9850b65a6ee645a61af8d454718bf6a058659115273d0a53edd0464f09e2e452c0d69e88386d2d86934a92bc3107d0760e4db700e7480c2ce20ffec24edea7e73db1b330e13d3068020de1ea3c6362112757d59600d17f556a3ba2600f96a74735989d1c18b935cae333346012bf8b6c60fc251a6c9fb0d3ce334fefc5744153c37c206a799fd5534757bebee661b5599d55e3a6185ea600545699f1341e8dc1872e0f093cfb7ae13988267fe7dc568de92b0caf03006c5bc6cf6baef46039917b2e82754202b6e14ae91c4b36cd2e643da903da1d44484d79be0c487af2567028b63377e2e20e98ac83a19f9c6e7371bfec14f58305791ded4880cb34b3954caa1461f4fd584c3de5efc75e9ea5bb24175eaaf9f46bd6a0472c5d97146e1238845f7b1ca11ee55dfcc91cc61905960f52ab449be17b02490e60d26312ca1c97e813608fd6f3f465ecd0d57dd4d626065b3d91164addb42f67e098004d6072ef54fb911cdab235ff388f23207452023f9faa0ce4b753903e4162509c335ba041d4c10acc10f67b1dbce12d516c4778f36c1d28d55eee9e6eb2d69c302f287c5e91ad5565944f5145c347a39387f8126fde8f2cf615595414e1528c90a7aac8e604b23eb51cb12911892f37aceaffa3eb5a5547a568d14cf060c96f7daae50bc0e66c8ffa26bb2bd7187c81fc5aa918429e1b502789d8f7c9fec374bc31d7f67080b4247713f7c6e8a932bc0d7b25cb145481e1a497cdde147e614ccdd16b4d092a7ea36d661cd12273fdaecee4229d6d7b99f78e718a486afe0b8ffc84e5e2e3859228abc4cc37c36ca00febeba39d6e51c0717926283f335f2b74391058763eff50956412d3cf065945a3b1bb56c0de851a72a90ba82b77cd9733dbf041422ebe4c3a6b6e79e48eb2a47dee82fa1524c466c27c079d3888e3c75b8c3563500948b4285ce3bdf6622af80442030c4565886c91e0a5a0cbbc3c8eaa8d1fa2af1a35caff232fab2b092d87ca0484d4eb192033cf85b50426de1238ba9b74c24232011e2dc3319610c37a498fde85f7a584cd6c4f7fb419dd4636b1a16b0c75185115cb9a73ffa59a12c43148b18033390b0c72586b0d92df58a6bb421795d9014287d9ea2fcdddbb21e1ff56ab70a20e0a3e9b5d58cf7abcf74c542a2d755d3bb652b7a0b659b662c2515dcf3739ff6386d49c39976c041d70da9ee96f68cc457f9fa62c34810fe5d25a60bd2b0d6404fc359e7db6c76855dd82e7809e52bb925f9a995a164ae35065c7b5f7bf8b51b5a84bf498416b207409de53fdcf8fa5ecdc7cba66f9a5808420b98963d5ba8a9005f5dfd927d48104bb1f02135bf6d1914ddf7e6cad42d382510a60b17ceceb37073f061f0745141fa1b2cec1d157f7146957674b5d9c4d039897f1244709c3b16d8dde44c85adda99228244a3be612ab37e11b80f8dbf12131e43df25969e984dfcac6509de72ab888560bb8549b38cd32acce5a0de9235972c6a3a0df1cd8a8e81f6ba3d0c926014b27f53da83337650bc1ff0dbae0d1bfc6e6a01713f50760a4727d84a75732d1299abfe8ce27bb01a53f05193e66214c2e42a9fcd5c9d8ccf13f24ba31f6fc779e6076da8acc7bfde1fc3d998a17e2e4c644832fd70dd92b0df7cdbdc218b488bf6e7ea9c47a3f86d0dd3d065bccfe4e86ec328324b0c8886d4d118303efcf318a6c43e27bcb50a0eabf54a44efdc4d066190359021b7b668e427439b38d8dc62b901392b0ce1b242a9c9ad22d8a6da8ba8454f5614fdfb9ae62b09f6f0295702d1a46942f5f018813c02fab6ebb3c438166ff0a5f78eaff1134365bb8b90005484c909da1aee6ec0f86b000072e3d6c989fe3e4e8f0f1647d8f99a6eef5000000000000000000000000050b1518242b']
[PASS] 9-passport-rewrap-binds-predecessor-successor — rewrap prev_hash==seal entry_hash: True; rewrap header_hash==predecessor header_hash: True; extra[0]==SHA-384(successor envelope): True
verify_from_log: {"object_id": "35276adb0a13c050c1370517e565a2c3b66e0e1749faf9072e1f16a5fa9f4a6d", "verdict": "VERIFIED-LOCAL", "labels": ["UNANCHORED", "LOCAL LOG"], "steps": {"V-1": "PASS", "V-2": "PASS", "V-3": "PASS", "V-4": "PASS", "V-5": "PASS", "V-6": "PASS", "V-7": "PASS", "V-8": "PASS", "V-9": "PASS", "V-10": "PASS", "V-11": "NOT-EVALUATED", "V-12": "PASS", "V-13": "PASS", "V-14": "PASS", "V-15": "PASS", "SUCCESSOR-BINDING": "PASS", "LIVE-EPOCH-NOT-BURNED": "PASS"}, "failed_step": null, "failure": null, "note": "Phase 2 verification via F2 ThirdPartyVerifier (V-1\u2013V-15): log + public keys alone. Threshold PQ signatures are the F2 simulated 5-of-9 ML-DSA-65 multisignature; external anchoring Absent \u2014 the log is LOCAL (OP-07 OPEN). V-11 NOT-EVALUATED (no BLS evidence, F3). This is NOT a bare VERIFIED Passport verdict."}
[PASS] 10-verify-from-log-after-rewrap — verdict=VERIFIED-LOCAL, SUCCESSOR-BINDING=PASS
[PASS] 11-open-after-migration-byte-identical — opened sha256=77e3f8d375bd8ce3ca0c382702ecaba7425ae794516bde70e0096bf8b2edc75f == payload sha256
bundle: {"log": "/home/hatch/workspace/nirvq-ai-paper/track26/part1/bundle/log.jsonl", "keys": "/home/hatch/workspace/nirvq-ai-paper/track26/part1/bundle/keys.json", "registry": "/home/hatch/workspace/nirvq-ai-paper/track26/part1/bundle/registry.json", "envelopes": {"35276adb0a13c050c1370517e565a2c3b66e0e1749faf9072e1f16a5fa9f4a6d": "/home/hatch/workspace/nirvq-ai-paper/track26/part1/bundle/envelope-35276adb0a13c050.bin"}}
standalone verifier exit=0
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
  "object_id": "35276adb0a13c050c1370517e565a2c3b66e0e1749faf9072e1f16a5fa9f4a6d",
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

[PASS] 12-standalone-bundle-verify-verified — separate process, bundle files only: exit=0, verdict='VERIFIED'

15/15 steps PASS
TRACK26-P1 RESULT: ALL STEPS PASS
EXIT_CODE: 0
```

---

### P-AI-4 — Failure proofs

**Result: PASS — every negative case refused as required, every
positive control passed, first run, exit code 0.** Same payload as
P-AI-3 (2,803 B synthetic checkpoint manifest).

- **F1 — Insufficient quorum.** Reconstruction attempted with
  customer 2-of-5 and 1-of-5 and vendor 3-of-7 share sets each
  raised `InsufficientShares: N share(s) presented, threshold is T`
  (verbatim in the log). The at-quorum control succeeded.
- **F2 — Tampered envelope.** Single-byte flips at offsets 10,
  6,649 and 13,297 each raised `OpenFailed: ERR-OPEN-FAILED`. The
  untampered control opens.
- **F3 — Post-burn refusal, including the PR #14 behaviour.** After
  the epoch-1 burn was declared (`BURNED`), opening the predecessor
  envelope raised `ERR-OPEN-FAILED`, and post-burn reconstruction
  of the burned epoch's material was refused at three levels,
  verbatim: service level — `SealError: epoch 1 is BURNED;
  reconstruction refused`; F1 level — `EpochLifecycleError: epoch
  1 is BURNED; reconstruction refused`; and the F1 record itself —
  `state=BURNED, shares_zeroed=True, backup_keks_zeroed=True`.
  Backup and refresh were likewise refused and restore returned
  `"quarantined"`. The epoch-2 successor was unaffected. This is
  the direct reversal of the pre-fix behaviour the Bitcoin paper's
  Track 32 found (post-burn reconstruction succeeding); the fix
  (PR #14) is merged in the tree these proofs ran against.
- **F4 — Tampered Passport.** A tampered log entry and a tampered
  checkpoint `merkle_root` each made the standalone verifier exit
  2 with verdict `FAILED`, caught at V-1 (`log_hash mismatch`).
  The untampered control bundle verified.

The A09b scope limit (material copied *before* a burn still opens
pre-burn envelopes in a fresh store) was not re-run in this
programme and is not contradicted by anything here; it is carried
in §9 as a disclosed limit, unchanged.

#### Full raw output — P-AI-4 run log (`evidence/p4-failures/output.log`, SHA-256 `aaee4ac3f8908b8f3ab90c277dcfafce900f26fb5fe3cb5e8411b820ed7caaa2`)

```text
payload sha256: 77e3f8d375bd8ce3ca0c382702ecaba7425ae794516bde70e0096bf8b2edc75f (2803 B)
liboqs-python faulthandler is disabled
backend: REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)
key backend: F1-threshold (EpochKeyService: Pedersen DKG dual sharings, customer-gate tokens; SIMULATED CUSTODIANS)
epoch1 status=ACTIVE; epoch2 status=ACTIVE
heartbeat accepted=True may_seal=(True,OK)
sealed object_id=32d15fc32b9c66eb12f06fb59529231c3b075a5549332f6e09b4d2dc16eeb177 envelope 13298 B sha256=804ca6beee6061b6af6b4f58e2b5c39a91fc6d6070190ed5bcbda386dfc81b9b
CONTROL open_object before attacks: ok=True equal=True
[CONTROL] PASS-FAILED-AS-REQUIRED :: positive-control-open-before-attacks :: ok=True
F1 control customer [0,1,2] (t=3): ok=True value_type=int
[F1] PASS-FAILED-AS-REQUIRED :: control-quorum-customer-3-of-5 :: ok=True
F1 customer [0,1] (2 < t=3): ok=False error=InsufficientShares: 2 share(s) presented, threshold is 3
[F1] PASS-FAILED-AS-REQUIRED :: customer-2-of-5-below-threshold-3-InsufficientShares :: InsufficientShares: 2 share(s) presented, threshold is 3
F1 customer [0] (1 < t=3): ok=False error=InsufficientShares: 1 share(s) presented, threshold is 3
[F1] PASS-FAILED-AS-REQUIRED :: customer-1-of-5-below-threshold-3-InsufficientShares :: InsufficientShares: 1 share(s) presented, threshold is 3
F1 vendor [0,1,2] (3 < t=4, valid token): ok=False error=InsufficientShares: 3 share(s) presented, threshold is 4
[F1] PASS-FAILED-AS-REQUIRED :: vendor-3-of-7-below-threshold-4-InsufficientShares :: InsufficientShares: 3 share(s) presented, threshold is 4
F2 tampered header-offset-10: pos=10 orig=0x56 new=0xa9 sha256=bed934e2362fe76d714b173f55badf2fd5e6ec38d2899c0280796134af4f2084
F2 open tampered header-offset-10: ok=False error=OpenFailed: ERR-OPEN-FAILED
[F2] PASS-FAILED-AS-REQUIRED :: tamper-header-offset-10-ERR-OPEN-FAILED :: OpenFailed: ERR-OPEN-FAILED
F2 tampered middle: pos=6649 orig=0x5f new=0xa0 sha256=68b1e2dc8a75b49384bb18e9d1ed6fbdf5054a627a92a4df5e1a424df2131518
F2 open tampered middle: ok=False error=OpenFailed: ERR-OPEN-FAILED
[F2] PASS-FAILED-AS-REQUIRED :: tamper-middle-ERR-OPEN-FAILED :: OpenFailed: ERR-OPEN-FAILED
F2 tampered last-byte: pos=13297 orig=0xfe new=0x01 sha256=d34437bb644ac2ecd88b3b7e607d295afb9febe2fd415074059eed6a7ce81e53
F2 open tampered last-byte: ok=False error=OpenFailed: ERR-OPEN-FAILED
[F2] PASS-FAILED-AS-REQUIRED :: tamper-last-byte-ERR-OPEN-FAILED :: OpenFailed: ERR-OPEN-FAILED
F2 control open_object after tampers: ok=True equal=True
[F2] PASS-FAILED-AS-REQUIRED :: control-untampered-opens :: ok=True
bundle: {"log": "/home/hatch/workspace/nirvq-ai-paper/track26/part2/bundle/log.jsonl", "keys": "/home/hatch/workspace/nirvq-ai-paper/track26/part2/bundle/keys.json", "registry": "/home/hatch/workspace/nirvq-ai-paper/track26/part2/bundle/registry.json", "envelopes": {"32d15fc32b9c66eb12f06fb59529231c3b075a5549332f6e09b4d2dc16eeb177": "/home/hatch/workspace/nirvq-ai-paper/track26/part2/bundle/envelope-32d15fc32b9c66eb.bin"}}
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
  "object_id": "32d15fc32b9c66eb12f06fb59529231c3b075a5549332f6e09b4d2dc16eeb177",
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
F4a tampered seal-entry header_hash: b7b55a188f8b8fa68672c5e18e28e0211ccd43d14458e932620601cd02d8303eb62f8f4da76bb3693f3b631976095995 -> 07b55a188f8b8fa68672c5e18e28e0211ccd43d14458e932620601cd02d8303eb62f8f4da76bb3693f3b631976095995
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
F4b tampered merkle_root: da6975f493e59b0ba1434313b1f06dcf168334e44260bb7ec0ca4e921cdfced9d79f4584b42b8e6ccf2a9a3b65db77e2 -> 0a6975f493e59b0ba1434313b1f06dcf168334e44260bb7ec0ca4e921cdfced9d79f4584b42b8e6ccf2a9a3b65db77e2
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
F3 pre-burn control reconstruct epoch-1: ok=True
[F3] PASS-FAILED-AS-REQUIRED :: pre-burn-control-reconstruction-works :: ok=True
F3 rewrap to epoch 2: epoch_id=2
F3 burn_epoch(1) audit: declared=BURNED vendor={'epoch': 1, 'old_epoch_open_failures': 1, 'old_epoch_population': 1, 'new_epoch_open_successes': 1, 'new_epoch_population': 1, 'burned': True, 'backup_restores_refused': 1, 'unaccounted_shares': 0, 'declared': 'BURNED'}
F3 epoch1 db status after burn: {'epoch_id': 1, 'anchor_commitment': '625ca1f468550479bc1ee6173347cc7bdd2724a68d1153fe548ebb635b9ee75e7991181cf2b371693a1d917461b72f24', 'status': 'BURNED', 'created_at': '2026-12-08T02:52:22+00:00'}
[F3] PASS-FAILED-AS-REQUIRED :: burn-epoch-1-declared-BURNED :: declared=BURNED
F3 post-burn open_envelope_bytes(predecessor): ok=False error=OpenFailed: ERR-OPEN-FAILED
[F3] PASS-FAILED-AS-REQUIRED :: post-burn-open-predecessor-ERR-OPEN-FAILED :: OpenFailed: ERR-OPEN-FAILED
F3 post-burn reconstruct_epoch_secret (service level): ok=False error=SealError: epoch 1 is BURNED; reconstruction refused
[F3-PR14] PASS-FAILED-AS-REQUIRED :: post-burn-service-reconstruction-refused-BURNED :: SealError: epoch 1 is BURNED; reconstruction refused
F3 post-burn epoch_keys.reconstruct (F1 level): ok=False error=EpochLifecycleError: epoch 1 is BURNED; reconstruction refused
[F3-PR14] PASS-FAILED-AS-REQUIRED :: post-burn-F1-reconstruction-refused-EpochLifecycleError :: EpochLifecycleError: epoch 1 is BURNED; reconstruction refused
F3 F1 record: state=BURNED shares_zeroed=True backup_keks_zeroed=True
[F3-PR14] PASS-FAILED-AS-REQUIRED :: F1-record-BURNED-shares-and-KEKs-zeroed :: state=BURNED shares_zeroed=True keks_zeroed=True
F3 post-burn backup_epoch: ok=False error=EpochLifecycleError: epoch 1 is BURNED; backup_epoch refused
[F3-PR14] PASS-FAILED-AS-REQUIRED :: post-burn-backup-refused :: EpochLifecycleError: epoch 1 is BURNED; backup_epoch refused
F3 post-burn refresh: ok=False error=EpochLifecycleError: epoch 1 is BURNED; refresh refused
[F3-PR14] PASS-FAILED-AS-REQUIRED :: post-burn-refresh-refused :: EpochLifecycleError: epoch 1 is BURNED; refresh refused
F3 post-burn restore_epoch: result=quarantined
[F3-PR14] PASS-FAILED-AS-REQUIRED :: post-burn-restore-quarantined :: result='quarantined'
F3 successor open_object (epoch 2): ok=True equal=True
[F3] PASS-FAILED-AS-REQUIRED :: successor-epoch-2-still-opens :: ok=True
F3 epoch-2 reconstruction still works: ok=True
[F3] PASS-FAILED-AS-REQUIRED :: epoch-2-reconstruction-unaffected :: ok=True

=== TRACK26 PART2 SUMMARY ===
CONTROL :: positive-control-open-before-attacks :: PASS :: ok=True
F1 :: control-quorum-customer-3-of-5 :: PASS :: ok=True
F1 :: customer-2-of-5-below-threshold-3-InsufficientShares :: PASS :: InsufficientShares: 2 share(s) presented, threshold is 3
F1 :: customer-1-of-5-below-threshold-3-InsufficientShares :: PASS :: InsufficientShares: 1 share(s) presented, threshold is 3
F1 :: vendor-3-of-7-below-threshold-4-InsufficientShares :: PASS :: InsufficientShares: 3 share(s) presented, threshold is 4
F2 :: tamper-header-offset-10-ERR-OPEN-FAILED :: PASS :: OpenFailed: ERR-OPEN-FAILED
F2 :: tamper-middle-ERR-OPEN-FAILED :: PASS :: OpenFailed: ERR-OPEN-FAILED
F2 :: tamper-last-byte-ERR-OPEN-FAILED :: PASS :: OpenFailed: ERR-OPEN-FAILED
F2 :: control-untampered-opens :: PASS :: ok=True
F4 :: control-bundle-verifies :: PASS :: exit=0 verdict='VERIFIED'
F4 :: tampered-passport-log-entry-rejected :: PASS :: exit=2 verdict='FAILED' failed_step='V-1' reason='log integrity failed: log_hash mismatch at index 0'
F4 :: tampered-checkpoint-merkle-root-rejected :: PASS :: exit=2 verdict='FAILED' failed_step='V-1' reason='log integrity failed: log_hash mismatch at index 1'
F3 :: pre-burn-control-reconstruction-works :: PASS :: ok=True
F3 :: burn-epoch-1-declared-BURNED :: PASS :: declared=BURNED
F3 :: post-burn-open-predecessor-ERR-OPEN-FAILED :: PASS :: OpenFailed: ERR-OPEN-FAILED
F3 :: successor-epoch-2-still-opens :: PASS :: ok=True
F3 :: epoch-2-reconstruction-unaffected :: PASS :: ok=True
F3-PR14 :: post-burn-service-reconstruction-refused-BURNED :: PASS :: SealError: epoch 1 is BURNED; reconstruction refused
F3-PR14 :: post-burn-F1-reconstruction-refused-EpochLifecycleError :: PASS :: EpochLifecycleError: epoch 1 is BURNED; reconstruction refused
F3-PR14 :: F1-record-BURNED-shares-and-KEKs-zeroed :: PASS :: state=BURNED shares_zeroed=True keks_zeroed=True
F3-PR14 :: post-burn-backup-refused :: PASS :: EpochLifecycleError: epoch 1 is BURNED; backup_epoch refused
F3-PR14 :: post-burn-refresh-refused :: PASS :: EpochLifecycleError: epoch 1 is BURNED; refresh refused
F3-PR14 :: post-burn-restore-quarantined :: PASS :: result='quarantined'
TRACK26-P2 RESULT: ALL FAILURE CASES BEHAVED AS REQUIRED
EXIT_CODE: 0
```

---

### P-AI-5 — Bitcoin anchor proof (OpenTimestamps)

**Result: CONFIRMED — Bitcoin block 979233.** Stamped 2026-12-08;
state at submission was CALENDAR-ATTESTED / BITCOIN-PENDING, and
the run log below records that earlier state. On upgrade later on
2026-12-08 the alice calendar branch completed to a Bitcoin
block-header attestation at height 979233; no other height may be
quoted for this anchor.

**What was stamped.** A manifest over exactly 10 files — the
P-AI-1 proof artefacts (Passport bundle and store logs, sealed and
bundle envelopes, keys, registry, the synthetic checkpoint tar and
its payload description) plus this track's programme manifest —
assembled and cross-checked against the P-AI-1 Passport checkpoint
(object `22da5aeb…`, Merkle root SHA-384 `47f72fa8…e7634b7d`, five
valid signers). Evidence root:
`18c5ecb441041d64416407650193cc977ca86326bd03c64661ddcb9743807729`.
Manifest SHA-256 (the hash the OpenTimestamps proof commits):
`ad3fbf11d44cb5230707823bf282878a1055d8ff039d9c30dd69d23a28ac8f0f`.

**Commands and outcome.** `ots stamp` (OpenTimestamps client
v0.8.0, from the tree's venv) at 2026-12-08T02:52:44Z submitted the
manifest hash to the public calendars; exit 0. The resulting
`.ots` (564 B, SHA-256
`40127bf3c05f1e0ba55d442abf8258d5c71edd0db60ef00c96b1de317e20825c`)
decodes under `ots info` to three `PendingAttestation`s (alice,
catallaxy, finney). `ots upgrade` reported, verbatim, each calendar
*"Pending confirmation in Bitcoin blockchain"* and *"Failed!
Timestamp not complete"* (exit 1) — the expected state hours after
submission. `ots verify` printed the pending line for the first
calendar and then aborted on a calendar `RemoteDisconnected`; the
full traceback is in the bundled log and is disclosed, not hidden.

**State after the 2026-12-08 upgrade (the bundled proof).** The
alice branch carries a `BitcoinBlockHeaderAttestation` at height
**979233** — block [979233](https://mempool.space/block/979233),
block time 2026-12-08 03:26:01 UTC, block merkle root
`7d5af457eb9a457b2997adfbde25c8bf637106f8def8a9479b6805198db5a4c2`
(matching the block's published merkle root), anchoring
transaction
[62bb86d8cc6c9a9ce0682a21c2777c49fefe933d6468be4d36430757f8bd94f8](https://mempool.space/tx/62bb86d8cc6c9a9ce0682a21c2777c49fefe933d6468be4d36430757f8bd94f8).
The catallaxy and finney branches remain `PendingAttestation`;
one completed attestation is sufficient. The bundled `.ots` is
now the upgraded proof: 1,567 B, SHA-256
`8e93f061fc90a8ad38763cd8c98d31ea5a8ae9daad3bd3f9e3e83ffa4cecb665`.
The original pending proof was 564 B, SHA-256
`40127bf3c05f1e0ba55d442abf8258d5c71edd0db60ef00c96b1de317e20825c`.

**Reader's verification.** The calendars aggregated the submission
into Bitcoin block 979233, and the bundled proof has already been
upgraded; a reader verifies it with:

```sh
cd evidence/p5-anchor
ots upgrade ANCHOR-MANIFEST.json.ots
ots verify -f ANCHOR-MANIFEST.json ANCHOR-MANIFEST.json.ots
# success prints "Success! Bitcoin block <height> attests existence
# as of <unix time>" — that height is this anchor's confirmation
sha256sum ANCHOR-MANIFEST.json
# must equal ad3fbf11d44cb5230707823bf282878a1055d8ff039d9c30dd69d23a28ac8f0f
```

The correct label is now **Bitcoin-confirmed (block 979233)**;
before the upgrade it was calendar-attested / Bitcoin-pending, and
the run log below records that earlier state. The confirmation can
also be inspected directly on a public block explorer: block
[979233](https://mempool.space/block/979233), anchoring transaction
[62bb86d8cc6c9a9ce0682a21c2777c49fefe933d6468be4d36430757f8bd94f8](https://mempool.space/tx/62bb86d8cc6c9a9ce0682a21c2777c49fefe933d6468be4d36430757f8bd94f8).

**Precedent, re-verified in this programme.** `ots info` on the
sister programme's `PRECEDENT-979115-ANCHOR-MANIFEST.json.ots`
(exit 0) decodes, verbatim: `verify
BitcoinBlockHeaderAttestation(979115)`; Bitcoin block Merkle root
`ae82b2693663868fd8efc1a9522c56a6db1a4dfe451a1ea4d111f6eb8a54909d`;
transaction id
`836a1d7ce8373e80a533f22902110f0e1a106e7f15687cfe47b5f7af0ce47df5`.
That proof attests a *different* (earlier) manifest; it is cited
only as evidence that the mechanism completes end-to-end, never as
this paper's anchor. (`ots verify` on the precedent could not
complete locally — no Bitcoin node is configured on this machine;
the attestation above is decoded from the `.ots` file itself by
`ots info`, which any reader with the bundled file can repeat.)

#### Post-upgrade record — `p5-anchor/upgrade-verify.log` (SHA-256 `4b9aeec0d2d069716fcafa923457475282a131860620ae1fb5b311b868a18972`)

The upgrade and verification recorded above, in full:

```text
=== P-AI-5 UPGRADE AND VERIFICATION — 2026-12-08 (post-submission) ===

Original submission: 2026-12-08T02:52:44Z (see output.log).
Original pending proof: 564 B, SHA-256 40127bf3c05f1e0ba55d442abf8258d5c71edd0db60ef00c96b1de317e20825c, 3 PendingAttestations, no Bitcoin attestation.

--- ots upgrade ---
Success! Timestamp complete
(The upgrade completed the alice calendar branch to a Bitcoin block-header attestation at height 979233. The catallaxy and finney branches remain PendingAttestation in the upgraded proof; one Bitcoin attestation is sufficient. A repeat `ots upgrade` run against the bundled proof on 2026-12-08 exited 0 with the line above and left the file byte-identical.)

--- ots verify -f ANCHOR-MANIFEST.json ANCHOR-MANIFEST.json.ots ---
Could not connect to Bitcoin node: Cookie file unusable ([Errno 2] No such file or directory: '/home/hatch/.bitcoin/.cookie') and rpcpassword not specified in the configuration file: '/home/hatch/.bitcoin/bitcoin.conf'
(exit 1 — no Bitcoin node is configured on this machine, the same limitation the annex discloses for the precedent proof. Verification therefore rests on the `ots info` decode below plus the independent explorer cross-check, both repeatable by any reader with the bundled file.)

--- sha256sum (after upgrade) ---
ad3fbf11d44cb5230707823bf282878a1055d8ff039d9c30dd69d23a28ac8f0f  ANCHOR-MANIFEST.json
8e93f061fc90a8ad38763cd8c98d31ea5a8ae9daad3bd3f9e3e83ffa4cecb665  ANCHOR-MANIFEST.json.ots

--- ots info ANCHOR-MANIFEST.json.ots (full decode, upgraded proof) ---
File sha256 hash: ad3fbf11d44cb5230707823bf282878a1055d8ff039d9c30dd69d23a28ac8f0f
Timestamp:
append 2956bbb1ee2eed631b01e842864e2dab
sha256
 -> append 7b949f1cda67e5ea
    sha256
    append fa9bdda403d52d87ac72f32fedf5c5ba
    sha256
    append 7f95c866d04803a2a308923aae6bc31a97c83cdff78c11903f8bfdb2c619f058
    sha256
    prepend 7eea9b1ab242c60c5266f086bdbffb3da963824638c821a6732287b767e7cd33
    sha256
    prepend 6b177100
    append b70a29b00f43581c
    verify PendingAttestation('https://alice.btc.calendar.opentimestamps.org')
    sha256
    append b5ba7a380cdc0fab0e354c2253e3b5cb2d39fce66077f87f66ce13f02baada12
    sha256
    prepend 6f5fc8b6693069a3dc64e4f93e81a7bcc8c2077c55515f6e63b5b132d02dfa53
    sha256
    append bb6d233ad4fcfab132abe43f3b4b3920c336dd01d6e5bfe5220ce70104f5b67a
    sha256
    append b946c1edf926f00cb88a0b2dad28d5175d7603e1940c061045eeae8823ae3d7a
    sha256
    prepend 156c7cebc66f660ac7c9bd3625952a0658716d7f486a8ade5926e67e37cc3ec8
    sha256
    prepend 0962e3995873741191f42fcbaef179e8ce84e7730f70756d5c5651520929db14
    sha256
    prepend ad155ef2273d7f4a2e4a66c0a32648a642aad10ce6e302eb03e87ef573c83e60
    sha256
    append daa58a5a2c70da721edd4349ae496d81d524f1aa150ba00aad8dfae004b5301e
    sha256
    append 80a1e1fb0cad47c07a31ead8c4683cc605a0965fead6aa608b6ed71f4c269201
    sha256
    append 3b1ad6ec760e723e30125d3700528aef0b1953aef16f2c3913a8be4c83aa8501
    sha256
    prepend 7dc200f116c63f1a50e9622b6fcf7065de5776cbd67278a85dac074861e1d4f1
    sha256
    prepend 0100000001d367771c318f0e6de81b34e751e5196e9cc5dae3c42d3c7612099bbea51373310000000000feffffff0295430000000000001600145abe8daf7b1caa8afdf4fde54c653f4cd68156b80000000000000000226a20
    append 1ff10e00
    # Transaction id 62bb86d8cc6c9a9ce0682a21c2777c49fefe933d6468be4d36430757f8bd94f8
    sha256
    sha256
    append 9066b632e6eac4a76b5e0be3429d0e104e5efc97d56860ed513976f1787d2e3c
    sha256
    sha256
    append 2bd15dfa632f93eade2847fec0c915ebe1536209b043796bca63cfc91421dfe0
    sha256
    sha256
    prepend c04a733fd8816cf53bfee52593532515bf0878ac8f36951cea4cb0f970940a0e
    sha256
    sha256
    prepend bf57b6f1bbd1c69a530ffa82a748f5723a0cbc1764d0decf1c28daff66f38834
    sha256
    sha256
    prepend 712b0b21c5535634606901f6551bcefd8e4750fac9ad1e3cefc54ec3ed5c48e2
    sha256
    sha256
    prepend 5810ac0ab80b524488fa7a5733f23f8aec4bb0b289f4bb5d701a23883a034d53
    sha256
    sha256
    append 2af3b584fbab39f62cfcd1d7e668163b218bbe58211c3f6f17a30fe4f370f156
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
 -> append c7ea12f1ccf8160792bf4bf4c6fc9986
    sha256
    prepend 6781dd28ac5d86c0dd644b394dd2db8bdd956cbd6ff697056c46a36c739be618
    sha256
    prepend 6b1770ff
    append 3cfdcaceb00505f9
    verify PendingAttestation('https://btc.calendar.catallaxy.com')
 -> append ebb8d489e30c8cbe2ed3cd8ee102f479
    sha256
    prepend a0133a336d09e865c1c8091aceb2b22ed26bf8dffedeb4f814a9842655b25024
    sha256
    append 3f42c93f31d3d6eb9211959259351b55d189725b6459d6fc7de02cbb2e41883d
    sha256
    prepend 7931b3529bd139965b8b6c8ff31134db54bfd7908d3c4863caa572de5359fcb5
    sha256
    prepend 6b177100
    append 089b596f04097cac
    verify PendingAttestation('https://finney.calendar.eternitywall.com')

--- Independent cross-check against the Bitcoin blockchain (mempool.space API, fetched 2026-12-08) ---
GET https://mempool.space/api/block-height/979233
000000000000000000014a5bc36fd9c386764c52025042ebbf52b5b8f91568e5

GET https://mempool.space/api/block/000000000000000000014a5bc36fd9c386764c52025042ebbf52b5b8f91568e5
{"id":"000000000000000000014a5bc36fd9c386764c52025042ebbf52b5b8f91568e5","height":979233,"version":973078528,"timestamp":1796700361,"tx_count":8619,"size":1460439,"weight":3993645,"merkle_root":"7d5af457eb9a457b2997adfbde25c8bf637106f8def8a9479b6805198db5a4c2","previousblockhash":"000000000000000000009c2100143872cb7a98e39346c7caf0440baf168065ec","mediantime":1796698814,"nonce":982497910,"bits":386003107,"difficulty":145088938867954.28}
Block time 1796700361 = 2026-12-08 03:26:01 UTC.
The block's merkle_root 7d5af457eb9a457b2997adfbde25c8bf637106f8def8a9479b6805198db5a4c2 equals the merkle root the upgraded proof's BitcoinBlockHeaderAttestation(979233) path computes (see ots info decode above).

GET https://mempool.space/api/tx/62bb86d8cc6c9a9ce0682a21c2777c49fefe933d6468be4d36430757f8bd94f8
{"txid":"62bb86d8cc6c9a9ce0682a21c2777c49fefe933d6468be4d36430757f8bd94f8","status":{"confirmed":true,"block_height":979233,"block_hash":"000000000000000000014a5bc36fd9c386764c52025042ebbf52b5b8f91568e5","block_time":1796700361}, ... vout[1] = OP_RETURN OP_PUSHBYTES_32 d73de8cb9405e6262337699be8837e6c891754491fce9bdf3c57b7aa144f2c5d ...}
The anchoring transaction id is named by the proof itself: the alice branch of the ots info decode carries the comment "# Transaction id 62bb86d8cc6c9a9ce0682a21c2777c49fefe933d6468be4d36430757f8bd94f8"; the explorer record confirms it is in block 979233 and carries an OP_RETURN output.

CONCLUSION: P-AI-5 anchor is CONFIRMED in Bitcoin block 979233 (2026-12-08 03:26:01 UTC), anchoring transaction 62bb86d8cc6c9a9ce0682a21c2777c49fefe933d6468be4d36430757f8bd94f8.
Block: https://mempool.space/block/979233
Tx:    https://mempool.space/tx/62bb86d8cc6c9a9ce0682a21c2777c49fefe933d6468be4d36430757f8bd94f8
```
#### Full raw output — P-AI-5 run log (`evidence/p5-anchor/output.log`, SHA-256 `128ed1ff731e77a54005cd4d290069e5c948aef5fa6b1b71d3a939610f04f9cc`)

```text
=== STEP 0: track24 state (final build) ===
/home/hatch/workspace/nirvq-ai-paper/track24/:
total 372
drwxrws--- 1 root nogroup    258 Dec  8 02:52 .
drwxrws--- 1 root nogroup    408 Dec  8 02:48 ..
-rw-rw---- 1 root nogroup  12193 Dec  8 02:52 REPORT.md
drwxrws--- 1 root nogroup    148 Dec  8 02:51 bundle
-rw-rw---- 1 root nogroup   6453 Dec  8 02:51 output.log
-rw-rw---- 1 root nogroup   2455 Dec  8 02:51 payload_description.json
-rw-rw---- 1 root nogroup 174335 Dec  8 02:51 sealed_envelope.bin
drwxrws--- 1 root nogroup    162 Dec  8 02:51 store
-rw-rw---- 1 root nogroup 163840 Dec  8 02:51 synthetic_checkpoint.tar
-rw-rw---- 1 root nogroup  15825 Dec  8 02:51 track24_checkpoint_seal_proof.py

/home/hatch/workspace/nirvq-ai-paper/track24/bundle:
total 280
drwxrws--- 1 root nogroup    148 Dec  8 02:51 .
drwxrws--- 1 root nogroup    258 Dec  8 02:52 ..
-rw------- 1 root nogroup 174335 Dec  8 02:51 envelope-22da5aeb81086506.bin
-rw------- 1 root nogroup  47163 Dec  8 02:51 keys.json
-rw------- 1 root nogroup  55005 Dec  8 02:51 log.jsonl
-rw-r----- 1 root nogroup      0 Dec  8 02:51 log.jsonl.lock
-rw------- 1 root nogroup    470 Dec  8 02:51 registry.json

/home/hatch/workspace/nirvq-ai-paper/track24/store:
total 280
drwxrws--- 1 root nogroup    162 Dec  8 02:51 .
drwxrws--- 1 root nogroup    258 Dec  8 02:52 ..
-rw------- 1 root nogroup 225280 Dec  8 02:51 track24.db
-rw------- 1 root nogroup      2 Dec  8 02:51 track24.db.commit
-rw------- 1 root nogroup      0 Dec  8 02:51 track24.db.lock
-rw------- 1 root nogroup  55005 Dec  8 02:51 track24.log.jsonl
-rw-r----- 1 root nogroup      0 Dec  8 02:51 track24.log.jsonl.lock
TRACK24 RESULT: ALL STEPS PASS
EXIT_CODE: 0

=== STEP 1: build anchor manifest (final v2, covers track24 seal artefacts) ===
COMMAND: /home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/.venv/bin/python track27_build_anchor_manifest.py
synthetic_checkpoint_payload: sha256=07e3284e4f5b5d714a15ddb0ef9e5f750f5bdc5c0d48956e609276896ddcab5c bytes=2000
track24 checkpoint: index=1 signed=True valid_signers=5
  merkle_root_sha384=47f72fa8527265527a3d77fb8a400bdbb4e2f7a5ea26fba6270a56a750f507b39893c6f49f3f029538018e83e7634b7d
  [PASS] merkle_root == sole entry_hash == passport_head (single-entry batch)
  [PASS] head_attestation index=2 binds checkpoint log_hash=ba29f1bd81b06b33fe29b83fa1e3a2d0c89bd094a3ae3327d4f223d05e10c14fce6ced3c325349245a557c1880fc93ba
  track24_passport_log_bundle: sha256=799d36620edfeb3e46f4c44b4caf0b39f6bd19defbf227dffaf882cbabc0da65 bytes=55005
  track24_passport_log_store: sha256=799d36620edfeb3e46f4c44b4caf0b39f6bd19defbf227dffaf882cbabc0da65 bytes=55005
  track24_sealed_envelope: sha256=d7e799165d92a11ba7801837545668b1fdfb8dd5650670608384faa5f12f90a4 bytes=174335
  track24_bundle_envelope: sha256=d7e799165d92a11ba7801837545668b1fdfb8dd5650670608384faa5f12f90a4 bytes=174335
  track24_bundle_keys: sha256=642b34a9bf666c6b62a38939140ae537528d7e1f0ba3b3aaeb35602f78f8bfef bytes=47163
  track24_bundle_registry: sha256=97d8a0f41dd8ccb14e1cf1463c09d0279b6cd03e7274834e8c723c3e04032bf3 bytes=470
  track24_synthetic_checkpoint_plaintext: sha256=31354026394e7a8eb16396662f1f42a5f99fa355b9fa4bb3680f7f943a0958ae bytes=163840
  track24_payload_description: sha256=04560cf73cc29339e30a7c48ec43afb39e8c5730fd39d5d137a812e4429bdfc3 bytes=2455
[PASS] envelope SHA-256 matches Track 24 output.log value; bundle log == store log; plaintext SHA-256 matches payload_description.json
programme_manifest: sha256=716ee33d42e561a11f2df366c9bc2a7f0a013f5269061e861cc8870fa169588b bytes=2374
evidence_root_sha256=18c5ecb441041d64416407650193cc977ca86326bd03c64661ddcb9743807729
[PASS] evidence_root_sha256 recomputed == manifest value
manifest written: /home/hatch/workspace/nirvq-ai-paper/track27/anchor/ANCHOR-MANIFEST.json (4856 B)
manifest sha256 (THE HASH OPENTIMESTAMPS COMMITS): ad3fbf11d44cb5230707823bf282878a1055d8ff039d9c30dd69d23a28ac8f0f
TRACK27 MANIFEST: PASS
BUILD_EXIT_CODE: 0

=== STEP 2: tool versions ===
which ots (system PATH): absent on PATH
ots used: /home/hatch/workspace/nirvq-prod-verify/nirvq-system-main/.venv/bin/ots
v0.8.0
opentimestamps        0.5.0
opentimestamps-client 0.8.0
python-bitcoinlib     0.12.2
Python 3.12.3

=== STEP 3: ots stamp ANCHOR-MANIFEST.json ===
2026-12-08T02:52:44Z
COMMAND: ots stamp anchor/ANCHOR-MANIFEST.json
Submitting to remote calendar https://a.pool.opentimestamps.org
Submitting to remote calendar https://b.pool.opentimestamps.org
Submitting to remote calendar https://a.pool.eternitywall.com
Submitting to remote calendar https://ots.btc.catallaxy.com
STAMP_EXIT_CODE: 0
total 20
-rw-rw---- 1 root nogroup 4856 Dec  8 02:52 ANCHOR-MANIFEST.json
-rw-rw---- 1 root nogroup  564 Dec  8 02:52 ANCHOR-MANIFEST.json.ots
-rw-rw---- 1 root nogroup 2374 Dec  8 02:52 programme_manifest.json
-rw-rw---- 1 root nogroup 2000 Dec  8 02:52 synthetic_checkpoint_payload.json

=== STEP 4: ots info ANCHOR-MANIFEST.json.ots (this paper, new) ===
File sha256 hash: ad3fbf11d44cb5230707823bf282878a1055d8ff039d9c30dd69d23a28ac8f0f
Timestamp:
append 2956bbb1ee2eed631b01e842864e2dab
sha256
 -> append 7b949f1cda67e5ea
    sha256
    append fa9bdda403d52d87ac72f32fedf5c5ba
    sha256
    append 7f95c866d04803a2a308923aae6bc31a97c83cdff78c11903f8bfdb2c619f058
    sha256
    prepend 7eea9b1ab242c60c5266f086bdbffb3da963824638c821a6732287b767e7cd33
    sha256
    prepend 6b177100
    append b70a29b00f43581c
    verify PendingAttestation('https://alice.btc.calendar.opentimestamps.org')
 -> append c7ea12f1ccf8160792bf4bf4c6fc9986
    sha256
    prepend 6781dd28ac5d86c0dd644b394dd2db8bdd956cbd6ff697056c46a36c739be618
    sha256
    prepend 6b1770ff
    append 3cfdcaceb00505f9
    verify PendingAttestation('https://btc.calendar.catallaxy.com')
 -> append ebb8d489e30c8cbe2ed3cd8ee102f479
    sha256
    prepend a0133a336d09e865c1c8091aceb2b22ed26bf8dffedeb4f814a9842655b25024
    sha256
    append 3f42c93f31d3d6eb9211959259351b55d189725b6459d6fc7de02cbb2e41883d
    sha256
    prepend 7931b3529bd139965b8b6c8ff31134db54bfd7908d3c4863caa572de5359fcb5
    sha256
    prepend 6b177100
    append 089b596f04097cac
    verify PendingAttestation('https://finney.calendar.eternitywall.com')

INFO_EXIT_CODE: 0

=== STEP 5: ots verify (expected: pending / no Bitcoin attestation yet) ===
COMMAND: ots verify -f anchor/ANCHOR-MANIFEST.json anchor/ANCHOR-MANIFEST.json.ots
Calendar https://alice.btc.calendar.opentimestamps.org: Pending confirmation in Bitcoin blockchain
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

=== STEP 6: ots upgrade attempt (expected: nothing to upgrade yet) ===
Calendar https://alice.btc.calendar.opentimestamps.org: Pending confirmation in Bitcoin blockchain
Calendar https://btc.calendar.catallaxy.com: Pending confirmation in Bitcoin blockchain
Calendar https://finney.calendar.eternitywall.com: Pending confirmation in Bitcoin blockchain
Failed! Timestamp not complete
UPGRADE_EXIT_CODE: 1
40127bf3c05f1e0ba55d442abf8258d5c71edd0db60ef00c96b1de317e20825c  anchor/ANCHOR-MANIFEST.json.ots
40127bf3c05f1e0ba55d442abf8258d5c71edd0db60ef00c96b1de317e20825c  /tmp/t27_before_upgrade.ots

=== STEP 7: PRECEDENT - ots info ===
COMMAND: ots info /home/hatch/workspace/nirvq-bitcoin-paper/evidence/p30-anchor/PRECEDENT-979115-ANCHOR-MANIFEST.json.ots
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

PREC_INFO_EXIT_CODE: 0

=== STEP 8: PRECEDENT - ots verify (attempt; needs a local Bitcoin node) ===
COMMAND: ots verify -f /home/hatch/workspace/nirvq-bitcoin-paper/evidence/p30-anchor/PRECEDENT-979115-ANCHOR-MANIFEST.json /home/hatch/workspace/nirvq-bitcoin-paper/evidence/p30-anchor/PRECEDENT-979115-ANCHOR-MANIFEST.json.ots
Could not connect to Bitcoin node: Cookie file unusable ([Errno 2] No such file or directory: '/home/hatch/.bitcoin/.cookie') and rpcpassword not specified in the configuration file: '/home/hatch/.bitcoin/bitcoin.conf'
PREC_VERIFY_EXIT_CODE: 1

=== STEP 9: hashes ===
ad3fbf11d44cb5230707823bf282878a1055d8ff039d9c30dd69d23a28ac8f0f  anchor/ANCHOR-MANIFEST.json
40127bf3c05f1e0ba55d442abf8258d5c71edd0db60ef00c96b1de317e20825c  anchor/ANCHOR-MANIFEST.json.ots
07e3284e4f5b5d714a15ddb0ef9e5f750f5bdc5c0d48956e609276896ddcab5c  anchor/synthetic_checkpoint_payload.json
716ee33d42e561a11f2df366c9bc2a7f0a013f5269061e861cc8870fa169588b  anchor/programme_manifest.json
f3f17a2ff588b878079dcf933d19bb54a0da411cbb3e119e3cf5603289cffa55  track27_build_anchor_manifest.py
b958d21d4e7b2ade5be40c4dc54669132332c1cae36cdc2e633b980e698f3e6a  superseded-v1/ANCHOR-MANIFEST.json
054fad0daeef56396f2b486a28653c7a9480f620d296fed55b48c9aee4dad53c  superseded-v1/ANCHOR-MANIFEST.json.ots
0ebeb56c4edd38cb153e18bdd879da7cd0a7f15e9a1265269448251124853585  /home/hatch/workspace/nirvq-bitcoin-paper/evidence/p30-anchor/PRECEDENT-979115-ANCHOR-MANIFEST.json
5020b43b3f255913032d14f0ec6b3b01241294763926cc2d6cb3171427affb38  /home/hatch/workspace/nirvq-bitcoin-paper/evidence/p30-anchor/PRECEDENT-979115-ANCHOR-MANIFEST.json.ots

=== STEP 10: track24 untouched check ===
d7e799165d92a11ba7801837545668b1fdfb8dd5650670608384faa5f12f90a4  /home/hatch/workspace/nirvq-ai-paper/track24/sealed_envelope.bin
799d36620edfeb3e46f4c44b4caf0b39f6bd19defbf227dffaf882cbabc0da65  /home/hatch/workspace/nirvq-ai-paper/track24/bundle/log.jsonl
642b34a9bf666c6b62a38939140ae537528d7e1f0ba3b3aaeb35602f78f8bfef  /home/hatch/workspace/nirvq-ai-paper/track24/bundle/keys.json
97d8a0f41dd8ccb14e1cf1463c09d0279b6cd03e7274834e8c723c3e04032bf3  /home/hatch/workspace/nirvq-ai-paper/track24/bundle/registry.json
31354026394e7a8eb16396662f1f42a5f99fa355b9fa4bb3680f7f943a0958ae  /home/hatch/workspace/nirvq-ai-paper/track24/synthetic_checkpoint.tar
expected envelope d7e799165d92a11ba7801837545668b1fdfb8dd5650670608384faa5f12f90a4 / plaintext 31354026394e7a8eb16396662f1f42a5f99fa355b9fa4bb3680f7f943a0958ae (Track 24 output.log)

=== STEP 11: final inventory ===
/home/hatch/workspace/nirvq-ai-paper/track27/anchor/ANCHOR-MANIFEST.json
/home/hatch/workspace/nirvq-ai-paper/track27/anchor/ANCHOR-MANIFEST.json.ots
/home/hatch/workspace/nirvq-ai-paper/track27/anchor/programme_manifest.json
/home/hatch/workspace/nirvq-ai-paper/track27/anchor/synthetic_checkpoint_payload.json
/home/hatch/workspace/nirvq-ai-paper/track27/output.log
/home/hatch/workspace/nirvq-ai-paper/track27/superseded-v1/ANCHOR-MANIFEST-v1-restamp.json.ots
/home/hatch/workspace/nirvq-ai-paper/track27/superseded-v1/ANCHOR-MANIFEST.json
/home/hatch/workspace/nirvq-ai-paper/track27/superseded-v1/ANCHOR-MANIFEST.json.ots
/home/hatch/workspace/nirvq-ai-paper/track27/superseded-v1/output-failed-v2-attempt.log
/home/hatch/workspace/nirvq-ai-paper/track27/superseded-v1/output-v1.log
/home/hatch/workspace/nirvq-ai-paper/track27/superseded-v1/programme_manifest.json
/home/hatch/workspace/nirvq-ai-paper/track27/track27_build_anchor_manifest.py
```
#### Full raw output — P-AI-5 supplemental info log (`evidence/p5-anchor/supplemental_final_info.log`, SHA-256 `3e66205cd6b1d703a95a5c5bb3e2276da31ebba9c307bbe40c0e38281cd9ca63`)

```text
=== SUPPLEMENT: final ots info on the shipped .ots (after verify/upgrade attempts) ===
File sha256 hash: ad3fbf11d44cb5230707823bf282878a1055d8ff039d9c30dd69d23a28ac8f0f
Timestamp:
append 2956bbb1ee2eed631b01e842864e2dab
sha256
 -> append 7b949f1cda67e5ea
    sha256
    append fa9bdda403d52d87ac72f32fedf5c5ba
    sha256
    append 7f95c866d04803a2a308923aae6bc31a97c83cdff78c11903f8bfdb2c619f058
    sha256
    prepend 7eea9b1ab242c60c5266f086bdbffb3da963824638c821a6732287b767e7cd33
    sha256
    prepend 6b177100
    append b70a29b00f43581c
    verify PendingAttestation('https://alice.btc.calendar.opentimestamps.org')
 -> append c7ea12f1ccf8160792bf4bf4c6fc9986
    sha256
    prepend 6781dd28ac5d86c0dd644b394dd2db8bdd956cbd6ff697056c46a36c739be618
    sha256
    prepend 6b1770ff
    append 3cfdcaceb00505f9
    verify PendingAttestation('https://btc.calendar.catallaxy.com')
 -> append ebb8d489e30c8cbe2ed3cd8ee102f479
    sha256
    prepend a0133a336d09e865c1c8091aceb2b22ed26bf8dffedeb4f814a9842655b25024
    sha256
    append 3f42c93f31d3d6eb9211959259351b55d189725b6459d6fc7de02cbb2e41883d
    sha256
    prepend 7931b3529bd139965b8b6c8ff31134db54bfd7908d3c4863caa572de5359fcb5
    sha256
    prepend 6b177100
    append 089b596f04097cac
    verify PendingAttestation('https://finney.calendar.eternitywall.com')

FINAL_INFO_EXIT_CODE: 0
total 20
-rw-rw---- 1 root nogroup 4856 Dec  8 02:52 ANCHOR-MANIFEST.json
-rw-rw---- 1 root nogroup  564 Dec  8 02:52 ANCHOR-MANIFEST.json.ots
-rw-rw---- 1 root nogroup 2374 Dec  8 02:52 programme_manifest.json
-rw-rw---- 1 root nogroup 2000 Dec  8 02:52 synthetic_checkpoint_payload.json
ad3fbf11d44cb5230707823bf282878a1055d8ff039d9c30dd69d23a28ac8f0f  anchor/ANCHOR-MANIFEST.json
40127bf3c05f1e0ba55d442abf8258d5c71edd0db60ef00c96b1de317e20825c  anchor/ANCHOR-MANIFEST.json.ots
```
