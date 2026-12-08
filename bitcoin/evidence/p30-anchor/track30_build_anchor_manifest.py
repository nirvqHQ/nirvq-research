#!/usr/bin/env python3
"""Track 30 — build the NIRVQ anchor manifest for the Track 29 object.

Method follows the tree precedent (~/workspace/nirvq-prod-verify/bundle/
ANCHOR-MANIFEST.json, NIRVQ-PROOF-REPORT.md section 9): a JSON manifest
naming the evidence files by SHA-256 + byte count is itself the file
stamped with OpenTimestamps.

The evidence root inside the manifest is the Track 29 Passport
checkpoint, recomputed here with the tree's own code:
  * nirvq.passport.merkle.merkle_root(entry_hashes) — for this
    single-entry batch (batch_index 0, one SEAL entry) the root is the
    leaf itself (merkle.py: "A single-leaf batch roots at the leaf
    itself"), i.e. the entry_hash / passport_head.
  * The checkpoint record's log_hash and the head_attestation's
    head_hash/head_index are carried in the manifest so the anchored
    manifest binds the checkpoint RECORD, mirroring anchor.py A-D01
    (an anchor binds the checkpoint record — log_hash + log_index —
    not just the Merkle root).

Reads ONLY the copies under track30/source-copy/. Writes
track30/anchor/ANCHOR-MANIFEST.json. Prints every check.
"""
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

TREE = Path.home() / "workspace/nirvq-prod-verify/nirvq-system-main"
sys.path.insert(0, str(TREE / "src"))

from nirvq.passport.merkle import merkle_root  # noqa: E402

