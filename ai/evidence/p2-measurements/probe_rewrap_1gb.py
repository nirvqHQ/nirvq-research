#!/usr/bin/env python3
"""Track 25 supplementary probe: can rewrap() at 1 GiB complete at all
on this machine with a memory-lean caller?

Context: in benchmark_cap_lifted.py the 1 GiB run completed seal
(10,599 ms) and open (4,224 ms) but the process was OOM-killed
(exit 137) during the rewrap phase, when the harness simultaneously
held the 1 GiB reference payload, the predecessor envelope and the
successor envelope (peak RSS 4,120 MiB and rising).

This probe minimises harness-held copies: the payload is hashed and
dropped after sealing; correctness is verified by SHA-256 of the
opened successor instead of a bytes comparison against a held copy.
Caps are lifted in-process only, exactly as in
benchmark_cap_lifted.py. Result -> cap_lifted/rewrap_1gb_probe.json.
"""
import gc, hashlib, json, resource, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
TREE = Path.home() / "workspace/nirvq-prod-verify/nirvq-system-main"
sys.path.insert(0, str(TREE / "src"))

import nirvq.envelope as envelope_mod
envelope_mod.MAX_BODY_BYTES = 2 * 1024 * 1024 * 1024
envelope_mod.MAX_ENVELOPE_BYTES = 4 * 1024 * 1024 * 1024

from nirvq.envelope import open_envelope, parse_envelope, seal
from nirvq.kem import RealKemBackend, liboqs_version
from nirvq.keyservice import EpochStore, KeyService, LiveRegistry
from nirvq.rewrap import rewrap, verify_successor

def peak_rss_mb():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0

def timed(fn):
    t0 = time.perf_counter_ns(); out = fn(); t1 = time.perf_counter_ns()
    return out, (t1 - t0) / 1e6

result = {"payload_bytes": 1073741824, "probe": "lean rewrap-only retry after OOM kill in benchmark_cap_lifted run"}
backend = RealKemBackend()
result["backend_label"] = backend.backend_label
result["liboqs_version"] = liboqs_version()
store = EpochStore(backend); ks = KeyService(store); registry = LiveRegistry()
store.create_epoch(1); store.create_epoch(2)

import os, random
rng = random.Random(20261208)
block = rng.randbytes(1048576)
body = (block * 1024)[:1073741824]
del block
digest = hashlib.sha256(body).hexdigest()
result["payload_sha256"] = digest
print(f"payload built, peak RSS {peak_rss_mb():.0f} MiB", flush=True)

pred, seal_ms = timed(lambda: seal(ks, "VAULT", body, 1))
result["seal_ms_single"] = seal_ms
result["envelope_bytes"] = len(pred)
result["overhead_bytes"] = len(pred) - 1073741824
print(f"sealed in {seal_ms:.1f} ms, envelope {len(pred)} B, peak RSS {peak_rss_mb():.0f} MiB", flush=True)
del body; gc.collect()
print(f"payload dropped, peak RSS {peak_rss_mb():.0f} MiB", flush=True)

registry.register(parse_envelope(pred).object_id, 1)
new, rewrap_ms = timed(lambda: rewrap(ks, registry, pred, 2))
result["rewrap_ms_single"] = rewrap_ms
result["rewrap_envelope_bytes"] = len(new)
print(f"rewrapped in {rewrap_ms:.1f} ms, peak RSS {peak_rss_mb():.0f} MiB", flush=True)
assert verify_successor(ks, pred, new, 2)
del pred; gc.collect()

out, open_ms = timed(lambda: open_envelope(ks, new))
result["open_successor_ms_single"] = open_ms
ok = hashlib.sha256(out).hexdigest() == digest
result["successor_open_sha256_matches"] = ok
print(f"successor opened in {open_ms:.1f} ms, sha256 match: {ok}, peak RSS {peak_rss_mb():.0f} MiB", flush=True)
assert ok
result["status"] = "complete"
result["peak_rss_mb"] = peak_rss_mb()
(HERE / "cap_lifted" / "rewrap_1gb_probe.json").write_text(json.dumps(result, indent=2))
print("WROTE cap_lifted/rewrap_1gb_probe.json", flush=True)
