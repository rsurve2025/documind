#!/usr/bin/env bash
# Pinned Kubernetes concept docs (kubernetes/website; check its license before redistributing).
set -euo pipefail
ref=${DOCS_REF:-release-1.37}
tmp=$(mktemp -d)
git clone -q --depth 1 --filter=blob:none --sparse -b "$ref" https://github.com/kubernetes/website "$tmp"
git -C "$tmp" sparse-checkout set content/en/docs/concepts
rm -rf data/k8s && mkdir -p data/k8s && cp -r "$tmp"/content/en/docs/concepts/. data/k8s/
rm -rf "$tmp"
echo "Fetched $ref into data/k8s. Set DOCS_DIR=data/k8s and run ingest."
