"""Track 25 PROOF C (Solana paper): failure proofs against real NIRVQ code.

Payload: SYNTHETIC TEST payload only — a throwaway Solana-style keypair
backup (JSON: derivation path m/44'/501'/0'/0' + 64 secret-key bytes
0x00..0x3f). Not a real keypair, never funded, generated deterministically
for this proof.

Tests:
  POS  positive control: untampered envelope open succeeds (exact plaintext)
  T1   insufficient custodian quorum (ThresholdKeyService t=3, present 2)
  T2   byte-tampered envelope (flip last byte in a copy)
  T3   open after epoch burn of sealing epoch (rewrap->verify->mark->burn,
       then old open must refuse; epoch-2 successor must still open)
  T3b  PR #14 regression path: after a wired F5 governance burn of epoch 1,
       post-burn reconstruction of the burned epoch's anchor/epoch material
       via the F1 EpochKeyService (svc.epoch_keys / svc.reconstruct_epoch_secret)
       must be REFUSED; pre-burn reconstruction control must succeed and the
       epoch-2 control must still succeed after the burn.
  T4   tampered Passport/log entry (modified copy of log.jsonl) -> auditor
       rejects; T4-POS: untampered log verifies (auditor exit 0)

Each test prints a structured RESULT line and full traceback on failure paths.
Exit code 0 iff every negative test failed as required AND positives succeeded.
"""
import hashlib, json, shutil, subprocess, sys, traceback
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path.home() / "workspace/nirvq-prod-verify/nirvq-system-main"
sys.path.insert(0, str(ROOT / "src"))
OUT = Path(__file__).resolve().parent

