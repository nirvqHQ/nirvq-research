#!/usr/bin/env python3
"""TRACK 26 PART 1 — P-AI-3: MIGRATION (RE-WRAP) PROOF.

Seals a synthetic AI checkpoint payload (track26_payload.py) under
epoch 1 with the tree's real WiredSealingService (profile VAULT, key
backend threshold, real liboqs ML-KEM-768 + HQC-192), then migrates it
to epoch 2.

ZERO-PAYLOAD-DECRYPTION PROOF: the core re-wrap
(``nirvq.rewrap.rewrap``) is first executed with the payload-decryption
entry point ``nirvq.envelope.open_envelope`` monkeypatched to RAISE
(both in ``nirvq.envelope`` and as imported into ``nirvq.rewrap``),
against a throwaway stub registry so service state is untouched. The
core re-wrap succeeds under the patch and the patch is never invoked:
the core re-wrap unwraps/re-wraps the DEK only and never decrypts the
payload body. The subsequent wired ``svc.rewrap_object`` performs the
full service migration (its successor-verification step decrypts the
successor body transiently inside the boundary, as the tree's own
rewrap.py module docstring specifies — that is a separate verification
step, NOT the re-wrap itself, and it is disclosed as such).

SCOPE (exact): epoch / key rotation only. Epoch 2 carries freshly
DKG-generated ML-KEM-768 + HQC-192 epoch keys; the profile's algorithm
families / parameter sets do NOT change — no cross-suite primitive
swap exists in-tree and none is claimed or faked.

Checks: payload body_ciphertext byte-identical before/after; Passport
REWRAP entry binds predecessor -> successor (prev_hash chain,
predecessor header_hash, extra[0] == SHA-384(successor envelope));
migrated object opens byte-identically; service verify_from_log
VERIFIED-LOCAL with SUCCESSOR-BINDING PASS; standalone bundle verifier
(separate process) verdict VERIFIED.

Run with the tree venv; all state inside track26/part1/.
"""
import hashlib
import json
import os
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

WORK = HERE / "part1"
STORE_DIR = WORK / "store"
DB_PATH = STORE_DIR / "track26p1.db"
LOG_PATH = STORE_DIR / "track26p1.log.jsonl"
BUNDLE_DIR = WORK / "bundle"
PAYLOAD_PATH = WORK / "synthetic_checkpoint.json"
ENV_BEFORE_PATH = WORK / "envelope_before_rewrap.bin"
ENV_AFTER_PATH = WORK / "envelope_after_rewrap.bin"
ENV_CORE_PATH = WORK / "envelope_core_rewrap_monkeypatched.bin"


def _sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _reset() -> None:
    STORE_DIR.mkdir(parents=True, exist_ok=True)
    BUNDLE_DIR.mkdir(parents=True, exist_ok=True)
    for p in (DB_PATH, Path(str(DB_PATH) + ".commit"),
              Path(str(DB_PATH) + ".lock"), Path(str(DB_PATH) + "-wal"),
              Path(str(DB_PATH) + "-shm"), LOG_PATH,
              Path(str(LOG_PATH) + ".lock"),
              ENV_BEFORE_PATH, ENV_AFTER_PATH, ENV_CORE_PATH):
        try:
            p.unlink()
        except FileNotFoundError:
            pass
    for p in BUNDLE_DIR.iterdir():
        if p.is_file():
            p.unlink()


