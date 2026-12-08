# Appendix — Proof Annex: Executed Evidence (P-AI-1 – P-AI-5)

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

## P-AI-1 — Seal / open / verify proof (synthetic model checkpoint)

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

## P-AI-2 — Large-payload measurements (this paper's signature measurement)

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

## P-AI-3 — Migration (re-wrap) proof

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

## P-AI-4 — Failure proofs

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

## P-AI-5 — Bitcoin anchor proof (OpenTimestamps)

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
