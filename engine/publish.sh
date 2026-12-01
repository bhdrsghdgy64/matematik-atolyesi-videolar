#!/usr/bin/env bash
# YALNIZCA KULLANICI ONAYINDAN SONRA çalıştır. Bitmiş videoyu depodaki videos/ klasörüne koyar,
# main'e gönderir ve Buffer'ın çekeceği herkese açık doğrudan linki yazdırır.
#   engine/publish.sh episodes/001-aciortay
set -e
cd "$(dirname "$0")/.."
EP=${1%/}; ID=$(basename "$EP"); mkdir -p videos
cp "$EP/out/final.mp4" "videos/$ID.mp4"
git add -f "videos/$ID.mp4"
git -c user.name="Claude" -c user.email="noreply@anthropic.com" commit -q -m "Video: $ID" || true
git -c push.negotiate=true push -q origin HEAD:main 2>&1 | grep -v "negotiat\|acknowledg" || true
URL="https://raw.githubusercontent.com/bhdrsghdgy64/matematik-atolyesi-videolar/main/videos/$ID.mp4"
for i in 1 2 3 4 5 6; do
  code=$(curl -s -o /dev/null -w "%{http_code}" -IL "$URL"); [ "$code" = 200 ] && break; sleep 10
done
echo "$URL"
