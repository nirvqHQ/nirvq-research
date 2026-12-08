#!/usr/bin/env python3
"""Track 27 (Annex P-AI-5) builder - FINAL (v2) version.

History: v1 of this builder ran at 2026-12-08T02:51Z while Track 24 was
still executing in parallel: at that instant track24/ contained only its
proof script, so v1's manifest covered only the synthetic checkpoint
payload + programme manifest, and was stamped (preserved, superseded, in
track27/superseded-v1/). Track 24 then completed (8/8 PASS, EXIT_CODE 0).
This v2 builder therefore follows the primary instruction - use
track24's seal artefacts - and the FINAL ANCHOR-MANIFEST.json covers:

  1. Track 24 seal artefacts (read-only; hashes recomputed here):
     sealed_envelope.bin, bundle/envelope-<object_id>.bin,
     bundle/log.jsonl, store/track24.log.jsonl, bundle/keys.json,
     bundle/registry.json, synthetic_checkpoint.tar (the synthetic
     plaintext checkpoint), payload_description.json.
  2. anchor/synthetic_checkpoint_payload.json - Track 27's own fully
     synthetic, deterministic checkpoint payload (hash chain; no real
     model/weights/data).
  3. anchor/programme_manifest.json - programme manifest generated here.

Evidence root: SHA256 over the concatenated raw 32-byte SHA-256 digests
of every file in 'files', in the listed order. The checkpoint block is
parsed from track24's Passport log; the Merkle root is NOT recomputed
with external code here - it is quoted from the checkpoint payload and
cross-checked: single-entry batch, so merkle_root == entry_hash ==
passport_head (Track 24 output.log).
"""
import hashlib, json, os
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ANCHOR_DIR = os.path.join(HERE, "anchor")
os.makedirs(ANCHOR_DIR, exist_ok=True)
AI_ROOT = os.path.expanduser("~/workspace/nirvq-ai-paper")
T24 = os.path.join(AI_ROOT, "track24")
OBJECT_ID = "22da5aeb81086506ae0996c1ce1a6bd6d0311065232789ba9e50febd73478c36"

def sha256_bytes(b): return hashlib.sha256(b).hexdigest()
def file_entry(path):
    with open(path, "rb") as f: data = f.read()
    return sha256_bytes(data), len(data)
def write_json(name, obj):
    p = os.path.join(ANCHOR_DIR, name)
    data = (json.dumps(obj, indent=2, sort_keys=False) + "\n").encode()
    with open(p, "wb") as f: f.write(data)
    return p, sha256_bytes(data), len(data)

# --- 1. Synthetic checkpoint payload (deterministic, identical to v1) ---
seed = hashlib.sha256(b"NIRVQ-AI-TRACK27-SYNTHETIC-CHECKPOINT-SEED-v1").digest()
chain, cur = [], seed
for i in range(16):
    cur = hashlib.sha256(cur + i.to_bytes(2, "big")).digest()
    chain.append(cur.hex())
payload = {
    "kind": "synthetic_checkpoint_payload",
    "paper": "NIRVQ-AI",
    "annex": "P-AI-5",
    "proof_track": 27,
    "synthetic": True,
    "real_model_or_weights": False,
    "description": "Fully synthetic AI checkpoint payload generated deterministically by track27_build_anchor_manifest.py for the OpenTimestamps anchoring demo. It contains no real model, no real weights and no real training data; its tensor_digest_chain is a SHA-256 hash chain from a fixed public seed string.",
    "seed_string": "NIRVQ-AI-TRACK27-SYNTHETIC-CHECKPOINT-SEED-v1",
    "seed_sha256": seed.hex(),
    "checkpoint_step": 1000,
    "tensor_block_count": 16,
    "tensor_digest_chain_sha256": chain,
    "chain_rule": "chain[0]=SHA256(seed_bytes || 0x0000); chain[i]=SHA256(chain[i-1]_bytes || i as 2-byte big-endian), i=1..15",
}
_, payload_sha, payload_bytes = write_json("synthetic_checkpoint_payload.json", payload)
print(f"synthetic_checkpoint_payload: sha256={payload_sha} bytes={payload_bytes}")

