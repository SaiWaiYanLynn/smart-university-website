#!/bin/bash
# Turns the pictures in ~/Desktop/thales-photos into small webp files in frontend/public/photos.
# Use the file names of the photo list, for example faculty-ict.png. Any of png, jpg or webp works.
set -e
SRC="${1:-$HOME/Desktop/thales-photos}"
OUT="$(cd "$(dirname "$0")" && pwd)/frontend/public/photos"
mkdir -p "$OUT"
TMP="$(mktemp -d)"
count=0
for f in "$SRC"/*; do
  [ -f "$f" ] || continue
  name="$(basename "${f%.*}")"
  sips -s format png --resampleWidth 1200 "$f" --out "$TMP/$name.png" >/dev/null
  cwebp -quiet -q 72 "$TMP/$name.png" -o "$OUT/$name.webp"
  echo "$name.webp  $(( $(stat -f%z "$OUT/$name.webp") / 1024 )) KB"
  count=$((count + 1))
done
rm -rf "$TMP"
echo "Done: $count photos in $OUT"
