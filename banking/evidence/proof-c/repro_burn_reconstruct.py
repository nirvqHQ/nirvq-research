#!/usr/bin/env python3
"""MINIMAL REPRO — F1 burn-state propagation defect.

Seal under epoch 1 (threshold backend, VAULT), rewrap to epoch 2,
burn epoch 1 through the wired F5 governance path, then attempt
F1 threshold reconstruction of the burned epoch's ANCHOR secret.

EXPECTED (correct behaviour): every post-burn reconstruction /
backup attempt for epoch 1 is REFUSED, and the F1 EpochRecord
state is BURNED with its shares erased.
OBSERVED (defect): reconstruction SUCCEEDS after the burn.

Exit code 0 = defect absent (all refused). Exit code 2 = defect
present (some post-burn material path succeeded).
Test data only: synthetic plaintext, simulated custodians.
"""
import sys
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
import os
REPO = Path(os.environ.get("NIRVQ_TREE", str(Path.home() / "workspace" / "nirvq-prod-verify" / "nirvq-system-main")))
sys.path.insert(0, str(REPO / "src"))

STORE = HERE / "repro-store"
DB = STORE / "repro.db"
LOG = STORE / "repro.log.jsonl"


def attempt(fn):
    try:
        return True, fn()
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"


def main() -> int:
    import shutil
    if STORE.exists():
        shutil.rmtree(STORE)
    STORE.mkdir(parents=True)

    from nirvq.beacon import BeaconClient, BeaconService
    from nirvq.beacon_clock import ManualClock
    from nirvq.beacon_sig import MlDsa87Signer
    from nirvq_f7.wired import (FEED_CONST_TEXT, FEED_CONST_VERSION,
                                WiredSealingService, make_feed_fixture)

    body = b"SYNTHETIC BANKING TEST DATA ONLY - burn repro payload, not a real account or secret"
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
    svc = WiredSealingService(str(DB), key_backend="threshold",
                              passport_log_path=str(LOG),
                              beacon_client=client, feed=feed)
    svc.create_epoch(1)
    svc.create_epoch(2)
    hb = beacon.emit_heartbeat()
    client.accept_heartbeat(hb)
    sealed = svc.seal_object(body, "VAULT", 1, label="burn-repro-banking-track25",
                             chain="bitcoin")
    oid = sealed["object_id"]
    env_bytes = svc.get_object_envelope(oid, 1)

    ok, val = attempt(lambda: svc.reconstruct_epoch_secret(
        1, "ANCHOR", "customer", [0, 1, 2], "OPEN", batch_id="pre-burn"))
    print(f"CONTROL pre-burn reconstruct epoch1 ANCHOR/customer: "
          f"ok={ok} ({'secret returned' if ok else val})")
    assert ok, "control reconstruction must succeed before the burn"

    svc.rewrap_object(oid, 2)
    audit = svc.burn_epoch(1)
    print(f"burn_epoch(1): declared={audit.get('declared')}")
    print(f"store.is_burned(1) = {svc.epoch_store.is_burned(1)}")
    rec = svc.epoch_keys.epochs.get(1)
    print(f"F1 EpochRecord state after burn: "
          f"{rec.state if rec is not None else 'NO RECORD'}")
    if rec is not None:
        sharing = rec.sharings[("ANCHOR", "customer")]
        ys = [s.y for s in sharing.shares]
        print(f"F1 ANCHOR/customer share y-values all zeroed: "
              f"{all(y == 0 for y in ys)} (n={len(ys)})")
        kek = rec.backup_keks.get("customer")
        if kek is not None:
            print(f"F1 customer backup-KEK bytes all zeroed: "
                  f"{all(b == 0 for b in kek['kek'])}; "
                  f"KEK share y-values all zeroed: "
                  f"{all(s.y == 0 for s in kek.get('shares', []))}")

    failures = []

    def check(name, fn):
        ok, val = attempt(fn)
        print(f"POST-BURN {name}: ok={ok} "
              f"({'SUCCEEDED <-- DEFECT' if ok else val})")
        if ok:
            failures.append(name)

    check("svc.reconstruct_epoch_secret epoch1 ANCHOR/customer [0,1,2]",
          lambda: svc.reconstruct_epoch_secret(
              1, "ANCHOR", "customer", [0, 1, 2], "OPEN",
              batch_id="post-burn"))
    check("epoch_keys.reconstruct epoch1 ML-KEM/customer [0,1,2]",
          lambda: svc.epoch_keys.reconstruct(
              1, "ML-KEM", "customer", [0, 1, 2], "OPEN"))
    check("epoch_keys.backup_epoch epoch1 customer",
          lambda: svc.epoch_keys.backup_epoch(1, "customer"))
    check("epoch_keys.refresh epoch1 ANCHOR/customer",
          lambda: svc.epoch_keys.refresh(1, "ANCHOR", "customer"))
    ok, val = attempt(lambda: svc.open_envelope_bytes(env_bytes))
    print(f"POST-BURN open predecessor envelope: ok={ok} "
          f"({'OPENED <-- DEFECT' if ok else val})")
    if ok:
        failures.append("open predecessor envelope")

    ok, val = attempt(lambda: svc.reconstruct_epoch_secret(
        2, "ANCHOR", "customer", [0, 1, 2], "OPEN", batch_id="epoch2"))
    print(f"CONTROL post-burn reconstruct epoch2 ANCHOR/customer: "
          f"ok={ok} ({'secret returned' if ok else val})")
    if not ok:
        print("ERROR: epoch-2 (live) reconstruction was refused too — "
              "the fix must be epoch-scoped")
        failures.append("EPOCH2-CONTROL-REFUSED")

    svc.close()
    if failures:
        print(f"REPRO RESULT: DEFECT PRESENT — post-burn paths that "
              f"SUCCEEDED: {failures}")
        return 2
    print("REPRO RESULT: DEFECT ABSENT — all post-burn epoch-1 "
          "material paths refused; epoch 2 unaffected")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SystemExit:
        raise
    except Exception:
        traceback.print_exc()
        raise SystemExit(1)
