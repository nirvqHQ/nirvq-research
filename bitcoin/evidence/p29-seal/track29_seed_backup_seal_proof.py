#!/usr/bin/env python3
"""TRACK 29 — SEED-BACKUP SEAL PROOF (executed evidence).

Seals a SYNTHETIC seed-backup document under the NIRVQ production
wired sealing service (WiredSealingService, F1 threshold key backend,
REAL-KEM liboqs backend), opens it back, asserts byte-identical
plaintext, then verifies the object's Passport / transparency-log
chain two ways:
  (a) in-process: svc.verify_from_log()  (F2 ThirdPartyVerifier), and
  (b) operator-absent: svc.export_verification_bundle() followed by a
      SEPARATE PROCESS running only
      ``python -m nirvq.passport.verify_from_log`` over the exported
      bundle files (log + public keys + registry + seal envelope).

SAFETY: the ONLY mnemonic material in this track is the published
BIP-39 test vector for 128-bit all-zero entropy:
"abandon" x11 + "about". It is a public test vector, never a real
seed. No real seed, key, or entropy is used anywhere. The extended
public key below is DERIVED from that public test vector (BIP-39
seed -> BIP-32 -> BIP-84 testnet account path m/84'/1'/0') purely so
the synthetic backup document carries a realistic descriptor
template; it is labelled TEST VECTOR in the document itself.

Run (from the NIRVQ tree root, repo venv):
    .venv/bin/python <track29>/track29_seed_backup_seal_proof.py
All state (object store DB, Passport log, bundle) is written inside
the track29 directory next to this script.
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
# Synthetic plaintext: published BIP-39 test vector ONLY.
# 128-bit all-zero entropy -> "abandon" x11 + "about"
# (checksum = top 4 bits of SHA-256(16 zero bytes) = 0x3 -> last word
# index 3 = "about" in the BIP-39 English word list order
# abandon=0, ability=1, able=2, about=3).
# ----------------------------------------------------------------------
TEST_MNEMONIC_12 = " ".join(["abandon"] * 11 + ["about"])
TEST_ENTROPY_ZERO_16 = bytes(16)

# ----------------------------------------------------------------------
# Minimal BIP-32 derivation (public material only is exported).
# secp256k1 point arithmetic in pure Python — test-vector key material
# only; this is fixture construction, not wallet software.
# ----------------------------------------------------------------------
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
    """(master_fingerprint_hex, tpub) for m/84'/1'/0' from the vector."""
    seed = hashlib.pbkdf2_hmac(
        "sha512",
        unicodedata.normalize("NFKD", TEST_MNEMONIC_12).encode("utf-8"),
        b"mnemonic", 2048, 64)
    print(f"BIP-39 seed (published test vector): {seed.hex()}")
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
        bytes.fromhex("043587cf")  # testnet xpub version bytes (tpub)
        + bytes([depth]) + parent_fp + child_num.to_bytes(4, "big")
        + c + b"\x00" + k.to_bytes(32, "big"))
    return master_fp.hex(), _b58check(payload)


def build_backup_document() -> bytes:
    fp, tpub = derive_testnet_bip84_account()
    print(f"master fingerprint (test vector): {fp}")
    print(f"testnet account xpub m/84'/1'/0' (test vector): {tpub}")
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
# Track state (all inside track29/)
# ----------------------------------------------------------------------
STORE_DIR = HERE / "store"
DB_PATH = STORE_DIR / "track29.db"
LOG_PATH = STORE_DIR / "track29.log.jsonl"
BUNDLE_DIR = HERE / "bundle"
PLAINTEXT_PATH = HERE / "synthetic_seed_backup.json"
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
        # Step 0 — test-vector self-check.
        cs = hashlib.sha256(TEST_ENTROPY_ZERO_16).digest()[0]
        words = TEST_MNEMONIC_12.split()
        ok = (cs >> 4 == 0x3 and len(words) == 12
              and words[:11] == ["abandon"] * 11 and words[11] == "about")
        step("0-test-vector-checksum", ok,
             f"SHA-256(16 zero bytes)[0]=0x{cs:02x} (top nibble 0x3 -> "
             f"last word index 3 = 'about'), 12 words")

        _reset_track_files()

        # Step 1 — build the synthetic backup document (plaintext).
        body = build_backup_document()
        PLAINTEXT_PATH.write_bytes(body)
        print(f"plaintext document: {PLAINTEXT_PATH} ({len(body)} B)")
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

        # Step 2 — construct the production wired service: real KEM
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

        # Step 3 — create epoch 1 (F1 threshold DKG).
        e1 = svc.create_epoch(1)
        step("2-create-threshold-epoch-1", e1["status"] == "ACTIVE",
             f"status={e1['status']}; detail={e1['detail']}")

        # Step 4 — beacon gate: heartbeat, then seal is allowed.
        hb = beacon.emit_heartbeat()
        accepted, _why = client.accept_heartbeat(hb)
        allowed, reason, _policy = svc.may_seal()
        step("3-beacon-heartbeat-accepted-may-seal", accepted and allowed,
             f"heartbeat accepted={accepted}, may_seal=({allowed}, {reason})")

        # Step 5 — SEAL the synthetic backup document (profile VAULT:
        # ML-KEM-768 + HQC-192 per PROFILE_FAMILIES).
        sealed = svc.seal_object(body, "VAULT", 1,
                                 label="seed-backup-track29",
                                 chain="bitcoin")
        oid = sealed["object_id"]
        print(f"sealed object metadata: {json.dumps(sealed, indent=2)}")
        env_bytes = svc.get_object_envelope(oid, 1)
        ENVELOPE_PATH.write_bytes(env_bytes)
        print(f"sealed envelope: {ENVELOPE_PATH} ({len(env_bytes)} B)")
        print(f"envelope sha256: {hashlib.sha256(env_bytes).hexdigest()}")
        step("4-seal-seed-backup-vault-epoch-1", bool(oid),
             f"object_id={oid}, envelope_bytes={sealed['envelope_bytes']}, "
             f"body_digest={sealed['body_digest'][:32]}…")

        # Step 6 — OPEN it back; byte-identical assertion.
        opened = svc.open_object(oid)
        identical = opened == body
        step("5-open-byte-identical", identical,
             f"opened {len(opened)} B, plaintext {len(body)} B, "
             f"equal={identical}, opened sha256="
             f"{hashlib.sha256(opened).hexdigest()}")
        assert identical, "OPENED PLAINTEXT != SEALED PLAINTEXT"

        # Step 7 — in-process Passport verification from the log alone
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

        # Step 8 — operator-absent verification: export the bundle,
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
        print("[FAIL] track29 aborted with exception")
        return 1

    passed = sum(1 for _, ok in results if ok)
    print(f"\n{passed}/{len(results)} steps PASS")
    if passed == len(results):
        print("TRACK29 RESULT: ALL STEPS PASS")
        return 0
    print("TRACK29 RESULT: FAIL")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
