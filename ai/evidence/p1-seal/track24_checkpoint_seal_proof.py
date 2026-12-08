#!/usr/bin/env python3
"""TRACK 24 — MODEL-CHECKPOINT SEAL PROOF (executed evidence).

Seals a SYNTHETIC model-checkpoint archive under the NIRVQ production
wired sealing service (WiredSealingService, F1 threshold key backend,
REAL-KEM liboqs backend), opens it back, asserts byte-identical
plaintext, then verifies the object's Passport / transparency-log
chain two ways:
  (a) in-process: svc.verify_from_log()  (F2 ThirdPartyVerifier), and
  (b) operator-absent: svc.export_verification_bundle() followed by a
      SEPARATE PROCESS running only
      ``python -m nirvq.passport.verify_from_log`` over the exported
      bundle files (log + public keys + registry + seal envelope).

SAFETY / SYNTHETIC PAYLOAD: the checkpoint archive is FABRICATED in
this script. It contains:
  - manifest.json — an invented training-run record (run name,
    hyperparameters, token counts), and
  - tensors/*.bin — "tensors" in a trivial container format
    (JSON header line + payload bytes) whose payload bytes are drawn
    from a FIXED-SEED PRNG (seed 20261208). They are random bytes
    shaped like tensors, NOT real weights: no model was trained, no
    real data was used, and the bytes encode nothing.
Total plaintext is ~120 KB (asserted in the 50-200 KB band).

Run (from the NIRVQ tree root, repo venv):
    .venv/bin/python <track24>/track24_checkpoint_seal_proof.py
All state (object store DB, Passport log, bundle) is written inside
the track24 directory next to this script.
"""

import hashlib
import io
import json
import os
import random
import subprocess
import sys
import tarfile
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = Path.home() / "workspace" / "nirvq-prod-verify" / "nirvq-system-main"
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "workstreams" / "W3-rewrap-mlc1" / "sim"))

# ----------------------------------------------------------------------
# Synthetic checkpoint fabrication. Fixed PRNG seed => the artefact is
# byte-reproducible from this script alone; nothing is trained data.
# ----------------------------------------------------------------------
PRNG_SEED = 20261208

# (tensor name, dtype, shape) — invented architecture, invented shapes.
# Payload sizes are budgeted so the whole archive lands in 50-200 KB.
TENSOR_SPECS = [
    ("embed_tokens.weight", "float16", [2048, 16]),
    ("layers.0.attn.q_proj.weight", "float32", [32, 32]),
    ("layers.0.attn.k_proj.weight", "float32", [32, 32]),
    ("layers.0.attn.v_proj.weight", "float32", [32, 32]),
    ("layers.0.attn.o_proj.weight", "float32", [32, 32]),
    ("layers.0.mlp.up_proj.weight", "float32", [32, 64]),
    ("layers.0.mlp.down_proj.weight", "float32", [64, 32]),
    ("layers.1.attn.q_proj.weight", "float32", [32, 32]),
    ("layers.1.mlp.up_proj.weight", "float32", [32, 64]),
    ("final_norm.weight", "float32", [32]),
    ("lm_head.weight", "float16", [2048, 8]),
]

DTYPE_SIZES = {"float32": 4, "float16": 2, "bfloat16": 2, "int8": 1}


def _numel(shape):
    n = 1
    for d in shape:
        n *= d
    return n


def build_tensor_container(name, dtype, shape, rng):
    """Trivial container: one JSON header line, then raw payload bytes.

    Payload bytes are PRNG output standing in for weight values; the
    header records the invented dtype/shape so the file is
    checkpoint-shaped without containing any real weights.
    """
    nbytes = _numel(shape) * DTYPE_SIZES[dtype]
    header = json.dumps(
        {"tensor": name, "dtype": dtype, "shape": shape,
         "payload_bytes": nbytes,
         "note": "SYNTHETIC — PRNG bytes, not trained weights"},
        sort_keys=True).encode("utf-8") + b"\n"
    return header + rng.randbytes(nbytes)


