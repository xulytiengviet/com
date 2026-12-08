#!/usr/bin/env sh
set -eu
python -m unittest discover -s tests -v
node tests/trinet-contract.mjs
cargo test --manifest-path rust/Cargo.toml
runghc haskell/Main.hs
