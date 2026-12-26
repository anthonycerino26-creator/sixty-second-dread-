#!/bin/bash
# usage: publish_file.sh final.mp4 short-title-slug   -> prints the video's web link
# The "videos" branch only ever holds the newest file, so the repository stays small.
set -e
F=$(realpath "$1"); R=https://github.com/anthonycerino26-creator/sixty-second-dread-
W=$(mktemp -d); cd "$W"; git init -q -b videos; cp "$F" "$2.mp4"; git add -A; git commit -qm "Add video: $2"
git remote add origin $R; git push -q --force origin videos
echo "https://raw.githubusercontent.com/anthonycerino26-creator/sixty-second-dread-/$(git rev-parse HEAD)/$2.mp4"
