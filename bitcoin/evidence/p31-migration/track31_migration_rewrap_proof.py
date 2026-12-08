#!/usr/bin/env python3
"""TRACK 31 — MIGRATION (RE-WRAP) PROOF (executed evidence).

Reproduces the Track 29 seal in track31-local state (same synthetic
BIP-39-test-vector seed-backup document, same WiredSealingService
construction: profile VAULT, key backend threshold, real liboqs
0.16.0 ML-KEM-768 + HQC-192), THEN performs a migration using the
tree's real re-wrap mechanism, exactly as the tree's own
``demo_seed_archive.py`` exercises it:

  * epoch rotation: epochs 1 and 2 are created up front, each with
    its own F1 threshold DKG (vendor (7,4) + customer (5,3)) — epoch
    2 is a FRESH, INDEPENDENT key set, not a copy of epoch 1's keys;
  * ``svc.rewrap_object(object_id, 2)`` — the core re-wrap
    (``nirvq.rewrap.rewrap``) re-wraps the DEK under the epoch-2
    epoch keys ONLY: the payload (body) ciphertext is carried over
    byte-for-byte, the body_digest is asserted unchanged inside the
    service, the successor is verified (``verify_successor`` +
    registry ``mark_verified_successor``), and a custodian-signed
    bound v2 re-wrap attestation is recorded as a REWRAP entry in
    the F2 Passport transparency log;
  * governance around the migration, also from the demo: an F4 ACT
    revocation (valid, family-wide ML-KEM) is shown to block new
    VAULT seals, and epoch 1 is then burned through the F5 burn
    machine, after which the predecessor envelope no longer opens
    while the migrated successor still does.

WHAT "ROTATED ALGORITHM/EPOCH SET" CONCRETELY MEANS HERE (honest
scope): the profile's algorithm families / parameter sets do NOT
change (VAULT = ML-KEM-768 + HQC-192 in both epochs — the tree's
re-wrap does not support swapping primitives, and none is faked).
What rotates is the EPOCH and its threshold-generated key material:
the DEK is re-wrapped under epoch 2's independently DKG-generated
ML-KEM-768 + HQC-192 epoch keys, the old epoch is burned, and the
migration is bound into the Passport chain. That is the migration
mechanism this codebase actually implements (header-only re-wrap,
proposal pp. 21-22).

MUST-DEMONSTRATE checks (all logged, hashes only — the plaintext
document is never printed in full):
  1. payload body_ciphertext byte-identical before/after re-wrap
     (parsed via nirvq.envelope.parse_envelope; SHA-256 of the body
     component compared, plus full-envelope hashes showing the
     envelopes differ, plus a per-field comparison showing exactly
     which header/wrapping fields changed);
  2. the Passport log contains a REWRAP event for the object whose
     chain prev_hash equals the SEAL entry's entry_hash
     (predecessor -> successor binding), whose epoch is 2, and whose
     extra[0] equals SHA-384 of the successor envelope bytes;
  3. the migrated object OPENS to byte-identical plaintext
     (SHA-256 asserted equal to the sealed plaintext's SHA-256).

SAFETY: the ONLY mnemonic material is the published BIP-39 test
vector for 128-bit all-zero entropy ("abandon" x11 + "about").
No real seed, key, or entropy is used anywhere.

Run (repo venv):
    .venv/bin/python <track31>/track31_migration_rewrap_proof.py
All state is written inside the track31 directory.
"""

import hashlib
import hmac as hmac_mod
import json
import os
import subprocess
import sys
import time
import traceback
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = Path.home() / "workspace" / "nirvq-prod-verify" / "nirvq-system-main"
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "workstreams" / "W3-rewrap-mlc1" / "sim"))

# ----------------------------------------------------------------------
# Synthetic plaintext: published BIP-39 test vector ONLY (identical
# document construction to track29; prints removed — hashes only).
# ----------------------------------------------------------------------
TEST_MNEMONIC_12 = " ".join(["abandon"] * 11 + ["about"])
TEST_ENTROPY_ZERO_16 = bytes(16)
EXPECTED_PLAINTEXT_SHA256 = (
    "7089d7d5e8870e89aa9b0c38bfed3ec565fbb7b0112f544f0a69d2e1da1cbc95")

_P = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
_G = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
      0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)


