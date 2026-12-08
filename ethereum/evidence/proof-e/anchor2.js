const ganache = require("ganache");
const { ethers } = require("ethers");
const crypto = require("crypto");
const fs = require("fs");
const path = require("path");

(async () => {
  const label = "LOCAL-CHAIN execution — Ganache local EVM, NOT mainnet, NOT Sepolia";
  const evDir = path.join(__dirname, "..", "evidence", "proof-e");
  const paDir = path.join(__dirname, "..", "evidence", "proof-a");
  const logBytes = fs.readFileSync(path.join(paDir, "log.jsonl"));
  const envBytes = fs.readFileSync(path.join(paDir, "envelope.bin"));
  const logRoot = "0x" + crypto.createHash("sha256").update(logBytes).digest("hex");
  const envHash = "0x" + crypto.createHash("sha256").update(envBytes).digest("hex");
  const server = ganache.server({ logging: { quiet: true }, chain: { chainId: 1337 } });
  await server.listen(8546);
  const provider = new ethers.JsonRpcProvider("http://127.0.0.1:8546");
  const signer = await provider.getSigner(0);
  const from = await signer.getAddress();
  const to = "0x000000000000000000000000000000000000dEaD";
  const txResponse = await signer.sendTransaction({ to, value: 0n, data: logRoot });
  const receipt = await txResponse.wait();
  const rereadTx = await provider.getTransaction(txResponse.hash);
  const result = {
    label,
    anchored_artefact: "evidence/proof-a/log.jsonl (Passport log of the Proof-A sealed keystore-style backup)",
    passport_log_sha256: logRoot,
    envelope_sha256: envHash,
    from, to,
    tx_hash: txResponse.hash,
    block_number: receipt.blockNumber,
    block_hash: receipt.blockHash,
    status: receipt.status,
    gas_used: receipt.gasUsed.toString(),
    calldata_in_reread_tx: rereadTx.data,
    calldata_matches_log_root: rereadTx.data.toLowerCase() === logRoot.toLowerCase(),
  };
  fs.writeFileSync(path.join(evDir, "anchor2-result.json"), JSON.stringify(result, null, 2));
  console.log(JSON.stringify(result, null, 2));
  await server.close();
  if (!result.calldata_matches_log_root) process.exit(2);
})();
