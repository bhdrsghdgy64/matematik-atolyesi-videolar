#!/usr/bin/env bash
# Bitmiş videoyu GitHub Release olarak yükler ve herkese açık doğrudan linki yazdırır.
#   engine/publish.sh episodes/001-aciortay
set -e
EP=${1%/}; ID=$(basename "$EP"); TAG="v-$ID"; FILE="$EP/out/final.mp4"
REPO=bhdrsghdgy64/matematik-atolyesi-videolar
NAME="$ID.mp4"; cp "$FILE" "/tmp/$NAME"
if gh release view "$TAG" --repo "$REPO" >/dev/null 2>&1; then
  gh release upload "$TAG" "/tmp/$NAME" --repo "$REPO" --clobber
else
  gh release create "$TAG" "/tmp/$NAME" --repo "$REPO" --title "$ID" --notes "Matematik Atölyesi — $ID"
fi
echo "https://github.com/$REPO/releases/download/$TAG/$NAME"
