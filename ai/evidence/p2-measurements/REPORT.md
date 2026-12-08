# Track 25 (Annex P-AI-2) — NIRVQ VAULT at large payload scales: seal / open / re-wrap, 1 KB – 1 GB

**Verdict in one line:** the VAULT envelope overhead is a constant **10,495 B at every
scale tested — 1 KB through 1 GB** — but the production tree as shipped **refuses to
seal any body larger than 16 MiB** (`MAX_BODY_BYTES`, DD25-E1), so 100 MB / 1 GB are
not reachable through the production API at all; with that cap lifted in-process only
(supplementary, non-production configuration), the machinery seals and opens 1 GB and
re-wraps 100 MB comfortably, while at 1 GB `verify_successor` is the memory wall on
this machine.

Executed 2026-12-08 (+0545) against the production tree
`~/workspace/nirvq-prod-verify/nirvq-system-main`, profile **VAULT**, real liboqs
backend (`REAL-KEM liboqs 0.16.0 (ML-KEM-768 + HQC-3/HQC-192)`), modelled on the
sister papers' harness (`nirvq-bitcoin-paper/track33/benchmark.py`).

---

## 1. Headline result — the signature measurement

| Payload | Envelope (as shipped) | Overhead | Overhead % |
|---:|---:|---:|---:|
| 1,024 B (1 KB) | 11,519 B | **10,495 B** | 1024.51% |
| 262,144 B (256 KB) | 272,639 B | **10,495 B** | 4.0037% |
| 1,048,576 B (1 MB) | 1,059,071 B | **10,495 B** | 1.0009% |
| 10,485,760 B (10 MB) | 10,496,255 B | **10,495 B** | 0.1001% |
| 16,777,216 B (16 MiB, = cap) | 16,787,711 B | **10,495 B** | 0.0626% |
| 104,857,600 B (100 MB) † | 104,868,095 B | **10,495 B** | 0.0100% |
| 1,073,741,824 B (1 GB) † | 1,073,752,319 B | **10,495 B** | 0.00098% |

† Cap-lifted supplementary configuration (see §3); the as-shipped tree refuses these
sizes before encrypting (§2). The 10,495 B figure is identical to the one reported by
the Bitcoin paper's Track 33 (256 B – 1 MiB) and the Ethereum paper, and it is now
verified constant over six orders of magnitude, 1 KB → 1 GB. Re-wrapped successor
envelopes have exactly the same size as first-seal envelopes at every scale
(overhead does not grow across epochs).

## 2. As-shipped limits — measured refusals, not assumptions

The core library enforces two caps (`src/nirvq/envelope.py:83–84`, change DD25-E1,
matching the F7 service limits):

- `MAX_BODY_BYTES = 16 MiB` — checked in `seal()` at `envelope.py:522`, before any
  key material or encryption work.
- `MAX_ENVELOPE_BYTES = 64 MiB` — checked in `parse_envelope()` at `envelope.py:235`.

Empirical boundary probe (as shipped, no modification):

| Payload | Result |
|---:|---|
| 16,777,216 B (16 MiB exactly) | seals, opens, re-wraps normally (table in §4) |
| 16,777,217 B (16 MiB + 1) | `SealError: body exceeds core cap` |
| 104,857,600 B (100 MB) | `SealError: body exceeds core cap` |
| 1,073,741,824 B (1 GB) | `SealError: body exceeds core cap`, refusal returned in **0.092 ms** (cap check precedes encryption) |

**Consequence for the paper:** any claim of NIRVQ sealing "large AI artefacts"
(e.g. model checkpoints of 100 MB – 1 GB) is **not supported by the production tree
as shipped**. The single-envelope VAULT path tops out at 16 MiB per object; larger
artefacts would need chunking above the library or a cap change. This is a design
limit with a stated rationale (DD25-E1: the caps previously existed only in the F7
service layer, leaving direct core callers unbounded), not a defect found by this
track — but it bounds what Annex P-AI-2 can claim.

## 3. Supplementary configuration (read this before citing §5)

