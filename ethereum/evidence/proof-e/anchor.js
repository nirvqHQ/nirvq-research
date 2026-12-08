const ganache = require("ganache");
const { ethers } = require("ethers");
const crypto = require("crypto");
const fs = require("fs");
const path = require("path");

(async () => {
  const label = "LOCAL-CHAIN execution — Ganache local EVM, NOT mainnet, NOT Sepolia";
  const inputString = "NIRVQ-ETHEREUM-PAPER-ANCHOR-DEMO";
  const rootHashHex = crypto.createHash("sha256").update(inputString, "utf8").digest("hex");
  const rootHash = "0x" + rootHashHex;
  console.log("label:", label);
  console.log("inputString:", inputString);
  console.log("rootHash (SHA-256):", rootHash);

  // Start local chain in-process
  const server = ganache.server({ logging: { quiet: true }, chain: { chainId: 1337 } });
  await server.listen(8545);
  const provider = new ethers.JsonRpcProvider("http://127.0.0.1:8545");

  const network = await provider.getNetwork();
  const blockNumberBefore = await provider.getBlockNumber();
  console.log("chainId:", network.chainId.toString(), "blockBefore:", blockNumberBefore);

  // Ganache default deterministic first account is funded; get signer via provider
  const signer = await provider.getSigner(0);
  const from = await signer.getAddress();
  const to = "0x000000000000000000000000000000000000dEaD";
  console.log("from:", from, "to:", to);

  const balanceBefore = await provider.getBalance(from);

  // Build tx carrying root hash in calldata (exactly 32 bytes)
  const txRequest = { to, value: 0n, data: rootHash };
  // Populate to get gas etc, then send
  const txResponse = await signer.sendTransaction(txRequest);
  const txHash = txResponse.hash;
  console.log("txHash:", txHash);

  const receipt = await txResponse.wait();
  console.log("receipt block:", receipt.blockNumber, "status:", receipt.status, "gasUsed:", receipt.gasUsed.toString());

  // Re-read from chain
  const rereadTx = await provider.getTransaction(txHash);
  const rereadReceipt = await provider.getTransactionReceipt(txHash);
  const block = await provider.getBlock(receipt.blockNumber);

  const calldataMatches = (rereadTx.data.toLowerCase() === rootHash.toLowerCase());
  const verification = {
    calldata_in_reread_tx: rereadTx.data,
    expected_root: rootHash,
    calldata_matches_root: calldataMatches,
    reread_from: rereadTx.from,
    reread_to: rereadTx.to,
    reread_blockNumber: rereadTx.blockNumber,
    receipt_status: rereadReceipt.status,
    receipt_blockNumber: rereadReceipt.blockNumber,
  };
  console.log("VERIFICATION:", JSON.stringify(verification, null, 2));
  if (!calldataMatches) { console.error("MISMATCH"); process.exitCode = 2; }

  // Raw / signed tx: ethers TransactionResponse doesn't expose raw easily via JsonRpc signer;
  // reconstruct: fetch via ganache raw? Use provider send raw debug? Alternative: create wallet locally for a second tx?
  // For artefact completeness, serialize the on-chain tx fields; also capture eth_getTransactionByHash raw JSON via raw RPC.
  const rawRpcTx = await provider.send("eth_getTransactionByHash", [txHash]);
  const rawRpcReceipt = await provider.send("eth_getTransactionReceipt", [txHash]);
  const rawRpcBlock = await provider.send("eth_getBlockByNumber", [ethers.toQuantity(receipt.blockNumber), true]);

  const out = {
    label,
    chain: { type: "LOCAL-CHAIN", engine: "ganache", chainId: Number(network.chainId), rpc: "http://127.0.0.1:8545 (local process, ephemeral)", blockNumberBefore },
    anchor_input: { type: "string", value: inputString, note: "evidence/proof-a/ was absent at run time (checked 2026-12-08), so no Passport file hash was anchored; string root only, per task instruction." },
    root_hash_sha256: rootHash,
    root_hash_bytes32: rootHash,
    from, to,
    tx_hash: txHash,
    transaction_response: {
      hash: txResponse.hash, to: txResponse.to, from: txResponse.from,
      nonce: txResponse.nonce, data: txResponse.data, value: txResponse.value.toString(),
      chainId: txResponse.chainId ? txResponse.chainId.toString() : null,
      gasLimit: txResponse.gasLimit ? txResponse.gasLimit.toString() : null,
      gasPrice: txResponse.gasPrice ? txResponse.gasPrice.toString() : null,
    },
    raw_rpc_transaction: rawRpcTx,
    receipt: {
      transactionHash: receipt.hash, blockNumber: receipt.blockNumber, blockHash: receipt.blockHash,
      status: receipt.status, gasUsed: receipt.gasUsed.toString(),
      cumulativeGasUsed: receipt.cumulativeGasUsed.toString(),
      gasPrice: receipt.gasPrice ? receipt.gasPrice.toString() : null,
      from: receipt.from, to: receipt.to, index: receipt.index,
    },
    raw_rpc_receipt: rawRpcReceipt,
    block: block ? {
      number: block.number, hash: block.hash, parentHash: block.parentHash,
      timestamp: block.timestamp, transactions: block.transactions,
    } : null,
    raw_rpc_block: rawRpcBlock,
    balance_before_wei: balanceBefore.toString(),
    verification,
    verified_at_note: "Re-read performed in same run via eth_getTransactionByHash / provider.getTransaction(txHash) against the local Ganache chain; calldata equality checked programmatically.",
  };

  const evDir = path.join(process.env.HOME, "workspace/nirvq-ethereum-paper/evidence/proof-e");
  fs.mkdirSync(evDir, { recursive: true });
  fs.writeFileSync(path.join(evDir, "anchor-result.json"), JSON.stringify(out, null, 2));
  fs.writeFileSync(path.join(evDir, "tx.json"), JSON.stringify({ transaction_response: out.transaction_response, raw_rpc_transaction: rawRpcTx }, null, 2));
  fs.writeFileSync(path.join(evDir, "receipt.json"), JSON.stringify({ receipt: out.receipt, raw_rpc_receipt: rawRpcReceipt }, null, 2));
  fs.writeFileSync(path.join(evDir, "verification.json"), JSON.stringify(verification, null, 2));
  fs.writeFileSync(path.join(evDir, "block.json"), JSON.stringify({ block: out.block, raw_rpc_block: rawRpcBlock }, null, 2));
  // Raw tx note: Ganache/JsonRpcSigner does not expose the pre-broadcast signed raw bytes via ethers signer API;
  // the on-chain raw RPC tx object above is the authoritative chain record. Record that honestly.
  fs.writeFileSync(path.join(evDir, "README.txt"),
    `${label}\nRoot: ${rootHash}\nTxHash: ${txHash}\nBlock: ${receipt.blockNumber}\nGasUsed: ${receipt.gasUsed.toString()}\nStatus: ${receipt.status}\nCalldata matches root: ${calldataMatches}\nNote: signed raw tx bytes were not exposed by the JsonRpcSigner path; raw_rpc_transaction in anchor-result.json / tx.json is the chain-returned transaction object (v/r/s included in raw RPC where provided by Ganache).\n`);

  console.log("WROTE evidence to", evDir);
  await server.close();
})().catch(e => { console.error(e); process.exit(1); });
