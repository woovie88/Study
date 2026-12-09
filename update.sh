#!/bin/sh
# Refresh the study site with the newest flashcards and publish it.
#
#   sh study-site/update.sh
#
# 1. rebuilds the flashcard HTML from downloads/{japanese,english}_days.json
# 2. copies jp/ and en/ + regenerates the hub index.html
# 3. commits and pushes to main (GitHub Pages redeploys in about a minute)
set -e

here=$(cd "$(dirname "$0")" && pwd)
ws=$(cd "$here/.." && pwd)

cd "$ws"
python3 downloads/build_flashcards.py jp en
python3 study-site/tools/render.py

cd "$here"
git add -A
if git diff --cached --quiet; then
  echo "site is already up to date"
  exit 0
fi

day=$(python3 -c "import json;print(json.load(open('$ws/downloads/japanese_days.json'))[-1]['day'])")
git commit -q -m "Daily update: Day $day"
git push -q origin main
echo "published Day $day -> https://woovie88.github.io/Study/"