TRACK30 = Path.home() / "workspace/nirvq-bitcoin-paper/track30"
SRC = TRACK30 / "source-copy"
OUT = TRACK30 / "anchor" / "ANCHOR-MANIFEST.json"
OBJECT_ID = "c90b265c07c94fd0e2f7f520d7cf0372d25469c43603aeabc7d0ebb22d0a78ac"
EXPECTED_ENVELOPE_SHA256 = (
    "d8f7673e13f31621ac7a6bd95c317f521b9c2031f86557334847b8882169440a")


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
    log_path = SRC / "bundle" / "log.jsonl"
    records = [json.loads(l) for l in log_path.read_text().splitlines() if l.strip()]
    entries = [r for r in records if r.get("type") == "passport_entry"]
    checkpoints = [r for r in records if r.get("type") == "checkpoint"]
    heads = [r for r in records if r.get("type") == "head_attestation"]
    assert len(checkpoints) == 1, f"expected exactly 1 checkpoint, got {len(checkpoints)}"
    cp = checkpoints[0]
    payload = cp["payload"]
    entry_hashes = [bytes.fromhex(h) for h in payload["entry_hashes"]]
    root = merkle_root(entry_hashes)
    print(f"checkpoint: index={cp['index']} batch_index={payload['batch_index']} "
          f"signed={payload['signed']} valid_signers={payload['valid_signers']}")
    print(f"entry_hashes ({len(entry_hashes)}): {[h.hex() for h in entry_hashes]}")
    print(f"recomputed merkle_root (tree nirvq.passport.merkle.merkle_root): {root.hex()}")
    print(f"checkpoint payload merkle_root:                                {payload['merkle_root']}")
    assert root.hex() == payload["merkle_root"], "MERKLE ROOT MISMATCH"
    print("[PASS] recomputed Merkle root == checkpoint merkle_root "
          "(single-leaf batch: root == entry_hash == passport_head)")
    seal = [e for e in entries if e["payload"].get("object_id") == OBJECT_ID]
    assert len(seal) == 1 and seal[0]["payload"]["entry_hash"] == root.hex()
    print(f"[PASS] the checkpoint's sole entry is the SEAL entry for object {OBJECT_ID}; "
          f"entry_hash == passport_head == {root.hex()}")
    assert len(heads) == 1
    head = heads[0]
    assert head["payload"]["head_index"] == cp["index"]
    assert head["payload"]["head_hash"] == cp["log_hash"]
    print(f"[PASS] head_attestation index={head['index']} binds checkpoint "
          f"log_hash={cp['log_hash']}")

    files = {}
    for key, rel in [
        ("track29_passport_log_bundle", "bundle/log.jsonl"),
        ("track29_passport_log_store", "store/track29.log.jsonl"),
        ("track29_sealed_envelope", "sealed_envelope.bin"),
        ("track29_bundle_envelope", "bundle/envelope-c90b265c07c94fd0.bin"),
        ("track29_bundle_keys", "bundle/keys.json"),
        ("track29_bundle_registry", "bundle/registry.json"),
        ("track29_synthetic_seed_backup_plaintext", "synthetic_seed_backup.json"),
    ]:
        p = SRC / rel
        files[key] = {"path": f"source-copy/{rel}", "sha256": sha256(p),
                      "bytes": p.stat().st_size}
        print(f"  {key}: sha256={files[key]['sha256']} bytes={files[key]['bytes']}")
    assert files["track29_sealed_envelope"]["sha256"] == EXPECTED_ENVELOPE_SHA256
    assert files["track29_bundle_envelope"]["sha256"] == EXPECTED_ENVELOPE_SHA256
    assert files["track29_passport_log_bundle"]["sha256"] == \
        files["track29_passport_log_store"]["sha256"]
    print("[PASS] envelope SHA-256 matches the Track 29 value; bundle log == store log")

    manifest = {
        "purpose": "NIRVQ Bitcoin paper Track 30 — Bitcoin anchor proof for the "
                   "Track 29 seed-backup seal object (existence anchor)",
        "run_utc": datetime.now(timezone.utc).isoformat(),
        "method": "Precedent: nirvq-prod-verify/bundle/ANCHOR-MANIFEST.json + "
                  "NIRVQ-PROOF-REPORT.md section 9 — a JSON manifest naming the "
                  "evidence files by SHA-256 is stamped with OpenTimestamps; the "
                  "Passport checkpoint / evidence root below is computed with the "
                  "tree's nirvq.passport.merkle.merkle_root over the checkpoint's "
                  "entry_hashes.",
        "precedent_anchor": "nirvq-prod-verify/bundle/ANCHOR-MANIFEST.json.ots — "
                            "confirmed in Bitcoin block 979115 (prior completed example)",
        "code": "nirvqHQ/nirvq-system main (tree ~/workspace/nirvq-prod-verify/"
                "nirvq-system-main, unmodified)",
        "object_id": OBJECT_ID,
        "passport_checkpoint": {
            "checkpoint_log_index": cp["index"],
            "batch_index": payload["batch_index"],
            "entry_indices": payload["entry_indices"],
            "entry_hashes_sha384": payload["entry_hashes"],
            "merkle_root_sha384": payload["merkle_root"],
            "merkle_root_note": "SHA-384 (48 B) NIRVQ Passport Merkle root; "
                                "single-entry batch, so root == the SEAL entry_hash "
                                "== passport_head d00ced0a...f4042 (Track 29 report)",
            "checkpoint_log_hash_sha384": cp["log_hash"],
            "checkpoint_signed": payload["signed"],
            "checkpoint_valid_signers": payload["valid_signers"],
            "head_attestation_log_index": head["index"],
            "head_attestation_head_index": head["payload"]["head_index"],
            "head_attestation_head_hash_sha384": head["payload"]["head_hash"],
            "checkpoint_ts": cp["ts"],
        },
        "envelope_sha256": EXPECTED_ENVELOPE_SHA256,
        "files": files,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"manifest written: {OUT} ({OUT.stat().st_size} B)")
    print(f"manifest sha256 (THE HASH OPENTIMESTAMPS COMMITS): {sha256(OUT)}")
    print("TRACK30 MANIFEST: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
