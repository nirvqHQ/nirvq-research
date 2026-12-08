#!/usr/bin/env python3
"""Proof E (Track 27): anchor a 32-byte Passport-style root hash on Solana devnet
via a single SPL Memo-program instruction in a legacy transaction.

Route label is computed from what actually happens: PUBLIC DEVNET only if a
transaction is broadcast and reaches finalised status on https://api.devnet.solana.com.
The payer and the artefact keypair are fresh, throwaway, TEST-ONLY keys generated
locally for this demonstration. No real key material is involved.
"""
import base64, hashlib, json, sys, time, urllib.request, urllib.error
from pathlib import Path

OUT = Path(__file__).resolve().parent
RPC = "https://api.devnet.solana.com"
MEMO_V3 = "MemoSq4gqABAXKb96qnH8TysNcWxMyWCqXgDLGmfcHr"   # solana-program/memo interface: pub mod v3
MEMO_V1 = "Memo1UhkJRfHyvLMcVucJwxXeuD728EqVDDwQDxFMNo"   # solana-program/memo interface: pub mod v1 (legacy)

from solders.keypair import Keypair
from solders.pubkey import Pubkey
from solders.hash import Hash
from solders.instruction import Instruction, AccountMeta
from solders.message import Message
from solders.transaction import Transaction

log_lines = []
def log(msg):
    line = f"[{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}] {msg}"
    print(line, flush=True); log_lines.append(line)

_id = [0]
def rpc(method, params):
    _id[0] += 1
    body = json.dumps({"jsonrpc": "2.0", "id": _id[0], "method": method, "params": params}).encode()
    req = urllib.request.Request(RPC, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())

def save(name, obj):
    (OUT / name).write_text(json.dumps(obj, indent=2) if not isinstance(obj, str) else obj)