def build_manifest(tensor_entries):
    return {
        "format": "nirvq-synthetic-checkpoint/1",
        "synthetic": True,
        "warning": ("FABRICATED checkpoint-shaped artefact for the NIRVQ "
                    "AI paper, Track 24. No real model, no real weights, "
                    "no real training data. Tensor payloads are "
                    "fixed-seed PRNG bytes."),
        "run": {
            "run_name": "synthetic-run-track24-llama-ish-tiny",
            "run_id": "run_20261208_track24_synthetic",
            "framework": "synthetic-fixture (no framework)",
            "started_utc": "2026-12-08T00:00:00Z",
            "finished_utc": "2026-12-08T00:00:01Z",
            "status": "fabricated-fixture",
        },
        "model": {
            "architecture": "invented-tiny-transformer",
            "num_layers": 2,
            "hidden_size": 32,
            "vocab_size": 2048,
            "parameter_count_claimed": sum(
                _numel(s) for _, _, s in TENSOR_SPECS),
        },
        "hyperparameters": {
            "optimizer": "adamw",
            "learning_rate": 0.0003,
            "weight_decay": 0.1,
            "batch_size": 8,
            "gradient_accumulation_steps": 4,
            "max_steps": 1000,
            "warmup_steps": 25,
            "lr_scheduler": "cosine",
            "precision": "float32",
            "seed": PRNG_SEED,
        },
        "data": {
            "dataset_name": "synthetic-none",
            "train_tokens": 123456789,
            "eval_tokens": 1234567,
            "tokens_seen_total": 124691356,
            "note": "Invented counts; no dataset exists.",
        },
        "checkpoint": {
            "step": 1000,
            "global_step": 1000,
            "tensors": tensor_entries,
        },
    }


def build_checkpoint_archive():
    """Return (tar_bytes, description_dict)."""
    rng = random.Random(PRNG_SEED)
    tensor_entries = []
    members = []  # (arcname, bytes)
    for name, dtype, shape in TENSOR_SPECS:
        blob = build_tensor_container(name, dtype, shape, rng)
        arcname = "tensors/" + name.replace(".", "_") + ".bin"
        members.append((arcname, blob))
        tensor_entries.append({
            "name": name, "file": arcname, "dtype": dtype,
            "shape": shape, "numel": _numel(shape),
            "container_bytes": len(blob),
            "container_sha256": hashlib.sha256(blob).hexdigest(),
        })
    manifest = build_manifest(tensor_entries)
    manifest_bytes = json.dumps(
        manifest, indent=2, sort_keys=True).encode("utf-8")
    members.insert(0, ("manifest.json", manifest_bytes))

    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w") as tf:
        for arcname, data in members:
            info = tarfile.TarInfo(arcname)
            info.size = len(data)
            info.mtime = 0  # deterministic archive bytes
            info.mode = 0o644
            tf.addfile(info, io.BytesIO(data))
    tar_bytes = buf.getvalue()
    description = {
        "artefact": "synthetic model-checkpoint archive (uncompressed tar)",
        "synthetic": True,
        "prng_seed": PRNG_SEED,
        "manifest_file": "manifest.json",
        "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
        "manifest_bytes": len(manifest_bytes),
        "members": [{"file": a, "bytes": len(d),
                     "sha256": hashlib.sha256(d).hexdigest()}
                    for a, d in members],
        "total_plaintext_bytes": len(tar_bytes),
        "total_plaintext_sha256": hashlib.sha256(tar_bytes).hexdigest(),
    }
    return tar_bytes, description


# ----------------------------------------------------------------------
# Track state (all inside track24/)
# ----------------------------------------------------------------------
STORE_DIR = HERE / "store"
DB_PATH = STORE_DIR / "track24.db"
LOG_PATH = STORE_DIR / "track24.log.jsonl"
BUNDLE_DIR = HERE / "bundle"
PLAINTEXT_PATH = HERE / "synthetic_checkpoint.tar"
DESCRIPTION_PATH = HERE / "payload_description.json"
ENVELOPE_PATH = HERE / "sealed_envelope.bin"


