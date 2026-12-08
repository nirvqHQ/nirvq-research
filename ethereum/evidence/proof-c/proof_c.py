"""Track 25 PROOF (c): failure proofs against real NIRVQ code.

Tests:
  POS  positive control: untampered envelope open succeeds (exact plaintext)
  T1   insufficient custodian quorum (ThresholdKeyService 5-of... t=3, present 2)
  T2   byte-tampered envelope (flip last byte / tag byte in a copy)
  T3   open after epoch burn of sealing epoch (rewrap->verify->mark->burn, then old open)
  T4   tampered Passport/log entry (modified copy of log.jsonl) -> auditor rejects
       plus T4-POS: untampered log verifies (auditor exit 0)

Each test prints a structured RESULT line and full traceback on failure paths.
Exit code 0 iff every negative test failed as required AND positives succeeded.
"""
import hashlib, json, subprocess, sys, traceback
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3] / "nirvq-prod-verify" / "nirvq-system-main"
# Actually evidence/proof-c is under nirvq-ethereum-paper; resolve robustly:
ROOT = Path.home() / "workspace/nirvq-prod-verify/nirvq-system-main"
sys.path.insert(0, str(ROOT / "src"))
OUT = Path(__file__).resolve().parent
PAYLOAD = b"track25-synthetic-test-payload: not-a-real-secret-0123456789"
MASTER_KEY = b"F2-demo-master-key-32-bytes-long!!"  # demo fixture from demo_third_party_verify.py

results = {}

def record(name, ok, detail):
    results[name] = {"failed_as_required_or_passed": ok, "detail": detail}
    print(f"RESULT {name}: {'PASS' if ok else 'UNEXPECTED'} :: {detail}", flush=True)