To measure how the envelope machinery itself scales beyond the shipped cap, a
separate harness (`benchmark_cap_lifted.py`) raised `MAX_BODY_BYTES` →
2 GiB and `MAX_ENVELOPE_BYTES` → 4 GiB **in-process only**. The tree on disk was
not modified; all KEM, key-service, envelope and rewrap code executed is the
tree's own. Results live in a separate file (`cap_lifted/raw_results.json`) and are
labelled supplementary wherever used. Payloads > 128 MiB in this configuration are
a repeated 1 MiB random block (CPython `random.randbytes(1 GiB)` raises
`OverflowError`; block repetition does not affect AES-256-GCM or envelope timing).

## 4. As-shipped latency (median / min / max, ms)

Machine: AMD EPYC 9D25, 4 vCPUs visible, 7.7 GiB RAM, Linux 7.0.0-44-generic,
Python 3.12.3 (tree `.venv`). Timing: `time.perf_counter_ns` around a single
operation; warm-up 2 seal + 2 open + 1 rewrap on 256 B, discarded. Payloads:
deterministic `random.Random(20261208).randbytes(size)`.

| Payload | n (seal/open/rewrap) | Seal median (min–max) | Open median (min–max) | Re-wrap median (min–max) |
|---:|---:|---:|---:|---:|
| 1 KB | 20/20/20 | 17.036 (16.549–27.128) | 27.052 (24.655–71.854) | 46.462 (41.410–98.681) |
| 256 KB | 10/10/10 | 23.962 (18.381–96.720) | 65.440 (26.534–87.750) | 87.873 (43.135–217.554) |
| 1 MB | 5/5/5 | 30.511 (22.428–88.199) | 78.206 (53.369–132.824) | 86.607 (56.305–131.310) |
| 10 MB | 5/5/5 | 94.980 (69.769–365.454) | 94.078 (84.469–131.198) | 289.504 (164.393–486.214) |
| 16 MiB (= cap) | 3/3/3 | 150.164 (123.681–172.915) | 94.730 (85.013–112.912) | 186.159 (180.012–199.666) |

At small sizes the fixed KEM cost dominates (seal of 1 KB already costs ~17 ms —
two PQ encapsulations); body throughput only becomes visible at ≥ 10 MB
(seal ≈ 105 MiB/s at 10 MB, ≈ 107 MiB/s at 16 MiB, medians).

## 5. Supplementary (cap-lifted) latency at 100 MB and 1 GB

| Payload | n | Seal median (min–max) | Open median (min–max) | Re-wrap median (min–max) | Peak RSS |
|---:|---:|---:|---:|---:|---:|
| 100 MB | 3/3/3 | 1,389.122 (760.846–1,691.266) | 409.105 (405.254–698.293) | 1,255.367 (898.008–1,513.579) | 733 MiB |
| 1 GB | 1/1/see note | 10,599.055 (single) | 4,224.353 (single) | 11,283.6 (single, lean probe) | 4,120 MiB |

Notes on the 1 GB row — three separate runs, all logged:

- **Run 4** (`run4_cap_lifted_1gb.log`): seal 10,599.055 ms and open 4,224.353 ms
  completed in the standard harness; the process was then **OOM-killed (exit 137)**
  during the rewrap phase, when harness + tree simultaneously held the 1 GiB
  reference payload, predecessor and successor envelopes (peak RSS 4,120 MiB and
  rising; the run was additionally fenced by a 6 GiB address-space `ulimit` and a
  1,200 s timeout to protect the shared host).
- **Run 5** (`run5_rewrap_1gb_probe.log`, memory-lean caller: payload hashed and
  dropped after sealing): **rewrap() itself completed at 1 GiB in 11,283.6 ms**
  (successor envelope 1,073,752,319 B). The following `verify_successor()` raised
  `OpenFailed` from `parse_envelope`, which wraps any underlying exception
  (`envelope.py:226`); a second seal in this run took 18,538.0 ms (loaded machine).
- **Runs 6–7** (diagnostics): with the predecessor envelope dropped first,
  `_parse(successor)` and `open_envelope(successor)` both succeed at 1 GiB — **no
  wire-format defect** (run 6). With both envelopes held, `verify_successor` was
  **OOM-killed outright (exit 137)** (run 7). The 1 GB verification wall is memory:
  `verify_successor` concurrently holds both envelopes, both parsed body
  ciphertexts, the decrypted plaintext and an erase copy — ≈ 5–6 GiB of live copies
  at 1 GiB body size, beyond this machine.

