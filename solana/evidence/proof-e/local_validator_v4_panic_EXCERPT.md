# Agave 4.4.2 solana-test-validator startup panic — excerpt

Provenance: transcribed verbatim from `/tmp/test-ledger-proof-e/validator.log`
as read live on 2026-12-08 ~02:53Z during the attempt (the temporary ledger
directory was later removed during disk cleanup; this excerpt is the surviving
record). The same panic is independently documented for Agave >=3.1 in the
sources cited in REPORT.md [7][8].

```
[2026-12-08T02:53:33.215493358Z INFO  agave_snapshots::unarchive] Extracting "/tmp/test-ledger-proof-e/genesis.tar.bz2"...
[2026-12-08T02:53:33.215493358Z INFO  agave_io_uring] io_uring NOT supported: Operation not permitted (os error 1)

thread 'main' (8544) panicked at fs/src/dirs.rs:27:9:
assertion failed: io_uring_supported()
stack backtrace:
   0: __rustc::rust_begin_unwind
   1: core::panicking::panic_fmt
   2: core::panicking::panic
   3: solana_accounts_db::utils::create_accounts_run_and_snapshot_dirs::<std::path::PathBuf>
   4: <solana_test_validator::TestValidator>::start
   5: <solana_test_validator::TestValidatorGenesis>::start_with_mint_address_and_geyser_plugin_rpc
   6: <solana_test_validator::main>
note: Some details are omitted, run with `RUST_BACKTRACE=full` for a verbose backtrace.
```

Binary: solana-test-validator 4.4.2 (src:1def29ed; feat:9fd5a0b5, client:Agave),
official stable-channel release tarball from release.anza.xyz.
Command included `--bpf-program MemoSq4gqABAXKb96qnH8TysNcWxMyWCqXgDLGmfcHr memo_v3.so`.
