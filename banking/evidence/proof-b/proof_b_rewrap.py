#!/usr/bin/env python3
"""TRACK 24 — PROOF B (banking paper): NIRVQ re-wrap migration proof
with the decryption path DISABLED.

Seals a small SYNTHETIC banking archive — a fabricated key-ceremony
record JSON with invented values only, labelled SYNTHETIC — then
performs a header-only re-wrap (epoch 1 -> epoch 2) WITHOUT decrypting
the payload body, and proves payload identity before/after.

Structure mirrors the sister papers' Proof B (Ethereum paper,
evidence/proof-b/proof_b_rewrap.py): 11 steps, Part A (core) + Part B
(wired service + Passport), against the REAL in-tree code of
~/workspace/nirvq-prod-verify/nirvq-system-main (src/ on sys.path).

  Part A (core mechanism, src/nirvq/rewrap.py):
    KeyService + EpochStore + seal() + rewrap() ONLY.
    To prove rewrap() never decrypts a body, nirvq.rewrap.open_envelope
    is monkeypatched to a counting tripwire that RAISES if called, for
    the duration of the rewrap() call: rewrap() must still succeed and
    the tripwire call count must be exactly 0 (it unwraps only the DEK
    via _unwrap_dek_only, which hashes — never decrypts — the body).
    verify_successor() is deliberately NOT called in Part A (it is the
    step that transiently opens the successor inside the boundary, per
    the rewrap.py module docstring).

  Part B (wired service, src/nirvq_f7/wired.py):
    WiredSealingService (default key_backend="v01", RealKemBackend =
    REAL-KEM liboqs ML-KEM-768 + HQC-192). seal_object -> rewrap_object
    (core rewrap + verify_successor + bound v2 custodian-signed rewrap
    attestation appended to the F2 Passport transparency log) ->
    flush_passport_log -> inspect the JSONL log for the seal + rewrap
    entries (chain binding + successor hash) -> verify_from_log ->
    open_object byte-compare.

SCOPE LIMIT: this is same-suite epoch/key rotation only (VAULT =
ML-KEM-768 + HQC-192 in both epochs). NO cross-KEM-suite migration is
demonstrated — the tree has no such API.

Payload is fabricated synthetic test data, clearly labelled as such.
No real key material, account, or ceremony data is used anywhere.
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

# ----------------------------------------------------------------------
# Synthetic payload: fabricated key-ceremony record (invented values
# only, labelled SYNTHETIC). KCVs / serials / names below are made up
# for this proof and correspond to no real key, HSM, person, or bank.
# ----------------------------------------------------------------------
CEREMONY_RECORD = {
    "document_type": "SYNTHETIC KEY-CEREMONY RECORD — FABRICATED TEST DATA",
    "synthetic": True,
    "warning": ("All values invented for the NIRVQ banking-paper Proof B "
                "migration test (2026-12-08). No real key material, no "
                "real HSM, no real institution, no real persons."),
    "ceremony_id": "SYNTH-CEREMONY-0001",
    "institution": "SYNTHETIC EXAMPLE BANK (FICTITIOUS)",
    "ceremony_type": "LMK component generation — SYNTHETIC EXAMPLE",
    "date_utc": "2026-12-08T00:00:00Z",
    "hsm": {"vendor": "SYNTHETIC", "model": "EXAMPLE-HSM-0000",
            "serial": "SYNTH-0000-0000"},
    "key": {"type": "LMK (synthetic example)", "algorithm": "AES-256",
            "combined_kcv": "A1B2C3",
            "components": [
                {"index": 1, "custodian_role": "Custodian A (fictitious)",
                 "component_kcv": "111AAA",
                 "tamper_bag_serial": "SYNTH-BAG-0001"},
                {"index": 2, "custodian_role": "Custodian B (fictitious)",
                 "component_kcv": "222BBB",
                 "tamper_bag_serial": "SYNTH-BAG-0002"},
                {"index": 3, "custodian_role": "Custodian C (fictitious)",
                 "component_kcv": "333CCC",
                 "tamper_bag_serial": "SYNTH-BAG-0003"},
            ]},
    "witness": "Witness (fictitious)",
    "purpose": ("NIRVQ banking paper, Track 24 / Proof B: executed "
                "re-wrap migration proof over a realistic synthetic "
                "key-ceremony archive record."),
}
PAYLOAD = (json.dumps(CEREMONY_RECORD, indent=2, sort_keys=True) + "\n").encode("utf-8")
PAYLOAD_SHA256 = hashlib.sha256(PAYLOAD).hexdigest()

results = []


def step(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))
    return ok


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def main() -> int:
    print(f"repo: {REPO}")
    print(f"payload ({len(PAYLOAD)} B) sha256={PAYLOAD_SHA256}")
    (HERE / "payload_original.bin").write_bytes(PAYLOAD)

    from nirvq.envelope import open_envelope, parse_envelope, seal
    from nirvq.keyservice import EpochStore, KeyService, LiveRegistry
    from nirvq.kem import RealKemBackend
    import nirvq.rewrap as rewrap_mod
    from nirvq.rewrap import rewrap

    # ---------------- Part A: core rewrap(), no body decryption ------
    print("\n== Part A: core nirvq.rewrap.rewrap (epoch 1 -> 2), decryption DISABLED ==")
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
         f"epochs={[int.from_bytes(v, 'big') for v in p1.epochs.values()]}, "
         f"payload sha256={PAYLOAD_SHA256}")

    # Tripwire: the decryption entry point (open_envelope, as imported
    # into nirvq.rewrap) is DISABLED — any call during rewrap() is
    # counted and raises. rewrap() must not call it.
    tripwire_calls = []

    def _boom(*a, **k):
        tripwire_calls.append(1)
        raise AssertionError("open_envelope called during rewrap() — DECRYPTION DISABLED")

    orig_open = rewrap_mod.open_envelope
    rewrap_mod.open_envelope = _boom
    try:
        env2 = rewrap(ks, registry, env1, 2)
    finally:
        rewrap_mod.open_envelope = orig_open
    (HERE / "envelope_after_core.bin").write_bytes(env2)
    p2 = parse_envelope(env2)
    step("A2-rewrap-with-decryption-disabled",
         len(tripwire_calls) == 0,
         f"rewrap() succeeded with open_envelope tripwired to raise; "
         f"decryption entry-point calls during rewrap = {len(tripwire_calls)} "
         f"(body was hashed for the digest check, never decrypted)")
    step("A3-header-only-invariants",
         p2.body_ciphertext == p1.body_ciphertext
         and p2.body_digest == p1.body_digest
         and p2.object_id == p1.object_id
         and p2.nonce_b == p1.nonce_b
         and p2.profile == p1.profile,
         f"body_ciphertext byte-identical ({len(p1.body_ciphertext)} B, "
         f"sha256 {sha256(p1.body_ciphertext)} == {sha256(p2.body_ciphertext)}), "
         "body_digest, object_id, nonce_b, profile identical")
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
         f"opened sha256={sha256(opened_a)} == payload sha256 before migration")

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
                           chain="banking-paper-test")
    oid = meta["object_id"]
    env_b1 = svc.get_object_envelope(oid, 1)
    (HERE / "envelope_before_wired.bin").write_bytes(env_b1)
    step("B2-seal-wired", svc.open_object(oid) == PAYLOAD,
         f"object_id={oid[:16]}..., envelope {len(env_b1)} B, "
         f"payload sha256={PAYLOAD_SHA256}")

    meta2 = svc.rewrap_object(oid, 2)
    env_b2 = svc.get_object_envelope(oid, 2)
    (HERE / "envelope_after_wired.bin").write_bytes(env_b2)
    pb1, pb2 = parse_envelope(env_b1), parse_envelope(env_b2)
    step("B3-rewrap-wired-epoch2",
         meta2["epoch_id"] == 2
         and pb2.body_ciphertext == pb1.body_ciphertext
         and pb2.body_digest == pb1.body_digest
         and pb2.wrapped_dek != pb1.wrapped_dek and pb2.tag != pb1.tag,
         f"metadata epoch_id={meta2['epoch_id']}, body_ciphertext byte-identical "
         f"({len(pb1.body_ciphertext)} B, sha256 {sha256(pb1.body_ciphertext)}), "
         "body_digest unchanged, header re-wrapped")

    opened_b = svc.open_object(oid)
    (HERE / "payload_opened_after_wired.bin").write_bytes(opened_b)
    step("B4-open-migrated-byte-identical",
         opened_b == PAYLOAD and sha256(opened_b) == PAYLOAD_SHA256,
         f"opened sha256={sha256(opened_b)} == payload sha256 before migration")

    # Passport / transparency log: flush a signed checkpoint, then
    # inspect the durable JSONL log for this object's seal + rewrap
    # entries and their predecessor -> successor binding.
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
    seal_events = [e for e in events if e.get("event") == "seal"]
    rewrap_events = [e for e in events if e.get("event") == "rewrap"]
    print(f"log records={len(entries)}, events found={ev_kinds}")
    (HERE / "passport_events_extracted.json").write_text(
        json.dumps(events, indent=2, default=str))
    succ_hash_ok = chain_ok = hdr_ok = epoch_ok = False
    if seal_events and rewrap_events:
        rw, sl = rewrap_events[0], seal_events[0]
        succ_hash_ok = bool(rw.get("extra")) and \
            rw["extra"][0] == hashlib.sha384(env_b2).hexdigest()
        chain_ok = rw.get("prev_hash") == sl.get("entry_hash")
        hdr_ok = rw.get("header_hash") == pb1.header_hash.hex()
        epoch_ok = rw.get("epoch") == 2
    step("B5-passport-log-records-seal-and-rewrap",
         len(seal_events) == 1 and len(rewrap_events) == 1
         and succ_hash_ok and chain_ok and hdr_ok and epoch_ok,
         f"events={ev_kinds}; seal entries={len(seal_events)}, "
         f"rewrap entries={len(rewrap_events)}; rewrap prev_hash == seal "
         f"entry_hash: {chain_ok}; rewrap header_hash == predecessor "
         f"header_hash: {hdr_ok}; rewrap epoch == 2: {epoch_ok}; "
         f"rewrap extra[0] == SHA-384(successor envelope): {succ_hash_ok}")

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
