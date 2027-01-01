#!/usr/bin/env bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
root=$(mktemp -d)
trap 'rm -rf -- "$root"' EXIT
mkdir "$root/snapshot"
git archive --format=tar HEAD | tar -x -C "$root/snapshot"
cd "$root"
archive=gitleaks_8.30.1_linux_x64.tar.gz
curl --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
  "https://github.com/gitleaks/gitleaks/releases/download/v8.30.1/$archive" -o "$archive"
printf '%s  %s\n' 551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb "$archive" | sha256sum --check --status
tar -xzf "$archive" -- gitleaks
# Explicit built-in rules, no repository-supplied suppressions or inline allow comments.
printf '[extend]\nuseDefault = true\n' > rules.toml
: > empty.ignore
status=0
./gitleaks dir --config="$root/rules.toml" --gitleaks-ignore-path="$root/empty.ignore" \
  --ignore-gitleaks-allow --redact=100 --no-banner --exit-code=23 \
  --report-format=json --report-path="$root/report.json" "$root/snapshot" || status=$?
[[ "$status" == 0 || "$status" == 23 ]]
test -f "$root/report.json"
python3 "$repo/.github/ci/check-mirror-examples.py" "$root/snapshot" "$root/report.json" \
  "$repo/.github/ci/mirror-example-baseline.json"
