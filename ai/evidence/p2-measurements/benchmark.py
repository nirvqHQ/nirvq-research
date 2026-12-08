#!/usr/bin/env python3
"""Track 25 (Annex P-AI-2) executed benchmarks: NIRVQ VAULT envelope
size + latency at LARGE payload scales (1 KB .. 1 GiB).

Modelled on ~/workspace/nirvq-bitcoin-paper/track33/benchmark.py.
Uses the tree's own loading path: sys.path inserts the tree's src/,
RealKemBackend() (which internally calls nirvq.kem._load_oqs, the
prebuilt-lib-only loader). Never bare `import oqs`.
Run with the tree venv python.

Usage: benchmark.py SIZE [SIZE ...]
Results are merged incrementally into raw_results.json in this
directory after every size, so partial results survive a crash/OOM
in a later (larger) size. Each phase of each size is recorded even
if a later phase fails with MemoryError.
"""
import hashlib, json, os, platform, random, resource, statistics, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
TREE = Path.home() / "workspace/nirvq-prod-verify/nirvq-system-main"
sys.path.insert(0, str(TREE / "src"))

from nirvq.envelope import open_envelope, parse_envelope, seal
from nirvq.kem import HQC_192, ML_KEM_768, RealKemBackend, liboqs_version
from nirvq.keyservice import EpochStore, KeyService, LiveRegistry
from nirvq.rewrap import rewrap, verify_successor

PROFILE = "VAULT"
# reps per size: (size_samples, seal_reps, open_reps, rewrap_reps)
REPS = {
    1024:       (3, 20, 20, 20),
    262144:     (3, 10, 10, 10),
    1048576:    (3, 5, 5, 5),
    10485760:   (2, 5, 5, 5),     # 10 MiB
    104857600:  (2, 3, 3, 3),     # 100 MiB
    16777216:   (2, 3, 3, 3),     # 16 MiB exactly = MAX_BODY_BYTES (boundary probe)
    16777217:   (1, 1, 1, 1),     # 16 MiB + 1 (boundary probe, expected refusal)
    1073741824: (1, 1, 1, 1),     # 1 GiB — single runs, machine-limited
}

def stats_ms(samples_ns):
    ms = [s / 1e6 for s in samples_ns]
    s = sorted(ms)
    def pct(p):
        if len(s) == 1: return s[0]
        k = (len(s)-1)*p/100; f = int(k); c = min(f+1, len(s)-1)
        return s[f] + (s[c]-s[f])*(k-f)
    return {"n": len(ms), "median_ms": statistics.median(ms), "min_ms": min(ms),
            "max_ms": max(ms), "mean_ms": statistics.fmean(ms),
            "p25_ms": pct(25), "p75_ms": pct(75),
            "iqr_ms": pct(75)-pct(25), "samples_ms": ms}

def timed(fn):
    t0 = time.perf_counter_ns(); out = fn(); t1 = time.perf_counter_ns()
    return out, t1-t0

def peak_rss_mb():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0

def load_results():
    p = HERE / "raw_results.json"
    if p.exists():
        return json.loads(p.read_text())
    return {"sizes": {}}

def save_results(results):
    (HERE / "raw_results.json").write_text(json.dumps(results, indent=2))

