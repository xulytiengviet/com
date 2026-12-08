#!/usr/bin/env sh
set -eu
# Explicit fetch only; never crawl or download a corpus implicitly.
git clone https://github.com/tamnd/gao.git "$1"
git -C "$1" checkout --detach 653c19f1bca75e7e4c47c8278bec4cc7d2ff4c42
