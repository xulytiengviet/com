# Cơm — Vietnamese Language Data Core v0.1
Offline-first CVNSS4.0, Base27, balanced trits and statistical language data. Developer preview / SILVER only, not a certified GOLD corpus or pretrained transformer.

## Run
Python 3.10+, Node 22+ for building. Obtain the exact private Audit-Safe converter separately.
```sh
python -m com.core build data/seed.jsonl data/com-seed.db --converter /path/to/converter.js
python -m com.core restore data/com-seed.db com
python -m com.core predict data/com-seed.db tôi
python -m com.core info data/com-seed.db
python -m com.core export data/com-seed.db train
cargo test --manifest-path rust/Cargo.toml
runghc haskell/Main.hs
```
SDK: `from com.core import Core; c=Core('data/com-seed.db'); print(c.restore('com')); c.close()`.

Upstream Gạo: pinned source [653c19f](https://github.com/tamnd/gao/tree/653c19f1bca75e7e4c47c8278bec4cc7d2ff4c42). Run Gạo's harvest, normalize, clean, mill, cover and law pipeline separately; export reviewed JSONL and add explicit SPDX license, group, PII review and evidence. Pipe through `python -m com.gao_import`. The adapter is not a legal determination. No corpus downloaded.
TriNet alphabet follows `abcdefghijklmnopqrstuvwxyz `, but Cơm's CVSS byte codec is not TriNet's CQN tokenizer. Converter is SHA-pinned and not published. Preserve original text because conversion is not bijective.
KokaKola [kk/v0.2](https://github.com/xulytiengviet/kokakola/tree/kk/v0.2) and [Koka](https://github.com/koka-lang/koka) can consume exported JSONL; no compiled native binding yet. Rust/Haskell reference kernels are not a BitNet runtime. [BitNet](https://github.com/microsoft/BitNet) requires separately trained compatible weights, tokenizer and GGUF conversion.
Seed is 40 authored synthetic examples, not linguistic gold. Exact dedup, deterministic group split, train-only counts; near-duplicate and contamination audit, language experts, large-corpus run, PII review and signing remain mandatory for GOLD. Build uses in-memory counts; not production-scale. The local downloadable kit includes the prebuilt SQLite database, while this public tree excludes the private converter and local database. MIT for new code; upstream notices retained.

## Federation v0.1.1
See [shared contract](docs/FEDERATION.md) and [machine-readable specification](specs/federation.json). Cơm is data authority, TinyKk LLS, ViNano architecture. Existing database ABI stays unchanged.

### Reproduction of all three components
See [replication lock](specs/replication.lock.json), [guide](docs/REPLICATION.md), and run `python scripts/replicate.py ../cvnss-reference --fetch` (explicit public clone). Optional `--distill-smoke` requires Torch.
