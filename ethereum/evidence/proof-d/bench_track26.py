#!/usr/bin/env python3
"""Track 26 Proof (d) measurements — NIRVQ real code, REAL-KEM backend.
Run with: ~/workspace/nirvq-prod-verify/nirvq-system-main/.venv/bin/python bench_track26.py
Outputs raw_timings.csv and raw_results.json alongside this file.
Profile: VAULT (slot_map 0x07, slots 1+2+3: ML-KEM-768 + HQC-192 + anchor).
Sizes: 1024, 16384, 262144 bytes. Warm-up: 2 unrecorded iterations per
operation per size. Timed repetitions: 10 per cell (>=7 required).
"""
import csv, json, os, platform, statistics, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = Path("/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main")
sys.path.insert(0, str(REPO / "src"))

from nirvq.envelope import seal, open_envelope, parse_envelope
from nirvq.keyservice import EpochStore, KeyService, LiveRegistry
from nirvq.kem import RealKemBackend, liboqs_version
from nirvq.passport.chain import PassportChain
from nirvq.rewrap import rewrap
import cryptography

SIZES = [1024, 16384, 262144]
REPS = 10
WARMUP = 2
PROFILE = "VAULT"
MASTER = bytes(range(32))  # fixed test-only Passport master key (not a secret)

def stats(vals_ms):
    return {"n": len(vals_ms), "median_ms": round(statistics.median(vals_ms), 4),
            "min_ms": round(min(vals_ms), 4), "max_ms": round(max(vals_ms), 4),
            "mean_ms": round(statistics.fmean(vals_ms), 4)}

def cpu_model():
    for line in open("/proc/cpuinfo"):
        if line.startswith("model name"):
            return line.split(":", 1)[1].strip()
    return "unknown"

def main():
    env_info = {
        "cpu_model": cpu_model(), "nproc": os.cpu_count(),
        "python_version": platform.python_version(),
        "python_full": sys.version, "platform": platform.platform(),
        "liboqs_version": liboqs_version(), "cryptography_version": cryptography.__version__,
        "backend": "RealKemBackend (liboqs, ML-KEM-768 + HQC-3/HQC-192)",
        "profile": PROFILE, "reps_per_cell": REPS, "warmup_per_cell": WARMUP,
        "timer": "time.perf_counter_ns", "single_threaded": True,
    }
    try:
        import oqs
        env_info["liboqs_python"] = "0.16.0.2 (pip list)"
    except Exception:
        pass

    ks = KeyService(EpochStore(RealKemBackend()))
    ks.store.create_epoch(1)
    ks.store.create_epoch(2)
    registry = LiveRegistry()

    rows = []       # raw CSV rows
    summary = {}

    for size in SIZES:
        body = os.urandom(size)  # synthetic test data, generated once per size, reused
        # ---- warm-up (unrecorded) ----
        for _ in range(WARMUP):
            e = seal(ks, PROFILE, body, 1)
            assert open_envelope(ks, e) == body
            _ = rewrap(ks, registry, e, 2)

        cell = {"payload_bytes": size}

        # ---- seal ----
        seal_ms, env_lens = [], []
        for rep in range(REPS):
            t0 = time.perf_counter_ns(); env = seal(ks, PROFILE, body, 1); dt = time.perf_counter_ns() - t0
            ms = dt / 1e6; seal_ms.append(ms); env_lens.append(len(env))
            rows.append({"payload_bytes": size, "operation": "seal", "rep": rep, "latency_ns": dt, "latency_ms": round(ms, 4), "envelope_bytes": len(env), "passport_entry_json_bytes": ""})
        cell["seal"] = stats(seal_ms)
        cell["envelope_bytes"] = env_lens[0]
        assert len(set(env_lens)) == 1, "envelope size must be constant per size"
        cell["overhead_bytes"] = env_lens[0] - size
        cell["overhead_pct_of_payload"] = round(100 * (env_lens[0] - size) / size, 4)

        # ---- open (pre-sealed envelopes, untimed sealing) ----
        envs = [seal(ks, PROFILE, body, 1) for _ in range(REPS)]
        open_ms = []
        for rep, e in enumerate(envs):
            t0 = time.perf_counter_ns(); out = open_envelope(ks, e); dt = time.perf_counter_ns() - t0
            assert out == body
            ms = dt / 1e6; open_ms.append(ms)
            rows.append({"payload_bytes": size, "operation": "open", "rep": rep, "latency_ns": dt, "latency_ms": round(ms, 4), "envelope_bytes": len(e), "passport_entry_json_bytes": ""})
        cell["open"] = stats(open_ms)

        # ---- re-wrap (epoch 1 -> epoch 2, header-only) ----
        srcs = [seal(ks, PROFILE, body, 1) for _ in range(REPS)]
        rw_ms, succ_lens = [], []
        for rep, e in enumerate(srcs):
            t0 = time.perf_counter_ns(); succ = rewrap(ks, registry, e, 2); dt = time.perf_counter_ns() - t0
            ms = dt / 1e6; rw_ms.append(ms); succ_lens.append(len(succ))
            rows.append({"payload_bytes": size, "operation": "rewrap", "rep": rep, "latency_ns": dt, "latency_ms": round(ms, 4), "envelope_bytes": len(succ), "passport_entry_json_bytes": ""})
            assert open_envelope(ks, succ) == body
        cell["rewrap"] = stats(rw_ms)
        cell["successor_envelope_bytes"] = succ_lens[0]

        # ---- Passport size (one 'seal' entry per envelope, fresh chain) ----
        pp_sizes = []
        for rep, e in enumerate(envs):
            parsed = parse_envelope(e)
            chain = PassportChain(MASTER, parsed.object_id)
            entry = chain.append("seal", parsed.header_hash, 1)
            js = len(json.dumps(entry.to_dict(), sort_keys=True).encode("utf-8"))
            pp_sizes.append(js)
            rows.append({"payload_bytes": size, "operation": "passport_seal_entry_size", "rep": rep, "latency_ns": "", "latency_ms": "", "envelope_bytes": len(e), "passport_entry_json_bytes": js})
        cell["passport_stub_bytes_in_envelope"] = 32
        cell["passport_seal_entry_json_bytes"] = pp_sizes[0]
        cell["passport_seal_entry_json_bytes_all"] = pp_sizes
        assert len(set(pp_sizes)) == 1
        summary[str(size)] = cell
        print(size, cell, flush=True)

    with open(HERE / "raw_timings.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["payload_bytes", "operation", "rep", "latency_ns", "latency_ms", "envelope_bytes", "passport_entry_json_bytes"])
        w.writeheader(); w.writerows(rows)
    with open(HERE / "raw_results.json", "w") as f:
        json.dump({"environment": env_info, "summary": summary, "raw_rows": rows}, f, indent=2)
    print("WROTE", HERE / "raw_timings.csv", HERE / "raw_results.json")

if __name__ == "__main__":
    main()