def main() -> int:
    from nirvq.beacon import BeaconClient, BeaconService
    from nirvq.beacon_clock import ManualClock
    from nirvq.beacon_sig import MlDsa87Signer
    from nirvq.envelope import parse_envelope
    from nirvq_f7.wired import (FEED_CONST_TEXT, FEED_CONST_VERSION,
                                WiredSealingService, make_feed_fixture)
    from track26_payload import build_checkpoint_payload

    results = []

    def step(name, ok, detail=""):
        results.append((name, ok))
        print(f"[{'PASS' if ok else 'FAIL'}] {name}"
              + (f" — {detail}" if detail else ""), flush=True)
        return ok

    try:
        _reset()
        body = build_checkpoint_payload()
        PAYLOAD_PATH.write_bytes(body)
        pt_hash = _sha256(body)
        print(f"payload: {PAYLOAD_PATH} ({len(body)} B) sha256={pt_hash}",
              flush=True)
        step("0-synthetic-checkpoint-payload-built", len(body) > 0,
             f"{len(body)} B, sha256={pt_hash}")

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
        feed, _privs = make_feed_fixture()

        svc = WiredSealingService(
            str(DB_PATH), key_backend="threshold",
            passport_log_path=str(LOG_PATH),
            beacon_client=client, feed=feed)
        print(f"backend: {svc.backend_label}", flush=True)
        print(f"key backend: {svc.key_backend_label}", flush=True)
        step("1-service-constructed-real-kem-threshold",
             "REAL-KEM" in svc.backend_label and svc.key_backend == "threshold",
             f"backend_label={svc.backend_label!r}")

        e1 = svc.create_epoch(1)
        e2 = svc.create_epoch(2)
        step("2-create-threshold-epochs-1-and-2",
             e1["status"] == "ACTIVE" and e2["status"] == "ACTIVE",
             "each epoch via its own F1 threshold DKG "
             "(vendor (7,4) + customer (5,3)); epoch-2 keys freshly generated")

        hb = beacon.emit_heartbeat()
        accepted, _why = client.accept_heartbeat(hb)
        allowed, reason, _p = svc.may_seal()
        step("3-beacon-heartbeat-accepted-may-seal", accepted and allowed,
             f"heartbeat accepted={accepted}, may_seal=({allowed}, {reason})")

        sealed = svc.seal_object(body, "VAULT", 1,
                                 label="ai-checkpoint-track26",
                                 chain="ai-checkpoint")
        oid = sealed["object_id"]
        env_before = svc.get_object_envelope(oid, 1)
        ENV_BEFORE_PATH.write_bytes(env_before)
        print(f"sealed object_id={oid} envelope {len(env_before)} B "
              f"sha256={_sha256(env_before)}", flush=True)
        step("4-seal-checkpoint-vault-epoch-1", bool(oid),
             f"object_id={oid}, envelope_bytes={sealed['envelope_bytes']}")

        opened_before = svc.open_object(oid)
        step("5-control-open-before-migration-byte-identical",
             opened_before == body,
             f"opened sha256={_sha256(opened_before)} == payload sha256")

        parsed_before = parse_envelope(env_before)

        # ---- ZERO-DECRYPTION CORE RE-WRAP (monkeypatched) ----
        import nirvq.envelope as envelope_mod
        import nirvq.rewrap as rewrap_mod

        calls = {"n": 0}

        def _boom(*a, **k):
            calls["n"] += 1
            raise AssertionError(
                "PAYLOAD DECRYPTION ENTRY POINT INVOKED DURING RE-WRAP")

        class _StubRegistry:
            def __init__(self):
                self.registered = []

            def register_successor(self, object_id, epoch_id):
                self.registered.append((object_id.hex(), epoch_id))

        stub = _StubRegistry()
        orig_env_open = envelope_mod.open_envelope
        orig_rewrap_open = rewrap_mod.open_envelope
        envelope_mod.open_envelope = _boom
        rewrap_mod.open_envelope = _boom
        try:
            core_env = rewrap_mod.rewrap(svc.keys, stub, env_before, 2)
            core_ok = True
            core_err = ""
        except Exception as e:  # noqa: BLE001 - reported verbatim
            core_env, core_ok, core_err = b"", False, f"{type(e).__name__}: {e}"
        finally:
            envelope_mod.open_envelope = orig_env_open
            rewrap_mod.open_envelope = orig_rewrap_open
        if core_env:
            ENV_CORE_PATH.write_bytes(core_env)
        print(f"monkeypatch: open_envelope invocations during core "
              f"re-wrap = {calls['n']}", flush=True)
        print(f"core rewrap under patch: ok={core_ok} err={core_err!r} "
              f"stub_registered={stub.registered}", flush=True)
        step("6-core-rewrap-with-decryption-entry-point-disabled",
             core_ok and calls["n"] == 0,
             "nirvq.envelope.open_envelope monkeypatched to raise; core "
             "rewrap succeeded; patch invoked 0 times — zero payload "
             "decryption in the re-wrap itself")
        if core_env:
            parsed_core = parse_envelope(core_env)
            step("6b-core-rewrap-successor-payload-byte-identical",
                 parsed_core.body_ciphertext == parsed_before.body_ciphertext
                 and parsed_core.body_digest == parsed_before.body_digest
                 and core_env != env_before,
                 f"core successor body sha256="
                 f"{_sha256(parsed_core.body_ciphertext)}; full envelope "
                 f"sha256={_sha256(core_env)} (differs from predecessor)")

        # ---- WIRED MIGRATION (Passport REWRAP + successor binding) ----
        migrated = svc.rewrap_object(oid, 2)
        env_after = svc.get_object_envelope(oid, 2)
        ENV_AFTER_PATH.write_bytes(env_after)
        parsed_after = parse_envelope(env_after)
        print(f"migrated: epoch_id={migrated['epoch_id']} "
              f"envelope-after {len(env_after)} B sha256={_sha256(env_after)}",
              flush=True)
        step("7-wired-rewrap-object-to-epoch-2", migrated["epoch_id"] == 2,
             f"rewrap_object(oid, 2) -> epoch_id={migrated['epoch_id']}")

        body_same = parsed_before.body_ciphertext == parsed_after.body_ciphertext
        digest_same = parsed_before.body_digest == parsed_after.body_digest
        params_same = parsed_before.params == parsed_after.params
        print(f"body_ciphertext sha256 before={_sha256(parsed_before.body_ciphertext)}",
              flush=True)
        print(f"body_ciphertext sha256 after ={_sha256(parsed_after.body_ciphertext)}",
              flush=True)
        step("8-payload-ciphertext-byte-identical-after-migration",
             body_same and digest_same and env_before != env_after
             and migrated["body_digest"] == sealed["body_digest"],
             "body_ciphertext bytes + body_digest identical; full envelope differs")
        step("8b-scope-epoch-key-rotation-only-params-unchanged",
             params_same,
             "parsed params (parameter-set IDs: ML-KEM-768 + HQC-192) "
             "identical across epochs — epoch/key rotation only, NO "
             "cross-suite primitive swap (none exists in-tree)")

        svc.flush_passport_log()
        entries = []
        for line in LOG_PATH.read_text().splitlines():
            rec = json.loads(line)
            if rec.get("type") == "passport_entry":
                p = rec["payload"]
                if p.get("object_id") == oid:
                    entries.append(p)
        for p in entries:
            print(f"passport entry seq={p['seq']} event={p['event']} "
                  f"epoch={p['epoch']} entry_hash={p['entry_hash']} "
                  f"prev_hash={p['prev_hash']} header_hash={p['header_hash']} "
                  f"extra={p.get('extra')}", flush=True)
        seal_e = [p for p in entries if p["event"] == "seal"]
        rw_e = [p for p in entries if p["event"] == "rewrap"]
        rw = rw_e[0] if rw_e else {}
        succ_ok = bool(rw.get("extra")) and \
            rw["extra"][0] == hashlib.sha384(env_after).hexdigest()
        chain_ok = (len(seal_e) == 1 and len(rw_e) == 1
                    and rw["prev_hash"] == seal_e[0]["entry_hash"]
                    and rw["epoch"] == 2
                    and rw["header_hash"] == parsed_before.header_hash.hex()
                    and succ_ok)
        step("9-passport-rewrap-binds-predecessor-successor", chain_ok,
             f"rewrap prev_hash==seal entry_hash: "
             f"{rw.get('prev_hash') == (seal_e[0]['entry_hash'] if seal_e else None)}; "
             f"rewrap header_hash==predecessor header_hash: "
             f"{rw.get('header_hash') == parsed_before.header_hash.hex()}; "
             f"extra[0]==SHA-384(successor envelope): {succ_ok}")

        verdict = svc.verify_from_log(oid)
        print(f"verify_from_log: {json.dumps(verdict)}", flush=True)
        step("10-verify-from-log-after-rewrap",
             verdict["verdict"] == "VERIFIED-LOCAL"
             and verdict["steps"].get("SUCCESSOR-BINDING") == "PASS",
             f"verdict={verdict['verdict']}, SUCCESSOR-BINDING="
             f"{verdict['steps'].get('SUCCESSOR-BINDING')}")

        opened_after = svc.open_object(oid)
        step("11-open-after-migration-byte-identical",
             opened_after == body and _sha256(opened_after) == pt_hash,
             f"opened sha256={_sha256(opened_after)} == payload sha256")
        assert opened_after == body

        bundle = svc.export_verification_bundle(str(BUNDLE_DIR), [oid])
        print(f"bundle: {json.dumps(bundle)}", flush=True)
        env = dict(os.environ)
        env["PYTHONPATH"] = str(REPO / "src")
        proc = subprocess.run(
            [sys.executable, "-m", "nirvq.passport.verify_from_log",
             "--log", bundle["log"], "--keys", bundle["keys"],
             "--envelope", bundle["envelopes"][oid],
             "--registry", bundle["registry"]],
            capture_output=True, text=True, env=env, timeout=300)
        print(f"standalone verifier exit={proc.returncode}", flush=True)
        print(f"standalone verifier stdout:\n{proc.stdout}", flush=True)
        if proc.stderr.strip():
            print(f"standalone verifier stderr:\n{proc.stderr}", flush=True)
        raw = proc.stdout
        out = json.loads(raw[raw.index("{"):]) if "{" in raw else {}
        step("12-standalone-bundle-verify-verified",
             proc.returncode == 0 and out.get("verdict") == "VERIFIED",
             f"separate process, bundle files only: exit={proc.returncode}, "
             f"verdict={out.get('verdict')!r}")
        svc.close()
    except Exception:
        traceback.print_exc()
        print("[FAIL] track26 part1 aborted with exception", flush=True)
        return 1

    passed = sum(1 for _, ok in results if ok)
    print(f"\n{passed}/{len(results)} steps PASS", flush=True)
    print("TRACK26-P1 RESULT: " + ("ALL STEPS PASS" if passed == len(results)
                                   else "FAIL"), flush=True)
    return 0 if passed == len(results) else 2


if __name__ == "__main__":
    raise SystemExit(main())
