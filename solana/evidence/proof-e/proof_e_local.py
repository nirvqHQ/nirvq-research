#!/usr/bin/env python3
"""Proof E (Track 27) - LOCAL execution leg.
Reuses the SAME test artefact manifest and SAME throwaway payer created for the
public-devnet attempt (root 85c75d29...), and executes the identical single-Memo
instruction transaction against a LOCAL solana-test-validator (Agave 3.0.14)
started with the genuine SPL Memo v3 program ELF dumped read-only from devnet.
This is a local cluster only - it is NOT public devnet and NOT mainnet.
Local-cluster airdrop (genesis faucet) is legitimate on a local validator.
"""
import base64, hashlib, json, time, urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent
RPC = "http://127.0.0.1:8899"
MEMO_V3 = "MemoSq4gqABAXKb96qnH8TysNcWxMyWCqXgDLGmfcHr"

from solders.keypair import Keypair
from solders.pubkey import Pubkey
from solders.hash import Hash
from solders.instruction import Instruction, AccountMeta
from solders.message import Message
from solders.transaction import Transaction

log_lines = []
def log(m):
    line = f"[{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}] {m}"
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

manifest_bytes = (OUT / "test_artefact_manifest.json").read_bytes()
root = hashlib.sha256(manifest_bytes).hexdigest()
log(f"recomputed root from saved manifest = {root}")
payer_doc = json.loads((OUT / "payer_keypair_TEST_ONLY.json").read_text())
payer = Keypair.from_bytes(bytes(payer_doc["secret_key_b58_or_bytes"]))
assert str(payer.pubkey()) == payer_doc["pubkey"], "payer mismatch"
log(f"payer = {payer.pubkey()}")

status = {"track": 27, "proof": "E", "route": "LOCAL EXECUTION (solana-test-validator)",
          "rpc": RPC, "validator_version": "Agave solana-test-validator 3.0.14",
          "memo_program_used": MEMO_V3, "artefact_sha256_root_hex": root,
          "payer_pubkey": str(payer.pubkey()),
          "memo_convention": "memo instruction data = 64-char lowercase hex of the 32-byte root, UTF-8, no prefix"}

health = rpc("getHealth", []); save("local_rpc_getHealth.json", health); log(f"local getHealth -> {health}")
ver = rpc("getVersion", []); save("local_rpc_getVersion.json", ver); log(f"local getVersion -> {ver}")
acct = rpc("getAccountInfo", [MEMO_V3, {"encoding": "base64"}]); save("local_memo_program_account.json", acct)
log(f"memo program account executable = {acct['result']['value']['executable']}, owner = {acct['result']['value']['owner']}")

air = rpc("requestAirdrop", [str(payer.pubkey()), 1_000_000_000]); save("local_rpc_requestAirdrop.json", air); log(f"local airdrop -> {air}")
bal = 0
for _ in range(30):
    b = rpc("getBalance", [str(payer.pubkey())]); bal = b["result"]["value"]
    if bal > 0: break
    time.sleep(2)
status["balance_lamports_after_local_airdrop"] = bal; log(f"local balance = {bal}")
assert bal > 0

bh = rpc("getLatestBlockhash", [{"commitment": "finalized"}]); save("local_rpc_getLatestBlockhash.json", bh)
blockhash = bh["result"]["value"]["blockhash"]; log(f"local blockhash = {blockhash}")
ix = Instruction(Pubkey.from_string(MEMO_V3), root.encode(), [AccountMeta(payer.pubkey(), True, False)])
msg = Message([ix], payer.pubkey())
tx = Transaction([payer], msg, Hash.from_string(blockhash))
sig = str(tx.signatures[0])
tx_b64 = base64.b64encode(bytes(tx)).decode()
save("local_signed_transaction_base64.txt", tx_b64 + "\n")
verified = tx.signatures[0].verify(payer.pubkey(), bytes(msg))
status.update({"signature": sig, "local_signature_verify_over_message": verified, "blockhash": blockhash})
log(f"local signature = {sig}; local verify = {verified}")

send = rpc("sendTransaction", [tx_b64, {"encoding": "base64", "preflightCommitment": "confirmed"}])
save("local_rpc_sendTransaction.json", send); log(f"local sendTransaction -> {send}")
assert send.get("result") == sig
progression = []; final = None
deadline = time.time() + 180
while time.time() < deadline:
    st = rpc("getSignatureStatuses", [[sig], {"searchTransactionHistory": True}])
    v = (st.get("result") or {}).get("value") or [None]
    progression.append({"polled_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "value": v[0]})
    log(f"local status poll -> {v[0]}")
    if v[0] and v[0].get("confirmationStatus") == "finalized":
        final = v[0]; break
    time.sleep(3)
save("local_commitment_progression.json", progression)
txr = None
for _ in range(12):
    txr = rpc("getTransaction", [sig, {"encoding": "jsonParsed", "commitment": "finalized", "maxSupportedTransactionVersion": 0}])
    if txr.get("result"): break
    time.sleep(4)
save("local_getTransaction_finalized.json", txr)
if final and txr and txr.get("result"):
    r = txr["result"]
    status.update({"chain_status": "finalized (LOCAL cluster only)", "slot": r.get("slot"), "blockTime": r.get("blockTime"),
                   "tx_err": (r.get("meta") or {}).get("err"), "fee_lamports": (r.get("meta") or {}).get("fee"),
                   "logMessages": (r.get("meta") or {}).get("logMessages")})
    log(f"LOCAL SUCCESS finalized slot={r.get('slot')} fee={(r.get('meta') or {}).get('fee')} err={(r.get('meta') or {}).get('err')}")
else:
    status.update({"chain_status": "sent to local validator but not finalized in window", "last_status": final})
save("status_local.json", status); save("run_local.log", "\n".join(log_lines) + "\n")
print(json.dumps(status, indent=2))