# --- 2. Track 24 checkpoint parsed from its Passport log ---
log_path = os.path.join(T24, "store", "track24.log.jsonl")
entries = [json.loads(l) for l in open(log_path)]
by_type = {e["type"]: e for e in entries}
ckpt = by_type["checkpoint"]; head = by_type["head_attestation"]; seal = by_type["passport_entry"]
cp = ckpt["payload"]
assert cp["merkle_root"] == cp["entry_hashes"][0] == seal["payload"]["entry_hash"]
assert seal["payload"]["object_id"] == OBJECT_ID
assert head["payload"]["head_hash"] == ckpt["log_hash"] and head["payload"]["head_index"] == ckpt["index"]
print(f"track24 checkpoint: index={ckpt['index']} signed={cp.get('signed')} valid_signers={cp.get('valid_signers')}")
print(f"  merkle_root_sha384={cp['merkle_root']}")
print(f"  [PASS] merkle_root == sole entry_hash == passport_head (single-entry batch)")
print(f"  [PASS] head_attestation index={head['index']} binds checkpoint log_hash={ckpt['log_hash']}")

# --- 3. Track 24 file hashes ---
t24_specs = [
    ("track24_passport_log_bundle", os.path.join(T24, "bundle", "log.jsonl")),
    ("track24_passport_log_store", os.path.join(T24, "store", "track24.log.jsonl")),
    ("track24_sealed_envelope", os.path.join(T24, "sealed_envelope.bin")),
    ("track24_bundle_envelope", sorted(__import__("glob").glob(os.path.join(T24, "bundle", "envelope-*.bin")))[0]),
    ("track24_bundle_keys", os.path.join(T24, "bundle", "keys.json")),
    ("track24_bundle_registry", os.path.join(T24, "bundle", "registry.json")),
    ("track24_synthetic_checkpoint_plaintext", os.path.join(T24, "synthetic_checkpoint.tar")),
    ("track24_payload_description", os.path.join(T24, "payload_description.json")),
]
files = {}
for name, p in t24_specs:
    s, b = file_entry(p)
    files[name] = {"path": os.path.relpath(p, AI_ROOT), "sha256": s, "bytes": b}
    print(f"  {name}: sha256={s} bytes={b}")
env_sha = files["track24_sealed_envelope"]["sha256"]
assert env_sha == "d7e799165d92a11ba7801837545668b1fdfb8dd5650670608384faa5f12f90a4", env_sha
assert files["track24_bundle_envelope"]["sha256"] == env_sha
assert files["track24_passport_log_bundle"]["sha256"] == files["track24_passport_log_store"]["sha256"]
assert files["track24_synthetic_checkpoint_plaintext"]["sha256"] == "31354026394e7a8eb16396662f1f42a5f99fa355b9fa4bb3680f7f943a0958ae"
print("[PASS] envelope SHA-256 matches Track 24 output.log value; bundle log == store log; plaintext SHA-256 matches payload_description.json")

# --- 4. Programme manifest ---
track_dirs = sorted(d for d in os.listdir(AI_ROOT) if d.startswith("track") and os.path.isdir(os.path.join(AI_ROOT, d)))
track_file_counts = {d: sum(len(f) for _, _, f in os.walk(os.path.join(AI_ROOT, d))) for d in track_dirs}
t24_files = sorted(os.path.relpath(os.path.join(r, fn), T24) for r, _, fs in os.walk(T24) for fn in fs)
programme = {
    "kind": "programme_manifest",
    "paper": "NIRVQ-AI",
    "annex": "P-AI-5",
    "proof_track": 27,
    "generated_by": "track27_build_anchor_manifest.py (final v2)",
    "description": "Programme manifest for the NIRVQ-AI paper proof programme as observed at final anchor-build time. Track 24 had completed by this time (8/8 PASS in its output.log), so its seal artefacts are covered by the anchor manifest.",
    "track_directories_present": track_dirs,
    "track_file_counts_at_build_time": track_file_counts,
    "track24_seal_artefacts_present": True,
    "track24_result": "ALL STEPS PASS (8/8), EXIT_CODE 0, per track24/output.log",
    "track24_object_id": OBJECT_ID,
    "track24_files_at_build_time": t24_files,
    "v1_note": "A v1 anchor built at 2026-12-08T02:51Z, while Track 24 was still running, covered only the synthetic payload + programme manifest; it was stamped and is preserved under track27/superseded-v1/. This v2 manifest supersedes it.",
}
_, prog_sha, prog_bytes = write_json("programme_manifest.json", programme)
print(f"programme_manifest: sha256={prog_sha} bytes={prog_bytes}")

