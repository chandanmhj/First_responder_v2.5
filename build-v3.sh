#!/usr/bin/env bash
set -euo pipefail
dest="$PWD/dist"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
sha=16777f5aebab6416430209444f1fd1b29e98349c
curl -fsSL --retry 3 "https://codeload.github.com/chandanmhj/First_Reponder_v3/tar.gz/$sha" | tar -xz -C "$work" --strip-components=1
cd "$work/frontend"
sed -i "s/First Responder v2/First Responder V3/g" index.html src/pages/Splash.jsx
npm ci --no-audit --no-fund
mkdir -p public/media
for f in ../backend/media/*.jpeg ../backend/media/*.mp4; do
    [[ -f "$f" ]] || continue
    file="$(basename "$f")"
    cp "$f" "public/media/${file%.*}"
done
echo "$sha" > public/version.txt
VITE_API_BASE_URL=https://finalfirstresponder.vercel.app npm run build
mkdir -p "$dest"
cp -R dist/. "$dest/"
