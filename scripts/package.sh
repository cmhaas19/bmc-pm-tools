#!/bin/sh
# Builds dist/aha-feature-readiness.zip for upload in Claude > Customize > Skills.
set -e
cd "$(dirname "$0")/../plugins/aha-feature-readiness/skills"
mkdir -p ../../../dist
rm -f ../../../dist/aha-feature-readiness.zip
zip -qr ../../../dist/aha-feature-readiness.zip aha-feature-readiness -x '*/__pycache__/*' '*/.DS_Store'
echo "Wrote dist/aha-feature-readiness.zip"
