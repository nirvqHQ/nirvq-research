#!/usr/bin/env python3
"""Track 25 SUPPLEMENTARY experiment — NOT the as-shipped configuration.

The production tree caps seal() bodies at MAX_BODY_BYTES = 16 MiB and
parse_envelope() input at MAX_ENVELOPE_BYTES = 64 MiB
(src/nirvq/envelope.py:83-84, DD25-E1). To measure how the envelope
machinery itself (AES-256-GCM body + ML-KEM-768/HQC-192 wrap + rewrap)
scales at 100 MiB / 1 GiB, this script raises those two module
constants IN-PROCESS ONLY. The tree on disk is not modified; the
KeyService/KEM/rewrap code paths are the tree's own. Results are
written to cap_lifted/raw_results.json, kept separate from the
as-shipped measurements in ../raw_results.json.

Also patches random.Random.randbytes for n > 2^27 bytes: CPython's
randbytes(1 GiB) raises OverflowError (getrandbits count exceeds a C
int). Large payloads are built by repeating a 1 MiB random block —
size is what matters for AES-GCM/envelope timing.
"""
import random, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # for `import benchmark`

import benchmark  # noqa: E402  (track25/benchmark.py; imports the tree itself)

# --- in-process cap lift (supplementary configuration only) ---
import nirvq.envelope as envelope_mod  # noqa: E402
_orig_body_cap = envelope_mod.MAX_BODY_BYTES
_orig_env_cap = envelope_mod.MAX_ENVELOPE_BYTES
envelope_mod.MAX_BODY_BYTES = 2 * 1024 * 1024 * 1024       # 2 GiB
envelope_mod.MAX_ENVELOPE_BYTES = 4 * 1024 * 1024 * 1024   # 4 GiB
print(f"SUPPLEMENTARY: MAX_BODY_BYTES {_orig_body_cap} -> {envelope_mod.MAX_BODY_BYTES}, "
      f"MAX_ENVELOPE_BYTES {_orig_env_cap} -> {envelope_mod.MAX_ENVELOPE_BYTES} (in-process only)", flush=True)

# --- payload generation workaround for very large sizes ---
_orig_randbytes = random.Random.randbytes
def _randbytes_big(self, n):
    if n <= 128 * 1024 * 1024:
        return _orig_randbytes(self, n)
    block = _orig_randbytes(self, 1048576)
    reps = n // 1048576 + 1
    return (block * reps)[:n]
random.Random.randbytes = _randbytes_big

# --- redirect benchmark output to cap_lifted/ ---
outdir = HERE / "cap_lifted"
outdir.mkdir(exist_ok=True)
benchmark.HERE = outdir

if __name__ == "__main__":
    benchmark.main()
    # annotate the meta of the supplementary results
    import json
    p = outdir / "raw_results.json"
    data = json.loads(p.read_text())
    data["configuration"] = (
        "SUPPLEMENTARY, NON-PRODUCTION: nirvq.envelope MAX_BODY_BYTES and "
        "MAX_ENVELOPE_BYTES raised in-process only (16 MiB -> 2 GiB, "
        "64 MiB -> 4 GiB); tree on disk unmodified. Payloads >128 MiB are "
        "a repeated 1 MiB random block."
    )
    p.write_text(json.dumps(data, indent=2))
    print("annotated cap_lifted/raw_results.json", flush=True)
