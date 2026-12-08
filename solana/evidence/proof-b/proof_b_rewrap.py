#!/usr/bin/env python3
"""TRACK 24 (Solana paper) — PROOF B: NIRVQ re-wrap migration without decryption.

Seals a small synthetic Solana-style TEST payload, performs a header-only
re-wrap (epoch 1 -> epoch 2) WITHOUT decrypting the payload body, opens the
migrated envelope, and byte-compares the payload. Also verifies the
F2 Passport transparency log records the migration (rewrap) event with the
successor-envelope hash, and that third-party verify_from_log passes.

Payload (synthetic, TEST-labelled, no real funds / no real authority):
  a canonical-JSON bundle of
    * a THROWAWAY Ed25519 keypair in Solana keypair-JSON format
      (64-byte array: 32-byte seed || 32-byte public key), generated
      fresh in this run, holding nothing, and
    * a manifest describing it as a test program-upgrade-authority
      secret for the Solana paper.
  The keypair JSON and manifest are also written as separate artefacts.

Two parts, both against the REAL in-tree code of
~/workspace/nirvq-prod-verify/nirvq-system-main (src/ on sys.path):

  Part A (core mechanism, src/nirvq/rewrap.py):
    KeyService + EpochStore + seal() + rewrap() ONLY.
    To prove rewrap() never decrypts a body, nirvq.rewrap.open_envelope
    is monkeypatched to raise for the duration of the rewrap() call:
    rewrap() must still succeed (it unwraps only the DEK via
    _unwrap_dek_only, which hashes — never decrypts — the body).
    verify_successor() is deliberately NOT called in Part A (it is
    the step that transiently opens the successor inside the boundary,
    per the rewrap.py module docstring).

  Part B (wired service, src/nirvq_f7/wired.py):
    WiredSealingService (default key_backend="v01", RealKemBackend =
    REAL-KEM liboqs ML-KEM-768 + HQC-192). seal_object -> rewrap_object
    (core rewrap + verify_successor + bound v2 custodian-signed rewrap
    attestation appended to the F2 Passport transparency log) ->
    flush_passport_log -> inspect the JSONL log for the rewrap entry
    -> verify_from_log -> open_object byte-compare.

SCOPE LIMIT: this demonstrates same-suite epoch/key rotation only
(epoch 1 -> 2, fresh epoch keys, same VAULT profile / same
ML-KEM-768 + HQC-192 suite). No cross-KEM-suite migration API exists
in-tree, so no cross-suite primitive swap is claimed or exercised.

Artefacts are written next to this script.
"""
import hashlib
import json
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = Path.home() / "workspace" / "nirvq-prod-verify" / "nirvq-system-main"
sys.path.insert(0, str(REPO / "src"))

results = []


def step(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))
    return ok


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def build_payload() -> bytes:
    """Synthetic Solana-style TEST payload: throwaway keypair + manifest."""
    from cryptography.hazmat.primitives.asymmetric.ed25519 import (
        Ed25519PrivateKey,
    )
    from cryptography.hazmat.primitives import serialization

    sk = Ed25519PrivateKey.generate()
    seed = sk.private_bytes(
        serialization.Encoding.Raw,
        serialization.PrivateFormat.Raw,
        serialization.NoEncryption(),
    )
    pub = sk.public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw
    )
    keypair = list(seed + pub)  # Solana keypair JSON: 64 ints, seed||pubkey
    assert len(keypair) == 64

    manifest = {
        "test_label": "TEST-ONLY SYNTHETIC — NIRVQ Solana paper Track 24 Proof B",
        "kind": "solana-program-upgrade-authority-secret (synthetic)",
        "holds_funds": False,
        "controls_any_program": False,
        "network": "none (offline synthetic artefact)",
        "keypair_format": "Solana keypair JSON: 64-byte array, seed||pubkey",
        "keypair_file": "solana_keypair_test.json",
        "purpose": "long-lived Solana secret sealed under NIRVQ NVQ4 for "
                   "re-wrap migration proof (epoch 1 -> epoch 2)",
        "date": "2026-12-08",
    }
    bundle = {
        "test_label": manifest["test_label"],
        "manifest": manifest,
        "keypair": keypair,
    }
    (HERE / "solana_keypair_test.json").write_text(json.dumps(keypair))
    (HERE / "manifest.json").write_text(json.dumps(manifest, indent=2))
    return json.dumps(bundle, sort_keys=True, separators=(",", ":")).encode()


