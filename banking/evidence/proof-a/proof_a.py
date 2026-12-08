#!/usr/bin/env python3
"""TRACK 23 PROOF (a) — NIRVQ-BANKING paper: seal -> open -> Passport-verify
a synthetic BANKING archive with the real NIRVQ code (NVQ4).

Run from the NIRVQ main tree with its venv:
  cd ~/workspace/nirvq-prod-verify/nirvq-system-main
  PYTHONPATH=src .venv/bin/python <this script> --out <evidence dir>

ALL test data is SYNTHETIC / fabricated only:
- key-ceremony record: invented ceremony id, dummy custodian names
  ("Custodian A" ... "Custodian E"), all-zero / repeated-pattern hex for
  component checksums — NO real key material, NO real ceremony.
- KYC-style archive: invented person "Test Person", dummy document
  numbers ("P0000000"), fake dates — clearly labelled SYNTHETIC inside
  the payload itself. NOT a real customer record.
No real keys, no real personal data, no real funds.
"""
import argparse, hashlib, json, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path.home() / "workspace/nirvq-prod-verify/nirvq-system-main"
sys.path.insert(0, str(REPO / "src"))

from nirvq.envelope import open_envelope, parse_envelope, seal
from nirvq.kem import RealKemBackend, _load_oqs
from nirvq.keyservice import EpochStore, KeyService
from nirvq.passport.chain import PassportChain
from nirvq.passport.log import TransparencyLog
from nirvq.passport.registry import RegistryView
from nirvq.passport.threshold import CustodianSet, WitnessSet
from nirvq.passport.verify_from_log import registry_to_json

MASTER_KEY = b"track23-banking-master-key-32byt"  # demo fixture only (32 B)

def build_key_ceremony_record() -> dict:
    custodians = []
    for i, name in enumerate(["Custodian A", "Custodian B", "Custodian C",
                              "Custodian D", "Custodian E"], start=1):
        custodians.append({
            "name": name,
            "role": "key-component holder (fictional)",
            "share_index": i,
            # placeholder pattern hex only — NOT a real key component
            "component_checksum_sha256": ("%02x" % (i * 17)) * 32,
            "component_present": True,
        })
    return {
        "record_type": "KEY-CEREMONY-RECORD (SYNTHETIC TEST)",
        "synthetic": True,
        "warning": ("SYNTHETIC TEST DATA ONLY - fabricated ceremony record; "
                    "custodians are dummy names and component checksums are "
                    "all-zero/repeated-pattern placeholders; NO real key material"),
        "ceremony_id": "CER-SYNTHETIC-2026-0001",
        "institution": "Test Bank (fictional)",
        "ceremony_date": "2026-01-15",
        "ceremony_type": "HSM master-key generation ceremony (fabricated)",
        "location": "Test Data Centre (fictional)",
        "threshold_scheme": "3-of-5",
        "custodians": custodians,
        "hsm": {
            "vendor": "Synthetic HSM (fictional)",
            "serial_number": "HSM-00000000",
            "firmware_version": "0.0.0-test",
        },
        "master_key_check_value_kcv": "000000",
        "ceremony_transcript_checksum_sha256": "00" * 32,
        "outcome": "SYNTHETIC-SUCCESS (fabricated)",
    }

def build_kyc_archive() -> dict:
    return {
        "record_type": "KYC-ARCHIVE (SYNTHETIC TEST)",
        "synthetic": True,
        "warning": ("SYNTHETIC TEST DATA ONLY - invented person and dummy "
                    "document numbers; NOT a real customer record"),
        "archive_id": "KYC-SYNTHETIC-2026-0001",
        "customer": {
            "full_name": "Test Person",
            "customer_id": "CUST-SYNTHETIC-0001",
            "date_of_birth": "1990-01-01",
            "nationality": "XX (fictional)",
            "address": {
                "line1": "1 Test Street",
                "city": "Test City",
                "postal_code": "00000",
                "country": "XX (fictional)",
            },
        },
        "documents": [
            {"type": "passport",
             "number": "P0000000",
             "issuing_country": "XX (fictional)",
             "issue_date": "2020-01-01",
             "expiry_date": "2030-01-01",
             "document_image_checksum_sha256": "00" * 32},
            {"type": "national_id",
             "number": "ID-0000000",
             "issuing_country": "XX (fictional)",
             "issue_date": "2019-01-01",
             "expiry_date": "2029-01-01",
             "document_image_checksum_sha256": "ff" * 32},
        ],
        "verification": {
            "status": "SYNTHETIC-PASS (fabricated)",
            "verified_on": "2026-01-16",
            "method": "dummy-document-check (fictional)",
            "risk_rating": "LOW (synthetic)",
        },
    }

