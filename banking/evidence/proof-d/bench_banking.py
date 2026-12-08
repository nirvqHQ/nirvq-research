#!/usr/bin/env python3
"""Proof D (Track 26) measurements — NIRVQ-Banking paper.

Real NIRVQ code, REAL-KEM backend (RealKemBackend -> nirvq.kem._load_oqs,
prebuilt liboqs only; never bare `import oqs` as the loading path).
Run with: ~/workspace/nirvq-prod-verify/nirvq-system-main/.venv/bin/python bench_banking.py <run_label>
Outputs raw_timings_<run_label>.csv and raw_results_<run_label>.json alongside this file.

Profile: VAULT (slot_map 0x07, slots 1+2+3: ML-KEM-768 + HQC-192 + anchor).
Sizes: 1024, 16384, 262144, 1048576 bytes (Ethereum Proof D sizes plus the
1 MiB banking-archive size required by this track; >=10 reps per cell).
Warm-up: 2 unrecorded iterations per operation per size.
Timer: time.perf_counter_ns around the single operation.
Payload: random.Random(20261208).randbytes(size) per size (deterministic).
"""
import csv, json, os, platform, random, statistics, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = Path("/home/hatch/workspace/nirvq-prod-verify/nirvq-system-main")
sys.path.insert(0, str(REPO / "src"))

from nirvq.envelope import seal, open_envelope, parse_envelope
from nirvq.keyservice import EpochStore, KeyService, LiveRegistry
from nirvq.kem import HQC_192, ML_KEM_768, RealKemBackend, liboqs_version
from nirvq.passport.chain import PassportChain
from nirvq.rewrap import rewrap, verify_successor
import cryptography