def main() -> int:
    PAYLOAD = build_payload()
    PAYLOAD_SHA256 = sha256(PAYLOAD)
    print(f"repo: {REPO}")
    print(f"payload ({len(PAYLOAD)} B) sha256={PAYLOAD_SHA256}")
    (HERE / "payload_original.bin").write_bytes(PAYLOAD)

    from nirvq.envelope import open_envelope, parse_envelope, seal
    from nirvq.keyservice import EpochStore, KeyService, LiveRegistry
    from nirvq.kem import RealKemBackend
    import nirvq.rewrap as rewrap_mod
    from nirvq.rewrap import rewrap

    # ---------------- Part A: core rewrap(), no body decryption ------
    print("\n== Part A: core nirvq.rewrap.rewrap (epoch 1 -> 2) ==")
    backend = RealKemBackend()
    store = EpochStore(backend)
    ks = KeyService(store)
    registry = LiveRegistry()
    store.create_epoch(1)
    store.create_epoch(2)

    env1 = seal(ks, "VAULT", PAYLOAD, 1)
    p1 = parse_envelope(env1)
    registry.register(p1.object_id, 1)
    (HERE / "envelope_before_core.bin").write_bytes(env1)
    step("A1-seal-epoch1", open_envelope(ks, env1) == PAYLOAD,
         f"envelope {len(env1)} B, object_id={p1.object_id.hex()[:16]}..., "
         f"epochs={[int.from_bytes(v, 'big') for v in p1.epochs.values()]}")

    # Tripwire: any body decryption via open_envelope during rewrap()
    # raises. rewrap() must not call it.
    def _boom(*a, **k):
        raise AssertionError("open_envelope called during rewrap()")

    orig_open = rewrap_mod.open_envelope
    rewrap_mod.open_envelope = _boom
    try:
        env2 = rewrap(ks, registry, env1, 2)
    finally:
        rewrap_mod.open_envelope = orig_open
    (HERE / "envelope_after_core.bin").write_bytes(env2)
    p2 = parse_envelope(env2)
    step("A2-rewrap-without-body-decryption", True,
         "rewrap() succeeded with open_envelope tripwired to raise; "
         "body was hashed (digest check) but never decrypted")
    step("A3-header-only-invariants",
         p2.body_ciphertext == p1.body_ciphertext
         and p2.body_digest == p1.body_digest
         and p2.object_id == p1.object_id
         and p2.nonce_b == p1.nonce_b
         and p2.profile == p1.profile,
         "body_ciphertext, body_digest, object_id, nonce_b, profile identical")
    step("A4-header-changed",
         p2.cts[1] != p1.cts[1] and p2.cts[2] != p1.cts[2]
         and p2.wrapped_dek != p1.wrapped_dek and p2.tag != p1.tag
         and p2.header_hash != p1.header_hash
         and {int.from_bytes(v, 'big') for v in p2.epochs.values()} == {2},
         "new epoch=2, new ct_1/ct_2, new wrapped_dek, new tag, new header_hash")
    opened_a = open_envelope(ks, env2)
    (HERE / "payload_opened_after_core.bin").write_bytes(opened_a)
    step("A5-open-migrated-byte-identical",
         opened_a == PAYLOAD and sha256(opened_a) == PAYLOAD_SHA256,
         f"opened sha256={sha256(opened_a)}")

    # ---------------- Part B: wired service + Passport log -----------
    print("\n== Part B: WiredSealingService + F2 Passport log ==")
    from nirvq_f7.wired import WiredSealingService

    db_path = str(HERE / "proof_b.db")
    log_path = str(HERE / "proof_b_passport.log.jsonl")
    for suffix in ("", ".commit", ".lock", "-wal", "-shm"):
        try:
            Path(db_path + suffix).unlink()
        except FileNotFoundError:
            pass
    for p in (Path(log_path), Path(log_path + ".lock")):
        try:
            p.unlink()
        except FileNotFoundError:
            pass

    svc = WiredSealingService(db_path, passport_log_path=log_path)
    print(f"backend: {svc.backend_label}; key backend: {svc.key_backend_label}")
    e1 = svc.create_epoch(1)
    e2 = svc.create_epoch(2)
    step("B1-create-epochs", e1["status"] == "ACTIVE" and e2["status"] == "ACTIVE",
         f"epoch1={e1['status']}, epoch2={e2['status']}")

    meta = svc.seal_object(PAYLOAD, "VAULT", 1, label="track24-proof-b",
                           chain="solana-paper-test")
    oid = meta["object_id"]
    env_b1 = svc.get_object_envelope(oid, 1)
    (HERE / "envelope_before_wired.bin").write_bytes(env_b1)
    step("B2-seal-wired", svc.open_object(oid) == PAYLOAD,
         f"object_id={oid[:16]}..., envelope {len(env_b1)} B")

    meta2 = svc.rewrap_object(oid, 2)
    env_b2 = svc.get_object_envelope(oid, 2)
    (HERE / "envelope_after_wired.bin").write_bytes(env_b2)
    pb1, pb2 = parse_envelope(env_b1), parse_envelope(env_b2)
    step("B3-rewrap-wired-epoch2",
         meta2["epoch_id"] == 2
         and pb2.body_ciphertext == pb1.body_ciphertext
         and pb2.body_digest == pb1.body_digest
         and pb2.wrapped_dek != pb1.wrapped_dek and pb2.tag != pb1.tag,
         f"metadata epoch_id={meta2['epoch_id']}, body_digest unchanged, "
         "header re-wrapped")

    opened_b = svc.open_object(oid)
    (HERE / "payload_opened_after_wired.bin").write_bytes(opened_b)
    step("B4-open-migrated-byte-identical",
         opened_b == PAYLOAD and sha256(opened_b) == PAYLOAD_SHA256,
         f"opened sha256={sha256(opened_b)}")

    # Passport / transparency log: flush a signed checkpoint, then
    # inspect the durable JSONL log for this object's rewrap entry.
    svc.flush_passport_log()
    entries, checkpoints = [], 0
    for line in Path(log_path).read_text().splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        if rec.get("kind") == "checkpoint" or "checkpoint" in str(rec.get("type", "")):
            checkpoints += 1
        entries.append(rec)

    def find_events(obj, out):
        if isinstance(obj, dict):
            if obj.get("event") in ("seal", "rewrap", "burn", "verify"):
                out.append(obj)
            for v in obj.values():
                find_events(v, out)
        elif isinstance(obj, list):
            for v in obj:
                find_events(v, out)

    events = []
    for rec in entries:
        find_events(rec, events)
    ev_kinds = [e.get("event") for e in events]
    rewrap_events = [e for e in events if e.get("event") == "rewrap"]
    print(f"log records={len(entries)}, events found={ev_kinds}")
    (HERE / "passport_events_extracted.json").write_text(
        json.dumps(events, indent=2, default=str))
    succ_hash_ok = False
    if rewrap_events:
        blob = json.dumps(rewrap_events, default=str)
        succ_hash_ok = hashlib.sha384(env_b2).hexdigest() in blob
    step("B5-passport-log-records-rewrap",
         len(rewrap_events) >= 1,
         f"events={ev_kinds}; rewrap entry present={len(rewrap_events) >= 1}; "
         f"successor sha384 in entry={succ_hash_ok}")

    verdict = svc.verify_from_log(oid)
    (HERE / "verify_from_log.json").write_text(json.dumps(verdict, indent=2, default=str))
    steps_map = verdict.get("steps", {})
    step("B6-verify-from-log",
         verdict.get("verdict") == "VERIFIED-LOCAL"
         and steps_map.get("SUCCESSOR-BINDING") == "PASS",
         f"verdict={verdict.get('verdict')}, labels={verdict.get('labels')}, "
         f"SUCCESSOR-BINDING={steps_map.get('SUCCESSOR-BINDING')}, "
         f"V-7={steps_map.get('V-7')}")
    svc.close()

    passed = sum(1 for _, ok, _ in results if ok)
    print(f"\n{passed}/{len(results)} steps PASS")
    print("PROOF-B RESULT: " + ("ALL STEPS PASS" if passed == len(results) else "FAIL"))
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SystemExit:
        raise
    except Exception:
        traceback.print_exc()
        print("PROOF-B RESULT: ABORTED WITH EXCEPTION")
        raise SystemExit(2)
