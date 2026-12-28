#!/bin/bash
# Downloads the English Kubernetes docs for four versions into data/.
# Each version is fixed to one commit, so everyone gets the same files.
# Usage: ./scripts/get_docs.sh
set -euo pipefail

REPO=https://github.com/kubernetes/website.git
OUT="$(cd "$(dirname "$0")/.." && pwd)/data"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

get_version() {
  local version=$1 commit=$2 work="$TMP/$1"
  git init -q "$work"
  cd "$work"
  git remote add origin "$REPO"
  git sparse-checkout set content/en/docs content/en/examples content/en/includes
  git fetch -q --depth 1 --filter=blob:none origin "$commit"
  git checkout -q FETCH_HEAD

  mkdir -p "$OUT"
  rm -rf "${OUT:?}/$version"
  mkdir -p "$OUT/$version/content/en"
  cp -R content/en/docs content/en/examples content/en/includes "$OUT/$version/content/en/"
  echo "$version: $(find "$OUT/$version" -type f | wc -l | tr -d ' ') files"
}

# 1.38 has no release branch yet, so its commit is from main.
# The other three are from release-1.37, release-1.36 and release-1.35.
get_version 1.38 9a877df69b081db8d150fc81ac0a9447620ee7ae & p1=$!
get_version 1.37 d443828423edf828d2ce50f05c2d394357c99bf9 & p2=$!
get_version 1.36 48085192be509fff40d1372c2e228e221af55448 & p3=$!
get_version 1.35 6c86b2a747d46c2d036fae011b0c7402a2133196 & p4=$!
for p in $p1 $p2 $p3 $p4; do wait "$p"; done
echo "Done. The docs are in $OUT"