SIZES = [1024, 16384, 262144, 1048576]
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
    label = sys.argv[1] if len(sys.argv) > 1 else "run1"
    env_info = {
        "run_label": label,
        "cpu_model": cpu_model(), "nproc": os.cpu_count(),
        "loadavg_start": list(os.getloadavg()),
        "python_version": platform.python_version(),
        "python_full": sys.version, "platform": platform.platform(),
        "liboqs_version": liboqs_version(), "cryptography_version": cryptography.__version__,
        "backend": "RealKemBackend (liboqs, ML-KEM-768 + HQC-192)",
        "profile": PROFILE, "sizes": SIZES, "reps_per_cell": REPS, "warmup_per_cell": WARMUP,
        "timer": "time.perf_counter_ns", "single_threaded": True,
        "payload": "random.Random(20261208).randbytes(size) per size",
        "mlkem768_ct_len": ML_KEM_768.ct_len, "hqc192_ct_len": HQC_192.ct_len,
        "hqc192_name": HQC_192.name,
    }
    backend = RealKemBackend()
    env_info["backend_label"] = backend.backend_label

    ks = KeyService(EpochStore(backend))
    ks.store.create_epoch(1)
    ks.store.create_epoch(2)
    registry = LiveRegistry()

    rng = random.Random(20261208)
    payloads = {sz: rng.randbytes(sz) for sz in SIZES}

    rows, summary, breakdown = [], {}, None

    for size in SIZES:
        body = payloads[size]
        for _ in range(WARMUP):
            e = seal(ks, PROFILE, body, 1)
            assert open_envelope(ks, e) == body
            _ = rewrap(ks, registry, e, 2)

        cell = {"payload_bytes": size}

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

        if breakdown is None:
            p = parse_envelope(env)
            framed = lambda b: len(b) + 4  # u32be length prefix + field
            breakdown = {
                "magic_plus_version_unframed": 6,
                "profile_framed": framed(p.profile.encode("ascii")),
                "slot_map_framed": framed(bytes([p.slot_map])),
                "object_id_framed": framed(p.object_id),
                "epochs_framed_total": sum(framed(v) for v in p.epochs.values()),
                "ct_1_mlkem768_framed": framed(p.cts[1]),
                "ct_2_hqc192_framed": framed(p.cts[2]),
                "anchor_commitment_framed": framed(p.anchor_commitment),
                "params_framed_total": sum(framed(v) for v in p.params.values()),
                "param_values": {str(k): v.decode("ascii") for k, v in p.params.items()},
                "nonce_b_framed": framed(p.nonce_b),
                "stub_framed": framed(p.stub),
                "wrapped_dek_framed": framed(p.wrapped_dek),
                "body_ciphertext_framing_plus_gcm_tag": (len(p.body_ciphertext) - size) + 4,
                "body_digest_framed": framed(p.body_digest),
                "header_hash_framed": framed(p.header_hash),
                "tag_framed": framed(p.tag),
                "slot4_annex_len": 0 if p.slot4_annex is None else len(p.slot4_annex),
                "ct_1_raw_len": len(p.cts[1]), "ct_2_raw_len": len(p.cts[2]),
                "body_ciphertext_raw_len_at_this_size": len(p.body_ciphertext),
            }
            breakdown["overhead_sum_from_fields"] = (
                breakdown["magic_plus_version_unframed"] + breakdown["profile_framed"]
                + breakdown["slot_map_framed"] + breakdown["object_id_framed"]
                + breakdown["epochs_framed_total"] + breakdown["ct_1_mlkem768_framed"]
                + breakdown["ct_2_hqc192_framed"] + breakdown["anchor_commitment_framed"]
                + breakdown["params_framed_total"] + breakdown["nonce_b_framed"]
                + breakdown["stub_framed"] + breakdown["wrapped_dek_framed"]
                + breakdown["body_ciphertext_framing_plus_gcm_tag"]
                + breakdown["body_digest_framed"] + breakdown["header_hash_framed"]
                + breakdown["tag_framed"] + breakdown["slot4_annex_len"])
            assert breakdown["overhead_sum_from_fields"] == cell["overhead_bytes"], breakdown

        envs = [seal(ks, PROFILE, body, 1) for _ in range(REPS)]
        open_ms = []
        for rep, e in enumerate(envs):
            t0 = time.perf_counter_ns(); out = open_envelope(ks, e); dt = time.perf_counter_ns() - t0
            assert out == body
            ms = dt / 1e6; open_ms.append(ms)
            rows.append({"payload_bytes": size, "operation": "open", "rep": rep, "latency_ns": dt, "latency_ms": round(ms, 4), "envelope_bytes": len(e), "passport_entry_json_bytes": ""})
        cell["open"] = stats(open_ms)

        srcs = [seal(ks, PROFILE, body, 1) for _ in range(REPS)]
        rw_ms, succ_lens = [], []
        for rep, e in enumerate(srcs):
            registry.register(parse_envelope(e).object_id, 1)
            t0 = time.perf_counter_ns(); succ = rewrap(ks, registry, e, 2); dt = time.perf_counter_ns() - t0
            ms = dt / 1e6; rw_ms.append(ms); succ_lens.append(len(succ))
            rows.append({"payload_bytes": size, "operation": "rewrap", "rep": rep, "latency_ns": dt, "latency_ms": round(ms, 4), "envelope_bytes": len(succ), "passport_entry_json_bytes": ""})
            assert verify_successor(ks, e, succ, 2)
            assert open_envelope(ks, succ) == body
        cell["rewrap"] = stats(rw_ms)
        cell["successor_envelope_bytes"] = succ_lens[0]
        assert len(set(succ_lens)) == 1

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
        assert len(set(pp_sizes)) == 1
        summary[str(size)] = cell
        print(size, json.dumps(cell), flush=True)

    env_info["loadavg_end"] = list(os.getloadavg())
    csv_path = HERE / f"raw_timings_{label}.csv"
    json_path = HERE / f"raw_results_{label}.json"
    with open(csv_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["payload_bytes", "operation", "rep", "latency_ns", "latency_ms", "envelope_bytes", "passport_entry_json_bytes"])
        w.writeheader(); w.writerows(rows)
    with open(json_path, "w") as f:
        json.dump({"environment": env_info, "overhead_breakdown": breakdown, "summary": summary, "raw_rows": rows}, f, indent=2)
    print("WROTE", csv_path, json_path, flush=True)

if __name__ == "__main__":
    main()