def main():
    status = {"track": 27, "proof": "E", "route": "NOT BROADCAST", "rpc": RPC,
              "memo_program_used": MEMO_V3, "memo_program_v1_legacy": MEMO_V1}
    # ---- (1) synthetic TEST artefact + root ---------------------------------
    artefact_kp = Keypair()  # throwaway keypair whose *backup manifest* is the test artefact
    manifest = {
        "artefact_type": "TEST-ONLY throwaway keypair backup manifest (synthetic, no real funds/keys)",
        "programme": "NIRVQ Solana paper - Proof E anchoring demonstration",
        "backup_of_pubkey": str(artefact_kp.pubkey()),
        "backup_format": "manifest-only; secret key bytes are NOT in this artefact",
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "passport_style_chain_head_placeholder": "seal->rewrap->burn test chain, synthetic",
    }
    manifest_bytes = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    save("test_artefact_manifest.json", manifest_bytes.decode())
    root = hashlib.sha256(manifest_bytes).hexdigest()
    root_bytes = bytes.fromhex(root)
    assert len(root_bytes) == 32
    status.update({"artefact_file": "test_artefact_manifest.json",
                   "artefact_sha256_root_hex": root, "root_bytes_len": 32,
                   "memo_convention": "memo instruction data = the 64-char lowercase hex of the 32-byte root, UTF-8 encoded, no prefix/length bytes (SPL Memo treats whole instruction data as the UTF-8 memo string)"})
    log(f"artefact manifest sha256 root = {root}")

    # ---- (2) devnet health ---------------------------------------------------
    try:
        health = rpc("getHealth", [])
        save("rpc_getHealth.json", health); log(f"getHealth -> {health}")
        assert health.get("result") == "ok"
    except Exception as e:
        status.update({"error_stage": "getHealth", "error": repr(e)}); save("status.json", status); save("run.log", "\n".join(log_lines)+"\n"); return 2

    payer = Keypair()
    payer_pub = str(payer.pubkey())
    # NOTE: payer secret is a throwaway devnet key; saved only so the bundle is reproducible/auditable.
    save("payer_keypair_TEST_ONLY.json", {"pubkey": payer_pub, "secret_key_b58_or_bytes": list(bytes(payer)),
                                          "warning": "throwaway devnet TEST key, generated for this proof only, holds no real value"})
    status["payer_pubkey"] = payer_pub
    log(f"payer (throwaway) = {payer_pub}")

    # ---- airdrop -------------------------------------------------------------
    airdrop_resp, bal = None, 0
    for attempt in range(1, 4):
        try:
            airdrop_resp = rpc("requestAirdrop", [payer_pub, 1_000_000_000])
            save(f"rpc_requestAirdrop_attempt{attempt}.json", airdrop_resp); log(f"airdrop attempt {attempt} -> {airdrop_resp}")
            if airdrop_resp.get("result"): break
        except Exception as e:
            log(f"airdrop attempt {attempt} error: {e!r}")
        time.sleep(5)
    deadline = time.time() + 120
    while time.time() < deadline:
        try:
            b = rpc("getBalance", [payer_pub]); bal = b["result"]["value"]; log(f"balance = {bal} lamports")
            if bal > 0: break
        except Exception as e: log(f"getBalance error: {e!r}")
        time.sleep(4)
    status["balance_lamports_after_airdrop"] = bal
    if bal == 0:
        status.update({"error_stage": "airdrop/balance", "error": "balance stayed 0 after airdrop attempts"})
        save("status.json", status); save("run.log", "\n".join(log_lines)+"\n"); return 3

    # ---- build + sign legacy tx with ONE Memo instruction --------------------
    bh_resp = rpc("getLatestBlockhash", [{"commitment": "finalized"}]); save("rpc_getLatestBlockhash.json", bh_resp)
    blockhash = bh_resp["result"]["value"]["blockhash"]; log(f"blockhash = {blockhash}")
    memo_data = root.encode("utf-8")  # 64-byte UTF-8 hex string
    ix = Instruction(Pubkey.from_string(MEMO_V3), memo_data, [AccountMeta(payer.pubkey(), True, False)])  # payer attests as memo signer
    msg = Message([ix], payer.pubkey())
    tx = Transaction([payer], msg, Hash.from_string(blockhash))
    sig = str(tx.signatures[0])
    tx_b64 = base64.b64encode(bytes(tx)).decode()
    save("signed_transaction_base64.txt", tx_b64 + "\n")
    # local verification: signature must verify over the message bytes
    try:
        verified = payer.pubkey().verify(tx.signatures[0], bytes(msg))
    except Exception as e:
        verified = f"verify-call-error: {e!r}"
    status.update({"signature": sig, "signed_tx_base64_file": "signed_transaction_base64.txt",
                   "local_signature_verify_over_message": verified, "blockhash": blockhash,
                   "memo_data_utf8": root, "memo_data_len_bytes": len(memo_data)})
    log(f"signature = {sig}; local verify = {verified}")

    # ---- broadcast + poll to finalised ---------------------------------------
    send_resp = rpc("sendTransaction", [tx_b64, {"encoding": "base64", "preflightCommitment": "confirmed"}])
    save("rpc_sendTransaction.json", send_resp); log(f"sendTransaction -> {send_resp}")
    if not send_resp.get("result"):
        status.update({"error_stage": "sendTransaction", "error": str(send_resp)})
        save("status.json", status); save("run.log", "\n".join(log_lines)+"\n"); return 4
    assert send_resp["result"] == sig
    progression = []
    deadline = time.time() + 180
    final_status = None
    while time.time() < deadline:
        st = rpc("getSignatureStatuses", [[sig], {"searchTransactionHistory": True}])
        save("rpc_getSignatureStatuses_latest.json", st)
        v = (st.get("result") or {}).get("value") or [None]
        entry = {"polled_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "value": v[0]}
        progression.append(entry); log(f"status poll -> {v[0]}")
        if v[0] and v[0].get("confirmationStatus") == "finalized":
            final_status = v[0]; break
        time.sleep(4)
    save("commitment_progression.json", progression)
    status["commitment_progression_file"] = "commitment_progression.json"

    tx_resp = None
    for _ in range(12):
        tx_resp = rpc("getTransaction", [sig, {"encoding": "jsonParsed", "commitment": "finalized", "maxSupportedTransactionVersion": 0}])
        if tx_resp.get("result"): break
        time.sleep(5)
    save("getTransaction_finalized.json", tx_resp); log(f"getTransaction result present: {bool(tx_resp and tx_resp.get('result'))}")

    if final_status and tx_resp and tx_resp.get("result"):
        r = tx_resp["result"]
        status.update({"route": "PUBLIC DEVNET", "chain_status": "finalized",
                       "slot": r.get("slot"), "blockTime": r.get("blockTime"),
                       "tx_err": (r.get("meta") or {}).get("err"),
                       "fee_lamports": (r.get("meta") or {}).get("fee"),
                       "logMessages": (r.get("meta") or {}).get("logMessages")})
        log(f"SUCCESS finalized slot={r.get('slot')} fee={(r.get('meta') or {}).get('fee')}")
        rc = 0
    else:
        status.update({"chain_status": "broadcast but not confirmed finalized within polling window",
                       "last_signature_status": final_status})
        rc = 5
    save("status.json", status); save("run.log", "\n".join(log_lines) + "\n")
    return rc

if __name__ == "__main__":
    sys.exit(main())