def _pt_add(a, b):
    if a is None:
        return b
    if b is None:
        return a
    if a[0] == b[0] and (a[1] + b[1]) % _P == 0:
        return None
    if a == b:
        lam = (3 * a[0] * a[0]) * pow(2 * a[1], -1, _P) % _P
    else:
        lam = (b[1] - a[1]) * pow(b[0] - a[0], -1, _P) % _P
    x = (lam * lam - a[0] - b[0]) % _P
    return x, (lam * (a[0] - x) - a[1]) % _P


def _pt_mul(k, pt=_G):
    r = None
    while k:
        if k & 1:
            r = _pt_add(r, pt)
        pt = _pt_add(pt, pt)
        k >>= 1
    return r


def _ser_pub(k_priv: int) -> bytes:
    x, y = _pt_mul(k_priv)
    return (b"\x03" if y & 1 else b"\x02") + x.to_bytes(32, "big")


def _hash160(b: bytes) -> bytes:
    return hashlib.new("ripemd160", hashlib.sha256(b).digest()).digest()


_B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def _b58check(payload: bytes) -> str:
    data = payload + hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
    n = int.from_bytes(data, "big")
    s = ""
    while n:
        n, r = divmod(n, 58)
        s = _B58[r] + s
    return "1" * (len(data) - len(data.lstrip(b"\x00"))) + s


def derive_testnet_bip84_account():
    """(master_fingerprint_hex, tpub) for m/84'/1'/0' from the vector.

    Nothing derived here is printed (hash-only log discipline)."""
    seed = hashlib.pbkdf2_hmac(
        "sha512",
        unicodedata.normalize("NFKD", TEST_MNEMONIC_12).encode("utf-8"),
        b"mnemonic", 2048, 64)
    i = hmac_mod.new(b"Bitcoin seed", seed, hashlib.sha512).digest()
    k, c = int.from_bytes(i[:32], "big"), i[32:]
    master_fp = _hash160(_ser_pub(k))[:4]
    depth, parent_fp, child_num = 0, b"\x00" * 4, 0
    for idx in (84 + 0x80000000, 1 + 0x80000000, 0 + 0x80000000):
        data = b"\x00" + k.to_bytes(32, "big") + idx.to_bytes(4, "big")
        i = hmac_mod.new(c, data, hashlib.sha512).digest()
        child_fp = _hash160(_ser_pub(k))[:4]
        k = (int.from_bytes(i[:32], "big") + k) % _N
        c = i[32:]
        depth, parent_fp, child_num = depth + 1, child_fp, idx
    payload = (
        bytes.fromhex("043587cf")
        + bytes([depth]) + parent_fp + child_num.to_bytes(4, "big")
        + c + b"\x00" + k.to_bytes(32, "big"))
    return master_fp.hex(), _b58check(payload)


def build_backup_document() -> bytes:
    fp, tpub = derive_testnet_bip84_account()
    doc = {
        "document_type": "SYNTHETIC SEED-BACKUP RECORD — TEST VECTOR ONLY",
        "synthetic": True,
        "warning": ("Built ONLY from the published BIP-39 test vector for "
                    "128-bit all-zero entropy. Never a real seed. No real "
                    "key material, no real funds, testnet descriptor only."),
        "mnemonic_12": TEST_MNEMONIC_12,
        "mnemonic_source": ("Published BIP-39 test vector, 128-bit "
                            "all-zero entropy (abandon x11 + about)"),
        "passphrase": "",
        "network": "testnet",
        "derivation_path": "m/84'/1'/0'",
        "master_fingerprint": fp,
        "account_xpub_testnet": tpub,
        "descriptor_template": (
            f"wpkh([{fp}/84h/1h/0h]{tpub}/0/*)"),
        "descriptor_note": ("TEST VECTOR descriptor template — receive "
                            "branch /0/* only; no private keys are stored "
                            "in this document beyond the published test "
                            "mnemonic above."),
        "purpose": ("NIRVQ Bitcoin paper, Track 29: executed seal/open "
                    "proof over a realistic descriptor-backup record."),
    }
    return json.dumps(doc, indent=2, sort_keys=True).encode("utf-8")


# ----------------------------------------------------------------------
# Track state (all inside track31/)
# ----------------------------------------------------------------------
STORE_DIR = HERE / "store"
DB_PATH = STORE_DIR / "track31.db"
LOG_PATH = STORE_DIR / "track31.log.jsonl"
BUNDLE_DIR = HERE / "bundle"
PLAINTEXT_PATH = HERE / "synthetic_seed_backup.json"
ENV_BEFORE_PATH = HERE / "envelope_before_rewrap.bin"
ENV_AFTER_PATH = HERE / "envelope_after_rewrap.bin"