def main():
    sizes = [int(a) for a in sys.argv[1:]]
    assert sizes, "usage: benchmark.py SIZE [SIZE ...]"
    meta = {
        "python": sys.version, "platform": platform.platform(),
        "machine": platform.machine(), "cpu": platform.processor(),
        "profile": PROFILE,
        "timing": "time.perf_counter_ns around single operation",
        "payload": "random.Random(20261208).randbytes(size) per size (deterministic content, size is what matters)",
        "warmup": "2 seal + 2 open + 1 rewrap on 256 B, untimed, discarded",
        "reps_table": {str(k): {"size_samples": v[0], "seal": v[1], "open": v[2], "rewrap": v[3]} for k, v in REPS.items()},
        "sister_paper_overhead_reference_bytes": 10495,
        "note": "Track 25 of the NIRVQ-AI paper; modelled on nirvq-bitcoin-paper/track33/benchmark.py",
    }
    backend = RealKemBackend()
    meta["backend_label"] = backend.backend_label
    meta["liboqs_version"] = liboqs_version()
    meta["mlkem768"] = {"ct_len": ML_KEM_768.ct_len, "ek_len": ML_KEM_768.ek_len}
    meta["hqc192"] = {"ct_len": HQC_192.ct_len, "ek_len": HQC_192.ek_len, "name": HQC_192.name}
    print(f"backend_label={backend.backend_label}", flush=True)
    print(f"liboqs_version={liboqs_version()}", flush=True)

    store = EpochStore(backend); ks = KeyService(store); registry = LiveRegistry()
    store.create_epoch(1); store.create_epoch(2)

    rng = random.Random(20261208)

    # warm-up (discarded)
    w = rng.randbytes(256)
    for _ in range(2):
        e = seal(ks, PROFILE, w, 1); assert open_envelope(ks, e) == w
    e0 = seal(ks, PROFILE, w, 1); registry.register(parse_envelope(e0).object_id, 1)
    n0 = rewrap(ks, registry, e0, 2); assert verify_successor(ks, e0, n0, 2)
    print("warmup done", flush=True)

    results = load_results()
    results["meta"] = meta
    save_results(results)

    for sz in sizes:
        n_size, n_seal, n_open, n_rewrap = REPS[sz]
        print(f"=== size {sz} (size_samples {n_size}, seal {n_seal}, open {n_open}, rewrap {n_rewrap}) ===", flush=True)
        entry = {"payload_bytes": sz, "status": "started"}
        results["sizes"][str(sz)] = entry
        save_results(results)
        try:
            body = rng.randbytes(sz)
            entry["payload_sha256"] = hashlib.sha256(body).hexdigest()
            print(f"payload generated, peak RSS so far {peak_rss_mb():.0f} MiB", flush=True)

            # envelope size: independent seals
            env_sizes = []
            for _ in range(n_size):
                env = seal(ks, PROFILE, body, 1); env_sizes.append(len(env)); del env
            entry["envelope_bytes_samples"] = env_sizes
            entry["envelope_bytes"] = env_sizes[0]
            entry["overhead_bytes"] = env_sizes[0] - sz
            entry["overhead_pct_of_payload"] = 100 * (env_sizes[0] - sz) / sz
            entry["status"] = "size_done"
            save_results(results)
            print(f"envelope {env_sizes[0]} B, overhead {env_sizes[0]-sz} B", flush=True)

            # seal latency (keep only the first envelope as the open target)
            seal_ns = []; target = None
            for i in range(n_seal):
                env, dt = timed(lambda: seal(ks, PROFILE, body, 1)); seal_ns.append(dt)
                if i == 0: target = env
                else: del env
            entry["seal"] = stats_ms(seal_ns)
            entry["seal_throughput_MiB_s_from_median"] = (sz / 1048576) / (entry["seal"]["median_ms"] / 1000)
            entry["status"] = "seal_done"
            save_results(results)
            print(f"seal median {entry['seal']['median_ms']:.3f} ms, peak RSS {peak_rss_mb():.0f} MiB", flush=True)

            # open latency on the target envelope
            open_ns = []
            for _ in range(n_open):
                out, dt = timed(lambda: open_envelope(ks, target)); assert out == body; open_ns.append(dt); del out
            entry["open"] = stats_ms(open_ns)
            entry["open_throughput_MiB_s_from_median"] = (sz / 1048576) / (entry["open"]["median_ms"] / 1000)
            entry["status"] = "open_done"
            save_results(results)
            print(f"open median {entry['open']['median_ms']:.3f} ms, peak RSS {peak_rss_mb():.0f} MiB", flush=True)
            del target

            # rewrap latency: fresh predecessor per rep (seal untimed), rewrap timed
            rewrap_ns, rewrap_sizes = [], []
            for _ in range(n_rewrap):
                pred = seal(ks, PROFILE, body, 1)
                registry.register(parse_envelope(pred).object_id, 1)
                new, dt = timed(lambda: rewrap(ks, registry, pred, 2)); rewrap_ns.append(dt); rewrap_sizes.append(len(new))
                assert verify_successor(ks, pred, new, 2)
                out = open_envelope(ks, new); assert out == body; del out
                del pred, new
            entry["rewrap"] = stats_ms(rewrap_ns)
            entry["rewrap_envelope_bytes_samples"] = rewrap_sizes
            entry["status"] = "complete"
            print(f"rewrap median {entry['rewrap']['median_ms']:.3f} ms, peak RSS {peak_rss_mb():.0f} MiB", flush=True)
        except MemoryError as exc:
            entry["status"] = "FAILED_MemoryError"
            entry["error"] = f"MemoryError during size {sz}; peak RSS {peak_rss_mb():.0f} MiB"
            print(f"!!! MemoryError at size {sz}: peak RSS {peak_rss_mb():.0f} MiB", flush=True)
            save_results(results)
            raise SystemExit(3)
        except Exception as exc:
            # e.g. nirvq.errors.SealError("body exceeds core cap") — a
            # measured refusal of the as-shipped tree, not a harness bug.
            # Record it and continue with the next size.
            entry["status"] = f"FAILED_{type(exc).__name__}"
            entry["error"] = f"{type(exc).__name__}: {exc}"
            entry["peak_rss_mb_at_failure"] = peak_rss_mb()
            print(f"!!! {type(exc).__name__} at size {sz}: {exc}", flush=True)
            save_results(results)
            continue
        entry["peak_rss_mb_at_size_end"] = peak_rss_mb()
        save_results(results)
        del body
        print(f"size {sz} complete", flush=True)

    print("WROTE raw_results.json", flush=True)

if __name__ == "__main__":
    main()