def build_bundle() -> bytes:
    manifest = {
        "archive_type": "banking archive (SYNTHETIC TEST)",
        "institution": "Test Bank (fictional)",
        "warning": ("TEST DATA ONLY - fabricated key-ceremony record + "
                    "fabricated KYC-style archive; no real keys, no real "
                    "personal data, no real funds"),
        "files": ["key-ceremony-record-synthetic.json",
                  "kyc-archive-synthetic.json"],
    }
    bundle = {"key_ceremony_record": build_key_ceremony_record(),
              "kyc_archive": build_kyc_archive(),
              "manifest": manifest}
    return json.dumps(bundle, sort_keys=True, indent=2).encode("utf-8")

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    results = []

    oqs = _load_oqs()
    print(f"liboqs version: {oqs.oqs_version()}")
    print(f"python: {sys.version.split()[0]}")

    original = build_bundle()
    (out / "original_archive.json").write_bytes(original)
    print(f"[setup] original bundle: {len(original)} B, sha256={hashlib.sha256(original).hexdigest()}")

    # Step 1 - seal with NIRVQ (NVQ4, REAL-KEM, profile VAULT, epoch 1)
    backend = RealKemBackend()
    store = EpochStore(backend)
    ks = KeyService(store)
    store.create_epoch(1)
    env_bytes = seal(ks, "VAULT", original, 1)
    env = parse_envelope(env_bytes)
    (out / "envelope.bin").write_bytes(env_bytes)
    ok1 = env_bytes[:4] == b"NVQ4"
    print(f"[step1] SEAL: envelope {len(env_bytes)} B, magic={env_bytes[:4]!r}, "
          f"object_id={env.object_id.hex()[:16]}..., header_hash={env.header_hash.hex()[:16]}...")
    results.append(("1-seal-NVQ4", ok1))

    # Step 2 - open back and byte-compare
    opened = open_envelope(ks, env_bytes, expected_profile="VAULT")
    (out / "opened_archive.json").write_bytes(opened)
    ok2 = opened == original
    print(f"[step2] OPEN: opened {len(opened)} B, byte-identical to original: {ok2}, "
          f"sha256 match: {hashlib.sha256(opened).hexdigest() == hashlib.sha256(original).hexdigest()}")
    results.append(("2-open-byte-compare", ok2))

    # Step 3 - Passport chain + transparency log, then third-party verify
    custodians = CustodianSet(); witnesses = WitnessSet()
    chain = PassportChain(MASTER_KEY, env.object_id)
    entry = chain.append("seal", env.header_hash, 1)
    log = TransparencyLog(out / "log.jsonl", custodians, witnesses, batch_size=2)
    log.append_entry(entry); log.checkpoint()
    (out / "keys.json").write_text(json.dumps(
        {"custodians": custodians.public_keys_hex(),
         "witnesses": witnesses.public_keys_hex()}, indent=2))
    now = datetime.now(timezone.utc)
    view = RegistryView(version="reg-track23-banking-001",
                        view_hash=hashlib.sha384(b"track23-banking-registry-state").digest(),
                        fetched_at=now, heartbeat_at=now, epochs={1})
    (out / "registry.json").write_text(json.dumps(registry_to_json(view), indent=2))
    print(f"[step3] PASSPORT: log records={len(log.records)}, checkpoints={len(log.checkpoints())}, "
          f"head_attestations={len(log.head_attestations())}")

    import os
    env_vars = dict(os.environ); env_vars["PYTHONPATH"] = str(REPO / "src")
    proc = subprocess.run(
        [sys.executable, "-m", "nirvq.passport.verify_from_log",
         "--log", str(out / "log.jsonl"), "--keys", str(out / "keys.json"),
         "--envelope", str(out / "envelope.bin"),
         "--registry", str(out / "registry.json")],
        capture_output=True, text=True, env=env_vars, timeout=180)
    (out / "verify_stdout.txt").write_text(proc.stdout)
    (out / "verify_stderr.txt").write_text(proc.stderr)
    print("[step3] auditor stdout:"); print(proc.stdout.strip())
    if proc.stderr.strip():
        print("[step3] auditor stderr (tail):", proc.stderr.strip()[-1000:])
    print(f"[step3] auditor exit code: {proc.returncode}")
    verdict = None
    raw = proc.stdout
    if "{" in raw:
        try: verdict = json.loads(raw[raw.index("{"):]).get("verdict")
        except Exception as e: print(f"[step3] verdict JSON parse failed: {e}")
    ok3 = proc.returncode == 0 and verdict == "VERIFIED"
    print(f"[step3] verdict={verdict!r}")
    results.append(("3-passport-third-party-verify", ok3))

    passed = sum(1 for _, ok in results if ok)
    for name, ok in results:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}")
    print(f"PROOF-A RESULT: {passed}/{len(results)} PASS")
    return 0 if passed == len(results) else 1

if __name__ == "__main__":
    raise SystemExit(main())