def _reset_track_files() -> None:
    STORE_DIR.mkdir(parents=True, exist_ok=True)
    for p in (DB_PATH, Path(str(DB_PATH) + ".commit"),
              Path(str(DB_PATH) + ".lock"), Path(str(DB_PATH) + "-wal"),
              Path(str(DB_PATH) + "-shm"), LOG_PATH,
              Path(str(LOG_PATH) + ".lock"),
              ENV_BEFORE_PATH, ENV_AFTER_PATH):
        try:
            p.unlink()
        except FileNotFoundError:
            pass


def _sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _field_report(env) -> dict:
    """Per-field hashes of a parsed envelope (no raw secrets printed:
    KEM ciphertexts / wrapped DEK are ciphertext material, hashed)."""
    return {
        "profile": env.profile,
        "slot_map": env.slot_map,
        "object_id": env.object_id.hex(),
        "epochs": {str(k): v.hex() for k, v in sorted(env.epochs.items())},
        "params": {str(k): v.hex() for k, v in sorted(env.params.items())},
        "cts_sha256": {str(k): _sha256(v) for k, v in sorted(env.cts.items())},
        "cts_len": {str(k): len(v) for k, v in sorted(env.cts.items())},
        "anchor_commitment": (env.anchor_commitment.hex()
                              if env.anchor_commitment else None),
        "nonce_b_sha256": _sha256(env.nonce_b),
        "stub": env.stub.hex(),
        "wrapped_dek_sha256": _sha256(env.wrapped_dek),
        "wrapped_dek_len": len(env.wrapped_dek),
        "body_ciphertext_sha256": _sha256(env.body_ciphertext),
        "body_ciphertext_len": len(env.body_ciphertext),
        "body_digest_sha384": env.body_digest.hex(),
        "header_hash_sha384": env.header_hash.hex(),
        "tag_sha256": _sha256(env.tag),
    }


