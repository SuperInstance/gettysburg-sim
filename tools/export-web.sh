#!/usr/bin/env bash
# Export the Gettysburg Sim web build, with the narrator endpoint compiled in.
#
#   tools/export-web.sh <out-dir> [narrator-base-url]
#
# The narrator endpoint is a DEPLOYMENT SETTING, not a fact about the
# source. scripts/narrator_panel.gd ships with DEFAULT_BASE empty and
# reads NARRATOR_URL from the environment, so a desktop build can be
# pointed anywhere without a rebuild. A browser build has no
# environment, so for a web build the endpoint has to be compiled in.
#
# This script does that substitution on the working tree and puts the
# file back afterwards, so the repository keeps no host name and no
# build can quietly ship somebody else's endpoint. It fails loudly if
# the pattern is not found, and it fails if a build is requested with
# no endpoint while the source names one. A silently un-narrated
# build is the failure this exists to prevent.

set -euo pipefail

OUT="${1:-}"
NARRATOR="${2:-}"
if [ -z "$OUT" ]; then
  echo "usage: tools/export-web.sh <out-dir> [narrator-base-url]" >&2
  exit 2
fi

GODOT="${GODOT_BIN:-$HOME/godot/Godot_v4.4.1-stable_linux.arm64}"
SRC="$(cd "$(dirname "$0")/.." && pwd)"
PANEL="$SRC/scripts/narrator_panel.gd"

if [ ! -x "$GODOT" ]; then
  echo "export-web: godot not found at $GODOT (set GODOT_BIN)" >&2
  exit 3
fi

BAK="$(mktemp)"
cp "$PANEL" "$BAK"
restore() { cp "$BAK" "$PANEL"; rm -f "$BAK"; }
trap restore EXIT

python3 - "$PANEL" "$NARRATOR" <<'PYEOF'
import re, sys

path, narrator = sys.argv[1], sys.argv[2]
src = open(path, encoding="utf-8").read()
pat = re.compile(r'^const DEFAULT_BASE := ".*"$', re.M)
m = pat.search(src)
if not m:
    sys.exit("export-web: DEFAULT_BASE not found in scripts/narrator_panel.gd")
old = m.group(0)
if not narrator:
    if old != 'const DEFAULT_BASE := ""':
        sys.exit("export-web: no narrator URL given, but the source names one: " + old)
    print("export-web: no narrator endpoint (the source is empty on purpose)")
else:
    if "\\" in narrator or '"' in narrator:
        sys.exit("export-web: the narrator URL must not contain a quote or a backslash")
    new = 'const DEFAULT_BASE := "%s"' % narrator
    src = src[:m.start()] + new + src[m.end():]
    open(path, "w", encoding="utf-8").write(src)
    print("export-web: narrator endpoint compiled in: " + narrator)
PYEOF

mkdir -p "$OUT"
"$GODOT" --headless --path "$SRC" --export-release "Web" "$OUT/index.html"

for f in index.html index.js index.wasm index.pck; do
  if [ ! -s "$OUT/$f" ]; then
    echo "export-web: $f missing or empty in $OUT" >&2
    exit 4
  fi
done
echo "export-web: wrote $OUT"
sha256sum "$OUT"/index.wasm "$OUT"/index.pck
