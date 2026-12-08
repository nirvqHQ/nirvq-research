#!/usr/bin/env python3
"""TRACK 23 PROOF A (Solana paper): seal -> open -> Passport-verify a
synthetic Solana validator-keypair-style backup with the real NIRVQ
code (NVQ4).

Run from the NIRVQ main tree with its venv:
  cd ~/workspace/nirvq-prod-verify/nirvq-system-main
  PYTHONPATH=src .venv/bin/python <this script> --out <evidence dir>

ALL test data is SYNTHETIC / TEST ONLY:
- "keypair": 64 bytes from os.urandom, formatted as a
  solana-keygen-style JSON array of 64 byte values. The bytes are NOT
  an Ed25519 seed/public-key pair (the second 32 bytes are not derived
  from the first 32), so this is NOT a real or usable wallet/validator
  keypair and controls no funds and no validator.
- vote / withdrawer pubkeys: dummy base58-alphabet pattern strings,
  clearly labelled TEST, not real accounts.
No real keys, no real funds.
"""
import argparse, hashlib, json, os, subprocess, sys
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

MASTER_KEY = b"track23-solana-master-key-32byte"  # demo fixture only (32 B)
assert len(MASTER_KEY) == 32

# Dummy base58-alphabet pattern strings (TEST ONLY, not real accounts).
# Solana pubkeys are base58 encodings of 32 bytes (32-44 chars).
DUMMY_VOTE_PUBKEY = "TESTvote1111111111111111111111111111111111"
DUMMY_WITHDRAWER_PUBKEY = "TESTwithdrawer1111111111111111111111111111"
DUMMY_IDENTITY_PUBKEY = "TESTidentity111111111111111111111111111111"


def build_bundle(keypair_bytes: list) -> bytes:
    manifest = {
        "backup_type": "validator identity keypair backup (SYNTHETIC TEST)",
        "chain": "solana-test-fixture",
        "cluster": "TEST ONLY - no cluster, no validator, no funds",
        "validator_identity_pubkey_dummy": DUMMY_IDENTITY_PUBKEY,
        "vote_pubkey_dummy": DUMMY_VOTE_PUBKEY,
        "withdrawer_pubkey_dummy": DUMMY_WITHDRAWER_PUBKEY,
        "warning": ("TEST DATA ONLY - 64 os.urandom bytes formatted as a "
                    "solana-keygen-style JSON array; the bytes are NOT a "
                    "derived Ed25519 seed/pubkey pair, so this is not a "
                    "real or usable keypair; dummy pubkeys; no real keys, "
                    "no real funds"),
        "files": ["validator-keypair-synthetic.json"],
    }
    keypair_file = {
        "description": ("SYNTHETIC TEST ONLY - solana-keygen-style JSON "
                        "array of 64 byte values; NOT a real keypair"),
        "format": "JSON array of 64 integers (0-255), solana-keygen style",
        "keypair_bytes": keypair_bytes,
    }
    bundle = {"validator_keypair_file": keypair_file, "manifest": manifest}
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

    # Synthetic keypair-style payload: 64 random bytes, NOT derived
    # (second half is not the Ed25519 public key of the first half).
    keypair_bytes = list(os.urandom(64))
    (out / "validator-keypair-synthetic.json").write_text(
        json.dumps(keypair_bytes))
    print(f"[setup] synthetic keypair file: 64 bytes (JSON array), "
          f"sha256 of raw bytes={hashlib.sha256(bytes(keypair_bytes)).hexdigest()}")

    original = build_bundle(keypair_bytes)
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
    view = RegistryView(version="reg-track23-solana-001",
                        view_hash=hashlib.sha384(b"track23-solana-registry-state").digest(),
                        fetched_at=now, heartbeat_at=now, epochs={1})
    (out / "registry.json").write_text(json.dumps(registry_to_json(view), indent=2))
    print(f"[step3] PASSPORT: log records={len(log.records)}, checkpoints={len(log.checkpoints())}, "
          f"head_attestations={len(log.head_attestations())}")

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