def _reset_track_files() -> None:
    STORE_DIR.mkdir(parents=True, exist_ok=True)
    for p in (DB_PATH, Path(str(DB_PATH) + ".commit"),
              Path(str(DB_PATH) + ".lock"), Path(str(DB_PATH) + "-wal"),
              Path(str(DB_PATH) + "-shm"), LOG_PATH,
              Path(str(LOG_PATH) + ".lock"), ENVELOPE_PATH):
        try:
            p.unlink()
        except FileNotFoundError:
            pass


def main() -> int:
    from nirvq.beacon import BeaconClient, BeaconService
    from nirvq.beacon_clock import ManualClock
    from nirvq.beacon_sig import MlDsa87Signer
    from nirvq_f7.wired import (
        FEED_CONST_TEXT,
        FEED_CONST_VERSION,
        WiredSealingService,
        make_feed_fixture,
    )

    results = []

    def step(name, ok, detail=""):
        results.append((name, ok))
        print(f"[{'PASS' if ok else 'FAIL'}] {name}"
              + (f" — {detail}" if detail else ""))
        return ok

    try:
        _reset_track_files()

        # Step 0 — fabricate the synthetic checkpoint archive and
        # self-check its shape (tar parses, manifest present, tensor
        # containers present, size inside the 50-200 KB band).
        body, description = build_checkpoint_archive()
        PLAINTEXT_PATH.write_bytes(body)
        DESCRIPTION_PATH.write_text(
            json.dumps(description, indent=2, sort_keys=True) + "\n")
        with tarfile.open(fileobj=io.BytesIO(body), mode="r:") as tf:
            names = tf.getnames()
        ok = ("manifest.json" in names
              and sum(1 for n in names if n.startswith("tensors/"))
              == len(TENSOR_SPECS)
              and 50_000 <= len(body) <= 200_000)
        print(f"checkpoint archive members: {names}")
        print(f"payload description: {DESCRIPTION_PATH}")
        step("0-synthetic-checkpoint-shape", ok,
             f"{len(names)} tar members ({len(TENSOR_SPECS)} tensor "
             f"containers + manifest), {len(body)} B in 50-200 KB band")
        print(f"plaintext archive: {PLAINTEXT_PATH} ({len(body)} B)")
        print(f"plaintext sha256: {hashlib.sha256(body).hexdigest()}")

        # Beacon (F3) + feed (F4) fixtures exactly as the tree's own
        # seed-archive demo constructs them.
        start = int(time.time())
        clock = ManualClock(start)
        signer = MlDsa87Signer.generate()
        beacon = BeaconService(
            signer, clock, genesis_ts=start,
            constitution_version=FEED_CONST_VERSION,
            constitution_text=FEED_CONST_TEXT, epoch_set=(1,))
        covenant = beacon.issue_covenant()
        client = BeaconClient(beacon.public_key, FEED_CONST_VERSION,
                              beacon.constitution_hash, clock,
                              held_covenant=covenant)
        feed, _privs = make_feed_fixture()

        # Step 1 — construct the production wired service: real KEM
        # backend (default RealKemBackend) + F1 threshold key backend.
        svc = WiredSealingService(
            str(DB_PATH), key_backend="threshold",
            passport_log_path=str(LOG_PATH),
            beacon_client=client, feed=feed)
        print(f"backend: {svc.backend_label}")
        print(f"key backend: {svc.key_backend_label}")
        print(f"store: {DB_PATH}")
        print(f"passport log: {LOG_PATH}")
        step("1-service-constructed-real-kem-threshold",
             "REAL-KEM" in svc.backend_label
             and svc.key_backend == "threshold",
             f"backend_label={svc.backend_label!r}")

        # Step 2 — create epoch 1 (F1 threshold DKG).
        e1 = svc.create_epoch(1)
        step("2-create-threshold-epoch-1", e1["status"] == "ACTIVE",
             f"status={e1['status']}; detail={e1['detail']}")

        # Step 3 — beacon gate: heartbeat, then seal is allowed.
        hb = beacon.emit_heartbeat()
        accepted, _why = client.accept_heartbeat(hb)
        allowed, reason, _policy = svc.may_seal()
        step("3-beacon-heartbeat-accepted-may-seal", accepted and allowed,
             f"heartbeat accepted={accepted}, may_seal=({allowed}, {reason})")

        # Step 4 — SEAL the synthetic checkpoint archive (profile
        # VAULT: ML-KEM-768 + HQC-192 per PROFILE_FAMILIES).
        sealed = svc.seal_object(body, "VAULT", 1,
                                 label="model-checkpoint-track24",
                                 chain="ai")
        oid = sealed["object_id"]
        print(f"sealed object metadata: {json.dumps(sealed, indent=2)}")
        env_bytes = svc.get_object_envelope(oid, 1)
        ENVELOPE_PATH.write_bytes(env_bytes)
        print(f"sealed envelope: {ENVELOPE_PATH} ({len(env_bytes)} B)")
        print(f"envelope sha256: {hashlib.sha256(env_bytes).hexdigest()}")
        step("4-seal-checkpoint-vault-epoch-1", bool(oid),
             f"object_id={oid}, envelope_bytes={sealed['envelope_bytes']}, "
             f"body_digest={sealed['body_digest'][:32]}…")

        # Step 5 — OPEN it back; byte-identical assertion.
        opened = svc.open_object(oid)
        identical = opened == body
        step("5-open-byte-identical", identical,
             f"opened {len(opened)} B, plaintext {len(body)} B, "
             f"equal={identical}, opened sha256="
             f"{hashlib.sha256(opened).hexdigest()}")
        assert identical, "OPENED PLAINTEXT != SEALED PLAINTEXT"

        # Step 6 — in-process Passport verification from the log alone
        # (F2 ThirdPartyVerifier via the wired service).
        svc.flush_passport_log()
        verdict = svc.verify_from_log(oid)
        print("verify_from_log verdict (in-process, F2 ThirdPartyVerifier):")
        print(json.dumps(verdict, indent=2))
        evaluated = {k: v for k, v in verdict["steps"].items()
                     if v != "NOT-EVALUATED"}
        step("6-verify-from-log-verified-local",
             verdict["verdict"] == "VERIFIED-LOCAL"
             and "UNANCHORED" in verdict["labels"]
             and "LOCAL LOG" in verdict["labels"],
             f"verdict={verdict['verdict']}, labels={verdict['labels']}, "
             f"evaluated steps={sorted(evaluated)}")

        # Step 7 — operator-absent verification: export the bundle,
        # then run F2's standalone verify CLI in a SEPARATE PROCESS
        # with only the bundle files.
        bundle = svc.export_verification_bundle(str(BUNDLE_DIR), [oid])
        print(f"bundle: {json.dumps(bundle, indent=2)}")
        env = dict(os.environ)
        env["PYTHONPATH"] = str(REPO / "src")
        proc = subprocess.run(
            [sys.executable, "-m", "nirvq.passport.verify_from_log",
             "--log", bundle["log"], "--keys", bundle["keys"],
             "--envelope", bundle["envelopes"][oid],
             "--registry", bundle["registry"]],
            capture_output=True, text=True, env=env, timeout=300)
        print("standalone verifier stdout:")
        print(proc.stdout)
        if proc.stderr.strip():
            print("standalone verifier stderr:")
            print(proc.stderr)
        print(f"standalone verifier exit code: {proc.returncode}")
        raw = proc.stdout
        out = json.loads(raw[raw.index("{"):]) if "{" in raw else {}
        print(f"standalone verifier verdict field: {out.get('verdict')!r}")
        step("7-standalone-bundle-verify-verified",
             proc.returncode == 0 and out.get("verdict") == "VERIFIED",
             f"separate process, bundle files only: exit "
             f"{proc.returncode}, verdict {out.get('verdict')!r}")

        svc.close()
    except Exception:
        traceback.print_exc()
        print("[FAIL] track24 aborted with exception")
        return 1

    passed = sum(1 for _, ok in results if ok)
    print(f"\n{passed}/{len(results)} steps PASS")
    if passed == len(results):
        print("TRACK24 RESULT: ALL STEPS PASS")
        return 0
    print("TRACK24 RESULT: FAIL")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