# Synthetic TEST payload: throwaway Solana-style keypair backup.
PAYLOAD = json.dumps({
    "use_case": "Solana keypair backup — SYNTHETIC TEST DATA ONLY",
    "chain": "solana",
    "derivation": "m/44'/501'/0'/0'",
    "secret_key_bytes_hex": bytes(range(64)).hex(),
    "warning": "TEST ONLY — deterministic bytes 0x00..0x3f, not a real keypair, never funded",
}, sort_keys=True).encode()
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
    print(f"PAYLOAD_LEN {len(PAYLOAD)} PAYLOAD_SHA256 {hashlib.sha256(PAYLOAD).hexdigest()}", flush=True)

    # ---------- POS: positive control ----------
    try:
        pt = open_envelope(ks, env_bytes)
        record("POS_positive_control", pt == PAYLOAD, f"open_envelope returned exact payload ({len(pt)} B)")
    except Exception as e:
        traceback.print_exc()
        record("POS_positive_control", False, f"positive control raised {type(e).__name__}: {e}")

    # ---------- T1: insufficient custodian quorum ----------
    try:
        from nirvq.threshold_service import ThresholdKeyService
        from nirvq.threshold import InsufficientShares
        svc_t = ThresholdKeyService(5, 3, test_mode=True)
        try:
            svc_t.create_key("track25-sol-k1")
            blob = svc_t.seal("track25-sol-k1", PAYLOAD)
            (OUT / "threshold_blob.bin").write_bytes(blob)
            try:
                pt_full = svc_t.open("track25-sol-k1", blob, custodians=[0, 1, 2])
                print(f"T1 sub-control full-quorum (3) open: {'OK exact' if pt_full==PAYLOAD else 'WRONG PLAINTEXT'}", flush=True)
            except Exception as e:
                traceback.print_exc()
                print(f"T1 sub-control full-quorum open UNEXPECTEDLY FAILED: {type(e).__name__}: {e}", flush=True)
            try:
                pt2 = svc_t.open("track25-sol-k1", blob, custodians=[0, 1])
                record("T1_insufficient_quorum", False, f"UNEXPECTED SUCCESS: open with 2/3 custodians returned {len(pt2)} B plaintext")
            except Exception as e:
                traceback.print_exc()
                record("T1_insufficient_quorum", True, f"refused with {type(e).__name__}: {e} (isinstance InsufficientShares={isinstance(e, InsufficientShares)})")
        finally:
            svc_t.close()
    except Exception as e:
        traceback.print_exc()
        record("T1_insufficient_quorum", False, f"setup/service error, test not executed cleanly: {type(e).__name__}: {e}")

    # ---------- T2: byte-tampered envelope ----------
    try:
        bad = bytearray(env_bytes)
        bad[-1] ^= 0x01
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

    # ---------- T3: epoch burn (v0.1 KeyService path) ----------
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

    # ---------- T3b: PR #14 regression — wired burn vs F1 EpochKeyService ----------
    # Modelled on ~/workspace/nirvq-f1-burn-fix/repro_burn_reconstruct.py.
    try:
        import time
        from nirvq.beacon import BeaconClient, BeaconService
        from nirvq.beacon_clock import ManualClock
        from nirvq.beacon_sig import MlDsa87Signer
        from nirvq_f7.wired import (FEED_CONST_TEXT, FEED_CONST_VERSION,
                                    WiredSealingService, make_feed_fixture)

        wdir = OUT / "wired-store"
        if wdir.exists():
            shutil.rmtree(wdir)
        wdir.mkdir(parents=True)
        start = int(time.time())
        clock = ManualClock(start)
        signer = MlDsa87Signer.generate()
        beacon = BeaconService(signer, clock, genesis_ts=start,
                               constitution_version=FEED_CONST_VERSION,
                               constitution_text=FEED_CONST_TEXT,
                               epoch_set=(1, 2))
        client = BeaconClient(beacon.public_key, FEED_CONST_VERSION,
                              beacon.constitution_hash, clock,
                              held_covenant=beacon.issue_covenant())
        feed, _privs = make_feed_fixture()
        wsvc = WiredSealingService(str(wdir / "t3b.db"), key_backend="threshold",
                                   passport_log_path=str(wdir / "t3b.log.jsonl"),
                                   beacon_client=client, feed=feed)
        try:
            wsvc.create_epoch(1)
            wsvc.create_epoch(2)
            hb = beacon.emit_heartbeat()
            client.accept_heartbeat(hb)
            sealed = wsvc.seal_object(PAYLOAD, "VAULT", 1, label="track25-t3b",
                                      chain="solana")
            oid = sealed["object_id"]
            wenv = wsvc.get_object_envelope(oid, 1)
            (OUT / "envelope_wired_epoch1.bin").write_bytes(wenv)

            def attempt(fn):
                try:
                    return True, fn()
                except Exception as e:
                    return False, f"{type(e).__name__}: {e}"

            ok_pre, val_pre = attempt(lambda: wsvc.reconstruct_epoch_secret(
                1, "ANCHOR", "customer", [0, 1, 2], "OPEN", batch_id="pre-burn"))
            print(f"T3b CONTROL pre-burn reconstruct epoch1 ANCHOR/customer: ok={ok_pre} "
                  f"({'secret returned' if ok_pre else val_pre})", flush=True)

            wsvc.rewrap_object(oid, 2)
            audit = wsvc.burn_epoch(1)
            print(f"T3b burn_epoch(1): declared={audit.get('declared')}", flush=True)
            print(f"T3b store.is_burned(1) = {wsvc.epoch_store.is_burned(1)}", flush=True)
            rec = wsvc.epoch_keys.epochs.get(1)
            print(f"T3b F1 EpochRecord state after burn: {rec.state if rec is not None else 'NO RECORD'}", flush=True)
            if rec is not None:
                sharing = rec.sharings[("ANCHOR", "customer")]
                ys = [s.y for s in sharing.shares]
                print(f"T3b F1 ANCHOR/customer share y-values all zeroed: {all(y == 0 for y in ys)} (n={len(ys)})", flush=True)

            defects, details = [], []
            def check(name, fn):
                ok, val = attempt(fn)
                print(f"T3b POST-BURN {name}: ok={ok} ({'SUCCEEDED <-- DEFECT' if ok else val})", flush=True)
                details.append(f"{name} -> {'SUCCEEDED (DEFECT)' if ok else val}")
                if ok:
                    defects.append(name)

            check("svc.reconstruct_epoch_secret epoch1 ANCHOR/customer [0,1,2]",
                  lambda: wsvc.reconstruct_epoch_secret(
                      1, "ANCHOR", "customer", [0, 1, 2], "OPEN", batch_id="post-burn"))
            check("epoch_keys.reconstruct epoch1 ML-KEM/customer [0,1,2]",
                  lambda: wsvc.epoch_keys.reconstruct(
                      1, "ML-KEM", "customer", [0, 1, 2], "OPEN"))
            check("epoch_keys.backup_epoch epoch1 customer",
                  lambda: wsvc.epoch_keys.backup_epoch(1, "customer"))
            check("epoch_keys.refresh epoch1 ANCHOR/customer",
                  lambda: wsvc.epoch_keys.refresh(1, "ANCHOR", "customer"))
            ok_open, val_open = attempt(lambda: wsvc.open_envelope_bytes(wenv))
            print(f"T3b POST-BURN open predecessor envelope: ok={ok_open} "
                  f"({'OPENED <-- DEFECT' if ok_open else val_open})", flush=True)
            details.append(f"open predecessor envelope -> {'OPENED (DEFECT)' if ok_open else val_open}")
            if ok_open:
                defects.append("open predecessor envelope")

            ok_e2, val_e2 = attempt(lambda: wsvc.reconstruct_epoch_secret(
                2, "ANCHOR", "customer", [0, 1, 2], "OPEN", batch_id="epoch2"))
            print(f"T3b CONTROL post-burn reconstruct epoch2 ANCHOR/customer: ok={ok_e2} "
                  f"({'secret returned' if ok_e2 else val_e2})", flush=True)
            if not ok_e2:
                defects.append("EPOCH2-CONTROL-REFUSED")

            t3b_ok = ok_pre and not defects
            record("T3b_PR14_F1_burn_regression", t3b_ok,
                   f"pre-burn control ok={ok_pre}; post-burn defects={defects if defects else 'none'}; "
                   f"F1 state={rec.state if rec is not None else 'NO RECORD'}; " + " | ".join(details))
        finally:
            wsvc.close()
    except Exception as e:
        traceback.print_exc()
        record("T3b_PR14_F1_burn_regression", False, f"setup error, regression not cleanly executed: {type(e).__name__}: {e}")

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
            return subprocess.run(cmd, capture_output=True, text=True, env=envv)

        p_ok = audit(t4dir / "log.jsonl")
        print(f"T4-POS auditor stdout:\n{p_ok.stdout.strip()}\nT4-POS exit={p_ok.returncode} stderr={p_ok.stderr.strip()[-500:]}", flush=True)
        record("T4POS_untampered_log_verifies", p_ok.returncode == 0, f"auditor exit={p_ok.returncode}")

        orig = (t4dir / "log.jsonl").read_text()
        lines = orig.splitlines()
        print(f"T4 original first log line (first 300 chars): {lines[0][:300]}", flush=True)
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
