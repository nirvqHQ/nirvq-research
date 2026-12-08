#!/usr/bin/env python3
"""Track 33 executed benchmarks: NIRVQ VAULT envelope size + latency.

Uses the tree's own loading path: sys.path inserts the tree's src/,
RealKemBackend() (which internally calls nirvq.kem._load_oqs, the
prebuilt-lib-only loader). Never bare `import oqs`.
Run with the tree venv python.
Outputs raw_results.json in this directory.
"""
import hashlib, json, os, platform, random, statistics, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
TREE = Path.home() / "workspace/nirvq-prod-verify/nirvq-system-main"
sys.path.insert(0, str(TREE / "src"))

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from nirvq.envelope import open_envelope, parse_envelope, seal
from nirvq.kem import HQC_192, ML_KEM_768, RealKemBackend, liboqs_version
from nirvq.keyservice import EpochStore, KeyService, LiveRegistry
from nirvq.rewrap import rewrap, verify_successor

PROFILE = "VAULT"
SIZES = [256, 4096, 65536, 1048576]
REPS = {256: 20, 4096: 10, 65536: 15, 1048576: 5}
AES_REPS = 20

def stats_ms(samples_ns):
    ms = [s / 1e6 for s in samples_ns]
    s = sorted(ms)
    def pct(p):
        # linear interpolation percentile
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

def main():
    meta = {
        "python": sys.version, "platform": platform.platform(),
        "machine": platform.machine(), "profile": PROFILE,
        "sizes": SIZES, "reps": {str(k): v for k, v in REPS.items()},
        "timing": "time.perf_counter_ns around single operation",
        "payload": "random.Random(20261208).randbytes(size) per size (deterministic content, size is what matters)",
        "warmup": "2 seal + 2 open + 1 rewrap on 256 B, untimed, discarded",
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
    payloads = {sz: rng.randbytes(sz) for sz in SIZES}

    # warm-up (discarded)
    w = payloads[256]
    for _ in range(2):
        e = seal(ks, PROFILE, w, 1); assert open_envelope(ks, e) == w
    e0 = seal(ks, PROFILE, w, 1); registry.register(parse_envelope(e0).object_id, 1)
    n0 = rewrap(ks, registry, e0, 2); assert verify_successor(ks, e0, n0, 2)
    print("warmup done", flush=True)

    results = {"meta": meta, "sizes": {}}
    for sz in SIZES:
        body = payloads[sz]; n = REPS[sz]
        print(f"=== size {sz} reps {n} ===", flush=True)
        # size: 3 independent seals
        env_sizes = []
        for _ in range(3):
            env = seal(ks, PROFILE, body, 1); env_sizes.append(len(env))
        # seal latency
        seal_ns, sealed = [], []
        for _ in range(n):
            env, dt = timed(lambda: seal(ks, PROFILE, body, 1)); seal_ns.append(dt); sealed.append(env)
        # open latency on first sealed envelope
        target = sealed[0]
        open_ns = []
        for _ in range(n):
            out, dt = timed(lambda: open_envelope(ks, target)); assert out == body; open_ns.append(dt)
        # rewrap latency: fresh predecessor per rep (seal untimed), rewrap timed
        rewrap_ns, rewrap_sizes = [], []
        for _ in range(n):
            pred = seal(ks, PROFILE, body, 1)
            registry.register(parse_envelope(pred).object_id, 1)
            new, dt = timed(lambda: rewrap(ks, registry, pred, 2)); rewrap_ns.append(dt); rewrap_sizes.append(len(new))
            assert verify_successor(ks, pred, new, 2)
            assert open_envelope(ks, new) == body
        entry = {
            "payload_bytes": sz, "envelope_bytes_samples": env_sizes,
            "envelope_bytes": env_sizes[0],
            "overhead_bytes": env_sizes[0]-sz,
            "overhead_pct_of_payload": 100*(env_sizes[0]-sz)/sz,
            "rewrap_envelope_bytes_samples": rewrap_sizes,
            "seal": stats_ms(seal_ns), "open": stats_ms(open_ns), "rewrap": stats_ms(rewrap_ns),
        }
        results["sizes"][str(sz)] = entry
        print(json.dumps({k: entry[k] for k in ("payload_bytes","envelope_bytes","overhead_bytes")}), flush=True)
        print(f"seal median {entry['seal']['median_ms']:.3f} ms, open {entry['open']['median_ms']:.3f} ms, rewrap {entry['rewrap']['median_ms']:.3f} ms", flush=True)

    # raw AES-256-GCM baseline for the F8 0.53% cross-check (throughput ratio at 1 MiB)
    aes = {}
    for sz in (65536, 1048576):
        key = os.urandom(32); aesgcm = AESGCM(key); data = payloads[sz]
        # warm
        aesgcm.encrypt(os.urandom(12), data, b"track33-aad")
        ns = []
        for _ in range(AES_REPS):
            nonce = os.urandom(12)
            _, dt = timed(lambda: aesgcm.encrypt(nonce, data, b"track33-aad")); ns.append(dt)
        aes[str(sz)] = stats_ms(ns)
        print(f"AES-GCM {sz}: median {aes[str(sz)]['median_ms']:.4f} ms", flush=True)
    results["raw_aes256gcm"] = aes
    seal_1m = results["sizes"]["1048576"]["seal"]["median_ms"]
    aes_1m = aes["1048576"]["median_ms"]
    results["t9_ratio_1mib"] = {
        "seal_obj_per_s_from_median": 1000/seal_1m, "aes_obj_per_s_from_median": 1000/aes_1m,
        "seal_throughput_as_pct_of_aes": 100*(1000/seal_1m)/(1000/aes_1m),
        "note": "Ratio of throughputs derived from medians; F8 Phase 2 reported seal 27.9 obj/s vs AES 5232.5 obj/s = 0.53%.",
    }
    (HERE / "raw_results.json").write_text(json.dumps(results, indent=2))
    print("WROTE raw_results.json", flush=True)

if __name__ == "__main__":
    main()