# --- 5. Anchor manifest / evidence root (files in listed order) ---
files["track27_synthetic_checkpoint_payload"] = {"path": "track27/anchor/synthetic_checkpoint_payload.json", "sha256": payload_sha, "bytes": payload_bytes}
files["track27_programme_manifest"] = {"path": "track27/anchor/programme_manifest.json", "sha256": prog_sha, "bytes": prog_bytes}
evidence_root = hashlib.sha256(b"".join(bytes.fromhex(v["sha256"]) for v in files.values())).hexdigest()
manifest = {
    "purpose": "NIRVQ-AI paper Track 27 (Annex P-AI-5) - OpenTimestamps anchoring demo: existence anchor for this paper's demo evidence root, built over Track 24's completed seal artefacts",
    "run_utc": datetime.now(timezone.utc).isoformat(),
    "method": "Precedent: NIRVQ Bitcoin paper Track 30 - a JSON manifest naming the evidence files by SHA-256 is stamped with OpenTimestamps (ots stamp); calendars attest first, Bitcoin block attestation follows later via ots upgrade. Checkpoint block below is parsed from Track 24's Passport log and cross-checked in the builder (single-entry batch: merkle_root == entry_hash == passport_head).",
    "precedent_anchor": "~/workspace/nirvq-bitcoin-paper/evidence/p30-anchor/PRECEDENT-979115-ANCHOR-MANIFEST.json.ots - confirmed in Bitcoin block 979115 (re-verified separately in this track; see REPORT.md)",
    "supersedes": "track27/superseded-v1/ANCHOR-MANIFEST.json (sha256 b958d21d4e7b2ade5be40c4dc54669132332c1cae36cdc2e633b980e698f3e6a, stamped 2026-12-08T02:51Z while Track 24 was still running; preserved, not deleted)",
    "object_id": OBJECT_ID,
    "passport_checkpoint": {
        "checkpoint_log_index": ckpt["index"],
        "batch_index": cp["batch_index"],
        "entry_indices": cp["entry_indices"],
        "entry_hashes_sha384": cp["entry_hashes"],
        "merkle_root_sha384": cp["merkle_root"],
        "merkle_root_note": "SHA-384 (48 B) NIRVQ Passport Merkle root; single-entry batch, so root == the SEAL entry_hash == passport_head 47f72fa8...e7634b7d (Track 24 output.log)",
        "checkpoint_log_hash_sha384": ckpt["log_hash"],
        "checkpoint_signed": cp.get("signed"),
        "checkpoint_valid_signers": cp.get("valid_signers"),
        "head_attestation_log_index": head["index"],
        "head_attestation_head_index": head["payload"]["head_index"],
        "head_attestation_head_hash_sha384": head["payload"]["head_hash"],
        "checkpoint_ts": ckpt["ts"],
    },
    "envelope_sha256": env_sha,
    "evidence_root_sha256": evidence_root,
    "evidence_root_rule": "SHA256 over the concatenated raw 32-byte SHA-256 digests of every file in 'files', in the listed order",
    "covers_exactly": "Only the files listed under 'files' below: Track 24's seal artefacts (passport logs, sealed envelopes, bundle keys/registry, synthetic checkpoint plaintext tar, payload description), Track 27's synthetic checkpoint payload, and Track 27's programme manifest. No paper draft and no other track's artefacts are covered.",
    "files": files,
}
mpath, msha, mbytes = write_json("ANCHOR-MANIFEST.json", manifest)
recomputed = hashlib.sha256(b"".join(bytes.fromhex(v["sha256"]) for v in files.values())).hexdigest()
assert recomputed == evidence_root
print(f"evidence_root_sha256={evidence_root}")
print("[PASS] evidence_root_sha256 recomputed == manifest value")
print(f"manifest written: {mpath} ({mbytes} B)")
print(f"manifest sha256 (THE HASH OPENTIMESTAMPS COMMITS): {msha}")
print("TRACK27 MANIFEST: PASS")
