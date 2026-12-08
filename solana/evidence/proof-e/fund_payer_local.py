#!/usr/bin/env python3
"""Local-cluster genesis funding for Proof E.
The Agave 3.0.14 test-validator's RPC faucet fails with TransactionDataTooLarge(30061)
(see ledger validator.log). Equivalent legitimate local funding: a SystemProgram
transfer from the validator's own genesis faucet account (keypair in the local
ledger directory, a purely local test account) to the throwaway payer.
Local cluster only - no public-chain funds are involved."""
import base64, json, time, urllib.request
from pathlib import Path
OUT = Path(__file__).resolve().parent
RPC = "http://127.0.0.1:8899"
from solders.keypair import Keypair
from solders.pubkey import Pubkey
from solders.hash import Hash
from solders.message import Message
from solders.transaction import Transaction
from solders.system_program import transfer, TransferParams

_id = [0]
def rpc(m, p):
    _id[0] += 1
    body = json.dumps({"jsonrpc": "2.0", "id": _id[0], "method": m, "params": p}).encode()
    req = urllib.request.Request(RPC, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r: return json.loads(r.read())

faucet = Keypair.from_bytes(bytes(json.loads(Path("/home/hatch/workspace/.agave-scratch/ledger/faucet-keypair.json").read_text())))
payer_doc = json.loads((OUT / "payer_keypair_TEST_ONLY.json").read_text())
payer_pub = Pubkey.from_string(payer_doc["pubkey"])
print("faucet (local genesis mint account):", faucet.pubkey())
print("payer:", payer_pub)
bh = rpc("getLatestBlockhash", [{"commitment": "finalized"}])["result"]["value"]["blockhash"]
ix = transfer(TransferParams(from_pubkey=faucet.pubkey(), to_pubkey=payer_pub, lamports=2_000_000_000))
msg = Message([ix], faucet.pubkey())
tx = Transaction([faucet], msg, Hash.from_string(bh))
sig = str(tx.signatures[0])
b64 = base64.b64encode(bytes(tx)).decode()
send = rpc("sendTransaction", [b64, {"encoding": "base64", "preflightCommitment": "confirmed"}])
print("funding sendTransaction:", send)
res = {"funding_method": "SystemProgram transfer from local test-validator genesis faucet account (RPC faucet returned TransactionDataTooLarge(30061))",
       "faucet_pubkey": str(faucet.pubkey()), "payer_pubkey": str(payer_pub), "lamports": 2_000_000_000,
       "signature": sig, "send_response": send}
for _ in range(30):
    bal = rpc("getBalance", [str(payer_pub)])["result"]["value"]
    print("payer balance:", bal)
    if bal >= 2_000_000_000: break
    time.sleep(2)
res["payer_balance_after"] = bal
(OUT / "local_funding_transfer.json").write_text(json.dumps(res, indent=2))
print(json.dumps(res, indent=2))
