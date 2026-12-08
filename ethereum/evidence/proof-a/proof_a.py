#!/usr/bin/env python3
"""TRACK 23 PROOF (a): seal -> open -> Passport-verify a synthetic
validator-keystore-style backup with the real NIRVQ code (NVQ4).

Run from the NIRVQ main tree with its venv:
  cd ~/workspace/nirvq-prod-verify/nirvq-system-main
  PYTHONPATH=src .venv/bin/python <this script> --out <evidence dir>

ALL test data is SYNTHETIC / published-test values only:
- mnemonic: well-known BIP-39 TEST VECTOR mnemonic
  "legal winner thank year wave sausage worth useful legal winner
   thank year wave sausage worth useful legal will"
  (the published test vector for entropy 0x7f7f...7f; NOT a real seed)
- keystore: fabricated EIP-2335-STYLE JSON with dummy hex fields
  (all-zero / repeated-pattern placeholders), NOT a real keystore,
  NOT decryptable, protects NO real key.
- pubkey: dummy repeated-pattern hex, NOT a real validator key.
No real keys, no real funds.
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

MASTER_KEY = b"track23-proof-a-master-key-32byt"  # demo fixture only (32 B)
TEST_MNEMONIC = ("legal winner thank year wave sausage worth useful "
                 "legal winner thank year wave sausage worth useful "
                 "legal will")

def build_bundle() -> bytes:
    keystore = {
        "description": "SYNTHETIC TEST ONLY - fabricated EIP-2335-style keystore, dummy values, no real key",
        "pubkey": "aa" * 48,
        "uuid": "00000000-0000-4000-8000-000000000023",
        "crypto": {
            "kdf": {"function": "scrypt",
                    "params": {"dklen": 32, "n": 262144, "r": 8, "p": 1,
                               "salt": "00" * 32},
                    "message": ""},
            "checksum": {"function": "sha256", "params": {},
                         "message": "00" * 32},
            "cipher": {"function": "aes-128-ctr",
                       "params": {"iv": "00" * 16},
                       "message": "00" * 32},
        },
        "version": 4,
    }
    manifest = {
        "backup_type": "validator-keystore-style backup (SYNTHETIC TEST)",
        "validator_index": 0,
        "chain": "ethereum-test-fixture",
        "test_mnemonic_bip39_published_vector": TEST_MNEMONIC,
        "warning": "TEST DATA ONLY - published BIP-39 test vector + dummy keystore fields; no real keys, no real funds",
        "files": ["keystore-synthetic.json"],
    }
    bundle = {"keystore": keystore, "manifest": manifest}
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
    (out / "original_backup.json").write_bytes(original)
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
    (out / "opened_backup.json").write_bytes(opened)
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
    view = RegistryView(version="reg-track23-001",
                        view_hash=hashlib.sha384(b"track23-registry-state").digest(),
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