**Bottom line for 1 GB:** seal ✔ (10.6 s), open ✔ (4.2 s), re-wrap ✔ (11.3 s,
lean caller), verify-successor ✘ on this machine (memory, two attempts). All
single runs (n = 1) — treat the times as indicative, not statistics.

## 6. Method

- Harness `benchmark.py`, a scale-extended copy of the Track 33 harness: same tree
  loading path (`sys.path` → tree `src/`, `RealKemBackend()`, prebuilt-liboqs
  loader; never bare `import oqs`), same VAULT profile, same epoch setup
  (epochs 1 → 2 for rewrap), same correctness assertions (open == payload,
  `verify_successor`, successor opens to the same body) at every size where the
  harness could run them.
- Statistics: median / min / max / mean reported per operation; full per-sample
  arrays in `raw_results.json`. Repetitions: 20 at 1 KB, 10 at 256 KB, 5 at
  1 MB / 10 MB, 3 at 16 MiB / 100 MB, 1 at 1 GB (machine-limited, see caveats).
- Results were written incrementally after each phase, so the OOM kills in runs 4
  and 7 did not lose completed measurements.
- Envelope size sampled from 1–3 independent seals per size; identical every time.

## 7. Honest caveats

1. **Loaded, shared machine.** This VM runs other work (the host daemon alone held
   ~0.9 GiB RSS; only ~1.2 GiB RAM was free when the runs started). Small-size
   medians are visibly noisier than Track 33's (e.g. 1 KB open max 71.9 ms against
   a 27.1 ms median; the same tree on a quieter machine measured faster in the
   sister papers). Absolute latencies here are lower bounds on this tree's
   capability, not clean-room numbers.
2. **Single runs at 1 GB.** n = 1 for seal/open/rewrap; the two seal samples
   (10,599 ms in run 4, 18,538 ms in run 5) differ by 75% purely from machine
   state. No median exists at 1 GB.
3. **The 1 GB runs were fenced** (`ulimit -v` 6 GiB, timeout 1,200 s) to keep an
   OOM from taking down the shared host. The OOM kills are therefore "this
   process, on this loaded ~8 GiB machine, under a 6 GiB address-space fence" —
   a machine with more free RAM might complete `verify_successor` at 1 GiB; the
   copy multiplicity that causes the wall is a property of the code path, the
   exact failure point is a property of this machine.
4. **Cap-lifted numbers are not production numbers.** §5 measures the tree's
   machinery with two constants raised in-process. The production claim is §2:
   16 MiB per body, full stop.
5. **Payload content.** ≤ 128 MiB payloads are fresh random bytes per size;
   > 128 MiB payloads repeat a 1 MiB random block (see §3). AES-GCM timing is
   content-independent; nothing in the envelope path compresses, so this does
   not bias the timings.
6. Rewrap at ≤ 100 MB includes a fresh predecessor seal per repetition (untimed),
   exactly as in Track 33; the timed region is `rewrap()` only, with
   `verify_successor` and successor-open asserted untimed after it — except at
   1 GB, where verification is reported separately (§5) because it did not
   complete under the standard pattern.

## 8. Artefacts

In this directory and copied to `~/workspace/nirvq-ai-paper/evidence/p2-measurements/`:

- `benchmark.py` — as-shipped harness (sizes via argv, incremental JSON writes)
- `benchmark_cap_lifted.py` — supplementary cap-lifted harness (writes `cap_lifted/`)
- `probe_rewrap_1gb.py` — memory-lean 1 GiB rewrap probe (run 5)
- `raw_results.json` — as-shipped raw samples (all per-sample arrays)
- `cap_lifted/raw_results.json` — supplementary raw samples, annotated with the
  run 5–7 probe outcomes for the 1 GiB rewrap/verify story
- `measurements_as_shipped.csv`, `measurements_cap_lifted.csv`, `measurements_all.csv`
- Logs: `run1.log` (1 KB – 10 MB + first cap refusal), `run2.log` (boundary probe),
  `probe_1gib_asshipped.log` (1 GiB refusal, 0.092 ms),
  `run3_cap_lifted_100mb.log`, `run4_cap_lifted_1gb.log` (OOM kill),
  `run5_rewrap_1gb_probe.log`, `run6_parse_diag.log`, `run7_verify_diag.log`
