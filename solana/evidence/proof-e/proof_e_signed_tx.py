#!/usr/bin/env python3
"""Proof E (Track 27) - fallback deliverable: fully constructed + signed Memo
transaction for PUBLIC DEVNET, built against a live devnet blockhash, locally
signature-verified, but NOT BROADCAST. Reason: the payer cannot be funded -
the public RPC faucet is closed (HTTP 410, see faucet_410_evidence.txt) and the
web faucet requires interactive authenticated use, unavailable in this
environment. A local-validator execution was also attempted and failed in this
environment (see local_*.log / REPORT.md); it is NOT claimed as an execution.
Anyone with a funded devnet payer key for AvmMebfrmyMZfPAdvQ1wJRJkbJkknxGRGBWPjSbSdH28
(or by rebuilding with a funded payer) can broadcast signed_transaction_base64.txt
while its blockhash remains valid, or rebuild identically with a fresh blockhash.
"""
import base64, hashlib, json, time, urllib.request
from pathlib import Path
OUT = Path(__file__).resolve().parent
RPC = "https://api.devnet.solana.com"
MEMO_V3 = "MemoSq4gqABAXKb96qnH8TysNcWxMyWCqXgDLGmfcHr"
from solders.keypair import Keypair
from solders.pubkey import Pubkey
from solders.hash import Hash
from solders.instruction import Instruction, AccountMeta
from solders.message import Message
from solders.transaction import Transaction

_id = [0]
def rpc(m, p):
    _id[0] += 1
    body = json.dumps({"jsonrpc": "2.0", "id": _id[0], "method": m, "params": p}).encode()
    req = urllib.request.Request(RPC, data=body, headers={"Content-Type": "application/json"})
    last = None
    for _ in range(6):
        try:
            with urllib.request.urlopen(req, timeout=30) as r: return json.loads(r.read())
        except Exception as e:
            last = e; time.sleep(4)
    raise last

manifest_bytes = (OUT / "test_artefact_manifest.json").read_bytes()
root = hashlib.sha256(manifest_bytes).hexdigest()
payer_doc = json.loads((OUT / "payer_keypair_TEST_ONLY.json").read_text())
payer = Keypair.from_bytes(bytes(payer_doc["secret_key_b58_or_bytes"]))
assert str(payer.pubkey()) == payer_doc["pubkey"]
health = rpc("getHealth", []); print("devnet getHealth:", health)
bh_resp = rpc("getLatestBlockhash", [{"commitment": "finalized"}])
(OUT / "rpc_getLatestBlockhash_for_signed_tx.json").write_text(json.dumps(bh_resp, indent=2))
blockhash = bh_resp["result"]["value"]["blockhash"]
last_valid = bh_resp["result"]["value"]["lastValidBlockHeight"]
ix = Instruction(Pubkey.from_string(MEMO_V3), root.encode(), [AccountMeta(payer.pubkey(), True, False)])
msg = Message([ix], payer.pubkey())
tx = Transaction([payer], msg, Hash.from_string(blockhash))
sig = str(tx.signatures[0])
tx_b64 = base64.b64encode(bytes(tx)).decode()
(OUT / "signed_transaction_base64.txt").write_text(tx_b64 + "\n")
# Verify on the DESERIALIZED final transaction (authoritative form):
tx2 = Transaction.from_bytes(base64.b64decode(tx_b64))
verified = tx2.signatures[0].verify(payer.pubkey(), bytes(tx2.message))
verified2 = list(tx2.verify_with_results())[0]
tx2.verify()  # raises if any signature is invalid
assert str(tx2.signatures[0]) == sig and verified and verified2
res = {"route": "NOT BROADCAST", "target_cluster": "Solana devnet (public)",
       "reason_not_broadcast": "payer unfunded and unfundable in this environment: requestAirdrop on api.devnet.solana.com and api.testnet.solana.com returns HTTP 410 'The RPC faucet is closed on this cluster. Request test SOL at https://faucet.solana.com' (verbatim in faucet_410_evidence.txt); the web faucet requires interactive authenticated use, not programmatically accessible here",
       "artefact_sha256_root_hex": root, "payer_pubkey": str(payer.pubkey()),
       "memo_program_used": MEMO_V3, "memo_data_utf8": root,
       "memo_convention": "memo instruction data = 64-char lowercase hex of the 32-byte root, UTF-8, no prefix/length bytes",
       "blockhash_used": blockhash, "lastValidBlockHeight_at_build": last_valid,
       "built_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
       "signature": sig, "signed_tx_base64_file": "signed_transaction_base64.txt",
       "local_signature_verify_on_deserialized_tx": verified, "tx_verify_no_exception": True,
       "deserialized_tx_verify_with_results_0": verified2}
(OUT / "status.json").write_text(json.dumps(res, indent=2))
print(json.dumps(res, indent=2))