def run():
    # ---------- Setup: envelope seal with RealKemBackend ----------
    from nirvq.envelope import seal, open_envelope, parse_envelope
    from nirvq.kem import RealKemBackend
    from nirvq.keyservice import EpochStore, KeyService, LiveRegistry
    from nirvq.errors import OpenFailed

    backend = RealKemBackend()
    store = EpochStore(backend)
    ks = KeyService(store)
    store.create_epoch(1)
    store.create_epoch(2)
    env_bytes = seal(ks, "VAULT", PAYLOAD, 1)
    (OUT / "envelope.bin").write_bytes(env_bytes)
    env = parse_envelope(env_bytes)
    print(f"SEALED object_id={env.object_id.hex()} envelope_len={len(env_bytes)} epoch=1 profile=VAULT", flush=True)
    print(f"ENVELOPE_SHA256 {hashlib.sha256(env_bytes).hexdigest()}", flush=True)

    # ---------- POS: positive control ----------
    try:
        pt = open_envelope(ks, env_bytes)
        record("POS_positive_control", pt == PAYLOAD, f"open_envelope returned exact payload ({len(pt)} B)")
    except Exception as e:
        traceback.print_exc()
        record("POS_positive_control", False, f"positive control raised {type(e).__name__}: {e}")

    # ---------- T1: insufficient custodian quorum ----------
    # ThresholdKeyService: n=5, t=3. Seal same payload under threshold key, open with only 2 custodians.
    try:
        from nirvq.threshold_service import ThresholdKeyService
        from nirvq.threshold import InsufficientShares
        svc = ThresholdKeyService(5, 3, test_mode=True)
        try:
            svc.create_key("track25-k1")
            blob = svc.seal("track25-k1", PAYLOAD)
            (OUT / "threshold_blob.bin").write_bytes(blob)
            # sub-control: full quorum opens
            try:
                pt_full = svc.open("track25-k1", blob, custodians=[0, 1, 2])
                print(f"T1 sub-control full-quorum (3) open: {'OK exact' if pt_full==PAYLOAD else 'WRONG PLAINTEXT'}", flush=True)
            except Exception as e:
                traceback.print_exc()
                print(f"T1 sub-control full-quorum open UNEXPECTEDLY FAILED: {type(e).__name__}: {e}", flush=True)
            # negative: only 2 custodians (< t=3)
            try:
                pt2 = svc.open("track25-k1", blob, custodians=[0, 1])
                record("T1_insufficient_quorum", False, f"UNEXPECTED SUCCESS: open with 2/3 custodians returned {len(pt2)} B plaintext")
            except Exception as e:
                traceback.print_exc()
                record("T1_insufficient_quorum", True, f"refused with {type(e).__name__}: {e} (isinstance InsufficientShares={isinstance(e, InsufficientShares)})")
        finally:
            svc.close()
    except Exception as e:
        traceback.print_exc()
        record("T1_insufficient_quorum", False, f"setup/service error, test not executed cleanly: {type(e).__name__}: {e}")

    # ---------- T2: byte-tampered envelope ----------
    try:
        bad = bytearray(env_bytes)
        bad[-1] ^= 0x01  # flip last byte (tag field, per test_envelope.py convention)
        bad_bytes = bytes(bad)
        (OUT / "envelope_tampered.bin").write_bytes(bad_bytes)
        print(f"T2 tamper: flipped last byte offset {len(bad)-1}; tampered_sha256={hashlib.sha256(bad_bytes).hexdigest()}", flush=True)
        try:
            pt = open_envelope(ks, bad_bytes)
            record("T2_tampered_envelope", False, f"UNEXPECTED SUCCESS: tampered envelope opened, {len(pt)} B")
        except Exception as e:
            traceback.print_exc()
            record("T2_tampered_envelope", True, f"refused with {type(e).__name__}: {e}")
    except Exception as e:
        traceback.print_exc()
        record("T2_tampered_envelope", False, f"setup error: {type(e).__name__}: {e}")

    # ---------- T3: epoch burn ----------
    try:
        from nirvq.rewrap import burn_epoch, rewrap, verify_successor
        registry = LiveRegistry()
        registry.register(env.object_id, 1)
        new_env = rewrap(ks, registry, env_bytes, 2)
        ok_succ = verify_successor(ks, env_bytes, new_env, 2)
        print(f"T3 verify_successor(epoch2) returned: {ok_succ}", flush=True)
        registry.mark_verified_successor(ks, env.object_id, env_bytes, new_env, 2)
        burn_epoch(ks, registry, 1)
        print(f"T3 epoch 1 burned: store.is_burned(1)={store.is_burned(1)}", flush=True)
        (OUT / "envelope_successor_epoch2.bin").write_bytes(new_env)
        # successor should still open (proves burn targeted epoch 1, system not just broken)
        try:
            pt_new = open_envelope(ks, new_env)
            print(f"T3 successor (epoch2) open after burn: {'OK exact' if pt_new==PAYLOAD else 'WRONG PLAINTEXT'}", flush=True)
        except Exception as e:
            traceback.print_exc()
            print(f"T3 successor open UNEXPECTEDLY FAILED: {type(e).__name__}: {e}", flush=True)
        try:
            pt = open_envelope(ks, env_bytes)
            record("T3_epoch_burn", False, f"UNEXPECTED SUCCESS: envelope sealed in burned epoch 1 opened, {len(pt)} B")
        except Exception as e:
            traceback.print_exc()
            record("T3_epoch_burn", True, f"refused with {type(e).__name__}: {e}; is_burned(1)={store.is_burned(1)}")
    except Exception as e:
        traceback.print_exc()
        record("T3_epoch_burn", False, f"setup/burn error, negative test not cleanly executed: {type(e).__name__}: {e}")

    # ---------- T4: tampered Passport / transparency log ----------
    try:
        from nirvq.passport.chain import PassportChain
        from nirvq.passport.log import TransparencyLog
        from nirvq.passport.registry import RegistryView
        from nirvq.passport.threshold import CustodianSet, WitnessSet
        from nirvq.passport.verify_from_log import registry_to_json

        t4dir = OUT / "passport"
        t4dir.mkdir(exist_ok=True)
        for f in ("log.jsonl", "log.jsonl.lock"):
            (t4dir / f).unlink(missing_ok=True)
        custodians = CustodianSet(); witnesses = WitnessSet()
        chain = PassportChain(MASTER_KEY, env.object_id)
        entry = chain.append("seal", env.header_hash, 1)
        log = TransparencyLog(t4dir / "log.jsonl", custodians, witnesses, batch_size=2)
        log.append_entry(entry); log.checkpoint()
        (t4dir / "envelope.bin").write_bytes(env_bytes)
        keys = {"custodians": custodians.public_keys_hex(), "witnesses": witnesses.public_keys_hex()}
        (t4dir / "keys.json").write_text(json.dumps(keys, indent=2))
        now = datetime.now(timezone.utc)
        view = RegistryView(version="reg-demo-001", view_hash=hashlib.sha384(b"demo-registry-state").digest(),
                            fetched_at=now, heartbeat_at=now, epochs={1})
        (t4dir / "registry.json").write_text(json.dumps(registry_to_json(view), indent=2))
        print(f"T4 log records={len(log.records)} checkpoints={len(log.checkpoints())}", flush=True)

        def audit(log_path):
            cmd = [sys.executable, "-m", "nirvq.passport.verify_from_log",
                   "--log", str(log_path), "--keys", str(t4dir/"keys.json"),
                   "--envelope", str(t4dir/"envelope.bin"), "--registry", str(t4dir/"registry.json")]
            import os
            envv = {"PATH": "/usr/bin:/bin", "PYTHONPATH": str(ROOT/"src")}
            envv.update({k: v for k, v in os.environ.items() if k in ("OQS_INSTALL_PATH","HOME","LD_LIBRARY_PATH")})
            p = subprocess.run(cmd, capture_output=True, text=True, env=envv)
            return p

        p_ok = audit(t4dir / "log.jsonl")
        print(f"T4-POS auditor stdout:\n{p_ok.stdout.strip()}\nT4-POS exit={p_ok.returncode} stderr={p_ok.stderr.strip()[-500:]}", flush=True)
        record("T4POS_untampered_log_verifies", p_ok.returncode == 0, f"auditor exit={p_ok.returncode}")

        # Tamper a copy: modify the first log line's JSON — flip a character inside a hex/string value.
        orig = (t4dir / "log.jsonl").read_text()
        lines = orig.splitlines()
        print(f"T4 original first log line (first 300 chars): {lines[0][:300]}", flush=True)
        obj = json.loads(lines[0])
        # Tamper generically: alter the first string value found at top level that looks like a hash/event
        tampered_obj = json.loads(lines[0])
        def tamper(o):
            if isinstance(o, dict):
                for k, v in o.items():
                    if isinstance(v, str) and len(v) >= 8:
                        o[k] = ("0" if v[0] != "0" else "1") + v[1:]
                        return k
                    if isinstance(v, (dict, list)):
                        r = tamper(v)
                        if r: return r
            elif isinstance(o, list):
                for v in o:
                    r = tamper(v)
                    if r: return r
            return None
        field = tamper(tampered_obj)
        lines[0] = json.dumps(tampered_obj)
        tampered_path = t4dir / "log_tampered.jsonl"
        tampered_path.write_text("\n".join(lines) + "\n")
        print(f"T4 tampered field (first string >=8 chars, first char flipped): {field}", flush=True)
        p_bad = audit(tampered_path)
        print(f"T4 auditor stdout:\n{p_bad.stdout.strip()}\nT4 exit={p_bad.returncode} stderr={p_bad.stderr.strip()[-1000:]}", flush=True)
        record("T4_tampered_passport_log", p_bad.returncode != 0,
               f"auditor exit={p_bad.returncode} (expected non-zero/FAILED); stdout_head={p_bad.stdout.strip()[:300]!r}")
    except Exception as e:
        traceback.print_exc()
        record("T4_tampered_passport_log", False, f"setup error, test not cleanly executed: {type(e).__name__}: {e}")

    print("\nSUMMARY_JSON " + json.dumps(results, indent=2), flush=True)
    all_ok = all(v["failed_as_required_or_passed"] for v in results.values())
    print("OVERALL: " + ("ALL AS REQUIRED" if all_ok else "AT LEAST ONE UNEXPECTED RESULT"), flush=True)
    return 0 if all_ok else 1

if __name__ == '__main__':
    sys.exit(run())
