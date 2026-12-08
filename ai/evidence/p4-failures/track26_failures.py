#!/usr/bin/env python3
"""TRACK 26 PART 2 — P-AI-4: FAILURE PROOFS.

Seals the synthetic AI checkpoint payload in track26/part2-local state
(threshold backend, VAULT, real liboqs ML-KEM-768 + HQC-192), then:

  F1 open with insufficient custodian quorum -> InsufficientShares
  F2 byte-tampered envelope -> ERR-OPEN-FAILED
  F3 open after epoch burn -> refused (ERR-OPEN-FAILED), AND post-burn
     F1 reconstruction of the burned epoch's material -> refused
     (the PR #14 burn-state propagation behaviour, verified explicitly:
     service-level SealError naming BURNED + F1-level
     EpochLifecycleError + F1 record state BURNED with shares zeroed)
  F4 tampered Passport log -> standalone verifier rejects

Positive controls must pass. Every attack is a real API call; failures
captured verbatim. Main-tree source is not modified.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = Path.home() / "workspace" / "nirvq-prod-verify" / "nirvq-system-main"
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "workstreams" / "W3-rewrap-mlc1" / "sim"))
sys.path.insert(0, str(HERE))

WORK = HERE / "part2"
STORE_DIR = WORK / "store"
DB_PATH = STORE_DIR / "track26p2.db"
LOG_PATH = STORE_DIR / "track26p2.log.jsonl"
BUNDLE_DIR = WORK / "bundle"
TAMP_DIR = WORK / "tampered"
ENVELOPE_PATH = WORK / "sealed_envelope.bin"
RESULTS = {}


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def record(case, name, ok_as_required, detail):
    RESULTS.setdefault(case, []).append((name, ok_as_required, detail))
    print(f"[{case}] {'PASS-FAILED-AS-REQUIRED' if ok_as_required else 'UNEXPECTED'} :: {name} :: {detail}", flush=True)


def attempt(fn):
    try:
        return True, fn()
    except Exception as e:  # noqa: BLE001 - capture refusal verbatim
        return False, f"{type(e).__name__}: {e}"


def reset_dir(d: Path):
    d.mkdir(parents=True, exist_ok=True)
    for p in d.iterdir():
        if p.is_dir():
            shutil.rmtree(p)
        else:
            p.unlink()


def main() -> int:
    from nirvq.beacon import BeaconClient, BeaconService
    from nirvq.beacon_clock import ManualClock
    from nirvq.beacon_sig import MlDsa87Signer
    from nirvq_f7.wired import (FEED_CONST_TEXT, FEED_CONST_VERSION,
                                WiredSealingService, make_feed_fixture)
    from track26_payload import build_checkpoint_payload

    for d in (STORE_DIR, BUNDLE_DIR, TAMP_DIR):
        reset_dir(d)
    try:
        ENVELOPE_PATH.unlink()
    except FileNotFoundError:
        pass

    body = build_checkpoint_payload()
    (WORK / "synthetic_checkpoint.json").write_bytes(body)
    print(f"payload sha256: {sha(body)} ({len(body)} B)", flush=True)

    start = int(time.time())
    clock = ManualClock(start)
    signer = MlDsa87Signer.generate()
    beacon = BeaconService(signer, clock, genesis_ts=start,
                           constitution_version=FEED_CONST_VERSION,
                           constitution_text=FEED_CONST_TEXT,
                           epoch_set=(1, 2))
    covenant = beacon.issue_covenant()
    client = BeaconClient(beacon.public_key, FEED_CONST_VERSION,
                          beacon.constitution_hash, clock,
                          held_covenant=covenant)
    feed, _privs = make_feed_fixture()
    svc = WiredSealingService(str(DB_PATH), key_backend="threshold",
                              passport_log_path=str(LOG_PATH),
                              beacon_client=client, feed=feed)
    print(f"backend: {svc.backend_label}", flush=True)
    print(f"key backend: {svc.key_backend_label}", flush=True)
    e1 = svc.create_epoch(1)
    e2 = svc.create_epoch(2)
    print(f"epoch1 status={e1['status']}; epoch2 status={e2['status']}", flush=True)
    hb = beacon.emit_heartbeat()
    accepted, _why = client.accept_heartbeat(hb)
    allowed, reason, _p = svc.may_seal()
    print(f"heartbeat accepted={accepted} may_seal=({allowed},{reason})", flush=True)
    sealed = svc.seal_object(body, "VAULT", 1, label="ai-checkpoint-track26-f",
                             chain="ai-checkpoint")
    oid = sealed["object_id"]
    env_bytes = svc.get_object_envelope(oid, 1)
    ENVELOPE_PATH.write_bytes(env_bytes)
    print(f"sealed object_id={oid} envelope {len(env_bytes)} B sha256={sha(env_bytes)}", flush=True)
    ok, val = attempt(lambda: svc.open_object(oid))
    print(f"CONTROL open_object before attacks: ok={ok} equal={val == body if ok else val}", flush=True)
    assert ok and val == body
    record("CONTROL", "positive-control-open-before-attacks", bool(ok and val == body),
           f"ok={ok}")

    # ---------------- F1: INSUFFICIENT QUORUM ----------------
    okc, vc = attempt(lambda: svc.reconstruct_epoch_secret(
        1, "ANCHOR", "customer", [0, 1, 2], "OPEN", batch_id="f1-control"))
    print(f"F1 control customer [0,1,2] (t=3): ok={okc} value_type={type(vc).__name__}", flush=True)
    record("F1", "control-quorum-customer-3-of-5", bool(okc), f"ok={okc}")
    ok1, v1 = attempt(lambda: svc.reconstruct_epoch_secret(
        1, "ANCHOR", "customer", [0, 1], "OPEN", batch_id="f1-a"))
    print(f"F1 customer [0,1] (2 < t=3): ok={ok1} error={v1 if not ok1 else 'NONE'}", flush=True)
    record("F1", "customer-2-of-5-below-threshold-3-InsufficientShares",
           (not ok1) and str(v1).startswith("InsufficientShares"), f"{v1}")
    ok1b, v1b = attempt(lambda: svc.reconstruct_epoch_secret(
        1, "ANCHOR", "customer", [0], "OPEN", batch_id="f1-b"))
    print(f"F1 customer [0] (1 < t=3): ok={ok1b} error={v1b if not ok1b else 'NONE'}", flush=True)
    record("F1", "customer-1-of-5-below-threshold-3-InsufficientShares",
           (not ok1b) and str(v1b).startswith("InsufficientShares"), f"{v1b}")
    tok = svc.mint_vendor_token(1, "REWRAP", "f1-vendor", (1, 2), "f1-vendor",
                                nonce=b"\x26" * 16, slot="ANCHOR")
    okv, vv = attempt(lambda: svc.reconstruct_epoch_secret(
        1, "ANCHOR", "vendor", [0, 1, 2], "REWRAP", batch_id="f1-vendor",
        signed_token=tok, scope_epoch_pair=(1, 2), scope_population="f1-vendor"))
    print(f"F1 vendor [0,1,2] (3 < t=4, valid token): ok={okv} error={vv if not okv else 'NONE'}", flush=True)
    record("F1", "vendor-3-of-7-below-threshold-4-InsufficientShares",
           (not okv) and str(vv).startswith("InsufficientShares"), f"{vv}")

    # ---------------- F2: TAMPERED ENVELOPE ----------------
    positions = {"header-offset-10": 10,
                 "middle": len(env_bytes) // 2,
                 "last-byte": len(env_bytes) - 1}
    for name, pos in positions.items():
        tb = bytearray(env_bytes)
        tb[pos] ^= 0xFF
        tb = bytes(tb)
        p = TAMP_DIR / f"envelope_{name}.bin"
        p.write_bytes(tb)
        print(f"F2 tampered {name}: pos={pos} orig=0x{env_bytes[pos]:02x} new=0x{tb[pos]:02x} sha256={sha(tb)}", flush=True)
        okt, vt = attempt(lambda tb=tb: svc.open_envelope_bytes(tb))
        print(f"F2 open tampered {name}: ok={okt} error={vt if not okt else 'OPENED'}", flush=True)
        record("F2", f"tamper-{name}-ERR-OPEN-FAILED",
               (not okt) and ("ERR-OPEN-FAILED" in str(vt)), f"{vt}")
    okc2, vc2 = attempt(lambda: svc.open_object(oid))
    print(f"F2 control open_object after tampers: ok={okc2} equal={vc2 == body if okc2 else vc2}", flush=True)
    record("F2", "control-untampered-opens", bool(okc2 and vc2 == body), f"ok={okc2}")

    # ---------------- F4 setup: export bundle ----------------
    svc.flush_passport_log()
    bundle = svc.export_verification_bundle(str(BUNDLE_DIR), [oid])
    print(f"bundle: {json.dumps(bundle)}", flush=True)

    def run_verifier(bdir: Path, tag: str):
        env = dict(os.environ)
        env["PYTHONPATH"] = str(REPO / "src")
        env_files = sorted(bdir.glob("envelope-*.bin"))
        proc = subprocess.run(
            [sys.executable, "-m", "nirvq.passport.verify_from_log",
             "--log", str(bdir / "log.jsonl"), "--keys", str(bdir / "keys.json"),
             "--envelope", str(env_files[0]),
             "--registry", str(bdir / "registry.json")],
            capture_output=True, text=True, env=env, timeout=300)
        print(f"F4 [{tag}] verifier exit={proc.returncode}", flush=True)
        print(f"F4 [{tag}] stdout:\n{proc.stdout}", flush=True)
        if proc.stderr.strip():
            print(f"F4 [{tag}] stderr:\n{proc.stderr}", flush=True)
        raw = proc.stdout
        out = {}
        if "{" in raw:
            try:
                out = json.loads(raw[raw.index("{"):])
            except Exception as e:  # noqa: BLE001
                print(f"F4 [{tag}] JSON parse error: {e}", flush=True)
        print(f"F4 [{tag}] verdict={out.get('verdict')!r} failed_step={out.get('failed_step')!r} reason={out.get('reason')!r}", flush=True)
        return proc.returncode, out

    rc0, out0 = run_verifier(BUNDLE_DIR, "control")
    record("F4", "control-bundle-verifies",
           rc0 == 0 and out0.get("verdict") == "VERIFIED",
           f"exit={rc0} verdict={out0.get('verdict')!r}")

    # F4a: alter a Passport log entry (seal entry header_hash, line 0).
    d_a = TAMP_DIR / "bundle_tampered_log_entry"
    shutil.copytree(BUNDLE_DIR, d_a)
    lines = (d_a / "log.jsonl").read_text().splitlines()
    rec0 = json.loads(lines[0])
    orig_hh = rec0["payload"]["header_hash"]
    rec0["payload"]["header_hash"] = ("0" if orig_hh[0] != "0" else "1") + orig_hh[1:]
    lines[0] = json.dumps(rec0)
    (d_a / "log.jsonl").write_text("\n".join(lines) + "\n")
    print(f"F4a tampered seal-entry header_hash: {orig_hh} -> {rec0['payload']['header_hash']}", flush=True)
    rca, outa = run_verifier(d_a, "tampered-log-entry")
    record("F4", "tampered-passport-log-entry-rejected",
           not (rca == 0 and outa.get("verdict") == "VERIFIED"),
           f"exit={rca} verdict={outa.get('verdict')!r} failed_step={outa.get('failed_step')!r} reason={outa.get('reason')!r}")

    # F4b: alter checkpoint merkle_root wherever it sits in the log.
    d_b = TAMP_DIR / "bundle_tampered_checkpoint"
    shutil.copytree(BUNDLE_DIR, d_b)
    lines = (d_b / "log.jsonl").read_text().splitlines()
    ck_idx = None
    for i, ln in enumerate(lines):
        r = json.loads(ln)
        if "merkle_root" in json.dumps(r.get("payload", {})):
            ck_idx = i
            break
    print(f"F4b checkpoint line index={ck_idx} of {len(lines)} lines", flush=True)
    if ck_idx is None:
        record("F4", "tampered-checkpoint-merkle", False,
               "NOT CONSTRUCTED: no checkpoint/merkle_root line found in bundle log")
    else:
        rck = json.loads(lines[ck_idx])

        def find_merkle(obj):
            if isinstance(obj, dict):
                for k, v in obj.items():
                    if k == "merkle_root":
                        return obj, k
                    r = find_merkle(v)
                    if r:
                        return r
            if isinstance(obj, list):
                for v in obj:
                    r = find_merkle(v)
                    if r:
                        return r
            return None

        holder, key = find_merkle(rck)
        orig_mr = holder[key]
        holder[key] = ("0" if orig_mr[0] != "0" else "1") + orig_mr[1:]
        lines[ck_idx] = json.dumps(rck)
        (d_b / "log.jsonl").write_text("\n".join(lines) + "\n")
        print(f"F4b tampered merkle_root: {orig_mr} -> {holder[key]}", flush=True)
        rcb, outb = run_verifier(d_b, "tampered-checkpoint")
        record("F4", "tampered-checkpoint-merkle-root-rejected",
               not (rcb == 0 and outb.get("verdict") == "VERIFIED"),
               f"exit={rcb} verdict={outb.get('verdict')!r} failed_step={outb.get('failed_step')!r} reason={outb.get('reason')!r}")

    # ---------------- F3: POST-BURN ----------------
    # Pre-burn control: F1 reconstruction of epoch 1 works.
    okpre, vpre = attempt(lambda: svc.reconstruct_epoch_secret(
        1, "ANCHOR", "customer", [0, 1, 2], "OPEN", batch_id="f3-preburn"))
    print(f"F3 pre-burn control reconstruct epoch-1: ok={okpre}", flush=True)
    record("F3", "pre-burn-control-reconstruction-works", bool(okpre), f"ok={okpre}")

    rw = svc.rewrap_object(oid, 2)
    print(f"F3 rewrap to epoch 2: epoch_id={rw['epoch_id']}", flush=True)
    audit = svc.burn_epoch(1)
    print(f"F3 burn_epoch(1) audit: declared={audit.get('declared')} vendor={audit.get('vendor')}", flush=True)
    print(f"F3 epoch1 db status after burn: {svc.db.get_epoch(1)}", flush=True)
    record("F3", "burn-epoch-1-declared-BURNED", audit.get("declared") == "BURNED",
           f"declared={audit.get('declared')}")

    ok3, v3 = attempt(lambda: svc.open_envelope_bytes(env_bytes))
    print(f"F3 post-burn open_envelope_bytes(predecessor): ok={ok3} error={v3 if not ok3 else 'OPENED'}", flush=True)
    record("F3", "post-burn-open-predecessor-ERR-OPEN-FAILED",
           (not ok3) and ("ERR-OPEN-FAILED" in str(v3)), f"{v3}")

    # PR #14 behaviour, verified explicitly at three levels:
    # (a) service-level reconstruction refusal naming BURNED;
    ok3b, v3b = attempt(lambda: svc.reconstruct_epoch_secret(
        1, "ANCHOR", "customer", [0, 1, 2], "OPEN", batch_id="f3-postburn"))
    print(f"F3 post-burn reconstruct_epoch_secret (service level): ok={ok3b} error={v3b if not ok3b else 'RECONSTRUCTED'}", flush=True)
    record("F3-PR14", "post-burn-service-reconstruction-refused-BURNED",
           (not ok3b) and ("BURNED" in str(v3b))
           and ("reconstruction refused" in str(v3b)), f"{v3b}")
    # (b) F1-level reconstruction refusal (EpochLifecycleError);
    ok3c, v3c = attempt(lambda: svc.epoch_keys.reconstruct(
        1, "ML-KEM", "customer", [0, 1, 2], "OPEN"))
    print(f"F3 post-burn epoch_keys.reconstruct (F1 level): ok={ok3c} error={v3c if not ok3c else 'RECONSTRUCTED'}", flush=True)
    record("F3-PR14", "post-burn-F1-reconstruction-refused-EpochLifecycleError",
           (not ok3c) and str(v3c).startswith("EpochLifecycleError"), f"{v3c}")
    # (c) F1 record state + material destruction.
    rec_burned = svc.epoch_keys.epochs[1]
    shares_zeroed = all(
        all(s.y == 0 for s in sharing.shares)
        for sharing in rec_burned.sharings.values())
    keks_zeroed = all(
        all(b == 0 for b in kek_rec["kek"])
        for kek_rec in rec_burned.backup_keks.values())
    print(f"F3 F1 record: state={rec_burned.state} shares_zeroed={shares_zeroed} backup_keks_zeroed={keks_zeroed}", flush=True)
    record("F3-PR14", "F1-record-BURNED-shares-and-KEKs-zeroed",
           rec_burned.state == "BURNED" and shares_zeroed and keks_zeroed,
           f"state={rec_burned.state} shares_zeroed={shares_zeroed} keks_zeroed={keks_zeroed}")
    # Supplementary PR #14 material paths: backup / refresh fail closed.
    okbk, vbk = attempt(lambda: svc.epoch_keys.backup_epoch(1, "customer"))
    print(f"F3 post-burn backup_epoch: ok={okbk} error={vbk if not okbk else 'BACKED-UP'}", flush=True)
    record("F3-PR14", "post-burn-backup-refused", not okbk, f"{vbk}")
    okrf, vrf = attempt(lambda: svc.epoch_keys.refresh(1, "ANCHOR", "customer"))
    print(f"F3 post-burn refresh: ok={okrf} error={vrf if not okrf else 'REFRESHED'}", flush=True)
    record("F3-PR14", "post-burn-refresh-refused", not okrf, f"{vrf}")
    blob = b"\x00" * 64
    okrs, vrs = attempt(lambda: svc.epoch_keys.restore_epoch(1, "customer", blob))
    print(f"F3 post-burn restore_epoch: result={vrs if okrs else vrs}", flush=True)
    record("F3-PR14", "post-burn-restore-quarantined",
           okrs and vrs == "quarantined", f"result={vrs!r}")

    # Successor (epoch 2) must be unaffected.
    ok3d, v3d = attempt(lambda: svc.open_object(oid))
    print(f"F3 successor open_object (epoch 2): ok={ok3d} equal={v3d == body if ok3d else v3d}", flush=True)
    record("F3", "successor-epoch-2-still-opens", bool(ok3d and v3d == body), f"ok={ok3d}")
    ok3e, v3e = attempt(lambda: svc.reconstruct_epoch_secret(
        2, "ANCHOR", "customer", [0, 1, 2], "OPEN", batch_id="f3-epoch2"))
    print(f"F3 epoch-2 reconstruction still works: ok={ok3e}", flush=True)
    record("F3", "epoch-2-reconstruction-unaffected", bool(ok3e), f"ok={ok3e}")
    svc.close()

    print("\n=== TRACK26 PART2 SUMMARY ===", flush=True)
    all_ok = True
    for case, items in RESULTS.items():
        for name, ok, detail in items:
            print(f"{case} :: {name} :: {'PASS' if ok else 'UNEXPECTED'} :: {detail}", flush=True)
            all_ok = all_ok and ok
    print("TRACK26-P2 RESULT: " + ("ALL FAILURE CASES BEHAVED AS REQUIRED"
                                   if all_ok else "UNEXPECTED RESULT PRESENT — SEE ABOVE"), flush=True)
    return 0 if all_ok else 2


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SystemExit:
        raise
    except Exception:
        traceback.print_exc()
        print("TRACK26-P2 RESULT: ABORTED WITH EXCEPTION", flush=True)
        raise SystemExit(1)
