#!/bin/sh
# Builds dist/<plugin>.zip for upload in Claude > Plugins > Add.
#   sh scripts/package.sh                 aha-feature-readiness
#   sh scripts/package.sh bmc-deck        bmc-deck
#   sh scripts/package.sh release-review  release-review
#   sh scripts/package.sh all             all three
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
build() {
  SKILL="$ROOT/plugins/$1/skills/$1"
  [ -d "$SKILL" ] || { echo "No skill at $SKILL" >&2; exit 1; }
  mkdir -p "$ROOT/dist"
  rm -f "$ROOT/dist/$1.zip"
  (cd "$SKILL/.." && zip -qr "$ROOT/dist/$1.zip" "$1" -x '*/__pycache__/*' '*/.DS_Store')
  echo "Wrote dist/$1.zip ($(du -h "$ROOT/dist/$1.zip" | cut -f1))"
}
case "${1:-aha-feature-readiness}" in
  all) build aha-feature-readiness; build bmc-deck; build release-review ;;
  *)   build "${1:-aha-feature-readiness}" ;;
esac