def main() -> int:
    from nirvq.beacon import BeaconClient, BeaconService
    from nirvq.beacon_clock import ManualClock
    from nirvq.beacon_sig import MlDsa87Signer
    from nirvq.envelope import parse_envelope
    from nirvq.errors import OpenFailed, SealError
    from nirvq_f7.wired import (
        FEED_CONST_TEXT,
        FEED_CONST_VERSION,
        WiredSealingService,
        make_feed_fixture,
        make_revocation,
    )

    results = []

    def step(name, ok, detail=""):
        results.append((name, ok))
        print(f"[{'PASS' if ok else 'FAIL'}] {name}"
              + (f" — {detail}" if detail else ""))
        return ok

    try:
        # Step 0 — test-vector self-check (same as track29).
        cs = hashlib.sha256(TEST_ENTROPY_ZERO_16).digest()[0]
        words = TEST_MNEMONIC_12.split()
        ok = (cs >> 4 == 0x3 and len(words) == 12
              and words[:11] == ["abandon"] * 11 and words[11] == "about")
        step("0-test-vector-checksum", ok,
             f"SHA-256(16 zero bytes)[0]=0x{cs:02x} (top nibble 0x3 -> "
             f"last word index 3 = 'about'), 12 words")

        _reset_track_files()

        # Step 1 — build the synthetic backup document (plaintext).
        # Plaintext is NEVER printed; hashes only.
        body = build_backup_document()
        PLAINTEXT_PATH.write_bytes(body)
        pt_hash = _sha256(body)
        print(f"plaintext document: {PLAINTEXT_PATH} ({len(body)} B)")
        print(f"plaintext sha256: {pt_hash}")
        step("1-plaintext-matches-track29", pt_hash == EXPECTED_PLAINTEXT_SHA256,
             f"track31 plaintext sha256 == track29 plaintext sha256 "
             f"({EXPECTED_PLAINTEXT_SHA256[:16]}…)")

        # Beacon (F3) + feed (F4) fixtures as the tree's demo builds
        # them — epoch_set=(1, 2) because this track rotates epochs.
        start = int(time.time())
        clock = ManualClock(start)
        signer = MlDsa87Signer.generate()
        beacon = BeaconService(
            signer, clock, genesis_ts=start,
            constitution_version=FEED_CONST_VERSION,
            constitution_text=FEED_CONST_TEXT, epoch_set=(1, 2))
        covenant = beacon.issue_covenant()
        client = BeaconClient(beacon.public_key, FEED_CONST_VERSION,
                              beacon.constitution_hash, clock,
                              held_covenant=covenant)
        feed, privs = make_feed_fixture()

        # Step 2 — production wired service (real KEM + threshold).
        svc = WiredSealingService(
            str(DB_PATH), key_backend="threshold",
            passport_log_path=str(LOG_PATH),
            beacon_client=client, feed=feed)
        print(f"backend: {svc.backend_label}")
        print(f"key backend: {svc.key_backend_label}")
        print(f"store: {DB_PATH}")
        print(f"passport log: {LOG_PATH}")
        step("2-service-constructed-real-kem-threshold",
             "REAL-KEM" in svc.backend_label
             and svc.key_backend == "threshold",
             f"backend_label={svc.backend_label!r}")

        # Step 3 — create epochs 1 AND 2 (each an independent F1
        # threshold DKG: epoch 2's key material is freshly generated,
        # which is what the DEK will be re-wrapped under).
        e1 = svc.create_epoch(1)
        e2 = svc.create_epoch(2)
        step("3-create-threshold-epochs-1-and-2",
             e1["status"] == "ACTIVE" and e2["status"] == "ACTIVE",
             f"epoch1 status={e1['status']}; epoch2 status={e2['status']}; "
             f"each via F1 threshold DKG (vendor (7,4) + customer (5,3))")

        # Step 4 — beacon gate.
        hb = beacon.emit_heartbeat()
        accepted, _why = client.accept_heartbeat(hb)
        allowed, reason, _policy = svc.may_seal()
        step("4-beacon-heartbeat-accepted-may-seal", accepted and allowed,
             f"heartbeat accepted={accepted}, may_seal=({allowed}, {reason})")

        # Step 5 — SEAL under epoch 1 (profile VAULT), as track29.
        sealed = svc.seal_object(body, "VAULT", 1,
                                 label="seed-backup-track31",
                                 chain="bitcoin")
        oid = sealed["object_id"]
        print(f"sealed object metadata: {json.dumps(sealed, indent=2)}")
        env_before = svc.get_object_envelope(oid, 1)
        ENV_BEFORE_PATH.write_bytes(env_before)
        print(f"envelope BEFORE re-wrap: {ENV_BEFORE_PATH} "
              f"({len(env_before)} B)")
        print(f"envelope-before sha256: {_sha256(env_before)}")
        print(f"envelope-before sha384: {hashlib.sha384(env_before).hexdigest()}")
        step("5-seal-seed-backup-vault-epoch-1", bool(oid),
             f"object_id={oid}, envelope_bytes={sealed['envelope_bytes']}, "
             f"body_digest={sealed['body_digest'][:32]}…")

        # Pre-migration open sanity (byte-identical, hashes only).
        opened_before = svc.open_object(oid)
        step("6-open-before-migration-byte-identical",
             opened_before == body,
             f"opened sha256={_sha256(opened_before)} == plaintext sha256")

        # Capture the BEFORE envelope structure (parsed fields).
        parsed_before = parse_envelope(env_before)
        report_before = _field_report(parsed_before)
        print("envelope BEFORE (parsed fields, hashes only):")
        print(json.dumps(report_before, indent=2))

        # Step 7 — MIGRATION: re-wrap into epoch 2 via the tree's
        # real re-wrap path (WiredSealingService.rewrap_object ->
        # nirvq.rewrap.rewrap + verify_successor + bound v2
        # custodian-signed attestation + Passport REWRAP entry).
        migrated = svc.rewrap_object(oid, 2)
        print(f"migrated object metadata: {json.dumps(migrated, indent=2)}")
        env_after = svc.get_object_envelope(oid, 2)
        ENV_AFTER_PATH.write_bytes(env_after)
        print(f"envelope AFTER re-wrap: {ENV_AFTER_PATH} ({len(env_after)} B)")
        print(f"envelope-after sha256: {_sha256(env_after)}")
        print(f"envelope-after sha384: {hashlib.sha384(env_after).hexdigest()}")
        parsed_after = parse_envelope(env_after)
        report_after = _field_report(parsed_after)
        print("envelope AFTER (parsed fields, hashes only):")
        print(json.dumps(report_after, indent=2))
        step("7-rewrap-object-to-epoch-2",
             migrated["epoch_id"] == 2,
             f"rewrap_object(object_id, 2) -> epoch_id={migrated['epoch_id']}, "
             f"status={migrated.get('status')}")

        # Step 8 — DEMONSTRATION 1: payload byte-identity.
        # Precisely what is compared: parse_envelope() splits the
        # NVQ4 envelope into header/wrapping fields and the payload
        # component `body_ciphertext` (the AES-GCM ciphertext of the
        # document, incl. its 16 B GCM tag). We compare (a) the raw
        # body_ciphertext BYTES for equality, (b) their SHA-256,
        # (c) the envelope-carried body_digest (SHA-384 of the body
        # ciphertext), and (d) the full-envelope hashes, which MUST
        # differ. Per-field comparison then shows which
        # header/wrapping fields changed (epochs, KEM ciphertexts,
        # wrapped DEK, header hash, tag) and which did not.
        body_same = parsed_before.body_ciphertext == parsed_after.body_ciphertext
        digest_same = parsed_before.body_digest == parsed_after.body_digest
        full_differs = env_before != env_after
        changed, unchanged = [], []
        for key in report_before:
            (unchanged if report_before[key] == report_after[key]
             else changed).append(key)
        print(f"body_ciphertext bytes equal: {body_same}")
        print(f"body_ciphertext sha256 before: {_sha256(parsed_before.body_ciphertext)}")
        print(f"body_ciphertext sha256 after:  {_sha256(parsed_after.body_ciphertext)}")
        print(f"body_digest (SHA-384) equal: {digest_same}")
        print(f"full envelope bytes differ: {full_differs}")
        print(f"fields CHANGED across re-wrap: {changed}")
        print(f"fields UNCHANGED across re-wrap: {unchanged}")
        step("8-payload-body-ciphertext-byte-identical",
             body_same and digest_same and full_differs
             and migrated["body_digest"] == sealed["body_digest"],
             "body_ciphertext bytes + body_digest identical; full "
             "envelope differs; changed fields are header/wrapping "
             f"only: {changed}")

        # Step 9 — DEMONSTRATION 2: Passport REWRAP event binding
        # predecessor -> successor. Read the durable transparency
        # log JSONL directly (not service memory): find this
        # object's passport_entry records; the rewrap entry's
        # chain prev_hash must equal the seal entry's entry_hash,
        # its header_hash must equal the PREDECESSOR envelope's
        # header hash, its epoch must be 2, and extra[0] must equal
        # SHA-384 of the successor envelope bytes.
        svc.flush_passport_log()
        entries = []
        for line in LOG_PATH.read_text().splitlines():
            rec = json.loads(line)
            if rec.get("type") == "passport_entry":
                p = rec["payload"]
                if p.get("object_id") == oid:
                    entries.append(p)
        print("passport entries for object (from log file):")
        for p in entries:
            print(json.dumps({k: p[k] for k in
                              ("seq", "event", "epoch", "entry_hash",
                               "prev_hash", "header_hash")}, indent=2))
            print(f"  extra: {p.get('extra')}")
        seal_entries = [p for p in entries if p["event"] == "seal"]
        rewrap_entries = [p for p in entries if p["event"] == "rewrap"]
        rw = rewrap_entries[0] if rewrap_entries else {}
        succ_hash_ok = (
            bool(rw.get("extra"))
            and rw["extra"][0] == hashlib.sha384(env_after).hexdigest())
        chain_ok = (
            len(seal_entries) == 1 and len(rewrap_entries) == 1
            and rw["prev_hash"] == seal_entries[0]["entry_hash"]
            and rw["epoch"] == 2
            and rw["header_hash"] == parsed_before.header_hash.hex()
            and succ_hash_ok)
        step("9-passport-rewrap-event-binds-predecessor-successor", chain_ok,
             f"seal seq={seal_entries[0]['seq'] if seal_entries else '?'} "
             f"entry_hash={seal_entries[0]['entry_hash'][:24] if seal_entries else '?'}…; "
             f"rewrap seq={rw.get('seq')} epoch={rw.get('epoch')} "
             f"prev_hash==seal entry_hash: "
             f"{rw.get('prev_hash') == (seal_entries[0]['entry_hash'] if seal_entries else None)}; "
             f"rewrap header_hash==predecessor header_hash: "
             f"{rw.get('header_hash') == parsed_before.header_hash.hex()}; "
             f"extra[0]==SHA-384(successor envelope): {succ_hash_ok}")

        # Step 10 — DEMONSTRATION 3: migrated object opens to
        # byte-identical plaintext.
        opened_after = svc.open_object(oid)
        step("10-open-after-migration-byte-identical",
             opened_after == body and _sha256(opened_after) == pt_hash,
             f"opened {len(opened_after)} B, opened sha256="
             f"{_sha256(opened_after)} == plaintext sha256; "
             f"matches track29 expected: {_sha256(opened_after) == EXPECTED_PLAINTEXT_SHA256}")
        assert opened_after == body, "MIGRATED OPEN != SEALED PLAINTEXT"

        # Step 11 — Passport verification from the log (F2 verifier +
        # F7 SUCCESSOR-BINDING) for the migrated object.
        verdict = svc.verify_from_log(oid)
        print("verify_from_log verdict (migrated object):")
        print(json.dumps(verdict, indent=2))
        step("11-verify-from-log-after-rewrap",
             verdict["verdict"] == "VERIFIED-LOCAL"
             and verdict["steps"].get("SUCCESSOR-BINDING") == "PASS"
             and verdict["steps"].get("LIVE-EPOCH-NOT-BURNED") == "PASS",
             f"verdict={verdict['verdict']}, SUCCESSOR-BINDING="
             f"{verdict['steps'].get('SUCCESSOR-BINDING')}, labels={verdict['labels']}")

        # Step 12 — governance: a valid F4 ACT revocation (family-
        # wide ML-KEM, complete artefact, 7-of-9) blocks new VAULT
        # seals; clearing it restores sealing (demo step 8 shape).
        act = make_revocation(feed, privs)
        feed.revocations.append(act)
        blocked = False
        try:
            svc.seal_object(b"blocked", "VAULT", 2)
        except SealError as e:
            blocked = "revocation ACT" in str(e)
        feed.revocations.clear()
        probe = svc.seal_object(b"post-revocation-clear-probe", "VAULT", 2,
                                label="probe", chain="feed-test")
        step("12-feed-act-revocation-blocks-then-clear-restores",
             blocked and probe["object_id"] != "",
             "R1 ML-KEM family-wide ACT revocation refused a VAULT "
             "seal in epoch 2; after clearing, a probe seal succeeded")

        # Step 13 — F5 burn of epoch 1: the predecessor epoch's keys
        # are destroyed through the burn machine; the predecessor
        # envelope must then fail to open with ERR-OPEN-FAILED while
        # the migrated successor still opens byte-identically.
        audit = svc.burn_epoch(1)
        print(f"burn audit: {json.dumps(audit, default=str)[:600]}")
        epoch1 = svc.db.get_epoch(1)
        old_open_failed = False
        try:
            svc.open_envelope_bytes(env_before)
        except OpenFailed as e:
            old_open_failed = str(e) == "ERR-OPEN-FAILED"
        still_opens = svc.open_object(oid) == body
        step("13-burn-epoch-1-predecessor-dead-successor-opens",
             audit["declared"] == "BURNED"
             and epoch1["status"] == "BURNED"
             and old_open_failed and still_opens,
             f"declared={audit['declared']}, epoch1 status="
             f"{epoch1['status']}, predecessor open ERR-OPEN-FAILED="
             f"{old_open_failed}, successor opens byte-identical="
             f"{still_opens}, vendor audit old-fail="
             f"{audit['vendor']['old_epoch_open_failures']}, new-ok="
             f"{audit['vendor']['new_epoch_open_successes']}")

        # Step 14 — verify from the log again after the burn.
        verdict2 = svc.verify_from_log(oid)
        print("verify_from_log verdict (after burn):")
        print(json.dumps(verdict2, indent=2))
        step("14-verify-from-log-after-burn",
             verdict2["verdict"] == "VERIFIED-LOCAL"
             and verdict2["steps"].get("SUCCESSOR-BINDING") == "PASS"
             and verdict2["steps"].get("LIVE-EPOCH-NOT-BURNED") == "PASS",
             f"verdict={verdict2['verdict']} after epoch-1 burn")

        # Step 15 — operator-absent verification: export bundle,
        # standalone F2 CLI in a separate process (bundle = seal
        # envelope, as in track29/demo; the successor binding is the
        # service-side check already shown at steps 11/14).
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
        step("15-standalone-bundle-verify-verified",
             proc.returncode == 0 and out.get("verdict") == "VERIFIED",
             f"separate process, bundle files only: exit "
             f"{proc.returncode}, verdict {out.get('verdict')!r}")

        svc.close()
    except Exception:
        traceback.print_exc()
        print("[FAIL] track31 aborted with exception")
        return 1

    passed = sum(1 for _, ok in results if ok)
    print(f"\n{passed}/{len(results)} steps PASS")
    if passed == len(results):
        print("TRACK31 RESULT: ALL STEPS PASS")
        return 0
    print("TRACK31 RESULT: FAIL")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
